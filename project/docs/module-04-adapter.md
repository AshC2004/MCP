# Module 04 — Adapter & LLM Integration

Run the HTTP adapter that bridges LLM calls to `call_tool` messages:

```bash
python3 project/src/adapter.py &

# call with curl
curl -sS -X POST http://127.0.0.1:8000/call-tool \
  -H 'Content-Type: application/json' \
  -d '{"tool":"get_time","args":{}}' | jq
```

Export tool schemas for LLM function-calling:

```bash
python3 project/src/schema_exporter.py
```
Exercises
- Exercise 1: Call the adapter with `curl` for `get_sample_data` after inserting a sample.
- Exercise 2: Modify `project/src/adapter.py` to require `Authorization: Bearer <TOKEN>` and return 401 when missing.

Hints
- Use `curl -H "Authorization: Bearer secret"` to test your header logic.
