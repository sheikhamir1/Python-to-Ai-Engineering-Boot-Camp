from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.models.repository import RepositoryStatus
class RepositoryBase(BaseModel):
    url: HttpUrl = Field(..., max_length=1000)
    branch: str = Field("main", max_length=255)
    commit_hash: Optional[str] = Field(None, max_length=255)
    language: Optional[str] = Field(None, max_length=255)
    status: Optional[RepositoryStatus] = RepositoryStatus.connected
class RepositoryCreate(RepositoryBase):
    project_id: UUID
class RepositoryConnect(BaseModel):
    url: HttpUrl = Field(..., max_length=1000)
    branch: str = Field("main", max_length=255)
class RepositoryUpdate(BaseModel):
    branch: Optional[str] = Field(None, max_length=255)
    commit_hash: Optional[str] = Field(None, max_length=255)
    language: Optional[str] = Field(None, max_length=255)
    status: Optional[RepositoryStatus] = None
    index_progress: Optional[int] = Field(None, ge=0, le=100)
    last_indexed_at: Optional[datetime] = None
class RepositoryRead(RepositoryBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    project_id: UUID
    index_progress: int = Field(default=0, ge=0, le=100)
    last_indexed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime