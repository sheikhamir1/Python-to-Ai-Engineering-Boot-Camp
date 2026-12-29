from pydantic import BaseModel, ConfigDict, Field
from typing import Optional
from datetime import datetime
from uuid import UUID
class ConversationBase(BaseModel):
    title: str = Field("New Conversation", max_length=255)
class ConversationCreate(ConversationBase):
    pass
class ConversationRead(ConversationBase):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    project_id: UUID
    user_id: UUID
    created_at: datetime
    updated_at: datetime