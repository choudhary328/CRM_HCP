"""
Tool 3: summarize_interaction
Generates a professional CRM-style interaction summary from current form data.
"""
import json
import logging
from typing import Annotated
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import InjectedState

from app.core.config import settings
from app.prompts.system_prompt import SUMMARY_PROMPT

logger = logging.getLogger(__name__)


@tool("summarize_interaction")
def summarize_interaction(state: Annotated[dict, InjectedState]) -> str:
    """
    Generate a professional CRM interaction summary from the current form data.
    
    Use when the user asks to summarize, generate a summary, or write a CRM note
    for the current interaction.

    Args:
        state: Current LangGraph state (auto-injected, do not provide).

    Returns:
        JSON string containing a professional CRM summary paragraph.
    """
    try:
        form_data = state.get("form_data", {})
        logger.info("[summarize_interaction] Generating summary...")

        # Check if there's enough data to summarize
        if not form_data or not any(form_data.values()):
            return json.dumps({
                "status": "error",
                "message": "No interaction data found. Please log an interaction first before requesting a summary.",
                "tool": "summarize_interaction"
            })

        # Build summary prompt
        summary_prompt = SUMMARY_PROMPT.format(
            form_data=json.dumps(form_data, indent=2, default=str)
        )

        llm = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL,
            temperature=0.3,  # Slight creativity for natural-sounding text
            max_tokens=512,
        )

        messages = [
            SystemMessage(content="You are a professional pharmaceutical CRM documentation specialist. Write clear, concise summaries."),
            HumanMessage(content=summary_prompt)
        ]

        response = llm.invoke(messages)
        summary_text = response.content.strip()

        result = {
            "status": "success",
            "summary": summary_text,
            "message": "📋 CRM interaction summary generated successfully.",
            "tool": "summarize_interaction"
        }

        logger.info("[summarize_interaction] Summary generated successfully")
        return json.dumps(result)

    except Exception as e:
        logger.error(f"[summarize_interaction] Error: {e}")
        return json.dumps({
            "status": "error",
            "message": f"Could not generate summary: {str(e)}",
            "tool": "summarize_interaction"
        })
