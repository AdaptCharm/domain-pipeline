# oracle-apex-mcp

Enterprise-friendly **Model Context Protocol (MCP)** server for **Oracle APEX**.

Unlike community servers that open a direct `oracledb` mTLS session with a wallet
(`ORACLE_DB_USER`, `ORACLE_DB_PASS`, `ORACLE_DSN`, `ORACLE_WALLET_DIR`, …), this package
talks to APEX **only over HTTPS through ORDS** — the same front door enterprise users
already use for APEX Builder.

> Full design rationale and alternatives: **[ARCHITECTURE.md](./ARCHITECTURE.md)**  
> Progress tracker: **[ROADMAP.md](./ROADMAP.md)**

## Why this exists

| Constraint | Impact |
|---|---|
| Enterprise APEX accounts cannot download Autonomous wallets | Wallet-based MCP servers fail at connect |
| Schema passwords are vaulted / not issued to individuals | Direct SQL\*Net from laptops is blocked |
| ORDS is already exposed for APEX | HTTP APIs remain a viable control plane |

**Chosen approach: ORDS HTTP Gateway** — APEX Database API for app lifecycle, optional
REST-Enabled SQL for governed statements, optional future workspace bridge modules for
finer metadata automation.

## Features (v0.1)

| MCP tool | Purpose |
|---|---|
| `apex_architecture` | Explain design vs wallet-based alternatives |
| `apex_status` | Non-secret config + wallet independence |
| `apex_ping` | Connectivity probe |
| `apex_list_workspaces` / `apex_get_workspace` | Workspace discovery |
| `apex_list_apps` / `apex_get_app` | Application inventory / metadata |
| `apex_export_app` | Export app to a local file |
| `apex_import_app` | Create/replace app from export SQL |
| `apex_delete_app` | Delete an application |
| `apex_stats` | Overview / instance / workspace / application stats |
| `apex_rest_sql` | Optional ORDS REST-Enabled SQL (`/_/sql`) |

## Requirements

- Python **3.11+**
- Network access to your enterprise **ORDS** base URL
- ORDS **23.1+** with **Database API** enabled (`database.api.enabled=true`)
- Service account credentials that ORDS accepts (**Basic**, **OAuth2**, or **Bearer**)

No Oracle Instant Client. No wallet directory.

## Install

```bash
cd vendors/oracle-apex-mcp
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
# source .venv/bin/activate

pip install -e ".[dev]"
```

## Configure

Copy `.env.example` → `.env` (or inject env vars via your MCP client config).

```env
ORDS_BASE_URL=https://apex.example.com/ords
ORDS_SCHEMA=app_schema          # optional path segment
APEX_WORKSPACE=MY_WORKSPACE
ORDS_AUTH_MODE=basic            # basic | oauth2 | bearer
ORDS_USERNAME=service_account
ORDS_PASSWORD=********
ORDS_REST_SQL_ENABLED=false
ORDS_DRY_RUN=false
```

**Do not set** `ORACLE_DB_*` or wallet variables for this server — it will never read them.

### MCP client snippet

See [`.mcp.json.example`](./.mcp.json.example). Minimal Claude / Cursor style:

```json
{
  "mcpServers": {
    "oracle-apex-mcp": {
      "command": "python",
      "args": ["-m", "oracle_apex_mcp"],
      "cwd": "vendors/oracle-apex-mcp",
      "env": {
        "ORDS_BASE_URL": "https://apex.example.com/ords",
        "APEX_WORKSPACE": "MY_WORKSPACE",
        "ORDS_AUTH_MODE": "basic",
        "ORDS_USERNAME": "service_account",
        "ORDS_PASSWORD": "********"
      }
    }
  }
}
```

## Run

```bash
# stdio (default) — for IDE / Claude Code MCP hosts
python -m oracle_apex_mcp

# streamable HTTP
python -m oracle_apex_mcp --transport streamable-http --port 8000
```

## Platform prerequisites (enterprise checklist)

1. Confirm you can open APEX Builder via the same host as `ORDS_BASE_URL`.
2. Ask the platform team to enable **ORDS Database API** if not already on.
3. Request a **service account** (or OAuth client) allowed to call:
   - `GET/PUT/DELETE .../_/db-api/stable/apex/workspaces/...`
4. Optionally enable **REST-Enabled SQL** for read-only metadata (`ORDS_REST_SQL_ENABLED=true`).
5. Prefer **OAuth2 client credentials** over long-lived basic passwords when available.

### Example ORDS paths

```
GET  {ORDS_BASE_URL}/{schema}/_/db-api/stable/apex/workspaces/
GET  {ORDS_BASE_URL}/{schema}/_/db-api/stable/apex/workspaces/{ws}/applications/
GET  {ORDS_BASE_URL}/{schema}/_/db-api/stable/apex/applications/{app_id}
PUT  {ORDS_BASE_URL}/{schema}/_/db-api/stable/apex/workspaces/{ws}/applications/{app_id}
POST {ORDS_BASE_URL}/{schema}/_/sql
```

## Tests

```bash
pip install -e ".[dev]"
pytest -v
```

All default tests are offline (httpx mock transport). Mark live checks with
`@pytest.mark.integration` if you add them later.

## Project layout

Layered package (no redundant `src/` nesting):

```
vendors/oracle-apex-mcp/
├── ARCHITECTURE.md
├── README.md
├── pyproject.toml
├── oracle_apex_mcp/              # installable package root
│   ├── cli.py                    # process entry (console script)
│   ├── app.py                    # FastMCP composition root
│   ├── server.py                 # compatibility re-exports
│   ├── config/                   # settings + constants
│   ├── domain/                   # errors + architecture facts (no I/O)
│   ├── infra/                    # auth + ORDS HTTP adapters
│   ├── services/                 # gateway facade + DI container
│   └── tools/                    # MCP tool handlers (thin)
└── tests/
```

## Relationship to domain-pipeline

This vendor package is designed to sit beside the domain pipeline’s blueprint / schema
generation flow: generate artefacts offline, then **import** the resulting APEX export
through ORDS without giving developers wallet access.

## License

MIT (same spirit as other tooling in this repository).
