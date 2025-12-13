import subprocess
import sys
import unittest
from pathlib import Path


class MCPIntegrationTests(unittest.TestCase):
    def test_client_runs(self):
        here = Path(__file__).parent.parent.joinpath("src")
        proc = subprocess.run([sys.executable, "client.py"], cwd=str(here), capture_output=True, text=True, timeout=10)
        self.assertEqual(proc.returncode, 0)
        out = proc.stdout
        self.assertTrue("handshake_ack" in out or "handshake_response" in out)
        self.assertTrue("discover_resp" in out or "discover" in out)
        self.assertIn("result", out)


if __name__ == "__main__":
    unittest.main()
