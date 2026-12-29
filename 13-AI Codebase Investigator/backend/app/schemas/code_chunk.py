from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
class CodeChunkBase(BaseModel):
    content: str
    language: str = Field("", max_length=255)
    symbol_name: Optional[str] = Field(None, max_length=255)
    symbol_type: Optional[str] = Field(None, max_length=255)
    start_line: int = Field(..., ge=1)
    end_line: int = Field(..., ge=1)
    chunk_metadata: Optional[dict] = None
class CodeChunkCreate(CodeChunkBase):
    file_id: UUID
class CodeChunkRead(CodeChunkBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    file_id: UUID
    created_at: datetime