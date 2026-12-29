import logging
from typing import Iterator, Optional, Tuple

from sqlalchemy.orm import Session

from app.llm.generator import generate_answer, stream_answer
from app.models.conversation import Conversation
from app.models.message import MessageRole
from app.services.conversation_service import ConversationService
from app.services.search_service import SearchService

logger = logging.getLogger("ai_codebase_investigator")


def _parse_sse_block(block: str) -> Tuple[Optional[str], str]:
    """Split one SSE block into (event_name, data).

    Per the SSE spec a block may contain multiple ``data:`` lines, which the
    client must join with newlines. Returns (None, data) when no event field
    is present.
    """
    event: Optional[str] = None
    data_lines: list[str] = []
    for line in block.splitlines():
        if line.startswith("event:"):
            event = line[len("event:"):].strip()
        elif line.startswith("data:"):
            value = line[len("data:"):]
            if value.startswith(" "):
                value = value[1:]
            data_lines.append(value)
    return event, "\n".join(data_lines)


class ChatService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.conversation_service = ConversationService(db)
        self.search_service = SearchService(db)

    def _get_project_id(self, conversation_id: str) -> str | None:
        conversation = self.db.get(Conversation, conversation_id)
        if not conversation:
            logger.warning("conversation not found: %s", conversation_id)
            return None
        return str(conversation.project_id)

    def chat(self, conversation_id: str, message_content: str) -> dict:
        self.conversation_service.add_message(
            conversation_id=conversation_id,
            role=MessageRole.user,
            content=message_content,
        )
        project_id = self._get_project_id(conversation_id)
        chunks = self.search_service.search_code(query=message_content, project_id=project_id)
        result = generate_answer(question=message_content, chunks=chunks)
        assistant_message = self.conversation_service.add_message(
            conversation_id=conversation_id,
            role=MessageRole.assistant,
            content=result["answer"],
        )
        self.db.commit()
        return {
            "conversation_id": conversation_id,
            "message": assistant_message.content,
            "sources": result["sources"],
        }

    def stream_chat(self, conversation_id: str, message_content: str) -> Iterator[str]:
        self.conversation_service.add_message(
            conversation_id=conversation_id,
            role=MessageRole.user,
            content=message_content,
        )
        # Persist the user message up-front so it survives a client disconnect.
        self.db.commit()

        project_id = self._get_project_id(conversation_id)
        chunks = self.search_service.search_code(query=message_content, project_id=project_id)

        def _events() -> Iterator[str]:
            full_answer: list[str] = []
            for block in stream_answer(question=message_content, chunks=chunks):
                event, data = _parse_sse_block(block)
                if event in ("sources", "done") or data == "[DONE]":
                    yield block
                    continue
                full_answer.append(data)
                yield block
            self.conversation_service.add_message(
                conversation_id=conversation_id,
                role=MessageRole.assistant,
                content="".join(full_answer),
            )
            self.db.commit()

        return _events()
