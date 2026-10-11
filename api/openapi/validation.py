from typing import Any

from api.core.responses.codes.errors import CommonErrorCodes
from api.openapi.shared import (
    _code,
    _resolve_schema,
    _validation_code,
)

_SCHEMA_TYPE_TO_ERROR_TYPE = {
    "string": "string_type",
    "integer": "int_parsing",
    "number": "float_parsing",
    "boolean": "bool_parsing",
    "array": "list_type",
    "object": "model_type",
}


def _invalid_error_type(
    field_schema: dict[str, Any],
    schemas: dict[str, Any],
) -> str | None:
    field_schema = _resolve_schema(field_schema, schemas)

    if "enum" in field_schema:
        return "enum"

    if field_schema.get("format") == "email":
        return "value_error"

    if field_schema.get("format") == "uuid":
        return "uuid_parsing"

    return _SCHEMA_TYPE_TO_ERROR_TYPE.get(field_schema.get("type"))


def build_validation_examples(
    operation: dict[str, Any],
    path_item: dict[str, Any],
    schemas: dict[str, Any],
) -> dict[str, Any]:
    missing_issues: list[dict[str, str]] = []
    invalid_issues: list[dict[str, str]] = []

    request_body = operation.get("requestBody", {})
    content = request_body.get("content", {})

    media = content.get("application/json")
    if media is None and content:
        media = next(iter(content.values()))

    body_schema: dict[str, Any] = {}

    if media:
        body_schema = _resolve_schema(media.get("schema", {}), schemas)

    properties = body_schema.get("properties", {})
    required_fields = set(body_schema.get("required", []))

    for field in required_fields:
        missing_issues.append({"field": field, "code": _validation_code("missing")})

    for field, field_schema in properties.items():
        error_type = _invalid_error_type(field_schema, schemas)
        if error_type is not None:
            invalid_issues.append(
                {"field": field, "code": _validation_code(error_type)}
            )

    parameters = path_item.get("parameters", []) + operation.get("parameters", [])

    seen_missing: set[tuple[str, str]] = set()
    seen_invalid: set[tuple[str, str]] = set()

    for parameter in parameters:
        location = parameter.get("in")
        field = parameter.get("name", "")

        if location not in {"path", "query", "header", "cookie"}:
            continue

        identity = (location, field)

        if location != "path" and parameter.get("required"):
            if identity not in seen_missing:
                seen_missing.add(identity)
                missing_issues.append(
                    {"field": field, "code": _validation_code("missing")}
                )

        error_type = _invalid_error_type(parameter.get("schema", {}), schemas)

        if error_type is not None and identity not in seen_invalid:
            seen_invalid.add(identity)
            invalid_issues.append(
                {"field": field, "code": _validation_code(error_type)}
            )

    validation_code = _code(CommonErrorCodes.VALIDATION_ERROR)
    examples: dict[str, Any] = {}

    if missing_issues:
        examples["missing_required_fields"] = {
            "summary": "Required fields are missing",
            "value": {
                "error": {"code": validation_code, "issues": missing_issues},
            },
        }

    if invalid_issues:
        examples["invalid_field_values"] = {
            "summary": "Invalid field values",
            "value": {
                "error": {"code": validation_code, "issues": invalid_issues},
            },
        }

    return examples
