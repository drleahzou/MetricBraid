# Claude Desktop quick start — local MCPB

Use the combined MetricBraid extension on **macOS**. It provides the unchanged
routing framework and evidence, plus optional Oura and Garmin tools through a
local gateway. Both providers start **off**. No wearable account is needed for
pasted observations. Windows has not been verified and is not advertised by
this bundle.

This route requires a Claude Desktop version supporting **MCPB v0.4 and its
UV runtime**. The host resolves Python 3.12 and the existing `mcp==1.30.0` SDK;
first launch can require network access. The small bundle does not vendor
Python or third-party packages. The [MCPB specification](https://github.com/modelcontextprotocol/mcpb/blob/main/MANIFEST.md#uv-runtime-v04)
documents this runtime mode.

## 1. Install the bundle

For this local review, build from the repository:

```bash
python3 scripts/build_desktop.py
```

The output is `build/desktop/metricbraid.mcpb`. No public download or release
has been created. Double-click that file, review the permissions and settings,
and install it. Alternatively, use **Settings → Extensions → Advanced
settings → Install Extension…** in Claude Desktop. See the
[official installation guide](https://claude.com/docs/connectors/building/mcpb#understand-how-users-install-your-mcpb).

Leave both providers disabled for a first local-data question. Leave the
Oura client credential overrides blank to retain the existing helper's
environment/cache resolution.

## 2. Confirm the framework is available

Ask:

> Verify my MetricBraid Desktop setup without fetching or analysing health
> data. Call `metricbraid_context` and read every page by following each returned
> `next` request until it is null, then call `metricbraid_status`. Confirm that
> you can read the operating rules, report the registry as absent or needing
> my confirmation, and report each provider's MCP connection state. Do not
> infer devices or connect unselected providers. Distinguish MCP readiness
> from account authorization and data availability.

The six `metricbraid_` tools should be available even when a selected
provider cannot launch. Provider startup can continue in the background; the
gateway announces tool-list changes when discovery completes. A provider that
exits becomes unavailable without waiting for a failed tool call. A transport
reported as ready does not prove the provider account can return records.

`metricbraid_context` returns the registry, entry file **and the entire canonical
routing framework** from `spec/2026-12-08-routing-framework.md` as bounded JSON
pages. Begin without a cursor. Each page contains `text`, `document`, `sha256`,
`start_byte`, `end_byte`, `total_bytes` and `next`. Follow the exact tool and
arguments in `next` until it is null; read **all** the text in contiguous byte
order from zero through `total_bytes`, with the same document and content hash.
The final page alone, page headers, a summary, or the small `CLAUDE.md` is
insufficient. `next: null` means end of this document, not proof of reading or
permission to route from an unconfirmed registry.

`metricbraid_reference` uses the same paging contract for each requested path.
Pages contain at most 8,000 UTF-8 content bytes and at most 16,000 bytes of JSON
text, including metadata and escaping. All original text is retained; no routing
rule is shortened or summarized. This avoids the observed large combined-response
truncation without requiring saved approval overrides or host-limit changes.

A missing, empty or changed full framework makes loading fail. Continuations
are bound to the document and its current contents, so a changed registry or
reference cannot silently mix snapshots. For an invalid/stale cursor, restart
that document without a cursor and read every page again. If any page is
unavailable, incomplete, changed or truncated, **stop analysis**; never fall back
to partial rules. Other hosts can impose smaller limits, so a page must still be
checked for completeness.

For activity records, `metricbraid_deduplicate` performs local interval
arithmetic and applies explicit event/channel decisions. Read the
[deduplication contract](2026-12-08-deterministic-deduplication.md) before use.
It never fetches records, chooses scientific routing, or establishes complete
daily coverage.

For a first question, paste the **fictional partial food log** from the
[README example](../README.md#try-a-pasted-observation--no-wearable-account-required),
then ask:

> Call `metricbraid_context`, read all pages, and apply Rule D to only this fictional example.
> What intake is logged, which source governs it, and what does it not
> establish? Preserve provenance and capture-method reliability. Do not
> connect live services or treat this as my health history.

## 3. Review and confirm a device draft before wearable analysis

If you want metadata discovery, first finish step 4 for only the providers you
use, then return here. No health observations are needed. Ask:

> Draft device candidates using `metricbraid_device_draft` for only the
> providers I explicitly select. Treat every candidate as unconfirmed. Ask
> which hardware I currently use and confirm capabilities, sensor placement,
> external monitors and preferences. Show the exact registry diff and wait
> for my explicit confirmation. Never analyse or route from the draft.

The tool accepts `providers` as a list containing `oura`, `garmin`, or both.
It calls only the selected providers' hardware metadata tools and never
enables a source. Retired devices and multiple rings remain candidates, not
automatic choices. Empty, unavailable or unrecognized metadata requires a
manual interview; local-only users can start manually without authentication.
It does not infer capability classes, sensor placement, monitor use or accuracy.

Use `metricbraid_reference` to read `devices.example.yaml` for a new registry.
Review/correct the proposed entries and the exact diff against your existing
private registry. Preserve its IDs, known defects, monitors and preferences
unless you explicitly approve changing them. Do not copy the incomplete
candidate snippet over the whole file. A correction needs a new review.

Only after confirming the completed proposal, save the reviewed changes to
your private `devices.yaml` and select its absolute path in **Your device
registry**. Apply settings and reconnect/reload as the host requires. The
gateway never writes or activates a registry, and metadata never establishes
current use without your confirmation. Missing or unconfirmed input must be
resolved before wearable analysis. Food logs alone need no wearable declaration.

## 4. Optional: connect a provider

Enable only providers you actually use. Existing prerequisites still apply:

- **Oura:** Node.js 18+ with `npx`. If Desktop cannot find them, select their
  directory in **Node executable directory**. The existing Python helper runs
  with the gateway's Python interpreter.
- **Garmin:** `uvx`; enter its absolute path in **uvx executable** if Desktop
  cannot find it. The original Git revision, Python 3.12 and MCP pin are used.

Ask `metricbraid_status` for the fully resolved terminal commands. Run them
yourself in a terminal, not through a chat tool:

- Oura: the existing `configure` and `login` commands, with the same registered
  application and redirect URI described in [`SETUP.md`](../SETUP.md).
- Garmin: the existing pinned `garmin-mcp-auth` command, including MFA when
  required.

Credentials, passwords, tokens and MFA codes must never be pasted into chat.
No new OAuth flow or credential migration is introduced. Oura tokens and saved
client credentials remain in the existing private home cache. Optional UI
client ID/secret overrides are marked sensitive, stored securely by the host,
and forwarded to Oura via environment variables. They do not populate a
terminal's environment; initial terminal login must use the same application's
credentials. Blank UI fields preserve existing environment overrides and the
helper's cache fallback.
The [host's security guidance](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop)
describes sensitive-setting storage.

After authentication, enable the provider and apply/reload the extension's
settings. If it was already selected but failed before login, call
`metricbraid_reconnect` for that provider. Managed Oura tokens still renew at
API request time without restarting. Environment or extension-setting changes
may require a host reconnect/restart, as before.

Provider tools are named `oura__…` and `garmin__…`; unusually long names get a
stable shortened suffix. Successful results and schemas are retained. Failed
calls are not retried or replaced with another source. Raw provider error
bodies and stderr are withheld to avoid recording credentials or observations;
use the safe status and setup actions. Only tools are relayed, not upstream
resources, prompts, sampling or elicitation.

When you explicitly want a live check, request one small record from each
selected provider without interpretation. That is separate from setup
verification and was **not** performed for the offline bundle tests.

## Safety, privacy and updates

The unchanged framework still governs every answer. Routing does not make
consumer measurements clinical-grade. This is not medical advice or a
diagnostic instrument. Keep absent, stale, provisional and device-specific
evidence explicit, preserve unresolved conflicts, and use a clinician for
symptoms, diagnoses and medication decisions.

The gateway runs locally, but records and files given to Claude can still be
sent to its model. Review the host's data handling. Keep personal exports,
registries and credentials out of Git; an ignored local folder is not an
inference privacy guarantee. No account or personal observations are included
in the archive.

Privately distributed bundles require manual installation of each update.
Installing this MCPB does not install the Claude Code plugin or its init
command, and does not configure Codex or publish anything to a directory.

## Maintainer verification

The builder uses explicit source paths and tracked framework files, retains
the original provider definitions and helper bytes, rejects edited or active
device templates, and produces a deterministic archive. Generated bundles,
test scratch space and development caches stay under ignored `build/desktop/`.

```bash
UV_CACHE_DIR="$PWD/build/desktop/cache/uv" \
UV_PYTHON_INSTALL_DIR="$PWD/build/desktop/cache/python" \
uv run --no-project --python 3.12 --with mcp==1.30.0 \
  python -W error::ResourceWarning -m unittest discover -s desktop -p test_gateway.py -v
python3 scripts/build_desktop.py
python3 scripts/build_desktop.py --check
```

The gateway uses the pinned SDK's request-ID allocation to forward
cancellation and receive-loop completion to observe transport closure. These
compatibility boundaries have real-transport regression tests and must be
rechecked before any future SDK change. MCPB CLI installation
is not required to build; the ZIP format and official JSON schema can be
checked independently. Native Desktop installation, settings UI/keychain
behavior and real-account API access still require manual verification.
