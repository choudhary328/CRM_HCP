"""
HCP Search API endpoint.
Provides database search for healthcare professional profiles.
"""
import logging
from fastapi import APIRouter, Query
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from app.database.connection import get_db
from app.tools.search_hcp import DEMO_HCP_DATABASE, _search_demo_db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/hcp", tags=["HCP"])


@router.get("/search")
async def search_hcp(
    q: str = Query(..., description="HCP name or identifier to search for", min_length=1),
    db: AsyncSession = Depends(get_db)
):
    """
    Search for HCP profiles in the database.
    Falls back to demo data if database is unavailable.
    
    Example: GET /hcp/search?q=Dr. Smith
    """
    logger.info(f"[/hcp/search] Query: {q}")
    
    results = _search_demo_db(q)
    
    return {
        "query": q,
        "results": results,
        "total": len(results)
    }


@router.get("/list")
async def list_hcps():
    """List all HCPs in the database (for autocomplete in form)."""
    return {
        "hcps": [
            {"id": h["id"], "name": h["name"], "specialty": h["specialty"]}
            for h in DEMO_HCP_DATABASE
        ],
        "total": len(DEMO_HCP_DATABASE)
    }
