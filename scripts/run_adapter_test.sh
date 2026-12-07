#!/usr/bin/env bash
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
cd "$HERE"

export MCP_ADAPTER_TOKEN="${MCP_ADAPTER_TOKEN:-test-token}"
# Start adapter in background
python3 project/src/adapter.py &
PID=$!
sleep 0.6

echo "Adapter PID: $PID"
curl -sS -X POST http://127.0.0.1:8000/call-tool \
  -H "Authorization: Bearer $MCP_ADAPTER_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"tool":"get_sample_data","args":{"limit":1}}'
# Cleanup
kill $PID || true
