# Architecture: Enterprise Oracle APEX MCP (ORDS HTTP Gateway)

## Problem

Enterprise APEX accounts typically **cannot** obtain the Autonomous Database wallet and schema
credentials used by community MCP servers such as
[`TechFernandesLTDA/apex-mcp`](https://github.com/TechFernandesLTDA/apex-mcp):

| Variable | Why it is blocked |
|---|---|
| `ORACLE_DB_USER` / `ORACLE_DB_PASS` | Schema credentials are vaulted / team-owned |
| `ORACLE_DSN` | TNS aliases not distributed to individual workstations |
| `ORACLE_WALLET_DIR` / `ORACLE_WALLET_PASSWORD` | Wallet download restricted by security policy |

Those servers connect with the `oracledb` thin driver over mTLS and execute
`wwv_flow_imp_page.*` PL/SQL directly. That path is excellent for ADB personal sandboxes,
but it is a non-starter for locked-down enterprise tenants.

We need an MCP server that still lets AI clients list, export, import, inspect, and (when
permitted) change APEX applications — **without a wallet and without a direct SQL\*Net
session from the developer laptop**.

## Approach evaluation

| # | Approach | How it talks to APEX | Needs wallet / DB driver? | Enterprise fit | Notes |
|---|---|---|---|---|---|
| A | **Direct `oracledb` + wallet** (community apex-mcp) | mTLS → DB → `wwv_flow_imp_*` | **Yes** | Poor | Blocked by org policy; highest power for component-level edits |
| B | **SQLcl MCP** | SQLcl cloud connection → SQL | Often yes | Poor–Medium | Still a DB session; same credential problem |
| C | **ORDS built-in MCP** (ORDS 26.x) | HTTP MCP endpoint to approved SQL | No wallet on client | Medium | Requires ORDS admin enablement; geared to SQL/data, not APEX App Builder tools |
| D | **Browser / App Builder automation** | UI scraping | No | Poor | Fragile, SSO/MFA painful, policy risk |
| E | **ORDS HTTP Gateway (chosen)** | HTTPS → ORDS APEX DB-API + optional REST-Enabled SQL + optional bridge module | **No** | **Best** | Uses the same front door enterprises already open for APEX (`/ords`) |

### Why E wins

1. **Already allowed on the network**: developers already hit ORDS for APEX Builder URLs.
2. **Auth models match enterprise IAM**: Basic (schema service account), OAuth2 client
   credentials, or bearer tokens from an IdP — **no wallet files on disk**.
3. **Official APEX surface**: ORDS Database API exposes stable APEX endpoints for workspaces,
   applications, export/import, and statistics (ORDS 23.1+ with Database API enabled).
4. **Escape hatch for SQL**: when REST-Enabled SQL (`/_/sql`) is enabled for a schema, the MCP
   can run governed statements without SQLcl or Instant Client.
5. **Extensible**: a workspace can publish a thin **bridge REST module** wrapping approved
   `APEX_APPLICATION_INSTALL` / metadata APIs if component-level automation is required later.

Trade-off: pure ORDS APEX DB-API is stronger at **application lifecycle** (list / export /
import / delete / stats) than at fine-grained “add Interactive Grid to page 10” mutations.
Those stay possible via REST-Enabled SQL or a bridge module when the platform team allows it —
without ever putting a wallet on a laptop.

## Chosen architecture

```
┌──────────────────────────────────────────────────────────────┐
│  AI client (Claude / Cursor / VS Code / Grok / …)            │
└────────────────────────────┬─────────────────────────────────┘
                             │ MCP (stdio | streamable-http)
                             ▼
┌──────────────────────────────────────────────────────────────┐
│  oracle-apex-mcp  (Python 3.11+, this package)               │
│  ┌────────────┐  ┌──────────────┐  ┌───────────────────────┐ │
│  │ config +   │  │ AuthProvider │  │ OrdsHttpClient        │ │
│  │ settings   │→ │ basic/oauth2 │→ │ (httpx, retries)      │ │
│  └────────────┘  │ /bearer      │  └───────────┬───────────┘ │
│                  └──────────────┘              │             │
│  Tools: status, workspaces, apps, export,      │             │
│         import, delete, stats, rest_sql        │             │
└────────────────────────────────────────────────┼─────────────┘
                                                 │ HTTPS only
                     ┌───────────────────────────┼───────────────────────────┐
                     ▼                           ▼                           ▼
            ORDS APEX DB-API              REST-Enabled SQL            Optional bridge
     /_/db-api/{stable|latest}/apex/         /_/sql                 /ords/{schema}/…
         workspaces, applications,                                    custom REST
         statistics, export/import
                     │                           │                           │
                     └───────────────────────────┴───────────────────────────┘
                                                 │
                                                 ▼
                                    Oracle APEX + Database
                                 (enterprise tenancy; no wallet
                                  leaves the data centre)
```

### Layers (package layout)

```
oracle_apex_mcp/
  cli.py / app.py / server.py   # process entry + composition root
  config/                       # settings, constants
  domain/                       # errors, architecture facts (pure)
  infra/                        # auth providers, ORDS HTTP adapters
  services/                     # gateway facade + DI container
  tools/                        # thin MCP tool handlers + shared response helper
```

| Layer | Responsibility |
|---|---|
| **tools/** | MCP surface: stable names, JSON results, shared error mapping |
| **services/** | Gateway facade (status/ping) + process DI container |
| **infra/** | Auth + ORDS DB-API + REST SQL HTTP adapters |
| **domain/** | Errors and architecture metadata (no I/O) |
| **config/** | Env-driven settings (`ORDS_*`, `APEX_*`) — never wallet vars |

### Configuration surface (enterprise)

| Variable | Purpose |
|---|---|
| `ORDS_BASE_URL` | e.g. `https://apex.example.com/ords` |
| `ORDS_SCHEMA` | Optional schema path segment for DB-API (`/ords/{schema}/_/db-api/...`) |
| `ORDS_DB_API_VERSION` | `stable` (default) or `latest` |
| `APEX_WORKSPACE` | Default workspace name |
| `ORDS_AUTH_MODE` | `basic` \| `oauth2` \| `bearer` |
| `ORDS_USERNAME` / `ORDS_PASSWORD` | Basic auth service account |
| `ORDS_CLIENT_ID` / `ORDS_CLIENT_SECRET` / `ORDS_TOKEN_URL` | OAuth2 client credentials |
| `ORDS_BEARER_TOKEN` | Pre-issued access token |
| `ORDS_VERIFY_SSL` | `true`/`false` (default true) |
| `ORDS_TIMEOUT_SECONDS` | HTTP timeout |
| `ORDS_REST_SQL_ENABLED` | Gate the `apex_rest_sql` tool |
| `MCP_TRANSPORT` / `MCP_HOST` / `MCP_PORT` | Server transport |

Explicitly **unsupported** (by design): `ORACLE_DB_USER`, `ORACLE_DB_PASS`, `ORACLE_DSN`,
`ORACLE_WALLET_DIR`, `ORACLE_WALLET_PASSWORD`.

### Security posture

- Secrets only via environment or secret manager injection — never committed.
- TLS verification on by default.
- Optional dry-run mode for mutating tools (import / delete / REST SQL).
- REST SQL is disabled unless `ORDS_REST_SQL_ENABLED=true`.
- Prefer OAuth2 client credentials for production service accounts.

### Roadmap (post-MVP)

1. Workspace bridge module templates (ORDS handlers for page/region metadata).
2. Streaming large exports to disk for CI/CD pipelines.
3. Integration with this repo’s domain pipeline (blueprint → APEX app import).
4. Optional dual-mode adapter if a future team gains wallet access (keep ORDS as default).

## Decision

**Implement Approach E: ORDS HTTP Gateway MCP** under `vendors/oracle-apex-mcp`.

It is the only option that is simultaneously:

- reachable under typical enterprise network policy,
- free of wallet / Instant Client / direct DB credentials on the workstation,
- aligned with Oracle-supported APEX deployment APIs, and
- extensible toward richer automation without redesigning the MCP surface.
