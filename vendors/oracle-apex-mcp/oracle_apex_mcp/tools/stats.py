"""Statistics MCP tools."""

from __future__ import annotations

from typing import Any

from oracle_apex_mcp.services import get_gateway
from oracle_apex_mcp.tools.response import tool_result

_VALID_SCOPES = frozenset({"overview", "instance", "workspace", "application"})


@tool_result
def apex_stats(
    scope: str = "overview",
    workspace: str | None = None,
    application_id: int | None = None,
) -> dict[str, Any]:
    """Fetch APEX statistics.

    scope: overview | instance | workspace | application
    """
    apex = get_gateway().apex
    key = scope.strip().lower()
    if key not in _VALID_SCOPES:
        raise ValueError(
            "scope must be one of: overview, instance, workspace, application"
        )
    if key == "overview":
        data = apex.overview_statistics()
    elif key == "instance":
        data = apex.instance_statistics()
    elif key == "workspace":
        data = apex.workspace_statistics(workspace)
    else:
        if application_id is None:
            raise ValueError("application_id is required when scope=application")
        data = apex.application_statistics(application_id)
    return {"scope": key, "data": data}
