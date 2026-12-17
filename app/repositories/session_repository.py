from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ChatSession


class SessionRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, session_id: UUID) -> ChatSession | None:
        return await self._session.get(ChatSession, session_id)

    async def add(self, chat_session: ChatSession) -> None:
        self._session.add(chat_session)
        await self._session.flush()
