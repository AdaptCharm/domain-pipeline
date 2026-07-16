"""Authentication providers for ORDS HTTP access."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Mapping, Protocol

import httpx

from oracle_apex_mcp.config import AuthMode, Settings


class AuthProvider(Protocol):
    """Apply credentials to outgoing HTTP requests."""

    def auth_headers(self) -> dict[str, str]:
        """Return extra headers (e.g. Authorization for bearer/oauth2)."""

    def httpx_auth(self) -> httpx.Auth | None:
        """Return an httpx Auth object when applicable (basic)."""


@dataclass
class BasicAuthProvider:
    username: str
    password: str

    def auth_headers(self) -> dict[str, str]:
        return {}

    def httpx_auth(self) -> httpx.Auth:
        return httpx.BasicAuth(self.username, self.password)


@dataclass
class BearerAuthProvider:
    token: str

    def auth_headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self.token}"}

    def httpx_auth(self) -> httpx.Auth | None:
        return None


class OAuth2ClientCredentialsProvider:
    """OAuth2 client-credentials flow with simple in-memory token cache."""

    def __init__(
        self,
        *,
        token_url: str,
        client_id: str,
        client_secret: str,
        scope: str | None = None,
        timeout_seconds: float = 30.0,
        verify_ssl: bool = True,
        client: httpx.Client | None = None,
    ) -> None:
        self._token_url = token_url
        self._client_id = client_id
        self._client_secret = client_secret
        self._scope = scope
        self._timeout = timeout_seconds
        self._verify_ssl = verify_ssl
        self._client = client
        self._access_token: str | None = None
        self._expires_at: float = 0.0

    def auth_headers(self) -> dict[str, str]:
        token = self._ensure_token()
        return {"Authorization": f"Bearer {token}"}

    def httpx_auth(self) -> httpx.Auth | None:
        return None

    def _ensure_token(self) -> str:
        # Refresh 30s early to avoid edge-of-expiry 401s.
        if self._access_token and time.time() < (self._expires_at - 30):
            return self._access_token
        return self._fetch_token()

    def _fetch_token(self) -> str:
        data: dict[str, str] = {"grant_type": "client_credentials"}
        if self._scope:
            data["scope"] = self._scope

        owns_client = self._client is None
        client = self._client or httpx.Client(
            timeout=self._timeout,
            verify=self._verify_ssl,
        )
        try:
            response = client.post(
                self._token_url,
                data=data,
                auth=(self._client_id, self._client_secret),
                headers={"Accept": "application/json"},
            )
            response.raise_for_status()
            payload = response.json()
        finally:
            if owns_client:
                client.close()

        token = payload.get("access_token")
        if not token:
            raise RuntimeError("OAuth2 token response missing access_token")
        expires_in = float(payload.get("expires_in", 3600))
        self._access_token = str(token)
        self._expires_at = time.time() + expires_in
        return self._access_token

    def invalidate(self) -> None:
        self._access_token = None
        self._expires_at = 0.0


def build_auth_provider(settings: Settings, client: httpx.Client | None = None) -> AuthProvider:
    """Factory for auth providers based on settings."""
    if settings.ords_auth_mode is AuthMode.BASIC:
        assert settings.ords_username and settings.ords_password
        return BasicAuthProvider(settings.ords_username, settings.ords_password)
    if settings.ords_auth_mode is AuthMode.BEARER:
        assert settings.ords_bearer_token
        return BearerAuthProvider(settings.ords_bearer_token)
    if settings.ords_auth_mode is AuthMode.OAUTH2:
        assert settings.ords_token_url and settings.ords_client_id and settings.ords_client_secret
        return OAuth2ClientCredentialsProvider(
            token_url=settings.ords_token_url,
            client_id=settings.ords_client_id,
            client_secret=settings.ords_client_secret,
            scope=settings.ords_oauth_scope,
            timeout_seconds=settings.ords_timeout_seconds,
            verify_ssl=settings.ords_verify_ssl,
            client=client,
        )
    raise ValueError(f"Unsupported auth mode: {settings.ords_auth_mode}")


def redact_headers(headers: Mapping[str, str]) -> dict[str, str]:
    """Return a copy of headers with Authorization redacted (for logging/tests)."""
    result: dict[str, str] = {}
    for key, value in headers.items():
        if key.lower() == "authorization":
            result[key] = "***"
        else:
            result[key] = value
    return result
