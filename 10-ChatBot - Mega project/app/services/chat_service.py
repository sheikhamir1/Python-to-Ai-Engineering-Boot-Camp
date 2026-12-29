"""Chat business logic: history management + AI orchestration."""
from typing import List
from uuid import UUID

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.logging import get_logger
from app.db.models.conversation import Conversation
from app.db.models.message import Message
from app.db.models.user import User
from app.integrations.groq_client import GroqClient, GroqError
from app.services.conversation_service import ConversationNotFound, ConversationService

settings = get_settings()
logger = get_logger(__name__)

SYSTEM_PROMPT = (
    "You are a helpful, concise AI assistant. Answer the user's questions clearly. "
    "Use Markdown when it improves readability (especially for code, lists, and tables)."
)


class ChatService:
    def __init__(self, db: Session, groq: GroqClient | None = None) -> None:
        self.db = db
        self.groq = groq or GroqClient()

    # ---- helpers ----
    @staticmethod
    def _build_history(messages: List[Message], max_messages: int) -> List[dict]:
        recent = messages[-max_messages:] if len(messages) > max_messages else messages
        return [{"role": m.role, "content": m.content} for m in recent]

    def _load_conversation(self, user: User, conversation_id: UUID) -> Conversation:
        try:
            return ConversationService(self.db).get(user, conversation_id)
        except ConversationNotFound as e:
            raise e

    # ---- public ----
    def list_messages(self, user: User, conversation_id: UUID) -> List[Message]:
        convo = self._load_conversation(user, conversation_id)
        return list(convo.messages)

    def send_message(self, user: User, conversation_id: UUID, content: str) -> tuple[Message, Message]:
        convo = self._load_conversation(user, conversation_id)

        # 1. Persist user message
        user_msg = Message(
            conversation_id=convo.id,
            role="user",
            content=content,
        )
        self.db.add(user_msg)
        self.db.commit()
        self.db.refresh(user_msg)

        # 2. Build context
        history = self._build_history(convo.messages, settings.MAX_CONTEXT_MESSAGES)
        groq_messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history]

        # 3. Call provider
        try:
            assistant_text = self.groq.generate(groq_messages, model=self.groq.model)
        except GroqError as e:
            # Roll back? User message is already committed; we keep it and surface the error.
            logger.warning("Groq failure for convo %s: %s", convo.id, e)
            raise

        if not assistant_text:
            assistant_text = "(empty response from AI)"

        # 4. Persist assistant message
        assistant_msg = Message(
            conversation_id=convo.id,
            role="assistant",
            content=assistant_text,
            model=self.groq.model,
        )
        self.db.add(assistant_msg)

        # 5. Touch conversation timestamp so it bubbles up
        convo.title = convo.title  # no-op but forces SQLAlchemy awareness if needed
        self.db.commit()
        self.db.refresh(assistant_msg)
        self.db.refresh(convo)
        return user_msg, assistant_msg