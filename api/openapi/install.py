from typing import Any

from fastapi import FastAPI

from api.core.responses.codes.errors import CommonErrorCodes
from api.core.responses.errors.handlers.validation import (
    PYDANTIC_TYPE_TO_CODE,
    ValidationErrorCodes,
)
from api.openapi.errors import merge_internal_error
from api.openapi.shared import _code, _validation_code
from api.openapi.success import _add_success_examples
from api.openapi.validation import build_validation_examples

HTTP_METHODS = {
    "get",
    "post",
    "put",
    "patch",
    "delete",
    "options",
    "head",
    "trace",
}


def install_auto_openapi(app: FastAPI) -> None:
    original_openapi = app.openapi

    validation_codes = sorted(
        {_validation_code(error_type) for error_type in PYDANTIC_TYPE_TO_CODE}
        | {_code(ValidationErrorCodes.INVALID)}
    )

    app.openapi_schema = None

    def custom_openapi() -> dict[str, Any]:
        if app.openapi_schema is not None:
            return app.openapi_schema

        schema = original_openapi()

        components = schema.setdefault("components", {}).setdefault("schemas", {})

        components.setdefault(
            "ApiErrorResponse",
            {
                "title": "ApiErrorResponse",
                "type": "object",
                "properties": {
                    "error": {
                        "type": "object",
                        "properties": {"code": {"type": "string"}},
                        "required": ["code"],
                    }
                },
                "required": ["error"],
            },
        )

        components.setdefault(
            "ApiValidationErrorResponse",
            {
                "title": "ApiValidationErrorResponse",
                "type": "object",
                "properties": {
                    "error": {
                        "type": "object",
                        "properties": {
                            "code": {
                                "type": "string",
                                "enum": [_code(CommonErrorCodes.VALIDATION_ERROR)],
                            },
                            "issues": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "field": {"type": "string"},
                                        "code": {
                                            "type": "string",
                                            "enum": validation_codes,
                                        },
                                    },
                                    "required": ["field", "code"],
                                },
                            },
                        },
                        "required": ["code", "issues"],
                    }
                },
                "required": ["error"],
            },
        )

        internal_example_entry = {
            "summary": "Internal server error",
            "value": {"error": {"code": _code(CommonErrorCodes.INTERNAL_ERROR)}},
        }

        for path, path_item in schema.get("paths", {}).items():
            for method, operation in path_item.items():
                if method.lower() not in HTTP_METHODS:
                    continue

                responses = operation.setdefault("responses", {})

                merge_internal_error(responses, internal_example_entry)

                has_validation = (
                    "422" in responses
                    or "requestBody" in operation
                    or bool(operation.get("parameters"))
                    or bool(path_item.get("parameters"))
                )

                if not has_validation:
                    continue

                examples = build_validation_examples(operation, path_item, components)

                validation_content: dict[str, Any] = {
                    "schema": {
                        "$ref": "#/components/schemas/ApiValidationErrorResponse"
                    }
                }

                if examples:
                    validation_content["examples"] = examples

                responses["422"] = {
                    "description": "Request validation error",
                    "content": {"application/json": validation_content},
                }

        _add_success_examples(app, schema)

        app.openapi_schema = schema
        return schema

    app.openapi = custom_openapi
