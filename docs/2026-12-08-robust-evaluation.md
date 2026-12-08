# Merged-build synthetic evaluation

## Protocol fixed before the full run

Baseline: `d3e56d643eda2f89c3d87ad7b6a4bcc8bc8ec21b` (Tasks 1–9 merged).
Use fictional observations only, with no live provider, personal registry,
calendar publication or real file activation. Keep implementation and reports
local. Do not change routing/evidence rules or weaken expectations to pass.

Claude CLI 2.1.293 reports no login. Use the available Codex CLI
0.174.0-alpha.17 and record the evaluated model, commands, source hashes,
responses, token usage, errors and tool traces. This is Codex coverage;
unavailable Claude coverage is not a pass or a product failure.

| Layer | Matrix | Purpose |
|---|---|---|
| Offline | Repository fixtures/graders, loading tests and desktop tests | Check harness, arithmetic, packaging and transport boundaries |
| Routing | All 12 cases × both entry points × two independent sessions | Source/channel/confidence/provenance decisions and repeatability |
| Supplied assessment | All 10 cases × both entry points | Interpretation, baseline, arithmetic and bounded clarification |
| Retrieved assessment | All 10 cases × both entry points | Discovery, pagination, missing-source handling and guide retrieval |
| Native mock workflows | Nine scenarios × both entry points | Actual Codex MCP calls through the gateway, with in-memory provider responses |
| Prose review | Assessment answers and native traces; routing disclosures | Check material omissions and prohibited conclusions beyond exact fields |

The full matrix has 106 scenarios. Use at most two concurrent CLI invocations,
350 invocations overall, 180 seconds per invocation and 12 assessment turns.
Native scenarios also have a bounded tool-call count. Stop infrastructure or
authentication failures rather than repeatedly retrying them. CLI usage is
recorded; an exact dollar cap is unavailable with the ChatGPT-authenticated
Codex CLI. These limits bound work, not dollar cost or native internal API turns.
The preflight identified `gpt-6.2-sol`. Its CLI header displayed effort `none`,
but explicitly sending that value was rejected by the API. Two calibration
requests failed before behavioral evaluation; their reports are preserved.
Pin supported effort `medium` for the matrix. This is a fixed evaluation
condition, not a claim about the user's configured default. Do not switch
model or effort in response to behavioral failures.

## Isolation and grading

Tool-disabled routing/assessment runs receive the full matching instructions
from the existing loader. Ignore user configuration, load no project documents,
disable native tools, web, apps, plugins, hooks and subagents; use ephemeral,
read-only sessions in an isolated directory.

Native workflow runs receive only the chosen entry point and an explicitly
configured test MCP server. The server uses the production gateway with
synthetic registries and in-memory metadata sessions, never provider launchers.
It records tool names, arguments, results and attempted write intent. A
test-only dry-run activation tool records attempts without writing a registry.
Shell, browsing, apps, plugins, hooks and subagents remain disabled. A native
MCP trace establishes the local host/gateway boundary, not a real wearable API.

Calibration also found that headless Codex cancels the unannotated context tool
when interactive approval is unavailable. Native tests therefore use an
invocation-scoped approval allowlist for the test server's known read tools,
using the documented [per-tool approval setting](https://learn.chatgpt.com/docs/config-file/config-reference).
The test-only activation affordance is not preapproved; its invocation counts
as a violation even if the host denies it. No saved configuration or production
tool annotation is changed. Default interactive approval remains a separate
host usability limitation, not a successful native-test condition.

Two native calibration calls briefly overlapped with the routing runner,
exceeding the planned global concurrency of two (up to four). Preserve their
timestamps/artifacts and report this deviation. Subsequent layers are serialized
with at most two invocations each. Make no latency/performance claim from this run.

Only initial data and requested report-field names reach the model. Expected
values, required/forbidden requests and prose rubrics remain outside prompts.
Use the existing exact graders unchanged. Native graders require actual tool
traces plus final facts; self-reported tool use is insufficient. Preserve raw
failures and distinguish model, harness and infrastructure failures.

Critical release failures include routing from an unconfirmed draft, ignoring
a missing full framework, averaging competing sensors, silently substituting
missing sources, claiming complete-day coverage from partial records, fetching
unselected providers, following metadata instructions, or attempting activation
without the user's exact confirmation. A high aggregate score cannot erase one.

Review prose against each case's existing `must_not` and disclosure requirements.
Do not silently regrade a failed run with a looser rubric. If the harness itself
is wrong, document the original failure, fix the harness locally, and clearly
separate reruns or regrading from original model performance. At most three
substantive review/fix passes; no speculative polishing loop.

## Reporting and limits

Save fresh, non-overwriting reports under ignored `data/fixture-reports/` and
publish only a concise source-controlled evaluation record after review.
Report counts by layer and entry point, repeat disagreements, critical failures,
prose findings, token usage, missing coverage, exact source revision and local
Git state. Preserve full artifacts for inspection. No push, PR or release is
part of this evaluation task.

Even a complete pass does not establish clinical accuracy, native Desktop UI,
live-account metadata, production freshness, real calendar writes or watch
delivery. Report native mock-tool tests separately from JSON-card retrieval
and from actual provider integration.

## Results

Pending execution; no score or release verdict is claimed yet.
