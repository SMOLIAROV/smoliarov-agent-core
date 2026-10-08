from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest
from sqlalchemy.exc import IntegrityError

from api.core.responses.errors import EmailAlreadyExistsError
from api.db.models import VerificationCode
from api.endpoints.v1.auth.repositories.AuthCreateRepository import AuthCreateRepository
from api.endpoints.v1.auth.repositories.AuthGetRepository import AuthGetRepository

EMAIL = "user@example.com"


def _add_verification_code(
    db,
    *,
    expires_at: datetime | None = None,
    used_at: datetime | None = None,
    revoked_at: datetime | None = None,
    created_at: datetime | None = None,
) -> VerificationCode:
    now = datetime.now(timezone.utc)
    record = VerificationCode(
        email=EMAIL,
        code_hash=VerificationCode.hash_code("123456"),
        expires_at=expires_at or (now + timedelta(minutes=5)),
        used_at=used_at,
        revoked_at=revoked_at,
        created_at=created_at or now,
    )
    db.add(record)
    db.flush()
    return record


# ─── create_user ───


def test_create_anonymous_user(db):
    repo = AuthCreateRepository(db)

    user = repo.create_user()

    assert user.id is not None
    assert user.email is None


def test_create_user_with_email(db):
    repo = AuthCreateRepository(db)

    user = repo.create_user("user@example.com")

    assert user.id is not None
    assert user.email == "user@example.com"


def test_create_user_duplicate_email_raises(db):
    repo = AuthCreateRepository(db)
    repo.create_user("user@example.com")
    db.flush()

    with pytest.raises(EmailAlreadyExistsError):
        repo.create_user("user@example.com")


def test_create_multiple_anonymous_users(db):
    repo = AuthCreateRepository(db)

    u1 = repo.create_user()
    u2 = repo.create_user()

    assert u1.id != u2.id
    assert u1.email is None
    assert u2.email is None


# ─── get_user_by_email ───


def test_get_user_by_email_returns_user(db):
    repo_create = AuthCreateRepository(db)
    repo_get = AuthGetRepository(db)

    user = repo_create.create_user("user@example.com")
    db.flush()

    found = repo_get.get_user_by_email("user@example.com")

    assert found is not None
    assert found.id == user.id


def test_get_user_by_email_returns_none(db):
    repo_get = AuthGetRepository(db)

    found = repo_get.get_user_by_email("nobody@example.com")

    assert found is None


# ─── create_session ───


def test_create_session_returns_token(db):
    from unittest.mock import MagicMock

    repo = AuthCreateRepository(db)
    user = repo.create_user()

    request = MagicMock()
    request.client.host = "127.0.0.1"
    request.headers = {"user-agent": "pytest"}

    token = repo.create_session(request, user)

    assert isinstance(token, str)
    assert len(token) > 20


# ─── create_verification_code ───


def test_create_verification_code_returns_6_digit_string(db):
    repo = AuthCreateRepository(db)

    code = repo.create_verification_code("user@example.com")

    assert isinstance(code, str)
    assert len(code) == 6
    assert code.isdigit()


def test_create_verification_code_saves_to_db(db):
    from api.db.models import VerificationCode

    repo = AuthCreateRepository(db)
    repo.create_verification_code("user@example.com")
    db.flush()

    record = db.query(VerificationCode).filter_by(email="user@example.com").first()

    assert record is not None
    assert record.code_hash.startswith("$2b$")
    assert record.used_at is None


def test_create_user_reraises_non_unique_integrity_error(db):
    repo = AuthCreateRepository(db)

    fake_orig = Exception("some non-unique db error")
    fake_exc = IntegrityError("stmt", {}, fake_orig)

    with patch.object(db, "flush", side_effect=fake_exc):
        with patch.object(db, "rollback"):
            with pytest.raises(IntegrityError):
                repo.create_user("user@example.com")


# ─── get_valid_code ───


def test_get_valid_code_returns_active_record(db):
    repo_get = AuthGetRepository(db)
    record = _add_verification_code(db)

    found = repo_get.get_valid_code(EMAIL)

    assert found is not None
    assert found.id == record.id


def test_get_valid_code_returns_none_when_missing(db):
    repo_get = AuthGetRepository(db)

    assert repo_get.get_valid_code(EMAIL) is None


def test_get_valid_code_returns_none_when_expired(db):
    repo_get = AuthGetRepository(db)
    now = datetime.now(timezone.utc)
    _add_verification_code(db, expires_at=now - timedelta(minutes=1))

    assert repo_get.get_valid_code(EMAIL) is None


def test_get_valid_code_returns_none_when_used(db):
    repo_get = AuthGetRepository(db)
    now = datetime.now(timezone.utc)
    _add_verification_code(db, used_at=now)

    assert repo_get.get_valid_code(EMAIL) is None


def test_get_valid_code_returns_none_when_revoked(db):
    repo_get = AuthGetRepository(db)
    now = datetime.now(timezone.utc)
    _add_verification_code(db, revoked_at=now)

    assert repo_get.get_valid_code(EMAIL) is None


def test_get_valid_code_returns_newest_valid(db):
    repo_get = AuthGetRepository(db)
    now = datetime.now(timezone.utc)
    older = _add_verification_code(
        db,
        created_at=now - timedelta(hours=1),
    )
    newer = _add_verification_code(db, created_at=now)

    found = repo_get.get_valid_code(EMAIL)

    assert found is not None
    assert found.id == newer.id
    assert found.id != older.id


def test_get_valid_code_skips_used_and_returns_older_valid(db):
    repo_get = AuthGetRepository(db)
    now = datetime.now(timezone.utc)
    older_valid = _add_verification_code(
        db,
        created_at=now - timedelta(hours=1),
    )
    _add_verification_code(
        db,
        created_at=now,
        used_at=now,
    )

    found = repo_get.get_valid_code(EMAIL)

    assert found is not None
    assert found.id == older_valid.id
