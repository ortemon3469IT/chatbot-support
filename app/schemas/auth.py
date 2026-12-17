from datetime import datetime
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, ConfigDict, StringConstraints, field_validator

from app.core.limits import (
    PASSWORD_MAX_BYTES,
    PASSWORD_MIN_LENGTH,
    USERNAME_MAX_LENGTH,
    USERNAME_MIN_LENGTH,
    USERNAME_PATTERN,
)


def _normalize_username(value: object) -> object:
    if isinstance(value, str):
        return value.strip().lower()
    return value


Username = Annotated[
    str,
    BeforeValidator(_normalize_username),
    StringConstraints(
        min_length=USERNAME_MIN_LENGTH,
        max_length=USERNAME_MAX_LENGTH,
        pattern=USERNAME_PATTERN,
    ),
]


def _check_password_bytes(password: str) -> str:
    if len(password.encode("utf-8")) > PASSWORD_MAX_BYTES:
        raise ValueError(f"Password must not exceed {PASSWORD_MAX_BYTES} bytes")
    return password


class UserCreate(BaseModel):
    username: Username
    password: Annotated[str, StringConstraints(min_length=PASSWORD_MIN_LENGTH)]

    _validate_password = field_validator("password")(_check_password_bytes)


class UserLogin(BaseModel):
    username: Annotated[str, BeforeValidator(_normalize_username), StringConstraints(min_length=1)]
    password: Annotated[str, StringConstraints(min_length=1)]

    _validate_password = field_validator("password")(_check_password_bytes)


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
