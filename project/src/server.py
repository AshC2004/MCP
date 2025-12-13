#!/usr/bin/env python3
"""Minimal MCP-like server over stdio for learning and experimentation.

Protocol: newline-delimited JSON messages. Each message is an object with:
 - id: client-supplied id
 - type: one of 'handshake', 'discover', 'call_tool'

Responses are JSON objects written to stdout, one per line.
This server exposes one tool: `get_time` and one resource: `info://about`.
"""
import sys
import json
import inspect
from datetime import datetime
from pathlib import Path

# Log file for protocol messages (don't write to stdout)
LOG_PATH = Path(__file__).with_name("mcp_protocol.log")


def log_protocol(direction: str, payload):
    try:
        ts = datetime.utcnow().isoformat()
        entry = {"ts": ts, "dir": direction, "payload": payload}
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        # never break the protocol for logging failures
        pass


TOOLS = {}
#!/usr/bin/env python3
"""Clean MCP demo server (NDJSON over stdio).

Placed in `project/src/` as the canonical learning server. It exposes a
small tool registry via the `tool` decorator and a simple resource map.

Run with: `python -u project/src/server.py` and then send newline-delimited
JSON messages on stdin. Responses are written to stdout one-per-line.
"""

from typing import Dict, Any
import json
import sys
import time
import sqlite3
import os
import inspect
from datetime import datetime
from pathlib import Path


LOG_PATH = Path(__file__).with_name("mcp_protocol.log")


def log_protocol(direction: str, payload: Any) -> None:
    try:
        ts = datetime.utcnow().isoformat()
        entry = {"ts": ts, "dir": direction, "payload": payload}
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        pass


TOOLS: Dict[str, Any] = {}
RESOURCES: Dict[str, Any] = {"info://about": {"name": "MCP Demo Server", "version": "0.1"}}


def tool(fn):
    TOOLS[fn.__name__] = fn
    return fn


def send(obj: Dict[str, Any]) -> None:
    try:
        log_protocol("OUT", obj)
    except Exception:
        pass
    sys.stdout.write(json.dumps(obj, default=str) + "\n")
    sys.stdout.flush()


@tool
def get_time() -> Dict[str, float]:
    """Return current epoch time."""
    return {"time": time.time()}


@tool
def _get_db_conn():
    db = os.path.join(os.path.dirname(__file__), "mcp_demo.db")
    conn = sqlite3.connect(db)
    return conn


@tool
def get_sample_data(limit: int = 10):
    conn = _get_db_conn()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS samples (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT)")
    cur.execute("SELECT id, name FROM samples ORDER BY id DESC LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    return {"rows": rows}


@tool
def insert_sample(name: str = "unknown"):
    conn = _get_db_conn()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS samples (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT)")
    cur.execute("INSERT INTO samples (name) VALUES (?)", (name,))
    conn.commit()
    conn.close()
    return {"ok": True}


def handle_message(msg: Dict[str, Any]) -> None:
    log_protocol("IN", msg)
    mid = msg.get("id")
    mtype = msg.get("type")

    if mtype == "handshake":
        send({"id": mid, "type": "handshake_ack", "server": "mcp-starter", "version": "1.0"})
        return

    if mtype == "discover":
        send({"id": mid, "type": "discover_resp", "tools": list(TOOLS.keys()), "resources": list(RESOURCES.keys())})
        return

    if mtype == "call_tool":
        tool_name = msg.get("tool")
        args = msg.get("args", {}) or {}
        fn = TOOLS.get(tool_name)
        if fn is None:
            send({"id": mid, "type": "error", "error": f"unknown tool: {tool_name}", "details": {"available_tools": list(TOOLS.keys())}})
            return

        # Basic typed-argument validation using annotations
        sig = inspect.signature(fn)
        bad = []
        call_args = {}
        for name, param in sig.parameters.items():
            ann = param.annotation
            if name in args:
                val = args[name]
                if ann is not inspect._empty and isinstance(ann, type):
                    if not isinstance(val, ann):
                        bad.append({"arg": name, "expected": ann.__name__, "got": type(val).__name__})
                    else:
                        call_args[name] = val
                else:
                    call_args[name] = val
            else:
                if param.default is inspect._empty:
                    bad.append({"arg": name, "expected": "required", "got": "missing"})

        if bad:
            send({"id": mid, "type": "error", "error": f"argument validation failed for tool {tool_name}", "details": {"issues": bad, "expected_signature": str(sig)}})
            return

        try:
            result = fn(**call_args)
            send({"id": mid, "type": "result", "result": result})
        except Exception as e:
            send({"id": mid, "type": "error", "error": "tool execution error", "details": str(e)})
        return

    if mtype == "read_resource":
        uri = msg.get("resource")
        content = RESOURCES.get(uri)
        if content is None:
            send({"id": mid, "type": "error", "error": f"unknown resource: {uri}"})
        else:
            send({"id": mid, "type": "resource", "resource": uri, "content": content})
        return

    send({"id": mid, "type": "error", "error": f"unknown message type: {mtype}"})


def main():
    # Read NDJSON lines from stdin and handle messages.
    try:
        for raw in sys.stdin:
            raw = raw.strip()
            if not raw:
                continue
            try:
                msg = json.loads(raw)
            except Exception:
                send({"id": None, "type": "error", "error": "invalid json", "raw": raw})
                continue
            handle_message(msg)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
            # Basic typed-argument validation using annotations
