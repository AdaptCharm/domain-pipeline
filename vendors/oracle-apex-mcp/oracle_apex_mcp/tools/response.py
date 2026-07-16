"""Shared MCP tool response helpers (JSON serialisation + error mapping)."""

from __future__ import annotations

import json
import logging
from collections.abc import Callable
from functools import wraps
from typing import Any, ParamSpec, TypeVar

from oracle_apex_mcp.domain.errors import DryRunSkipped, FeatureDisabledError, OrdsHttpError

logger = logging.getLogger("oracle_apex_mcp.tools")

P = ParamSpec("P")
R = TypeVar("R")


def to_json(data: Any) -> str:
    return json.dumps(data, indent=2, default=str)


def format_exception(exc: BaseException) -> str:
    if isinstance(exc, DryRunSkipped):
        return to_json(exc.to_dict())
    if isinstance(exc, OrdsHttpError):
        return to_json(exc.to_dict())
    if isinstance(exc, FeatureDisabledError):
        return to_json({"error": str(exc), "feature_disabled": True})
    if isinstance(exc, (ValueError, FileNotFoundError, OSError)):
        return to_json({"error": str(exc), "type": type(exc).__name__})
    logger.exception("Unexpected tool error")
    return to_json({"error": str(exc), "type": type(exc).__name__})


def tool_result(fn: Callable[P, Any]) -> Callable[P, str]:
    """Decorator: run tool body and always return a JSON string (including errors)."""

    @wraps(fn)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> str:
        try:
            result = fn(*args, **kwargs)
            if isinstance(result, str):
                return result
            return to_json(result)
        except Exception as exc:  # intentional boundary: MCP tools must not raise
            return format_exception(exc)

    return wrapper
