from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest

from api.core.exceptions import (
    EmailAlreadyExistsError,
    InvalidVerificationCodeError,
    VerificationCodeCooldownError,
    VerificationCodeDeliveryError,
)
from api.endpoints.v1.auth.services.email import EmailAuthService


@pytest.fixture
def repo_create():
    return MagicMock()


@pytest.fixture
def repo_get():
    return MagicMock()

@pytest.fixture
def repo_update():
    return MagicMock()


@pytest.fixture
def service(repo_create, repo_get, repo_update):
    return EmailAuthService(repo_create, repo_get, repo_update)


# ─── request_code ───

def test_request_code_returns_success(service, repo_create, repo_get):
    repo_get.get_valid_code.return_value = None
    repo_create.create_verification_code.return_value = "123456"

    result = service.request_code("user@example.com")

    assert result.status == "success"
    repo_create.create_verification_code.assert_called_once_with("user@example.com")


def test_request_code_rejects_resend_during_cooldown(service, repo_get):
    active_code = MagicMock()
    active_code.created_at = datetime.now(timezone.utc)
    repo_get.get_valid_code.return_value = active_code

    with pytest.raises(VerificationCodeCooldownError):
        service.request_code("user@example.com")

    service.repo_update.revoke_verification_code.assert_not_called()


def test_request_code_wraps_failure_when_no_active_code(
    service, repo_create, repo_get
):
    repo_get.get_valid_code.return_value = None
    failure = RuntimeError("database unavailable")
    repo_create.create_verification_code.side_effect = failure

    with pytest.raises(VerificationCodeDeliveryError) as error:
        service.request_code("user@example.com")

    assert error.value.__cause__ is failure


def test_request_code_wraps_failure_when_resending(
    service, repo_create, repo_get
):
    active_code = MagicMock()
    active_code.created_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    repo_get.get_valid_code.return_value = active_code
    failure = RuntimeError("database unavailable")
    repo_create.create_verification_code.side_effect = failure

    with pytest.raises(VerificationCodeDeliveryError) as error:
        service.request_code("user@example.com")

    repo_update = service.repo_update
    repo_update.revoke_verification_code.assert_called_once_with(active_code)
    assert error.value.__cause__ is failure


# ─── verify_code: error ───

def test_verify_code_raises_when_no_record(service, repo_get):
    repo_get.get_valid_code.return_value = None

    with pytest.raises(InvalidVerificationCodeError):
        service.verify_code(
            request=MagicMock(),
            email="user@example.com",
            user_code="123456",
        )


def test_verify_code_raises_when_check_fails(service, repo_get):
    record = MagicMock()
    record.verif_code.return_value = False
    repo_get.get_valid_code.return_value = record

    with pytest.raises(InvalidVerificationCodeError):
        service.verify_code(
            request=MagicMock(),
            email="user@example.com",
            user_code="000000",
        )


# ─── verify_code: happy path ───

def test_verify_code_existing_user(service, repo_get, repo_create):
    record = MagicMock()
    record.verif_code.return_value = True
    repo_get.get_valid_code.return_value = record

    existing_user = MagicMock()
    repo_get.get_user_by_email.return_value = existing_user
    repo_create.create_session.return_value = "session-token-abc"

    result = service.verify_code(
        request=MagicMock(),
        email="user@example.com",
        user_code="123456",
    )

    assert result.session_token == "session-token-abc"
    assert record.used_at is not None
    repo_create.create_user.assert_not_called()


def test_verify_code_creates_new_user(service, repo_get, repo_create):
    record = MagicMock()
    record.verif_code.return_value = True
    repo_get.get_valid_code.return_value = record

    repo_get.get_user_by_email.return_value = None
    new_user = MagicMock()
    repo_create.create_user.return_value = new_user
    repo_create.create_session.return_value = "session-token-abc"

    service.verify_code(
        request=MagicMock(),
        email="user@example.com",
        user_code="123456",
    )

    repo_create.create_user.assert_called_once_with("user@example.com")


def test_verify_code_race_recovery(service, repo_get, repo_create):
    record = MagicMock()
    record.verif_code.return_value = True
    repo_get.get_valid_code.return_value = record

    existing_user = MagicMock()
    repo_get.get_user_by_email.side_effect = [None, existing_user]
    repo_create.create_user.side_effect = EmailAlreadyExistsError()
    repo_create.create_session.return_value = "session-token-abc"

    service.verify_code(
        request=MagicMock(),
        email="user@example.com",
        user_code="123456",
    )

    assert repo_get.get_user_by_email.call_count == 2
    repo_create.create_session.assert_called_once()


def test_verify_code_raises_when_user_vanished_after_race(
        service, repo_get, repo_create
):
    record = MagicMock()
    record.verif_code.return_value = True
    repo_get.get_valid_code.return_value = record

    repo_get.get_user_by_email.side_effect = [None, None]
    repo_create.create_user.side_effect = EmailAlreadyExistsError()

    with pytest.raises(VerificationCodeCooldownError):
        service.verify_code(
            request=MagicMock(),
            email="user@example.com",
            user_code="123456",
        )