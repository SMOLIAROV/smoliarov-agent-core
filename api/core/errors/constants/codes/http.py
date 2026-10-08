from api.core.errors.constants.codes.base import BaseCode


class HttpCode(BaseCode, prefix="HTTP."):
    @classmethod
    def for_status(cls, status_code: int) -> str:
        return f"{cls._prefix}{status_code}"
