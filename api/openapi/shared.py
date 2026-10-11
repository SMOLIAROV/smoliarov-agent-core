from typing import Any

from api.core.responses.errors.handlers.validation import (
    PYDANTIC_TYPE_TO_CODE,
    ValidationErrorCodes,
)


def _code(value: object) -> str:
    return str(getattr(value, "value", value))


def _validation_code(error_type: str) -> str:
    value = PYDANTIC_TYPE_TO_CODE.get(
        error_type,
        ValidationErrorCodes.INVALID,
    )
    return _code(value)


def _resolve_schema(
    schema: dict[str, Any],
    schemas: dict[str, Any],
    depth: int = 0,
) -> dict[str, Any]:
    if depth > 20 or not isinstance(schema, dict):
        return {}

    ref = schema.get("$ref")

    if ref and ref.startswith("#/components/schemas/"):
        name = ref.rsplit("/", 1)[-1]
        resolved = schemas.get(name, {})
        siblings = {key: value for key, value in schema.items() if key != "$ref"}
        return {
            **_resolve_schema(resolved, schemas, depth + 1),
            **siblings,
        }

    if "allOf" in schema:
        result: dict[str, Any] = {}
        properties: dict[str, Any] = {}
        required: list[str] = []

        for part in schema["allOf"]:
            resolved = _resolve_schema(part, schemas, depth + 1)
            result.update(resolved)
            properties.update(resolved.get("properties", {}))
            required.extend(resolved.get("required", []))

        result.update(schema)

        if properties:
            result["properties"] = properties
        if required:
            result["required"] = list(dict.fromkeys(required))

        return result

    for union_key in ("anyOf", "oneOf"):
        if union_key not in schema:
            continue

        options = schema[union_key]
        non_null = [option for option in options if option.get("type") != "null"]

        if non_null:
            resolved = _resolve_schema(non_null[0], schemas, depth + 1)
            return {**resolved, **schema}

    return schema
