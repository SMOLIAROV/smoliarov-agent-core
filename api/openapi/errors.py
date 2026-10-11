import re
from typing import Any

from api.core.responses.errors.base import AppError
from api.openapi.shared import _code


def documented_errors(
    *error_types: type[AppError],
) -> dict[int, dict[str, Any]]:
    responses: dict[int, dict[str, Any]] = {}

    for error_type in error_types:
        status = int(error_type.status_code)
        code = _code(error_type.code)

        response = responses.setdefault(
            status,
            {
                "description": "Application error",
                "content": {
                    "application/json": {
                        "schema": {"$ref": "#/components/schemas/ApiErrorResponse"},
                        "examples": {},
                    }
                },
            },
        )

        name = error_type.__name__.removesuffix("Error")
        name = re.sub(
            r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])",
            "_",
            name,
        ).lower()

        response["content"]["application/json"]["examples"][name] = {
            "summary": error_type.__name__,
            "value": {"error": {"code": code}},
        }

    return responses


def merge_internal_error(
    responses: dict[str, Any],
    internal_example_entry: dict[str, Any],
) -> None:
    existing_500 = responses.get("500")

    if existing_500 is None:
        responses["500"] = {
            "description": "Internal server error",
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/ApiErrorResponse"},
                    "examples": {"internal_error": internal_example_entry},
                }
            },
        }
        return

    media = existing_500.setdefault("content", {}).setdefault("application/json", {})

    media.setdefault("schema", {"$ref": "#/components/schemas/ApiErrorResponse"})

    examples = media.setdefault("examples", {})

    old_example = media.pop("example", None)
    if old_example is not None:
        examples.setdefault(
            "application_error",
            {
                "summary": existing_500.get("description", "Application error"),
                "value": old_example,
            },
        )

    examples.setdefault("internal_error", internal_example_entry)
