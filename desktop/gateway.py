"""Local packaging gateway. Routing remains in the unchanged framework."""

import asyncio
from contextlib import asynccontextmanager, suppress
from datetime import timedelta
import hashlib
import json
import logging
import os
from pathlib import Path
import shlex
import sys

import anyio
import deduplication
from mcp import ClientSession, StdioServerParameters, types
from mcp.client.stdio import stdio_client
from mcp.server import NotificationOptions, Server
from mcp.server.stdio import stdio_server
from mcp.shared.exceptions import McpError

from device_draft import METADATA_TOOLS, candidates_from_metadata, draft_result

ROOT = Path(__file__).resolve().parent
FRAMEWORK = "spec/2026-12-08-routing-framework.md"
INSTRUCTIONS = (
    "Before analysing observations, call metricbraid_context to read the configured "
    "device registry, entry file and complete canonical MetricBraid framework. "
    "If that full reference is unavailable, stop analysis; never route from the entry file alone. "
    "Read relevant dossiers with "
    "metricbraid_reference. Hardware must be user-declared, never inferred from tools. "
    "During setup, metricbraid_device_draft may suggest candidates from explicitly selected "
    "providers; these are unconfirmed and must never be routed or written as active configuration. "
    "Check metricbraid_status and disclose unavailable configured sources before analysis; "
    "never silently substitute data. Provider prefixes change tool names only. "
    "Preserve separate routing and measurement confidence, provenance and unresolved "
    "conflicts; apply the deduplication rules. Use metricbraid_deduplicate to inspect "
    "candidate intervals, then apply your explicit event and channel decisions. "
    "The tool does not verify device declarations, scientific routing or complete-day coverage. "
    "Nothing here is a diagnostic instrument or medical advice."
)


def text_result(text, *, error=False):
    return types.CallToolResult(content=[types.TextContent(type="text", text=text)], isError=error)


def proxy_name(provider, name):
    value = f"{provider}__{name}"
    if len(value) > 64:
        value = value[:51] + "_" + hashlib.sha256(value.encode()).hexdigest()[:12]
    return value


class ProviderSession(ClientSession):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.closed = asyncio.Event()

    async def _receive_loop(self):
        # SDK 1.30.0 ends its receive loop on EOF without notifying the owner
        # of the session context. Surface that lifecycle event without polling
        # the provider or fetching any data.
        try:
            await super()._receive_loop()
        finally:
            self.closed.set()

    async def send_request(self, *args, **kwargs):
        # SDK 1.30.0 allocates this ID before its first await, but does not
        # forward caller cancellation. Keep this small compatibility boundary
        # covered by the real-transport cancellation test and the exact pin.
        request_id = self._request_id
        try:
            return await super().send_request(*args, **kwargs)
        except (asyncio.CancelledError, McpError) as error:
            if isinstance(error, asyncio.CancelledError) or error.error.code == 408:
                with anyio.move_on_after(1, shield=True):
                    with suppress(Exception):
                        await self.send_notification(types.ClientNotification(
                            types.CancelledNotification(params=types.CancelledNotificationParams(
                                requestId=request_id, reason="Caller cancelled or timed out"))))
            raise


class Provider:
    """Own each SDK transport and its cancel scopes in one background task."""

    def __init__(self, name, parameters, changed):
        self.name, self.parameters, self.changed = name, parameters, changed
        self.state = "not selected" if parameters is None else "connecting"
        self.session = None
        self.catalog = {}
        self.ready = asyncio.Event()
        self.stop_event = asyncio.Event()
        self.task = None
        self.lock = asyncio.Lock()

    async def run(self):
        try:
            # Provider diagnostics can contain credentials or raw observations.
            # Keep them off both the MCP transport and Desktop's server logs.
            with open(os.devnull, "w") as diagnostics:
                async with stdio_client(self.parameters, errlog=diagnostics) as streams:
                    async with ProviderSession(*streams, read_timeout_seconds=timedelta(seconds=120)) as session:
                        async with asyncio.timeout(120):
                            await session.initialize()
                            catalog, cursor, seen = {}, None, set()
                            while True:
                                page = await session.list_tools(cursor=cursor)
                                for tool in page.tools:
                                    name = proxy_name(self.name, tool.name)
                                    if name in catalog:
                                        raise ValueError("Duplicate upstream tool name")
                                    catalog[name] = (tool.name, tool.model_copy(update={"name": name}))
                                cursor = page.nextCursor
                                if not cursor:
                                    break
                                if cursor in seen or len(seen) >= 100:
                                    raise ValueError("Invalid upstream pagination")
                                seen.add(cursor)
                        self.session, self.catalog, self.state = session, catalog, "ready"
                        self.ready.set()
                        await self.changed()
                        closed = asyncio.create_task(session.closed.wait())
                        stopped = asyncio.create_task(self.stop_event.wait())
                        try:
                            await asyncio.wait((closed, stopped), return_when=asyncio.FIRST_COMPLETED)
                            # Report closure before SDK/process cleanup, which
                            # may need time to terminate an unresponsive child.
                            self.session, self.state = None, "unavailable"
                        finally:
                            closed.cancel()
                            stopped.cancel()
                            await asyncio.gather(closed, stopped, return_exceptions=True)
        except Exception:
            self.state = "unavailable"
        finally:
            self.session = None
            if self.state == "ready":
                self.state = "unavailable"
            self.ready.set()

    def start(self):
        if self.parameters is not None:
            self.task = asyncio.create_task(self.run())

    async def close(self):
        if self.task is not None:
            self.stop_event.set()
            try:
                await asyncio.wait_for(asyncio.shield(self.task), timeout=6)
            except TimeoutError:
                self.task.cancel()
            finally:
                with suppress(asyncio.CancelledError):
                    await self.task

    async def reconnect(self):
        async with self.lock:
            if self.parameters is None:
                return
            if self.state == "connecting":
                await self.ready.wait()
                return
            await self.close()
            self.ready, self.stop_event = asyncio.Event(), asyncio.Event()
            self.state = "connecting"
            self.start()
            await self.ready.wait()


class Gateway:
    def __init__(self, root=ROOT, env=None, parameters=None):
        self.root = Path(root)
        self.env = dict(os.environ if env is None else env)
        self.index = json.loads((self.root / "references.json").read_text())
        self.manifest = json.loads((self.root / "manifest.json").read_text())
        self.client = None
        configs = self.provider_parameters() if parameters is None else parameters
        self.providers = {name: Provider(name, configs.get(name), self.changed) for name in ("oura", "garmin")}

    def provider_parameters(self):
        definitions = json.loads((self.root / "providers.json").read_text())["mcpServers"]
        configs = {}
        for name, definition in definitions.items():
            if self.env.get(f"METRICBRAID_{name.upper()}_ENABLED", "false").lower() != "true":
                continue
            env = {key: value for key, value in self.env.items() if not key.startswith("METRICBRAID_")}
            if name == "garmin":
                env = {key: value for key, value in env.items() if not key.startswith("OURA_")}
                command = self.env.get("METRICBRAID_UVX") or definition["command"]
                args = definition["args"]
            else:
                command = sys.executable
                args = [str(self.root / "scripts/oura_mcp_launch.py")]
                # Blank Desktop settings must not erase existing environment
                # overrides. Nonempty UI settings use the helper's existing
                # environment interface, without changing its cache or logic.
                for field in ("OURA_CLIENT_ID", "OURA_CLIENT_SECRET"):
                    override = self.env.get("METRICBRAID_" + field)
                    if override:
                        env[field] = override
                node_bin = self.env.get("METRICBRAID_NODE_BIN")
                if node_bin:
                    env["PATH"] = node_bin + os.pathsep + env.get("PATH", os.defpath)
            configs[name] = StdioServerParameters(command=command, args=args, env=env, cwd=str(self.root))
        return configs

    async def changed(self):
        if self.client is not None:
            with suppress(Exception):
                await self.client.send_tool_list_changed()

    async def start(self):
        for provider in self.providers.values():
            provider.start()

    async def close(self):
        await asyncio.gather(*(provider.close() for provider in self.providers.values()))

    def reference(self, name):
        if name not in self.index:
            raise ValueError("Reference not in the bundled index")
        framework = (self.root / "framework").resolve()
        path = (framework / name).resolve()
        if not path.is_relative_to(framework) or not path.is_file():
            raise ValueError("Reference unavailable")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != self.index[name]:
            raise ValueError("Bundled reference changed; rebuild or reinstall the bundle")
        return data.decode("utf-8")

    def registry(self):
        name = self.env.get("METRICBRAID_DEVICES_FILE")
        if not name:
            return ("No device registry configured. Do not infer hardware or route wearable data. "
                    "Ask the user for their confirmed registry. Self-reported intake alone "
                    "requires no wearable declaration; the fictional example may use an empty registry.")
        path = Path(name).expanduser()
        if path.suffix.lower() not in (".yaml", ".yml") or not path.is_absolute():
            raise ValueError("Select an absolute path to your confirmed YAML device registry in extension settings")
        try:
            with path.open("rb") as source:
                data = source.read(1024 * 1024 + 1)
            if len(data) > 1024 * 1024:
                raise ValueError
            return f"User-selected registry: {path.name}\n" + data.decode("utf-8")
        except (OSError, ValueError):
            raise ValueError("Cannot read the configured YAML registry; check the selected file and its size") from None

    def status(self):
        helper = str(self.root / "scripts/oura_auth.py")
        definition = json.loads((self.root / "providers.json").read_text())["mcpServers"]["garmin"]
        auth_command = [self.env.get("METRICBRAID_UVX") or definition["command"],
                        *definition["args"][:-1], "garmin-mcp-auth"]
        return {
            "connection_scope": "States describe MCP initialization, not account authorization or data availability.",
            "registry": "selected; read and confirm before routing" if self.env.get("METRICBRAID_DEVICES_FILE") else "not configured",
            "providers": {name: provider.state for name, provider in self.providers.items()},
            "next_steps": {
                "oura": {
                    "configure": shlex.join([sys.executable, helper, "configure"]),
                    "login": shlex.join([sys.executable, helper, "login"]),
                    "note": ("Run in your own terminal, never in chat. Uses the existing private cache "
                             "and browser consent. Desktop overrides are not inherited by terminals. "
                             "Then reconnect Oura.")
                },
                "garmin": {"login": shlex.join(auth_command),
                           "note": "Run in your own terminal; credentials and MFA stay there. Then reconnect Garmin."},
                "missing_sources": "Disclose every unavailable configured source before analysis. Do not substitute or infer observations."
            },
            "references": sorted(self.index),
        }

    def local_tools(self):
        empty = {"type": "object", "properties": {}, "additionalProperties": False}
        return [
            types.Tool(
                name="metricbraid_deduplicate",
                description=("Local activity deduplication: inspect buffered candidate pairs first, then collapse "
                             "an explicit event plan with channel-specific routed observations. Read "
                             "docs/2026-12-08-deterministic-deduplication.md with metricbraid_reference. "
                             "No provider requests, file writes, automatic event judgments or daily-total claims."),
                inputSchema=deduplication.INPUT_SCHEMA,
                annotations=types.ToolAnnotations(readOnlyHint=True, openWorldHint=False)),
            types.Tool(
                name="metricbraid_context",
                description=("Read the user-selected registry and canonical operating rules before "
                             "analysis; no device detection or file writes."),
                inputSchema=empty),
            types.Tool(
                name="metricbraid_reference",
                description="Read an unchanged bundled framework, evidence, specification, template, or setup file.",
                inputSchema={"type": "object", "properties": {"path": {"type": "string", "enum": sorted(self.index)}},
                             "required": ["path"], "additionalProperties": False}),
            types.Tool(
                name="metricbraid_device_draft",
                description=("Only when the user requests setup discovery: read device/ring metadata "
                             "from the explicitly requested, selected providers and propose unconfirmed "
                             "candidates. No health observations, capability inference or registry writes."),
                annotations=types.ToolAnnotations(readOnlyHint=True, destructiveHint=False),
                inputSchema={"type": "object", "properties": {"providers": {
                    "type": "array", "items": {"type": "string", "enum": ["oura", "garmin"]},
                    "minItems": 1, "maxItems": 2, "uniqueItems": True}},
                    "required": ["providers"], "additionalProperties": False}),
            types.Tool(
                name="metricbraid_status",
                description=("Report provider selection, connection state and setup actions. "
                             "Does not fetch health data or prove registry confirmation."),
                inputSchema=empty),
            types.Tool(
                name="metricbraid_reconnect",
                description=("Reconnect one selected provider after its existing authentication steps. "
                             "Does not retry a prior tool call or change provider selection."),
                inputSchema={"type": "object", "properties": {"provider": {"type": "string", "enum": ["oura", "garmin"]}},
                             "required": ["provider"], "additionalProperties": False}),
        ]

    async def device_draft(self, requested):
        if (not isinstance(requested, list) or not requested or len(requested) > 2
                or any(not isinstance(name, str) or name not in METADATA_TOOLS for name in requested)
                or len(set(requested)) != len(requested)):
            return text_result("Explicitly select Oura and/or Garmin metadata sources for this draft.", error=True)
        candidates, sources = [], {}
        for name in requested:
            provider = self.providers[name]
            tool_name = proxy_name(name, METADATA_TOOLS[name])
            if provider.parameters is None:
                sources[name] = "not selected; use manual declarations or explicitly enable this provider"
                continue
            if provider.state != "ready" or tool_name not in provider.catalog:
                sources[name] = "unavailable; no hardware inferred, use manual declarations or finish setup"
                continue
            # The allowlist contains hardware metadata only. Never fall back to
            # personal_info, observations, activity history or another server.
            result = await self.call(tool_name, {})
            if result.isError:
                sources[name] = "metadata request failed; use manual declarations, no hardware inferred"
                continue
            payload = result.structuredContent
            if payload is None:
                payload = "\n".join(item.text for item in result.content if isinstance(item, types.TextContent))
            try:
                found = candidates_from_metadata(name, payload)
            except (ValueError, TypeError):
                sources[name] = "metadata format unavailable; use manual declarations, no hardware inferred"
                continue
            candidates.extend(found)
            sources[name] = "candidates only; user confirmation required" if found else "no candidates; ask the user, do not remove existing devices"
        return text_result(json.dumps(draft_result(candidates, sources), indent=2, ensure_ascii=False))

    async def call(self, name, arguments, progress=None, meta=None):
        try:
            if name == "metricbraid_deduplicate":
                try:
                    self.reference("spec/routed-observation.schema.json")
                    return text_result(json.dumps(deduplication.run(arguments), allow_nan=False))
                except deduplication.DeduplicationError as error:
                    return text_result(str(error), error=True)
            if name == "metricbraid_context":
                try:
                    registry = self.registry()
                except ValueError as error:
                    registry = f"Registry unavailable: {error}. Do not route wearable data."
                entry = self.reference("CLAUDE.md")
                framework = self.reference(FRAMEWORK)
                return text_result(registry + "\n\n# Project entry file\n\n" + entry
                                   + "\n\n# Complete canonical operating rules\n\n" + framework)
            if name == "metricbraid_reference":
                return text_result(self.reference(arguments["path"]))
            if name == "metricbraid_status":
                return text_result(json.dumps(self.status(), indent=2))
            if name == "metricbraid_device_draft":
                return await self.device_draft(arguments.get("providers"))
            if name == "metricbraid_reconnect":
                provider = self.providers[arguments["provider"]]
                if provider.parameters is None:
                    return text_result("Provider not selected. Enable it explicitly in extension settings if you use it.", error=True)
                await provider.reconnect()
                await self.changed()
                return text_result(json.dumps(self.status(), indent=2))
            for provider in self.providers.values():
                if name not in provider.catalog:
                    continue
                if provider.session is None or provider.state != "ready":
                    return text_result(
                        f"{provider.name} is unavailable. Check metricbraid_status; do not substitute another source.",
                        error=True)
                try:
                    # A single upstream call: no API retries, averaging, routing,
                    # argument rewriting, or loss of structured/mixed content.
                    session = provider.session
                    result = await session.call_tool(provider.catalog[name][0], arguments,
                                                     progress_callback=progress, meta=meta)
                    if result.isError:
                        return text_result(
                            f"{provider.name} reported a tool error. Check setup and the request; "
                            "no retry or alternate source was used. Raw provider error bodies are withheld.",
                            error=True)
                    return result
                except Exception:
                    # A delayed failure from the old session must not mark a
                    # concurrently reconnected transport unavailable.
                    if provider.session is session:
                        provider.state = "unavailable"
                    return text_result(
                        f"{provider.name} request failed. Check setup and reconnect if needed; "
                        "no retry or alternate source was used.", error=True)
            return text_result("Unknown or unavailable tool. Check metricbraid_status and refresh the tool list.", error=True)
        except (KeyError, OSError, ValueError):
            return text_result("Reference or configuration unavailable. Check extension settings and reinstall if bundled references changed.", error=True)


def create_server(gateway):
    @asynccontextmanager
    async def lifespan(server):
        await gateway.start()
        try:
            yield gateway
        finally:
            await gateway.close()

    server = Server("metricbraid", version=gateway.manifest["version"], instructions=INSTRUCTIONS, lifespan=lifespan)

    @server.list_tools()
    async def list_tools():
        gateway.client = server.request_context.session
        tools = gateway.local_tools()
        for provider in gateway.providers.values():
            tools.extend(tool for _, tool in provider.catalog.values())
        return tools

    @server.call_tool()
    async def call_tool(name, arguments):
        context = server.request_context
        gateway.client = context.session
        meta = context.meta.model_dump(by_alias=True, exclude_none=True) if context.meta else None
        token = context.meta.progressToken if context.meta else None

        async def progress(value, total, message):
            await context.session.send_progress_notification(token, value, total, message)

        return await gateway.call(name, arguments, progress if token is not None else None, meta)

    return server


async def main():
    server = create_server(Gateway())
    async with stdio_server() as streams:
        await server.run(*streams, server.create_initialization_options(
            notification_options=NotificationOptions(tools_changed=True)))


if __name__ == "__main__":
    # Upstream SDK log records can include malformed transport payloads. Status
    # tools give safe diagnostics; never persist these payloads in host logs.
    logging.disable(logging.CRITICAL)
    try:
        asyncio.run(main())
    except (Exception, KeyboardInterrupt):
        print("MetricBraid gateway stopped. Check extension settings and the desktop quick start.", file=sys.stderr)
        sys.exit(1)
