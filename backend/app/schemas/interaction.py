"""
Pydantic schemas for HCP interactions.
Used for request/response validation and serialization.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, time, datetime


class FormData(BaseModel):
    """
    Represents the state of the HCP Interaction Form.
    All fields are optional since they may be populated incrementally via AI tools.
    """
    hcp_name: Optional[str] = Field(None, description="Full name of the Healthcare Professional")
    interaction_type: Optional[str] = Field(None, description="Type of interaction (Meeting, Call, Email, etc.)")
    interaction_date: Optional[str] = Field(None, description="Date of interaction (YYYY-MM-DD)")
    interaction_time: Optional[str] = Field(None, description="Time of interaction (HH:MM)")
    attendees: Optional[List[str]] = Field(default_factory=list, description="List of attendee names")
    topics_discussed: Optional[str] = Field(None, description="Topics covered during the interaction")
    materials_shared: Optional[List[str]] = Field(default_factory=list, description="Materials shared during meeting")
    samples_distributed: Optional[List[str]] = Field(default_factory=list, description="Product samples distributed")
    sentiment: Optional[str] = Field(None, description="Sentiment: positive | neutral | negative")
    outcomes: Optional[str] = Field(None, description="Key outcomes or agreements from the interaction")
    follow_up_actions: Optional[str] = Field(None, description="Planned follow-up actions")

    class Config:
        json_schema_extra = {
            "example": {
                "hcp_name": "Dr. Smith",
                "interaction_type": "Meeting",
                "interaction_date": "2026-07-16",
                "interaction_time": "14:30",
                "attendees": ["John Doe", "Jane Smith"],
                "topics_discussed": "Product X efficacy and safety profile",
                "materials_shared": ["Brochure", "Clinical Study"],
                "samples_distributed": ["Product X 10mg"],
                "sentiment": "positive",
                "outcomes": "Dr. Smith expressed strong interest in prescribing Product X",
                "follow_up_actions": "Schedule follow-up meeting in 2 weeks",
            }
        }


class InteractionCreate(BaseModel):
    """Schema for creating a new interaction record."""
    form_data: FormData


class InteractionUpdate(BaseModel):
    """Schema for updating an existing interaction (partial update)."""
    form_data: FormData


class InteractionResponse(BaseModel):
    """Schema for interaction response including database ID."""
    id: int
    form_data: FormData
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
