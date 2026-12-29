from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.conversation import Conversation
from app.models.project import Project
from app.models.user import User
from app.schemas.conversation import ConversationCreate, ConversationRead
from app.schemas.message import MessageRead
from app.services.conversation_service import ConversationService

router = APIRouter()


def _get_owned_project(project_id: UUID, current_user: User, db: Session) -> Project:
    project = db.get(Project, project_id)
    if not project or project.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    return project


def _get_owned_conversation(
    project_id: UUID,
    conversation_id: str,
    current_user: User,
    service: ConversationService,
) -> Conversation:
    conversation = service.get_conversation(conversation_id=conversation_id)
    if not conversation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found.")
    if conversation.project_id != project_id or conversation.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied.")
    return conversation


@router.get("/", response_model=list[ConversationRead])
def list_conversations(
    project_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[ConversationRead]:
    _get_owned_project(project_id, current_user, db)
    service = ConversationService(db)
    conversations = service.list_conversations(project_id=project_id)
    return [ConversationRead.model_validate(c) for c in conversations]


@router.post("/", response_model=ConversationRead)
def create_conversation(
    project_id: UUID,
    data: ConversationCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ConversationRead:
    _get_owned_project(project_id, current_user, db)
    service = ConversationService(db)
    conversation = service.create_conversation(
        project_id=project_id,
        user_id=current_user.id,
        title=data.title,
    )
    db.commit()
    db.refresh(conversation)
    return ConversationRead.model_validate(conversation)


@router.get("/{conversation_id}", response_model=ConversationRead)
def get_conversation(
    project_id: UUID,
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ConversationRead:
    service = ConversationService(db)
    conversation = _get_owned_conversation(project_id, conversation_id, current_user, service)
    return ConversationRead.model_validate(conversation)


@router.get("/{conversation_id}/messages", response_model=list[MessageRead])
def get_messages(
    project_id: UUID,
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[MessageRead]:
    service = ConversationService(db)
    _get_owned_conversation(project_id, conversation_id, current_user, service)
    messages = service.get_messages(conversation_id=conversation_id)
    return [MessageRead.model_validate(m) for m in messages]


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    project_id: UUID,
    conversation_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    service = ConversationService(db)
    conversation = _get_owned_conversation(project_id, conversation_id, current_user, service)
    db.delete(conversation)
    db.commit()
