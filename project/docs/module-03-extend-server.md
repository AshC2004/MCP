# Module 03 — Extend the stdio Server

Task
- Add a new tool to `project/src/server.py` using the `@tool` decorator.

Example

```python
@tool
def echo(msg: str):
    return {"echoed": msg}
```

Then restart the server and run `project/src/client.py` to exercise the new tool.

Exercises
- Exercise 1: Add `@tool def multiply(a: int, b: int) -> int` that returns product.
- Exercise 2: Add annotation checks and make a call with a string to observe validation error.

Checkpoint
- `client.py` or a quick curl to `adapter.py` should show the `result` for `multiply`.
