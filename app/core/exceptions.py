from fastapi import status


class AppError(Exception):
    status_code: int = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail: str = "Internal server error"
    headers: dict[str, str] | None = None

    def __init__(self, detail: str | None = None) -> None:
        self.detail = detail or self.default_detail
        super().__init__(self.detail)


class UsernameTakenError(AppError):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Username is already taken"


class InvalidCredentialsError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Invalid username or password"
    headers = {"WWW-Authenticate": "Bearer"}


class InvalidTokenError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = "Invalid or expired token"
    headers = {"WWW-Authenticate": "Bearer"}


class SessionNotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "Session not found"


class SessionAccessDeniedError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = "Access to this session is denied"
