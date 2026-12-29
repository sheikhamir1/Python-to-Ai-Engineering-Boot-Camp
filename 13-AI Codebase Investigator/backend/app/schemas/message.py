from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
from app.models.message import MessageRole
class MessageBase(BaseModel):
    role: MessageRole
    content: str
class MessageCreate(MessageBase):
    conversation_id: UUID
class ChatRequest(BaseModel):
    conversation_id: UUID
    content: str
class MessageRead(MessageBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    conversation_id: UUID
    created_at: datetime