from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message, MessageRole


class ConversationRepository:
    """Data access for conversations and their messages."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, project_id, user_id, title: str = "New Conversation") -> Conversation:
        conversation = Conversation(
            project_id=project_id,
            user_id=user_id,
            title=title or "New Conversation",
        )
        self.db.add(conversation)
        self.db.flush()
        return conversation

    def get_by_id(self, conversation_id) -> Optional[Conversation]:
        return self.db.get(Conversation, conversation_id)

    def get_by_project(self, project_id) -> list[Conversation]:
        stmt = (
            select(Conversation)
            .where(Conversation.project_id == project_id)
            .order_by(Conversation.updated_at.desc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def add_message(self, conversation_id, role: MessageRole, content: str) -> Message:
        message = Message(conversation_id=conversation_id, role=role, content=content)
        self.db.add(message)
        conversation = self.db.get(Conversation, conversation_id)
        if conversation is not None:
            conversation.updated_at = datetime.now(timezone.utc)
            self.db.add(conversation)
        self.db.flush()
        return message

    def get_messages(self, conversation_id) -> list[Message]:
        stmt = (
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc(), Message.id.asc())
        )
        return list(self.db.execute(stmt).scalars().all())
