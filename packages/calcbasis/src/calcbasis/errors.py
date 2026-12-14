"""Agent-facing errors.

Every error tells the caller what went wrong *and* what to change (PRD FR-7).
"""

from __future__ import annotations

from typing import Any

# Stable error codes. Agents and validation cases match on these.
MISSING_UNIT = "missing_unit"
UNKNOWN_UNIT = "unknown_unit"
WRONG_DIMENSION = "wrong_dimension"
INVALID_VALUE = "invalid_value"
MISSING_INPUT = "missing_input"
UNKNOWN_INPUT = "unknown_input"
OUT_OF_SCOPE = "out_of_scope"
UNKNOWN_CALCULATION = "unknown_calculation"
VERSION_NOT_AVAILABLE = "version_not_available"
UNKNOWN_OUTPUT = "unknown_output"
NOT_AVAILABLE = "not_available"
INTERNAL_ERROR = "internal_error"


class CalcError(Exception):
    """A rejected request. Never carries a numeric result."""

    def __init__(
        self,
        code: str,
        message: str,
        hint: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.hint = hint
        self.details = details or {}

    def to_dict(self) -> dict[str, Any]:
        out: dict[str, Any] = {"code": self.code, "message": self.message}
        if self.hint:
            out["hint"] = self.hint
        if self.details:
            out["details"] = self.details
        return out
