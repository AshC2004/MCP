#!/usr/bin/env python3
"""Asyncio TCP NDJSON MCP server (compact).

Listen on 127.0.0.1:9000 and accept the same messages as the stdio server.
This file is a minimal learning example and lives under `project/src/`.
"""
import asyncio
import json
from datetime import datetime
from pathlib import Path
import logging

LOG_PATH = Path(__file__).with_name("mcp_protocol_async.log")

log = logging.getLogger(__name__)


def log_protocol(direction, payload):
    try:
        ts = datetime.utcnow().isoformat()
        entry = {"ts": ts, "dir": direction, "payload": payload}
        with LOG_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception:
        pass


TOOLS = {}
RESOURCES = {"info://about": "Async MCP server (learning)"}


def tool(fn):
    TOOLS[fn.__name__] = fn
    return fn


@tool
def get_time(fmt: str = "%Y-%m-%dT%H:%M:%S"):
    from datetime import datetime

    return datetime.utcnow().strftime(fmt)


async def send_obj(writer: asyncio.StreamWriter, obj):
    try:
        log_protocol("OUT", obj)
    except Exception:
        pass
    s = json.dumps(obj, default=str) + "\n"
    writer.write(s.encode("utf-8"))
    await writer.drain()


async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    peername = writer.get_extra_info("peername")
    if peername:
        log.debug("Connection from %s", peername)
    while not reader.at_eof():
        data = await reader.readline()
        if not data:
            break
        raw = data.decode("utf-8").strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except Exception:
            await send_obj(writer, {"id": None, "type": "error", "error": "invalid json", "raw": raw})
            continue

        log_protocol("IN", msg)
        mid = msg.get("id")
        mtype = msg.get("type")

        if mtype == "handshake":
            await send_obj(
                writer,
                {
                    "id": mid,
                    "type": "handshake_ack",
                    "server": "async-mcp",
                    "version": "1.0",
                },
            )
            continue

        if mtype == "discover":
            await send_obj(
                writer,
                {
                    "id": mid,
                    "type": "discover_resp",
                    "tools": list(TOOLS.keys()),
                    "resources": list(RESOURCES.keys()),
                },
            )
            continue

        if mtype == "call_tool":
            tool_name = msg.get("tool")
            args = msg.get("args", {}) or {}
            fn = TOOLS.get(tool_name)
            if fn is None:
                await send_obj(
                    writer,
                    {
                        "id": mid,
                        "type": "error",
                        "error": f"unknown tool: {tool_name}",
                        "details": {"available_tools": list(TOOLS.keys())},
                    },
                )
                continue
            try:
                result = fn(**(args or {}))
                await send_obj(
                    writer,
                    {"id": mid, "type": "result", "result": result},
                )
            except Exception as e:
                await send_obj(
                    writer,
                    {
                        "id": mid,
                        "type": "error",
                        "error": "tool execution error",
                        "details": str(e),
                    },
                )
            continue

        if mtype == "read_resource":
            uri = msg.get("resource")
            content = RESOURCES.get(uri)
            if content is None:
                await send_obj(
                    writer,
                    {"id": mid, "type": "error", "error": f"unknown resource: {uri}"},
                )
            else:
                await send_obj(
                    writer,
                    {"id": mid, "type": "resource", "resource": uri, "content": content},
                )
            continue

        await send_obj(
            writer,
            {"id": mid, "type": "error", "error": f"unknown message type: {mtype}"},
        )


async def run_server(host="127.0.0.1", port=9000):
    server = await asyncio.start_server(handle_client, host, port)
    addr = ", ".join(str(sock.getsockname()) for sock in server.sockets)
    print(f"Async MCP server listening on {addr}")
    async with server:
        await server.serve_forever()


def main():
    try:
        asyncio.run(run_server())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
