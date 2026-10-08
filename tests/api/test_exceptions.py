from api.core.responses.errors import DomainError


def test_domain_error_preserves_exception_message():
    error = DomainError("Custom error message")

    assert str(error) == "Custom error message"
    assert error.args == ("Custom error message",)
