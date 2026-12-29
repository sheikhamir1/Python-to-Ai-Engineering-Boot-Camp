"""Conversation routes."""
from typing import List
from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUser, DBSession
from app.schemas.conversation import (
    ConversationCreate,
    ConversationList,
    ConversationOut,
    ConversationUpdate,
)
from app.services.conversation_service import (
    ConversationNotFound,
    ConversationService,
)

router = APIRouter(prefix="/conversations", tags=["conversations"])


@router.get("", response_model=ConversationList)
def list_conversations(current_user: CurrentUser, db: DBSession) -> ConversationList:
    items = ConversationService(db).list_for_user(current_user)
    return ConversationList(items=[ConversationOut.model_validate(i) for i in items], total=len(items))


@router.post("", response_model=ConversationOut, status_code=status.HTTP_201_CREATED)
def create_conversation(
    payload: ConversationCreate, current_user: CurrentUser, db: DBSession
) -> ConversationOut:
    convo = ConversationService(db).create(current_user, payload.title)
    return ConversationOut.model_validate(convo)


@router.get("/{conversation_id}", response_model=ConversationOut)
def get_conversation(
    conversation_id: UUID, current_user: CurrentUser, db: DBSession
) -> ConversationOut:
    try:
        convo = ConversationService(db).get(current_user, conversation_id)
    except ConversationNotFound as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return ConversationOut.model_validate(convo)


@router.patch("/{conversation_id}", response_model=ConversationOut)
def rename_conversation(
    conversation_id: UUID,
    payload: ConversationUpdate,
    current_user: CurrentUser,
    db: DBSession,
) -> ConversationOut:
    try:
        convo = ConversationService(db).rename(current_user, conversation_id, payload.title)
    except ConversationNotFound as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
    return ConversationOut.model_validate(convo)


@router.delete("/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(
    conversation_id: UUID, current_user: CurrentUser, db: DBSession
) -> None:
    try:
        ConversationService(db).delete(current_user, conversation_id)
    except ConversationNotFound as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))