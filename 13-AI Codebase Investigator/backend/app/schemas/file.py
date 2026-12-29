from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.models.file import FileType
class FileBase(BaseModel):
    path: str = Field(..., max_length=2000)
    language: Optional[str] = Field(None, max_length=255)
    size: int = Field(..., ge=0)
    hash: Optional[str] = Field(None, max_length=255)
    file_type: FileType = FileType.other
class FileCreate(FileBase):
    repository_id: UUID
class FileRead(FileBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    repository_id: UUID
    created_at: datetime
    updated_at: datetime
class FileContentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    path: str
    language: Optional[str] = None
    file_type: FileType
    content: str