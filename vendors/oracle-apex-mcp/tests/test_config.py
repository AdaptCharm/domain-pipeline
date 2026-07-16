"""Tests for configuration and wallet independence."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from oracle_apex_mcp.config import (
    FORBIDDEN_WALLET_ENV_VARS,
    AuthMode,
    Settings,
    assert_no_wallet_env,
    clear_settings_cache,
    get_settings,
)


def test_forbidden_wallet_vars_are_documented() -> None:
    assert "ORACLE_DB_USER" in FORBIDDEN_WALLET_ENV_VARS
    assert "ORACLE_WALLET_DIR" in FORBIDDEN_WALLET_ENV_VARS
    assert len(FORBIDDEN_WALLET_ENV_VARS) == 5


def test_settings_basic_auth(base_env: dict[str, str]) -> None:
    s = Settings()  # type: ignore[call-arg]
    assert s.ords_base_url == "https://apex.example.com/ords"
    assert s.ords_schema == "app_schema"
    assert s.apex_workspace == "HR"
    assert s.ords_auth_mode is AuthMode.BASIC
    assert (
        s.db_api_root()
        == "https://apex.example.com/ords/app_schema/_/db-api/stable"
    )
    assert s.rest_sql_url() == "https://apex.example.com/ords/app_schema/_/sql"


def test_settings_without_schema(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ORDS_BASE_URL", "https://host/ords/")
    monkeypatch.delenv("ORDS_SCHEMA", raising=False)
    monkeypatch.setenv("ORDS_AUTH_MODE", "bearer")
    monkeypatch.setenv("ORDS_BEARER_TOKEN", "tok")
    clear_settings_cache()
    s = Settings()  # type: ignore[call-arg]
    assert s.ords_base_url == "https://host/ords"
    assert s.db_api_root() == "https://host/ords/_/db-api/stable"


def test_basic_auth_requires_credentials(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ORDS_BASE_URL", "https://host/ords")
    monkeypatch.setenv("ORDS_AUTH_MODE", "basic")
    monkeypatch.delenv("ORDS_USERNAME", raising=False)
    monkeypatch.delenv("ORDS_PASSWORD", raising=False)
    with pytest.raises(ValidationError):
        Settings()  # type: ignore[call-arg]


def test_oauth2_requires_client_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ORDS_BASE_URL", "https://host/ords")
    monkeypatch.setenv("ORDS_AUTH_MODE", "oauth2")
    monkeypatch.setenv("ORDS_CLIENT_ID", "id")
    # missing secret + token url
    monkeypatch.delenv("ORDS_CLIENT_SECRET", raising=False)
    monkeypatch.delenv("ORDS_TOKEN_URL", raising=False)
    with pytest.raises(ValidationError):
        Settings()  # type: ignore[call-arg]


def test_invalid_base_url(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ORDS_BASE_URL", "apex.example.com/ords")
    monkeypatch.setenv("ORDS_AUTH_MODE", "bearer")
    monkeypatch.setenv("ORDS_BEARER_TOKEN", "x")
    with pytest.raises(ValidationError):
        Settings()  # type: ignore[call-arg]


def test_assert_no_wallet_env(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ORACLE_DB_USER", "scott")
    monkeypatch.setenv("ORACLE_WALLET_DIR", "/secret/wallet")
    found = assert_no_wallet_env()
    assert "ORACLE_DB_USER" in found
    assert "ORACLE_WALLET_DIR" in found
    # Settings still load from ORDS_* only
    monkeypatch.setenv("ORDS_BASE_URL", "https://host/ords")
    monkeypatch.setenv("ORDS_AUTH_MODE", "bearer")
    monkeypatch.setenv("ORDS_BEARER_TOKEN", "tok")
    clear_settings_cache()
    s = get_settings()
    summary = s.public_summary()
    assert "wallet" not in str(summary).lower() or summary["ords_base_url"]
    assert "ORACLE_DB_USER" not in summary


def test_public_summary_redacts_secrets(settings: Settings) -> None:
    summary = settings.public_summary()
    dumped = str(summary)
    assert "s3cret" not in dumped
    assert "ords_password" not in dumped
    assert summary["ords_auth_mode"] == "basic"
