import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, String, Text, JSON
from sqlalchemy.dialects.postgresql import UUID as PG_UUID

from app.database import Base


def _utcnow():
    return datetime.now(timezone.utc)


class Resource(Base):
    __tablename__ = "resources"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(500), nullable=False)
    source_url = Column(String(2048), nullable=True)
    resource_type = Column(String(50), nullable=False, default="other")
    category = Column(String(200), nullable=True)
    tags = Column(JSON, nullable=True, default=list)
    status = Column(String(50), nullable=False, default="to_learn")
    understanding = Column(Text, nullable=True)
    key_takeaways = Column(Text, nullable=True)
    questions = Column(Text, nullable=True)
    practical_applications = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_utcnow, onupdate=_utcnow)
    completion_date = Column(DateTime(timezone=True), nullable=True)
    obsidian_note_path = Column(String(1024), nullable=True)
