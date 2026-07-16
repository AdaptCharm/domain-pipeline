"""Tests for MCP tool handlers."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest

from oracle_apex_mcp.config import Settings, clear_settings_cache
from oracle_apex_mcp.server import (
    apex_architecture,
    apex_delete_app,
    apex_export_app,
    apex_import_app,
    apex_list_apps,
    apex_list_workspaces,
    apex_ping,
    apex_rest_sql,
    apex_stats,
    apex_status,
    get_gateway,
    reset_gateway,
)
from oracle_apex_mcp.services import build_gateway
import oracle_apex_mcp.server as server_module


def _install_mock_gateway(settings: Settings, handler) -> None:
    client = httpx.Client(transport=httpx.MockTransport(handler))
    gw = build_gateway(settings, http_client=client)
    reset_gateway()
    server_module._gateway = gw


def test_apex_architecture_tool() -> None:
    payload = json.loads(apex_architecture())
    assert payload["chosen_approach"] == "ORDS HTTP Gateway"
    assert payload["wallet_required"] is not True
    assert any("wallet" in r["reason"].lower() for r in payload["rejected_approaches"])


def test_status_and_list_tools(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        if "workspaces" in request.url.path and request.url.path.endswith("/workspaces/"):
            return httpx.Response(200, json={"items": [{"workspace_name": "HR"}]})
        if request.url.path.endswith("/applications/"):
            return httpx.Response(200, json={"items": [{"application_id": 10}]})
        if "statistics/overview" in request.url.path:
            return httpx.Response(200, json={"days": 30})
        return httpx.Response(404, text=request.url.path)

    _install_mock_gateway(settings, handler)

    status = json.loads(apex_status())
    assert status["architecture"] == "ords-http-gateway"
    assert status["wallet_required"] is False

    workspaces = json.loads(apex_list_workspaces())
    assert workspaces["items"][0]["workspace_name"] == "HR"

    apps = json.loads(apex_list_apps())
    assert apps["items"][0]["application_id"] == 10

    stats = json.loads(apex_stats(scope="overview"))
    assert stats["scope"] == "overview"

    ping = json.loads(apex_ping())
    assert ping["ok"] is True


def test_export_import_delete_tools(settings: Settings, tmp_path: Path) -> None:
    export_body = b"prompt export\n"

    def handler(request: httpx.Request) -> httpx.Response:
        if request.method == "GET" and "/applications/55" in request.url.path:
            return httpx.Response(
                200,
                content=export_body,
                headers={"content-type": "application/sql"},
            )
        if request.method == "PUT":
            return httpx.Response(200, json={"ok": True})
        if request.method == "DELETE":
            return httpx.Response(204)
        return httpx.Response(404, text=f"{request.method} {request.url.path}")

    _install_mock_gateway(settings, handler)
    dest = tmp_path / "out.sql"
    exported = json.loads(apex_export_app(55, str(dest)))
    assert dest.is_file()
    assert exported["application_id"] == "55"

    source = tmp_path / "in.sql"
    source.write_bytes(export_body)
    imported = json.loads(apex_import_app(55, str(source)))
    assert imported["status_code"] == 200

    deleted = json.loads(apex_delete_app(55))
    assert deleted["deleted"] is True


def test_rest_sql_tool_respects_gate(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(500, text="nope")

    _install_mock_gateway(settings, handler)
    payload = json.loads(apex_rest_sql("select 1 from dual"))
    assert payload.get("feature_disabled") is True


def test_import_missing_file(settings: Settings, tmp_path: Path) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200)

    _install_mock_gateway(settings, handler)
    payload = json.loads(apex_import_app(1, str(tmp_path / "missing.sql")))
    assert "error" in payload


def test_get_gateway_lazy(settings: Settings, monkeypatch: pytest.MonkeyPatch) -> None:
    # Without a mock, constructing a real gateway only needs settings — no network until use.
    clear_settings_cache()
    reset_gateway()
    gw = get_gateway()
    assert gw.settings.apex_workspace == "HR"
    reset_gateway()
