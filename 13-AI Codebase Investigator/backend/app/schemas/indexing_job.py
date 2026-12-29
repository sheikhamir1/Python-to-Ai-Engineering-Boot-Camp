from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.models.indexing_job import IndexingJobStatus
class IndexingJobBase(BaseModel):
    status: IndexingJobStatus = IndexingJobStatus.queued
    files_total: Optional[int] = Field(None, ge=0)
    files_processed: Optional[int] = Field(None, ge=0)
    chunks_created: Optional[int] = Field(None, ge=0)
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
class IndexingJobCreate(IndexingJobBase):
    repository_id: UUID
class IndexingJobUpdate(BaseModel):
    status: Optional[IndexingJobStatus] = None
    files_total: Optional[int] = Field(None, ge=0)
    files_processed: Optional[int] = Field(None, ge=0)
    chunks_created: Optional[int] = Field(None, ge=0)
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
class IndexingJobRead(IndexingJobBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    repository_id: UUID
    created_at: datetime