from sqlalchemy.orm import Session

from app.models.conversation import Conversation
from app.models.message import Message, MessageRole
from app.repositories.conversation_repository import ConversationRepository


class ConversationService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.conversation_repository = ConversationRepository(db)

    def create_conversation(self, project_id: str, user_id: str, title: str = "New Conversation") -> Conversation:
        return self.conversation_repository.create(
            project_id=project_id,
            user_id=user_id,
            title=title.strip() or "New Conversation",
        )

    def get_conversation(self, conversation_id: str) -> Conversation | None:
        return self.conversation_repository.get_by_id(conversation_id=conversation_id)

    def list_conversations(self, project_id: str) -> list[Conversation]:
        return self.conversation_repository.get_by_project(project_id=project_id)

    def add_message(self, conversation_id: str, role: MessageRole, content: str) -> Message:
        return self.conversation_repository.add_message(
            conversation_id=conversation_id,
            role=role,
            content=content.strip(),
        )

    def get_messages(self, conversation_id: str) -> list[Message]:
        return self.conversation_repository.get_messages(conversation_id=conversation_id)
