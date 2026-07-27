"""Interaction SQLAlchemy model."""
from sqlalchemy import Column, Integer, String, Text, Date, Time, ARRAY, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.connection import Base


class Interaction(Base):
    """
    CRM Interaction record.
    Captures all details of an HCP meeting logged via AI assistant.
    """
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcp.id", ondelete="SET NULL"), nullable=True, index=True)

    # ── Core Interaction Fields ──────────────────────────────────────
    interaction_type = Column(String(100), nullable=True, default="Meeting")
    interaction_date = Column(Date, nullable=True)
    interaction_time = Column(Time, nullable=True)

    # ── Participants ─────────────────────────────────────────────────
    attendees = Column(ARRAY(String), nullable=True, default=list)

    # ── Content Fields ───────────────────────────────────────────────
    topics_discussed = Column(Text, nullable=True)
    materials_shared = Column(ARRAY(String), nullable=True, default=list)
    samples_distributed = Column(ARRAY(String), nullable=True, default=list)

    # ── Outcomes ─────────────────────────────────────────────────────
    sentiment = Column(String(50), nullable=True)  # positive | neutral | negative
    outcomes = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)

    # ── HCP Name (denormalized for quick access) ──────────────────────
    hcp_name = Column(String(255), nullable=True)

    # ── Timestamps ───────────────────────────────────────────────────
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationship
    hcp = relationship("HCP", back_populates="interactions")

    def __repr__(self) -> str:
        return f"<Interaction id={self.id} hcp_name={self.hcp_name!r} date={self.interaction_date}>"
