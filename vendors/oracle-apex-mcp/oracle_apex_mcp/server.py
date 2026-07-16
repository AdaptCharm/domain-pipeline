"""Backward-compatible module for entrypoints and tests.

Prefer ``oracle_apex_mcp.cli:main`` and ``oracle_apex_mcp.tools`` for new code.
"""

from __future__ import annotations

from oracle_apex_mcp.app import create_mcp
from oracle_apex_mcp.cli import main
from oracle_apex_mcp.services import get_gateway, reset_gateway
from oracle_apex_mcp.tools import (
    apex_architecture,
    apex_delete_app,
    apex_export_app,
    apex_get_app,
    apex_get_workspace,
    apex_import_app,
    apex_list_apps,
    apex_list_workspaces,
    apex_ping,
    apex_rest_sql,
    apex_stats,
    apex_status,
    register_tools,
)

# Default MCP instance for hosts that import ``oracle_apex_mcp.server:mcp``.
mcp = create_mcp()

__all__ = [
    "apex_architecture",
    "apex_delete_app",
    "apex_export_app",
    "apex_get_app",
    "apex_get_workspace",
    "apex_import_app",
    "apex_list_apps",
    "apex_list_workspaces",
    "apex_ping",
    "apex_rest_sql",
    "apex_stats",
    "apex_status",
    "create_mcp",
    "get_gateway",
    "main",
    "mcp",
    "register_tools",
    "reset_gateway",
]
