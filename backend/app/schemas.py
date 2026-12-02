from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class ResourceType(str, Enum):
    youtube = "youtube"
    article = "article"
    course = "course"
    documentation = "documentation"
    other = "other"


class ResourceStatus(str, Enum):
    to_learn = "to_learn"
    learning = "learning"
    learned = "learned"
    archived = "archived"


RESOURCE_TYPE_VALUES = {e.value for e in ResourceType}
STATUS_VALUES = {e.value for e in ResourceStatus}

STATUS_LABELS = {
    "to_learn": "To Learn",
    "learning": "Learning",
    "learned": "Learned",
    "archived": "Archived",
}


class ResourceBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    source_url: Optional[str] = None
    resource_type: ResourceType = ResourceType.other
    category: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    status: ResourceStatus = ResourceStatus.to_learn
    understanding: Optional[str] = None
    key_takeaways: Optional[str] = None
    questions: Optional[str] = None
    practical_applications: Optional[str] = None
    completion_date: Optional[datetime] = None
    obsidian_note_path: Optional[str] = None


class ResourceCreate(ResourceBase):
    pass


class ResourceUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    source_url: Optional[str] = None
    resource_type: Optional[ResourceType] = None
    category: Optional[str] = None
    tags: Optional[List[str]] = None
    status: Optional[ResourceStatus] = None
    understanding: Optional[str] = None
    key_takeaways: Optional[str] = None
    questions: Optional[str] = None
    practical_applications: Optional[str] = None
    completion_date: Optional[datetime] = None
    obsidian_note_path: Optional[str] = None


class ResourceRead(ResourceBase):
    model_config = ConfigDict(from_attributes=True)

    id: str
    created_at: datetime
    updated_at: datetime


class VaultValidationRequest(BaseModel):
    path: Optional[str] = None


class VaultValidationResponse(BaseModel):
    configured: bool
    valid: bool
    path: Optional[str] = None
    error: Optional[str] = None


class ExportResult(BaseModel):
    success: bool
    conflict: bool = False
    path: Optional[str] = None
    message: str


class StatsResponse(BaseModel):
    total: int
    by_status: dict
    by_type: dict
    today_created: int
    today_updated: int
    recent: List[ResourceRead]
