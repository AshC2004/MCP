LEARNING GUIDE: Full Curriculum for the MCP VS Code Extension
=============================================================

Goal
----
Step-by-step curriculum to teach how the MCP VS Code extension was built, packaged, CI’d, secured, and extended. Each module includes objectives, a hands-on lab, commands, checkpoints, and assessment tasks.

Prerequisites (2–8 hours)
- Familiarity with the command line (macOS zsh).
- Basic JavaScript/Node.js and Python knowledge.
- VS Code with `code` CLI installed.

How to use this curriculum
- Follow modules sequentially. Each module has a short lab and a checkpoint. Instructors can convert each module into a 60–120 minute workshop.

Module 0 — Setup & validation (30–60m)
- Objectives: validate dev environment and repo state.
- Lab:
	- Open workspace: `cd "/Users/ashc/Code/MCP Learn"`.
	- Run Python tests: `python3 -m unittest test_mcp.py`.
	- Confirm VSIX exists: `cd vscode-extension && ls -la *.vsix`.
- Checkpoint: tests pass and `.vsix` is present.

Module 1 — Extension manifest & activation (45–90m)
- Objectives: understand `package.json` fields used by VS Code.
- Lab:
	- Inspect `vscode-extension/package.json` and explain: `activationEvents`, `contributes`, `main`, `engines`, `publisher`.
	- Edit the command title and test activation via Extension Development Host: `./run_extension.sh`.
- Checkpoint: modified command appears and activates in the dev host.

Module 2 — Webview fundamentals (1–2h)
- Objectives: build an interactive Webview and message safely.
- Lab:
	- Read `webview/index.html` and `extension.js`.
	- Add a spinner and improved error handling in the webview.
	- Send a test message and log it in the extension host output.
- Commands: launch dev host: `./run_extension.sh` → F1 → `MCP: Call Tool`.
- Checkpoint: webview sends/receives messages; UI updates on response.

Module 3 — Adapter integration & secure HTTP calls (1–3h)
- Objectives: connect Webview → extension → MCP adapter; add simple auth.
- Lab:
	- Start the adapter: `python3 adapter.py` (or the adapter helper script).
	- Use Webview to call `get_time` and `get_sample_data`.
	- Add token header: modify `extension.js` to read token from workspace settings and include `Authorization: Bearer <TOKEN>`.
- Checkpoint: adapter returns JSON and token-auth path is exercised.

Module 4 — Packaging & local install (1h)
- Objectives: create a `.vsix`, understand `vsce` packaging options.
- Lab:
	- Ensure `package.json` is valid (single JSON object, `license`, `repository`).
	- Package: `npx --yes @vscode/vsce package`.
	- Install VSIX in VS Code: Extensions → ... → Install from VSIX.
- Checkpoint: extension installs and runs in standard VS Code.

Module 5 — CI: GitHub Actions packaging (1–2h)
- Objectives: automate packaging and artifact upload.
- Lab:
	- Inspect `.github/workflows/package-extension.yml`.
	- Push branch to GitHub and verify Actions creates `.vsix` artifact.
	- Optional: add linter/test steps.
- Checkpoint: workflow completes and artifact is uploaded.

Module 6 — Security, signals, and observability (1–3h)
- Objectives: secure adapter, add logging and protocol tracing.
- Lab:
	- Add token validation to `adapter.py` and validate in `extension.js`.
	- Ensure `mcp_protocol.log` is produced by server runs and used for debugging.
	- Add telemetry hooks (simple metrics endpoint) in adapter for call counts.
- Checkpoint: token-required adapter refuses unauthorized calls and logs trace lines.

Module 7 — Advanced topics (2–6h)
- Objectives: TypeScript migration, bundling, and TCP bridging.
- Labs:
	- Migrate `extension.js` → `extension.ts` with `tsconfig.json` and `npm run build`.
	- Implement a small helper (Node or Python) that bridges NDJSON TCP ↔ HTTP so the extension can call the async TCP server.
- Checkpoint: extension built with TypeScript and can call TCP-backed adapter via helper.

Capstone Project (4–8h)
- Build a polished feature: the Webview lists tools (via `discover`), allows composing args, calls tools, and saves call history to `mcp-calls.log` in the workspace. Package the extension and demonstrate CI artifact creation.

Assessment rubric (brief)
- Functionality (50%): extension can discover and call tools; responses displayed and logged.
- Packaging (20%): `.vsix` is produced and installs.
- Security (15%): adapter requires token; extension stores token securely.
- Code quality & tests (15%): basic tests exist; code is linted.

Instructor notes & exercise variants
- Add small checkpoints for TDD: write a mock adapter server before implementing extension calls.
- For pair-programming: split tasks — one developer builds adapter auth, the other updates the extension to use it.

Quick reference commands (copyable)
```bash
# run adapter
cd "/Users/ashc/Code/MCP Learn"
python3 adapter.py &

# run extension dev host
cd vscode-extension
./run_extension.sh

# package extension locally
npx --yes @vscode/vsce package

# run CI packaging locally (emulate)
npm ci
npx --yes @vscode/vsce package
```

Next steps I can implement for you
- (1) Create `vscode-extension/lessons/` with one markdown file per module and starter code.
- (2) Add unit/integration tests and a linter run in the GitHub Actions workflow.
- (3) Provide instructor slide outlines and exercise solutions.

If you want me to proceed, pick one or more next steps and I'll continue (I'll update the todo list before making changes).

