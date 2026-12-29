"""Conversation business logic."""

from typing import List
from uuid import UUID

from sqlalchemy.orm import Session

from app.db.models.conversation import Conversation
from app.db.models.user import User


class ConversationNotFound(Exception):
    pass


class ConversationService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_user(self, user: User) -> List[Conversation]:
        return (
            self.db.query(Conversation)
            .filter(Conversation.user_id == user.id)
            .order_by(Conversation.updated_at.desc())
            .all()
        )

    def create(self, user: User, title: str | None = None) -> Conversation:
        convo = Conversation(user_id=user.id, title=(title or "New Chat").strip() or "New Chat")
        self.db.add(convo)
        self.db.commit()
        self.db.refresh(convo)
        return convo

    def get(self, user: User, conversation_id: UUID) -> Conversation:
        convo = (
            self.db.query(Conversation)
            .filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user.id,
            )
            .first()
        )
        if convo is None:
            raise ConversationNotFound("Conversation not found")
        return convo

    def rename(self, user: User, conversation_id: UUID, title: str) -> Conversation:
        convo = self.get(user, conversation_id)
        convo.title = title.strip() or convo.title
        self.db.commit()
        self.db.refresh(convo)
        return convo

    def delete(self, user: User, conversation_id: UUID) -> None:
        convo = self.get(user, conversation_id)
        self.db.delete(convo)
        self.db.commit()

    def touch(self, conversation: Conversation) -> None:
        """Update `updated_at` to now so the sidebar reorders."""
        self.db.commit()
        self.db.refresh(conversation)