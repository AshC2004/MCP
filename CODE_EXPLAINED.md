# MCP Learn — Codebase Explanation

This document explains every file and component in the `MCP Learn` folder, what it does, how it works, how to run it, and debugging/next-step guidance. Use this as the single reference to understand the project implementation and where to extend it.

---

## Project layout (top-level)

- `server.py` — Primary minimal MCP server (stdio, NDJSON). Exposes tools and resources, performs typed-argument validation, logs protocol messages to `mcp_protocol.log` and contains two DB-backed tools with a sqlite fallback.
- `client.py` — Minimal client that spawns `server.py` as a subprocess, runs handshake/discover/tool-calls/resource-read, and demonstrates DB-backed tool usage.
- `async_server.py` — Asyncio-based minimal MCP-style server demonstrating async message handling.
- `cache.py` — Simple in-memory TTL cache with optional JSON persistence for local development.
- `auth.py` — Educational JWT-like token generator/validator using HMAC-SHA256 (stdlib-only). Not production secure — for learning.
- `worker.py` — Small background worker harness using multiprocessing.Queue (demo for background tasks).
- `metrics.py` — Tiny Prometheus-style `/metrics` exposition server (text format) implemented with stdlib `http.server`.
- `mcp_protocol.log` — Protocol trace file created by `server.py` (IN/OUT JSON entries with timestamps).
- `test_mcp.py` — Package-free integration test that runs the client and asserts behavior. Useful for CI without third-party test runners.
- `README.md` — Short instructions for the folder and how to run the client.
- `LEARNING.md` — Detailed learning roadmap and curriculum for MCP mastery.
- `CODE_EXPLAINED.md` — (this file) full code explanation.
- `Dockerfile`, `docker-compose.yml` — Basic containerization/dev compose for the learning project.

### `integrations/` folder

- `README.md` — How the integrations folder is structured and instructions.
- `postgres_demo.py` — Integration demo that applies a migration and reads `sample_data`, supporting three modes:
  - `psycopg` (programmatic Postgres via Python) if installed and `PG*` env set.
  - `psql` CLI (executes migration file using `psql`), if available.
  - `sqlite` fallback (no external deps) — runs adapted SQL with `sqlite3`.
- `migrations/001_create_table.sql` — SQL migration that creates `sample_data` and inserts an idempotent demo row.
- `docker-compose.yml` — Launches a Postgres container that auto-applies SQL migration files from `./migrations`.

---

## Detailed file explanations and important code blocks

### `server.py`

Purpose
- Minimal MCP server that reads newline-delimited JSON requests from `stdin` and writes JSON responses to `stdout`.
- Keeps `stdout` reserved exclusively for MCP messages; diagnostic logs go to `mcp_protocol.log` or `stderr` (never `stdout`).

Key behaviors
- Message processing loop: reads lines from `stdin`, `json.loads()` them, logs incoming messages, and dispatches by `type`.
- Supported message `type` values:
  - `handshake` -> returns a `handshake_ack` with server name and version.
  - `discover` -> returns list of tool names and resource URIs.
  - `call_tool` -> validates arguments, calls the registered tool function, returns `result` or an `error` with `details`.
  - `read_resource` -> returns resource content for a given resource URI.

Tool registration
- `def tool(name=None):` decorator registers functions into `TOOLS` mapping. Use `@tool('mytool')` to expose functions.

Typed-argument validation
- Uses `inspect.signature(fn)` to enumerate function parameters and their annotations.
- For parameters annotated with builtin types (`int`, `str`, `bool`, `float`), it performs `isinstance()` checks and reports mismatches in a structured `details` field.
- Missing required arguments produce clear `details` issues.

Database integration
- `_get_db_conn()` tries to connect to Postgres (via `psycopg`) if `PGHOST` is set in env; otherwise falls back to SQLite using `integrations/demo.db`.
- Two demo DB-backed tools are registered:
  - `get_sample_data(limit:int=10)` — returns rows.
  - `insert_sample(name:str)` — inserts a row and returns the new id.
- These tools demonstrate how to wire MCP tool calls to persistent storage, with a safe fallback for local development.

Protocol logging
- All incoming and outgoing JSON messages are appended to `mcp_protocol.log` with UTC timestamps and direction (`IN` / `OUT`).

Why this architecture
- Keeping stdio as the transport makes the server easy to spawn as a subprocess for local clients and tests. Typed validation helps clients generate correct calls and gives machine-readable errors.

How to extend
- Add new tools by decorating functions with `@tool('name')` and ensuring return values are JSON-serializable.
- To add async tools, either call `asyncio.run()` inside a sync wrapper or implement `async_server.py` and use an async transport.

Security note
- Do not use `print()` for debugging in `server.py` — it will corrupt the MCP protocol. Use `log_protocol` (file) or `stderr` for human logs.

Example: discovery response
```
{"id": 2, "type": "discover_resp", "tools": ["get_time","get_sample_data","insert_sample"], "resources": ["info://about"]}
```

---

### `client.py`

Purpose
- Minimal demonstration client that spawns `server.py` as a subprocess and drives the MCP conversation using NDJSON messages.

What it does
- Sends handshake, discovers tools/resources, calls `get_time`, reads `info://about`, then exercises DB-backed tools (`insert_sample`, `get_sample_data`).
- Uses `proc.stdin.write(json.dumps(obj) + "\n")` and `proc.stdout.readline()` to interact.

How to run
```bash
python3 client.py
```
This prints the server's JSON responses as lines.

Debugging
- If client sees no response, check `mcp_protocol.log` for what server received and sent.

---

### `async_server.py`

Purpose
- Demonstrates an asyncio variant: reads `stdin` using an asyncio reader and processes messages concurrently by launching tasks via `asyncio.create_task(handle_message(msg))`.

Use-case
- Useful when you want non-blocking handlers or to integrate MCP with async I/O and other async services.

Run (example)
```bash
python3 async_server.py
```
It expects NDJSON lines on stdin similar to `server.py`.

---

### `cache.py`

Purpose
- In-memory TTL cache for development experiments. Optional JSON persistence to `mcp_cache.json`.

API
- `set(key, value, ttl=None)`, `get(key, default=None)`, `delete(key)`.

Notes
- Use for local prototyping instead of Redis. Replace it with a real Redis client in production.

---

### `auth.py`

Purpose
- Educational HMAC-SHA256 “JWT-like” token creation and verification using only stdlib (`hmac`, `hashlib`, `base64`).

Functions
- `make_token(payload:dict, secret:str, expire_seconds:int) -> str` — returns compact token (header.payload.sig)
- `verify_token(token:str, secret:str) -> dict` — validates signature and expiration, returns payload.

Important
- This is for learning only. Use a well-tested library (PyJWT, authlib) in production.

---

### `worker.py`

Purpose
- Simple background worker loop using multiprocessing `Queue` for demo jobs and retries.

API
- `start_worker()` returns `(process, queue)`; push `(callable, args)` tuples into queue.

Notes
- For production use Celery, RQ, or other battle-tested worker frameworks.

---

### `metrics.py`

Purpose
- Exposes a minimal `/metrics` endpoint using the Prometheus text exposition format so you can scrape simple counters with Prometheus.

API
- `inc(name, amount=1)` increments a named counter.
- `start_metrics_server(port=9000)` starts a background HTTP server exposing metrics.

How to test
```bash
python3 metrics.py
# Visit http://localhost:9000/metrics
```

---

### `test_mcp.py`

Purpose
- Small, package-free integration test. Runs `client.py` as a subprocess, captures stdout, and asserts expected content (`handshake_ack`, `discover_resp`, `result`).

Why it's useful
- It lets CI run a quick verification without `pytest` installed. The repository includes a GitHub Actions job that runs the script.

Run locally
```bash
python3 test_mcp.py
```

---

### `integrations/postgres_demo.py` and `migrations/001_create_table.sql`

Purpose
- Demonstrates how to apply SQL migrations and read/write `sample_data` using either Postgres (psycopg or psql) or sqlite fallback.

Migration details
- `001_create_table.sql` is idempotent for Postgres and inserts a demo row if table is empty.

Modes
- `psycopg` mode: programmatic DB connection — recommended for application code.
- `psql` mode: CLI-driven migration (useful in CI/CD or when drivers unavailable).
- `sqlite` fallback: guarantees the demo runs without external dependencies.

How to run (sqlite fallback — no deps):
```bash
python3 integrations/postgres_demo.py
```

How to run with Docker Postgres (recommended for full integration test):
```bash
cd "MCP Learn/integrations"
docker compose up -d
export PGHOST=localhost PGPORT=5432 PGUSER=postgres PGPASSWORD=example PGDATABASE=mcp_demo
python3 postgres_demo.py
```

Notes
- To use `psycopg` path, install `psycopg[binary]` in your Python environment.

---

## How to run everything (quick checklist)

1. Run the client demo (uses builtin sqlite fallback if DB not configured):
```bash
cd "MCP Learn"
python3 client.py
```

2. Run package-free tests:
```bash
python3 test_mcp.py
```

3. Run integration demo with Docker Postgres:
```bash
cd "MCP Learn/integrations"
docker compose up -d
export PGHOST=localhost PGPORT=5432 PGUSER=postgres PGPASSWORD=example PGDATABASE=mcp_demo
python3 postgres_demo.py
```

4. Inspect protocol trace:
```bash
less "MCP Learn/mcp_protocol.log"
```

5. Start minimal metrics server for scraping:
```bash
python3 metrics.py
# then visit http://localhost:9000/metrics
```

---

## Debugging tips and common pitfalls

- Never write free-form `print()` statements to stdout in the server — they will corrupt the protocol. Use `log_protocol()` which writes to `mcp_protocol.log`.
- If a client receives `error` with `details`, inspect the `details.issues` for validation failures.
- If `psycopg` import fails, either install it or rely on the sqlite fallback for local tests.
- If docker Postgres migrations don't run, check `docker compose logs postgres` and ensure migration files are readable at `/docker-entrypoint-initdb.d`.

---

## Next steps and suggestions

1. Replace `cache.py` with Redis client and run performance tests.
2. Replace `auth.py` toy token with `PyJWT` or `authlib` and add ACL checks in `server.py` (e.g., require token in handshake or call metadata).
3. Add Alembic scaffolding (I can add files) and connect `alembic` to `integrations` so CI can run controlled migrations.
4. Add OpenAPI-style schema export endpoint for tools so clients can auto-generate callers.
5. Harden production aspects: TLS transport, rate-limiting, proper logging & tracing (OpenTelemetry), and container scanning.

---

If you'd like, I can now:
- scaffold a full Alembic setup and show the commands to run migrations, or
- implement a `tools_schema.json` exporter that generates a JSON schema from tool signatures (client-friendly), or
- walk through any single file line-by-line in greater depth.

Tell me which of those you want next.
