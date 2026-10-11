import types
from collections.abc import Iterable, Iterator
from copy import deepcopy
from typing import Annotated, Any, TypeGuard, Union, get_args, get_origin

from fastapi import FastAPI
from pydantic import TypeAdapter

from api.core.responses.success.base import SuccessResponse
from api.openapi.schema_builder import (
    _register_definitions,
    _schema_example,
)
from api.openapi.shared import _code


def _success_response_schema(
    response_model: type[SuccessResponse],
    components: dict[str, Any],
) -> dict[str, Any]:
    code = _code(response_model.code)

    data_properties: dict[str, Any] = {}
    data_required: list[str] = []

    for field_name, field in response_model.model_fields.items():
        if field.exclude is True:
            continue

        annotation = field.annotation

        if field.metadata:
            annotation = Annotated[annotation, *field.metadata]

        try:
            field_schema = TypeAdapter(annotation).json_schema(
                ref_template="#/components/schemas/{model}",
            )
        except Exception:
            field_schema = {}

        _register_definitions(field_schema, components)

        if field.title:
            field_schema.setdefault("title", field.title)
        if field.description:
            field_schema.setdefault("description", field.description)
        if field.examples:
            field_schema.setdefault("examples", field.examples)

        property_name = field.serialization_alias or field.alias or field_name
        data_properties[property_name] = field_schema

        if field.is_required():
            data_required.append(property_name)

    success_properties: dict[str, Any] = {
        "code": {
            "type": "string",
            "enum": [code],
            "example": code,
        }
    }

    if data_properties:
        data_schema: dict[str, Any] = {
            "type": "object",
            "properties": data_properties,
        }
        if data_required:
            data_schema["required"] = data_required
        success_properties["data"] = data_schema

    return {
        "type": "object",
        "properties": {
            "success": {
                "type": "object",
                "properties": success_properties,
                "required": ["code"],
            }
        },
        "required": ["success"],
    }


def _is_success_model(value: object) -> TypeGuard[type[SuccessResponse]]:
    return isinstance(value, type) and issubclass(value, SuccessResponse)


def _success_models_from_response_model(
    response_model: object,
) -> list[type[SuccessResponse]]:
    if _is_success_model(response_model):
        return [response_model]

    origin = get_origin(response_model)
    if origin is Union or origin is types.UnionType:
        return [arg for arg in get_args(response_model) if _is_success_model(arg)]

    return []


def _success_models_from_route(route: Any) -> list[type[SuccessResponse]]:
    models = _success_models_from_response_model(getattr(route, "response_model", None))
    seen: set[type[SuccessResponse]] = set(models)

    for response in (getattr(route, "responses", None) or {}).values():
        model = response.get("model") if isinstance(response, dict) else None
        if _is_success_model(model) and model not in seen:
            models.append(model)
            seen.add(model)

    return models


def _iter_api_routes(routes: Iterable[Any]) -> Iterator[Any]:
    for route in routes:
        original = getattr(route, "original_router", None)
        if original is not None:
            yield from _iter_api_routes(original.routes)
            continue

        nested = getattr(route, "routes", None)
        if nested:
            yield from _iter_api_routes(nested)
            continue

        yield route


def _match_schema_path(
    schema: dict[str, Any],
    route_path: str,
) -> str | None:
    paths = schema.get("paths", {})

    if route_path in paths:
        return route_path

    for key in paths:
        if key.endswith(route_path):
            return key

    return None


def _response_status(
    responses: dict[str, Any],
    response_model: type[SuccessResponse],
) -> str | None:
    model_ref = f"/{response_model.__name__}"
    for status, response in responses.items():
        ref = (
            response.get("content", {})
            .get("application/json", {})
            .get("schema", {})
            .get("$ref", "")
        )
        if ref.endswith(model_ref):
            return status
    return None


def _add_success_examples(
    app: FastAPI,
    schema: dict[str, Any],
) -> None:
    components = schema.setdefault("components", {}).setdefault("schemas", {})

    for route in _iter_api_routes(app.routes):
        models = _success_models_from_route(route)
        if not models:
            continue

        route_path = getattr(route, "path_format", route.path)
        matched = _match_schema_path(schema, route_path)
        if matched is None:
            continue

        path_item = schema["paths"][matched]

        for method in getattr(route, "methods", None) or set():
            operation = path_item.get(method.lower())
            if operation is None:
                continue

            responses = operation.setdefault("responses", {})

            for response_model in models:
                response_schema = _success_response_schema(response_model, components)

                example: dict[str, Any] = {
                    "success": {"code": _code(response_model.code)}
                }

                success_schema = response_schema["properties"]["success"]
                if "data" in success_schema["properties"]:
                    example["success"]["data"] = _schema_example(
                        success_schema["properties"]["data"], components
                    )

                target_status = _response_status(responses, response_model)
                if target_status is None:
                    target_status = str(getattr(route, "status_code", None) or 200)

                response = responses.setdefault(
                    target_status,
                    {"description": "Successful Response"},
                )

                content = response.setdefault("content", {}).setdefault(
                    "application/json", {}
                )

                content["schema"] = deepcopy(response_schema)
                content.pop("examples", None)
                content["example"] = example
