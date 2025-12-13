#!/usr/bin/env python3
"""Minimal MCP adapter: exposes a simple HTTP endpoint to call MCP tools.

Usage: python3 adapter.py

The adapter starts your `server.py` as a child process, sends a handshake, and
forwards POST /call-tool JSON bodies to the MCP server.
"""
import http.server
import socketserver
import json
import subprocess
import sys
import os
import threading
from urllib.parse import urlparse

#!/usr/bin/env python3
"""Minimal MCP adapter: exposes a simple HTTP endpoint to call MCP tools.

Usage: python3 project/src/adapter.py

The adapter starts the local `server.py` as a child process, sends a
handshake, and forwards POST /call-tool JSON bodies to the MCP server.
"""

from pathlib import Path
import http.server
import socketserver
import json
import subprocess
import sys
import threading
from urllib.parse import urlparse


HERE = Path(__file__).parent
PORT = 8000
SERVER_PY = str(HERE.joinpath("server.py"))


class MCPAdapter:
    def __init__(self):
        self.proc = subprocess.Popen([sys.executable, SERVER_PY], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.lock = threading.Lock()
        self.next_id = 2
        # handshake
        self._writeln({"id": 1, "type": "handshake", "client": "adapter"})
        try:
            _ = self.proc.stdout.readline()
        except Exception:
            pass

    def _writeln(self, obj):
        s = json.dumps(obj) + "\n"
        self.proc.stdin.write(s)
        self.proc.stdin.flush()

    def call_tool(self, tool, args):
        with self.lock:
            mid = self.next_id
            self.next_id += 1
            msg = {"id": mid, "type": "call_tool", "tool": tool, "args": args}
            self._writeln(msg)
            while True:
                line = self.proc.stdout.readline()
                if not line:
                    raise RuntimeError("MCP server closed")
                try:
                    obj = json.loads(line)
                except Exception:
                    continue
                if obj.get("id") == mid:
                    return obj


class Handler(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/call-tool":
            self.send_response(404)
            self.end_headers()
            return
        # Authorization: if MCP_ADAPTER_TOKEN is set, require Bearer token
        expected = os.environ.get("MCP_ADAPTER_TOKEN")
        if expected:
            auth = self.headers.get("Authorization")
            if not auth or not auth.startswith("Bearer ") or auth.split()[1] != expected:
                self.send_response(401)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"error": "unauthorized"}).encode("utf-8"))
                return
        length = int(self.headers.get("content-length", 0))
        body = self.rfile.read(length).decode("utf-8")
        try:
            data = json.loads(body)
            tool = data.get("tool")
            args = data.get("args", {})
        except Exception as e:
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": "invalid json", "details": str(e)}).encode())
            return

        try:
            resp = self.server.adapter.call_tool(tool, args)
            out = json.dumps(resp)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(out)))
            self.end_headers()
            self.wfile.write(out.encode("utf-8"))
        except Exception as e:
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(e)}).encode("utf-8"))

    def log_message(self, format, *args):
        return


def run():
    adapter = MCPAdapter()
    with socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Handler) as httpd:
        httpd.adapter = adapter
        print(f"Adapter listening on http://127.0.0.1:{PORT}/call-tool")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            try:
                adapter.proc.terminate()
            except Exception:
                pass


if __name__ == "__main__":
    run()
