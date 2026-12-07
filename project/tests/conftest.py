import sys
from pathlib import Path

ROOT = str(Path(__file__).resolve().parents[2])
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import pytest


@pytest.fixture(autouse=True)
def _isolated_mcp_paths(tmp_path, monkeypatch):
    """Ensure tests write SQLite DB and protocol log into tmp_path, never project/src/."""
    monkeypatch.setenv("MCP_DB_PATH", str(tmp_path / "mcp_demo.db"))
    monkeypatch.setenv("MCP_LOG_PATH", str(tmp_path / "mcp_protocol.log"))
