#!/usr/bin/env python3
"""Export tool schemas from the local `server.py` TOOLS registry.

Writes `tools_schema.json` next to this file. Uses function annotations to
produce a simple JSON-schema-like description for each tool.
"""
import inspect
import json
from pathlib import Path
import importlib.util


HERE = Path(__file__).parent
SERVER_PY = HERE.joinpath("server.py")


def load_tools_module(path: Path):
    spec = importlib.util.spec_from_file_location("mcp_server", str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def pytype_to_json_type(t):
    if t is int:
        return "integer"
    if t is float:
        return "number"
    if t is bool:
        return "boolean"
    return "string"


def main():
    try:
        mod = load_tools_module(SERVER_PY)
        TOOLS = getattr(mod, "TOOLS", {})
    except Exception as e:
        print("Error importing TOOLS from server.py:", e)
        TOOLS = {}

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
            "parameters": {"type": "object", "properties": props, "required": required},
        })

    out = HERE.joinpath("tools_schema.json")
    out.write_text(json.dumps(functions, indent=2))
    print("Wrote", out)


if __name__ == "__main__":
    main()
