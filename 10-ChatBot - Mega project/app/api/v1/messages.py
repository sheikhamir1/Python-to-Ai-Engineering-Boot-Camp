"""Message routes (list + send)."""
from uuid import UUID

from fastapi import APIRouter, HTTPException, status

from app.api.dependencies import CurrentUser, DBSession
from app.core.logging import get_logger
from app.integrations.groq_client import GroqError
from app.schemas.message import (
    MessageList,
    MessageOut,
    SendMessageRequest,
    SendMessageResponse,
)
from app.services.chat_service import ChatService

logger = get_logger(__name__)
router = APIRouter(tags=["messages"])


@router.get(
    "/conversations/{conversation_id}/messages",
    response_model=MessageList,
)
def list_messages(
    conversation_id: UUID, current_user: CurrentUser, db: DBSession
) -> MessageList:
    try:
        items = ChatService(db).list_messages(current_user, conversation_id)
    except Exception as e:
        # ConversationService.get raises ConversationNotFound; map to 404
        if e.__class__.__name__ == "ConversationNotFound":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
        raise
    return MessageList(
        items=[MessageOut.model_validate(m) for m in items],
        total=len(items),
    )


@router.post(
    "/conversations/{conversation_id}/messages",
    response_model=SendMessageResponse,
)
def send_message(
    conversation_id: UUID,
    payload: SendMessageRequest,
    current_user: CurrentUser,
    db: DBSession,
) -> SendMessageResponse:
    content = payload.trimmed
    if not content:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Message cannot be empty",
        )

    service = ChatService(db)
    try:
        user_msg, assistant_msg = service.send_message(current_user, conversation_id, content)
    except Exception as e:
        if e.__class__.__name__ == "ConversationNotFound":
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
        if isinstance(e, GroqError):
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="The AI provider is unavailable. Please try again.",
            )
        logger.exception("Unexpected error while sending message")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Something went wrong. Please try again.",
        )

    return SendMessageResponse(
        user_message=MessageOut.model_validate(user_msg),
        assistant_message=MessageOut.model_validate(assistant_msg),
    )