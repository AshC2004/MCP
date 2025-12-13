# Connecting an MCP Server to Copilot / LLMs — Beginner Guide

This guide explains, step-by-step and in plain language, how to connect a Model Context Protocol (MCP) server to Copilot-style LLMs using a function-call adapter. It includes example code, how to test locally (no dependencies), debugging tips, and security notes. Follow each numbered step and run the example commands exactly as shown.

Contents
- Overview and goal
- Conceptual flow (what talks to what)
- Approach choices and recommendation
- Step-by-step: schema export, adapter, LLM invocation
- Full example code (adapter + schema exporter)
- How to test locally (no cloud, no auth)
- Debugging checklist
- Security & production notes
- Next steps and learning path

---

Overview and goal
- Goal: let an LLM (Copilot / ChatGPT with function calls / Claude) call your MCP tools so the model can perform actions using your server's capabilities.
- End result: the LLM issues a function call (e.g., `get_weather(city)`), the adapter translates that into an MCP `call_tool`, the server runs the tool and returns the result to the LLM.

Conceptual flow

Client (LLM UI / API)  <-->  Adapter (HTTP)  <-->  MCP Server (stdio / HTTP)

- LLM client: can be ChatGPT with function-call support or any agent that supports calling HTTP endpoints or function specs.
- Adapter: a small HTTP server that translates function calls into MCP messages (and vice versa). The adapter can run locally or in the cloud.
- MCP Server: your existing `server.py` that exposes `TOOLS` and `RESOURCES`.

Approach choices
- Option A (recommended): Adapter that exposes MCP tools as LLM function calls (works with OpenAI/ChatGPT/Claude function-calling). Easy and portable.
- Option B: VS Code extension bridging Copilot chat and MCP (best UX inside VS Code but heavier to build).
- Option C: Host a plugin (OpenAI/ChatGPT plugin style) — good for hosted experiences but involves platform registration.

This guide implements Option A (adapter + schema exporter) with clear beginner-friendly steps.

Step-by-step (high level)
1. Export tool metadata from your MCP server (names, parameter types, docstrings) as a function spec JSON.
2. Build a small HTTP adapter that:
   - Receives function calls (HTTP POST) from an LLM or client,
   - Sends MCP `call_tool` messages to your server (via stdio or HTTP),
   - Returns the MCP `result` back to the caller.
3. Provide the function spec to the LLM (or use the adapter as an HTTP endpoint described by OpenAPI) so the model can call the tool.

Full example: code and explanation (copyable)

1) Export function schema from MCP tools (save as `tools_schema.json`)

This script inspects `TOOLS` (your `server.py` registry) and converts each Python function into an OpenAI-style function specification. Save as `schema_exporter.py` in `MCP Learn`.

```python
import inspect, json
from pathlib import Path

# Minimal example: import your server module and read TOOLS
from server import TOOLS

def pytype_to_json_type(t):
    if t is int: return "integer"
    if t is float: return "number"
    if t is bool: return "boolean"
    return "string"

functions = []
for name, fn in TOOLS.items():
    sig = inspect.signature(fn)
    props = {}
    required = []
    for p, param in sig.parameters.items():
        ann = param.annotation
        json_type = pytype_to_json_type(ann) if ann is not inspect._empty else "string"
        props[p] = {"type": json_type}
        if param.default is inspect._empty:
            required.append(p)
    functions.append({
        "name": name,
        "description": (fn.__doc__ or ""),
        "parameters": {"type": "object", "properties": props, "required": required}
    })

Path('tools_schema.json').write_text(json.dumps(functions, indent=2))
print('Wrote tools_schema.json')
```

What this produces: `tools_schema.json` — a list of function definitions with parameter names and types. LLMs that support function calls accept this format (OpenAI Function Call / ChatGPT uses a similar shape).

2) Adapter: minimal Flask app to call MCP tools

File: `adapter.py` (place in `MCP Learn`). This adapter accepts HTTP POSTs and forwards to your MCP server running as a subprocess.

```python
from flask import Flask, request, jsonify
import subprocess, sys, json, os, time

app = Flask(__name__)

SERVER_PY = os.path.join(os.path.dirname(__file__), 'server.py')

def call_mcp(tool, args):
    # Start server subprocess for each call (simplest). For performance, keep a persistent server.
    proc = subprocess.Popen([sys.executable, SERVER_PY], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    # send a single call (no handshake for brevity)
    req = {"id": 1, "type": "call_tool", "tool": tool, "args": args}
    proc.stdin.write(json.dumps(req) + "\n")
    proc.stdin.flush()
    # read one line response
    line = proc.stdout.readline()
    proc.terminate()
    return json.loads(line)

@app.post('/call-tool')
def call_tool():
    body = request.json
    tool = body.get('tool')
    args = body.get('args', {})
    resp = call_mcp(tool, args)
    return jsonify(resp)

if __name__ == '__main__':
    app.run(port=8000)
```

Notes for beginners
- Starting a new subprocess per call is simplest to implement. For production, run the server persistently and use an IPC or HTTP transport to avoid startup cost.
- The adapter returns the raw MCP response JSON. You can massage it to match LLM expectations (e.g., return only `result`).

3) How to use with an LLM (ChatGPT / function calling)

- Many LLM SDKs let you provide `functions` metadata or an OpenAPI manifest. Provide the `tools_schema.json` output to the model as function definitions.
- Example (pseudocode using OpenAI function call style):

```python
from openai import OpenAI  # pseudocode; adapt to your SDK
import json

# load functions (tools_schema.json)
functions = json.load(open('tools_schema.json'))

client = OpenAI(api_key='...')
resp = client.chat.completions.create(
    model='gpt-4o-mini',
    messages=[{'role':'user','content':'Get me the sample data limit 5'}],
    functions=functions,
    function_call='auto'
)

if resp.choices[0].finish_reason == 'function_call':
    call = resp.choices[0].message['function_call']
    # call.name and call.arguments contain the tool name and args JSON
    r = requests.post('http://localhost:8000/call-tool', json={'tool': call['name'], 'args': json.loads(call['arguments'])})
    print('Tool result:', r.json())
```

4) Test locally (no cloud)

- Step A: Generate `tools_schema.json` from your MCP server (run `schema_exporter.py`).
- Step B: Start the adapter locally:
```bash
python3 adapter.py
```
- Step C: Use a local test client (simplified) to query the adapter instead of calling a cloud LLM:
```python
import requests
print(requests.post('http://localhost:8000/call-tool', json={'tool':'get_sample_data','args':{'limit':5}}).json())
```

Debugging checklist (beginner-friendly)
- If the adapter returns non-JSON or no response: check adapter logs and `mcp_protocol.log` (it shows raw IN/OUT messages exchanged with the server).
- If tool arguments are wrong: ensure `tools_schema.json` `required` fields match real function parameters (names and types).
- If the server returns an error with `details.issues`, fix the argument names or types accordingly.

Security & deployment notes (short)
- Never expose a local adapter to the public internet without authentication (add API keys or OAuth).
- Validate client-supplied arguments in the adapter and in `server.py` (we already added typed validation in `server.py`).
- For production, use persistent MCP server processes, connection pools, TLS, and proper secrets management.

Next steps for learning (suggested)
- Replace the subprocess-per-call with a persistent adapter that maintains a single server process, reuses it for many calls, and handles concurrency.
- Build a simple demo using a hosted LLM (OpenAI) and provide the `tools_schema.json` to the model; see how function calls are triggered.
- If you want editor integration, I can scaffold a tiny VS Code extension to call `/call-tool` and insert results.

---

If you'd like, I will now create the adapter file `MCP Learn/adapter.py` and the schema exporter `MCP Learn/schema_exporter.py`, run the simple local test that posts to `/call-tool`, and confirm responses. Say "Yes, create adapter and run test" to continue.
