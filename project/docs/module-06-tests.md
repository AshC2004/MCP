# Module 06 — Tests & Quality

Run the test suite focused on `project/tests`:

```bash
python3 -m unittest discover -s project/tests -p "test_*.py" -v
```

Add tests to `project/tests/` for more coverage (adapter, async server, etc.).

Exercises
- Exercise 1: Add a test that starts `project/src/adapter.py` in a subprocess and calls `/call-tool` for `get_time`.
- Exercise 2: Add a test that validates argument validation errors are returned when calling a tool with wrong types.

Tip
- Use `subprocess.Popen` with `cwd=str(Path(__file__).parent.parent.joinpath('src'))`.
