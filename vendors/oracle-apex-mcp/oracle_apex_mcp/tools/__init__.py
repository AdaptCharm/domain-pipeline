"""MCP tool handlers and registration."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from mcp.server.fastmcp import FastMCP

from oracle_apex_mcp.tools.applications import (
    apex_delete_app,
    apex_export_app,
    apex_get_app,
    apex_import_app,
    apex_list_apps,
)
from oracle_apex_mcp.tools.meta import apex_architecture, apex_ping, apex_status
from oracle_apex_mcp.tools.sql import apex_rest_sql
from oracle_apex_mcp.tools.stats import apex_stats
from oracle_apex_mcp.tools.workspaces import apex_get_workspace, apex_list_workspaces

# Explicit registration list keeps server composition declarative and DRY.
TOOL_HANDLERS: tuple[Callable[..., Any], ...] = (
    apex_architecture,
    apex_status,
    apex_ping,
    apex_list_workspaces,
    apex_get_workspace,
    apex_list_apps,
    apex_get_app,
    apex_export_app,
    apex_import_app,
    apex_delete_app,
    apex_stats,
    apex_rest_sql,
)


def register_tools(mcp: FastMCP) -> None:
    """Register all package tools on a FastMCP instance."""
    for handler in TOOL_HANDLERS:
        mcp.tool()(handler)


__all__ = [
    "TOOL_HANDLERS",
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
    "register_tools",
]
