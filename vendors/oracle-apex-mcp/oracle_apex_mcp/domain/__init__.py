"""Domain layer: errors and architecture facts (no I/O)."""

from __future__ import annotations

from oracle_apex_mcp.domain.architecture import ARCHITECTURE_ID, architecture_overview
from oracle_apex_mcp.domain.errors import (
    ConfigurationError,
    DryRunSkipped,
    FeatureDisabledError,
    OracleApexMcpError,
    OrdsHttpError,
)

__all__ = [
    "ARCHITECTURE_ID",
    "ConfigurationError",
    "DryRunSkipped",
    "FeatureDisabledError",
    "OracleApexMcpError",
    "OrdsHttpError",
    "architecture_overview",
]
