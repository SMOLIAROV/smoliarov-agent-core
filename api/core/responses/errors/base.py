from http import HTTPStatus

from api.core.responses.codes.errors import CommonErrorCodes


class AppError(Exception):
    status_code: int = HTTPStatus.INTERNAL_SERVER_ERROR
    code: str = CommonErrorCodes.INTERNAL_ERROR
    detail: str = "Internal server error"

    def __init__(self, detail: str | None = None) -> None:
        if detail is not None:
            self.detail = detail
        super().__init__(self.detail)

    def __str__(self) -> str:
        return self.detail


class DomainError(AppError):
    pass


class InfrastructureError(AppError):
    pass
