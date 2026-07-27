"""
Tool 2: edit_interaction
Applies targeted corrections to the current CRM form without affecting unchanged fields.
Uses InjectedState to access the current form data from LangGraph state.
"""
import json
import logging
from typing import Annotated, Optional
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import InjectedState

from app.core.config import settings
from app.prompts.system_prompt import EDIT_PROMPT

logger = logging.getLogger(__name__)


@tool("edit_interaction")
def edit_interaction(
    correction_message: str,
    state: Annotated[dict, InjectedState]
) -> str:
    """
    Edit specific fields in the current HCP interaction form based on user corrections.
    ONLY modifies the explicitly mentioned fields, preserving all other data.

    Use this tool when the user wants to correct or update specific fields.

    Args:
        correction_message: Natural language description of what to change.
            Example: "Sorry, the doctor name should be Dr. John and sentiment was negative."
        state: Current LangGraph state (auto-injected, do not provide).

    Returns:
        JSON string with only the changed fields (patch) and a confirmation message.
    """
    try:
        # Get current form data from injected state
        current_form_data = state.get("form_data", {})
        logger.info(f"[edit_interaction] Correction: {correction_message[:100]}...")
        logger.info(f"[edit_interaction] Current form: {json.dumps(current_form_data)[:200]}")

        # Build edit prompt with current form context
        edit_prompt = EDIT_PROMPT.format(
            current_form_data=json.dumps(current_form_data, indent=2, default=str),
            correction_message=correction_message
        )

        # Call Groq for targeted edit
        llm = ChatGroq(
            api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL,
            temperature=0,
            max_tokens=512,
        )
        
        messages = [
            SystemMessage(content="You are a JSON editor. Return ONLY the fields to change as valid JSON, no markdown."),
            HumanMessage(content=edit_prompt)
        ]

        response = llm.invoke(messages)
        raw_content = response.content.strip()

        # Clean markdown if present
        if raw_content.startswith("```"):
            lines = raw_content.split("\n")
            raw_content = "\n".join(lines[1:-1])

        # Parse the patch
        patch_data = json.loads(raw_content)
        
        # Validate patch fields
        valid_fields = {
            "hcp_name", "interaction_type", "interaction_date", "interaction_time",
            "attendees", "topics_discussed", "materials_shared", "samples_distributed",
            "sentiment", "outcomes", "follow_up_actions"
        }
        cleaned_patch = {k: v for k, v in patch_data.items() if k in valid_fields}

        # Merge patch with current form data
        updated_form_data = {**current_form_data, **cleaned_patch}

        changed_fields = list(cleaned_patch.keys())
        
        result = {
            "status": "success",
            "form_data": updated_form_data,
            "patch": cleaned_patch,
            "changed_fields": changed_fields,
            "is_patch": True,
            "message": f"✏️ Updated fields: {', '.join(changed_fields)}",
            "tool": "edit_interaction"
        }

        logger.info(f"[edit_interaction] Updated fields: {changed_fields}")
        return json.dumps(result)

    except json.JSONDecodeError as e:
        logger.error(f"[edit_interaction] JSON parse error: {e}")
        return json.dumps({
            "status": "error",
            "message": "Could not parse the correction. Please specify which fields to change and their new values.",
            "tool": "edit_interaction"
        })
    except Exception as e:
        logger.error(f"[edit_interaction] Error: {e}")
        return json.dumps({
            "status": "error",
            "message": f"An error occurred while editing: {str(e)}",
            "tool": "edit_interaction"
        })
