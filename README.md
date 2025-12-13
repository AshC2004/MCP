# MCP Learn — Quick start

Setup (recommended):

```bash
cd "MCP Learn"
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Run tests (package-free baseline):

```bash
python3 test_mcp.py
python3 -m unittest -q
```

Run the adapter test:

```bash
chmod +x scripts/run_adapter_test.sh
./scripts/run_adapter_test.sh
```

Helpers:
- `scripts/call_hello.py`: simple process-based caller for `server.py`.
- `adapter.py`: HTTP adapter that forwards function-call-like payloads to `server.py`.
# MCP Learn (Python)

This folder contains the learning-focused MCP starter. It mirrors the minimal starter but is placed in its own workspace folder so you can iterate freely.

Files:
- `server.py` — minimal MCP-like server using newline-delimited JSON over stdio.
- `client.py` — minimal client that spawns `server.py`, performs handshake, discovery, tool call, and resource read.
- `requirements.txt` — test dependency (`pytest`).

Run locally:
```bash
python "MCP Learn/client.py"
```

Use this folder to practice: add tools, resources, validation, persistence, and tracing.
