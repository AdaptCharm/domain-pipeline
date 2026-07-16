"""Infrastructure adapters: auth + ORDS HTTP clients."""

from __future__ import annotations

from oracle_apex_mcp.infra.auth import (
    AuthProvider,
    BasicAuthProvider,
    BearerAuthProvider,
    OAuth2ClientCredentialsProvider,
    build_auth_provider,
    redact_headers,
)
from oracle_apex_mcp.infra.http import OrdsHttpClient, encode_path_segment
from oracle_apex_mcp.infra.ords_apex import OrdsApexClient
from oracle_apex_mcp.infra.rest_sql import RestSqlClient, is_mutating_sql

__all__ = [
    "AuthProvider",
    "BasicAuthProvider",
    "BearerAuthProvider",
    "OAuth2ClientCredentialsProvider",
    "OrdsApexClient",
    "OrdsHttpClient",
    "RestSqlClient",
    "build_auth_provider",
    "encode_path_segment",
    "is_mutating_sql",
    "redact_headers",
]
