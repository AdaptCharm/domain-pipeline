"""Single source of truth for architecture messaging exposed to MCP clients."""

from __future__ import annotations

from typing import Any

from oracle_apex_mcp import __version__
from oracle_apex_mcp.config.constants import PACKAGE_NAME

ARCHITECTURE_ID = "ords-http-gateway"


def architecture_overview() -> dict[str, Any]:
    """Describe the chosen design and rejected alternatives (used by MCP tools)."""
    return {
        "name": PACKAGE_NAME,
        "version": __version__,
        "chosen_approach": "ORDS HTTP Gateway",
        "architecture": ARCHITECTURE_ID,
        "wallet_required": False,
        "uses_oracle_db_env": False,
        "rejected_approaches": [
            {
                "name": "Direct oracledb + wallet (community apex-mcp)",
                "reason": (
                    "Requires ORACLE_DB_USER/PASS/DSN and wallet files that "
                    "enterprise individual accounts cannot obtain."
                ),
            },
            {
                "name": "SQLcl MCP",
                "reason": "Still needs a database session and similar credentials.",
            },
            {
                "name": "Browser App Builder automation",
                "reason": "Fragile under SSO/MFA and unsuitable for CI/CD.",
            },
        ],
        "transport": "HTTPS to ORDS only",
        "capabilities": {
            "lifecycle": [
                "list/get workspaces",
                "list/get/export/import/delete applications",
                "instance/workspace/application statistics",
            ],
            "optional_sql": "REST-Enabled SQL when ORDS_REST_SQL_ENABLED=true",
            "extension_point": (
                "Workspace ORDS bridge module for finer APEX metadata operations"
            ),
        },
        "docs": "See vendors/oracle-apex-mcp/ARCHITECTURE.md",
    }
