"""Composition root: construct the FastMCP application."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from oracle_apex_mcp.config import PACKAGE_NAME, Settings
from oracle_apex_mcp.tools import register_tools

INSTRUCTIONS = (
    "Enterprise Oracle APEX MCP server. Communicates with APEX only via ORDS HTTPS "
    "(Database API + optional REST-Enabled SQL). Does NOT use Oracle wallets or "
    "ORACLE_DB_* environment variables."
)


def create_mcp(settings: Settings | None = None) -> FastMCP:
    """Build a configured FastMCP server with all tools registered.

    Host/port/path for HTTP transports are taken from settings (or defaults),
    because ``FastMCP.run()`` does not accept those kwargs.
    """
    host = "127.0.0.1"
    port = 8000
    path = "/mcp"
    if settings is not None:
        host = settings.mcp_host
        port = settings.mcp_port
        path = settings.mcp_path

    mcp = FastMCP(
        PACKAGE_NAME,
        instructions=INSTRUCTIONS,
        host=host,
        port=port,
        streamable_http_path=path,
    )
    register_tools(mcp)
    return mcp
