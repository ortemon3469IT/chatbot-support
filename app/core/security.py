import asyncio
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app.core.exceptions import InvalidTokenError

BCRYPT_ROUNDS = 12
TEXT_ENCODING = "utf-8"


def _hash_password(password: str) -> str:
    salt = bcrypt.gensalt(rounds=BCRYPT_ROUNDS)
    return bcrypt.hashpw(password.encode(TEXT_ENCODING), salt).decode(TEXT_ENCODING)


def _verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(TEXT_ENCODING), password_hash.encode(TEXT_ENCODING))
    except ValueError:
        return False


async def hash_password(password: str) -> str:
    return await asyncio.to_thread(_hash_password, password)


async def verify_password(password: str, password_hash: str) -> bool:
    return await asyncio.to_thread(_verify_password, password, password_hash)


class TokenManager:
    def __init__(self, secret_key: str, algorithm: str, lifetime_minutes: int) -> None:
        self._secret_key = secret_key
        self._algorithm = algorithm
        self._lifetime = timedelta(minutes=lifetime_minutes)

    def create_access_token(self, user_id: int) -> str:
        issued_at = datetime.now(timezone.utc)
        payload = {
            "sub": str(user_id),
            "iat": issued_at,
            "exp": issued_at + self._lifetime,
        }
        return jwt.encode(payload, self._secret_key, algorithm=self._algorithm)

    def read_user_id(self, token: str) -> int:
        try:
            payload = jwt.decode(
                token,
                self._secret_key,
                algorithms=[self._algorithm],
                options={"require": ["exp", "sub"]},
            )
            return int(payload["sub"])
        except (jwt.PyJWTError, ValueError) as error:
            raise InvalidTokenError() from error
