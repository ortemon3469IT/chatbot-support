import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.bot.bot_service import BotService
from app.core.exceptions import SessionAccessDeniedError, SessionNotFoundError
from app.models import ChatSession, Message, Sender, User
from app.repositories.message_repository import MessageRepository
from app.repositories.session_repository import SessionRepository

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(
        self,
        session: AsyncSession,
        sessions: SessionRepository,
        messages: MessageRepository,
        bot: BotService,
    ) -> None:
        self._session = session
        self._sessions = sessions
        self._messages = messages
        self._bot = bot

    async def create_session(self, user: User) -> ChatSession:
        chat_session = ChatSession(user_id=user.id)
        await self._sessions.add(chat_session)
        await self._session.commit()
        logger.info("Chat session created: id=%s user_id=%s", chat_session.id, user.id)
        return chat_session

    async def send_message(self, user: User, session_id: UUID, text: str) -> tuple[Message, Message]:
        chat_session = await self._get_owned_session(user, session_id)
        user_message = Message(session_id=chat_session.id, sender=Sender.USER, text=text)
        bot_message = Message(session_id=chat_session.id, sender=Sender.BOT, text=self._bot.reply(text))
        await self._messages.add_all([user_message, bot_message])
        await self._session.commit()
        return user_message, bot_message

    async def get_history(self, user: User, session_id: UUID) -> list[Message]:
        chat_session = await self._get_owned_session(user, session_id)
        return await self._messages.list_for_session(chat_session.id)

    async def _get_owned_session(self, user: User, session_id: UUID) -> ChatSession:
        chat_session = await self._sessions.get(session_id)
        if chat_session is None:
            raise SessionNotFoundError()
        if chat_session.user_id != user.id:
            logger.warning("Foreign session access: session_id=%s user_id=%s", session_id, user.id)
            raise SessionAccessDeniedError()
        return chat_session
