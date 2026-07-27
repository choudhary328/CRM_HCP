"""
SSE (Server-Sent Events) Chat endpoint.
Streams LangGraph agent responses token-by-token to the frontend.
"""
import json
import logging
from datetime import datetime
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage, ToolMessage, AIMessage

from app.graph.agent import get_graph
from app.graph.state import get_empty_form_data
from app.schemas.chat import ChatRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["AI Chat"])


async def _generate_sse_events(
    user_message: str,
    current_form_data: dict,
    session_id: str
) -> AsyncGenerator[str, None]:
    """
    Core SSE generator — runs the LangGraph graph and streams events.
    
    Event types emitted:
        - tool_start: Tool execution begins
        - tool_end: Tool execution completes with output
        - form_update: Form data has been updated by a tool
        - token: Individual LLM response token
        - done: Stream complete
        - error: An error occurred
    """
    graph = get_graph()
    
    # Build initial state
    initial_state = {
        "messages": [HumanMessage(content=user_message)],
        "form_data": current_form_data or get_empty_form_data(),
        "tool_logs": [],
        "current_interaction_id": None,
        "session_id": session_id,
    }

    try:
        # Stream events from LangGraph
        async for event in graph.astream_events(initial_state, version="v2"):
            event_type = event.get("event", "")
            event_name = event.get("name", "")
            event_data = event.get("data", {})

            # ── Tool execution started ────────────────────────────────────────
            if event_type == "on_tool_start":
                tool_input = event_data.get("input", {})
                sse_data = {
                    "type": "tool_start",
                    "tool_name": event_name,
                    "input": _safe_serialize(tool_input),
                    "timestamp": datetime.now().isoformat()
                }
                logger.info(f"[SSE] Tool started: {event_name}")
                yield f"data: {json.dumps(sse_data)}\n\n"

            # ── Tool execution completed ──────────────────────────────────────
            elif event_type == "on_tool_end":
                tool_output = event_data.get("output", "")
                
                # Parse tool output for form updates
                form_update = None
                try:
                    if isinstance(tool_output, str):
                        parsed = json.loads(tool_output)
                    else:
                        parsed = tool_output
                    
                    if isinstance(parsed, dict) and parsed.get("status") == "success":
                        if "form_data" in parsed:
                            form_update = parsed["form_data"]
                except (json.JSONDecodeError, Exception):
                    pass

                sse_data = {
                    "type": "tool_end",
                    "tool_name": event_name,
                    "output": _safe_serialize(tool_output),
                    "timestamp": datetime.now().isoformat()
                }
                yield f"data: {json.dumps(sse_data)}\n\n"

                # Emit form_update event if the tool returned form data
                if form_update:
                    form_event = {
                        "type": "form_update",
                        "form_data": form_update,
                        "tool_name": event_name,
                        "timestamp": datetime.now().isoformat()
                    }
                    logger.info(f"[SSE] Form update from {event_name}: {list(form_update.keys())}")
                    yield f"data: {json.dumps(form_event)}\n\n"

            # ── LLM token streaming ───────────────────────────────────────────
            elif event_type == "on_chat_model_stream":
                chunk = event_data.get("chunk")
                # Only stream from the agent node (not internal tool calls)
                if (chunk and 
                    hasattr(chunk, "content") and 
                    chunk.content and
                    not getattr(chunk, "tool_calls", None)):
                    
                    token_data = {
                        "type": "token",
                        "content": chunk.content,
                    }
                    yield f"data: {json.dumps(token_data)}\n\n"

            # ── State update captured ─────────────────────────────────────────
            elif event_type == "on_chain_end" and event_name == "state_update":
                output = event_data.get("output", {})
                if "form_data" in output and output["form_data"]:
                    state_update_event = {
                        "type": "state_sync",
                        "form_data": output["form_data"],
                        "timestamp": datetime.now().isoformat()
                    }
                    yield f"data: {json.dumps(state_update_event)}\n\n"

        # ── Stream complete ───────────────────────────────────────────────────
        done_event = {"type": "done", "timestamp": datetime.now().isoformat()}
        yield f"data: {json.dumps(done_event)}\n\n"

    except Exception as e:
        logger.error(f"[SSE] Stream error: {e}", exc_info=True)
        error_event = {
            "type": "error",
            "message": f"An error occurred: {str(e)}",
            "timestamp": datetime.now().isoformat()
        }
        yield f"data: {json.dumps(error_event)}\n\n"


def _safe_serialize(obj) -> str:
    """Safely serialize any object to a JSON-compatible string."""
    try:
        if isinstance(obj, str):
            return obj[:500]  # Truncate long strings
        return json.dumps(obj, default=str)[:500]
    except Exception:
        return str(obj)[:500]


@router.post("/")
async def chat(request: ChatRequest):
    """
    AI Chat endpoint with Server-Sent Events streaming.
    
    Accepts a user message and streams back:
    - Tool execution events (start/end)
    - Form update events (when tools modify form data)
    - LLM response tokens (for real-time display)
    - Completion signal
    
    The frontend should listen to this SSE stream and:
    - Update the chat panel with tokens
    - Dispatch Redux actions on form_update events
    - Display tool logs in the ToolExecutionLog component
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")

    # Convert Pydantic FormData to dict for LangGraph state
    form_data_dict = {}
    if request.current_form_data:
        form_data_dict = request.current_form_data.model_dump(exclude_none=False)

    session_id = request.session_id or f"session_{datetime.now().timestamp()}"
    
    logger.info(f"[/chat] New request | session={session_id} | msg={request.message[:100]}...")

    return StreamingResponse(
        _generate_sse_events(
            user_message=request.message,
            current_form_data=form_data_dict,
            session_id=session_id,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",          # Disable Nginx buffering
            "Access-Control-Allow-Origin": "*",
        }
    )


@router.get("/history")
async def get_chat_history():
    """
    Retrieve recent chat history.
    Returns last 50 interactions for display in the UI.
    """
    # TODO: Implement DB-backed history retrieval
    return {"history": [], "message": "Chat history endpoint ready"}
