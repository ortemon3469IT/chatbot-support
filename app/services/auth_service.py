import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import InvalidCredentialsError, InvalidTokenError, UsernameTakenError
from app.core.security import TokenManager, hash_password, verify_password
from app.models import User
from app.repositories.user_repository import UserRepository

logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, session: AsyncSession, users: UserRepository, tokens: TokenManager) -> None:
        self._session = session
        self._users = users
        self._tokens = tokens

    async def register(self, username: str, password: str) -> User:
        if await self._users.get_by_username(username) is not None:
            raise UsernameTakenError()

        user = User(username=username, password_hash=await hash_password(password))
        try:
            await self._users.add(user)
            await self._session.commit()
        except IntegrityError as error:
            await self._session.rollback()
            raise UsernameTakenError() from error

        logger.info("User registered: id=%s username=%s", user.id, user.username)
        return user

    async def login(self, username: str, password: str) -> str:
        user = await self._users.get_by_username(username)
        if user is None or not await verify_password(password, user.password_hash):
            logger.warning("Failed login attempt: username=%s", username)
            raise InvalidCredentialsError()

        logger.info("User logged in: id=%s", user.id)
        return self._tokens.create_access_token(user.id)

    async def get_user_from_token(self, token: str) -> User:
        user_id = self._tokens.read_user_id(token)
        user = await self._users.get_by_id(user_id)
        if user is None:
            raise InvalidTokenError()
        return user
