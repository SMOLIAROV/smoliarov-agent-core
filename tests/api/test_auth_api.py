from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from api.core.responses.codes.errors import (
    AuthErrorCodes,
    CommonErrorCodes,
    ValidationErrorCodes,
)
from api.core.responses.codes.success.auth import AuthSuccessCodes
from api.core.responses.errors import EmailAlreadyExistsError
from api.core.security.token import hash_token
from api.db.models import VerificationCode
from api.db.models.session import Session
from api.endpoints.v1.auth.repositories.AuthCreateRepository import (
    AuthCreateRepository,
)
from tests.api.test_error_contract import (
    _assert_data_absent,
    _assert_data_present,
    _assert_success_contract,
)

PROTECTED_ENDPOINTS = (
    pytest.param("/v1/chat", {"conversation_id": "conv", "message": "hi"}, id="chat"),
    pytest.param("/v1/auth/validate", None, id="auth-validate"),
)


def _session_token(client) -> str:
    response = client.post("/v1/auth", json={})
    assert response.status_code == 200
    _assert_success_contract(response, AuthSuccessCodes.LOGIN)
    _assert_data_present(response)
    return response.json()["success"]["data"]["session_token"]


def _assert_no_legacy_error_fields(value):
    if isinstance(value, dict):
        for key in ("detail", "input", "msg", "type"):
            assert key not in value
        for nested_value in value.values():
            _assert_no_legacy_error_fields(nested_value)
    elif isinstance(value, list):
        for nested_value in value:
            _assert_no_legacy_error_fields(nested_value)


def _assert_validation_error(response, expected_issues):
    body = response.json()

    assert response.status_code == 422
    assert body["error"]["code"] == CommonErrorCodes.VALIDATION_ERROR
    issues = body["error"]["issues"]
    assert isinstance(issues, list)
    assert len(issues) == len(expected_issues)
    _assert_no_legacy_error_fields(body)

    for issue, (field, code) in zip(issues, expected_issues):
        assert issue == {"field": field, "code": code}


def _assert_domain_error(response, status_code, error_code):
    body = response.json()

    assert response.status_code == status_code
    assert body == {"error": {"code": error_code}}
    _assert_no_legacy_error_fields(body)


def test_auth_anonymous_returns_token(client):
    response = client.post("/v1/auth", json={})

    assert response.status_code == 200
    _assert_success_contract(response, AuthSuccessCodes.LOGIN)
    _assert_data_present(response)
    token = response.json()["success"]["data"]["session_token"]
    assert len(token) > 20


def test_auth_email_request_returns_success(client):
    response = client.post("/v1/auth", json={"email": f"{uuid4()}@example.com"})

    assert response.status_code == 200
    _assert_success_contract(response, AuthSuccessCodes.VERIFICATION_CODE_SENT)
    _assert_data_absent(response)


def test_auth_resend_returns_success(client):
    response = client.post(
        "/v1/auth/resend",
        json={"email": f"{uuid4()}@example.com"},
    )

    assert response.status_code == 200
    _assert_success_contract(response, AuthSuccessCodes.VERIFICATION_CODE_RESENT)
    _assert_data_absent(response)


def test_auth_cooldown_returns_429(client, db):
    email = f"{uuid4()}@example.com"
    db.add(
        VerificationCode(
            email=email,
            code_hash=VerificationCode.hash_code("123456"),
            created_at=datetime.now(UTC),
            expires_at=datetime.now(UTC) + timedelta(minutes=5),
        )
    )
    db.flush()

    response = client.post("/v1/auth/resend", json={"email": email})

    _assert_domain_error(response, 429, AuthErrorCodes.VERIFICATION_CODE_COOLDOWN)


@pytest.mark.parametrize(
    ("path", "payload"),
    [
        ("/v1/auth/verif", {"code": "123456"}),
        ("/v1/auth/resend", {}),
    ],
)
def test_auth_missing_email_returns_field_required(client, path, payload):
    response = client.post(path, json=payload)

    _assert_validation_error(
        response,
        [("email", ValidationErrorCodes.FIELD_REQUIRED)],
    )


def test_auth_email_invalid_type_returns_invalid_type(client):
    response = client.post("/v1/auth", json={"email": 123})

    _assert_validation_error(response, [("email", ValidationErrorCodes.INVALID_TYPE)])


def test_auth_email_invalid_value_returns_invalid_value(client):
    response = client.post("/v1/auth", json={"email": "not-an-email"})

    _assert_validation_error(response, [("email", ValidationErrorCodes.INVALID_VALUE)])


def test_auth_verification_missing_code_returns_field_required(client):
    response = client.post(
        "/v1/auth/verif",
        json={"email": "user@example.com"},
    )

    _assert_validation_error(response, [("code", ValidationErrorCodes.FIELD_REQUIRED)])


def test_auth_verification_code_invalid_type_returns_invalid_type(client):
    response = client.post(
        "/v1/auth/verif",
        json={"email": "user@example.com", "code": 123456},
    )

    _assert_validation_error(response, [("code", ValidationErrorCodes.INVALID_TYPE)])


def test_auth_verification_code_too_short_returns_too_short(client):
    response = client.post(
        "/v1/auth/verif",
        json={"email": "user@example.com", "code": "12345"},
    )

    _assert_validation_error(response, [("code", ValidationErrorCodes.TOO_SHORT)])


def test_auth_wrong_verification_code_returns_400(client):
    email = f"{uuid4()}@example.com"
    request_response = client.post("/v1/auth", json={"email": email})
    assert request_response.status_code == 200
    _assert_success_contract(
        request_response,
        AuthSuccessCodes.VERIFICATION_CODE_SENT,
    )
    _assert_data_absent(request_response)

    response = client.post(
        "/v1/auth/verif",
        json={"email": email, "code": "000000"},
    )

    _assert_domain_error(response, 400, AuthErrorCodes.INVALID_VERIFICATION_CODE)


def test_auth_duplicate_email_returns_409(client, monkeypatch):
    def raise_email_already_exists(self, email):
        raise EmailAlreadyExistsError()

    monkeypatch.setattr(
        "api.endpoints.v1.auth.router.AuthService.authenticate_with_email",
        raise_email_already_exists,
    )

    response = client.post(
        "/v1/auth",
        json={"email": "registered@example.com"},
    )

    _assert_domain_error(response, 409, AuthErrorCodes.EMAIL_ALREADY_EXISTS)


@pytest.mark.parametrize(("path", "payload"), PROTECTED_ENDPOINTS)
def test_protected_endpoint_missing_authorization_returns_session_not_found(
    client, path, payload
):
    response = client.post(path, json=payload)

    _assert_domain_error(response, 401, AuthErrorCodes.SESSION_NOT_FOUND)


@pytest.mark.parametrize(("path", "payload"), PROTECTED_ENDPOINTS)
def test_protected_endpoint_invalid_bearer_returns_session_not_found(
    client, path, payload
):
    response = client.post(
        path,
        headers={"Authorization": "Bearer invalid"},
        json=payload,
    )

    _assert_domain_error(response, 401, AuthErrorCodes.SESSION_NOT_FOUND)


@pytest.mark.parametrize(("path", "payload"), PROTECTED_ENDPOINTS)
def test_protected_endpoint_basic_auth_returns_session_not_found(client, path, payload):
    response = client.post(
        path,
        headers={"Authorization": "Basic xxx"},
        json=payload,
    )

    _assert_domain_error(response, 401, AuthErrorCodes.SESSION_NOT_FOUND)


@pytest.mark.parametrize(("path", "payload"), PROTECTED_ENDPOINTS)
def test_protected_endpoint_missing_session_returns_session_not_found(
    client, db, path, payload
):
    token = _session_token(client)
    session = db.query(Session).filter(Session.token_hash == hash_token(token)).one()
    db.delete(session)
    db.flush()

    response = client.post(
        path,
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
    )

    _assert_domain_error(response, 401, AuthErrorCodes.SESSION_NOT_FOUND)


@pytest.mark.parametrize(("path", "payload"), PROTECTED_ENDPOINTS)
def test_protected_endpoint_revoked_session_returns_session_revoked(
    client, db, path, payload
):
    token = _session_token(client)
    session = db.query(Session).filter(Session.token_hash == hash_token(token)).one()
    session.revoked_at = datetime.now(UTC)
    db.flush()

    response = client.post(
        path,
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
    )

    _assert_domain_error(response, 401, AuthErrorCodes.SESSION_REVOKED)


@pytest.mark.parametrize(("path", "payload"), PROTECTED_ENDPOINTS)
def test_protected_endpoint_expired_session_returns_session_expired(
    client, db, path, payload
):
    token = _session_token(client)
    session = db.query(Session).filter(Session.token_hash == hash_token(token)).one()
    session.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    db.flush()

    response = client.post(
        path,
        headers={"Authorization": f"Bearer {token}"},
        json=payload,
    )

    _assert_domain_error(response, 401, AuthErrorCodes.SESSION_EXPIRED)


def test_auth_validate_active_session_returns_200(client):
    token = _session_token(client)

    response = client.post(
        "/v1/auth/validate",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    _assert_success_contract(response, AuthSuccessCodes.SESSION_VALID)
    _assert_data_absent(response)


def test_chat_missing_conversation_id_returns_field_required(client):
    token = _session_token(client)
    response = client.post(
        "/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"message": "hi"},
    )

    _assert_validation_error(
        response,
        [("conversation_id", ValidationErrorCodes.FIELD_REQUIRED)],
    )


def test_chat_missing_message_returns_field_required(client):
    token = _session_token(client)
    response = client.post(
        "/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation_id": "conv"},
    )

    _assert_validation_error(
        response,
        [("message", ValidationErrorCodes.FIELD_REQUIRED)],
    )


def test_chat_conversation_id_invalid_type_returns_invalid_type(client):
    token = _session_token(client)
    response = client.post(
        "/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation_id": 123, "message": "hi"},
    )

    _assert_validation_error(
        response,
        [("conversation_id", ValidationErrorCodes.INVALID_TYPE)],
    )


def test_chat_message_invalid_type_returns_invalid_type(client):
    token = _session_token(client)
    response = client.post(
        "/v1/chat",
        headers={"Authorization": f"Bearer {token}"},
        json={"conversation_id": "conv", "message": 123},
    )

    _assert_validation_error(response, [("message", ValidationErrorCodes.INVALID_TYPE)])


def test_auth_full_email_flow_returns_valid_session(client, monkeypatch):
    def fake_create_code(self, email):
        record = VerificationCode(
            email=email,
            code_hash=VerificationCode.hash_code("123456"),
        )
        self.db.add(record)
        self.db.flush()
        return "123456"

    monkeypatch.setattr(
        AuthCreateRepository,
        "create_verification_code",
        fake_create_code,
    )

    request_response = client.post(
        "/v1/auth",
        json={"email": "user@example.com"},
    )
    assert request_response.status_code == 200
    _assert_success_contract(
        request_response,
        AuthSuccessCodes.VERIFICATION_CODE_SENT,
    )
    _assert_data_absent(request_response)

    verification_response = client.post(
        "/v1/auth/verif",
        json={"email": "user@example.com", "code": "123456"},
    )
    assert verification_response.status_code == 200
    _assert_success_contract(verification_response, AuthSuccessCodes.LOGIN)
    _assert_data_present(verification_response)
    token = verification_response.json()["success"]["data"]["session_token"]

    response = client.post(
        "/v1/auth/validate",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    _assert_success_contract(response, AuthSuccessCodes.SESSION_VALID)
    _assert_data_absent(response)
