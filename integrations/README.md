Postgres integration demo
=========================

This folder shows how to integrate an MCP server with Postgres for persistence. It includes:

- `migrations/001_create_table.sql` — SQL to create a demo table and insert a row.
- `postgres_demo.py` — Python script that will apply the migration and query the table. It supports three modes:
  - `psycopg` (preferred) — Python DB-API via psycopg/psycopg[binary]
  - `psql` CLI — runs the SQL file using `psql` if available
  - `sqlite` fallback — no external deps; runs the migration adapted for sqlite
- `docker-compose.yml` — launches a Postgres container and auto-runs migrations on first init (via `/docker-entrypoint-initdb.d`).

Quick start (no external deps)
------------------------------
Run the demo using the sqlite fallback (this requires nothing extra):
```bash
python "MCP Learn/integrations/postgres_demo.py"
```

Run with a local Postgres (docker)
-------------------------------
1. Start Postgres container (migrations will be applied on first init):
```bash
cd "MCP Learn/integrations"
docker compose up -d
```
2. Wait until Postgres is ready, then run demo script pointing at the DB:
```bash
export PGHOST=localhost
export PGPORT=5432
export PGUSER=postgres
export PGPASSWORD=example
export PGDATABASE=mcp_demo
python postgres_demo.py
```

Notes & next steps
- To use the `psycopg` path, install `psycopg[binary]` in your environment: `python -m pip install psycopg[binary]`.
- For production use prefer a migration tool (Alembic) and connection pooling.
- The demo script intentionally falls back to sqlite so you can test without extra setup.
This folder will hold small integration stubs showing how to connect MCP servers to external APIs.

Currently included examples (stubs):
- `notion_stub.py` — shows how to fetch a page and expose as a resource.
- `slack_stub.py` — shows how to send messages via webhook (simulated).
- `postgres_demo.py` — shows connecting to a Postgres DB (uses `sqlite` for local demo).

These are stubs for learning; replace with real SDK calls when doing real integrations.
