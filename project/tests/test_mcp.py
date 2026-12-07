import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from project.src import server as server_module


class MCPIntegrationTests(unittest.TestCase):
    def test_client_runs(self):
        here = Path(__file__).parent.parent.joinpath("src")
        with tempfile.TemporaryDirectory() as tmpdir:
            env = os.environ.copy()
            env.setdefault("MCP_DB_PATH", str(Path(tmpdir) / "mcp_demo.db"))
            env.setdefault("MCP_LOG_PATH", str(Path(tmpdir) / "mcp_protocol.log"))
            proc = subprocess.run(
                [sys.executable, "client.py"],
                cwd=str(here),
                env=env,
                capture_output=True,
                text=True,
                timeout=10,
            )
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout
        self.assertTrue("handshake_ack" in out or "handshake_response" in out)
        self.assertTrue("discover_resp" in out or "discover" in out)
        self.assertIn("result", out)

    def test_db_helper_not_exposed_as_tool(self):
        self.assertNotIn("_get_db_conn", server_module.TOOLS)


if __name__ == "__main__":
    unittest.main()
