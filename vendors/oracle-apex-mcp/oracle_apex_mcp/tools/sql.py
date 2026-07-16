"""REST-Enabled SQL MCP tools."""

from __future__ import annotations

from typing import Any

from oracle_apex_mcp.services import get_gateway
from oracle_apex_mcp.tools.response import tool_result


@tool_result
def apex_rest_sql(
    statement: str,
    offset: int = 0,
    limit: int = 100,
    include_metadata: bool = True,
) -> dict[str, Any]:
    """Run SQL via ORDS REST-Enabled SQL (/_/sql). Requires ORDS_REST_SQL_ENABLED=true."""
    return get_gateway().rest_sql.execute(
        statement,
        offset=offset,
        limit=limit,
        include_metadata=include_metadata,
    )
