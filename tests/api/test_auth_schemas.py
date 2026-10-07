import pytest
from pydantic import ValidationError

from api.endpoints.v1.auth.schemas import AuthIn, VerificationIn

# ─── AuthIn ───


def test_auth_in_empty_body_is_valid():
    data = AuthIn()
    assert data.email is None


def test_auth_in_with_email_none():
    data = AuthIn(email=None)
    assert data.email is None


def test_auth_in_with_email():
    data = AuthIn(email="user@example.com")
    assert data.email == "user@example.com"


def test_auth_in_invalid_email_raises():
    with pytest.raises(ValidationError):
        AuthIn(email="not-an-email")


# ─── VerificationIn ───


def test_verification_in_valid():
    data = VerificationIn(email="user@example.com", code="123456")
    assert data.code == "123456"
    assert data.email == "user@example.com"


@pytest.mark.parametrize(
    "bad_code",
    [
        "12345",
        "1234567",
        "abcdef",
        "12 456",
        "12345a",
        "",
        "12-456",
    ],
)
def test_verification_in_invalid_code_raises(bad_code):
    with pytest.raises(ValidationError):
        VerificationIn(email="user@example.com", code=bad_code)


def test_verification_in_missing_code_raises():
    with pytest.raises(ValidationError):
        VerificationIn(email="user@example.com")


def test_verification_in_invalid_email_raises():
    with pytest.raises(ValidationError):
        VerificationIn(email="bad", code="123456")
