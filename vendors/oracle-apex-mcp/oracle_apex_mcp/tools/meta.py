"""Meta / diagnostics MCP tools."""

from __future__ import annotations

from typing import Any

from oracle_apex_mcp.domain.architecture import architecture_overview
from oracle_apex_mcp.services import get_gateway
from oracle_apex_mcp.tools.response import tool_result


@tool_result
def apex_architecture() -> dict[str, Any]:
    """Explain why this server uses ORDS HTTP instead of wallet-based DB connections."""
    return architecture_overview()


@tool_result
def apex_status() -> dict[str, Any]:
    """Show server architecture, non-secret config, and wallet independence."""
    return get_gateway().status()


@tool_result
def apex_ping() -> dict[str, Any]:
    """Probe ORDS connectivity (list workspaces or overview statistics)."""
    return get_gateway().ping()
