from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
class SearchResultRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    chunk_id: str
    file_id: str
    file_path: str
    content: str
    language: str = Field("", max_length=255)
    symbol_name: Optional[str] = Field(None, max_length=255)
    symbol_type: Optional[str] = Field(None, max_length=255)
    start_line: int = Field(..., ge=1)
    end_line: int = Field(..., ge=1)
    relevance_score: Optional[float] = None
    score: Optional[float] = None
    chunk_metadata: Optional[dict] = None