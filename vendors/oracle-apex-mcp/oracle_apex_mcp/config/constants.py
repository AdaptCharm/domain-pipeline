"""Shared constants for configuration and diagnostics."""

from __future__ import annotations

# Wallet / direct-DB variables used by community MCP servers.
# This package never reads them; status tools may surface them if present.
FORBIDDEN_WALLET_ENV_VARS: frozenset[str] = frozenset(
    {
        "ORACLE_DB_USER",
        "ORACLE_DB_PASS",
        "ORACLE_DSN",
        "ORACLE_WALLET_DIR",
        "ORACLE_WALLET_PASSWORD",
    }
)

PACKAGE_NAME = "oracle-apex-mcp"
USER_AGENT = f"{PACKAGE_NAME}/0.1.0"
DB_API_VERSIONS: frozenset[str] = frozenset({"stable", "latest"})
