#!/usr/bin/env python3
# MCP Mastery Learning Roadmap (exhaustive)

This document is a comprehensive, step-by-step curriculum to master the Model Context Protocol (MCP) from first principles through production readiness. It covers prerequisites, deep-dive concepts, hands-on exercises, reference commands, and checklists. Follow each section in order.

---

## 0. How to use this document
- Work in the `MCP Learn` folder.
- Each section has: Goals, Prerequisites, Exercises, Deliverables.
- Track progress in the included `TODO` (your task tracker). Ask for help at any step.

---

## 1. Core prerequisites (must-have skills)

1. Python fundamentals (goal: fluent)
   - Topics: data types, functions, modules, packages, exceptions, file I/O, virtualenv, pip, packaging
   - Exercises: implement small utilities (CSV parser, CLI using `argparse`)

2. Typing & Annotations
   - Topics: `typing` module (Optional, Union, List, Dict, TypedDict), `inspect`, runtime checks
   - Exercises: build a function that validates a dict against a signature

3. Async programming
   - Topics: `asyncio`, event loop, `async`/`await`, tasks, synchronization primitives
   - Exercises: write an `asyncio` TCP echo server and client
## MCP Mastery Learning Roadmap — Beginner to Production

This file is a practical, beginner-focused study guide to build the full MCP project end-to-end.
It starts with what you must know, then lays out topics, hands-on exercises, a step-by-step project build plan, checklists, and resources.

How to use this file
- Work in the `MCP Learn` folder. Use the existing examples (`server.py`, `client.py`, `adapter.py`, `schema_exporter.py`).
- Each section lists Goals → Concepts → Exercises → Deliverables.
- After finishing a section, commit your work and update the TODO tracker.

---

### 1 — Starter prerequisites (what you must know first)
Goals: be able to read and run Python scripts, understand function calls, and inspect simple JSON I/O.

- Python basics (2–4 days)
   - Concepts: variables, lists/dicts, functions, modules, exceptions, pip, virtualenv/venv
   - Exercises: run `server.py` and `client.py`; add a `hello(name)` tool and call it from `client.py`.

- Command-line & subprocess basics (1–2 days)
   - Concepts: `subprocess`, piping stdin/stdout, process lifecycle
   - Exercises: spawn `server.py` from a short script and send a handshake JSON line.

- JSON & NDJSON (1 day)
   - Concepts: `json` module, newline-delimited JSON framing, safe parsing
   - Exercises: inspect `mcp_protocol.log` and explain each IN/OUT line.

Deliverable: add `hello` tool and show a successful call. Commit changes.

---

### 2 — Core MCP building blocks (next 1–2 weeks)
Goals: implement robust tool registration, typed validation, a schema exporter, and a simple adapter.

- Tool registry & decorators
   - Concepts: decorators, `inspect.signature`, `__doc__` usage
   - Exercises: add a `@tool` with multiple typed args, and add signature-based validation to `server.py`.

- Schema export (function -> JSON schema)
   - Concepts: map Python annotations to JSON types, required vs optional params
   - Exercises: run `schema_exporter.py` to create `tools_schema.json`.

- Adapter (function-call bridge)
   - Concepts: HTTP endpoint, mapping function-call payloads to MCP `call_tool`, persistent server vs per-call subprocess
   - Exercises: start `adapter.py` and call `/call-tool` with `curl` to trigger `get_sample_data`.

Deliverable: `tools_schema.json`, `adapter.py` running locally and returning MCP results.

---

### 3 — Persistence, migrations & testing (1 week)
Goals: add storage, migrations, and robust tests.

- Database integration
   - Concepts: sqlite for local dev, Postgres for production, simple SQL CRUD, connection handling
   - Exercises: run `integrations/postgres_demo.py` (sqlite fallback) and inspect `integrations/demo.db`.

- Migrations
   - Concepts: Alembic basics (revision scripts), idempotent migrations
   - Exercises: create a migration file that creates `sample_data` and run it using sqlite.

- Tests
   - Concepts: unit vs integration tests, contract tests for MCP protocol
   - Exercises: add tests that spawn `server.py` and validate responses; expand `test_mcp.py` to cover `get_sample_data` and `insert_sample`.

Deliverable: migration SQL, passing tests (`python3 test_mcp.py`).

---

### 4 — Security, auth & input validation (3–5 days)
Goals: protect your MCP endpoints so tools can be called safely.

- Input validation & safe execution
   - Concepts: argument sanitization, type checks, limiting expensive operations
   - Exercises: add validation for text length and numeric ranges in a tool.

- Authentication
   - Concepts: service tokens, short-lived JWTs, scopes/ACLs
   - Exercises: use `auth.py` to validate a token before allowing `call_tool`.

- Rate limiting & quotas
   - Concepts: token buckets, simple in-memory counters
   - Exercises: add a per-client rate limiter to `adapter.py`.

Deliverable: token-based auth flow and a short security checklist `SECURITY_CHECKLIST.md`.

---

### 5 — Observability & operations (2–3 days)
Goals: be able to inspect behavior, metrics, and logs.

- Structured logging & protocol tracing
   - Concepts: JSON logs, `mcp_protocol.log` format, avoiding protocol contamination
   - Exercises: load `mcp_protocol.log` and write a small analyzer that aggregates tool call counts.

- Metrics & health
   - Concepts: Prometheus exposition format, `/metrics`, health endpoints
   - Exercises: run `metrics.py` and query `/metrics` locally.

- Monitoring checklist
   - Items: log rotation, alert thresholds for error rate, latency p95 tracking

Deliverable: `metrics.py` running and a short ops playbook.

---

### 6 — Workers, batching & scaling (1 week)
Goals: add background processing and scale patterns.

- Worker design
   - Concepts: message queues, idempotency, retries, backoff
   - Exercises: implement `worker.py` to accept tasks from `insert_sample` requests and process them asynchronously.

- Horizontal scaling
   - Concepts: running many MCP server instances, using a message broker, sticky sessions

Deliverable: demo worker and documentation on scaling options.

---

### 7 — Packaging, CI/CD & deployment (3–5 days)
Goals: make the project reproducible and deployable.

- Packaging
   - Concepts: `requirements.txt` or `pyproject.toml`, lightweight virtualenv scripts
   - Exercises: add `requirements.txt` listing `flask` and `psycopg` as optional extras.

- CI
   - Concepts: GitHub Actions for tests, linting and basic security checks
   - Exercises: ensure `.github/workflows/ci.yml` runs `python3 test_mcp.py` and `schema_exporter.py`.

- Docker & compose
   - Exercises: build image and run `docker-compose up` for `postgres` + your adapter + server.

Deliverable: reproducible build steps and CI passing.

---

### 8 — Integration with LLMs / Copilot (guided lab)
Goals: connect your MCP to an LLM via the adapter function-call approach.

- Steps (lab):
   1. Run `schema_exporter.py` to produce `tools_schema.json`.
   2. Start `adapter.py`.
   3. Use a local test client script to simulate an LLM function call and POST to `/call-tool`.
   4. Read results and feed them back to the LLM or UI.

- Exercises: repeat the lab and expand a tool to accept more structured arguments (e.g., a nested object).

Deliverable: working `tools_schema.json` and a short demo script showing end-to-end call.

---

### 9 — Final project checklist (before declaring 'done')
- All core tools implemented and documented in `server.py`.
- `tools_schema.json` exists and matches real signatures.
- Adapter runs and returns valid MCP `result` responses via `/call-tool`.
- Tests: unit + integration pass (`python3 test_mcp.py`).
- Security: tokens validated, input length limits, and basic rate limiting in place.
- Observability: `mcp_protocol.log` rotated, `/metrics` present.
- Deployment: Docker image builds and `docker-compose up` runs a demo stack.

---

### 10 — Weekly learning schedule (recommended)
- Week 1: Sections 1–2 (prereqs + core building blocks). Aim to finish the adapter lab.
- Week 2: Sections 3–5 (persistence, testing, security, observability).
- Week 3: Sections 6–7 (workers, packaging, CI). Start a small deployment with Docker.
- Week 4: Section 8 (LLM integration) and polish docs + checklist.

---

## Resources (quick links and starting reads)
- Python: https://docs.python.org/3/
- AsyncIO primers: https://docs.python.org/3/library/asyncio.html
- SQLite quickstart: https://sqlite.org/docs.html
- Alembic migration docs: https://alembic.sqlalchemy.org/
- Prometheus exposition format: https://prometheus.io/docs/instrumenting/exposition_formats/

## Common pitfalls & tips
- Never print unstructured text to server stdout — only emit NDJSON protocol messages.
- When spawning subprocesses, always resolve paths with `os.path.abspath` to avoid BrokenPipe errors.
- Keep schema and code in sync — regenerate `tools_schema.json` after changing signatures.

---

Detailed expansion: labs, checklists, and acceptance criteria

Each major section below is expanded into a step-by-step lab with explicit commands, expected outputs, and assessment criteria. Follow them in order and run the checks listed under "Acceptance" before moving on.

Lab 1 — Run & extend the minimal MCP server (time: 2–4 hours)
Goals: run the current server, understand the NDJSON protocol, add a tool, and verify end-to-end calling.

Steps:
1. Create and activate a Python virtual environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

2. Run the existing tests to confirm baseline:

```bash
cd "MCP Learn"
python3 test_mcp.py -q
```

Expected: `ok` and exit code 0.

3. Add a new tool in `server.py`:

- Edit `server.py` and add:

```python
@tool('hello')
def hello(name: str = 'world'):
      """Return a greeting string for `name`."""
      return f'hello {name}'
```

4. Spawn the server in a subprocess and call the new tool (example script `scripts/call_hello.py`):

```python
import subprocess, sys, json
p = subprocess.Popen([sys.executable, 'server.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
p.stdin.write(json.dumps({'id':1,'type':'handshake'}) + '\n'); p.stdin.flush();
p.stdout.readline()
p.stdin.write(json.dumps({'id':2,'type':'call_tool','tool':'hello','args':{'name':'Ash'}}) + '\n'); p.stdin.flush()
print(p.stdout.readline())
p.terminate()
```

Acceptance:
- Script prints a JSON `result` with `hello Ash`.

Lab 2 — Schema exporter and function spec (time: 2–6 hours)
Goals: generate `tools_schema.json` and verify types.

Steps:
1. Run `schema_exporter.py`:

```bash
python3 schema_exporter.py
ls -l tools_schema.json
cat tools_schema.json
```

2. Verify `tools_schema.json` contains an entry for `hello` with `name` param of type `string` (or `string` mapping).

Acceptance:
- `tools_schema.json` exists and the schema matches `server.py` signatures.

Lab 3 — Adapter function-call flow and local test harness (time: 3–6 hours)
Goals: run `adapter.py`, make an HTTP call that triggers the `hello` tool, and return results.

Steps:
1. Start adapter (background):

```bash
python3 adapter.py &
```

2. Use curl to call the adapter:

```bash
curl -sS -X POST http://127.0.0.1:8000/call-tool -H 'Content-Type: application/json' \
   -d '{"tool":"hello","args":{"name":"Ash"}}'
```

Expected output: JSON containing result `hello Ash`.

Acceptance:
- Adapter returns the MCP `result` object and `test_mcp.py` still passes.

Lab 4 — Database migrations, demo DB, and tests (time: 1–2 days)
Goals: understand migration flow and run demos with sqlite fallback.

Steps:
1. Inspect `integrations/migrations/001_create_table.sql` and run it using sqlite3:

```bash
sqlite3 integrations/demo.db < integrations/migrations/001_create_table.sql
sqlite3 integrations/demo.db 'SELECT * FROM sample_data;'
```

2. Run `integrations/postgres_demo.py` to ensure it can detect sqlite fallback and print rows.

Acceptance:
- Migration created table and sample row exists. Demo script prints rows.

Lab 5 — Contract tests & CI (time: 1 day)
Goals: add a contract test that asserts the protocol shape and fields for `call_tool` results.

Steps:
1. Add `tests/test_contract.py` with two checks:
   - handshake round-trip responds with `handshake_ack`
   - `call_tool` returns a `result` with `result` key

2. Run tests locally and in CI.

Acceptance:
- Tests pass locally; add to `.github/workflows/ci.yml` if needed.

Lab 6 — Auth, rate-limiting & secure adapter (time: 1–3 days)
Goals: add token validation and a simple token bucket.

Steps:
1. Implement a check in `adapter.py` that requires header `Authorization: Bearer <token>` for calls.
2. Use `auth.py` helper to validate token signature and scope.
3. Add an in-memory rate limiter keyed by token.

Acceptance:
- Requests without valid token return 401; over-quota requests return 429.

Lab 7 — Async server & performance profiling (time: 1–2 days)
Goals: convert `server.py` into `async_server.py` using `asyncio` and benchmark latency.

Steps:
1. Implement `async_server.py` that accepts NDJSON over TCP or stdio with `asyncio`
2. Use `ab` or a small Python script to measure round-trip latency and concurrency.

Acceptance:
- Async server supports 50 concurrent calls in a simple benchmark with stable latency.

Evaluation rubric and acceptance criteria (how to know you're a 'master')
- Can explain NDJSON protocol and show the `mcp_protocol.log` entries and what each field means.
- Can add a tool, regenerate schema, and call it via the adapter without manual fixes.
- Tests cover handshake, discover, and at least two tools including a DB-backed tool.
- Adapter enforces auth and basic rate limits.
- Able to containerize the stack and run `docker-compose up` for a local demo.

Appendix: quick commands and useful snippets
- Run tests:

```bash
cd "MCP Learn"
python3 test_mcp.py -q
```

- Generate tools schema:

```bash
python3 schema_exporter.py
cat tools_schema.json
```

- Start adapter:

```bash
python3 adapter.py
curl -sS -X POST http://127.0.0.1:8000/call-tool -H 'Content-Type: application/json' -d '{"tool":"get_sample_data","args":{"limit":1}}'
```

Recommended readings (organized by section)
- Python & stdlib: official docs and Real Python tutorials
- Asyncio: "Asynchronous Programming with asyncio" (PyCon talks and docs)
- Databases: Postgres tutorial and Alembic quickstart
- Observability: Prometheus instrumentation guide and structured logging best practices

If you'd like, I will now create the following supporting files for the expanded labs:
- a `scripts/` folder with small runnable helpers (call_hello.py, run_adapter_test.sh)
- a `tests/test_contract.py` contract test
- a `requirements.txt` with optional extras (`flask`, `psycopg[binary]`)

Tell me which of the three you'd like me to add next and I'll create the files and run the tests.

If you want, I will now: (pick one)
- implement the async server and run tests, or
- add a guided lab script that walks you through each exercise interactively, or
- scaffold production-ready Alembic integration and a `requirements.txt`.
