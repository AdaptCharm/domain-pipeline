"""Environment-driven settings for the ORDS HTTP gateway."""

from __future__ import annotations

import os
from collections.abc import Mapping
from enum import StrEnum
from functools import lru_cache
from typing import Any, Self

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from oracle_apex_mcp.config.constants import DB_API_VERSIONS, FORBIDDEN_WALLET_ENV_VARS


class AuthMode(StrEnum):
    BASIC = "basic"
    OAUTH2 = "oauth2"
    BEARER = "bearer"


class TransportMode(StrEnum):
    STDIO = "stdio"
    STREAMABLE_HTTP = "streamable-http"
    SSE = "sse"


class Settings(BaseSettings):
    """Runtime settings loaded from environment variables / optional ``.env``."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Empty defaults keep construction type-safe; validators enforce real values from env.
    ords_base_url: str = Field(default="", validation_alias="ORDS_BASE_URL")
    ords_schema: str | None = Field(default=None, validation_alias="ORDS_SCHEMA")
    ords_db_api_version: str = Field(default="stable", validation_alias="ORDS_DB_API_VERSION")
    apex_workspace: str | None = Field(default=None, validation_alias="APEX_WORKSPACE")

    ords_auth_mode: AuthMode = Field(default=AuthMode.BASIC, validation_alias="ORDS_AUTH_MODE")
    ords_username: str | None = Field(default=None, validation_alias="ORDS_USERNAME")
    ords_password: str | None = Field(default=None, validation_alias="ORDS_PASSWORD")
    ords_client_id: str | None = Field(default=None, validation_alias="ORDS_CLIENT_ID")
    ords_client_secret: str | None = Field(default=None, validation_alias="ORDS_CLIENT_SECRET")
    ords_token_url: str | None = Field(default=None, validation_alias="ORDS_TOKEN_URL")
    ords_bearer_token: str | None = Field(default=None, validation_alias="ORDS_BEARER_TOKEN")
    ords_oauth_scope: str | None = Field(default=None, validation_alias="ORDS_OAUTH_SCOPE")

    ords_verify_ssl: bool = Field(default=True, validation_alias="ORDS_VERIFY_SSL")
    ords_timeout_seconds: float = Field(default=60.0, validation_alias="ORDS_TIMEOUT_SECONDS")
    ords_rest_sql_enabled: bool = Field(default=False, validation_alias="ORDS_REST_SQL_ENABLED")
    dry_run: bool = Field(default=False, validation_alias="ORDS_DRY_RUN")

    mcp_transport: TransportMode = Field(
        default=TransportMode.STDIO,
        validation_alias="MCP_TRANSPORT",
    )
    mcp_host: str = Field(default="127.0.0.1", validation_alias="MCP_HOST")
    mcp_port: int = Field(default=8000, validation_alias="MCP_PORT")
    mcp_path: str = Field(default="/mcp", validation_alias="MCP_PATH")

    @field_validator("ords_base_url")
    @classmethod
    def _normalise_base_url(cls, value: str) -> str:
        cleaned = value.strip().rstrip("/")
        if not cleaned:
            return cleaned
        if not cleaned.startswith(("http://", "https://")):
            raise ValueError("ORDS_BASE_URL must start with http:// or https://")
        return cleaned

    @field_validator("ords_db_api_version")
    @classmethod
    def _validate_db_api_version(cls, value: str) -> str:
        lowered = value.strip().lower()
        if lowered not in DB_API_VERSIONS:
            raise ValueError(f"ORDS_DB_API_VERSION must be one of {sorted(DB_API_VERSIONS)}")
        return lowered

    @field_validator("ords_schema", "apex_workspace")
    @classmethod
    def _empty_to_none(cls, value: str | None) -> str | None:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None

    @model_validator(mode="after")
    def _validate_required(self) -> Self:
        if not self.ords_base_url:
            raise ValueError("ORDS_BASE_URL is required")

        mode = self.ords_auth_mode
        if mode is AuthMode.BASIC:
            if not self.ords_username or not self.ords_password:
                raise ValueError(
                    "ORDS_AUTH_MODE=basic requires ORDS_USERNAME and ORDS_PASSWORD"
                )
        elif mode is AuthMode.OAUTH2:
            missing = [
                name
                for name, val in (
                    ("ORDS_CLIENT_ID", self.ords_client_id),
                    ("ORDS_CLIENT_SECRET", self.ords_client_secret),
                    ("ORDS_TOKEN_URL", self.ords_token_url),
                )
                if not val
            ]
            if missing:
                raise ValueError("ORDS_AUTH_MODE=oauth2 requires " + ", ".join(missing))
        elif mode is AuthMode.BEARER and not self.ords_bearer_token:
            raise ValueError("ORDS_AUTH_MODE=bearer requires ORDS_BEARER_TOKEN")
        return self

    def db_api_root(self) -> str:
        """Return the ORDS Database API root for APEX resources."""
        parts = [self.ords_base_url]
        if self.ords_schema:
            parts.append(self.ords_schema.strip("/"))
        parts.extend(["_", "db-api", self.ords_db_api_version])
        return "/".join(parts)

    def rest_sql_url(self) -> str:
        """Return the REST-Enabled SQL endpoint URL."""
        parts = [self.ords_base_url]
        if self.ords_schema:
            parts.append(self.ords_schema.strip("/"))
        parts.extend(["_", "sql"])
        return "/".join(parts)

    def resolve_workspace(self, workspace: str | None = None) -> str:
        """Return explicit workspace or configured default; raise if neither is set."""
        ws = (workspace or self.apex_workspace or "").strip()
        if not ws:
            raise ValueError("workspace is required (pass workspace= or set APEX_WORKSPACE)")
        return ws

    def public_summary(self) -> dict[str, Any]:
        """Non-secret configuration snapshot for status tools."""
        return {
            "ords_base_url": self.ords_base_url,
            "ords_schema": self.ords_schema,
            "ords_db_api_version": self.ords_db_api_version,
            "apex_workspace": self.apex_workspace,
            "ords_auth_mode": self.ords_auth_mode.value,
            "ords_verify_ssl": self.ords_verify_ssl,
            "ords_timeout_seconds": self.ords_timeout_seconds,
            "ords_rest_sql_enabled": self.ords_rest_sql_enabled,
            "dry_run": self.dry_run,
            "db_api_root": self.db_api_root(),
            "rest_sql_url": self.rest_sql_url(),
            "transport": self.mcp_transport.value,
        }


def assert_no_wallet_env(environ: Mapping[str, str] | None = None) -> list[str]:
    """Return forbidden wallet/DB env var names that are set on the host."""
    source: Mapping[str, str] = environ if environ is not None else os.environ
    return sorted(var for var in FORBIDDEN_WALLET_ENV_VARS if source.get(var))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cached settings loader (reads process environment)."""
    return Settings()


def clear_settings_cache() -> None:
    """Clear cached settings (used in tests)."""
    get_settings.cache_clear()
