"""Message Pydantic schemas."""
from datetime import datetime
from typing import Literal, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


Role = Literal["user", "assistant", "system"]


class SendMessageRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=8000)

    @property
    def trimmed(self) -> str:
        return self.content.strip()


class MessageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    role: Role
    content: str
    model: Optional[str] = None
    created_at: datetime


class SendMessageResponse(BaseModel):
    user_message: MessageOut
    assistant_message: MessageOut


class MessageList(BaseModel):
    items: list[MessageOut]
    total: int