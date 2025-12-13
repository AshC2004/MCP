# Module 08 — Packaging & CI

Local packaging of the VS Code extension:

```bash
cd vscode-extension
npx --yes @vscode/vsce package
ls -la *.vsix
```

CI: this repository now includes a GitHub Actions workflow at `.github/workflows/python-ci.yml` which runs unit tests from `project/tests` and runs `flake8` on `project/src`.

Exercises
- Exercise 1: Trigger the workflow by pushing a branch and observe the Actions run; inspect logs for the extension packaging step.
- Exercise 2: Adjust the workflow to run on a schedule (cron) for nightly checks.
