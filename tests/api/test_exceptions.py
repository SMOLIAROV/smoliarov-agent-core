from api.core.exceptions import DomainError


def test_domain_error_uses_custom_detail():
    error = DomainError("Custom error detail")

    assert str(error) == "Custom error detail"
    assert error.detail == "Custom error detail"
