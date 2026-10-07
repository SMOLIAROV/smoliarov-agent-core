from datetime import UTC, datetime, timedelta
from uuid import uuid4

from api.core.security.token import hash_token
from api.db.models import VerificationCode
from api.db.models.session import Session
from api.endpoints.v1.auth.repositories.AuthCreateRepository import (
    AuthCreateRepository,
)


def _session_token(client) -> str:
    response = client.post("/v1/auth", json={})
    assert response.status_code == 200
    return response.json()["session_token"]


def test_anonymous_auth_returns_token(client):
    response = client.post("/v1/auth", json={})

    assert response.status_code == 200
    body = response.json()
    assert "session_token" in body
    assert len(body["session_token"]) > 20


def test_email_auth_returns_success(client):
    response = client.post("/v1/auth", json={"email": "user@example.com"})

    assert response.status_code == 200
    assert response.json() == {"status": "success"}


def test_resend_verification_code_returns_success(client):
    response = client.post(
        "/v1/auth/resend",
        json={"email": f"{uuid4()}@example.com"},
    )

    assert response.status_code == 200
    assert response.json() == {"status": "success"}


def test_verification_with_wrong_code_returns_400(client):
    client.post("/v1/auth", json={"email": "user@example.com"})

    response = client.post(
        "/v1/auth/verif",
        json={"email": "user@example.com", "code": "000000"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Invalid verification code"


def test_verification_with_invalid_code_format_returns_422(client):
    response = client.post(
        "/v1/auth/verif",
        json={"email": "user@example.com", "code": "abc"},
    )

    assert response.status_code == 422


def test_validate_without_token_returns_401(client):
    response = client.post("/v1/auth/validate")

    assert response.status_code in (401, 403)


def test_full_email_flow(client, monkeypatch):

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

    r = client.post("/v1/auth", json={"email": "user@example.com"})
    assert r.status_code == 200

    r = client.post(
        "/v1/auth/verif",
        json={"email": "user@example.com", "code": "123456"},
    )
    assert r.status_code == 200
    token = r.json()["session_token"]
    assert token

    r = client.post(
        "/v1/auth/validate",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200
    assert r.json() == {"valid": True}


def test_validate_with_invalid_token_returns_401(client):
    response = client.post(
        "/v1/auth/validate",
        headers={"Authorization": "Bearer not-a-real-token"},
    )
    assert response.status_code == 401


def test_validate_expired_session_returns_401(client, db):
    token = _session_token(client)
    session = (
        db.query(Session)
        .filter(Session.token_hash == hash_token(token))
        .one()
    )
    session.expires_at = datetime.now(UTC) - timedelta(seconds=1)
    db.flush()

    response = client.post(
        "/v1/auth/validate",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Session expired"


def test_validate_revoked_session_returns_401(client, db):
    token = _session_token(client)
    session = (
        db.query(Session)
        .filter(Session.token_hash == hash_token(token))
        .one()
    )
    session.revoked_at = datetime.now(UTC)
    db.flush()

    response = client.post(
        "/v1/auth/validate",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Session revoked"


def test_validate_active_session_returns_200(client):
    token = _session_token(client)

    response = client.post(
        "/v1/auth/validate",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json() == {"valid": True}