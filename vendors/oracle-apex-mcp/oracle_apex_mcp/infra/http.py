"""Low-level authenticated HTTP client for ORDS."""

from __future__ import annotations

from typing import Any
from urllib.parse import quote

import httpx

from oracle_apex_mcp.config import USER_AGENT, Settings
from oracle_apex_mcp.domain.errors import OrdsHttpError
from oracle_apex_mcp.infra.auth import AuthProvider


def encode_path_segment(value: str) -> str:
    """Percent-encode a single URL path segment."""
    return quote(str(value), safe="")


class OrdsHttpClient:
    """Thin wrapper around httpx with ORDS auth and error mapping."""

    def __init__(
        self,
        settings: Settings,
        auth: AuthProvider,
        *,
        client: httpx.Client | None = None,
    ) -> None:
        self.settings = settings
        self.auth = auth
        self._owns_client = client is None
        self._client = client or httpx.Client(
            timeout=settings.ords_timeout_seconds,
            verify=settings.ords_verify_ssl,
            headers={
                "Accept": "application/json, text/plain, */*",
                "User-Agent": USER_AGENT,
            },
        )

    def close(self) -> None:
        if self._owns_client:
            self._client.close()

    def __enter__(self) -> OrdsHttpClient:
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()

    def request(
        self,
        method: str,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
        content: bytes | str | None = None,
        json: Any = None,
        data: Any = None,
        expected_statuses: set[int] | None = None,
    ) -> httpx.Response:
        """Perform an authenticated request and map failures to OrdsHttpError."""
        merged_headers = dict(self.auth.auth_headers())
        if headers:
            merged_headers.update(headers)

        try:
            response = self._client.request(
                method=method.upper(),
                url=url,
                params=params,
                headers=merged_headers,
                content=content,
                json=json,
                data=data,
                auth=self.auth.httpx_auth(),
            )
        except httpx.HTTPError as exc:
            raise OrdsHttpError(f"HTTP transport error: {exc}", url=url) from exc

        allowed = expected_statuses or set(range(200, 300))
        if response.status_code not in allowed:
            body_preview = response.text[:2000] if response.text else None
            raise OrdsHttpError(
                f"ORDS request failed with HTTP {response.status_code}",
                status_code=response.status_code,
                url=str(response.url),
                body=body_preview,
            )
        return response

    def get_json(
        self,
        url: str,
        *,
        params: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        response = self.request("GET", url, params=params, headers=headers)
        if not response.content:
            return None
        content_type = response.headers.get("content-type", "")
        if "json" in content_type or response.text[:1] in "{[":
            return response.json()
        return {"raw": response.text}

    def put_bytes(
        self,
        url: str,
        payload: bytes,
        *,
        content_type: str,
        params: dict[str, Any] | None = None,
    ) -> httpx.Response:
        return self.request(
            "PUT",
            url,
            params=params,
            headers={"Content-Type": content_type},
            content=payload,
        )

    def delete(self, url: str, *, params: dict[str, Any] | None = None) -> httpx.Response:
        return self.request(
            "DELETE",
            url,
            params=params,
            expected_statuses={200, 201, 202, 204},
        )
