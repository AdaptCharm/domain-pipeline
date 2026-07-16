"""Tests for auth providers."""

from __future__ import annotations

import httpx
import pytest
from oracle_apex_mcp.config import AuthMode, Settings
from oracle_apex_mcp.infra.auth import (
    BasicAuthProvider,
    BearerAuthProvider,
    OAuth2ClientCredentialsProvider,
    build_auth_provider,
    redact_headers,
)


def test_basic_auth_provider() -> None:
    provider = BasicAuthProvider("u", "p")
    assert provider.auth_headers() == {}
    assert isinstance(provider.httpx_auth(), httpx.BasicAuth)


def test_bearer_auth_provider() -> None:
    provider = BearerAuthProvider("abc123")
    assert provider.auth_headers() == {"Authorization": "Bearer abc123"}
    assert provider.httpx_auth() is None


def test_oauth2_token_fetch_and_cache() -> None:
    calls = {"n": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["n"] += 1
        assert request.url.path.endswith("/token")
        return httpx.Response(
            200,
            json={"access_token": "tok-1", "expires_in": 3600, "token_type": "bearer"},
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    provider = OAuth2ClientCredentialsProvider(
        token_url="https://host/ords/oauth/token",
        client_id="cid",
        client_secret="csec",
        client=client,
    )
    headers1 = provider.auth_headers()
    headers2 = provider.auth_headers()
    assert headers1 == {"Authorization": "Bearer tok-1"}
    assert headers2 == headers1
    assert calls["n"] == 1
    provider.invalidate()
    provider.auth_headers()
    assert calls["n"] == 2
    client.close()


def test_build_auth_provider_basic(settings: Settings) -> None:
    provider = build_auth_provider(settings)
    assert isinstance(provider, BasicAuthProvider)


def test_build_auth_provider_oauth2(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ORDS_BASE_URL", "https://host/ords")
    monkeypatch.setenv("ORDS_AUTH_MODE", "oauth2")
    monkeypatch.setenv("ORDS_CLIENT_ID", "id")
    monkeypatch.setenv("ORDS_CLIENT_SECRET", "sec")
    monkeypatch.setenv("ORDS_TOKEN_URL", "https://host/ords/oauth/token")
    settings = Settings()
    assert settings.ords_auth_mode is AuthMode.OAUTH2
    provider = build_auth_provider(settings)
    assert isinstance(provider, OAuth2ClientCredentialsProvider)


def test_redact_headers() -> None:
    assert redact_headers({"Authorization": "Bearer x", "X-A": "1"}) == {
        "Authorization": "***",
        "X-A": "1",
    }
