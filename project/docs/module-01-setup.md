# Module 01 — Environment Setup

Goals
- Prepare your machine and verify Python + Node are available.

Commands
```bash
python3 --version
node --version
npm --version
```

Run the project's tests (they live under `project/tests`):

```bash
cd "/Users/ashc/Code/MCP Learn"
python3 -m unittest discover -s project/tests -p "test_*.py" -v
```

Checkpoint: tests execute locally.

Exercises
- Exercise 1: Install Python 3.10 (or ensure 3.8+) and run the tests.
- Exercise 2: Install `flake8` locally and run `flake8 project/src`.

Suggested solutions
- Run `python3 -m pip install --upgrade pip && pip install flake8` and then `flake8 project/src`.
