"""Application lifecycle MCP tools."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from oracle_apex_mcp.services import get_gateway
from oracle_apex_mcp.tools.response import tool_result


@tool_result
def apex_list_apps(workspace: str | None = None) -> Any:
    """List applications in a workspace (defaults to APEX_WORKSPACE)."""
    return get_gateway().apex.list_applications(workspace)


@tool_result
def apex_get_app(
    application_id: int,
    as_export: bool = False,
    export_format: str | None = None,
) -> Any:
    """Get application metadata, or the export body when as_export=true."""
    return get_gateway().apex.get_application(
        application_id,
        as_export=as_export,
        export_format=export_format,
    )


@tool_result
def apex_export_app(
    application_id: int,
    destination_path: str,
    export_format: str | None = None,
) -> dict[str, Any]:
    """Export an APEX application to a local file path via ORDS."""
    return get_gateway().apex.export_application_to_file(
        application_id,
        destination_path,
        export_format=export_format,
    )


@tool_result
def apex_import_app(
    application_id: int,
    source_path: str,
    workspace: str | None = None,
    content_type: str = "application/sql",
) -> dict[str, Any]:
    """Create or replace an APEX application from a local export file (PUT)."""
    path = Path(source_path)
    if not path.is_file():
        raise FileNotFoundError(f"Export file not found: {source_path}")
    return get_gateway().apex.import_application(
        workspace,
        application_id,
        source=path,
        content_type=content_type,
    )


@tool_result
def apex_delete_app(application_id: int, workspace: str | None = None) -> dict[str, Any]:
    """Delete an APEX application from a workspace."""
    return get_gateway().apex.delete_application(workspace, application_id)
