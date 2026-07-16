# oracle-apex-mcp — Roadmap & progress

Living tracker for how far this package has gotten. Update statuses as work lands.

| Legend | Meaning |
|---|---|
| ✅ Done | Shipped and verified (tests and/or live) |
| 🟡 Partial | Implemented or configured, not fully proven live |
| 🔴 Blocked | Known blocker; needs env/platform/decision |
| ⬜ Todo | Not started |
| ⏸ Later | Intentionally deferred |

**Last updated:** 2026-07-16  
**Current version:** `0.1.0`  
**Branch context:** `feat/oracle-apex-mcp`  
**Related docs:** [ARCHITECTURE.md](./ARCHITECTURE.md) · [README.md](./README.md)

---

## North star

An enterprise-safe MCP server that lets AI clients **discover, export, import, and manage Oracle APEX applications** without wallet files or `ORACLE_DB_*` credentials — using **ORDS HTTPS only**.

---

## Phase 0 — Problem & design

| Item | Status | Notes |
|---|---|---|
| Constraint: no wallet / no `ORACLE_DB_*` for individual enterprise accounts | ✅ | Documented |
| Evaluate alternatives (oracledb wallet, SQLcl MCP, browser automation, ORDS) | ✅ | See ARCHITECTURE.md |
| Choose **ORDS HTTP Gateway** | ✅ | Best enterprise fit |
| Document architecture & security posture | ✅ | ARCHITECTURE.md, domain/architecture.py |

---

## Phase 1 — MVP package (v0.1)

| Item | Status | Notes |
|---|---|---|
| Installable Python package (`oracle-apex-mcp`) | ✅ | `pyproject.toml`, hatch, console script |
| Layered layout (`config` / `domain` / `infra` / `services` / `tools`) | ✅ | No redundant `src/` nest |
| Settings: `ORDS_*` / `APEX_*` only | ✅ | Wallet env never consumed |
| Auth: Basic, OAuth2 client credentials, Bearer | ✅ | Unit-tested |
| ORDS APEX DB-API client (workspaces, apps, export/import/delete, stats) | ✅ | Unit-tested with mocks |
| Optional REST-Enabled SQL client (`/_/sql`) | ✅ | Gated by `ORDS_REST_SQL_ENABLED` |
| MCP tools registered (12 tools) | ✅ | FastMCP + shared `tool_result` helper |
| CLI: stdio / streamable-http / sse | ✅ | `python -m oracle_apex_mcp` |
| Unit tests (offline) | ✅ | 29 passed (pytest) |
| Lint / type hygiene (ruff, pyright) | ✅ | Clean as of last restructure |
| README + `.env.example` + `.mcp.json.example` | ✅ | oracleapex.com-oriented examples |

### Tools checklist (v0.1 surface)

| Tool | Code | Offline tests | Live ORDS |
|---|---|---|---|
| `apex_architecture` | ✅ | ✅ | ✅ (local run) |
| `apex_status` | ✅ | ✅ | ✅ (local run; config loads) |
| `apex_ping` | ✅ | ✅ | 🔴 SSL verify failed on workstation |
| `apex_list_workspaces` | ✅ | ✅ | 🔴 SSL (not reached) |
| `apex_get_workspace` | ✅ | 🟡 covered indirectly | ⬜ |
| `apex_list_apps` | ✅ | ✅ | 🔴 SSL (not reached) |
| `apex_get_app` | ✅ | 🟡 | ⬜ |
| `apex_export_app` | ✅ | ✅ | ⬜ |
| `apex_import_app` | ✅ | ✅ | ⬜ |
| `apex_delete_app` | ✅ | ✅ (dry-run) | ⬜ |
| `apex_stats` | ✅ | ✅ | ⬜ |
| `apex_rest_sql` | ✅ | ✅ (gate + happy path) | ⬜ / likely off on public APEX |

---

## Phase 2 — First live connectivity (current focus)

Target environment so far: **public** `https://oracleapex.com/ords` with workspace sign-in email/password.

| Item | Status | Notes |
|---|---|---|
| Configure `.env` for oracleapex.com | 🟡 | Base URL + workspace/schema set; secrets in local `.env` only |
| MCP client “connected” | 🟡 | User reports connected; not all agent sessions expose the tools |
| `apex_status` reflects real config | ✅ | e.g. `WKSP_HYDRO` / schema path present in probe |
| TLS to `oracleapex.com` from dev Python | 🔴 | `CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate` |
| Successful `apex_ping` (`ok: true`) | ⬜ | Blocked by TLS (auth not yet validated) |
| Successful `apex_list_workspaces` / `apex_list_apps` | ⬜ | After TLS |
| Confirm APEX Database API enabled for this tenant | ⬜ | May still 401/404 after TLS if API not exposed to workspace users |
| Document cert / corporate CA / `ORDS_VERIFY_SSL` trade-offs | ⬜ | Prefer CA bundle over permanent verify=false |

### Immediate next actions (Phase 2)

1. Fix TLS on the workstation (preferred): install org root CA into Python/`certifi`.
2. Temporary dev bypass only if allowed: `ORDS_VERIFY_SSL=false` in `.env`, re-run `apex_ping`.
3. If ping returns **401**: adjust auth (workspace email may not be ORDS Basic; try schema/OAuth).
4. If ping returns **404**: correct `ORDS_SCHEMA` / path, or request DB-API enablement from platform.
5. When list apps works: mark Phase 2 ✅ and cut a short “live verified” note here.

---

## Phase 3 — Hardening & ops

| Item | Status | Notes |
|---|---|---|
| `ORDS_CA_BUNDLE` / custom cert path support | ⬜ | Better than verify=false |
| Clearer TLS/auth error messages in tool JSON | ⬜ | Faster diagnosis |
| Structured logging (no secrets) | ⬜ | |
| Integration test marker + optional live CI job | ⬜ | Secrets via vault |
| Rate limiting / timeout tuning docs | ⬜ | |
| OAuth2 as recommended default for enterprise | ⬜ | Document Hydro-style flow |
| Versioned OpenAPI/path quirks matrix (ORDS 23–26) | ⬜ | |

---

## Phase 4 — Product depth (beyond lifecycle MVP)

| Item | Status | Notes |
|---|---|---|
| Large export stream-to-disk for CI | ⬜ | |
| Workspace **bridge REST module** template (finer APEX metadata ops) | ⬜ | ARCHITECTURE roadmap |
| Page/region/component tooling (if bridge/API allows) | ⬜ | Not in pure DB-API |
| Dry-run audit log of would-be mutations | ⬜ | |
| Multi-workspace convenience tools | ⬜ | |

---

## Phase 5 — domain-pipeline integration

| Item | Status | Notes |
|---|---|---|
| Map pipeline blueprint → APEX export/import workflow | ⬜ | This monorepo’s generator → MCP deploy |
| Example: generate Airbnb (or Hydro) artefacts → `apex_import_app` | ⬜ | |
| Documented end-to-end “generate → import → list apps” demo | ⬜ | |

---

## Progress snapshot

```
Phase 0  Design .................. ✅ complete
Phase 1  MVP package ............. ✅ complete (offline)
Phase 2  Live connectivity ....... 🔴 blocked (TLS) → next up
Phase 3  Hardening ............... ⬜ not started
Phase 4  Product depth ........... ⬜ not started
Phase 5  domain-pipeline glue .... ⬜ not started
```

**Where we are in one sentence:**  
The MCP server is built, tested offline, configurable for oracleapex.com, and loadable by an MCP host — but **live ORDS calls from this workstation still fail TLS certificate verification**, so end-to-end APEX operations are not proven yet.

---

## Decision log (short)

| Date | Decision | Why |
|---|---|---|
| 2026-07-16 | ORDS HTTP Gateway, not wallet/`oracledb` | Enterprise accounts cannot use wallet env vars |
| 2026-07-16 | Flat package under `oracle_apex_mcp/` (no `src/`) | Clear monorepo vendor layout + layered modules |
| 2026-07-16 | Default tool surface = lifecycle (list/export/import/delete/stats) | Matches ORDS APEX DB-API; component edits deferred |
| 2026-07-16 | Target host example: `https://oracleapex.com/ords` | User’s public workspace sign-in entry point |

---

## How to update this file

When you complete or block work:

1. Flip the status emoji in the relevant table.
2. Bump **Last updated**.
3. Add a row to **Decision log** if the approach changes.
4. Keep secrets out of this file (workspace names OK; passwords never).
