# Module 05 — Async TCP Server

Start the async TCP NDJSON server:

```bash
python3 project/src/async_server.py
```

Connect with a TCP client that sends newline-delimited JSON objects.

Exercises
- Exercise 1: Write a small Python script that connects to 127.0.0.1:9000, sends a `handshake` and `discover`, and prints responses.
- Exercise 2: Benchmark a simple call_tool call 100 times and measure average latency.

Tips
- Use `asyncio.open_connection` for the client script; remember to send `\n` terminated JSON lines.
