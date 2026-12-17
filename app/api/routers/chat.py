from uuid import UUID

from fastapi import APIRouter, status

from app.api.dependencies import ChatServiceDep, CurrentUser
from app.schemas.chat import ChatReply, HistoryRead, MessageCreate, MessageRead, SessionRead
from app.schemas.common import ErrorResponse

router = APIRouter(prefix="/chat", tags=["chat"])

PROTECTED_RESPONSES = {
    status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse},
    status.HTTP_403_FORBIDDEN: {"model": ErrorResponse},
    status.HTTP_404_NOT_FOUND: {"model": ErrorResponse},
}


@router.post(
    "/session",
    status_code=status.HTTP_201_CREATED,
    summary="Create a new chat session",
    responses={status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse}},
)
async def create_session(user: CurrentUser, service: ChatServiceDep) -> SessionRead:
    chat_session = await service.create_session(user)
    return SessionRead.model_validate(chat_session)


@router.post(
    "/message",
    summary="Send a message and receive the bot reply",
    responses=PROTECTED_RESPONSES,
)
async def send_message(payload: MessageCreate, user: CurrentUser, service: ChatServiceDep) -> ChatReply:
    user_message, bot_message = await service.send_message(user, payload.session_id, payload.text)
    return ChatReply(
        user_message=MessageRead.model_validate(user_message),
        bot_message=MessageRead.model_validate(bot_message),
    )


@router.get(
    "/history/{session_id}",
    summary="Get the message history of a session",
    responses=PROTECTED_RESPONSES,
)
async def get_history(session_id: UUID, user: CurrentUser, service: ChatServiceDep) -> HistoryRead:
    messages = await service.get_history(user, session_id)
    return HistoryRead(
        session_id=session_id,
        messages=[MessageRead.model_validate(message) for message in messages],
    )
