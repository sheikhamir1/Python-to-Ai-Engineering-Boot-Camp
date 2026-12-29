import logging
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.conversation import Conversation
from app.models.project import Project
from app.models.user import User
from app.schemas.message import ChatRequest
from app.services.chat_service import ChatService

logger = logging.getLogger("ai_codebase_investigator")

router = APIRouter()

_STREAM_HEADERS = {
    "Cache-Control": "no-cache",
    "X-Accel-Buffering": "no",
}


def _get_owned_conversation(
    project_id: UUID,
    conversation_id: UUID,
    current_user: User,
    db: Session,
) -> Conversation:
    project = db.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    conversation = db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    ).scalar_one_or_none()
    if not conversation or conversation.project_id != project_id or conversation.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    return conversation


@router.post("/", response_model=dict)
def chat(
    project_id: UUID,
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> dict:
    conversation = _get_owned_conversation(project_id, data.conversation_id, current_user, db)
    chat_service = ChatService(db)
    result = chat_service.chat(conversation_id=str(conversation.id), message_content=data.content.strip())
    return result


@router.post("/stream")
def stream_chat(
    project_id: UUID,
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversation = _get_owned_conversation(project_id, data.conversation_id, current_user, db)
    chat_service = ChatService(db)
    return StreamingResponse(
        chat_service.stream_chat(conversation_id=str(conversation.id), message_content=data.content.strip()),
        media_type="text/event-stream",
        headers=_STREAM_HEADERS,
    )
