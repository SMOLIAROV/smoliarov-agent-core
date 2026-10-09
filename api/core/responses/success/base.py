from http import HTTPStatus
from typing import ClassVar

from pydantic import BaseModel, model_serializer
from pydantic.functional_serializers import SerializerFunctionWrapHandler

from api.core.responses.codes.success.common import CommonSuccessCodes


class SuccessResponse(BaseModel):
    status_code: ClassVar[int] = HTTPStatus.OK
    code: ClassVar[str] = CommonSuccessCodes.SUCCESS

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        if not hasattr(cls, "code"):
            raise TypeError(f"{cls.__name__} must define 'code'")

    @model_serializer(mode="wrap")
    def _serialize(self, handler: SerializerFunctionWrapHandler):
        serialized = handler(self)
        body: dict = {"code": type(self).code}
        if serialized:
            body["data"] = serialized
        return {"success": body}
