from api.core.responses.errors.constants.codes import BaseCode


class ValidationCode(BaseCode):
    INVALID = "INVALID"
    FIELD_REQUIRED = "FIELD_REQUIRED"
    INVALID_TYPE = "INVALID_TYPE"
    INVALID_VALUE = "INVALID_VALUE"
    TOO_SHORT = "TOO_SHORT"
    TOO_LONG = "TOO_LONG"
    TOO_SMALL = "TOO_SMALL"
    TOO_LARGE = "TOO_LARGE"


PYDANTIC_TYPE_TO_CODE: dict[str, str] = {
    "missing": ValidationCode.FIELD_REQUIRED,
    "string_type": ValidationCode.INVALID_TYPE,
    "int_type": ValidationCode.INVALID_TYPE,
    "float_type": ValidationCode.INVALID_TYPE,
    "bool_type": ValidationCode.INVALID_TYPE,
    "list_type": ValidationCode.INVALID_TYPE,
    "dict_type": ValidationCode.INVALID_TYPE,
    "string_too_short": ValidationCode.TOO_SHORT,
    "string_too_long": ValidationCode.TOO_LONG,
    "value_error": ValidationCode.INVALID_VALUE,
    "greater_than": ValidationCode.TOO_SMALL,
    "greater_than_equal": ValidationCode.TOO_SMALL,
    "less_than": ValidationCode.TOO_LARGE,
    "less_than_equal": ValidationCode.TOO_LARGE,
}
