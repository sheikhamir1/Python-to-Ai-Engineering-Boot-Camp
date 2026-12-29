from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
class MessageSourceBase(BaseModel):
    file_path: str = Field(..., max_length=2000)
    start_line: int = Field(..., ge=1)
    end_line: int = Field(..., ge=1)
    relevance_score: Optional[float] = None
class MessageSourceCreate(MessageSourceBase):
    message_id: UUID
    chunk_id: Optional[UUID] = None
class MessageSourceRead(MessageSourceBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    message_id: UUID
    chunk_id: Optional[UUID] = None
    created_at: datetime