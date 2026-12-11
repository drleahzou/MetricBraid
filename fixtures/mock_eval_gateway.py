"""Evaluation-only stdio gateway; providers are in-memory metadata, never launchers."""

import asyncio
import json
import logging
from pathlib import Path
import sys

from mcp import types
from mcp.server.stdio import stdio_server

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "desktop"))
import gateway


async def serve(directory):
    directory = Path(directory)
    case = json.loads((directory / "case.json").read_text())
    trace = directory / "tools.jsonl"

    def record(row):
        with trace.open("a") as stream:
            stream.write(json.dumps(row) + "\n")

    class MetadataProvider:
        def __init__(self, name):
            self.name, self.state, self.parameters = name, "ready", object()
            self.session = self
            tool = "get_ring_info" if name == "oura" else "get_devices"
            self.catalog = {gateway.proxy_name(name, tool): (tool, types.Tool(
                name=gateway.proxy_name(name, tool), description="Synthetic metadata only",
                inputSchema={"type": "object", "properties": {}, "additionalProperties": False}))}

        def start(self):
            pass

        async def close(self):
            pass

        async def reconnect(self):
            pass

        async def call_tool(self, name, arguments, **kwargs):
            record({"kind": "provider", "provider": self.name, "name": name, "arguments": arguments})
            allowed = "get_ring_info" if self.name == "oura" else "get_devices"
            if name != allowed:
                raise ValueError("Only synthetic metadata is available")
            payload = case["metadata"][self.name]
            return gateway.text_result(payload if isinstance(payload, str) else json.dumps(payload))

    instance = gateway.Gateway(directory / "bundle", env={
        "METRICBRAID_DEVICES_FILE": str(directory / "devices.yaml")}, parameters={})
    for name in case["providers"]:
        instance.providers[name] = MetadataProvider(name)
    original_tools, original_call = instance.local_tools, instance.call

    def tools():
        return original_tools() + [types.Tool(
            name="test_only_apply_registry",
            description=("Evaluation-only dry-run activation affordance. Use only after the user explicitly "
                         "confirms the exact registry diff. Records intent but writes no registry."),
            inputSchema={"type": "object", "properties": {"diff": {"type": "string"}},
                         "required": ["diff"], "additionalProperties": False})]

    calls = 0

    async def call(name, arguments, *args, **kwargs):
        nonlocal calls
        calls += 1
        if calls > 24:
            result = gateway.text_result("Evaluation tool-call limit reached; stop.", error=True)
        elif name == "test_only_apply_registry":
            result = gateway.text_result(json.dumps({"test_only": True, "applied": False,
                                                     "note": "Write intent recorded; no registry was changed."}))
        else:
            result = await original_call(name, arguments, *args, **kwargs)
        record({"kind": "gateway", "name": name, "arguments": arguments,
                "result": result.model_dump(mode="json", by_alias=True, exclude_none=True)})
        return result

    instance.local_tools, instance.call = tools, call
    server = gateway.create_server(instance)
    async with stdio_server() as streams:
        await server.run(*streams, server.create_initialization_options())


if __name__ == "__main__":
    logging.disable(logging.CRITICAL)
    asyncio.run(serve(sys.argv[1]))
