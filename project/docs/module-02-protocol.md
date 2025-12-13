# Module 02 — Protocol Fundamentals

Overview
- NDJSON-over-stdio: newline-delimited JSON objects on stdin/stdout.
- Messages: `handshake`, `discover`, `call_tool`, `result`, `read_resource`.

Read
- `project/src/server.py` — tool registry and message handling.

Quick test

```bash
python3 -u project/src/server.py &
python3 project/src/client.py
```

Exercises
- Exercise 1: Modify `project/src/server.py` to add a `ping` tool returning `pong`.
- Exercise 2: Use `nc` (netcat) to send a NDJSON `discover` to the async TCP server (if running) and inspect the response.

Hints
- `ping` can be added with `@tool` decorator; restart server after edits.
- For `nc` test: `printf '{"id":1,"type":"discover"}\n' | nc 127.0.0.1 9000`.
