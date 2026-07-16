"""MCP server entrypoint — ORDS HTTP gateway for Oracle APEX."""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any

from mcp.server.fastmcp import FastMCP

from oracle_apex_mcp import __version__
from oracle_apex_mcp.config import Settings, TransportMode, clear_settings_cache, get_settings
from oracle_apex_mcp.errors import DryRunSkipped, FeatureDisabledError, OrdsHttpError
from oracle_apex_mcp.services import Gateway, build_gateway

logger = logging.getLogger("oracle_apex_mcp")

mcp = FastMCP(
    "oracle-apex-mcp",
    instructions=(
        "Enterprise Oracle APEX MCP server. Communicates with APEX only via ORDS HTTPS "
        "(Database API + optional REST-Enabled SQL). Does NOT use Oracle wallets or "
        "ORACLE_DB_* environment variables."
    ),
)

_gateway: Gateway | None = None


def get_gateway() -> Gateway:
    """Lazy singleton gateway for process lifetime."""
    global _gateway
    if _gateway is None:
        _gateway = build_gateway()
    return _gateway


def reset_gateway() -> None:
    """Close and clear the gateway (tests / reconfiguration)."""
    global _gateway
    if _gateway is not None:
        _gateway.close()
        _gateway = None
    clear_settings_cache()


def _json(data: Any) -> str:
    return json.dumps(data, indent=2, default=str)


def _handle(exc: Exception) -> str:
    if isinstance(exc, DryRunSkipped):
        return _json(exc.to_dict())
    if isinstance(exc, OrdsHttpError):
        return _json(exc.to_dict())
    if isinstance(exc, FeatureDisabledError):
        return _json({"error": str(exc), "feature_disabled": True})
    logger.exception("Tool error")
    return _json({"error": str(exc), "type": type(exc).__name__})


@mcp.tool()
def apex_status() -> str:
    """Show server architecture, non-secret config, and wallet independence."""
    try:
        return _json(get_gateway().status())
    except Exception as exc:  # noqa: BLE001
        return _handle(exc)


@mcp.tool()
def apex_ping() -> str:
    """Probe ORDS connectivity (list workspaces or overview statistics)."""
    try:
        return _json(get_gateway().ping())
    except Exception as exc:  # noqa: BLE001
        return _handle(exc)


@mcp.tool()
def apex_list_workspaces() -> str:
    """List APEX workspaces visible through the ORDS Database API."""
    try:
        return _json(get_gateway().apex.list_workspaces())
    except Exception as exc:  # noqa: BLE001
        return _handle(exc)


@mcp.tool()
def apex_get_workspace(workspace: str | None = None) -> str:
    """Get details for a workspace. Defaults to APEX_WORKSPACE when omitted."""
    try:
        gw = get_gateway()
        ws = workspace or gw.settings.apex_workspace
        if not ws:
            raise ValueError("workspace is required (or set APEX_WORKSPACE)")
        return _json(gw.apex.get_workspace(ws))
    except Exception as exc:  # noqa: BLE001
        return _handle(exc)


@mcp.tool()
def apex_list_apps(workspace: str | None = None) -> str:
    """List applications in a workspace (defaults to APEX_WORKSPACE)."""
    try:
        return _json(get_gateway().apex.list_applications(workspace))
    except Exception as exc:  # noqa: BLE001
        return _handle(exc)


@mcp.tool()
def apex_get_app(application_id: int, as_export: bool = False, export_format: str | None = None) -> str:
    """Get application metadata, or the export body when as_export=true."""
    try:
        return _json(
            get_gateway().apex.get_application(
                application_id,
                as_export=as_export,
                export_format=export_format,
            )
        )
    except Exception as exc:  # noqa: BLE001
        return _handle(exc)


@mcp.tool()
def apex_export_app(
    application_id: int,
    destination_path: str,
    export_format: str | None = None,
) -> str:
    """Export an APEX application to a local file path via ORDS."""
    try:
        return _json(
            get_gateway().apex.export_application_to_file(
                application_id,
                destination_path,
                export_format=export_format,
            )
        )
    except Exception as exc:  # noqa: BLE001
        return _handle(exc)


@mcp.tool()
def apex_import_app(
    application_id: int,
    source_path: str,
    workspace: str | None = None,
    content_type: str = "application/sql",
) -> str:
    """Create or replace an APEX application from a local export file (PUT)."""
    try:
        path = Path(source_path)
        if not path.is_file():
            raise FileNotFoundError(f"Export file not found: {source_path}")
        return _json(
            get_gateway().apex.import_application(
                workspace,
                application_id,
                source=path,
                content_type=content_type,
            )
        )
    except Exception as exc:  # noqa: BLE001
        return _handle(exc)


@mcp.tool()
def apex_delete_app(application_id: int, workspace: str | None = None) -> str:
    """Delete an APEX application from a workspace."""
    try:
        return _json(get_gateway().apex.delete_application(workspace, application_id))
    except Exception as exc:  # noqa: BLE001
        return _handle(exc)


@mcp.tool()
def apex_stats(
    scope: str = "overview",
    workspace: str | None = None,
    application_id: int | None = None,
) -> str:
    """Fetch APEX statistics.

    scope: overview | instance | workspace | application
    """
    try:
        apex = get_gateway().apex
        key = scope.strip().lower()
        if key == "overview":
            data = apex.overview_statistics()
        elif key == "instance":
            data = apex.instance_statistics()
        elif key == "workspace":
            data = apex.workspace_statistics(workspace)
        elif key == "application":
            if application_id is None:
                raise ValueError("application_id is required when scope=application")
            data = apex.application_statistics(application_id)
        else:
            raise ValueError(
                "scope must be one of: overview, instance, workspace, application"
            )
        return _json({"scope": key, "data": data})
    except Exception as exc:  # noqa: BLE001
        return _handle(exc)


@mcp.tool()
def apex_rest_sql(
    statement: str,
    offset: int = 0,
    limit: int = 100,
    include_metadata: bool = True,
) -> str:
    """Run SQL via ORDS REST-Enabled SQL (/_/sql). Requires ORDS_REST_SQL_ENABLED=true."""
    try:
        return _json(
            get_gateway().rest_sql.execute(
                statement,
                offset=offset,
                limit=limit,
                include_metadata=include_metadata,
            )
        )
    except Exception as exc:  # noqa: BLE001
        return _handle(exc)


@mcp.tool()
def apex_architecture() -> str:
    """Explain why this server uses ORDS HTTP instead of wallet-based DB connections."""
    return _json(
        {
            "name": "oracle-apex-mcp",
            "version": __version__,
            "chosen_approach": "ORDS HTTP Gateway",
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
    )


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="oracle-apex-mcp",
        description="Enterprise Oracle APEX MCP server (ORDS HTTP gateway)",
    )
    parser.add_argument(
        "--transport",
        choices=[m.value for m in TransportMode],
        default=os.environ.get("MCP_TRANSPORT", TransportMode.STDIO.value),
    )
    parser.add_argument("--host", default=os.environ.get("MCP_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("MCP_PORT", "8000")))
    parser.add_argument("--path", default=os.environ.get("MCP_PATH", "/mcp"))
    parser.add_argument(
        "--log-level",
        default=os.environ.get("LOG_LEVEL", "INFO"),
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> None:
    """CLI entrypoint."""
    args = _parse_args(argv)
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        stream=sys.stderr,
    )

    # Eager-validate settings for non-stdio so misconfig fails fast.
    # For stdio, still validate — AI clients expect a clear startup error.
    try:
        settings = get_settings()
        logger.info(
            "Starting oracle-apex-mcp %s (transport=%s, base=%s)",
            __version__,
            args.transport,
            settings.ords_base_url,
        )
    except Exception as exc:  # noqa: BLE001
        logger.error("Configuration error: %s", exc)
        raise SystemExit(f"Configuration error: {exc}") from exc

    transport = args.transport
    if transport == TransportMode.STDIO.value:
        mcp.run(transport="stdio")
    elif transport == TransportMode.STREAMABLE_HTTP.value:
        mcp.run(transport="streamable-http", host=args.host, port=args.port, path=args.path)
    elif transport == TransportMode.SSE.value:
        mcp.run(transport="sse", host=args.host, port=args.port)
    else:
        raise SystemExit(f"Unsupported transport: {transport}")


if __name__ == "__main__":
    main()
