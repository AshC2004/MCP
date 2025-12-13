MCP Adapter VS Code Extension (stub)

This is a minimal VS Code extension stub demonstrating how an editor command could POST to the local adapter at `http://127.0.0.1:8000/call-tool`.

To run locally for development:

1. Open this folder in VS Code.
2. Press F5 to launch an Extension Development Host.
3. Run the command `MCP: Call Tool` from the command palette.

Note: This is a stub for learning and demonstration only.
# MCP Adapter VS Code Extension (scaffold)

This is a minimal scaffold for a VS Code extension that calls the local MCP adapter at `http://127.0.0.1:8000/call-tool`.

To run locally:

```bash
cd vscode-extension
npm install
npm run build
code --extensionDevelopmentPath=$(pwd)
```

Then run the `MCP: Call Tool` command and enter a tool name and args.
