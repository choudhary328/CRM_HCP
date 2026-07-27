"""
Interaction CRUD API endpoints.
Handles saving, retrieving, and updating interaction records in PostgreSQL.
"""
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database.connection import get_db
from app.models.interaction import Interaction
from app.schemas.interaction import InteractionCreate, InteractionUpdate, InteractionResponse, FormData

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/interaction", tags=["Interactions"])


def _form_to_model(form_data: FormData) -> dict:
    """Convert FormData Pydantic model to Interaction model fields."""
    from datetime import date, time
    
    data = {}
    fd = form_data.model_dump()
    
    data["hcp_name"] = fd.get("hcp_name")
    data["interaction_type"] = fd.get("interaction_type")
    data["topics_discussed"] = fd.get("topics_discussed")
    data["sentiment"] = fd.get("sentiment")
    data["outcomes"] = fd.get("outcomes")
    data["follow_up_actions"] = fd.get("follow_up_actions")
    data["attendees"] = fd.get("attendees") or []
    data["materials_shared"] = fd.get("materials_shared") or []
    data["samples_distributed"] = fd.get("samples_distributed") or []
    
    # Parse date
    if fd.get("interaction_date"):
        try:
            data["interaction_date"] = date.fromisoformat(fd["interaction_date"])
        except ValueError:
            data["interaction_date"] = None
    
    # Parse time
    if fd.get("interaction_time"):
        try:
            t = fd["interaction_time"]
            parts = t.split(":")
            data["interaction_time"] = time(int(parts[0]), int(parts[1]))
        except (ValueError, IndexError):
            data["interaction_time"] = None
    
    return data


def _model_to_form(interaction: Interaction) -> FormData:
    """Convert Interaction ORM model to FormData Pydantic schema."""
    return FormData(
        hcp_name=interaction.hcp_name,
        interaction_type=interaction.interaction_type,
        interaction_date=str(interaction.interaction_date) if interaction.interaction_date else None,
        interaction_time=str(interaction.interaction_time)[:5] if interaction.interaction_time else None,
        attendees=interaction.attendees or [],
        topics_discussed=interaction.topics_discussed,
        materials_shared=interaction.materials_shared or [],
        samples_distributed=interaction.samples_distributed or [],
        sentiment=interaction.sentiment,
        outcomes=interaction.outcomes,
        follow_up_actions=interaction.follow_up_actions,
    )


@router.post("/", response_model=InteractionResponse, status_code=201)
async def create_interaction(
    payload: InteractionCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Save a new HCP interaction to the database.
    Called after the AI assistant has populated the form.
    """
    try:
        model_data = _form_to_model(payload.form_data)
        interaction = Interaction(**model_data)
        db.add(interaction)
        await db.flush()
        await db.refresh(interaction)
        
        logger.info(f"[create_interaction] Created interaction ID={interaction.id}")
        
        return InteractionResponse(
            id=interaction.id,
            form_data=_model_to_form(interaction),
            created_at=interaction.created_at
        )
    except Exception as e:
        logger.error(f"[create_interaction] Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{interaction_id}", response_model=InteractionResponse)
async def get_interaction(
    interaction_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Retrieve a specific interaction by ID."""
    result = await db.execute(select(Interaction).where(Interaction.id == interaction_id))
    interaction = result.scalar_one_or_none()
    
    if not interaction:
        raise HTTPException(status_code=404, detail=f"Interaction {interaction_id} not found")
    
    return InteractionResponse(
        id=interaction.id,
        form_data=_model_to_form(interaction),
        created_at=interaction.created_at
    )


@router.put("/{interaction_id}", response_model=InteractionResponse)
async def update_interaction(
    interaction_id: int,
    payload: InteractionUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Update an existing interaction (partial update supported).
    Called when the AI assistant uses the edit_interaction tool.
    """
    result = await db.execute(select(Interaction).where(Interaction.id == interaction_id))
    interaction = result.scalar_one_or_none()
    
    if not interaction:
        raise HTTPException(status_code=404, detail=f"Interaction {interaction_id} not found")
    
    model_data = _form_to_model(payload.form_data)
    for key, value in model_data.items():
        if value is not None:
            setattr(interaction, key, value)
    
    await db.flush()
    await db.refresh(interaction)
    
    logger.info(f"[update_interaction] Updated interaction ID={interaction_id}")
    
    return InteractionResponse(
        id=interaction.id,
        form_data=_model_to_form(interaction),
        created_at=interaction.created_at
    )
