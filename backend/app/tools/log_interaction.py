"""
Tool 1: log_interaction
Extracts HCP interaction details from natural language and populates the CRM form.
"""
import json
import logging
from datetime import date
from typing import Optional
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage

from app.core.config import settings
from app.prompts.system_prompt import EXTRACTION_PROMPT

logger = logging.getLogger(__name__)


def _get_extractor_llm() -> ChatGroq:
    """Instantiate the Groq LLM used for field extraction."""
    return ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=settings.GROQ_MODEL,
        temperature=0,  # Deterministic extraction
        max_tokens=1024,
    )


@tool("log_interaction")
def log_interaction(natural_language_input: str) -> str:
    """
    Log a new HCP (Healthcare Professional) interaction by extracting details
    from natural language description.

    Use this tool when the user describes meeting, visiting, or contacting an HCP.
    Extracts: HCP name, date, time, topics, sentiment, materials shared, 
    samples distributed, outcomes, and follow-up actions.

    Args:
        natural_language_input: Natural language description of the HCP interaction.
            Example: "Today I met Dr. Smith. We discussed Product X effectiveness.
                     The meeting was positive and brochures were shared."

    Returns:
        JSON string with extracted form data and a success message.
    """
    try:
        today = date.today().isoformat()
        logger.info(f"[log_interaction] Processing: {natural_language_input[:100]}...")

        # Build extraction prompt
        extraction_prompt = EXTRACTION_PROMPT.format(
            today_date=today,
            user_message=natural_language_input
        )

        # Call Groq for structured extraction
        llm = _get_extractor_llm()
        messages = [
            SystemMessage(content="You are a JSON extraction specialist. Return ONLY valid JSON, no markdown."),
            HumanMessage(content=extraction_prompt)
        ]
        
        response = llm.invoke(messages)
        raw_content = response.content.strip()
        
        # Clean any markdown code blocks if present
        if raw_content.startswith("```"):
            lines = raw_content.split("\n")
            raw_content = "\n".join(lines[1:-1])

        # Parse the extracted JSON
        extracted_data = json.loads(raw_content)
        
        # Validate and clean the output
        cleaned_data = _validate_and_clean(extracted_data)

        result = {
            "status": "success",
            "form_data": cleaned_data,
            "message": f"✅ Interaction logged successfully. Extracted {_count_populated_fields(cleaned_data)} fields.",
            "tool": "log_interaction"
        }
        
        logger.info(f"[log_interaction] Success: {result['message']}")
        return json.dumps(result)

    except json.JSONDecodeError as e:
        logger.error(f"[log_interaction] JSON parse error: {e}")
        return json.dumps({
            "status": "error",
            "message": f"Could not extract structured data from your message. Please provide more details about the interaction.",
            "tool": "log_interaction"
        })
    except Exception as e:
        logger.error(f"[log_interaction] Unexpected error: {e}")
        return json.dumps({
            "status": "error",
            "message": f"An error occurred while logging the interaction: {str(e)}",
            "tool": "log_interaction"
        })


def _validate_and_clean(data: dict) -> dict:
    """
    Validate and clean extracted data.
    Ensures types are correct and values are within allowed ranges.
    """
    valid_sentiment = {"positive", "neutral", "negative"}
    valid_interaction_types = {"Meeting", "Phone Call", "Email", "Video Call", "Conference"}

    cleaned = {
        "hcp_name": _clean_string(data.get("hcp_name")),
        "interaction_type": data.get("interaction_type", "Meeting") 
                           if data.get("interaction_type") in valid_interaction_types 
                           else "Meeting",
        "interaction_date": _clean_date(data.get("interaction_date")),
        "interaction_time": _clean_time(data.get("interaction_time")),
        "attendees": _clean_list(data.get("attendees")),
        "topics_discussed": _clean_string(data.get("topics_discussed")),
        "materials_shared": _clean_list(data.get("materials_shared")),
        "samples_distributed": _clean_list(data.get("samples_distributed")),
        "sentiment": data.get("sentiment") if data.get("sentiment") in valid_sentiment else None,
        "outcomes": _clean_string(data.get("outcomes")),
        "follow_up_actions": _clean_string(data.get("follow_up_actions")),
    }
    return cleaned


def _clean_string(value) -> Optional[str]:
    if value is None or value == "" or value == "null":
        return None
    return str(value).strip()


def _clean_date(value) -> Optional[str]:
    if not value:
        return date.today().isoformat()
    try:
        # Validate date format
        from datetime import datetime
        datetime.strptime(str(value), "%Y-%m-%d")
        return str(value)
    except ValueError:
        return date.today().isoformat()


def _clean_time(value) -> Optional[str]:
    if not value:
        return None
    try:
        from datetime import datetime
        # Try HH:MM format
        if len(str(value)) == 5:
            datetime.strptime(str(value), "%H:%M")
            return str(value)
        return None
    except ValueError:
        return None


def _clean_list(value) -> list:
    if not value:
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if item]
    if isinstance(value, str):
        return [value.strip()] if value.strip() else []
    return []


def _count_populated_fields(data: dict) -> int:
    """Count non-null, non-empty fields."""
    count = 0
    for v in data.values():
        if v is not None and v != [] and v != "":
            count += 1
    return count
