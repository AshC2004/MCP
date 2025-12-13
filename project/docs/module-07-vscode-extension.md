# Module 07 — VS Code Extension (optional)

Open `vscode-extension/` and run the helper script to start the Extension Development Host:

```bash
cd vscode-extension
./run_extension.sh
```

Use the Webview UI to call tools via the adapter.

Exercises
- Exercise 1: Modify the Webview to include an Authorization input and send the header to the adapter.
- Exercise 2: Add a small test harness that calls the extension's HTTP endpoint (adapter) directly using `node-fetch`.
