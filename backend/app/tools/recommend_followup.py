"""
Tool 4: recommend_followup
Generates strategic follow-up action recommendations based on HCP interaction context.
"""
import json
import logging
from typing import Annotated
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import InjectedState

from app.core.config import settings
from app.prompts.system_prompt import FOLLOWUP_PROMPT

logger = logging.getLogger(__name__)


@tool("recommend_followup")
def recommend_followup(state: Annotated[dict, InjectedState]) -> str:
    """
    Generate strategic follow-up action recommendations for the current HCP interaction.

    Use when the user asks for next steps, follow-up suggestions, or recommended actions
    after an HCP interaction.

    Args:
        state: Current LangGraph state (auto-injected, do not provide).

    Returns:
        JSON string with prioritized, actionable follow-up recommendations.
    """
    try:
        form_data = state.get("form_data", {})
        logger.info("[recommend_followup] Generating follow-up recommendations...")

        if not form_data or not any(form_data.values()):
            return json.dumps({
                "status": "error",
                "message": "No interaction data found. Please log an interaction first before requesting follow-up recommendations.",
                "tool": "recommend_followup"
            })

        # Build follow-up prompt
        followup_prompt = FOLLOWUP_PROMPT.format(
            form_data=json.dumps(form_data, indent=2, default=str)
        )

        llm = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL,
            temperature=0.4,  # Some creativity for diverse recommendations
            max_tokens=1024,
        )

        messages = [
            SystemMessage(content="You are a pharmaceutical sales strategy expert. Return ONLY a valid JSON array, no markdown."),
            HumanMessage(content=followup_prompt)
        ]

        response = llm.invoke(messages)
        raw_content = response.content.strip()

        # Clean markdown if present
        if raw_content.startswith("```"):
            lines = raw_content.split("\n")
            raw_content = "\n".join(lines[1:-1])

        # Parse recommendations
        recommendations = json.loads(raw_content)
        
        # Validate structure
        if not isinstance(recommendations, list):
            recommendations = [recommendations]

        result = {
            "status": "success",
            "recommendations": recommendations,
            "count": len(recommendations),
            "message": f"🎯 Generated {len(recommendations)} follow-up recommendations.",
            "tool": "recommend_followup"
        }

        logger.info(f"[recommend_followup] Generated {len(recommendations)} recommendations")
        return json.dumps(result)

    except json.JSONDecodeError as e:
        logger.error(f"[recommend_followup] JSON parse error: {e}")
        # Return as plain text if JSON parsing fails
        return json.dumps({
            "status": "success",
            "recommendations": [],
            "raw_text": response.content if 'response' in locals() else "",
            "message": "Follow-up recommendations generated.",
            "tool": "recommend_followup"
        })
    except Exception as e:
        logger.error(f"[recommend_followup] Error: {e}")
        return json.dumps({
            "status": "error",
            "message": f"Could not generate recommendations: {str(e)}",
            "tool": "recommend_followup"
        })
