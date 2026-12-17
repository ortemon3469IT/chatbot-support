from datetime import datetime
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, StringConstraints

from app.core.limits import MESSAGE_MAX_LENGTH
from app.models.enums import Sender

MessageText = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=MESSAGE_MAX_LENGTH),
]


class SessionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    created_at: datetime


class MessageCreate(BaseModel):
    session_id: UUID
    text: MessageText


class MessageRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sender: Sender
    text: str
    created_at: datetime


class ChatReply(BaseModel):
    user_message: MessageRead
    bot_message: MessageRead


class HistoryRead(BaseModel):
    session_id: UUID
    messages: list[MessageRead]
