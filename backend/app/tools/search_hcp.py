"""
Tool 5: search_hcp
Searches the HCP database for healthcare professional profiles and interaction history.
"""
import json
import logging
from typing import Annotated, Optional
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.prebuilt import InjectedState

from app.core.config import settings
from app.prompts.system_prompt import HCP_SEARCH_PROMPT

logger = logging.getLogger(__name__)

# ── Sample HCP Database (for demo / fallback if DB unavailable) ─────────────────
DEMO_HCP_DATABASE = [
    {
        "id": 1,
        "name": "Dr. Sarah Smith",
        "specialty": "Cardiology",
        "hospital": "City General Hospital",
        "email": "s.smith@citygeneral.com",
        "phone": "+1-555-0101",
        "notes": "Key opinion leader in cardiology. Interested in new lipid-lowering agents.",
        "previous_meetings": 4,
        "last_interaction": "2026-06-15",
        "interaction_history": [
            {"date": "2026-06-15", "type": "Meeting", "sentiment": "positive", "topics": "Product X efficacy"},
            {"date": "2026-04-20", "type": "Phone Call", "sentiment": "neutral", "topics": "Clinical trial update"},
            {"date": "2026-02-10", "type": "Meeting", "sentiment": "positive", "topics": "Patient case review"},
        ]
    },
    {
        "id": 2,
        "name": "Dr. John Williams",
        "specialty": "Internal Medicine",
        "hospital": "Metropolitan Medical Center",
        "email": "j.williams@metro-med.com",
        "phone": "+1-555-0202",
        "notes": "High-volume prescriber. Prefers data-driven discussions.",
        "previous_meetings": 6,
        "last_interaction": "2026-07-01",
        "interaction_history": [
            {"date": "2026-07-01", "type": "Meeting", "sentiment": "positive", "topics": "Product Z launch"},
            {"date": "2026-05-15", "type": "Email", "sentiment": "neutral", "topics": "Clinical study results"},
        ]
    },
    {
        "id": 3,
        "name": "Dr. Emily Johnson",
        "specialty": "Oncology",
        "hospital": "Regional Cancer Center",
        "email": "e.johnson@rcc.org",
        "phone": "+1-555-0303",
        "notes": "Specialist in targeted therapies. Active in research trials.",
        "previous_meetings": 2,
        "last_interaction": "2026-05-30",
        "interaction_history": [
            {"date": "2026-05-30", "type": "Meeting", "sentiment": "neutral", "topics": "Trial enrollment"},
        ]
    },
    {
        "id": 4,
        "name": "Dr. Michael Chen",
        "specialty": "Rheumatology",
        "hospital": "University Hospital",
        "email": "m.chen@univ-hospital.edu",
        "phone": "+1-555-0404",
        "notes": "Interested in biologic therapies. Published researcher.",
        "previous_meetings": 8,
        "last_interaction": "2026-07-10",
        "interaction_history": [
            {"date": "2026-07-10", "type": "Conference", "sentiment": "positive", "topics": "New biologic data"},
            {"date": "2026-06-01", "type": "Meeting", "sentiment": "positive", "topics": "Product B efficacy"},
        ]
    },
]


@tool("search_hcp")
def search_hcp(query: str) -> str:
    """
    Search the HCP (Healthcare Professional) database for profile information
    and interaction history.

    Use when the user asks to find, look up, or retrieve information about an HCP.

    Args:
        query: Search query containing HCP name or identifier.
            Example: "Dr. Smith", "Show Dr. Williams profile", "Find cardiologist"

    Returns:
        JSON string with HCP profile, specialty, contact info, and interaction history.
    """
    try:
        logger.info(f"[search_hcp] Searching for: {query}")

        # Extract the search name from the query
        search_name = _extract_name_from_query(query)
        
        # Search the demo database
        matches = _search_demo_db(search_name)

        if not matches:
            return json.dumps({
                "status": "not_found",
                "message": f"No HCP found matching '{search_name}'. "
                          f"Available profiles: {', '.join(h['name'] for h in DEMO_HCP_DATABASE)}",
                "tool": "search_hcp"
            })

        # Return best match
        hcp = matches[0]
        
        result = {
            "status": "success",
            "hcp": hcp,
            "message": f"👤 Found profile for {hcp['name']} — {hcp['specialty']} at {hcp['hospital']}",
            "tool": "search_hcp"
        }

        logger.info(f"[search_hcp] Found: {hcp['name']}")
        return json.dumps(result)

    except Exception as e:
        logger.error(f"[search_hcp] Error: {e}")
        return json.dumps({
            "status": "error",
            "message": f"Search error: {str(e)}",
            "tool": "search_hcp"
        })


def _extract_name_from_query(query: str) -> str:
    """
    Extract HCP name from a natural language query.
    Uses simple heuristics for speed; Groq used as fallback for complex queries.
    """
    import re
    
    # Try to find "Dr. X" pattern
    dr_pattern = re.search(r'Dr\.?\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', query, re.IGNORECASE)
    if dr_pattern:
        return f"Dr. {dr_pattern.group(1)}"
    
    # Try to find Prof. pattern
    prof_pattern = re.search(r'Prof\.?\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', query, re.IGNORECASE)
    if prof_pattern:
        return f"Prof. {prof_pattern.group(1)}"
    
    # Return the full query as fallback
    return query.strip()


def _search_demo_db(search_name: str) -> list:
    """Search the demo HCP database with fuzzy name matching."""
    search_lower = search_name.lower()
    
    # Exact match first
    exact = [h for h in DEMO_HCP_DATABASE if search_lower in h["name"].lower()]
    if exact:
        return exact
    
    # Partial word match
    search_words = search_lower.split()
    partial = [
        h for h in DEMO_HCP_DATABASE
        if any(word in h["name"].lower() for word in search_words if len(word) > 2)
    ]
    return partial
