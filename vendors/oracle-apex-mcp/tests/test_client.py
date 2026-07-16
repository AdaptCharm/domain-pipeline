"""Tests for ORDS HTTP / APEX / REST SQL clients."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import httpx
import pytest
from oracle_apex_mcp.config import Settings
from oracle_apex_mcp.domain.errors import DryRunSkipped, FeatureDisabledError, OrdsHttpError
from oracle_apex_mcp.services import build_gateway


def _http_client(handler: Callable[[httpx.Request], httpx.Response]) -> httpx.Client:
    return httpx.Client(transport=httpx.MockTransport(handler))


def test_list_workspaces_and_apps(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path.endswith("/apex/workspaces/"):
            return httpx.Response(200, json={"items": [{"workspace_name": "HR"}]})
        if path.endswith("/apex/workspaces/HR/applications/"):
            return httpx.Response(
                200,
                json={"items": [{"application_id": 100, "application_name": "Demo"}]},
            )
        return httpx.Response(404, text=path)

    gateway = build_gateway(settings, http_client=_http_client(handler))
    try:
        workspaces = gateway.apex.list_workspaces()
        apps = gateway.apex.list_applications()
        assert workspaces["items"][0]["workspace_name"] == "HR"
        assert apps["items"][0]["application_id"] == 100
    finally:
        gateway.close()


def test_export_application_to_file(settings: Settings, tmp_path: Path) -> None:
    export_sql = "prompt --application 100\nbegin null; end;\n/"

    def handler(request: httpx.Request) -> httpx.Response:
        assert "/apex/applications/100" in request.url.path
        return httpx.Response(
            200,
            content=export_sql.encode("utf-8"),
            headers={"content-type": "application/sql"},
        )

    gateway = build_gateway(settings, http_client=_http_client(handler))
    dest = tmp_path / "f100.sql"
    try:
        result = gateway.apex.export_application_to_file(100, dest)
        assert dest.is_file()
        assert "application 100" in dest.read_text(encoding="utf-8")
        assert result["bytes"] > 0
    finally:
        gateway.close()


def test_import_application_put(settings: Settings, tmp_path: Path) -> None:
    source = tmp_path / "app.sql"
    payload = b"-- apex export\n"
    source.write_bytes(payload)
    seen: dict[str, object] = {}

    def handler(request: httpx.Request) -> httpx.Response:
        seen["method"] = request.method
        seen["path"] = request.url.path
        seen["body"] = request.content
        seen["content_type"] = request.headers.get("content-type")
        return httpx.Response(200, json={"status": "OK"})

    gateway = build_gateway(settings, http_client=_http_client(handler))
    try:
        result = gateway.apex.import_application("HR", 200, source=source)
        assert result["status_code"] == 200
        assert seen["method"] == "PUT"
        assert str(seen["path"]).endswith("/apex/workspaces/HR/applications/200")
        assert seen["body"] == payload
    finally:
        gateway.close()


def test_delete_application_dry_run(monkeypatch: pytest.MonkeyPatch, settings: Settings) -> None:
    monkeypatch.setenv("ORDS_DRY_RUN", "true")
    dry = Settings()
    assert dry.dry_run is True

    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("HTTP should not be called in dry-run")

    gateway = build_gateway(dry, http_client=_http_client(handler))
    try:
        with pytest.raises(DryRunSkipped) as exc:
            gateway.apex.delete_application(None, 100)
        assert exc.value.operation == "delete_application"
    finally:
        gateway.close()


def test_http_error_mapping(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, text="unauthorized")

    gateway = build_gateway(settings, http_client=_http_client(handler))
    try:
        with pytest.raises(OrdsHttpError) as exc:
            gateway.apex.list_workspaces()
        assert exc.value.status_code == 401
    finally:
        gateway.close()


def test_rest_sql_disabled_by_default(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("should not call ORDS")

    gateway = build_gateway(settings, http_client=_http_client(handler))
    try:
        with pytest.raises(FeatureDisabledError):
            gateway.rest_sql.execute("select 1 from dual")
    finally:
        gateway.close()


def test_rest_sql_enabled(monkeypatch: pytest.MonkeyPatch, base_env: dict[str, str]) -> None:
    monkeypatch.setenv("ORDS_REST_SQL_ENABLED", "true")
    settings = Settings()

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path.endswith("/_/sql")
        body = request.read()
        assert b"select 1 from dual" in body
        return httpx.Response(
            200,
            json={"items": [{"resultSet": {"items": [{"1": 1}]}}]},
        )

    gateway = build_gateway(settings, http_client=_http_client(handler))
    try:
        result = gateway.rest_sql.execute("select 1 from dual")
        assert result["status_code"] == 200
        assert "items" in result["result"]
    finally:
        gateway.close()


def test_ping_ok(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"items": []})

    gateway = build_gateway(settings, http_client=_http_client(handler))
    try:
        status = gateway.status()
        assert status["wallet_required"] is False
        assert status["architecture"] == "ords-http-gateway"
        ping = gateway.ping()
        assert ping["ok"] is True
    finally:
        gateway.close()
