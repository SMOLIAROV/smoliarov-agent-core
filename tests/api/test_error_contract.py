from unittest.mock import AsyncMock

import pytest

from api.core.responses.codes.errors import (
    AuthErrorCodes,
    ChatErrorCodes,
    CommonErrorCodes,
    HttpCode,
    LLMErrorCodes,
    ValidationErrorCodes,
)
from api.core.responses.codes.success.auth import AuthSuccessCodes
from api.core.responses.codes.success.chat import ChatSuccessCodes
from api.core.responses.codes.success.health import HealthSuccessCodes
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


def _assert_success_contract(response, expected_code):
    assert 200 <= response.status_code < 300
    body = response.json()

    assert isinstance(body, dict)
    assert "success" in body
    assert "error" not in body
    assert body["success"]["code"] == expected_code
    assert isinstance(body["success"]["code"], str)
    assert body["success"]["code"]
    _assert_no_legacy_error_fields(body)


def _assert_data_present(response):
    assert "data" in response.json()["success"]


def _assert_data_absent(response):
    assert "data" not in response.json()["success"]


def _session_token(client):
    response = client.post("/v1/auth", json={})
    assert response.status_code == 200
    _assert_success_contract(response, AuthSuccessCodes.LOGIN)
    _assert_data_present(response)
    return response.json()["success"]["data"]["session_token"]


@pytest.mark.parametrize(
    ("method", "path", "payload", "expected_code", "has_data", "status_code"),
    (
        (
            "POST",
            "/v1/auth",
            {},
            AuthSuccessCodes.LOGIN,
            True,
            200,
        ),
        (
            "GET",
            "/v1/health",
            None,
            HealthSuccessCodes.OK,
            False,
            200,
        ),
    ),
)
def test_success_contract(
    client, method, path, payload, expected_code, has_data, status_code
):
    response = client.request(method, path, json=payload)

    assert response.status_code == status_code
    _assert_success_contract(response, expected_code)
    if has_data:
        _assert_data_present(response)
    else:
        _assert_data_absent(response)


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
        assert response.json()["error"]["code"] == AuthErrorCodes.SESSION_NOT_FOUND
    elif scenario == "chat_invalid_token":
        response = client.post(
            "/v1/chat",
            headers={"Authorization": "Bearer invalid"},
            json={"conversation_id": "conv", "message": "hi"},
        )
        assert response.status_code == 401
        assert response.json()["error"]["code"] == AuthErrorCodes.SESSION_NOT_FOUND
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
        assert response.json()["error"]["code"] == CommonErrorCodes.VALIDATION_ERROR
        issues = response.json()["error"]["issues"]
        assert len(issues) == 2
        assert issues == [
            {
                "field": "conversation_id",
                "code": ValidationErrorCodes.FIELD_REQUIRED,
            },
            {"field": "message", "code": ValidationErrorCodes.FIELD_REQUIRED},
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
    assert body["error"]["code"] == LLMErrorCodes.UNAVAILABLE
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
    assert body["error"]["code"] == ChatErrorCodes.SAVE_FAILED
    _assert_error_contract(response)


def test_chat_success_contract(client, monkeypatch):
    monkeypatch.setattr(ChatRepository, "get_history", _empty_history)
    monkeypatch.setattr(ChatRepository, "save_history", AsyncMock())
    monkeypatch.setattr(Agent, "run", _fake_agent_run)
    token = _session_token(client)

    response = client.post(
        "/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation_id": "conv", "message": "hi"},
    )

    assert response.status_code == 200
    _assert_success_contract(response, ChatSuccessCodes.RESPONSE_SENT)
    _assert_data_present(response)
    assert response.json()["success"]["data"]["message"] == "answer"
