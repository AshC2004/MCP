import os
import json
import tempfile
import time
import threading
import socketserver
import urllib.request
import unittest
from pathlib import Path

from project.src import adapter as adapter_module


def start_test_server(token_value=None, port=0, tmpdir=None):
    if token_value is not None:
        os.environ["MCP_ADAPTER_TOKEN"] = token_value
    else:
        os.environ.pop("MCP_ADAPTER_TOKEN", None)

    if tmpdir is not None:
        os.environ["MCP_DB_PATH"] = str(Path(tmpdir) / "mcp_demo.db")
        os.environ["MCP_LOG_PATH"] = str(Path(tmpdir) / "mcp_protocol.log")

    adapter = adapter_module.MCPAdapter()
    server = socketserver.ThreadingTCPServer(("127.0.0.1", port), adapter_module.Handler)
    server.adapter = adapter

    th = threading.Thread(target=server.serve_forever, daemon=True)
    th.start()
    # give it a moment
    time.sleep(0.15)
    return server, adapter


def do_post(data, port, headers=None):
    url = f"http://127.0.0.1:{port}/call-tool"
    b = json.dumps(data).encode("utf-8")
    req = urllib.request.Request(url, data=b, method="POST")
    req.add_header("Content-Type", "application/json")
    if headers:
        for k, v in headers.items():
            req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            return resp.getcode(), resp.read().decode("utf-8")
    except urllib.error.HTTPError as he:
        try:
            body = he.read().decode("utf-8")
        except Exception:
            body = ""
        finally:
            he.close()
        return he.code, body


class AdapterAuthTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self._tmp.cleanup()

    def test_adapter_requires_token_and_accepts_valid_token(self):
        server, adapter = start_test_server(token_value="test-secret", port=0, tmpdir=self._tmp.name)
        port = server.server_address[1]
        try:
            # without Authorization header -> 401
            code, body = do_post({"tool": "get_time"}, port)
            self.assertEqual(code, 401, f"expected 401, got {code} {body}")

            # with wrong token -> 401
            code, body = do_post({"tool": "get_time"}, port, headers={"Authorization": "Bearer wrong"})
            self.assertEqual(code, 401, f"expected 401 for wrong token, got {code} {body}")

            # with correct token -> 200 and valid json
            code, body = do_post({"tool": "get_time"}, port, headers={"Authorization": "Bearer test-secret"})
            self.assertEqual(code, 200, f"expected 200 for correct token, got {code} {body}")
            obj = json.loads(body)
            self.assertIn(obj.get("type"), ("result", "error"), f"unexpected response shape: {obj}")
        finally:
            try:
                server.shutdown()
                server.server_close()
            except Exception:
                pass
            try:
                adapter.proc.terminate()
                try:
                    adapter.proc.wait(timeout=1)
                except Exception:
                    pass
                for fd in ("stdin", "stdout", "stderr"):
                    f = getattr(adapter.proc, fd, None)
                    try:
                        if f:
                            f.close()
                    except Exception:
                        pass
            except Exception:
                pass

    def test_adapter_rejects_when_token_env_missing(self):
        server, adapter = start_test_server(token_value=None, port=0, tmpdir=self._tmp.name)
        port = server.server_address[1]
        try:
            code, body = do_post({"tool": "get_time"}, port, headers={"Authorization": "Bearer any"})
            self.assertEqual(code, 401, f"expected 401 when token unset, got {code} {body}")
        finally:
            try:
                server.shutdown()
                server.server_close()
            except Exception:
                pass
            try:
                adapter.proc.terminate()
                adapter.proc.wait(timeout=1)
                for fd in ("stdin", "stdout", "stderr"):
                    f = getattr(adapter.proc, fd, None)
                    if f:
                        f.close()
            except Exception:
                pass
