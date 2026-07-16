"""Domain and transport errors for the ORDS gateway."""

from __future__ import annotations

from typing import Any


class OracleApexMcpError(Exception):
    """Base error for this package."""


class ConfigurationError(OracleApexMcpError):
    """Invalid or incomplete configuration."""


class OrdsHttpError(OracleApexMcpError):
    """HTTP failure talking to ORDS."""

    def __init__(
        self,
        message: str,
        *,
        status_code: int | None = None,
        url: str | None = None,
        body: str | None = None,
    ) -> None:
        super().__init__(message)
        self.status_code = status_code
        self.url = url
        self.body = body

    def to_dict(self) -> dict[str, Any]:
        return {
            "error": str(self),
            "status_code": self.status_code,
            "url": self.url,
            "body": self.body,
        }


class FeatureDisabledError(OracleApexMcpError):
    """Raised when a gated capability (e.g. REST SQL) is disabled."""


class DryRunSkipped(OracleApexMcpError):
    """Mutating call skipped because dry-run mode is enabled."""

    def __init__(self, operation: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(f"Dry-run: skipped {operation}")
        self.operation = operation
        self.details = details or {}

    def to_dict(self) -> dict[str, Any]:
        return {
            "dry_run": True,
            "skipped": self.operation,
            "details": self.details,
        }
