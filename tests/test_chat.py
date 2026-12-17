from uuid import uuid4

from httpx import AsyncClient

from tests.conftest import RegisterUser


async def test_create_session_returns_id(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    response = await client.post("/chat/session", headers=auth_headers)

    assert response.status_code == 201
    assert response.json()["id"]
    assert response.json()["created_at"]


async def test_send_message_returns_reply_and_saves_both_messages(
    client: AsyncClient,
    auth_headers: dict[str, str],
    session_id: str,
) -> None:
    response = await client.post(
        "/chat/message",
        headers=auth_headers,
        json={"session_id": session_id, "text": "  что такое flexbox  "},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["user_message"]["sender"] == "user"
    assert body["user_message"]["text"] == "что такое flexbox"
    assert body["bot_message"]["sender"] == "bot"
    assert "Flexbox" in body["bot_message"]["text"]

    history = await client.get(f"/chat/history/{session_id}", headers=auth_headers)
    messages = history.json()["messages"]
    assert [message["sender"] for message in messages] == ["user", "bot"]
    assert messages[0]["id"] == body["user_message"]["id"]
    assert messages[1]["id"] == body["bot_message"]["id"]


async def test_history_keeps_order_across_several_exchanges(
    client: AsyncClient,
    auth_headers: dict[str, str],
    session_id: str,
) -> None:
    for text in ("привет", "css", "пока"):
        await client.post("/chat/message", headers=auth_headers, json={"session_id": session_id, "text": text})

    history = await client.get(f"/chat/history/{session_id}", headers=auth_headers)
    messages = history.json()["messages"]

    assert [message["sender"] for message in messages] == ["user", "bot"] * 3
    assert [message["text"] for message in messages if message["sender"] == "user"] == ["привет", "css", "пока"]


async def test_unknown_text_gets_default_reply_with_topic_list(
    client: AsyncClient,
    auth_headers: dict[str, str],
    session_id: str,
) -> None:
    response = await client.post(
        "/chat/message",
        headers=auth_headers,
        json={"session_id": session_id, "text": "тытктвтсчт"},
    )

    reply = response.json()["bot_message"]["text"]
    assert "не понимаю" in reply
    assert "flexbox" in reply


async def test_empty_and_blank_text_are_rejected(
    client: AsyncClient,
    auth_headers: dict[str, str],
    session_id: str,
) -> None:
    for text in ("", "   "):
        response = await client.post(
            "/chat/message",
            headers=auth_headers,
            json={"session_id": session_id, "text": text},
        )
        assert response.status_code == 422
        assert response.json()["errors"][0]["field"] == "text"


async def test_too_long_text_is_rejected(
    client: AsyncClient,
    auth_headers: dict[str, str],
    session_id: str,
) -> None:
    response = await client.post(
        "/chat/message",
        headers=auth_headers,
        json={"session_id": session_id, "text": "a" * 1001},
    )

    assert response.status_code == 422


async def test_unknown_session_returns_not_found(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    missing_id = str(uuid4())

    message = await client.post("/chat/message", headers=auth_headers, json={"session_id": missing_id, "text": "привет"})
    history = await client.get(f"/chat/history/{missing_id}", headers=auth_headers)

    assert message.status_code == 404
    assert history.status_code == 404


async def test_invalid_session_id_returns_validation_error(client: AsyncClient, auth_headers: dict[str, str]) -> None:
    history = await client.get("/chat/history/not-a-uuid", headers=auth_headers)
    message = await client.post("/chat/message", headers=auth_headers, json={"session_id": "123", "text": "привет"})

    assert history.status_code == 422
    assert message.status_code == 422


async def test_foreign_session_is_forbidden(
    client: AsyncClient,
    auth_headers: dict[str, str],
    register_user: RegisterUser,
    session_id: str,
) -> None:
    other_headers = await register_user("boris")

    history = await client.get(f"/chat/history/{session_id}", headers=other_headers)
    message = await client.post("/chat/message", headers=other_headers, json={"session_id": session_id, "text": "привет"})
    owner_history = await client.get(f"/chat/history/{session_id}", headers=auth_headers)

    assert history.status_code == 403
    assert message.status_code == 403
    assert owner_history.status_code == 200
    assert owner_history.json()["messages"] == []


async def test_requests_are_logged(client: AsyncClient, auth_headers: dict[str, str], caplog) -> None:
    with caplog.at_level("INFO", logger="app.requests"):
        await client.post("/chat/session", headers=auth_headers)

    assert any("POST /chat/session -> 201" in record.getMessage() for record in caplog.records)
