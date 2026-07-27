"""Chat History SQLAlchemy model."""
from sqlalchemy import Column, Integer, Text, String, DateTime, JSON
from sqlalchemy.sql import func
from app.database.connection import Base


class ChatHistory(Base):
    """
    Stores conversation history between user and AI assistant.
    Includes tool usage metadata for audit trails.
    """
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(100), nullable=True, index=True)
    user_message = Column(Text, nullable=False)
    assistant_message = Column(Text, nullable=True)
    tool_used = Column(String(100), nullable=True)
    tool_input = Column(JSON, nullable=True)
    tool_output = Column(JSON, nullable=True)
    form_data_snapshot = Column(JSON, nullable=True)  # Snapshot of form data at time of interaction
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    def __repr__(self) -> str:
        return f"<ChatHistory id={self.id} tool_used={self.tool_used!r}>"
