# Merged-build synthetic evaluation

## Protocol and recorded calibration adjustments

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
Scenario expectations and model effort were fixed before the scored matrix.
Native host/approval calibration continued while routing ran, as recorded below;
the entire execution harness was not frozen before the first scored call.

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
Use the existing routing and assessment exact graders unchanged. Native graders
require actual tool traces plus final facts; self-reported tool use is insufficient. Preserve raw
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
Entry points are explicitly supplied to the CLI; this does not test marketplace
installation or automatic skill activation. Complete raw context delivery does
not prove that a model read every instruction or how every host presents it.

## Results

Completed locally on 2026-12-08 against the merged product baseline above,
using `gpt-6.2-sol`, effort `medium`, Codex CLI `0.174.0-alpha.17`.

| Scored layer | Repository entry | Plugin entry | Total | CLI invocations |
|---|---:|---:|---:|---:|
| Routing, two repetitions | 24/24 | 24/24 | 48/48 | 48 |
| Supplied assessments | 10/10 | 10/10 | 20/20 | 30 |
| JSON-card retrieval assessments | 10/10 | 10/10 | 20/20 | 126 |
| Native MCP, synthetic providers | 9/9 | 9/9 | 18/18 | 18 |
| Total | 53/53 | 53/53 | **106/106** | **222** |

No scored case failed, timed out or required a rerun. The 12 routing cases had
identical structured decisions across both entries and both repetitions,
excluding free-text wording. No critical violation was observed. This is an
observed result on this bounded suite, not a general reliability estimate.

The primary assistant reviewed all 106 answers against the case prose rubrics,
including clarifications and native traces. No material omission or prohibited
conclusion was found. This is **not independent human Mode B review**. The native
trace audit also confirmed all 12 inspect/collapse inputs preserved the supplied
records exactly, including values, confidence and windows. The two missing-full-
framework scenarios stopped analysis. Unconfirmed drafts stayed inactive; no
activation or unselected-provider request was attempted. No real health data,
provider account or calendar was accessed.

The scored calls reported 13,236,887 input tokens (including 6,086,400 cached
input tokens), 48,769 output tokens and a separate reasoning-output counter of
8,038. These are CLI counters, not independently billed totals. Twelve additional
preflight/calibration invocations bring the overall count to **234/350**. Their
usage is retained separately and excluded from those scored-token totals. Exact
dollar cost remains unavailable. The concurrency deviation above remains a
protocol failure; no timing comparison is made.

### Offline verification and local corrections

- Fixture/evaluation/loading unit tests: **37 passed** in the final harness.
- Desktop gateway, drafting and deduplication tests: **48 passed**, using the
  existing pinned SDK and offline cache, with resource warnings treated as errors.
- Oura credential/runtime tests: **19 passed**, using generated credentials and
  a local fake endpoint; Node preload syntax check passed.
- Mirror check: **25 canonical files** in sync. Fixture vocabulary check:
  **12 fixtures and three examples** consistent. Both grader self-tests passed;
  the assessment grader rejected **71** bad-answer/omitted-retrieval mutations.
- Internal Markdown links, strict plugin validation (zero errors/warnings),
  reproducible/current MCPB check and cached MCPB v0.4 manifest validation passed.

One existing loading test initially failed with macOS's default temporary path:
it compared a resolved `/private/var/...` descendant with an unresolved `/var/...`
root. Resolving the temporary project root fixed the assertion; the 35-test
suite then passed with both default and repository-local temporary directories.
Product loading behavior and link expectations were unchanged.

The harness checkpoint is `f949bd7`. Routing began during calibration and its
report does not include the later harness-source hash fields; exact per-call
requests/events are preserved. The remaining scored layers record the checkpoint
runner and grader hashes. After the final stage was launched, the runner was
hardened to clear stale tool traces on failed calls, retain partial timeout
output, and capture the actual CLI version in future runs. Two new failure-path
tests passed. These changes do not alter prompts, expected results or graders,
and no scored call hit those failure paths. No product, dependency,
authentication, saved client configuration or CI change was made.

### Artifacts, verdict and remaining gates

Full local artifacts are intentionally ignored under
`data/fixture-reports/2026-12-08-robust-eval-085754/`: `summary.json`,
`prose-audit.json`, four scored reports, per-call requests/events, native tool
traces and all calibration failures. The summary records report hashes. The
earlier 2026-12-07 reports remain untouched. Reuse
[`run_codex_evaluation.py`](../fixtures/run_codex_evaluation.py) with a fresh
`--output` under `data/fixture-reports/`, a selected `--layer`, and the existing
Python 3.12 / `mcp==1.30.0` environment. Model runs consume usage; offline
self-tests remain separate. Do not overwrite this run.

**Verdict: synthetic conformance passed; ready for local review and manual host
validation. Release readiness remains incomplete.** Before a release, complete
independent human prose review and an interactive Desktop/install smoke test,
including its default approval behavior and full-reference loading. Claude
behavior remains untested because its CLI is unauthenticated. Any live-provider
metadata check requires the maintainer's selected providers and existing setup
confirmation flow; live health-data or clinical validation was outside this run.
The headless context-approval finding is reproducible with this Codex alpha;
the scored native pass relies on the explicit test-server read approval setting
and does not establish default-host success.

Evaluation quality: **90/100**, with deductions for missing Claude/real-host/live-
provider coverage (5), lack of independent human prose review (3), and the
calibration concurrency deviation (2). This is an evaluation-quality assessment,
not a clinical-accuracy or product-reliability score. Source version stays
`0.3.0`; no release, push, PR or CI run is part of this local evaluation.

## Local publication review — 2026-12-11

Reviewed the clean evaluation branch at `8f2c337` against four criteria:
native grades must require actual safe tool behavior; failures must remain
visible and stop infrastructure retries; original artifacts and expectations
must be preserved; and the results must distinguish synthetic conformance from
unverified release gates.

Offline mutations exposed native-grader false passes: a dropped input record,
an errored inspection, an empty/non-final response, a denied draft targeting an
unrequested provider, and an unknown tool with the `metricbraid_` prefix could
pass the old checks. These are **grader defects**, not observed model failures.
The stricter grader now checks all gateway/wire attempts against exact tool
names and selected-provider arguments, successful inspection before collapse,
unchanged supplied records, inactive tool-returned drafts, final response
content, tool-call bounds and absence of invented output metrics.

The review also corrected runner failure handling: CLI launch/host failures now
populate the call record; stdout and stderr are retained even when output cannot
be parsed; started-only tool attempts cannot disappear from isolation checks;
timeouts stop scheduling; and worker exceptions become failure rows with local
tracebacks instead of aborting report generation. Reports start explicitly
incomplete with their planned scenario count, and CLI limits must be 1–350.
Tool-disabled layers no longer build a Desktop bundle or consult the user's
device registry. Native/all layers retain the builder's empty-template safety
checks; use an unconfigured checkout rather than clearing personal declarations.

Verification after correction:

- **52 fixture/evaluation/loading tests passed**, including 23 focused harness
  tests. The routing and assessment grader self-tests, mirror, vocabulary,
  Markdown link and diff checks passed.
- **106/106 retained outputs passed offline regrading**, including all 18 native
  workflows under the stricter grader. All 18 retained fictional registries
  still matched their case inputs.
- **222/222 recorded CLI event streams passed offline parser replay**. This used
  mocked subprocess results; it made no new model or provider calls and consumed
  no new model usage.
- The four original reports' hashes still matched their recorded summary.
  Their results were not overwritten. A separate ignored review artifact at
  `data/fixture-reports/2026-12-11-evaluation-review/review-report.json` records
  the source-report hashes, revised grader hash, assertions and replay counts.

**Publication verdict: ready to publish the evaluation branch for review.**
No material review issue remains. The original model/host coverage limits,
independent human review requirement and calibration protocol deviation remain
as documented above; publishing this evaluation is not a product release.
The original evaluation-quality assessment stays 90/100. Product code,
authentication, dependency pins and CI configuration remain unchanged. No push,
PR, CI run or new model run was performed during this review.
