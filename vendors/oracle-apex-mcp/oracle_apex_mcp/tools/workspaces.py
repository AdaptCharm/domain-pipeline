"""Workspace MCP tools."""

from __future__ import annotations

from typing import Any

from oracle_apex_mcp.services import get_gateway
from oracle_apex_mcp.tools.response import tool_result


@tool_result
def apex_list_workspaces() -> Any:
    """List APEX workspaces visible through the ORDS Database API."""
    return get_gateway().apex.list_workspaces()


@tool_result
def apex_get_workspace(workspace: str | None = None) -> Any:
    """Get details for a workspace. Defaults to APEX_WORKSPACE when omitted."""
    gateway = get_gateway()
    ws = gateway.settings.resolve_workspace(workspace)
    return gateway.apex.get_workspace(ws)
