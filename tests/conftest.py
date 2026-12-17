from collections.abc import AsyncIterator, Awaitable, Callable

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient

from app.application import create_app
from app.core.config import Settings
from app.models import Base

TEST_SECRET_KEY = "test-secret-key-test-secret-key-1234"
TEST_PASSWORD = "correct-horse-battery"

RegisterUser = Callable[[str], Awaitable[dict[str, str]]]


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'test.db'}",
        secret_key=TEST_SECRET_KEY,
        log_file="",
        _env_file=None,
    )


@pytest_asyncio.fixture
async def app(settings: Settings):
    application = create_app(settings)
    async with application.state.database.engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield application
    await application.state.database.dispose()


@pytest_asyncio.fixture
async def client(app) -> AsyncIterator[AsyncClient]:
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as http_client:
        yield http_client


@pytest.fixture
def register_user(client: AsyncClient) -> RegisterUser:
    async def register(username: str) -> dict[str, str]:
        await client.post("/auth/register", json={"username": username, "password": TEST_PASSWORD})
        response = await client.post("/auth/login", json={"username": username, "password": TEST_PASSWORD})
        token = response.json()["access_token"]
        return {"Authorization": f"Bearer {token}"}

    return register


@pytest_asyncio.fixture
async def auth_headers(register_user: RegisterUser) -> dict[str, str]:
    return await register_user("anna")


@pytest_asyncio.fixture
async def session_id(client: AsyncClient, auth_headers: dict[str, str]) -> str:
    response = await client.post("/chat/session", headers=auth_headers)
    return response.json()["id"]
