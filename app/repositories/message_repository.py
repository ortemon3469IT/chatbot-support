from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Message


class MessageRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_all(self, messages: Sequence[Message]) -> None:
        self._session.add_all(messages)
        await self._session.flush()

    async def list_for_session(self, session_id: UUID) -> list[Message]:
        statement = select(Message).where(Message.session_id == session_id).order_by(Message.id)
        result = await self._session.execute(statement)
        return list(result.scalars().all())
