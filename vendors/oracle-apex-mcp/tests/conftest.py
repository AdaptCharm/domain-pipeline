"""Shared fixtures for oracle-apex-mcp unit tests."""

from __future__ import annotations

import os
from collections.abc import Iterator

import httpx
import pytest

from oracle_apex_mcp.config import Settings, clear_settings_cache
from oracle_apex_mcp.services import Gateway, build_gateway
from oracle_apex_mcp.server import reset_gateway


@pytest.fixture(autouse=True)
def _clean_settings_cache() -> Iterator[None]:
    clear_settings_cache()
    reset_gateway()
    yield
    clear_settings_cache()
    reset_gateway()


@pytest.fixture
def base_env(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    env = {
        "ORDS_BASE_URL": "https://apex.example.com/ords",
        "ORDS_SCHEMA": "app_schema",
        "ORDS_DB_API_VERSION": "stable",
        "APEX_WORKSPACE": "HR",
        "ORDS_AUTH_MODE": "basic",
        "ORDS_USERNAME": "svc_apex",
        "ORDS_PASSWORD": "s3cret",
        "ORDS_VERIFY_SSL": "true",
        "ORDS_TIMEOUT_SECONDS": "30",
        "ORDS_REST_SQL_ENABLED": "false",
        "ORDS_DRY_RUN": "false",
    }
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    # Ensure wallet vars do not leak into assertions unless a test sets them.
    for forbidden in (
        "ORACLE_DB_USER",
        "ORACLE_DB_PASS",
        "ORACLE_DSN",
        "ORACLE_WALLET_DIR",
        "ORACLE_WALLET_PASSWORD",
    ):
        monkeypatch.delenv(forbidden, raising=False)
    clear_settings_cache()
    return env


@pytest.fixture
def settings(base_env: dict[str, str]) -> Settings:
    return Settings()  # type: ignore[call-arg]


@pytest.fixture
def mock_transport() -> httpx.MockTransport:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json={"error": "unhandled", "url": str(request.url)})

    return httpx.MockTransport(handler)


def make_gateway(
    settings: Settings,
    handler,
) -> Gateway:
    transport = httpx.MockTransport(handler)
    client = httpx.Client(transport=transport, base_url="")
    return build_gateway(settings, http_client=client)
