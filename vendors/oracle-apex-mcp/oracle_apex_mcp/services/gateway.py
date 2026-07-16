"""Application service: ORDS gateway facade used by MCP tools."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from oracle_apex_mcp import __version__
from oracle_apex_mcp.config import PACKAGE_NAME, Settings, assert_no_wallet_env, get_settings
from oracle_apex_mcp.domain.architecture import ARCHITECTURE_ID
from oracle_apex_mcp.domain.errors import OrdsHttpError
from oracle_apex_mcp.infra.auth import AuthProvider, build_auth_provider
from oracle_apex_mcp.infra.http import OrdsHttpClient
from oracle_apex_mcp.infra.ords_apex import OrdsApexClient
from oracle_apex_mcp.infra.rest_sql import RestSqlClient


@dataclass
class Gateway:
    """Aggregate ORDS clients for tool handlers."""

    settings: Settings
    http: OrdsHttpClient
    apex: OrdsApexClient
    rest_sql: RestSqlClient
    auth: AuthProvider

    def close(self) -> None:
        self.http.close()

    def status(self) -> dict[str, Any]:
        return {
            "server": PACKAGE_NAME,
            "version": __version__,
            "architecture": ARCHITECTURE_ID,
            "wallet_required": False,
            "forbidden_wallet_env_present": assert_no_wallet_env(),
            "note": (
                "This MCP never uses ORACLE_DB_* or wallet variables. "
                "It communicates with APEX exclusively through ORDS over HTTPS."
            ),
            "config": self.settings.public_summary(),
        }

    def ping(self) -> dict[str, Any]:
        """Lightweight connectivity check via workspaces or overview stats."""
        first_error: str | None = None
        try:
            workspaces = self.apex.list_workspaces()
            return {
                "ok": True,
                "probe": "list_workspaces",
                "sample": summarise_payload(workspaces),
            }
        except (OrdsHttpError, httpx.HTTPError, ValueError, OSError) as exc:
            first_error = str(exc)

        try:
            overview = self.apex.overview_statistics()
            return {
                "ok": True,
                "probe": "overview_statistics",
                "sample": summarise_payload(overview),
                "workspaces_error": first_error,
            }
        except (OrdsHttpError, httpx.HTTPError, ValueError, OSError) as exc:
            return {
                "ok": False,
                "probe": "list_workspaces+overview_statistics",
                "errors": [error for error in (first_error, str(exc)) if error],
            }


def build_gateway(
    settings: Settings | None = None,
    *,
    http_client: httpx.Client | None = None,
) -> Gateway:
    """Construct a fully wired gateway instance."""
    cfg = settings or get_settings()
    auth = build_auth_provider(cfg, client=http_client)
    http = OrdsHttpClient(cfg, auth, client=http_client)
    return Gateway(
        settings=cfg,
        http=http,
        apex=OrdsApexClient(http, cfg),
        rest_sql=RestSqlClient(http, cfg),
        auth=auth,
    )


def summarise_payload(payload: Any, limit: int = 5) -> Any:
    """Compact large ORDS payloads for status/ping responses."""
    if isinstance(payload, list):
        return {"count": len(payload), "items": payload[:limit]}
    if isinstance(payload, dict):
        items = payload.get("items")
        if isinstance(items, list):
            return {
                "keys": sorted(payload.keys()),
                "items_count": len(items),
                "items_sample": items[:limit],
            }
        return {"keys": sorted(payload.keys())}
    return payload
