#!/usr/bin/env python3
"""DEPRECATED: moved to `project/src/server.py`.

This file is a compatibility stub. Use `project/src/server.py` as the
canonical implementation for the MCP learning starter.
"""

def main():
    print("This file has moved to project/src/server.py. Use that copy instead.")


if __name__ == '__main__':
    main()

            if bad:
                send({
                    "id": mid,
                    "type": "error",
                    "error": f"argument validation failed for tool {tool_name}",
                    "details": {"issues": bad, "expected_signature": str(sig)},
                })
                continue

            try:
                result = fn(**call_args)
                send({"id": mid, "type": "result", "result": result})
            except Exception as e:
                send({"id": mid, "type": "error", "error": "tool execution error", "details": str(e)})
            continue

        if mtype == "read_resource":
            uri = msg.get("resource")
            content = RESOURCES.get(uri)
            if content is None:
                send({"id": mid, "type": "error", "error": f"unknown resource: {uri}"})
            else:
                send({"id": mid, "type": "resource", "resource": uri, "content": content})
            continue

        send({"id": mid, "type": "error", "error": f"unknown message type: {mtype}"})


if __name__ == "__main__":
    main()
