"""Null-rejecting base of the generated IR models and the strict JSON reader (ADR-0006)."""

import json
from collections.abc import Mapping
from typing import Any, cast

from pydantic import BaseModel, ConfigDict, model_validator

MAX_INT = 2**53  # C1 plan section 4, canonical form


class ParseRejection(ValueError):
    """Rejected by the strict reader. The message is a fixed reason, never input text."""


class IrModel(BaseModel):
    """An optional property is omitted, never null."""

    # IR input can hold PII (sign-in IPs), so validation errors must not echo it.
    model_config = ConfigDict(hide_input_in_errors=True)

    @model_validator(mode="before")
    @classmethod
    def _reject_null(cls, data: Any) -> Any:
        if isinstance(data, Mapping) and None in cast(Mapping[object, object], data).values():
            raise ValueError("null is not allowed; omit an optional property")
        return cast(Any, data)


def _pairs(items: list[tuple[str, Any]]) -> dict[str, Any]:
    result = dict(items)
    if len(result) != len(items):
        raise ParseRejection("duplicateKey")
    return result


def _float(_: str) -> Any:
    raise ParseRejection("floatToken")


def _constant(_: str) -> Any:
    raise ParseRejection("nonFiniteToken")


def _int(token: str) -> int:
    # The length check comes first: int() itself raises on very long tokens.
    if len(token) > len(str(-MAX_INT)) or abs(int(token)) > MAX_INT:
        raise ParseRejection("integerRange")
    return int(token)


def strict_loads(text: str) -> Any:
    """Reject duplicate keys, trailing text, floats, NaN, Infinity and integers beyond 2^53."""
    if text.startswith("\ufeff"):
        raise ParseRejection("byteOrderMark")
    try:
        return json.loads(
            text,
            object_pairs_hook=_pairs,
            parse_float=_float,
            parse_constant=_constant,
            parse_int=_int,
        )
    except json.JSONDecodeError as error:
        # `from None`: the decode error carries the whole document.
        reason = "trailingText" if error.msg == "Extra data" else "invalidJson"
        raise ParseRejection(reason) from None
    except RecursionError:
        raise ParseRejection("tooDeep") from None
