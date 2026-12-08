# Codex implementation brief — packaging Phase 1 onward

A working brief for an implementing agent (Codex, or any coding agent). It is
derived from [`2026-12-07-packaging-roadmap.md`](2026-12-07-packaging-roadmap.md),
which holds the reasoning, the cost analysis and the verified sources. **This
file holds only what an implementer needs to act.** Where they disagree, the
roadmap governs on findings and this file governs on sequence.

Paste the whole file into Codex, or point it here:

> Read `docs/2026-12-07-codex-implementation-brief.md` and start on Task 1.
> Stop at the end of each task for review before starting the next.

**Progress, 2026-12-08:** Tasks 1–9 are implemented and approved.
Tasks 1–8 merged in PRs #30–33 and #35–38; Task 9's evidence-contribution
guidance is approved for publication. Current publication status is tracked
in the repository's pull requests. The before-and-after example was completed
in Task 3. Phase 3 remains blocked on the maintainer's Supplemental Terms review.

---

## Orientation — read before writing anything

1. [`AGENTS.md`](../AGENTS.md) — your operating instructions in this repo.
2. [`CLAUDE.md`](../CLAUDE.md) — the project entry file — then the entire
   [canonical framework](../spec/2026-12-08-routing-framework.md).
   Task 1 may update bundled-integration authentication guidance only;
   Task 8 relocates the full framework without changing its rules.
   Several constraints below only make sense once you have read it.
3. [`2026-12-07-packaging-roadmap.md`](2026-12-07-packaging-roadmap.md) —
   sections 1, 4 and 7 in particular.
4. [`SETUP.md`](../SETUP.md), [`.mcp.json`](../.mcp.json),
   [`scripts/oura_auth.py`](../scripts/oura_auth.py),
   [`scripts/sync_plugin.py`](../scripts/sync_plugin.py).

---

## Hard constraints — these are not negotiable

**Credentials.** Never write a token, key, client secret or password into any
file in this repository, in any form, including a test fixture or an example.
Never ask the user to paste a secret into chat. `.gitignore` already blocks
`.env*`, token directories and `.claude/settings.local.json`; do not relax it.

**The plugin mirror is generated, not hand-edited.** Files under
`plugins/metricbraid/templates/` and
`plugins/metricbraid/skills/health-data-routing/references/` are produced by
`scripts/sync_plugin.py` from the repo-root canonical copies. Edit the root
copy, then run `python3 scripts/sync_plugin.py`. CI runs
`scripts/sync_plugin.py --check` and will fail on a hand-edited mirror.
`plugins/metricbraid/skills/health-data-routing/SKILL.md` is the exception —
it is maintained by hand.

**Do not change routing rules, confidence grades or evidence claims.** Phase 1
is packaging and credential plumbing. If a task appears to require a framework
change, stop and say so rather than making it. Framework edits require evidence
and a `evidence/CHANGELOG.md` entry, and are the maintainer's call.

**Do not weaken a safety property to make setup smoother.** Specifically: a
device's presence declares capability classes only and never accuracy; a
missing device is asked about, never inferred; nothing is routed from an
unconfirmed draft. If a convenience you are adding would let data be routed
from something the user did not declare, it is wrong, however much friction it
removes.

**One task, one commit, one PR.** Do not batch tasks. Stop after each for
review. Branch from `main`.

**Verification before you call a task done.** All of:

```
python3 scripts/sync_plugin.py --check
python3 fixtures/check_fixtures.py
python3 fixtures/run_fixtures.py --self-test
```

Plus the link check in `.github/workflows/checks.yml`. Report actual output.
If something fails, say so with the output rather than describing the change
as complete.

**Stop and ask** if: a task needs a credential you do not have; a fix requires
editing `CLAUDE.md` routing rules; you find that a roadmap premise is wrong; or
the change would send user data anywhere it does not already go.

---

## What is and is not yours

Phase 1 has three parts in the roadmap. Only two are code.

| Roadmap item | Owner | Why |
|---|---|---|
| 1a credential resolution at launch and during requests | **You** — Task 1 | Local code change |
| 1b plugin directory submission | **Maintainer** | Needs her claude.ai account. You can prepare for it: Task 2 |
| 1c zero-auth front door | **You** — Task 3 | Documentation restructuring |

Verification queue item 4 — reading the Garmin Personal API Supplemental Terms
— is login-gated behind the maintainer's own Garmin account at the key-creation
screen. **You cannot do it and must not attempt to.** It blocks Phase 3 only.

---

## Task 1 — Resolve credentials at launch and renew during requests (roadmap 1a)

**Scope correction approved 2026-12-07.** Launch-time resolution alone does
not meet the original acceptance criterion: `oura-ring-mcp` 0.1.4 resolves its
token once and retains it in `OuraClient`. Include runtime renewal so the same
MCP server can continue making requests after token expiry. Keep work local
and stop when Task 1 is ready for review; do not push or open a PR.

**The problem before Task 1.** The Oura access token reaches the MCP server through the
user's shell environment. `.mcp.json` declares
`"OURA_ACCESS_TOKEN": "${OURA_ACCESS_TOKEN}"`, and `SETUP.md` asks the user to
put this in a shell profile:

```
export OURA_ACCESS_TOKEN="$(python3 /full/path/to/scripts/oura_auth.py token)"
```

Three consequences, all bad:

1. The user must understand command substitution, absolute paths and shell
   startup order.
2. A Python process runs on every new shell.
3. **MCP servers capture their environment at session start.** The token is
   resolved once, at shell start, and an Oura access token expires in ~24
   hours — so a session outlives its token and returns 401 with no obvious
   cause. This is also why `SETUP.md` has to tell people to "fully exit and
   start a new session" after any credential change.

Friction points 1 and 4 in roadmap section 1 are this one defect.

**One detail the roadmap understates.** `scripts/oura_auth.py credentials()`
reads `OURA_CLIENT_ID` and `OURA_CLIENT_SECRET` from the environment too. So
there are *three* exports, not one, and resolving only the access token still
leaves the user editing a shell profile. A complete fix covers all three.

**What to build.** A launcher resolves a valid token before executing the
existing Oura MCP server. A Node preload resolves a valid token again before
each Oura API `fetch`, replacing the retained bearer token at the request
boundary. Both paths reuse the Python helper's locked refresh logic. Use
Python's standard library and Node built-ins only; add no dependency, hosted
service, network destination, or MCP protocol proxy.

- `scripts/oura_mcp_launch.py`, which reuses `oura_auth.py`'s refresh logic
  rather than duplicating it — refactor the shared part into a function both
  call.
- `scripts/oura_mcp_runtime.cjs`, loaded through the server process's
  `NODE_OPTIONS`. Scope credential injection to the existing HTTPS Oura
  usercollection API. Preserve MCP stdin/stdout and unrelated requests. Resolve
  tokens through a captured helper pipe; never forward that output to MCP.
- Client credentials stored in `~/.oura-mcp/` next to `tokens.json`, written
  mode `0600`, with the environment variables kept as an override so existing
  setups keep working. Hidden terminal prompts replace profile exports.
  Explicit access-token overrides remain static and cannot be renewed; tell
  users to unset them to opt into managed OAuth renewal. Client ID and secret
  environment overrides continue to work with managed renewal.
- `.mcp.json` and `plugins/metricbraid/.mcp.json` point `oura` at the launcher.
  In the plugin copy the path must resolve from the plugin's install location —
  check whether Claude Code expands `${CLAUDE_PLUGIN_ROOT}` inside a plugin's
  `.mcp.json` before relying on it, and say what you found. Do not guess.

  Verified on 2026-12-07: Claude Code's official
  [plugin manifest reference](https://code.claude.com/docs/en/plugins/manifest-reference#where-each-variable-resolves)
  explicitly substitutes `${CLAUDE_PLUGIN_ROOT}` in MCP server configs. The
  plugin launcher uses that install-root path; the repository copy uses its
  project-relative `scripts/` path. The mirror check allows only this difference.

**Hazards you must handle.**

*Single-use refresh tokens.* Oura invalidates a refresh token once redeemed
and returns a new one in the response — `oura_auth.py` already documents this
at the refresh call. If two servers launch concurrently and both refresh, one
loses and the user is pushed back to `login`. Serialise the refresh (a lock
file in `~/.oura-mcp/`) and re-read the token file after acquiring the lock, in
case another process just refreshed it.

*Runtime expiry.* Test an API request before expiry and another after expiry
in the same Node process and client instance. Cover concurrent requests and
separate processes, refresh failure, and recovery after login without a full
session restart. Do not retry arbitrary API operations or restart the server
to hide expiry. A preload depends on the upstream server using global `fetch`;
record the inspected upstream version and this compatibility boundary.

*Failure must be legible.* If no token is saved, or the refresh fails, the
launcher must fail with a message naming the exact next command. A launcher
that execs the server with no token converts a clear setup error into an
opaque 401 — the precise failure mode this task exists to remove. Never print
a token, a client secret or a refresh token to stdout or a log; stdout is the
MCP transport.

**Garmin, deliberately out of scope here.** Roadmap 3.6 notes the Garmin
Personal API would need the same treatment: a key exchanged for a 24-hour
access token with **no refresh token at all**. One helper pattern covers both,
so design the launcher so a Garmin variant can reuse it — but do not build the
Garmin side. It depends on Phase 3, which is not approved.

**Documentation.** Update `SETUP.md`, `docs/2026-08-31-claude-code-quick-start.md`
and `plugins/metricbraid/commands/metricbraid-init.md` to drop the profile
exports and the mandatory restart wherever they are no longer true. Do not
claim the restart is unnecessary in cases where it still is — verify which
remain.

**Done when:** a fresh setup needs no shell-profile edit for Oura; a session
that has run past token expiry still works without a restart; every
verification command above passes; and `SETUP.md` matches actual behaviour.

Task 1 also requires these focused local checks:

```
python3 -m unittest discover -s scripts -p 'test_oura_mcp.py' -v
node --check scripts/oura_mcp_runtime.cjs
```

Use generated credentials in disposable home storage outside the repository.
Distinguish simulated expiry and upstream-client compatibility checks from a
real-account browser consent and live API check; never imply the latter ran
unless it actually did.

---

## Task 2 — Prepare the directory submission (roadmap 1b)

The submission itself is the maintainer's, from `claude.ai/directory/manage`
on her paid plan. Your job is to make it a formality.

1. Run `claude plugin validate ./plugins/metricbraid --strict` and fix what it
   reports. **Note that the portal applies additional rules the CLI does not
   check, so a clean local run does not guarantee a clean portal validation.**
   Do not report the plugin as submission-ready on the strength of the CLI
   alone.
2. Check each component in `plugins/metricbraid/` for where it actually loads.
   Some component types are Claude Code-only and do not load on claude.ai or
   in Cowork. The plugin currently ships a command, a skill with references,
   templates, a script and two MCP server declarations. For each, state
   whether it works on claude.ai, in Cowork and in Claude Code. **Where the
   official documentation does not say, record it as unverified rather than
   assuming.** This closes verification queue item 5, partly.
3. `plugins/metricbraid/.claude-plugin/plugin.json` is at 0.3.0. Check the
   description, keywords and metadata read well to a stranger who has never
   seen the project.
4. Write the findings into a short section appended to the roadmap's
   verification queue, including anything that would fail portal review.

**Do not submit anything.** Do not create an account, accept terms, or publish.

**Done when:** the maintainer can submit without further investigation, and
every component's surface support is either verified or explicitly marked
unverified.

---

## Task 3 — Make the zero-auth lane the front door (roadmap 1c)

The local-data route needs no credentials at all, and Rule D is the standing
proof the framework needs no server. Today that route is a secondary document
while the credentialed path is the main one, so evaluating MetricBraid costs an
afternoon instead of two minutes.

1. Restructure the entry point — `README.md` first screen, and
   `docs/2026-08-31-local-data-quick-start.md` — so "paste an export, ask a
   question" comes first and the live integrations are the upgrade.
2. **Lead with the before-and-after.** `README.md` is 35 KB and buries the most
   persuasive thing in the project: the naive "12 workouts, 5,840 calories"
   answer against the routed answer that finds six real sessions, splits the
   channels and refuses the calorie conclusion. Move that contrast to the first
   screen. This is roadmap section 5's "lead with the before-and-after" and it
   belongs in this task, not a later one.
3. Keep the safety boundary prominent. Easier onboarding must not come at the
   cost of the honesty about what these numbers do not support — roadmap
   section 5 is explicit that at larger scale that honesty needs to be *more*
   visible, not less. Do not soften it to make the funnel feel smoother.
4. Note the user-side cost where relevant: Health Auto Export is $2.99 one-time
   for Basic, $6.99/year to $24.99 lifetime for Premium background exports.
   That is the user's cost, not the project's.

**Done when:** a newcomer with no wearable account can route their first
question from the first screen of the README, and nothing in the safety
boundary has been diluted.

---

## Task 4 — Desktop bundle (roadmap 2a)

**Task 4 (roadmap 2a) — `.mcpb` desktop bundle.** Double-click install for
Claude Desktop. Secrets go in `user_config` as `${user_config.KEY}` with
`"sensitive": true`. MCPB provides local stdio packaging and sensitive settings,
not a host-managed Oura OAuth flow. The earlier blanket claim that a local
bundle cannot use OAuth was too broad; preserve the existing local helper.
Privately distributed bundles require manual updates.

**Architecture approved 2026-12-07:** one combined bundle with a local gateway
serving unchanged framework/evidence and relaying optional Oura/Garmin tools.
Keep authentication and dependency pins unchanged. Providers default off;
read only a user-selected registry, never detect hardware or modify it. Reuse
the existing pinned MCP SDK. Build from an explicit source list, excluding
personal configuration, exports, credentials and caches.

**Done when:** the local archive validates against the MCPB schema, includes
the canonical framework, preserves the provider pins/helpers, and passes
offline gateway/packaging tests plus the shared checks. Document native-host
and real-account verification limitations. Keep local and stop for review.

## Task 5 — Confirmed device drafts (roadmap 2b)

**Task 5 (roadmap 2b) — device detection drafts `devices.yaml`.** Garmin
exposes `get_devices`, Oura exposes `get_ring_info`. Detection **drafts**, the
user **confirms or corrects**, and nothing routes from an unconfirmed draft.
Read the safety constraint above again before starting this one; it is the task
most likely to breach it.

**Approved 2026-12-08.** Keep authentication, dependency pins and routing
rules unchanged. Selected providers' hardware metadata can suggest identities,
not capability declarations, sensor placement, monitor use or accuracy.
Require an explicit review/correction and confirmation of the exact registry
diff before writing it. Preserve existing devices, IDs, known defects and
preferences unless the user approves a change. Local-only or unavailable
sources use a manual interview with the same confirmation gate.

The desktop gateway may return read-only unconfirmed candidates from the two
metadata tools, but must never write/activate a registry or query health
observations for discovery. Keep other agent setup paths consistent.

**Done when:** candidates cannot become active through discovery alone;
unknown, empty, failed, multiple/old-device and correction cases are handled;
local checks pass and verification limits are documented. Keep local and stop
for review before Task 6.

## After Task 5 — do not start without approval

**Task 6 (roadmap section 5) — deterministic deduplication.** The roadmap's
strongest single recommendation, and a correctness improvement rather than
packaging. Deduplication is currently prose a model executes: a ±12 minute
overlap buffer, within-source collapse, activity-type and duration consistency
checks, and a prohibition on over-merging. That is interval arithmetic and set
logic. A local tool taking candidate records and returning collapsed
observations against `spec/routed-observation.schema.json` would make the most
error-prone step auditable. **The model keeps the judgment calls** — whether
two bouts inside the buffer are genuinely one event — and only the arithmetic
stops being probabilistic. The schema exists, so there is a contract to code
against, and the fixtures could grade a function instead of a behaviour.

**Approved clarification, 2026-12-08:** `duplicate_collapsed` also covers
confirmed duplicate detections between sources, as already required by
MULTIPLE DEVICES, SAME CLASS. Update the schema description, canonical prose,
shipped skill and evidence changelog together. This adds no enum or field,
source-selection rule, confidence grade or scientific claim.

**Local implementation:** [tool contract](2026-12-08-deterministic-deduplication.md),
`desktop/deduplication.py`, and `metricbraid_deduplicate` in the existing local
gateway. The CLI uses the unchanged pinned SDK runtime. Source availability,
device confirmation and scientific routing remain the caller's responsibility.

**Done when:**

- Inspection calculates actual overlap, gap and durations with timezone-aware
  timestamps and an inclusive 12-minute gap buffer; it makes no event decision.
- Collapse requires explicit event groups, activity/duration consistency
  judgments and reasons for nearby bouts kept separate. It prevents transitive
  over-merging and collapses within-source duplicates before cross-source use.
- Outputs validate against the existing observation schema, preserve selected
  values/channels/measurement assessments, reciprocal recorded provenance,
  metric-specific absorption, and unresolved/preference competitors. All input
  claims remain auditable; the tool cannot claim complete-day coverage.
- Offline tests cover the four existing deduplication fixture scenarios plus
  cross-source detections, boundaries, malformed plans and the gateway/CLI.
  Shared checks, plugin validation and reproducible bundle checks pass locally.
- Keep authentication, dependency pins, device configuration and external
  integrations unchanged. Keep Task 6 local and stop for review.

**Task 7 (roadmap section 5) — surface the conformance suite.** Make the
existing routing cases and self-test discoverable from the root and plugin
READMEs. Reuse the existing fixture guide and runners; this is documentation
visibility work, not a new evaluation engine or fresh model benchmark.

**Done when:**

- Both entry points link prominently to the 12-case suite and its checks.
- Offline checks have exact runnable commands and are labeled as fixture/
  grader validation, never proof of AI behavior or installation readiness.
- Structured model evaluation, manual prose review and actual host setup
  verification are distinguished, with login, cost and checkout requirements.
- Historical results include their date, method and single-sample limits;
  no old score is presented as a fresh run of the current checkout.
- Shared checks, internal links and strict plugin validation pass locally.
  Keep routing, evidence grades, authentication, dependencies, CI and external
  metadata unchanged. Keep local and stop for review.

**Task 8 (roadmap section 5) — reduce default project context.** The
maintainer approved a conservative split on 2026-12-08: keep a small
`CLAUDE.md` entry file with safety gates and existing section anchors; move
the full rules to `spec/2026-12-08-routing-framework.md`. Every analysis must
read the entire matching local reference, including plugin and pasted-data
routes. Do not selectively omit rules or silently fetch another version.

This reduces default Claude Code project context. Codex already loads the
framework only for analysis, not ordinary repository maintenance. Full
analysis context is not reduced; the plugin still has its entry skill plus
the complete reference. No token, latency or adherence gain is claimed.

**Done when:**

- The complete main-branch framework is preserved, with only necessary
  relative-link adjustments. No routing rule, confidence grade, evidence
  claim, authentication behavior, dependency or device setting changes.
- The entry file is under 8 KB, retains safety gates and existing section
  anchors, and requires the entire reference or stops analysis.
- Plugin generation ships both the standalone project's companion template
  and the skill's local reference. Init preserves existing files and blocks
  incomplete/conflicting installs rather than activating a partial rule set.
- The gateway supplies the full reference in `metricbraid_context` and fails
  if it is missing/changed. Tool-disabled routing and assessment evaluations
  receive full matching instructions before any model call.
- Local loading/install-isolation tests, shared checks, internal links,
  strict plugin validation and reproducible bundle checks pass. Document
  native-host and fresh model-evaluation limits. Keep local and stop for review.

**Task 9 (roadmap section 5) — make evidence contributions reviewable.**
Reuse and strengthen `evidence/devices/TEMPLATE.md`; add a dated contribution
guide with a reviewer checklist, source-status distinctions and local checks.
Make both discoverable from the evidence index and root/plugin READMEs, and
generate plugin mirrors from the canonical files.

**Done when:**

- The guide and template capture primary-source access/date/locators,
  model/generation, firmware when reported, metric/use, sample counts,
  reference method, conditions, uncertainty, conflicts and explicit gaps.
- Qualifying validation proposals, manufacturer-led reviewed candidates,
  pending full-text leads and excluded accuracy sources remain distinct.
  Drafts are not accepted validation; grades use existing per-metric vocabulary.
- The reviewer checklist preserves the existing source-quality bar, device
  applicability and separate routing/measurement axes. Acceptance and rule
  changes remain explicit maintainer decisions, with review outcomes logged.
- Canonical and generated links resolve, plugin sync and shared checks pass,
  and strict plugin validation succeeds locally. No new study, empirical
  finding, confidence grade, routing rule, registry entry, preset, integration,
  dependency, authentication or CI change is part of this task.
- Keep local and stop for review. Provider terms, portal submission and real
  evidence acceptance remain outside this documentation task.

**Phase 3 — Garmin Personal API.** Blocked on the maintainer reading the
Supplemental Terms. Do not start. Two traps already identified, which matter
whenever this is picked up:

- `/nutrition-service/food/logs/{date}` exists but is a **mirror, not a Rule D
  source**. Routing it as intake would violate Rule D silently, and nothing
  downstream would catch it because the data looks plausible.
- `/usersummary-service/v2/dailysummaries` returns ten channels in one payload.
  One response yields observations under different rules at different
  confidence grades, and its calorie field stays `unusable` for reasoning no
  matter how sound the rest of the same payload is. Do not flatten it.

---

## Out of scope entirely

A hosted multi-user service, and any commercial aggregator (Terra, ROOK,
Thryve, Spike). Both are rejected in the roadmap, the first because it would
make this project the custodian of other people's health data. Do not propose
either as a shortcut.
