MCP — Full Project Learning Guide (Novice)
=========================================

Purpose
-------
This guide teaches a complete, hands-on path to understand, run, and extend the MCP (Minimal Connector Protocol) starter project in this repository. It's written for a beginner with basic programming experience and focuses on step-by-step labs, commands you can copy-paste, checkpoints, and simple exercises.

Estimated time
--------------
- Total: 10–20 hours (self-paced). Break into short sessions: 1–3 hours each.

Prerequisites
-------------
- A development machine (macOS / Linux / Windows WSL) with:
  - Python 3.8+ installed (python3)
  - Node.js (16+) and npm
  - Git and a text editor (VS Code recommended)
  - Basic familiarity with the command line and JSON

Repository layout (what you'll use)
---------------------------------
- `MCP Learn/` — main learning workspace (root for this guide)
  - `server.py` — stdio NDJSON MCP server (tool registry)
  - `client.py` — example subprocess client
  - `adapter.py` — HTTP adapter that bridges LLMs → MCP
  - `schema_exporter.py` — exports tool schemas for LLMs
  MCP — Full Project Learning Guide (Novice)
  =========================================

  Purpose
  -------
  This guide shows a clear, hands-on path to understand, run, and extend the MCP (Minimal Connector Protocol) starter project included in this workspace. It focuses on short labs, copy-paste commands, and repeatable checkpoints.

  Prerequisites
  -------------
  - Python 3.8+ (python3)
  - Node.js (16+) and npm (for the VS Code extension)
  - Git and a text editor (VS Code recommended)

  Project layout (organized)
  --------------------------
  - project/
    - src/
      - server.py           — stdio NDJSON MCP server (tool registry)
      - client.py           — example subprocess client (exercises server)
      - adapter.py          — HTTP adapter bridging LLMs → MCP
      - async_server.py     — asyncio TCP NDJSON server (optional)
      - schema_exporter.py  — exports tool schemas for LLMs
    - tests/
      - test_mcp.py         — small integration test that runs the client
  - vscode-extension/      — optional VS Code extension (webview + HTTP calls)

  Quick start — validate environment and run the example client
  ----------------------------------------------------------------
  1) From the workspace root run the tests (they exercise `project/src`):

  ```bash
  cd "/Users/ashc/Code/MCP Learn"
  python3 -m unittest -q
  ```

  2) Run the server and the client manually (developer flow):

  ```bash
  # start server (stdio NDJSON)
  python3 -u project/src/server.py &

  # in another terminal, run the client
  python3 project/src/client.py
  ```

  Module A — Environment setup (30–60 minutes)
  --------------------------------------------
  Goal: Prepare your machine and ensure Python + Node are available.

  Commands

  ```bash
  python3 --version
  node --version
  npm --version
  ```

  Module B — Protocol fundamentals (1–2 hours)
  -------------------------------------------
  Goals: Learn NDJSON-over-stdio, message shapes, and the `tool()` registry.

  Lab

  - Read `project/src/server.py` to see the `TOOLS` registry and the `@tool` decorator.
  - Run `python3 project/src/client.py` to observe handshake, discover, and tool calls.

  Module C — Extend the stdio server (1–2 hours)
  ---------------------------------------------
  Goal: Add/modify a tool in `project/src/server.py`.

  Example

  ```python
  @tool
  def echo(msg: str):
      return {"echoed": msg}
  ```

  Restart `project/src/server.py` and re-run the client to validate.

  Module D — Adapter & LLM integration basics (2 hours)
  ---------------------------------------------------
  Goal: Run the HTTP adapter and export tool schemas for LLM function-calls.

  Commands

  ```bash
  # start adapter (it spawns project/src/server.py by default)
  python3 project/src/adapter.py &

  # call adapter with curl
  curl -sS -X POST http://127.0.0.1:8000/call-tool \
    -H 'Content-Type: application/json' \
    -d '{"tool":"get_time","args":{}}' | jq

  # export tools schema
  python3 project/src/schema_exporter.py
  ls project/src/tools_schema.json
  ```

  Module E — Async TCP server (optional)
  -------------------------------------
  Goal: Run the async TCP NDJSON server for learning concurrency.

  ```bash
  python3 project/src/async_server.py
  ```

  Module F — Tests and quality
  ---------------------------
  Run the small integration test that executes the client against the local server:

  ```bash
  python3 -m unittest -q
  ```

  Module G — VS Code extension (optional)
  --------------------------------------
  Open `vscode-extension/` and run the helper to start the Extension Development Host:

  ```bash
  cd vscode-extension
  ./run_extension.sh
  ```

  Packaging & CI
  --------------
  To package the extension locally:

  ```bash
  cd vscode-extension
  npx --yes @vscode/vsce package
  ls -la *.vsix
  ```

  Troubleshooting
  ---------------
  - Adapter connection refused: ensure `project/src/adapter.py` is running.
  - Malformed `package.json`: JSON must be a single object.
  - Tests failing with ResourceWarnings: ensure subprocess pipes are closed.

  Next steps (suggestions)
  -----------------------
  - Add auth to the adapter (Authorization header) and update the extension to send tokens.
  - Add CI lint/test steps to the workflow.
  - Move to a packaged Python project (pyproject.toml) if you want to publish the starter.

  If you'd like, I can now:
  - (A) Move remaining root copies into `project/` and remove duplicates, or
  - (B) Run the test suite now and fix any issues from the restructure, or
  - (C) Add a lesson-per-module under `project/docs/` and update `README.md`.

  File: LEARNING_FULL_PROJECT.md
Checkpoint: Unauthorized calls rejected; authorized calls succeed.
