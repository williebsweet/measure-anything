"""Thin wrapper for stdin/stdout JSON scripts with Pydantic validation."""

import json
import sys
from datetime import UTC, datetime
from typing import TypeVar

from pydantic import BaseModel, ValidationError

T_In = TypeVar("T_In", bound=BaseModel)
T_Out = TypeVar("T_Out", bound=BaseModel)


def run_script(
    input_model: type[T_In],
    compute_fn: "callable[[T_In], T_Out]",
) -> None:
    """Read JSON from stdin, validate, call compute_fn, write JSON to stdout.

    On validation error or exception, writes JSON error to stderr and exits 1.
    """
    try:
        raw = json.load(sys.stdin)
    except json.JSONDecodeError as e:
        _error_exit(f"Invalid JSON input: {e}")

    try:
        validated_input = input_model.model_validate(raw)
    except ValidationError as e:
        _error_exit(f"Input validation failed: {e}")

    try:
        result = compute_fn(validated_input)
    except Exception as e:
        _error_exit(f"Computation failed: {e}")

    json.dump(result.model_dump(mode="json"), sys.stdout, indent=2)
    sys.stdout.write("\n")


def _error_exit(message: str) -> None:
    json.dump({"error": message}, sys.stderr, indent=2)
    sys.stderr.write("\n")
    sys.exit(1)


def utc_now_iso() -> str:
    """Return current UTC time as ISO 8601 string."""
    return datetime.now(UTC).isoformat()
