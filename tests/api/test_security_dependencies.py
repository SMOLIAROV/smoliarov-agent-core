import pytest

from api.core.exceptions import SessionNotFoundError
from api.core.security.dependencies import get_current_session


def test_get_current_session_rejects_missing_credentials(db):
    with pytest.raises(SessionNotFoundError):
        get_current_session(credentials=None, db=db)
