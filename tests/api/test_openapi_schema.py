from functools import lru_cache
from typing import Any

from api.main import app


@lru_cache
def _schema() -> dict[str, Any]:
    return app.openapi()


def _response(path: str, method: str, status: int) -> dict[str, Any]:
    return _schema()["paths"][path][method]["responses"][str(status)]


def _json_media(path: str, method: str, status: int) -> dict[str, Any]:
    return _response(path, method, status)["content"]["application/json"]


def _examples(path: str, method: str, status: int) -> dict[str, Any]:
    return _json_media(path, method, status).get("examples", {})


def test_health_openapi_responses() -> None:
    response_200 = _response("/v1/health", "get", 200)
    code_enum = response_200["content"]["application/json"]["schema"]["properties"][
        "success"
    ]["properties"]["code"]["enum"]
    assert code_enum == ["HEALTH.OK"], "health success code must be documented"

    assert "internal_error" in _examples("/v1/health", "get", 500), (
        "health must document the internal error response"
    )
    assert "422" not in _schema()["paths"]["/v1/health"]["get"]["responses"], (
        "health must not document request validation when it has no request input"
    )


def test_auth_openapi_responses() -> None:
    example_200 = _json_media("/v1/auth", "post", 200)["example"]
    assert example_200["success"] == {
        "code": "AUTH.LOGIN",
        "data": {"session_token": "string"},
    }, "anonymous authentication must document its login response"

    media_201 = _json_media("/v1/auth", "post", 201)
    assert media_201["example"]["success"]["code"] == "AUTH.VERIFICATION_CODE_SENT", (
        "email authentication must document its 201 response code"
    )
    code_enum = media_201["schema"]["properties"]["success"]["properties"]["code"][
        "enum"
    ]
    assert code_enum == ["AUTH.VERIFICATION_CODE_SENT"], (
        "email authentication must document the 201 response model"
    )

    examples_422 = _examples("/v1/auth", "post", 422)
    assert {"missing_required_fields", "invalid_field_values"} & examples_422.keys(), (
        "authentication must document at least one request validation example"
    )

    examples_500 = _examples("/v1/auth", "post", 500)
    assert set(examples_500) == {
        "verification_code_delivery",
        "internal_error",
    }, "authentication must preserve both business and internal 500 examples"
    assert "verification_code_cooldown" in _examples("/v1/auth", "post", 429), (
        "authentication must document the verification cooldown"
    )


def test_email_verification_openapi_responses() -> None:
    assert (
        _json_media("/v1/auth/verif", "post", 200)["example"]["success"]["code"]
        == "AUTH.LOGIN"
    ), "verification must document its login success code"
    assert "invalid_verification_code" in _examples("/v1/auth/verif", "post", 400), (
        "verification must document invalid codes"
    )
    assert _examples("/v1/auth/verif", "post", 422), (
        "verification must include request validation examples"
    )
    assert "internal_error" in _examples("/v1/auth/verif", "post", 500), (
        "verification must document the internal error response"
    )


def test_resend_openapi_responses() -> None:
    responses = _schema()["paths"]["/v1/auth/resend"]["post"]["responses"]
    assert (
        _json_media("/v1/auth/resend", "post", 201)["example"]["success"]["code"]
        == "AUTH.VERIFICATION_CODE_RESENT"
    ), "resend must document its 201 success code"
    assert "200" not in responses, "resend must not document a 200 success response"

    assert "verification_code_cooldown" in _examples("/v1/auth/resend", "post", 429), (
        "resend must document the verification cooldown"
    )
    assert set(_examples("/v1/auth/resend", "post", 500)) == {
        "verification_code_delivery",
        "internal_error",
    }, "resend must document delivery and internal 500 examples"


def test_session_validation_openapi_responses() -> None:
    assert (
        _json_media("/v1/auth/validate", "post", 200)["example"]["success"]["code"]
        == "AUTH.SESSION_VALID"
    ), "session validation must document its success code"

    examples_401 = _examples("/v1/auth/validate", "post", 401)
    assert {
        "session_not_found",
        "session_revoked",
        "session_expired",
    } <= examples_401.keys(), "session validation must document all session errors"


def test_chat_openapi_responses() -> None:
    assert (
        _json_media("/v1/chat", "post", 200)["example"]["success"]["data"]["message"]
        == "string"
    ), "chat must document a generated example for its response message"
    assert "llm_bad_response" in _examples("/v1/chat", "post", 400), (
        "chat must document invalid LLM responses"
    )
    assert "session_not_found" in _examples("/v1/chat", "post", 401), (
        "chat must document missing sessions"
    )
    assert "missing_required_fields" in _examples("/v1/chat", "post", 422), (
        "chat must document missing request fields"
    )
    assert {
        "chat_save_failed",
        "internal_error",
    } <= _examples("/v1/chat", "post", 500).keys(), (
        "chat must preserve save-failure and internal 500 examples"
    )
    assert "llm_unavailable" in _examples("/v1/chat", "post", 503), (
        "chat must document unavailable LLM responses"
    )
    assert "llm_timeout" in _examples("/v1/chat", "post", 504), (
        "chat must document LLM timeouts"
    )


def test_openapi_global_response_invariants() -> None:
    schema = _schema()

    for path, path_item in schema["paths"].items():
        for method, operation in path_item.items():
            if method not in {
                "get",
                "post",
                "put",
                "patch",
                "delete",
                "options",
                "head",
                "trace",
            }:
                continue

            responses = operation["responses"]
            if "requestBody" in operation:
                assert "422" in responses, (
                    f"{method.upper()} {path} must document request validation"
                )

            for status, response in responses.items():
                for media_type, media in response.get("content", {}).items():
                    assert not ("example" in media and "examples" in media), (
                        f"{method.upper()} {path} {status} {media_type} "
                        "must not contain both example and examples"
                    )

                if status.startswith("2"):
                    media = response["content"]["application/json"]
                    assert "schema" in media, (
                        f"{method.upper()} {path} {status} must include a schema"
                    )
                    assert media.get("example") or media.get("examples"), (
                        f"{method.upper()} {path} {status} must include a "
                        "non-empty example"
                    )

                if status == "422":
                    examples = response["content"]["application/json"].get(
                        "examples", {}
                    )
                    assert set(examples) <= {
                        "missing_required_fields",
                        "invalid_field_values",
                    }, f"{method.upper()} {path} 422 has unexpected example keys"

                if status == "500":
                    examples = (
                        response.get("content", {})
                        .get("application/json", {})
                        .get("examples", {})
                    )
                    assert "internal_error" in examples, (
                        f"{method.upper()} {path} 500 must include internal_error"
                    )
