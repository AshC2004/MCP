#!/usr/bin/env python3
"""Minimal client that spawns the local MCP-like server and exercises it.

Sends a handshake, discovers capabilities, calls `get_time`, and reads `info://about`.
"""
#!/usr/bin/env python3
"""Minimal client that spawns the local MCP-like server and exercises it.

Sends a handshake, discovers capabilities, calls `get_time`, and reads `info://about`.
"""
import sys
import json
import subprocess
import time
import os


def send(proc, obj):
    proc.stdin.write(json.dumps(obj) + "\n")
    proc.stdin.flush()


def recv_line(proc, timeout=2.0):
    # Read a single line response; blocking read with timeout
    start = time.time()
    while True:
        line = proc.stdout.readline()
        if line:
            return line.strip()
        if time.time() - start > timeout:
            return None


def main():
    server_path = os.path.join(os.path.dirname(__file__), "server.py")
    proc = subprocess.Popen(
        [sys.executable, server_path],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        cwd=os.path.dirname(__file__),
    )

    # 1) Handshake
    send(proc, {"id": 1, "type": "handshake", "client": "mcp-client-demo"})
    print("<- sent handshake")
    line = recv_line(proc)
    print("->", line)

    # 2) Discover
    send(proc, {"id": 2, "type": "discover"})
    line = recv_line(proc)
    print("->", line)

    # 3) Call tool get_time
    send(proc, {"id": 3, "type": "call_tool", "tool": "get_time", "args": {}})
    line = recv_line(proc)
    print("->", line)

    # 4) Read resource
    send(proc, {"id": 4, "type": "read_resource", "resource": "info://about"})
    line = recv_line(proc)
    print("->", line)

    # 5) Insert sample row
    send(proc, {"id": 5, "type": "call_tool", "tool": "insert_sample", "args": {"name": "from-client"}})
    line = recv_line(proc)
    print("->", line)

    # 6) Get sample rows
    send(proc, {"id": 6, "type": "call_tool", "tool": "get_sample_data", "args": {"limit": 5}})
    line = recv_line(proc)
    print("->", line)

    try:
        proc.stdin.close()
    except Exception:
        pass
    proc.terminate()


if __name__ == "__main__":
    main()
