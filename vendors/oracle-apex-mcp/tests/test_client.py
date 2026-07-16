"""Tests for ORDS HTTP / APEX / REST SQL clients."""

from __future__ import annotations

from pathlib import Path

import httpx
import pytest

from oracle_apex_mcp.config import Settings
from oracle_apex_mcp.errors import DryRunSkipped, FeatureDisabledError, OrdsHttpError
from oracle_apex_mcp.services import build_gateway


def _gateway(settings: Settings, handler) -> httpx.Client:
    transport = httpx.MockTransport(handler)
    return httpx.Client(transport=transport)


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

    client = _gateway(settings, handler)
    gw = build_gateway(settings, http_client=client)
    try:
        workspaces = gw.apex.list_workspaces()
        apps = gw.apex.list_applications()
        assert workspaces["items"][0]["workspace_name"] == "HR"
        assert apps["items"][0]["application_id"] == 100
    finally:
        gw.close()


def test_export_application_to_file(settings: Settings, tmp_path: Path) -> None:
    export_sql = "prompt --application 100\nbegin null; end;\n/"

    def handler(request: httpx.Request) -> httpx.Response:
        assert "/apex/applications/100" in request.url.path
        return httpx.Response(
            200,
            content=export_sql.encode("utf-8"),
            headers={"content-type": "application/sql"},
        )

    client = _gateway(settings, handler)
    gw = build_gateway(settings, http_client=client)
    dest = tmp_path / "f100.sql"
    try:
        result = gw.apex.export_application_to_file(100, dest)
        assert dest.is_file()
        assert "application 100" in dest.read_text(encoding="utf-8")
        assert result["bytes"] > 0
    finally:
        gw.close()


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

    client = _gateway(settings, handler)
    gw = build_gateway(settings, http_client=client)
    try:
        result = gw.apex.import_application("HR", 200, source=source)
        assert result["status_code"] == 200
        assert seen["method"] == "PUT"
        assert seen["path"].endswith("/apex/workspaces/HR/applications/200")
        assert seen["body"] == payload
    finally:
        gw.close()


def test_delete_application_dry_run(monkeypatch: pytest.MonkeyPatch, settings: Settings) -> None:
    monkeypatch.setenv("ORDS_DRY_RUN", "true")
    # rebuild settings with dry_run
    dry = Settings()  # type: ignore[call-arg]
    assert dry.dry_run is True

    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("HTTP should not be called in dry-run")

    client = _gateway(dry, handler)
    gw = build_gateway(dry, http_client=client)
    try:
        with pytest.raises(DryRunSkipped) as exc:
            gw.apex.delete_application(None, 100)
        assert exc.value.operation == "delete_application"
    finally:
        gw.close()


def test_http_error_mapping(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, text="unauthorized")

    client = _gateway(settings, handler)
    gw = build_gateway(settings, http_client=client)
    try:
        with pytest.raises(OrdsHttpError) as exc:
            gw.apex.list_workspaces()
        assert exc.value.status_code == 401
    finally:
        gw.close()


def test_rest_sql_disabled_by_default(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("should not call ORDS")

    client = _gateway(settings, handler)
    gw = build_gateway(settings, http_client=client)
    try:
        with pytest.raises(FeatureDisabledError):
            gw.rest_sql.execute("select 1 from dual")
    finally:
        gw.close()


def test_rest_sql_enabled(monkeypatch: pytest.MonkeyPatch, base_env: dict[str, str]) -> None:
    monkeypatch.setenv("ORDS_REST_SQL_ENABLED", "true")
    settings = Settings()  # type: ignore[call-arg]

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.method == "POST"
        assert request.url.path.endswith("/_/sql")
        body = request.read()
        assert b"select 1 from dual" in body
        return httpx.Response(
            200,
            json={
                "items": [{"resultSet": {"items": [{"1": 1}]}}],
            },
        )

    client = _gateway(settings, handler)
    gw = build_gateway(settings, http_client=client)
    try:
        result = gw.rest_sql.execute("select 1 from dual")
        assert result["status_code"] == 200
        assert "items" in result["result"]
    finally:
        gw.close()


def test_ping_ok(settings: Settings) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"items": []})

    client = _gateway(settings, handler)
    gw = build_gateway(settings, http_client=client)
    try:
        status = gw.status()
        assert status["wallet_required"] is False
        assert status["architecture"] == "ords-http-gateway"
        ping = gw.ping()
        assert ping["ok"] is True
    finally:
        gw.close()
