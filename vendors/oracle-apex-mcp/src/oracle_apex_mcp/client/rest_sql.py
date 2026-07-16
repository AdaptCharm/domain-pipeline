"""ORDS REST-Enabled SQL client (``/_/sql``).

This is an optional, gated capability. It never uses a wallet; authentication is
the same HTTP auth used for the APEX DB-API.
"""

from __future__ import annotations

from typing import Any

from oracle_apex_mcp.client.http import OrdsHttpClient
from oracle_apex_mcp.config import Settings
from oracle_apex_mcp.errors import DryRunSkipped, FeatureDisabledError


class RestSqlClient:
    """Execute SQL statements through ORDS REST-Enabled SQL."""

    def __init__(self, http: OrdsHttpClient, settings: Settings) -> None:
        self.http = http
        self.settings = settings

    def execute(
        self,
        statement: str,
        *,
        offset: int = 0,
        limit: int = 100,
        include_metadata: bool = True,
    ) -> dict[str, Any]:
        if not self.settings.ords_rest_sql_enabled:
            raise FeatureDisabledError(
                "REST-Enabled SQL is disabled. Set ORDS_REST_SQL_ENABLED=true "
                "only when your platform team has enabled /_/sql for the schema."
            )

        sql = statement.strip()
        if not sql:
            raise ValueError("statement must not be empty")

        if self.settings.dry_run and _is_mutating(sql):
            raise DryRunSkipped(
                "rest_sql",
                {"statement": sql[:500], "offset": offset, "limit": limit},
            )

        url = self.settings.rest_sql_url()
        body = {
            "statementText": sql,
            "offset": offset,
            "limit": limit,
            "parameters": [],
        }
        response = self.http.request(
            "POST",
            url,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            json=body,
        )
        payload: Any
        if response.content:
            try:
                payload = response.json()
            except ValueError:
                payload = {"raw": response.text}
        else:
            payload = {}

        result: dict[str, Any] = {
            "status_code": response.status_code,
            "result": payload,
        }
        if not include_metadata and isinstance(payload, dict):
            # Drop bulky metadata when caller only wants items.
            slim = dict(payload)
            slim.pop("metadata", None)
            result["result"] = slim
        return result


def _is_mutating(sql: str) -> bool:
    """Heuristic: treat non-SELECT/WITH as mutating for dry-run protection."""
    head = sql.lstrip().lstrip("(").lstrip().upper()
    return not (head.startswith("SELECT") or head.startswith("WITH") or head.startswith("EXPLAIN"))
