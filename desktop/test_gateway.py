"""Offline gateway/packaging tests using real SDK stdio transports, no accounts."""

import asyncio
from contextlib import suppress
from datetime import timedelta
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import secrets
import shutil
import sys
import tempfile
import unittest
from unittest.mock import AsyncMock, patch
import zipfile

from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.shared.memory import create_client_server_memory_streams
from mcp.shared.exceptions import McpError

import gateway

REPO = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("build_desktop", REPO / "scripts/build_desktop.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


async def mock_provider(disconnect=False):
    server = Server("offline-provider")
    counts = {"calls": 0, "cancelled": 0, "started": 0}
    methods = []
    # Generated in memory by the parent. Must not appear in gateway diagnostics
    # or error responses; no credential fixture is stored in this repository.
    private = os.environ.get("TEST_PRIVATE", "")
    print(private, file=sys.stderr)

    async def leave_after_discovery():
        await asyncio.sleep(0.1)
        os._exit(0)

    @server.list_tools()
    async def tools(request: types.ListToolsRequest):
        names = ["echo"] if not request.params or not request.params.cursor else [
            "slow", "stats", "error", "get_devices", "get_ring_info"]
        if disconnect and names != ["echo"]:
            asyncio.create_task(leave_after_discovery())
        return types.ListToolsResult(
            tools=[types.Tool(name=name, description="Offline transport test",
                              inputSchema={"type": "object", "properties": {"value": {"type": "integer"}}, "additionalProperties": False},
                              outputSchema={"type": "object"} if name != "get_ring_info" else None,
                              annotations=types.ToolAnnotations(readOnlyHint=True),
                              _meta={"origin": "test"}) for name in names],
            nextCursor="second" if names == ["echo"] else None)

    @server.call_tool()
    async def call(name, arguments):
        counts["calls"] += 1
        methods.append(name)
        if name == "error":
            return types.CallToolResult(content=[types.TextContent(type="text", text=private)], isError=True)
        if name == "slow":
            counts["started"] += 1
            try:
                await asyncio.sleep(60)
            except asyncio.CancelledError:
                counts["cancelled"] += 1
                raise
        if name == "stats":
            return dict(counts, methods=list(methods))
        if name == "get_devices":
            payload = json.dumps([{"device_name": "Example recorder", "device_id": 123,
                                   "serial_number": "fictional-serial"}])
            return types.CallToolResult(content=[types.TextContent(type="text", text=payload)],
                                        structuredContent={"result": payload})
        if name == "get_ring_info":
            mode = os.environ.get("TEST_METADATA_MODE")
            payload = ("Error: metadata unavailable" if mode == "error" else
                       "No ring configuration found. Make sure your ring is set up in the Oura app."
                       if mode == "empty" else "## Oura Ring\n- **Hardware Type:** example-code")
            return types.CallToolResult(content=[types.TextContent(type="text", text=payload)])
        meta = server.request_context.meta
        if meta and meta.progressToken is not None:
            await server.request_context.session.send_progress_notification(meta.progressToken, 1, 1, "done")
        await asyncio.sleep(0.01)
        return types.CallToolResult(
            content=[types.TextContent(type="text", text="unchanged result"),
                     types.EmbeddedResource(type="resource", resource=types.TextResourceContents(
                         uri="test://result", mimeType="text/plain", text="embedded result"))],
            structuredContent={"value": arguments.get("value"), "meta": meta.model_dump(by_alias=True) if meta else None},
            _meta={"origin": "test"})

    async with stdio_server() as streams:
        await server.run(*streams, server.create_initialization_options())


class BundleTests(unittest.TestCase):
    def test_reproducible_allowlisted_archive_and_unchanged_inputs(self):
        files = builder.bundle_files()
        self.assertEqual(builder.archive_bytes(files), builder.archive_bytes(builder.bundle_files()))
        self.assertEqual(files["providers.json"], (REPO / ".mcp.json").read_bytes())
        for name in ("oura_auth.py", "oura_mcp_launch.py", "oura_mcp_runtime.cjs"):
            self.assertEqual(files[f"scripts/{name}"], (REPO / "scripts" / name).read_bytes())
        self.assertFalse(any(name.startswith(("data/", "exports/", ".env", ".venv/", ".git/")) for name in files))
        index = json.loads(files["references.json"])
        self.assertIn("evidence/devices/oura.md", index)
        self.assertIn("spec/routed-observation.schema.json", index)
        for name, digest in index.items():
            self.assertEqual(hashlib.sha256(files[f"framework/{name}"]).hexdigest(), digest)
        manifest = json.loads(files["manifest.json"])
        self.assertTrue(manifest["user_config"]["oura_client_id"]["sensitive"])
        self.assertTrue(manifest["user_config"]["oura_client_secret"]["sensitive"])
        for name in ("oura", "garmin"):
            self.assertFalse(manifest["user_config"][f"{name}_enabled"]["default"])

    def test_build_refuses_configured_registry(self):
        original = Path.read_text

        def read(path, *args, **kwargs):
            value = original(path, *args, **kwargs)
            return value.replace("devices: []", "devices: [{name: private}]") if path == REPO / "devices.yaml" else value

        with patch.object(Path, "read_text", read), self.assertRaisesRegex(ValueError, "empty canonical"):
            builder.bundle_files()

    def test_build_refuses_private_edits_to_templates(self):
        original = Path.read_bytes

        def read(path, *args, **kwargs):
            data = original(path, *args, **kwargs)
            return data + b"\n# private configuration\n" if path == REPO / "devices.yaml" else data

        with patch.object(Path, "read_bytes", read), self.assertRaisesRegex(ValueError, "Do not package modified"):
            builder.bundle_files()


class GatewayTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        (REPO / "build/desktop").mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=REPO / "build/desktop", prefix="offline bundle-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        with zipfile.ZipFile(io.BytesIO(builder.archive_bytes(builder.bundle_files()))) as archive:
            archive.extractall(self.root)
        self.private = secrets.token_urlsafe(32)

    def parameters(self):
        return StdioServerParameters(command=sys.executable, args=[str(Path(__file__).resolve()), "--provider"],
                                     env={"TEST_PRIVATE": self.private}, cwd=str(REPO / "desktop"))

    async def connected(self, parameters=None, env=None):
        instance = gateway.Gateway(self.root, env=env or {}, parameters=parameters or {})
        await instance.start()
        self.addAsyncCleanup(instance.close)
        for provider in instance.providers.values():
            if provider.parameters is not None:
                await asyncio.wait_for(provider.ready.wait(), 10)
                self.assertEqual(provider.state, "ready")
        return instance

    async def read_pages(self, call, tool, arguments):
        collected, pages, following = b"", [], {"tool": tool, "arguments": arguments}
        while following:
            result = await call(following["tool"], following["arguments"])
            self.assertFalse(result.isError, result.content[0].text)
            self.assertLessEqual(len(result.content[0].text.encode()), 16000)
            page = json.loads(result.content[0].text)
            self.assertEqual(page["format"], "metricbraid.page.v1")
            self.assertEqual(page["start_byte"], len(collected))
            self.assertIn("read ALL", page["read_requirement"])
            collected += page["text"].encode()
            self.assertEqual(page["end_byte"], len(collected))
            if pages:
                self.assertEqual(page["sha256"], pages[0]["sha256"])
                self.assertEqual(page["document"], pages[0]["document"])
                self.assertEqual(page["total_bytes"], pages[0]["total_bytes"])
            pages.append(page)
            self.assertLess(len(pages), 1000)
            following = page["next"]
        self.assertEqual(len(collected), pages[0]["total_bytes"])
        self.assertEqual(hashlib.sha256(collected).hexdigest(), pages[0]["sha256"])
        return collected.decode(), pages

    async def test_local_only_never_starts_a_provider_or_reads_health_data(self):
        instance = gateway.Gateway(self.root, env={})
        await instance.start()
        self.addAsyncCleanup(instance.close)
        self.assertTrue(all(provider.task is None for provider in instance.providers.values()))
        text, pages = await self.read_pages(instance.call, "metricbraid_context", {})
        self.assertIn("No device registry configured", text)
        self.assertIn("## SAFETY BOUNDARY", text)
        self.assertIn((REPO / gateway.FRAMEWORK).read_text(), text)
        self.assertGreater(len(pages), 1)
        self.assertEqual(len(instance.local_tools()), 6)
        result = await instance.call("metricbraid_reconnect", {"provider": "oura"})
        self.assertTrue(result.isError)
        self.assertTrue(all(provider.task is None for provider in instance.providers.values()))

    async def test_selected_registry_read_only_and_missing_file(self):
        registry = self.root / "my-devices.yaml"
        registry.write_text("devices: []\n")
        instance = await self.connected(env={"METRICBRAID_DEVICES_FILE": str(registry)})
        self.assertIn("devices: []", instance.registry())
        self.assertEqual(registry.read_text(), "devices: []\n")
        instance.env["METRICBRAID_DEVICES_FILE"] = str(self.root / "missing.yaml")
        result = await instance.call("metricbraid_context", {})
        self.assertIn("Registry unavailable", result.content[0].text)
        self.assertIn("Do not route wearable data", result.content[0].text)

    async def test_deduplication_is_local_with_selected_providers_and_rejects_invalid_plans(self):
        instance = await self.connected({name: self.parameters() for name in ("oura", "garmin")})
        for provider in instance.providers.values():
            provider.session.call_tool = AsyncMock(side_effect=AssertionError("No provider call expected"))
        document = (REPO / "docs/2026-12-08-deterministic-deduplication.md").read_text()
        payload = json.loads(document.split("```json\n")[1].split("\n```")[0])
        result = await instance.call("metricbraid_deduplicate", payload)
        self.assertFalse(result.isError)
        self.assertEqual(json.loads(result.content[0].text)["event_count"], 1)
        payload["groups"][0]["observations"][0]["value"] = 999
        result = await instance.call("metricbraid_deduplicate", payload)
        self.assertTrue(result.isError)
        self.assertNotIn("999", result.content[0].text)
        for provider in instance.providers.values():
            provider.session.call_tool.assert_not_awaited()
        (self.root / "framework/spec/routed-observation.schema.json").write_text("{}")
        result = await instance.call("metricbraid_deduplicate", {"mode": "inspect", "records": payload["records"]})
        self.assertTrue(result.isError)

    async def test_reference_traversal_and_changed_content_are_rejected(self):
        instance = await self.connected()
        for path in ("../manifest.json", "/etc/passwd", "not-present"):
            result = await instance.call("metricbraid_reference", {"path": path})
            self.assertTrue(result.isError)
        (self.root / "framework/CLAUDE.md").write_text("changed")
        result = await instance.call("metricbraid_reference", {"path": "CLAUDE.md"})
        self.assertTrue(result.isError)

    async def test_context_fails_closed_when_full_rules_are_missing_or_changed(self):
        instance = await self.connected()
        path = self.root / "framework" / gateway.FRAMEWORK
        original = path.read_bytes()
        path.write_text("Incomplete rules")
        result = await instance.call("metricbraid_context", {})
        self.assertTrue(result.isError)
        self.assertNotIn("Incomplete rules", result.content[0].text)
        path.unlink()
        result = await instance.call("metricbraid_context", {})
        self.assertTrue(result.isError)
        path.write_bytes(original)
        result = await instance.call("metricbraid_context", {})
        self.assertFalse(result.isError)
        text, _ = await self.read_pages(instance.call, "metricbraid_context", {})
        self.assertIn((REPO / gateway.FRAMEWORK).read_text(), text)

    async def test_reference_pages_reassemble_exact_canonical_bytes(self):
        instance = await self.connected()
        for name in (gateway.FRAMEWORK, "CLAUDE.md"):
            text, pages = await self.read_pages(instance.call, "metricbraid_reference", {"path": name})
            self.assertEqual(text.encode(), (REPO / name).read_bytes())
            self.assertEqual(pages[0]["document"], name)
            if name == gateway.FRAMEWORK:
                self.assertGreater(len(pages), 1)

    async def test_large_registry_is_paged_and_changes_invalidate_continuation(self):
        registry = self.root / "fictional.yaml"
        registry.write_text("devices: []\n# " + "x" * 100000)
        instance = await self.connected(env={"METRICBRAID_DEVICES_FILE": str(registry)})
        text, _ = await self.read_pages(instance.call, "metricbraid_context", {})
        self.assertIn(registry.read_text(), text)
        page = json.loads((await instance.call("metricbraid_context", {})).content[0].text)
        registry.write_text("devices: []\n# corrected fictional declarations")
        result = await instance.call("metricbraid_context", page["next"]["arguments"])
        self.assertTrue(result.isError)
        self.assertIn("stale page cursor", result.content[0].text)
        text, _ = await self.read_pages(instance.call, "metricbraid_context", {})
        self.assertIn(registry.read_text(), text)

    async def test_changed_or_missing_framework_after_first_page_stops_loading(self):
        instance = await self.connected()
        page = json.loads((await instance.call("metricbraid_context", {})).content[0].text)
        path = self.root / "framework" / gateway.FRAMEWORK
        path.write_text("Not the complete framework")
        result = await instance.call("metricbraid_context", page["next"]["arguments"])
        self.assertTrue(result.isError)
        self.assertNotIn("Not the complete framework", result.content[0].text)
        path.unlink()
        self.assertTrue((await instance.call("metricbraid_context", page["next"]["arguments"])).isError)

    async def test_empty_full_reference_fails_even_with_matching_index(self):
        instance = await self.connected()
        (self.root / "framework" / gateway.FRAMEWORK).write_bytes(b"")
        instance.index[gateway.FRAMEWORK] = hashlib.sha256(b"").hexdigest()
        self.assertTrue((await instance.call("metricbraid_context", {})).isError)
        self.assertTrue((await instance.call("metricbraid_reference", {"path": gateway.FRAMEWORK})).isError)

    async def test_cursors_cannot_cross_documents_or_skip_beyond_end(self):
        instance = await self.connected()
        page = json.loads((await instance.call("metricbraid_context", {})).content[0].text)
        cursor = page["next"]["arguments"]["cursor"]
        result = await instance.call("metricbraid_reference", {"path": gateway.FRAMEWORK, "cursor": cursor})
        self.assertTrue(result.isError)
        for bad in (False, "", "not-a-cursor", cursor.split(":")[0] + ":999999999", cursor.split(":")[0] + ":-1"):
            self.assertTrue((await instance.call("metricbraid_context", {"cursor": bad})).isError)

    async def test_utf8_and_escaped_content_are_lossless_and_bounded(self):
        for text in ("a" * 7999 + "🧬é歩" * 6000, "\x00\n\t\\\"" * 10000):
            def page_call(tool, arguments):
                return gateway.text_page(text, "fictional", tool, {}, arguments.get("cursor"))

            async def read(tool, arguments):
                return page_call(tool, arguments)

            actual, _ = await self.read_pages(read, "metricbraid_context", {})
            self.assertEqual(actual, text)
        result = gateway.text_page("🧬" * 3000, "fictional", "metricbraid_context", {})
        cursor = json.loads(result.content[0].text)["next"]["arguments"]["cursor"]
        with self.assertRaises(gateway.PageError):
            gateway.text_page("🧬" * 3000, "fictional", "metricbraid_context", {}, cursor.split(":")[0] + ":1")

    async def test_pagination_namespacing_concurrent_results_progress_and_errors(self):
        instance = await self.connected({name: self.parameters() for name in ("oura", "garmin")})
        self.assertEqual(len(instance.providers["oura"].catalog), 6)
        tool = instance.providers["oura"].catalog["oura__echo"][1]
        self.assertTrue(tool.annotations.readOnlyHint)
        self.assertEqual(tool.meta, {"origin": "test"})
        progress = []

        async def report(value, total, message):
            progress.append((value, total, message))

        results = await asyncio.gather(*(instance.call(f"{name}__echo", {"value": number}, report,
                                                       {"custom": "preserved"})
                                         for number, name in enumerate(["oura", "garmin"] * 5)))
        self.assertEqual([result.structuredContent["value"] for result in results], list(range(10)))
        self.assertEqual(len(progress), 10)
        for result in results:
            self.assertEqual(result.content[0].text, "unchanged result")
            self.assertEqual(result.content[1].resource.text, "embedded result")
            self.assertEqual(result.structuredContent["meta"]["custom"], "preserved")
            self.assertEqual(result.meta, {"origin": "test"})
        result = await instance.call("oura__error", {})
        self.assertTrue(result.isError)
        self.assertNotIn(self.private, result.model_dump_json())
        stats = await instance.call("oura__stats", {})
        self.assertEqual(stats.structuredContent["calls"], 7)  # five echoes, one error, this stats call

    async def test_cancellation_reaches_upstream_and_other_calls_still_work(self):
        instance = await self.connected({"oura": self.parameters()})
        pending = asyncio.create_task(instance.call("oura__slow", {}))
        for _ in range(100):
            result = await instance.call("oura__stats", {})
            if result.structuredContent["started"]:
                break
            await asyncio.sleep(0.01)
        else:
            self.fail("upstream slow call never started")
        pending.cancel()
        with suppress(asyncio.CancelledError):
            await pending
        for _ in range(100):
            result = await instance.call("oura__stats", {})
            if result.structuredContent["cancelled"]:
                break
            await asyncio.sleep(0.01)
        else:
            self.fail("upstream did not receive cancellation")
        self.assertFalse((await instance.call("oura__echo", {"value": 1})).isError)

    async def test_failed_provider_does_not_block_framework_and_can_recover(self):
        instance = gateway.Gateway(self.root, env={}, parameters={
            "oura": StdioServerParameters(command=str(self.root / "missing-executable"), args=[])})
        await instance.start()
        self.addAsyncCleanup(instance.close)
        await asyncio.wait_for(instance.providers["oura"].ready.wait(), 10)
        self.assertEqual(instance.providers["oura"].state, "unavailable")
        self.assertFalse((await instance.call("metricbraid_context", {})).isError)
        instance.providers["oura"].parameters = self.parameters()
        result = await instance.call("metricbraid_reconnect", {"provider": "oura"})
        self.assertFalse(result.isError)
        self.assertEqual(instance.providers["oura"].state, "ready")
        self.assertFalse((await instance.call("oura__echo", {"value": 2})).isError)

    async def test_idle_provider_exit_is_reported_and_can_reconnect(self):
        parameters = self.parameters()
        parameters.args[-1] = "--provider-exit"
        instance = await self.connected({"oura": parameters})
        provider = instance.providers["oura"]
        for _ in range(200):
            if provider.state == "unavailable":
                break
            await asyncio.sleep(0.01)
        self.assertEqual(provider.state, "unavailable")
        status = await instance.call("metricbraid_status", {})
        self.assertEqual(json.loads(status.content[0].text)["providers"]["oura"], "unavailable")
        self.assertFalse((await instance.call("metricbraid_context", {})).isError)
        self.assertIsNone(instance.providers["garmin"].task)
        provider.parameters = self.parameters()
        await provider.reconnect()
        self.assertEqual(provider.state, "ready")
        self.assertFalse((await instance.call("oura__echo", {"value": 1})).isError)

    async def test_sdk_timeout_cancels_upstream_without_retry(self):
        instance = await self.connected({"oura": self.parameters()})
        provider = instance.providers["oura"]
        with self.assertRaises(McpError):
            await provider.session.call_tool("slow", {}, read_timeout_seconds=timedelta(seconds=0.05))
        for _ in range(100):
            result = await instance.call("oura__stats", {})
            if result.structuredContent["cancelled"]:
                break
            await asyncio.sleep(0.01)
        else:
            self.fail("upstream timed-out request was not cancelled")
        self.assertEqual(result.structuredContent["started"], 1)

    async def test_old_request_failure_does_not_poison_reconnected_session(self):
        instance = await self.connected({"oura": self.parameters()})
        provider = instance.providers["oura"]
        entered, release = asyncio.Event(), asyncio.Event()

        class DelayedFailure:
            async def call_tool(self, *args, **kwargs):
                entered.set()
                await release.wait()
                raise RuntimeError("Old transport closed")

        provider.session = DelayedFailure()
        old_call = asyncio.create_task(instance.call("oura__echo", {"value": 1}))
        try:
            await asyncio.wait_for(entered.wait(), 10)
            await provider.reconnect()
            release.set()
            self.assertTrue((await old_call).isError)
            self.assertEqual(provider.state, "ready")
            self.assertFalse((await instance.call("oura__echo", {"value": 2})).isError)
        finally:
            release.set()
            await old_call

    async def test_gateway_client_relay_and_late_tool_discovery_notification(self):
        instance = gateway.Gateway(self.root, env={}, parameters={"oura": self.parameters()})
        server = gateway.create_server(instance)
        changed = asyncio.Event()

        async def message_handler(message):
            if isinstance(message, types.ServerNotification) and isinstance(message.root, types.ToolListChangedNotification):
                changed.set()

        async with create_client_server_memory_streams() as (client_streams, server_streams):
            task = asyncio.create_task(server.run(*server_streams, server.create_initialization_options()))
            try:
                async with ClientSession(*client_streams, message_handler=message_handler) as client:
                    await client.initialize()
                    await client.list_tools()  # bind before the optional provider is ready
                    await asyncio.wait_for(instance.providers["oura"].ready.wait(), 10)
                    await asyncio.wait_for(changed.wait(), 10)
                    self.assertEqual(len((await client.list_tools()).tools), 12)
                    result = await client.call_tool("oura__echo", {"value": 9})
                    self.assertEqual(result.structuredContent["value"], 9)
                    result = await client.call_tool("oura__echo", {"value": "invalid"})
                    self.assertTrue(result.isError)
                    draft = await client.call_tool("metricbraid_device_draft", {"providers": ["oura"]})
                    self.assertFalse(json.loads(draft.content[0].text)["can_route"])
                    invalid = await client.call_tool("metricbraid_device_draft", {"providers": ["oura"], "confirmed": True})
                    self.assertTrue(invalid.isError)
                    await client.send_ping()
            finally:
                task.cancel()
                with suppress(asyncio.CancelledError):
                    await task

    async def test_existing_provider_commands_and_credential_isolation(self):
        env = {"METRICBRAID_OURA_ENABLED": "true", "METRICBRAID_GARMIN_ENABLED": "true",
               "OURA_CLIENT_ID": self.private, "OURA_CLIENT_SECRET": self.private,
               "METRICBRAID_UVX": "/selected/uvx", "METRICBRAID_NODE_BIN": "/selected/node", "PATH": "/base"}
        instance = gateway.Gateway(self.root, env=env)
        garmin = instance.providers["garmin"].parameters
        original = json.loads((REPO / ".mcp.json").read_text())["mcpServers"]["garmin"]
        self.assertEqual(garmin.args, original["args"])
        self.assertEqual(garmin.command, "/selected/uvx")
        self.assertFalse(any(key.startswith("OURA_") for key in garmin.env))
        oura = instance.providers["oura"].parameters
        self.assertEqual(oura.command, sys.executable)
        self.assertEqual(oura.args, [str(self.root / "scripts/oura_mcp_launch.py")])
        self.assertEqual(oura.env["OURA_CLIENT_SECRET"], self.private)
        self.assertEqual(oura.env["PATH"], "/selected/node" + os.pathsep + "/base")
        # Empty UI fields preserve an existing environment-based setup.
        env.update(METRICBRAID_OURA_CLIENT_ID="", METRICBRAID_OURA_CLIENT_SECRET="")
        inherited = gateway.Gateway(self.root, env=env).providers["oura"].parameters.env
        self.assertEqual(inherited["OURA_CLIENT_ID"], self.private)
        self.assertEqual(inherited["OURA_CLIENT_SECRET"], self.private)
        # Explicit UI values override only Oura, via the unchanged helper API.
        env.update(METRICBRAID_OURA_CLIENT_ID=self.private[::-1], METRICBRAID_OURA_CLIENT_SECRET=self.private[::-1])
        overridden = gateway.Gateway(self.root, env=env)
        self.assertEqual(overridden.providers["oura"].parameters.env["OURA_CLIENT_SECRET"], self.private[::-1])
        self.assertFalse(any(key.startswith(("OURA_", "METRICBRAID_"))
                             for key in overridden.providers["garmin"].parameters.env))

    async def test_real_gateway_stdio_handshake_framework_schema_errors_and_clean_exit(self):
        parameters = StdioServerParameters(command=sys.executable, args=[str(self.root / "gateway.py")],
                                          env={"METRICBRAID_OURA_ENABLED": "false", "METRICBRAID_GARMIN_ENABLED": "false"})
        with tempfile.TemporaryFile(mode="w+", dir=self.root) as diagnostics:
            async with stdio_client(parameters, errlog=diagnostics) as streams:
                async with ClientSession(*streams) as client:
                    initialized = await client.initialize()
                    self.assertIn("metricbraid_context", initialized.instructions)
                    tools = await client.list_tools()
                    self.assertEqual(len(tools.tools), 6)
                    document = (REPO / "docs/2026-12-08-deterministic-deduplication.md").read_text()
                    payload = json.loads(document.split("```json\n")[1].split("\n```")[0])
                    result = await client.call_tool("metricbraid_deduplicate", {"mode": "inspect", "records": payload["records"]})
                    self.assertFalse(result.isError)
                    self.assertEqual(len(json.loads(result.content[0].text)["candidate_pairs"]), 1)
                    result = await client.call_tool("metricbraid_deduplicate", payload)
                    self.assertFalse(result.isError)
                    self.assertEqual(json.loads(result.content[0].text)["event_count"], 1)
                    payload["groups"][0]["observations"][0]["value"] = 999
                    result = await client.call_tool("metricbraid_deduplicate", payload)
                    self.assertTrue(result.isError)
                    self.assertNotIn("999", result.content[0].text)
                    text, _ = await self.read_pages(client.call_tool, "metricbraid_reference", {"path": "CLAUDE.md"})
                    self.assertEqual(text, (REPO / "CLAUDE.md").read_text())
                    text, _ = await self.read_pages(client.call_tool, "metricbraid_context", {})
                    self.assertIn((REPO / gateway.FRAMEWORK).read_text(), text)
                    result = await client.call_tool("metricbraid_reference", {"path": "../manifest.json"})
                    self.assertTrue(result.isError)
                    await client.send_ping()
            diagnostics.seek(0)
            self.assertEqual(diagnostics.read(), "")

    async def test_manifest_launch_command_from_unrelated_directory(self):
        manifest = json.loads((self.root / "manifest.json").read_text())
        config = manifest["server"]["mcp_config"]
        env = {"UV_CACHE_DIR": str(REPO / "build/desktop/cache/uv"),
               "UV_PYTHON_INSTALL_DIR": str(REPO / "build/desktop/cache/python")}
        for key, value in config["env"].items():
            for name, field in manifest["user_config"].items():
                default = field.get("default", "")
                replacement = str(default).lower() if isinstance(default, bool) else str(default)
                value = value.replace("${user_config." + name + "}", replacement)
            env[key] = value
        parameters = StdioServerParameters(
            command=shutil.which(config["command"]),
            args=[value.replace("${__dirname}", str(self.root)) for value in config["args"]],
            env=env, cwd=str(REPO / "build/desktop"))
        with tempfile.TemporaryFile(mode="w+", dir=self.root) as diagnostics:
            async with stdio_client(parameters, errlog=diagnostics) as streams:
                async with ClientSession(*streams) as client:
                    await client.initialize()
                    result = await client.call_tool("metricbraid_status", {})
                    status = json.loads(result.content[0].text)
                    self.assertEqual(status["providers"], {"oura": "not selected", "garmin": "not selected"})
            diagnostics.seek(0)
            self.assertNotIn(self.private, diagnostics.read())

    async def test_device_draft_reads_only_requested_metadata_and_never_changes_registry(self):
        registry = self.root / "confirmed.yaml"
        registry.write_text("devices: []\nknown_defects: []\n")
        original = registry.read_bytes()
        instance = await self.connected({name: self.parameters() for name in ("oura", "garmin")},
                                        {"METRICBRAID_DEVICES_FILE": str(registry)})
        response = await instance.call("metricbraid_device_draft", {"providers": ["garmin"]})
        result = json.loads(response.content[0].text)
        self.assertFalse(result["can_route"])
        self.assertEqual([item["provider"] for item in result["candidates"]], ["garmin"])
        self.assertNotIn("fictional-serial", response.model_dump_json())
        self.assertEqual(registry.read_bytes(), original)
        garmin_stats = (await instance.call("garmin__stats", {})).structuredContent
        oura_stats = (await instance.call("oura__stats", {})).structuredContent
        self.assertEqual(garmin_stats["methods"], ["get_devices", "stats"])
        self.assertEqual(oura_stats["methods"], ["stats"])
        both = await instance.call("metricbraid_device_draft", {"providers": ["oura", "garmin"]})
        self.assertEqual(len(json.loads(both.content[0].text)["candidates"]), 2)
        self.assertEqual(registry.read_bytes(), original)

    async def test_device_draft_never_launches_unselected_sources_or_guesses_hardware(self):
        instance = await self.connected()
        response = await instance.call("metricbraid_device_draft", {"providers": ["oura"]})
        result = json.loads(response.content[0].text)
        self.assertEqual(result["candidates"], [])
        self.assertFalse(result["can_route"])
        self.assertIn("not selected", result["sources"]["oura"])
        self.assertTrue(all(provider.task is None for provider in instance.providers.values()))
        for requested in (None, [], ["other"], ["oura", "oura"], [{}]):
            invalid = await instance.call("metricbraid_device_draft", {"providers": requested})
            self.assertTrue(invalid.isError)

    async def test_partial_failed_or_empty_metadata_keeps_other_candidates_unconfirmed(self):
        for mode in ("error", "empty"):
            with self.subTest(mode=mode):
                parameters = self.parameters()
                parameters.env["TEST_METADATA_MODE"] = mode
                instance = await self.connected({"oura": parameters, "garmin": self.parameters()})
                response = await instance.call("metricbraid_device_draft", {"providers": ["oura", "garmin"]})
                result = json.loads(response.content[0].text)
                self.assertFalse(result["can_route"])
                self.assertEqual([item["provider"] for item in result["candidates"]], ["garmin"])
                self.assertIn("unavailable" if mode == "error" else "no candidates", result["sources"]["oura"])
                self.assertTrue(all(not item["confirmed"] for item in result["candidates"]))


if __name__ == "__main__":
    if sys.argv[1:] in (["--provider"], ["--provider-exit"]):
        asyncio.run(mock_provider(disconnect=sys.argv[1] == "--provider-exit"))
    else:
        unittest.main()
