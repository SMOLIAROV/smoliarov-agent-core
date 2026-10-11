from typing import Any

from api.openapi.shared import _resolve_schema


def _register_definitions(
    value: Any,
    components: dict[str, Any],
) -> None:
    if isinstance(value, list):
        for item in value:
            _register_definitions(item, components)
        return

    if not isinstance(value, dict):
        return

    definitions = value.pop("$defs", {})

    for name, definition in definitions.items():
        _register_definitions(definition, components)
        components.setdefault(name, definition)

    for nested in value.values():
        _register_definitions(nested, components)


def _schema_example(
    field_schema: dict[str, Any],
    components: dict[str, Any],
    depth: int = 0,
) -> Any:
    if depth > 20:
        return {}

    field_schema = _resolve_schema(field_schema, components, depth)

    if "const" in field_schema:
        return field_schema["const"]

    if "enum" in field_schema and field_schema["enum"]:
        return field_schema["enum"][0]

    if "default" in field_schema:
        return field_schema["default"]

    examples = field_schema.get("examples")
    if examples:
        return examples[0]

    for key in ("anyOf", "oneOf"):
        if key in field_schema:
            options = [
                option for option in field_schema[key] if option.get("type") != "null"
            ]

            if options:
                return _schema_example(options[0], components, depth + 1)

            return None

    field_type = field_schema.get("type")
    field_format = field_schema.get("format")

    if field_type == "object" or "properties" in field_schema:
        properties = field_schema.get("properties", {})

        if properties:
            return {
                name: _schema_example(property_schema, components, depth + 1)
                for name, property_schema in properties.items()
            }

        additional = field_schema.get("additionalProperties")

        if isinstance(additional, dict):
            return {
                "additionalProp1": _schema_example(additional, components, depth + 1)
            }

        return {}

    if field_type == "array":
        return [_schema_example(field_schema.get("items", {}), components, depth + 1)]

    if field_type == "string":
        format_examples = {
            "email": "user@example.com",
            "uuid": "00000000-0000-0000-0000-000000000000",
            "date": "2026-01-01",
            "date-time": "2026-01-01T00:00:00Z",
            "uri": "https://example.com",
            "uri-reference": "/example",
        }

        return format_examples.get(field_format, "string")

    if field_type == "integer":
        return 0
    if field_type == "number":
        return 0.0
    if field_type == "boolean":
        return True
    if field_type == "null":
        return None

    return {}
