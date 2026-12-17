from fastapi import APIRouter, status

from app.api.dependencies import AuthServiceDep
from app.schemas.auth import TokenResponse, UserCreate, UserLogin, UserRead
from app.schemas.common import ErrorResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
    responses={status.HTTP_409_CONFLICT: {"model": ErrorResponse}},
)
async def register(payload: UserCreate, service: AuthServiceDep) -> UserRead:
    user = await service.register(payload.username, payload.password)
    return UserRead.model_validate(user)


@router.post(
    "/login",
    summary="Log in and receive a JWT access token",
    responses={status.HTTP_401_UNAUTHORIZED: {"model": ErrorResponse}},
)
async def login(payload: UserLogin, service: AuthServiceDep) -> TokenResponse:
    access_token = await service.login(payload.username, payload.password)
    return TokenResponse(access_token=access_token)
