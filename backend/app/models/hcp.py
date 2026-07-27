"""HCP (Healthcare Professional) SQLAlchemy model."""
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database.connection import Base


class HCP(Base):
    """
    Healthcare Professional entity.
    Stores profile information for doctors, specialists, etc.
    """
    __tablename__ = "hcp"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False, index=True)
    specialty = Column(String(255), nullable=True)
    hospital = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True, unique=True)
    phone = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationship to interactions
    interactions = relationship("Interaction", back_populates="hcp", lazy="select")

    def __repr__(self) -> str:
        return f"<HCP id={self.id} name={self.name!r} specialty={self.specialty!r}>"
