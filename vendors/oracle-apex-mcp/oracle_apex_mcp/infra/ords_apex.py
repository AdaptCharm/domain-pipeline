"""ORDS Database API client for Oracle APEX resources."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from oracle_apex_mcp.config import Settings
from oracle_apex_mcp.domain.errors import DryRunSkipped
from oracle_apex_mcp.infra.http import OrdsHttpClient, encode_path_segment


class OrdsApexClient:
    """High-level APEX lifecycle operations over ORDS DB-API."""

    def __init__(self, http: OrdsHttpClient, settings: Settings) -> None:
        self.http = http
        self.settings = settings

    def _apex(self, *segments: str) -> str:
        root = self.settings.db_api_root().rstrip("/")
        encoded = [encode_path_segment(s) for s in segments]
        return "/".join([root, "apex", *encoded])

    def list_workspaces(self) -> Any:
        return self.http.get_json(self._apex("workspaces") + "/")

    def get_workspace(self, workspace: str) -> Any:
        return self.http.get_json(self._apex("workspaces", workspace) + "/")

    def list_applications(self, workspace: str | None = None) -> Any:
        ws = self.settings.resolve_workspace(workspace)
        return self.http.get_json(self._apex("workspaces", ws, "applications") + "/")

    def get_application(
        self,
        application_id: int | str,
        *,
        as_export: bool = False,
        export_format: str | None = None,
    ) -> Any:
        """Get application metadata or export payload."""
        url = self._apex("applications", str(application_id))
        params: dict[str, Any] = {}
        if export_format:
            params["format"] = export_format

        headers = {"Accept": "application/sql, application/json, text/plain, */*"}
        if as_export:
            response = self.http.request(
                "GET",
                url,
                params=params or None,
                headers=headers,
            )
            content_type = response.headers.get("content-type", "")
            if "json" in content_type:
                return {
                    "content_type": content_type,
                    "body": response.json(),
                    "encoding": "json",
                }
            return {
                "content_type": content_type,
                "body": response.text,
                "encoding": "text",
                "application_id": str(application_id),
            }
        return self.http.get_json(url, params=params or None, headers=headers)

    def export_application_to_file(
        self,
        application_id: int | str,
        destination: str | Path,
        *,
        export_format: str | None = None,
    ) -> dict[str, Any]:
        payload = self.get_application(
            application_id,
            as_export=True,
            export_format=export_format,
        )
        path = Path(destination)
        path.parent.mkdir(parents=True, exist_ok=True)
        body = payload.get("body", "")
        text = json.dumps(body, indent=2) if isinstance(body, (dict, list)) else str(body)
        path.write_text(text, encoding="utf-8")
        return {
            "application_id": str(application_id),
            "path": str(path.resolve()),
            "bytes": len(text.encode("utf-8")),
            "content_type": payload.get("content_type"),
        }

    def import_application(
        self,
        workspace: str | None,
        application_id: int | str,
        *,
        source: str | Path | bytes,
        content_type: str = "application/sql",
    ) -> dict[str, Any]:
        """Create or replace an application via PUT."""
        ws = self.settings.resolve_workspace(workspace)
        payload, source_label = _load_bytes(source)
        url = self._apex("workspaces", ws, "applications", str(application_id))
        if self.settings.dry_run:
            raise DryRunSkipped(
                "import_application",
                {
                    "workspace": ws,
                    "application_id": str(application_id),
                    "bytes": len(payload),
                    "content_type": content_type,
                    "source": source_label,
                    "url": url,
                },
            )

        response = self.http.put_bytes(url, payload, content_type=content_type)
        result: dict[str, Any] = {
            "workspace": ws,
            "application_id": str(application_id),
            "status_code": response.status_code,
            "source": source_label,
        }
        if response.content:
            ctype = response.headers.get("content-type", "")
            if "json" in ctype:
                result["response"] = response.json()
            else:
                result["response_text"] = response.text[:2000]
        return result

    def delete_application(
        self,
        workspace: str | None,
        application_id: int | str,
    ) -> dict[str, Any]:
        ws = self.settings.resolve_workspace(workspace)
        url = self._apex("workspaces", ws, "applications", str(application_id))
        if self.settings.dry_run:
            raise DryRunSkipped(
                "delete_application",
                {
                    "workspace": ws,
                    "application_id": str(application_id),
                    "url": url,
                },
            )
        response = self.http.delete(url)
        return {
            "workspace": ws,
            "application_id": str(application_id),
            "status_code": response.status_code,
            "deleted": True,
        }

    def instance_statistics(self) -> Any:
        return self.http.get_json(self._apex("statistics", "instance") + "/")

    def overview_statistics(self) -> Any:
        return self.http.get_json(self._apex("statistics", "overview"))

    def workspace_statistics(self, workspace: str | None = None) -> Any:
        ws = self.settings.resolve_workspace(workspace)
        return self.http.get_json(self._apex("statistics", "workspace", ws) + "/")

    def application_statistics(self, application_id: int | str) -> Any:
        return self.http.get_json(
            self._apex("statistics", "application", str(application_id)) + "/"
        )


def _load_bytes(source: str | Path | bytes) -> tuple[bytes, str]:
    if isinstance(source, bytes):
        return source, "<bytes>"
    path = Path(source)
    if path.exists() and path.is_file():
        return path.read_bytes(), str(path.resolve())
    return str(source).encode("utf-8"), "<inline>"
