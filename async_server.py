#!/usr/bin/env python3
"""DEPRECATED: moved to `project/src/async_server.py`.

Use `project/src/async_server.py` for the canonical async server.
"""

def main():
    print("This file has moved to project/src/async_server.py. Use that copy instead.")


if __name__ == '__main__':
    main()
#!/usr/bin/env python3
"""Asyncio-based MCP server example.

Implements the same tool registry and protocol as `server.py` but using asyncio
and a TCP NDJSON listener on localhost:9000. This is for learning and benchmarking.
"""
import asyncio
import json
import inspect
from datetime import datetime
from pathlib import Path

LOG_PATH = Path(__file__).with_name('mcp_protocol_async.log')

def log_protocol(direction, payload):
    try:
        ts = datetime.utcnow().isoformat()
        with LOG_PATH.open('a', encoding='utf-8') as f:
            f.write(json.dumps({'ts': ts, 'dir': direction, 'payload': payload}, ensure_ascii=False) + '\n')
    except Exception:
        pass


TOOLS = {}
RESOURCES = {'info://about': 'Async MCP server (learning)'}

def tool(name=None):
    def decorator(fn):
        TOOLS[name or fn.__name__] = fn
        return fn
    return decorator


@tool('get_time')
def get_time(format: str = "%Y-%m-%dT%H:%M:%S") -> str:
    return datetime.utcnow().strftime(format)


async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    addr = writer.get_extra_info('peername')
    try:
        while not reader.at_eof():
            line = await reader.readline()
            if not line:
                break
            raw = line.decode().strip()
            if not raw:
                continue
            try:
                msg = json.loads(raw)
            except Exception as e:
                err = {'id': None, 'type': 'error', 'error': f'invalid json: {e}', 'raw': raw}
                log_protocol('IN_RAW_ERROR', raw)
                await send_json(writer, err)
                continue

            log_protocol('IN', msg)
            mid = msg.get('id')
            mtype = msg.get('type')

            if mtype == 'handshake':
                await send_json(writer, {'id': mid, 'type': 'handshake_ack', 'server': 'async-mcp', 'version': '1.0'})
                continue

            if mtype == 'discover':
                await send_json(writer, {'id': mid, 'type': 'discover_resp', 'tools': list(TOOLS.keys()), 'resources': list(RESOURCES.keys())})
                continue

            if mtype == 'call_tool':
                tool_name = msg.get('tool')
                args = msg.get('args', {}) or {}
                fn = TOOLS.get(tool_name)
                if fn is None:
                    await send_json(writer, {'id': mid, 'type': 'error', 'error': f'unknown tool: {tool_name}', 'details': {'available_tools': list(TOOLS.keys())}})
                    continue

                sig = inspect.signature(fn)
                bad = []
                call_args = {}
                for name, param in sig.parameters.items():
                    ann = param.annotation
                    if name in args:
                        val = args[name]
                        if ann is not inspect._empty and isinstance(ann, type):
                            if not isinstance(val, ann):
                                bad.append({'arg': name, 'expected': ann.__name__, 'got': type(val).__name__})
                            else:
                                call_args[name] = val
                        else:
                            call_args[name] = val
                    else:
                        if param.default is inspect._empty:
                            bad.append({'arg': name, 'expected': 'required', 'got': 'missing'})

                if bad:
                    await send_json(writer, {'id': mid, 'type': 'error', 'error': f'argument validation failed for tool {tool_name}', 'details': {'issues': bad, 'expected_signature': str(sig)}})
                    continue

                try:
                    result = fn(**call_args)
                    await send_json(writer, {'id': mid, 'type': 'result', 'result': result})
                except Exception as e:
                    await send_json(writer, {'id': mid, 'type': 'error', 'error': 'tool execution error', 'details': str(e)})
                continue

            if mtype == 'read_resource':
                uri = msg.get('resource')
                content = RESOURCES.get(uri)
                if content is None:
                    await send_json(writer, {'id': mid, 'type': 'error', 'error': f'unknown resource: {uri}'})
                else:
                    await send_json(writer, {'id': mid, 'type': 'resource', 'resource': uri, 'content': content})
                continue

            await send_json(writer, {'id': mid, 'type': 'error', 'error': f'unknown message type: {mtype}'})
    finally:
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass


async def send_json(writer: asyncio.StreamWriter, obj):
    try:
        log_protocol('OUT', obj)
    except Exception:
        pass
    s = json.dumps(obj) + '\n'
    writer.write(s.encode('utf-8'))
    await writer.drain()


async def main(host='127.0.0.1', port=9000):
    server = await asyncio.start_server(handle_client, host, port)
    addrs = ', '.join(str(sock.getsockname()) for sock in server.sockets)
    print(f'Async MCP server listening on {addrs}')
    async with server:
        await server.serve_forever()


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
#!/usr/bin/env python3
"""Asyncio-based minimal MCP-like server (stdio transport emulation using asyncio streams).

This demonstrates async handling and graceful shutdown. It reads newline-delimited JSON from stdin
in an executor and processes messages in the event loop.
"""
import asyncio
import sys
import json
import inspect
from datetime import datetime
from pathlib import Path

LOG_PATH = Path(__file__).with_name("mcp_protocol_async.log")


def log_protocol(direction, payload):
    try:
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": datetime.utcnow().isoformat(), "dir": direction, "payload": payload}) + "\n")
    except Exception:
        pass


TOOLS = {}


def tool(name=None):
    def decorator(fn):
        TOOLS[name or fn.__name__] = fn
        return fn
    return decorator


@tool("ping")
def ping() -> str:
    """Simple ping tool for async server."""
    return "pong"


async def handle_message(msg):
    log_protocol("IN", msg)
    mtype = msg.get("type")
    mid = msg.get("id")
    if mtype == "discover":
        resp = {"id": mid, "type": "discover_resp", "tools": list(TOOLS.keys())}
        print(json.dumps(resp), flush=True)
        log_protocol("OUT", resp)
        return
    if mtype == "call_tool":
        name = msg.get("tool")
        fn = TOOLS.get(name)
        if not fn:
            err = {"id": mid, "type": "error", "error": "unknown tool"}
            print(json.dumps(err), flush=True)
            log_protocol("OUT", err)
            return
        try:
            res = fn()
            out = {"id": mid, "type": "result", "result": res}
            print(json.dumps(out), flush=True)
            log_protocol("OUT", out)
        except Exception as e:
            print(json.dumps({"id": mid, "type": "error", "error": str(e)}), flush=True)


async def stdin_reader(loop):
    reader = asyncio.StreamReader()
    protocol = asyncio.StreamReaderProtocol(reader)
    await loop.connect_read_pipe(lambda: protocol, sys.stdin)
    while True:
        line = await reader.readline()
        if not line:
            break
        try:
            msg = json.loads(line.decode().strip())
        except Exception:
            continue
        asyncio.create_task(handle_message(msg))


def main():
    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(stdin_reader(loop))
    finally:
        loop.close()


if __name__ == "__main__":
    main()
