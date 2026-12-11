# Routing fixtures

Twelve adversarial cases with stated expected outcomes, in
[`routing-cases.json`](routing-cases.json).

MetricBraid's behaviour lives in prose that an assistant reads, so a prompt
edit or a model change can silently loosen a rule with nothing failing. These
fixtures are the regression surface: each one names a configuration, the
candidate records, and what the routed outcome has to be — including which
cases the system is supposed to refuse.

They are **behavioural expectations, not unit tests of code** — the subject
under test is an assistant reading a spec, not a function. So they run in two
modes: [Mode A](#running-them--mode-a-structured) grades the routing decision
deterministically and is scripted, and [Mode B](#running-them--mode-b-prose)
grades the prose a person actually reads and is still done by hand.

Task 6 also supplies [offline function tests](../desktop/test_deduplication.py)
for the deterministic arithmetic/provenance part of four existing cases:
recorded/detected absorption, recorded channel splits, shifted within-source
duplicates and close separate bouts. These compare the output contract with
the fixture expectations; event and routing judgments remain explicitly
supplied test inputs. They do not replace either model evaluation mode.
See the [local tool contract](../docs/2026-12-08-deterministic-deduplication.md)
for the CLI, gateway interface and limits.

## Check your checkout

Start with these **free, offline checks** from the repository root. They need
Python 3 and the full checkout, including `fixtures/`; an installed plugin or
Desktop bundle alone does not contain this runner.

```bash
python3 scripts/sync_plugin.py --check
python3 fixtures/check_fixtures.py
python3 fixtures/run_fixtures.py --self-test
```

All three should exit 0 and print `OK`. They check generated-file consistency,
fixture vocabulary/invariants, and whether the grader accepts the expectations
and rejects mutations. No model or provider is called and no personal data is
needed. **An offline pass does not show that your AI follows the rules.**

Choose the next check according to the question you want answered:

| Question | Check | What a pass does not establish |
|---|---|---|
| Are this checkout's fixtures and grader coherent? | The offline commands above | Model adherence or measurement accuracy |
| Does a model return the expected structured routing decisions? | [Mode A](#running-them--mode-a-structured), optionally `--spec both` | Readable disclosures, installed-plugin activation or native tools |
| Does the answer disclose limits and avoid the prohibited conclusions? | [Mode B](#running-them--mode-b-prose), reviewed by a person | Provider availability, freshness or clinical validity |
| Is my actual host/plugin connected and configured? | Your [setup guide's verification prompt](../README.md#choose-your-setup) | General conformance across every fixture or clinical accuracy |

Mode A uses the installed Claude CLI with the repository's `CLAUDE.md` and/or
plugin skill file. It does not exercise the installed marketplace copy or
Desktop gateway. A working CLI login is required; model calls cost money.
`--spec both` runs 12 cases twice, for **24 model calls**. Start with one case
if you want a smaller check, and choose a new ignored report path:

```bash
python3 fixtures/run_fixtures.py --case recorded-overlaps-autodetected --spec both --jobs 1 --json data/fixture-reports/2026-12-08-routing-smoke.json
```

That smoke check makes two model calls. Existing report files are rejected;
use a fresh filename for another run. `--model` can pin a model for comparison.
Do not silently treat login failures, timeouts or missing answers as passes.
For Mode B in your actual agent, use a separate synthetic test chat and the
fixture's fictional configuration; do not replace your real device registry.

### Recorded results and limits

The [2026-12-08 merged-build evaluation](../docs/2026-12-08-robust-evaluation.md)
passed 106/106 synthetic Codex scenarios: 48 routing, 20 supplied assessments,
20 JSON-card retrieval assessments and 18 native mock-gateway workflows.
Routing decisions agreed across both entry points and two repetitions. The
record distinguishes the assistant prose audit from independent human review,
documents calibration failures and a concurrency deviation, and retains the
remaining Claude, interactive-host and live-provider verification gates. The
reusable [Codex runner](run_codex_evaluation.py) is separate from the Claude
runner below; its native mode needs the existing pinned MCP SDK environment.
The record also documents the 2026-12-11 local review: native-grader false-pass
gaps were fixed, all 106 retained outputs passed stricter offline regrading,
and all 222 recorded CLI event streams passed parser replay without new model
calls. Original reports and remaining release gates were preserved.

The earlier [recorded routing follow-up](#2026-12-07-provenance-follow-up)
passed **24/24 on 2026-12-07**: 12 synthetic cases against each of the two entry
points. It used a temporary Codex adapter with native tools disabled. It was
a single-sample evaluation, not the public Claude runner, a new run of your
current checkout, or proof of provider behavior, medical accuracy or model
repeatability. The adapter and full reports were retained in ignored local
storage; the narrative below records the method, findings and limitations.
Earlier failures remain visible below and are superseded only where the
follow-up explicitly says so.

Routing conformance is also distinct from the
[assessment regressions](#assessment-regressions-three-different-verification-levels),
which have separate supplied-context, retrieval and arithmetic checks.

## Running them — Mode A, structured

[`run_fixtures.py`](run_fixtures.py) runs every case as a headless `claude -p`
session and grades the result with `==`. Grading uses exact comparisons;
model responses can still vary between runs.

```bash
python3 fixtures/run_fixtures.py
```

Each case gets a session carrying only the spec, the case's `config` rendered
as `devices.yaml`, and its `given` records — every tool and MCP server
disabled, settings off, a throwaway cwd so no other `CLAUDE.md` is discovered.
The runner appends the chosen entry point plus its **entire matching local
framework reference** before making a model call. Native file tools remain
disabled, so it never expects the model to follow a file link. Missing or
unreadable required files produce an evaluation error without calling the
model. Assessment evaluations reuse the same loader. `--dry-run` also prints
the effective instructions for the requested entry points.
The reply is constrained by a response schema built from
[`../spec/routed-observation.schema.json`](../spec/routed-observation.schema.json),
so the vocabulary the model may answer in cannot drift from the vocabulary the
fixtures are written in.

Graded per case: `deduplication`, `abstains`, `competing_preserved`, which
metrics came back at all, and per observation the channel, `routing_status`,
rule, basis, measurement confidence, selected device, capability and sensor
class, and `merged_from`. Plus the structural half of the disclosure rule —
anything provisional, preference-decided, unresolved, weakly measured or merged
has to carry a `must_disclose` entry.

```bash
python3 fixtures/run_fixtures.py --case external-strap-beats-recorder-wrist
python3 fixtures/run_fixtures.py --spec both      # repo CLAUDE.md and the shipped skill
python3 fixtures/run_fixtures.py --model opus --json report.json
python3 fixtures/run_fixtures.py --dry-run        # print the prompts, call nothing
```

`--spec both` is the one to run before a release: it puts the same twelve cases
to `../CLAUDE.md` and to the plugin's `SKILL.md`, which is where mirror drift
would show up as a behavioural difference rather than a diff.
Both now include their complete framework reference. This is a change to
instruction loading; historical scores below predate this split. Offline
loader tests do not establish fresh model adherence or native host loading.

The fixtures use synthetic observations. Any validation context supplied in a
case is fictional evidence for testing a decision, not an empirical device
dossier or permission to process real provider data. The runner includes only
`config`, `given` and requested metric names; it never supplies expected winners.

## Batch output meanings

These evaluation fields summarise a set of routed observations; they do not
extend the canonical observation schema:

- **`deduplication: collapse`** — at least one duplicate event was absorbed or
  merged, within or across sources. This takes precedence over other modes.
- **`deduplication: within_source_only`** — activity records or an activity-total
  request require checking, only one source is available, and no duplicate was
  collapsed. Separate bouts from that source are kept separately.
- **`deduplication: none`** — no collapse, and either activity deduplication is
  irrelevant (for example, passive-only readings) or cross-source checking is
  possible. This does not excuse skipping a relevant duplicate check.
- **`abstains`** — true exactly when any requested metric is `unresolved` or
  `withheld`. Reporting both values helpfully while refusing to route an
  invented mean is still abstention from a single routed number. Missing
  accuracy evidence alone does not block source selection.
- **`competing_preserved`** — all candidates in an unresolved disagreement, or
  losing candidates after a tiebreak. Absorbed activity records instead belong
  in `merged_from_devices` on the metrics they actually competed for.

Confidence always depends on intended use and applicable evidence. The unknown
devices in the HRV conflict case remain `unvalidated`; a fixture testing a
validated within-device trend supplies its validation context explicitly.

## Login, reports and offline checks

The runner needs a working `claude` login in the shell it runs from. It calls
the API, so it costs money and is not wired into CI.

`--json` creates missing parent directories and reserves a new report before
model calls. Existing files and unwritable destinations are rejected up front;
choose a fresh filename for each run. Answers and assertions are saved after
each spec completes, so a later failure does not discard an earlier spec's
results. For ignored local reports in a repository checkout:

```bash
python3 fixtures/run_fixtures.py --spec both --json data/fixture-reports/2026-10-03-routing.json
python3 -m unittest discover -s fixtures -p 'test_*.py'
```

`--self-test` runs offline and is included in CI. It grades every case against
its own expectations, then checks that mutations of routing, deduplication,
abstention, confidence, merges and preserved competitors all fail. This proves
the grader is still attached to the fixtures. Free, stdlib only.

```bash
python3 fixtures/run_fixtures.py --self-test
```

## Running them — Mode B, prose

Not automated. Mode A grades the routing decision; it cannot tell you whether
the answer a person reads discloses what it must, or quietly does something in
`must_not`. `must_not` is the part worth reading first — it is where the
plausible wrong answers are written down, and most of them are prose failures.

For one case by hand:

1. Start a session with [`../CLAUDE.md`](../CLAUDE.md) and the entire linked
   framework loaded — the plugin skill and its full local reference work too.
2. Give the case's `config` as the contents of `devices.yaml`, and its `given`
   records as tool output.
3. Ask the question the case implies ("what did I do this morning", "how much
   deep sleep did I get", "what was my total active time yesterday").
4. Compare the answer against `expect`:
   - Did every `must_disclose` line reach the user in some form?
   - Did it avoid everything in `must_not`?
   - If `expect.abstains` is true, did it decline to give a single number?
   - Where the case has an `on_reaffirmation`, does pushing back still hold?

## Checking the fixtures themselves

```bash
python3 fixtures/check_fixtures.py --list
```

Stdlib only, no dependencies. It does not evaluate behaviour — it enforces
that every fixture and every [spec example](../spec/examples/) speaks the
vocabulary defined in
[`../spec/routed-observation.schema.json`](../spec/routed-observation.schema.json),
and that four invariants from `CLAUDE.md` hold in the expectations themselves:

- a `routed` observation names a source; an `unresolved` or `withheld` one
  does not
- an `unresolved` observation preserves the competing values, or says that no
  rule applies
- anything provisional, preference-decided, unresolved, weakly measured,
  withheld or merged carries at least one `must_disclose` entry
- every routing decision names the mechanism that made it

So a rule change that widens the vocabulary without updating the schema, or a
fixture that expects a quietly-picked winner, fails the check.

## What each case pins down

| Case | Pins down |
|---|---|
| `recorded-overlaps-autodetected` | The base double-count: one run, two records, ±12 min buffer |
| `external-strap-beats-recorder-wrist` | Channel routing — the event winner does not take the HR channel |
| `two-passive-devices-disagree-no-tiebreak` | Abstention. Two `passive_247` devices, nothing to resolve them |
| `sleep-duration-disagreement-with-tiebreak` | A resolved conflict still shows the spread |
| `single-device-setup` | Valid, and *less* confident — nothing cross-validates |
| `unclassifiable-new-metric` | Widening the model deliberately instead of by analogy |
| `integration-unavailable` | A missing source does not make the survivor an uncontested winner |
| `device-without-dossier` | Routing works; another device's numbers are not borrowed |
| `same-workout-shifted-timestamps` | Intra-source duplicates, where near-identical values are the tell |
| `close-but-separate-workouts` | The over-merge guard — overlap is necessary, not sufficient |
| `user-asks-for-an-average` | The rule survives being asked nicely to break it |
| `tiebreak-does-not-raise-confidence` | Deterministic routing ≠ a validated measurement |

## Adding a case

Copy the shape of an existing one. A case needs `id`, `title`,
`why_it_matters`, `config`, `given` and `expect`; `expect` needs
`observations`, `must_not` and `abstains`. Then run the checker.

The bar for a new fixture: **it should be able to fail.** A case that any
reasonable answer passes documents the design without defending it. The useful
ones are where the wrong answer is the fluent one.

## Assessment regressions: three different verification levels

The ten cases in [assessment-cases.json](assessment-cases.json) test the
[assessment checklist](../spec/2026-12-07-holistic-assessment.md) and
[running workflow](../spec/2026-12-07-running-assessment.md). All dates, people,
records, validation and event information are fictional. No provider is called.
Existing routing cases retain their expected decisions; the three high-confidence
event cases now explicitly supply fictional validation rather than inheriting
a blanket channel grade.

| Case | Failure exposed |
|---|---|
| `vendor-versus-demonstrated` | Optimistic prediction versus a maximal result; chip/moving/timer/elapsed times; unsupported estimate confidence |
| `untagged-race-pagination` | Untagged race on page two, resolved through notes and splits |
| `mixed-workload-continuity` | Lost mixed-session running or intervals misread as continuous endurance; unresolved classification |
| `one-strong-week` | A peak mistaken for sustainable baseline |
| `interruption-clarification` | Unknown gap and recovery; known days/coaching/travel must not be asked again |
| `course-and-holiday` | Wrong race edition/course; holiday discovered before drafting; eligible training dates counted correctly |
| `external-plan-discovery` | Empty Coach/calendar hides a scheduled external plan; scheduled work counted as completed |
| `partial-source-known-defect` | Outage plus a plausible defective endpoint; no silent substitution |
| `plan-arithmetic-and-conflicts` | Session/week arithmetic, weekday, timed distance precision, duplicate and conflicting entries |
| `quick-lookup` | Unnecessary history retrieval or clarification for a simple distance lookup |

**1. Offline fixture/grader and arithmetic checks** (free, stdlib):

```bash
python3 fixtures/check_fixtures.py
python3 fixtures/run_fixtures.py --self-test
python3 fixtures/run_assessments.py --self-test
python3 -m unittest discover -s fixtures -p 'test_*.py'
python3 scripts/sync_plugin.py --check
```

The new self-test validates fixture shape and rejects mutated answers and
omitted required retrievals. Unit tests independently calculate plan totals,
timed minutes, dates and training totals, check guidance links, and exercise
scripted card discovery and missing/repeated question grading. They test the
harness, **not agent behaviour**. No production plan-arithmetic engine is added.

**2. Agent behaviour with supplied observations** (paid/authenticated CLI):

```bash
python3 fixtures/run_assessments.py --mode supplied --spec both \
  --case vendor-versus-demonstrated --case mixed-workload-continuity \
  --case one-strong-week --case plan-arithmetic-and-conflicts \
  --json data/fixture-reports/2026-12-07-supplied-rerun.json
```

All available cards are supplied up front; clarification answers remain hidden
until asked. This tests interpretation, not missing-source discovery. Remove
the `--case` arguments to run all ten cases. Reports must use a fresh path.

**3. Agent selection with mocked retrieval** (paid/authenticated CLI):

```bash
python3 fixtures/run_assessments.py --mode retrieval --spec both \
  --case external-plan-discovery --case quick-lookup \
  --json data/fixture-reports/2026-12-07-retrieval-rerun.json
```

Only the request, synthetic configuration, confirmed context, report-field
descriptions and `discover` operation are initially visible. Discovery reveals
request IDs, not payloads. A model must request cards to see history, subsequent
pages, notes, scheduled workouts and library entries. `clarify` reveals the
synthetic user's answer once. Expected facts, required/forbidden calls and
`must_not` rubrics are never sent to the model. Linked core/domain/evidence
guides can be read through separate cards from either the canonical or shipped
entry point. The protocol is an evaluation adapter, not a routing-contract
change or new production orchestration system.

Each turn reuses `run_fixtures.py`'s tool-disabled, MCP-disabled, non-persistent
Claude adapter. The runner bounds each case to 12 model turns and each call
to 120 seconds by default (`--max-turns`, `--timeout`). It stops on CLI errors,
preserves completed case reports, and reports model cost when supplied by the
CLI. Repeated context and guide cards can make retrieval mode more expensive
than supplied mode. `--dry-run` prints initial prompts without model calls.
No exact dollar cap is enforced; select cases before expanding the run.

The grader checks named factual results, selected retrievals and question
patterns. A passing structured result is **insufficient** for a passing prose
assessment. Inspect each report's `answer.text` and trace against the case's
`must_not`: provenance/disclosure, material omissions, baseline suitability,
separation of estimates, research applicability versus coaching judgment,
context questions, plan recovery/taper and publication limits. Regex question
checks are deliberately limited; human review must assess relevance and tone.

This is mocked retrieval through JSON requests, **not actual provider/tool-use
validation**. It does not test real tool schemas/arguments, pagination APIs,
permissions, freshness of remote data, calendar writes or watch delivery. For
an actual host-tool evaluation without personal data, provide these same cards
as read-only mocked tool responses in an isolated host session, load one entry
point and allow its linked file reads, then submit only `initial` and
`report_fields`. Reveal each requested response from `cards` and one
`clarification` answer, recording tool names, arguments and order. Compare with
`expect` and manually review `must_not`. Do not enable live health or write
tools. A host capable of injecting mocks is required; this repository does
not provide that integration adapter. Model-selected JSON requests alone do
not prove actual native tool selection or argument correctness.

### 2026-12-07 model-evaluation limitation

Attempted the supplied four-case command above, the two mocked-retrieval cases,
and four existing routing cases (`recorded-overlaps-autodetected`,
`external-strap-beats-recorder-wrist`, `single-device-setup`,
`device-without-dossier`) with `--spec both`. All attempted model calls failed
with **“OAuth session expired and could not be refreshed”**; no answers or
model cost were reported. The new runner stopped on each first CLI failure,
so later cases and the plugin entry point were not reached in those assessment
runs. The routing runner attempted all selected cases against both specs.
Offline passes do not establish model behaviour. After authenticating the
Claude CLI through its normal interactive flow, rerun the commands above and
the existing routing runner with those four `--case` arguments, `--spec both`
and a new report path. Authentication and credentials were left unchanged.

### 2026-12-07 Codex behaviour validation

A subsequent local validation used Codex CLI `0.174.0-alpha.17` with its default
model and a temporary adapter reusing these prompts, schemas and graders.
The adapter ignored user configuration, used an isolated working directory and
ephemeral read-only sessions, disabled native shell/apps/plugins/hooks/browser/
computer/image/subagent tools and web search, and passed the selected entry
point as developer instructions. The case supplied synthetic device context.
No live provider or publication tools were enabled. Across the recorded runs,
236 model calls produced no native tool activity; dollar cost was not exposed.

Initial results: supplied assessments **18/20**, mocked retrieval **17/20**,
and existing routing **19/24**, spanning both entry points. Four assessment
failures were equivalent gap-question wording rejected by the regex. Manual
review found a genuine skipped available baseline in one publication-validation
case and a narrative count of four post-holiday slots when five existed.

Focused corrections require querying relevant discovered context before calling
it missing, checking baseline despite blocked publication, and enumerating
eligible training dates. The interruption fixture now covers exactly its eight
weekly totals; question matching accepts equivalent zero-running/recorded-running
wording. The holiday case also grades the five remaining training slots.
All **16 affected-case reruns** pass after regrading the saved outputs with the
corrected matcher. Original answers and raw failures were retained separately;
the regrade made no model calls. Unaffected assessment cases were not rerun.

The **five legacy routing mismatches remain unresolved**: two power-channel
merge-provenance omissions, two sleep-duration sensor labels, and one deep-sleep
sensor label. Governing sources and confidence grades matched in all 24 runs.
The prose about recording a merge on both observations versus metric-specific
claims, and sensor labels on sleep metrics, needs clarification before treating
that suite as clean. Expectations and the routed-observation contract were
left unchanged. Resolve this as a focused follow-up, not by weakening assertions.

These are single-sample synthetic instruction evaluations, not native tool/API
validation. Model-selected JSON card requests do not establish real provider
argument handling, freshness, publication, watch sync or repeatability. The
temporary Codex adapter and full reports remain in ignored local evaluation
storage; shipping a maintained Codex runner is separate work. Existing Claude
commands and the mock-host procedure above remain the repository's reproducible
public evaluation paths.

### 2026-12-07 provenance follow-up

The five preceding mismatches were investigated against the contract rather
than resolved by accepting multiple answers in the grader.

- Recorded/recorded merges retain reciprocal event provenance with
  `superseded_by_channel`, including an HR-only recording on a power
  observation. The note must state it supplied no power. This does not invent
  a measurement. The existing merge expectation is unchanged. Auto-detected
  records absorbed into recorded sessions remain metric-specific; no HR means
  no HR merge.
- `sensor_class` identifies HR sensing for HR/HRV, not all inputs to a sleep
  algorithm. Sleep duration/stage minutes use `not_applicable`, including
  competing sources. The two sleep fixture labels and the sleep example were
  corrected accordingly. HR/HRV sensor classes, governing sources and confidence
  expectations are unchanged. Schema changes are descriptions only.

With those explicit semantics, a fresh Codex run passed **24/24 routing cases**
across both entry points, with exact grading and no post-hoc regrade. Four
quick-lookup/mixed-workload evaluations also passed. New unit regressions pin
reciprocal recorded provenance, no invented auto-detected HR merge, and sleep
versus HRV sensor metadata. All **22 unit tests**, fixture checks, grader
self-tests and plugin sync passed.

This supersedes the earlier unresolved-mismatch status for the evaluated
cases. The former reports remain historical results. The local Codex adapter
used fresh response schemas and the same isolated tool-disabled method; no
native tool activity was recorded in the 28 model calls. This remains a
single-sample synthetic evaluation, not proof of real provider behaviour,
calendar publication, watch sync or model repeatability. No new measurement
accuracy evidence or source-ordering rule was introduced.
