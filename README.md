# MCP Learning Starter - Complete Guide

A **hands-on, production-ready MCP (Model Context Protocol) learning repository** that teaches you how to:
- Build an MCP server from scratch (NDJSON-over-stdio + async TCP options)
- Create an HTTP adapter to bridge LLMs (like Claude via Copilot) to MCP tools
- Add schema exporters for function-calling integrations
- Develop a VS Code extension to interact with MCP
- Write tests and structure projects professionally

## 🚀 Quick Start

### 1. **Set Up Your Environment**

```bash
cd /Users/ashc/Code/MCP\ Learn
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. **Run the Canonical MCP Server**

```bash
cd project
python -u src/server.py
```

In another terminal, start the client:

```bash
cd project
python src/client.py
```

### 3. **Start the HTTP Adapter**

```bash
export MCP_ADAPTER_TOKEN="your-secret-token"  # optional
python project/src/adapter.py
```

Call the adapter from any HTTP client:

```bash
curl -X POST http://127.0.0.1:5000/call-tool \
  -H "Authorization: Bearer your-secret-token" \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_time", "args": {}}'
```

### 4. **Run Tests**

```bash
make test
```

Or manually:

```bash
python -m unittest discover -s project/tests -p "test_*.py" -v
```

### 5. **Run Linting**

```bash
make lint
```

---

## 📁 **Repository Structure**

```
MCP Learn/
├── project/                    # ⭐ Canonical learning code
│   ├── src/
│   │   ├── server.py          # NDJSON-over-stdio MCP server
│   │   ├── adapter.py         # HTTP adapter (spawns stdio server)
│   │   ├── async_server.py    # Asyncio TCP alternative
│   │   ├── client.py          # Demo client
│   │   └── schema_exporter.py # Export tools schema for LLMs
│   ├── tests/
│   │   ├── test_mcp.py        # Integration tests
│   │   └── test_adapter_auth.py # Auth validation tests
│   └── docs/
│       ├── ARCHITECTURE.md
│       ├── PROTOCOL.md
│       └── ...
│
├── tools/
│   └── vscode-extension/       # VS Code extension for MCP
│       ├── extension.js
│       ├── package.json
│       ├── src/
│       ├── webview/
│       └── ...
│
├── legacy/
│   ├── .old-root/             # Old root-level files (archived)
│   └── old-tests/             # Old test files (archived)
│
├── integrations/              # Integration examples
├── scripts/                   # Utility scripts
│
├── Makefile                   # Build & test tasks
├── requirements.txt           # Python dependencies
├── .gitignore
├── .github/
│   └── workflows/
│       └── python-ci.yml      # CI/CD pipeline
│
├── CODE_EXPLAINED.md          # Deep-dive documentation
├── LEARNING.md                # Step-by-step lessons
├── SECURITY_CHECKLIST.md      # Security best practices
└── CONNECT_MCP_TO_COPILOT.md  # LLM integration guide
```

---

## 📚 **Learning Path**

### **Phase 1: Foundation (Start Here)**
1. Run the canonical server and client
2. Study [project/src/server.py](./project/src/server.py) — Protocol implementation
3. Understand the tool registry and message handling

### **Phase 2: Advanced**
1. Read [CODE_EXPLAINED.md](./CODE_EXPLAINED.md) — Detailed code walkthroughs
2. Explore [project/src/adapter.py](./project/src/adapter.py) — HTTP adapter & auth
3. Study [project/src/async_server.py](./project/src/async_server.py) — Async alternative
4. Review [project/tests/](./project/tests/) — Test patterns

### **Phase 3: Integration**
1. Read [CONNECT_MCP_TO_COPILOT.md](./CONNECT_MCP_TO_COPILOT.md)
2. Export tool schemas using `schema_exporter.py`
3. Integrate with LLMs via the HTTP adapter
4. Set up Bearer token authentication

### **Phase 4: Extension & Deployment**
1. Explore [tools/vscode-extension/](./tools/vscode-extension/) — VS Code integration
2. Review [SECURITY_CHECKLIST.md](./SECURITY_CHECKLIST.md) — Production hardening
3. Extend the server with your own tools
4. Deploy the adapter in your environment

---

## 🛠️ **Available Commands**

```bash
# Build / Run
make test          # Run all tests
make lint          # Check code style (flake8)
make package-extension  # Package the VS Code extension

# Manual runs
python -u project/src/server.py          # Start stdio server
python project/src/client.py             # Run demo client
python project/src/adapter.py            # Start HTTP adapter
python project/src/schema_exporter.py    # Export tool schemas
python -m pytest project/tests/ -v       # Run tests with pytest
```

---

## 🔐 **Key Features**

✅ **Canonical Design**  
- Stdlib-first Python (no external dependencies for core server)
- NDJSON-over-stdio transport (MCP spec compliant)
- Async TCP alternative for high-performance scenarios

✅ **HTTP Adapter**  
- Bridge LLMs → MCP via simple REST API
- Bearer token authentication
- Subprocess management with proper cleanup

✅ **Educational**  
- Well-commented source code
- Per-module lesson docs in `project/docs/`
- Integration test examples
- CI/CD workflow (.github/workflows/)

✅ **Production-Ready**  
- Type hints and argument validation
- Error handling and logging
- Security checklist included
- Git workflow (branch + PR ready)

---

## 🎯 **Use Cases**

### **1. Learn MCP Internals**
```bash
# Start the server, send raw NDJSON messages
python -u project/src/server.py < /dev/stdin
# Manually craft JSON messages to understand the protocol
```

### **2. Integrate with Claude (via HTTP Adapter)**
```bash
# Start the adapter with auth
export MCP_ADAPTER_TOKEN="my-secret"
python project/src/adapter.py

# Use with OpenAI client or similar (POST to /call-tool)
```

### **3. Extend with Custom Tools**
Edit `project/src/server.py` and add tools using the `@tool` decorator:
```python
@tool
def my_custom_tool(arg1: str, arg2: int = 42):
    """A tool that does something useful."""
    return {"result": f"Processed {arg1} with {arg2}"}
```

### **4. Develop a VS Code Extension**
See [tools/vscode-extension/README.md](./tools/vscode-extension/README.md) for extension development.

---

## 🧪 **Testing**

All tests run in the CI pipeline and locally:

```bash
# Run all tests
python -m unittest discover -s project/tests -p "test_*.py" -v

# Run specific test file
python -m unittest project.tests.test_adapter_auth -v

# Run with coverage
python -m pytest project/tests/ --cov=project/src
```

**Test files:**
- `project/tests/test_mcp.py` — Integration test (server + client handshake)
- `project/tests/test_adapter_auth.py` — Bearer token auth validation

---

## 📖 **Documentation**

| File | Purpose |
|------|---------|
| [LEARNING.md](./LEARNING.md) | Overview & learning progression |
| [CODE_EXPLAINED.md](./CODE_EXPLAINED.md) | Deep-dive code walkthroughs |
| [CONNECT_MCP_TO_COPILOT.md](./CONNECT_MCP_TO_COPILOT.md) | LLM + adapter integration |
| [SECURITY_CHECKLIST.md](./SECURITY_CHECKLIST.md) | Production hardening |
| [project/docs/](./project/docs/) | Per-module lessons |

---

## 🔄 **Workflow**

1. **Code changes** → tests pass locally
2. **Push to feature branch** → CI runs (tests + lint)
3. **Create PR** → review & merge
4. **Deploy adapter** → integrate with LLMs

---

## 📋 **Requirements**

- Python 3.7+
- sqlite3 (included in Python)
- VS Code (optional, for extension)
- Node.js 14+ (only for extension packaging)

**Installed via `requirements.txt`:**
- `flake8` (linting)

---

## 🎓 **Next Steps**

→ **Start by running tests:** `make test`  
→ **Then run the server:** `python -u project/src/server.py`  
→ **Then run the client:** `python project/src/client.py`  
→ **Explore the code:** See [project/src/](./project/src/) and [project/docs/](./project/docs/)  
→ **Integrate with LLMs:** Use the HTTP adapter (see CONNECT_MCP_TO_COPILOT.md)  

---

**Happy learning! 🚀**
