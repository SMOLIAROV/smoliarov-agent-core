from unittest.mock import MagicMock

import pytest

from api.endpoints.v1.auth.services.anonymous import AnonymousAuthService


@pytest.fixture
def repo_create():
    return MagicMock()


@pytest.fixture
def service(repo_create):
    return AnonymousAuthService(repo_create)


def test_authenticate_creates_user_and_session(service, repo_create):
    fake_user = MagicMock()
    repo_create.create_user.return_value = fake_user
    repo_create.create_session.return_value = "session-token-abc"

    request = MagicMock()
    result = service.authenticate(request)

    assert result.session_token == "session-token-abc"
    repo_create.create_user.assert_called_once_with()
    repo_create.create_session.assert_called_once_with(request, fake_user)


def test_authenticate_user_without_email(service, repo_create):
    repo_create.create_user.return_value = MagicMock()
    repo_create.create_session.return_value = "tok"

    service.authenticate(MagicMock())

    repo_create.create_user.assert_called_once_with()


def test_authenticate_passes_request_to_create_session(service, repo_create):
    repo_create.create_user.return_value = MagicMock()
    repo_create.create_session.return_value = "tok"

    request = MagicMock()
    service.authenticate(request)

    args, _ = repo_create.create_session.call_args
    assert args[0] is request
