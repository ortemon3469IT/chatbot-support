from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.bot_service import BotService
from app.core.exceptions import InvalidTokenError
from app.core.security import TokenManager
from app.models import User
from app.repositories.message_repository import MessageRepository
from app.repositories.session_repository import SessionRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.chat_service import ChatService

bearer_scheme = HTTPBearer(auto_error=False)


async def get_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    async with request.app.state.database.session_factory() as session:
        yield session


def get_token_manager(request: Request) -> TokenManager:
    return request.app.state.token_manager


def get_bot_service(request: Request) -> BotService:
    return request.app.state.bot_service


DbSession = Annotated[AsyncSession, Depends(get_db_session)]
TokenManagerDep = Annotated[TokenManager, Depends(get_token_manager)]
BotServiceDep = Annotated[BotService, Depends(get_bot_service)]


def get_auth_service(session: DbSession, tokens: TokenManagerDep) -> AuthService:
    return AuthService(session, UserRepository(session), tokens)


def get_chat_service(session: DbSession, bot: BotServiceDep) -> ChatService:
    return ChatService(session, SessionRepository(session), MessageRepository(session), bot)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    auth_service: AuthServiceDep,
) -> User:
    if credentials is None:
        raise InvalidTokenError()
    return await auth_service.get_user_from_token(credentials.credentials)


CurrentUser = Annotated[User, Depends(get_current_user)]
