"""
LangGraph Agent Graph — main graph construction and compilation.
Implements the flow: START → Agent → Tool Router → Tools → State Update → Agent → END
"""
import logging
from datetime import datetime
from functools import lru_cache

from langchain_core.messages import SystemMessage, AIMessage, ToolMessage
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition

from app.core.config import settings
from app.graph.state import InteractionState, get_empty_form_data
from app.prompts.system_prompt import build_system_prompt
from app.tools.log_interaction import log_interaction
from app.tools.edit_interaction import edit_interaction
from app.tools.summarize_interaction import summarize_interaction
from app.tools.recommend_followup import recommend_followup
from app.tools.search_hcp import search_hcp

logger = logging.getLogger(__name__)

# ── Tool Registry ──────────────────────────────────────────────────────────────
ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    summarize_interaction,
    recommend_followup,
    search_hcp,
]


def _get_llm_with_tools() -> ChatGroq:
    """
    Initialize Groq LLM and bind all CRM tools to it.
    The model will automatically select the appropriate tool based on user intent.
    """
    llm = ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=settings.GROQ_MODEL,
        temperature=0,
        streaming=True,
    )
    return llm.bind_tools(ALL_TOOLS)


# ── Graph Nodes ────────────────────────────────────────────────────────────────

def agent_node(state: InteractionState) -> dict:
    """
    Main agent node — invokes the Groq LLM with tool bindings.
    
    Builds a context-aware system prompt that includes the current form state,
    then invokes the LLM to determine next action (tool call or direct response).
    
    Args:
        state: Current interaction state including messages and form_data
        
    Returns:
        dict with updated messages list
    """
    logger.info("[agent_node] Processing user request...")

    # Build system message with current form context
    form_data = state.get("form_data", get_empty_form_data())
    system_prompt = build_system_prompt(form_data)

    # Prepend system message to existing messages
    messages = [SystemMessage(content=system_prompt)] + list(state["messages"])

    # Invoke LLM with tools
    llm_with_tools = _get_llm_with_tools()
    response = llm_with_tools.invoke(messages)
    
    logger.info(f"[agent_node] Response type: {'tool_call' if response.tool_calls else 'direct_response'}")
    
    return {"messages": [response]}


def state_update_node(state: InteractionState) -> dict:
    """
    State Update node — processes tool outputs and updates form_data.
    
    After a tool executes, this node:
    1. Parses the tool's JSON output
    2. Merges the new form_data with existing state
    3. Appends to tool_logs for the UI to display
    
    Args:
        state: Current state with tool result in last message
        
    Returns:
        dict with updated form_data and tool_logs
    """
    import json
    
    messages = state["messages"]
    current_form_data = dict(state.get("form_data") or get_empty_form_data())
    current_tool_logs = list(state.get("tool_logs") or [])
    
    # Find the last ToolMessage
    last_tool_message = None
    for msg in reversed(messages):
        if isinstance(msg, ToolMessage):
            last_tool_message = msg
            break
    
    if not last_tool_message:
        return {}

    try:
        tool_output = json.loads(last_tool_message.content)
        tool_name = last_tool_message.name or "unknown_tool"
        status = tool_output.get("status", "success")
        
        # Update form_data if tool returned form data
        new_form_data = current_form_data.copy()
        if "form_data" in tool_output and status == "success":
            tool_form_data = tool_output["form_data"]
            if isinstance(tool_form_data, dict):
                # Merge: only update non-null values
                for key, value in tool_form_data.items():
                    if value is not None and value != [] and value != "":
                        new_form_data[key] = value

        # Log the tool execution
        tool_log = {
            "tool_name": tool_name,
            "status": "success" if status == "success" else "error",
            "input_summary": f"Tool executed",
            "output_summary": tool_output.get("message", ""),
            "timestamp": datetime.now().isoformat()
        }
        current_tool_logs.append(tool_log)
        
        logger.info(f"[state_update_node] Form data updated by {tool_name}")
        
        return {
            "form_data": new_form_data,
            "tool_logs": current_tool_logs
        }

    except (json.JSONDecodeError, Exception) as e:
        logger.error(f"[state_update_node] Error processing tool output: {e}")
        return {"tool_logs": current_tool_logs}


# ── Graph Construction ─────────────────────────────────────────────────────────

@lru_cache(maxsize=1)
def create_graph():
    """
    Build and compile the LangGraph StateGraph.
    
    Graph topology:
        START → agent → (tool_calls?) → tools → state_update → agent (loop)
                                              → END (no tool calls)
    
    Returns:
        Compiled LangGraph CompiledStateGraph ready for invocation
    """
    logger.info("[create_graph] Building LangGraph agent graph...")

    # Initialize the graph with InteractionState schema
    graph_builder = StateGraph(InteractionState)

    # ── Add Nodes ──────────────────────────────────────────────────────────────
    graph_builder.add_node("agent", agent_node)
    graph_builder.add_node("tools", ToolNode(ALL_TOOLS))
    graph_builder.add_node("state_update", state_update_node)

    # ── Define Edges ───────────────────────────────────────────────────────────
    # Entry: always start with the agent
    graph_builder.add_edge(START, "agent")

    # Conditional: if agent made a tool call → tools node, else → END
    graph_builder.add_conditional_edges(
        "agent",
        tools_condition,  # Built-in condition: checks for tool_calls in last AIMessage
    )

    # After tools execute → update state
    graph_builder.add_edge("tools", "state_update")

    # After state update → back to agent for final response
    graph_builder.add_edge("state_update", "agent")

    # Compile the graph
    compiled_graph = graph_builder.compile()
    
    logger.info("[create_graph] Graph compiled successfully")
    logger.info(f"[create_graph] Nodes: {list(graph_builder.nodes)}")
    
    return compiled_graph


# Module-level graph instance (lazy initialized)
_graph = None


def get_graph():
    """Get or create the compiled graph (singleton)."""
    global _graph
    if _graph is None:
        _graph = create_graph()
    return _graph
