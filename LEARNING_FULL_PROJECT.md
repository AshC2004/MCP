# MCP Complete Learning Guide — Building Real LLM Tool Systems

## 📖 **A Teacher's Introduction**

Welcome. Over the next few hours, you'll learn how **Model Context Protocol (MCP)** works by building and understanding a complete working system—not just reading about it.

### **Why Build This Way?**

Most programming tutorials skip the "why." They show you code and say, "here's how to call this function." But that leaves you unable to **adapt** when your real problem is different.

In this guide, I'm teaching you like you're learning a language, not memorizing vocabulary:

- **First:** You'll understand the problem MCP solves (why it exists)
- **Second:** You'll see the core protocol in its simplest form (minimal NDJSON messages)
- **Third:** You'll extend it (add tools, error handling, authentication)
- **Fourth:** You'll integrate it into a real LLM workflow (where it matters)

By the end, you won't just be able to run these examples. You'll understand enough to:
- Debug why a tool isn't being called
- Design new tools for your use case
- Explain to colleagues how it works
- Build adapters for different transports (HTTP, gRPC, etc.)

---

## 🎯 **The Problem MCP Solves**

### **The Real-World Scenario**

Imagine you're using Claude (or ChatGPT, or any LLM). The LLM is great at reasoning, but it can't:
- Check the current time (it has a training cutoff)
- Look up a database (it has no access to your systems)
- Fetch live web data (it can't make HTTP requests)
- Run calculations on your files (it can't see your filesystem)

**So you need a way to let the LLM request actions from your code.**

### **Naive Approach (Why It Fails)**

You might think: "I'll build a REST API with endpoints like `/get-time`, `/query-database`, etc."

```
LLM → HTTP POST /get-time → My Server → Return JSON
```

**Problems:**
1. **Tight coupling:** The LLM needs to know your exact API endpoints
2. **Schema mismatch:** The LLM might call `/getTime` (camelCase) but your endpoint is `/get_time`
3. **Error handling:** What if the LLM sends malformed data? You're handling it ad-hoc
4. **Discovery:** How does the LLM know which tools exist? You'd need a `/list-tools` endpoint
5. **Context:** Each tool call is isolated; you can't maintain session state across calls

### **The MCP Solution**

MCP is a **standardized protocol** that says:
- "Here's how tools are registered"
- "Here's how tools are discovered"
- "Here's how tools are called (with arguments, error handling, validation)"
- "Here's how responses are formatted"

It's like a common language so the LLM and your server understand each other without custom glue code.

**Key insight:** MCP separates **protocol concerns** (message format, handshake) from **business logic** (your tools).

---

## 🏗️ **Architecture Overview: What You're Building**

```
┌─────────────────────────────────────────────────────┐
│ LLM (Claude, GPT, etc.)                             │
│ - Wants to call tools                               │
│ - Sends JSON messages (NDJSON)                      │
└──────────────┬──────────────────────────────────────┘
               │ NDJSON-over-stdio or HTTP
               ▼
┌─────────────────────────────────────────────────────┐
│ MCP Server (your Python code)                       │
│ - Listens for JSON messages                         │
│ - Routes to registered tools                        │
│ - Returns results                                   │
│                                                     │
│ ┌──────────────┐  ┌──────────────┐                 │
│ │ @tool        │  │ @tool        │                 │
│ │ get_time()   │  │ query_db()   │                 │
│ │              │  │              │                 │
│ └──────────────┘  └──────────────┘                 │
└─────────────────────────────────────────────────────┘
```

**Your job in each section:**
1. **Understand the protocol** — what JSON messages mean
2. **Implement the server** — register tools, handle messages
3. **Write the client** — send messages to test the server
4. **Add an HTTP adapter** — let LLMs call your server via HTTP
5. **Secure it** — add authentication

---

## 📋 **Prerequisites & Setup (15 minutes)**

### **Check Your Environment**

```bash
python3 --version          # Should be 3.8+
node --version             # Should be 16+ (for extension, optional)
git --version
```

### **Get Into the Project**

```bash
cd /Users/ashc/Code/MCP\ Learn
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt   # Just flake8
```

### **Verify the Setup**

```bash
python3 -m unittest discover -s project/tests -p "test_*.py" -v
```

**Expected output:**
```
Ran 2 tests in ...
OK
```

If you see "OK," everything is ready. If not, check:
- Is Python 3.8+ installed?
- Is the `.venv` activated?
- Does `requirements.txt` exist?

---

## **Module 1: The Protocol — Understanding NDJSON-over-stdio (1–2 hours)**

### **What Is NDJSON?**

NDJSON = "Newline-Delimited JSON." It's just:

```
{"id": 1, "type": "handshake", "version": "1.0"}
{"id": 2, "type": "discover"}
{"id": 3, "type": "call_tool", "tool": "get_time", "args": {}}
```

Each line is a complete JSON object. No arrays, no nesting of messages.

**Why NDJSON and not just streaming JSON?**

Streaming JSON is ambiguous:
```json
{"id": 1}
{"id": 2}
```

Is that one object with two fields, or two objects? NDJSON forces clarity: **one object per line, period.**

### **Why Stdio (Standard Input/Output)?**

Instead of HTTP, MCP uses **stdio** (the terminal streams your process reads/writes to). Why?

1. **No network overhead** — messages go directly from LLM to your process
2. **No port conflicts** — you don't need to pick a unique port
3. **Process management is simple** — the LLM just spawns your process and reads/writes to it
4. **Debugging is easier** — you can capture all messages in a log file
5. **Security is built-in** — if the LLM process dies, your server dies too (no orphans)

### **The Four Core Messages**

#### **1. Handshake (LLM → Server)**

The LLM introduces itself:
```json
{"id": 1, "type": "handshake", "version": "1.0"}
```

The server confirms:
```json
{"id": 1, "type": "handshake_ack", "server": "my-server", "version": "1.0"}
```

**Why?** Both sides agree on the protocol version. If incompatible, they can error early.

#### **2. Discover (LLM → Server)**

The LLM asks: "What tools do you have?"
```json
{"id": 2, "type": "discover"}
```

The server lists them:
```json
{"id": 2, "type": "discover_resp", "tools": ["get_time", "query_db"], "resources": ["info://config"]}
```

**Why?** The LLM needs to know what's available before trying to call tools.

#### **3. Call Tool (LLM → Server)**

The LLM requests an action:
```json
{"id": 3, "type": "call_tool", "tool": "get_time", "args": {}}
```

The server executes and returns:
```json
{"id": 3, "type": "result", "result": {"time": 1702502400}}
```

**Why the `id` field?** Because messages are asynchronous. If the LLM sends 10 tool calls, responses might arrive out of order. The `id` ties each response back to its request.

#### **4. Read Resource (LLM → Server)**

The LLM asks for static data:
```json
{"id": 4, "type": "read_resource", "resource": "info://about"}
```

The server returns:
```json
{"id": 4, "type": "resource", "resource": "info://about", "content": {"description": "My server"}}
```

**Why separate from tools?** Resources are read-only and don't change system state. Tools are actions.

### **Lab 1.1: See the Protocol in Action**

```bash
cd /Users/ashc/Code/MCP\ Learn

# Terminal 1: Start the server (it listens on stdin/stdout)
python3 -u project/src/server.py
```

Now send messages manually:

```bash
# Terminal 2:
# Type this and press Enter:
{"id": 1, "type": "handshake", "version": "1.0"}
# Terminal 1 will respond:
# {"id": 1, "type": "handshake_ack", "server": "mcp-starter", "version": "1.0"}

# Type this and press Enter:
{"id": 2, "type": "discover"}
# Terminal 1 will respond with available tools
```

**What you're learning:** Stdin/stdout message passing is **not** magic. It's just line-by-line JSON.

### **Lab 1.2: Run the Automated Client**

```bash
python3 project/src/client.py
```

This does the handshake, discovery, tool calls, and resource reads automatically. **Look at the output:**

```
<- sent handshake
-> {"id": 1, "type": "handshake_ack", ...}
<- sent discover
-> {"id": 2, "type": "discover_resp", "tools": ["get_time", ...]}
```

**Now open `project/src/client.py` and read it.** It's ~60 lines. You'll see:
1. How to spawn the server process
2. How to send JSON to stdin
3. How to read responses from stdout
4. How to parse and validate responses

**Key insight:** The client is just a loop: send message → read response → parse JSON.

---

## **Module 2: The Server — Building a Tool Registry (1–2 hours)**

### **Understanding the @tool Decorator**

Open `project/src/server.py`. The first pattern you'll see:

```python
TOOLS = {}

def tool(fn):
    TOOLS[fn.__name__] = fn
    return fn

@tool
def get_time() -> Dict[str, float]:
    """Return current epoch time."""
    return {"time": time.time()}
```

**What's happening?**

1. `@tool` is a decorator that registers the function in the `TOOLS` dict
2. When someone calls the tool, you look it up: `fn = TOOLS.get("get_time")`
3. You call it and return the result

**Why not just use function names as strings?** Because decorators make registration **declarative**:

```python
# Bad: hidden dependency
def discover():
    return ["get_time", "query_db"]  # Strings hardcoded!

# Good: decorator-based
@tool
def get_time():
    pass

# Now discover automatically knows what tools exist!
def discover():
    return list(TOOLS.keys())  # Always in sync!
```

### **Understanding Argument Validation**

Look at this part of `server.py`:

```python
sig = inspect.signature(fn)
bad = []
call_args = {}

for name, param in sig.parameters.items():
    ann = param.annotation
    if name in args:
        val = args[name]
        if ann is not inspect._empty and isinstance(ann, type):
            if not isinstance(val, ann):
                bad.append({"arg": name, "expected": ann.__name__, "got": type(val).__name__})
```

**What's this doing?**

The server is validating arguments **before** calling the tool. If the LLM sends:

```json
{"type": "call_tool", "tool": "insert_sample", "args": {"name": 42}}
```

But the tool signature is `insert_sample(name: str)`, the server rejects it:

```json
{"type": "error", "error": "argument validation failed", "details": {"issues": [{"arg": "name", "expected": "str", "got": "int"}]}}
```

**Why is this important?**

Without validation, tools fail mysteriously. The LLM doesn't know what went wrong. With validation, the LLM learns the correct signature and can retry.

**Advanced insight:** This validation uses **Python's type hints**. If you don't add type hints, the tool still works, but validation is skipped. Always add hints for LLM-callable tools.

### **Lab 2.1: Add a New Tool**

Open `project/src/server.py`. Add this tool:

```python
@tool
def multiply(a: int, b: int) -> Dict[str, int]:
    """Multiply two numbers."""
    return {"result": a * b}
```

**Run the client:**

```bash
python3 project/src/client.py
```

**You should see:**
```
- "multiply" is in the discover response
- The client calls it: multiply(a=5, b=3)
- It returns {"result": 15}
```

**Assignment:** Now add your own tool. Example ideas:
- `reverse_string(s: str)` — reverse a string
- `convert_temp(celsius: float) -> Dict` — convert Celsius to Fahrenheit
- `count_words(text: str) -> Dict` — count words in a string

**Check your work:**
1. Does the tool appear in `discover` output?
2. Does the client successfully call it?
3. Can you spot your tool's result in the client output?

---

## **Module 3: The HTTP Adapter — Bridging LLMs to Your Server (1–2 hours)**

### **The Problem: Stdio Isn't Enough**

The protocol we've learned is great, but there's a problem:

**LLMs (like Claude) don't natively speak stdio.** They can't execute `python3 -u project/src/server.py` and write to its stdin. They speak **HTTP**.

So we need a **bridge**: an HTTP server that:
1. Listens on `http://127.0.0.1:5000/call-tool`
2. Receives HTTP POST requests from the LLM
3. Spawns the actual MCP server and forwards the request
4. Returns the response as HTTP JSON

### **Architecture: Client → HTTP Adapter → Stdio Server**

```
┌─────────────────────────┐
│ LLM (Claude via API)    │
└────────────┬────────────┘
             │ HTTP POST
             ▼
┌──────────────────────────────────┐
│ HTTP Adapter (Flask-like)        │
│ - Listens on port 5000           │
│ - Spawns stdio server process    │
│ - Forwards messages              │
│ - Validates Bearer token         │
└────────────┬─────────────────────┘
             │ Stdin/Stdout
             ▼
┌────────────────────────────────┐
│ MCP Server (stdio)             │
│ - Handles handshake            │
│ - Runs tools                   │
│ - Sends responses              │
└────────────────────────────────┘
```

### **Understanding Authentication**

Look at `project/src/adapter.py`. The critical part:

```python
def handle_call_tool():
    auth_header = request.headers.get("Authorization", "")
    token = os.getenv("MCP_ADAPTER_TOKEN")
    
    if token and not auth_header.startswith(f"Bearer {token}"):
        return {"error": "Unauthorized"}, 401
```

**Why is this necessary?**

If your adapter is exposed to the internet, **anyone** can call it. They could:
- Drain your database
- Expose private information
- Overload your server with requests

**Bearer token** is the industry standard for API authentication:

```
Authorization: Bearer <your-secret-token>
```

The server only processes the request if the token matches.

**Lab 3.1: See the Adapter in Action**

```bash
# Terminal 1: Start the adapter
export MCP_ADAPTER_TOKEN="test-secret-123"
python3 project/src/adapter.py
```

You should see:
```
Adapter listening on http://127.0.0.1:5000/call-tool
```

**Terminal 2: Call it via HTTP**

```bash
# This should FAIL (missing token)
curl -X POST http://127.0.0.1:5000/call-tool \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_time", "args": {}}'
# Response: 401 Unauthorized

# This should SUCCEED (with correct token)
curl -X POST http://127.0.0.1:5000/call-tool \
  -H "Authorization: Bearer test-secret-123" \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_time", "args": {}}'
# Response: {"ok": true, "result": {"time": 1702502400}}
```

**What you're learning:** Authentication is not optional; it's essential for production systems.

### **Lab 3.2: Understand Bearer Tokens**

Why Bearer tokens and not username/password?

1. **Stateless:** The server doesn't need to store a password database
2. **Revocable:** You can rotate the token without changing code
3. **Scoped:** You can have different tokens for different services
4. **Auditable:** Requests are tied to a specific token

In production, you'd:
- Use environment variables (don't hardcode tokens)
- Rotate tokens regularly
- Log all token usage
- Use HTTPS (not HTTP) to prevent token sniffing

---

## **Module 4: Real-World Integration — Using Your Server with an LLM (2–3 hours)**

### **The Full Flow**

Now you'll see how a **real LLM integration** works:

```
┌──────────────────────────────────┐
│ Your Python App                  │
│ Using OpenAI Client or similar   │
└────────────┬─────────────────────┘
             │ Calls tool
             ▼
┌──────────────────────────────────┐
│ LLM API (OpenAI, Anthropic, etc.)│
│ - Gets your tools via schema     │
│ - Decides to call a tool         │
│ - Sends request to your adapter  │
└────────────┬─────────────────────┘
             │ HTTP POST /call-tool
             ▼
┌──────────────────────────────────┐
│ Your Adapter (running locally)   │
│ - Validates Bearer token         │
│ - Spawns MCP server              │
│ - Forwards to actual tool        │
└────────────┬─────────────────────┘
             │
             ▼
        Your Tool Executes
```

### **What Is a Tool Schema?**

For the LLM to know how to call your tools, it needs a **schema** in JSON format:

```json
{
  "tools": [
    {
      "name": "get_time",
      "description": "Return current epoch time.",
      "inputSchema": {
        "type": "object",
        "properties": {},
        "required": []
      }
    },
    {
      "name": "insert_sample",
      "description": "Insert a sample record.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "name": {"type": "string"}
        },
        "required": ["name"]
      }
    }
  ]
}
```

**Why?** The LLM needs to know:
- What tools exist
- What arguments each takes
- Which arguments are required
- What types they should be

### **Lab 4.1: Generate Your Tool Schema**

```bash
python3 project/src/schema_exporter.py
```

This creates `tools_schema.json`. Open it and see the schema for your tools.

**What just happened?**
1. `schema_exporter.py` imports `server.py` dynamically
2. It inspects each `@tool` function
3. It extracts the type hints and docstring
4. It generates OpenAI-compatible function schema

**Why is this important?** LLMs expect schema in a specific format. If your schema is wrong, the LLM won't call your tools correctly.

### **Lab 4.2: Understand the Integration Flow**

Let's trace what happens when Claude (or GPT) calls your tool:

**Step 1:** Your code asks Claude to use tools:
```python
# Pseudocode (like OpenAI's API)
response = llm.chat(
    messages=[...],
    tools=json.load(open("tools_schema.json")),  # Your tools!
)
```

**Step 2:** Claude analyzes the conversation and decides:
"The user asked me to get the current time. I should call `get_time`."

**Step 3:** Claude returns:
```json
{
  "type": "tool_use",
  "tool_name": "get_time",
  "tool_input": {}
}
```

**Step 4:** Your code makes an HTTP call to your adapter:
```bash
curl -X POST http://127.0.0.1:5000/call-tool \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"tool": "get_time", "args": {}}'
```

**Step 5:** The adapter spawns the server, sends the message, gets:
```json
{"result": {"time": 1702502400}}
```

**Step 6:** Your code sends the result back to Claude:
```python
response = llm.chat(
    messages=[
        ...original message...,
        {"type": "tool_use", "tool": "get_time", "result": {"time": 1702502400}}
    ]
)
```

**Step 7:** Claude continues reasoning and responds to the user:
"The current time is Friday, December 15, 2024, 2:00 PM UTC."

**Key insight:** The LLM doesn't know anything about your server implementation. It just:
1. Sees the tool schema
2. Decides to call a tool
3. Sends a request to an HTTP endpoint
4. Gets a result

This is **separation of concerns**: The LLM handles reasoning; your adapter handles tool calling.

---

## **Module 5: Testing & Debugging (1 hour)**

### **Understanding the Test Suite**

Open `project/tests/test_mcp.py`:

```python
def test_client_runs(self):
    result = subprocess.run([sys.executable, "project/src/client.py"], ...)
    self.assertEqual(result.returncode, 0)
```

This test:
1. Runs the client
2. Checks that it exits successfully (return code 0)

If the test fails, **something is broken** in your server or client.

**Why automate tests?** Because manual testing is error-prone. Every time you change code, you might break something. Tests catch these automatically.

### **Lab 5.1: Run the Tests**

```bash
python3 -m unittest discover -s project/tests -p "test_*.py" -v
```

Expected:
```
Ran 2 tests in ...
OK
```

### **Lab 5.2: Break It On Purpose**

Let's see what happens when a test fails.

Edit `project/src/server.py`. Find the `get_time` tool and change it:

```python
@tool
def get_time() -> Dict[str, float]:
    return {"wrong_key": time.time()}  # Changed!
```

Run the tests:
```bash
python3 -m unittest discover -s project/tests -p "test_*.py" -v
```

**What happens?** The test might still pass, because we're not validating the result structure. But if you run the client, you'll see the result has changed.

**This illustrates:** Tests are tools, but they need to be comprehensive. Good tests validate:
- The server starts
- The client connects
- Messages are formatted correctly
- Results have the expected structure
- Errors are handled gracefully

**Revert your change:**
```python
@tool
def get_time() -> Dict[str, float]:
    return {"time": time.time()}  # Back to normal
```

---

## **Module 6: Production Considerations (1–2 hours)**

### **Security Checklist**

Before deploying your adapter, ask:

1. **Is the token secure?**
   - ✅ Use a long, random token (32+ characters)
   - ✅ Store it in an environment variable
   - ❌ Don't hardcode it in code
   - ❌ Don't put it in git

2. **Is the adapter using HTTPS?**
   - ✅ In production, always use HTTPS
   - ✅ Use a reverse proxy (nginx) or load balancer
   - ❌ Don't run it as `http://` on the internet

3. **Are you logging requests?**
   - ✅ Log every tool call (for debugging and auditing)
   - ✅ Log failed auth attempts
   - ❌ Don't log sensitive data (passwords, API keys)

4. **Are you rate-limiting?**
   - ✅ Limit requests per token (prevents abuse)
   - ❌ Don't allow unlimited requests

5. **Are your tools safe?**
   - ✅ Validate all inputs
   - ✅ Use database transactions (rollback on error)
   - ✅ Don't run arbitrary code
   - ❌ Don't trust the LLM's intentions

### **Performance Considerations**

Currently, the adapter spawns a new server process for **each request**. This is fine for development, but in production:

**Problem:** Creating a new process is slow (~100ms per request)

**Solution:** Use a **process pool** or **persistent connection**

```python
# Don't do this for every request:
proc = subprocess.Popen([sys.executable, "server.py"])

# Do this instead:
class ProcessPool:
    def __init__(self, num_workers=4):
        self.workers = [self.spawn_server() for _ in range(num_workers)]
    
    def call_tool(self, tool, args):
        # Use an available worker
        worker = self.workers[0]
        return worker.call(tool, args)
```

**But for learning:** The current approach is fine. You're learning concepts, not building a startup yet.

### **Monitoring & Observability**

In production, you'd track:
- Request latency (how long tools take)
- Error rates (which tools fail most often)
- Token usage (which services call most)
- Tool performance (is `query_db` slow?)

This helps you:
- Optimize bottlenecks
- Detect abuse
- Plan capacity

For now, the `mcp_protocol.log` file gives you visibility into what messages are exchanged.

---

## **Module 7: Putting It Together — A Real Example (2–3 hours)**

### **Build a Database Query Tool**

You have a tool stub in the server already:

```python
@tool
def get_sample_data(limit: int = 10):
    conn = _get_db_conn()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS samples (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT)")
    cur.execute("SELECT id, name FROM samples ORDER BY id DESC LIMIT ?", (limit,))
    rows = cur.fetchall()
    conn.close()
    return {"rows": rows}
```

This tool:
1. Connects to SQLite
2. Creates a table if it doesn't exist
3. Queries the last N records
4. Returns them as JSON

**Lab 7.1: Extend It**

Add a new tool to update records:

```python
@tool
def update_sample(id: int, name: str) -> Dict:
    """Update a sample record by ID."""
    conn = _get_db_conn()
    cur = conn.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS samples (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT)")
    cur.execute("UPDATE samples SET name = ? WHERE id = ?", (name, id))
    conn.commit()
    conn.close()
    return {"ok": True, "id": id, "name": name}
```

**Test it:**
```bash
python3 project/src/client.py
```

You should see the client calling `update_sample`.

**Assignment:**
1. Add another tool: `delete_sample(id: int) -> Dict`
2. Run the client and verify it works
3. Check the database: `sqlite3 project/src/mcp_demo.db "SELECT * FROM samples;"`

### **Lab 7.2: Write a Integration Test**

Add a test in `project/tests/test_mcp.py`:

```python
def test_database_operations(self):
    """Test that database tools work end-to-end."""
    # Run client and capture output
    result = subprocess.run(
        [sys.executable, "project/src/client.py"],
        capture_output=True,
        text=True,
        cwd="/Users/ashc/Code/MCP Learn"
    )
    
    # Check that insert_sample was called
    self.assertIn("insert_sample", result.stdout)
    
    # Check that get_sample_data returned results
    self.assertIn("rows", result.stdout)
```

Run it:
```bash
python3 -m unittest project.tests.test_mcp.MCPIntegrationTests.test_database_operations -v
```

**What you're learning:** Testing is how you verify behavior. Good tests give you confidence to refactor safely.

---

## **Final Assignment: Build Your Own Tool (2–3 hours)**

### **The Challenge**

Build a tool that **combines multiple data sources**. Examples:

**Option A: Weather Tool**
```python
@tool
def get_weather(city: str) -> Dict:
    """Get weather for a city (mock data for now)."""
    # In real life, you'd call an API
    weather_data = {
        "New York": {"temp": 45, "condition": "cloudy"},
        "London": {"temp": 50, "condition": "rainy"},
    }
    return weather_data.get(city, {"error": "City not found"})
```

**Option B: File Search Tool**
```python
@tool
def search_files(pattern: str, path: str = "/tmp") -> Dict:
    """Search for files matching a pattern."""
    import glob
    matches = glob.glob(f"{path}/**/{pattern}", recursive=True)
    return {"matches": matches, "count": len(matches)}
```

**Option C: Calculation Tool**
```python
@tool
def analyze_numbers(numbers: list) -> Dict:
    """Analyze a list of numbers."""
    return {
        "mean": sum(numbers) / len(numbers),
        "max": max(numbers),
        "min": min(numbers),
        "count": len(numbers),
    }
```

### **Your Task**

1. **Choose or design a tool** — something useful in your domain
2. **Implement it** in `project/src/server.py`
3. **Test it manually** — run the client and verify the output
4. **Write a unit test** — in `project/tests/test_mcp.py`
5. **Document it** — add a docstring explaining what it does and why
6. **Deploy it** — run the adapter and call it via HTTP
7. **Explain it** — in 2–3 sentences, explain what your tool does and why you built it

### **Success Criteria**

- ✅ Your tool appears in the discover response
- ✅ The client successfully calls it
- ✅ The unit test passes
- ✅ You can call it via HTTP adapter
- ✅ It handles errors gracefully (missing inputs, etc.)

---

## **What You've Learned**

By now, you should understand:

1. **Why MCP exists** — to standardize how LLMs call tools
2. **How the protocol works** — NDJSON messages, handshake, discovery, tool calls
3. **How to implement a server** — tool registry, argument validation, error handling
4. **How to bridge to HTTP** — adapter, authentication, token security
5. **How to integrate with LLMs** — schema export, real-world flow
6. **How to test and deploy** — unit tests, security, performance
7. **How to extend it** — adding new tools, custom logic, production hardening

**Most importantly:** You're not just a user of MCP anymore. You could:
- Debug why a tool isn't being called
- Design new tools for your use case
- Explain to colleagues how it works
- Build adapters for different transports (HTTP, gRPC, etc.)

---

## **Next Steps**

1. **Go deeper:** Read the [Anthropic MCP spec](https://modelcontextprotocol.io/)
2. **Build more tools:** Integrate with real APIs (weather, databases, email, etc.)
3. **Deploy it:** Run your adapter on a server and use it with Claude
4. **Share it:** Publish your tool as an MCP package
5. **Contribute:** Improve the codebase or help others learn

---

## **Questions to Reflect On**

As you work through the modules, ask yourself:

- Why does the protocol use `id` fields instead of just request-response pairs?
- What could go wrong if validation wasn't enforced?
- How would you add a timeout to tool calls?
- Why not just use REST endpoints instead of NDJSON?
- How would you rate-limit requests by token?
- What happens if a tool takes 30 seconds? How should the adapter respond?

**These questions** have real answers in production systems. Exploring them deepens your understanding.

---

## **Troubleshooting**

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError: No module named 'project'` | Run tests from `/Users/ashc/Code/MCP Learn`, not a subdirectory |
| `Connection refused` when calling adapter | Make sure adapter is running (`python3 project/src/adapter.py`) |
| Server doesn't start | Check Python version (`python3 --version`) and dependencies (`pip list`) |
| Tool not appearing in discover | Make sure you used the `@tool` decorator |
| Bearer token rejected | Check environment variable: `echo $MCP_ADAPTER_TOKEN` |
| Database locked | Another process is using SQLite. Restart server. |

---

**Now go build something cool.** 🚀
