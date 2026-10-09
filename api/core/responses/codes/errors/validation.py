from api.core.responses.codes.errors import BaseCode


class ValidationErrorCodes(BaseCode):
    INVALID = "INVALID"
    FIELD_REQUIRED = "FIELD_REQUIRED"
    INVALID_TYPE = "INVALID_TYPE"
    INVALID_VALUE = "INVALID_VALUE"
    TOO_SHORT = "TOO_SHORT"
    TOO_LONG = "TOO_LONG"
    TOO_SMALL = "TOO_SMALL"
    TOO_LARGE = "TOO_LARGE"


PYDANTIC_TYPE_TO_CODE: dict[str, str] = {
    "missing": ValidationErrorCodes.FIELD_REQUIRED,
    "string_type": ValidationErrorCodes.INVALID_TYPE,
    "int_type": ValidationErrorCodes.INVALID_TYPE,
    "float_type": ValidationErrorCodes.INVALID_TYPE,
    "bool_type": ValidationErrorCodes.INVALID_TYPE,
    "list_type": ValidationErrorCodes.INVALID_TYPE,
    "dict_type": ValidationErrorCodes.INVALID_TYPE,
    "string_too_short": ValidationErrorCodes.TOO_SHORT,
    "string_too_long": ValidationErrorCodes.TOO_LONG,
    "value_error": ValidationErrorCodes.INVALID_VALUE,
    "greater_than": ValidationErrorCodes.TOO_SMALL,
    "greater_than_equal": ValidationErrorCodes.TOO_SMALL,
    "less_than": ValidationErrorCodes.TOO_LARGE,
    "less_than_equal": ValidationErrorCodes.TOO_LARGE,
}
