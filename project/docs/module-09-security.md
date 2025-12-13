# Module 09 — Security & Production Readiness

Suggestions
- Add `Authorization: Bearer <TOKEN>` checks in `project/src/adapter.py`.
- Keep secrets out of the repo — use environment variables or a secrets manager.
- Add tests that validate unauthorized calls are rejected.

Exercises
- Exercise 1: Implement header-based auth in `project/src/adapter.py` and add a test under `project/tests` to exercise auth rejection.
- Exercise 2: Update `LEARNING_FULL_PROJECT.md` with an example `.env` usage and instructions to never commit `.env`.

Security checklist (starter)
- Do not log secrets to disk.
- Use short-lived tokens when possible.
- Add monitoring for repeated failed auth attempts.
