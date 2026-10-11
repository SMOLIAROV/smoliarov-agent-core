from http import HTTPStatus
from typing import Any, ClassVar

from pydantic import BaseModel, model_serializer
from pydantic.functional_serializers import SerializerFunctionWrapHandler
from typing_extensions import NotRequired, TypedDict

from api.core.responses.codes.success.common import CommonSuccessCodes


class SuccessBody(TypedDict):
    code: str
    data: NotRequired[dict[str, Any]]


class SuccessEnvelope(TypedDict):
    success: SuccessBody


class SuccessResponse(BaseModel):
    status_code: ClassVar[int] = HTTPStatus.OK
    code: ClassVar[str] = CommonSuccessCodes.SUCCESS

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if not hasattr(cls, "code"):
            raise TypeError(f"{cls.__name__} must define 'code'")

    @model_serializer(mode="wrap", return_type=SuccessEnvelope)
    def _serialize(
        self,
        handler: SerializerFunctionWrapHandler,
    ) -> SuccessEnvelope:
        serialized = handler(self)

        body: SuccessBody = {"code": type(self).code}

        if serialized:
            body["data"] = serialized

        return {"success": body}
