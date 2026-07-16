"""Service layer wiring settings, auth, and ORDS clients."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from oracle_apex_mcp.auth import AuthProvider, build_auth_provider
from oracle_apex_mcp.client.http import OrdsHttpClient
from oracle_apex_mcp.client.ords_apex import OrdsApexClient
from oracle_apex_mcp.client.rest_sql import RestSqlClient
from oracle_apex_mcp.config import Settings, assert_no_wallet_env, get_settings
from oracle_apex_mcp import __version__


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
        wallet_env = assert_no_wallet_env()
        return {
            "server": "oracle-apex-mcp",
            "version": __version__,
            "architecture": "ords-http-gateway",
            "wallet_required": False,
            "forbidden_wallet_env_present": wallet_env,
            "note": (
                "This MCP never uses ORACLE_DB_* or wallet variables. "
                "It communicates with APEX exclusively through ORDS over HTTPS."
            ),
            "config": self.settings.public_summary(),
        }

    def ping(self) -> dict[str, Any]:
        """Lightweight connectivity check via workspaces or overview stats."""
        try:
            workspaces = self.apex.list_workspaces()
            return {
                "ok": True,
                "probe": "list_workspaces",
                "sample": _summarise_payload(workspaces),
            }
        except Exception as first_exc:  # noqa: BLE001 — report probe failure clearly
            try:
                overview = self.apex.overview_statistics()
                return {
                    "ok": True,
                    "probe": "overview_statistics",
                    "sample": _summarise_payload(overview),
                    "workspaces_error": str(first_exc),
                }
            except Exception as second_exc:  # noqa: BLE001
                return {
                    "ok": False,
                    "probe": "list_workspaces+overview_statistics",
                    "errors": [str(first_exc), str(second_exc)],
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
    apex = OrdsApexClient(http, cfg)
    rest_sql = RestSqlClient(http, cfg)
    return Gateway(settings=cfg, http=http, apex=apex, rest_sql=rest_sql, auth=auth)


def _summarise_payload(payload: Any, limit: int = 5) -> Any:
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
