"""
Pydantic schemas for the AI chat system.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Any, Dict
from datetime import datetime
from app.schemas.interaction import FormData


class ChatRequest(BaseModel):
    """Request body for the /chat endpoint."""
    message: str = Field(..., description="User's natural language message", min_length=1)
    session_id: Optional[str] = Field(None, description="Session identifier for conversation continuity")
    current_form_data: Optional[FormData] = Field(
        default_factory=FormData,
        description="Current state of the form, needed for context-aware tools"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "message": "Today I met Dr. Smith and discussed Product X efficiency. Sentiment was positive, shared brochures.",
                "session_id": "session_123",
                "current_form_data": {}
            }
        }


class ChatHistoryItem(BaseModel):
    """Single chat history record."""
    id: int
    user_message: str
    assistant_message: Optional[str]
    tool_used: Optional[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class ToolLog(BaseModel):
    """Represents a single tool execution event."""
    tool_name: str
    status: str  # "running" | "success" | "error"
    input_summary: Optional[str] = None
    output_summary: Optional[str] = None
    timestamp: Optional[str] = None


class SSEEvent(BaseModel):
    """Structure for Server-Sent Events payload."""
    type: str  # "token" | "tool_start" | "tool_end" | "form_update" | "done" | "error"
    content: Optional[str] = None        # For token events
    tool_name: Optional[str] = None      # For tool events
    tool_input: Optional[Dict] = None    # For tool_start events
    tool_output: Optional[Any] = None    # For tool_end events
    form_data: Optional[Dict] = None     # For form_update events
    message: Optional[str] = None        # For error events
