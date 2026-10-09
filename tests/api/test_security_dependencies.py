import pytest

from api.core.responses.codes.errors import AuthErrorCodes
from api.core.responses.errors import SessionNotFoundError
from api.core.security.dependencies import get_current_session


def test_get_current_session_missing_credentials_raises_session_not_found(db):
    with pytest.raises(SessionNotFoundError) as error:
        get_current_session(credentials=None, db=db)

    assert error.value.status_code == 401
    assert error.value.code == AuthErrorCodes.SESSION_NOT_FOUND
