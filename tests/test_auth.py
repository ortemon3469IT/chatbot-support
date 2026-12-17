from httpx import AsyncClient
from sqlalchemy import select

from app.models import User
from tests.conftest import TEST_PASSWORD


async def test_register_returns_user_without_password(client: AsyncClient) -> None:
    response = await client.post("/auth/register", json={"username": "Anna_1", "password": TEST_PASSWORD})

    assert response.status_code == 201
    body = response.json()
    assert body["username"] == "anna_1"
    assert "password" not in body
    assert "password_hash" not in body


async def test_password_is_stored_as_hash(client: AsyncClient, app) -> None:
    await client.post("/auth/register", json={"username": "anna", "password": TEST_PASSWORD})

    async with app.state.database.session_factory() as session:
        user = (await session.execute(select(User))).scalar_one()

    assert user.password_hash != TEST_PASSWORD
    assert user.password_hash.startswith("$2")


async def test_register_duplicate_username_returns_conflict(client: AsyncClient) -> None:
    payload = {"username": "anna", "password": TEST_PASSWORD}
    await client.post("/auth/register", json=payload)

    response = await client.post("/auth/register", json={"username": "ANNA", "password": TEST_PASSWORD})

    assert response.status_code == 409


async def test_register_rejects_short_password_and_bad_username(client: AsyncClient) -> None:
    short_password = await client.post("/auth/register", json={"username": "anna", "password": "short"})
    bad_username = await client.post("/auth/register", json={"username": "a b", "password": TEST_PASSWORD})

    assert short_password.status_code == 422
    assert bad_username.status_code == 422
    assert short_password.json()["errors"][0]["field"] == "password"


async def test_login_returns_bearer_token(client: AsyncClient) -> None:
    await client.post("/auth/register", json={"username": "anna", "password": TEST_PASSWORD})

    response = await client.post("/auth/login", json={"username": "anna", "password": TEST_PASSWORD})

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


async def test_login_with_wrong_password_returns_unauthorized(client: AsyncClient) -> None:
    await client.post("/auth/register", json={"username": "anna", "password": TEST_PASSWORD})

    wrong_password = await client.post("/auth/login", json={"username": "anna", "password": "wrong-password"})
    unknown_user = await client.post("/auth/login", json={"username": "nobody", "password": TEST_PASSWORD})

    assert wrong_password.status_code == 401
    assert unknown_user.status_code == 401
    assert wrong_password.json() == unknown_user.json()


async def test_protected_endpoint_rejects_missing_and_invalid_token(client: AsyncClient) -> None:
    missing = await client.post("/chat/session")
    invalid = await client.post("/chat/session", headers={"Authorization": "Bearer not-a-token"})

    assert missing.status_code == 401
    assert invalid.status_code == 401
