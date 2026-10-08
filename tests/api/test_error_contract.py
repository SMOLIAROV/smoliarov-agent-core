import pytest

from api.core.responses.errors.constants import (
    AuthCode,
    ChatCode,
    CommonCode,
    HttpCode,
    LLMCode,
    ValidationCode,
)
from api.endpoints.v1.chat.repositories import ChatRepository
from runtime.agents.agent import Agent


def _assert_no_legacy_error_fields(value):
    if isinstance(value, dict):
        for key in ("detail", "msg", "input", "type"):
            assert key not in value
        for nested_value in value.values():
            _assert_no_legacy_error_fields(nested_value)
    elif isinstance(value, list):
        for nested_value in value:
            _assert_no_legacy_error_fields(nested_value)


def _assert_error_contract(response):
    assert response.status_code >= 400
    body = response.json()

    assert isinstance(body, dict)
    assert isinstance(body.get("error"), dict)
    code = body["error"].get("code")
    assert isinstance(code, str)
    assert code
    _assert_no_legacy_error_fields(body)


def _session_token(client):
    response = client.post("/v1/auth", json={})
    assert response.status_code == 200
    return response.json()["session_token"]


@pytest.mark.parametrize(
    "scenario",
    (
        "chat_missing_token",
        "chat_invalid_token",
        "missing_route",
        "unsupported_method",
        "chat_empty_body",
    ),
)
def test_error_contract_for_api_error_responses(client, scenario):
    if scenario == "chat_missing_token":
        response = client.post(
            "/v1/chat",
            json={"conversation_id": "conv", "message": "hi"},
        )
        assert response.status_code == 401
        assert response.json()["error"]["code"] == AuthCode.SESSION_NOT_FOUND
    elif scenario == "chat_invalid_token":
        response = client.post(
            "/v1/chat",
            headers={"Authorization": "Bearer invalid"},
            json={"conversation_id": "conv", "message": "hi"},
        )
        assert response.status_code == 401
        assert response.json()["error"]["code"] == AuthCode.SESSION_NOT_FOUND
    elif scenario == "missing_route":
        response = client.get("/v1/does-not-exist")
        assert response.status_code == 404
        assert response.json()["error"]["code"] == HttpCode.for_status(404)
    elif scenario == "unsupported_method":
        response = client.delete("/v1/chat")
        assert response.status_code == 405
        assert response.json()["error"]["code"] == HttpCode.for_status(405)
    else:
        token = _session_token(client)
        response = client.post(
            "/v1/chat",
            headers={"Authorization": f"Bearer {token}"},
            json={},
        )
        assert response.status_code == 422
        assert response.json()["error"]["code"] == CommonCode.VALIDATION_ERROR
        issues = response.json()["error"]["issues"]
        assert len(issues) == 2
        assert issues == [
            {
                "field": "conversation_id",
                "code": ValidationCode.FIELD_REQUIRED,
            },
            {"field": "message", "code": ValidationCode.FIELD_REQUIRED},
        ]

    _assert_error_contract(response)


def test_http_not_found_returns_http_error_code(client):
    response = client.get("/v1/does-not-exist")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == HttpCode.for_status(404)
    _assert_error_contract(response)


def test_http_method_not_allowed_returns_http_error_code(client):
    response = client.delete("/v1/chat")

    assert response.status_code == 405
    assert response.json()["error"]["code"] == HttpCode.for_status(405)
    _assert_error_contract(response)


async def _empty_history(self):
    return []


def _raise_connect_error(self, messages, message):
    raise RuntimeError("service failure")


def test_chat_llm_unavailable_returns_contract(client, monkeypatch):
    monkeypatch.setattr(ChatRepository, "get_history", _empty_history)
    monkeypatch.setattr(Agent, "run", _raise_connect_error)
    token = _session_token(client)

    response = client.post(
        "/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation_id": "conv", "message": "hi"},
    )
    assert response.status_code == 503
    body = response.json()
    assert body["error"]["code"] == LLMCode.UNAVAILABLE
    _assert_error_contract(response)


async def _raise_redis_error(self, messages):
    raise RuntimeError("redis unavailable")


def _fake_agent_run(self, messages, message):
    return "answer", messages + [{"role": "user", "content": message}]


def test_chat_save_history_failure_returns_chat_save_failed(client, monkeypatch):
    monkeypatch.setattr(ChatRepository, "get_history", _empty_history)
    monkeypatch.setattr(Agent, "run", _fake_agent_run)
    monkeypatch.setattr(ChatRepository, "save_history", _raise_redis_error)
    token = _session_token(client)

    response = client.post(
        "/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation_id": "conv", "message": "hi"},
    )

    assert response.status_code == 500
    body = response.json()
    assert body["error"]["code"] == ChatCode.SAVE_FAILED
    _assert_error_contract(response)
