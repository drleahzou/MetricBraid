# Packaging and distribution roadmap

**Status, 2026-12-08: Tasks 1–9 are implemented and approved. Tasks 1–8
merged in PRs #30–33 and #35–38; Task 9's contribution guidance is approved
for publication. Pull requests track current publication status. Native
Desktop installation, real-account checks and directory portal validation
remain manual. Phase 3 remains blocked on Supplemental Terms review.**

MetricBraid works. The problem this document addresses is that the distance
between "someone hears about it" and "someone gets their first routed answer"
is currently about nineteen steps and three language runtimes.

This is a proposal about the *packaging* layer only. It proposes no change to
routing rules, capability classes, confidence axes or evidence discipline. If
any option below would require relaxing a rule to make setup easier, that is
a reason to reject the option, not the rule.

## Evidence discipline for this document

This document borrows the spirit of the framework's evidence rules without
claiming their contract. It is a packaging proposal, not a routed observation,
so it uses plain source labels rather than `routing.basis` or
`measurement.confidence`:

- **verified** — read directly from a primary source (official docs, this repo)
- **secondary** — reported by a credible independent party quoting a primary
  source not read directly
- **unverified** — single-source, comment-level, or internally inconsistent

Anything marked **unverified** must be checked against the primary source
before it is allowed to drive a decision. The verification queue at the end
lists what has to be closed and in what order.

---

## 1. Where the friction actually is

Not in the framework. The framework layer needs no setup and no credentials,
and the local-data route proves the whole model runs with no server at all.

The current Claude Code happy path, counted end to end: install Claude Code,
add the marketplace, install the plugin, reload plugins, run init, install
`uv`, install Node, register an Oura application, set an exact redirect URI,
copy a client ID and secret, export two environment variables, run
`oura_auth.py login`, approve a browser consent screen, add three `export`
lines to a shell profile including a command substitution, run
`garmin-mcp-auth` through `uvx`, enter a Garmin email, password and MFA code,
fully restart Claude Code, run a verification prompt, then hand-edit
`devices.yaml`.

Nineteen steps. Three runtimes (Node, Python, `uv`). Four of those steps are
where people stop:

| # | Step | Why it stops people |
|---|---|---|
| 1 | `export OURA_ACCESS_TOKEN="$(python3 /full/path/to/scripts/oura_auth.py token)"` in a shell profile | Requires understanding command substitution, absolute paths and shell startup order. Runs a Python process on every new shell. |
| 2 | Registering an OAuth application to read a ring you already own | A developer task. This is where a non-developer stops permanently. |
| 3 | Typing a Garmin password into a reverse-engineered login | Acceptable for the author. A genuine trust barrier when asking strangers. |
| 4 | "Fully exit and start a new session" | MCP servers capture environment at session start, so the natural set-it-and-check loop fails silently. |

Steps 1 and 4 are the same underlying defect: credentials are wired through
the shell environment instead of being resolved at server launch.

**Source: verified** — read from `SETUP.md`, `.mcp.json`,
`plugins/metricbraid/commands/metricbraid-init.md` and the quick starts in
this repository on 2026-12-07.

---

## 2. Will users still query inside a harness?

**Yes, under every recommended option — and that is the correct outcome, not
a limitation to engineer away.**

MetricBraid is a reasoning layer. It has no UI of its own and needs none. What
it needs from its host is a capable model, the ability to read project
instructions or load a skill, and the ability to call tools. Claude Code,
claude.ai, Cowork, Codex, Gemini CLI and Cursor all supply those. The
framework is deliberately agent-agnostic and should stay that way.

What the recommended options change is **which** harness, not whether there
is one:

| Route | Harness | Audience it opens |
|---|---|---|
| Today | Claude Code (terminal) | Developers |
| Plugin directory listing | claude.ai, Cowork, Claude Code | Anyone with a paid Claude plan |
| Desktop bundle | Claude Desktop | People who will never open a terminal |
| Cloned repository | Codex, Gemini CLI, Cursor | Developers on other agents |

The directory route is the important one. It moves the primary surface from a
terminal to a chat window while changing nothing about the model underneath.
That is most of the accessibility gain available, and it costs nothing.

### Why not leave the harness entirely

Two architectures would remove the harness, and both are worse:

**A standalone app with embedded inference.** You would pay for every query.
MetricBraid answers are long-context by design — the routing rules alone are
roughly 12,000–15,000 tokens before any sensor payload — and interpretive
requests pull weeks of history. You would be funding other people's health
analysis indefinitely, and you would have to rebuild the agentic loop, file
reading and browsing that the harness already gives you for free.

**A web app with bring-your-own API key.** No inference cost to you, but
obtaining an API key is the same developer barrier as registering an OAuth
app. It trades one gate for another and loses the harness tooling.

The harness is doing real work here: tool calling, multi-step retrieval, file
handling, and the model itself. Replacing it means rebuilding all of that to
arrive at a worse product. **Recommendation: stay in the harness, and spend
the effort on reaching better harnesses instead.**

---

## 3. Garmin: verified 2026-12-07

Garmin reopened the Connect Developer Program on 21 October 2026. The free
**Personal API Key** is real, self-serve and read-only. The three questions
that blocked this route have now been checked against Garmin's own pages and
its own agreement PDF. Two are resolved favourably. One is resolved
unfavourably and is the real constraint.

### 3.1 The AI-use restriction: resolved — it is not a prohibition

The 2026 Developer Program Agreement does contain artificial-intelligence
clauses. They are **transparency and consent obligations, not a ban on using
the data with AI.** Section 15.10 requires an AI Transparency Statement which
shall:

> clearly inform end users of the nature and purpose of any processing or
> training by artificial intelligence systems

and comply with legal obligations covering use of end user data with AI
systems, "including mechanisms for (i) obtaining explicit consent from each
end user before initiating any processing of end user data; (ii) allowing end
users to withdraw such consent easily at any time". Section 15.7 refers to
"the artificial intelligence transparency requirements".

Two things follow. First, the obligation is owed **to end users** — people
whose data a licensee processes. Where the operator and the end user are the
same person, as in a locally run personal tool, there is no third party to
notify or to obtain consent from. Second, these clauses are **new in the 2026
revision**: the 2023 revision of the same agreement contains zero occurrences
of "artificial intelligence", "machine learning" or any equivalent. Garmin
added an AI disclosure regime rather than an AI prohibition.

**Source: verified.** Extracted from the agreement PDF at
`www8.garmin.com/en-US/GARMINCONNECTDEVELOPERPROGRAMAGREEMENT/` (19 pages,
FRM-0952 Rev. B, PDF created 2026-03-03) and compared against the 14-page 2023
revision at `developerportal.garmin.com`. Text was decompressed locally
because the PDF streams are Flate-encoded.

### 3.2 Which document actually governs: the Program Agreement does not

This is the more important finding. **The Developer Program Agreement is the
business/organisation agreement and does not appear to govern Personal API
keys at all.** The 19-page agreement contains no occurrence of "Personal API",
"tier", "Starter" or "Enterprise". Garmin's own FAQ draws the line explicitly:

> The Personal API provides access to an individual user's own data using a
> self-generated API key. The Garmin Connect Developer Program is designed for
> organizations building integrations for multiple users and includes
> commercial business APIs and enterprise options.

So the AI clauses in 3.1, and the restrictive business clauses in 3.4, are
most likely **not the operative terms for a personal key.** The operative
document is the separate "Personal API Supplemental Terms", which is presented
during key creation at
`connect.garmin.com/app/settings/personalApiToken` and is therefore behind an
individual Garmin Connect login.

**That document could not be read, and remains the one genuine gap.** It is
cheap to close: create a key, read the terms on the acceptance screen before
accepting. Secondary sources quoting it report two short clauses — personal
use only and no key sharing, plus rate limiting — and report no AI clause,
but they quote two *different* wordings, so the governing text is unconfirmed.

### 3.3 Distribution scope: resolved favourably

Garmin's FAQ states the intended audience in terms that describe this project
almost exactly:

> It is intended for developers, hobbyists, data enthusiasts, and individuals
> who want to build personal applications using their own Garmin data.

And the limit:

> The Personal API is intended for individual Garmin users who want
> programmatic access to their own data. It is not intended for commercial
> applications serving multiple end users.

MetricBraid is free, open source, runs locally, and would have each user
generate their own key for their own data. That is not a commercial
application serving multiple end users. The restriction that matters is on
**sharing a key** and on **serving other people from one key** — neither of
which this architecture does. The local-first design, chosen for other
reasons, is what makes this route available.

A hosted MetricBraid service would be excluded. That is a second independent
reason to keep the hosted option rejected.

**Source: verified** from Garmin's Personal API FAQ, read 2026-12-07.

### 3.4 Business-agreement clauses worth knowing anyway

Relevant if a Starter/Business tier is ever considered, and a useful picture
of Garmin's posture. All verified from the 2026 PDF:

- **4.1** grants a "limited, non-exclusive, non-transferrable, revocable, and
  non-sublicensable" licence, to use API data "solely for internal business
  purposes".
- **5.1(e)** forbids selling, leasing, sharing, transferring or sublicensing
  the licence key, providing API access, or deriving income from the API
  "without Garmin's prior written permission".
- **5.1(o)** forbids making the API available to any third party, "including
  without limitation by making the API available on a network where it is
  capable of being accessed by more than one device at any time".
- **5.1(d)** forbids using the API "to operate any application where human
  life may be at stake". This aligns with the existing safety boundary and is
  worth citing there.
- **8.4** forbids press releases or public statements "regarding Garmin, this
  Agreement, or the subject matter hereof" without prior written approval.
  Notable for a public repository that documents a Garmin integration, if the
  business agreement ever applies.
- **9.2** lets Garmin terminate on thirty days' written notice; **9.4**
  terminates the agreement "immediately and automatically, without any notice"
  on any violation by the licensee.
- **10.1** confirms no licence fees are currently due, but "Garmin reserves
  the right to charge fees for future use of or access to the API in Garmin's
  sole discretion".
- **4.6** grants Garmin a broad, uncompensated licence over Licensee Data,
  including the right to create derivative works and sublicense.

### 3.5 Endpoint coverage: resolved unfavourably — this is the real constraint

The Personal API Swagger specification lists **28 read endpoints**, all GET,
against `https://personal.connectapi.garmin.com` (and
`https://personal.connectapi.garmin.cn`). Enumerated in full below, grouped as
Garmin groups them, with the rule each would feed.

The routing column is a **first reading, not a decision.** Capability classes
are declared per device in `devices.yaml`, and the record carries the class,
not the endpoint. An endpoint is a transport; it does not assign a rule. Two
entries are flagged because they would be easy to route wrongly.

#### Activity — 6 endpoints

| Endpoint | Supplies | Would feed |
|---|---|---|
| `/activitylist-service/activities/search/activities` | Activity list and search | Rule B or C, per record |
| `/activity-service/activity/{activityId}` | Activity detail, incl. training effect and RPE | Rule B, `event` |
| `/activity-service/activity/{activityId}/workouts` | Associated workout structure | Rule B, `event` |
| `/download-service/files/activity/{activityId}` | Original `.FIT` file | Rule B, both channels |
| `/activity-service/activity/activityTypes/simple` | Activity type vocabulary | Dedup type-consistency check |
| `/wellnessactivity-service/activity/summary/range/{fromDate}/{untilDate}` | Wellness activity summaries over a range | Rule C, `incidental` |

#### Health — 19 endpoints

| Endpoint | Supplies | Would feed |
|---|---|---|
| `/sleep-service/sleep/dailySleep` | Daily sleep, incl. sleep score, sleep need, naps | Rule A, `passive` |
| `/sleep-service/sleep/dailySleepSummariesByDate` | Sleep summaries by date | Rule A, `passive` |
| `/hrv-service/hrv/{calendarDate}` | Single-date HRV | Rule A, `passive` |
| `/hrv-service/hrv/daily/{fromDate}/{toDate}` | HRV range, incl. a baseline score | Rule A, `passive` |
| `/wellness-service/wellness/dailyHeartRate` | Daily heart rate, incl. resting HR | Rule A, `passive` |
| `/wellness-service/wellness/bodyBattery/reports/daily` | Body Battery daily reports | Rule A, `passive` — composite |
| `/usersummary-service/stats/stress/daily/{startDate}/{endDate}` | All-day stress | Rule A, `passive` — `unvalidated` |
| `/usersummary-service/stats/steps/daily/{startDate}/{endDate}` | Daily steps | Rule C, `incidental` |
| `/usersummary-service/usersummary/daily` | Daily user summary | Rule A or C, per metric |
| `/usersummary-service/v2/dailysummaries` | Movement, calories, HR, intensity minutes, stress, Body Battery, hydration, respiration, pulse ox, jet lag | Mixed — split per metric |
| `/metrics-service/metrics/maxmet/daily/{startDate}/{endDate}` | **VO2max** / MaxMet | Rule B, derived |
| `/wellness-service/wellness/daily/spo2acclimation/{calendarDate}` | SpO2 and acclimation | Rule A, `passive` — `unvalidated` |
| `/usersummary-service/stats/hydration/daily/{startDate}/{endDate}` | Daily hydration | Self-reported, not sensed |
| `/weight-service/weight/range/{startDate}/{endDate}` | Weight over a range | Rule A, `passive` |
| `/weight-service/weight/all/{startDate}/{endDate}` | All weight entries | Rule A, `passive` |
| `/goal-service/goal/user/effective/weightgoal/{startDate}/{endDate}` | Effective weight goals | User context, not an observation |
| `/fitnessage-service/fitnessage/v2/{calendarDate}` | Fitness age | Composite — `unvalidated` |
| `/biometric-service/heartRateZones/v2` | Heart-rate zone settings | Configuration, not an observation |
| `/nutrition-service/food/logs/{date}` | Logged food | **Mirror, not a Rule D source — see below** |

#### Women's Health — 2 endpoints

| Endpoint | Supplies | Would feed |
|---|---|---|
| `/periodichealth-service/menstrualcycle/summary/{calendarDate}` | Cycle summary | Rule A, `passive`; confounder context |
| `/periodichealth-service/menstrualcycle/dayview/{calendarDate}` | Detailed cycle day view | Rule A, `passive`; confounder context |

#### User Profile — 1 endpoint

| Endpoint | Supplies | Would feed |
|---|---|---|
| `/userprofile-service/userprofile/settings` | Profile settings, incl. unit system | Context — units and display only |

#### Two entries that must not be routed naively

**`/nutrition-service/food/logs/{date}` is a mirror, not a source.** The
existing rule is explicit: a nutrition endpoint on a sensor platform "is only
populated if a pasted batch was deliberately pushed there. If it ever
disagrees with the user's own log, the user's log governs and the mirror is
stale." Rule D sits outside the capability model, and an available endpoint
does not change that. Reading this endpoint and treating it as intake would be
a silent rule violation that nothing in the pipeline would catch.

**`/usersummary-service/v2/dailysummaries` returns several channels at once.**
It bundles movement, calories, heart rate, intensity minutes, stress, Body
Battery, hydration, respiration, pulse ox and jet lag in one payload. One
response therefore produces observations under different rules with different
confidence grades, and its calorie field is `unusable` for reasoning whatever
else in the same payload is fine. Convenient to fetch, easy to flatten
wrongly.

#### Count correction

I earlier wrote 24 endpoints in this document; the specification lists 28
(6 activity, 19 health, 2 women's health, 1 user profile). The corrected count
also matches the independent secondary report of "28 Personal endpoints,"
which now corroborates rather than conflicts.

**Confirmed absent.** No endpoint exists for:

- training status
- training readiness
- training load balance, or acute/chronic load as a series
- race predictions
- endurance score
- lactate threshold
- recovery time
- hill score and running tolerance
- gear/shoe association
- activity splits as a dedicated endpoint, and weather

So the earlier concern was correct, with one correction: **VO2max is
available** — a hands-on report claiming otherwise is contradicted by the
published specification.

This is a genuine capability regression against the unofficial server's 110+
tools, and it lands squarely on the running workflow, which currently reads
training load, training status and race predictions.

**But it is a smaller loss than it looks, and arguably an improvement.** Every
absent item is a Garmin *proprietary composite score*, not a measurement. The
framework's own analytical standards already say to:

> distinguish raw physiological measurements (HR, HRV in ms, sleep stage
> durations) from proprietary composite scores (readiness, training status,
> body battery) [... and] look at the underlying contributors rather than just
> reporting the score.

The official API supplies the underlying contributors — per-activity data and
FIT files, which carry training effect and per-session load — and withholds
the composites. Computing training load from per-activity data would put the
derivation inside the framework, where its basis is stateable, instead of
importing an opaque vendor number the rules already treat with suspicion.
That is more work, and it is more consistent with the project's own position.

**Source: verified** from the Personal API Swagger specification, read
2026-12-07.

### 3.6 Token mechanics, verified

- Key lifetime is chosen at creation: 30, 90, 180 days or one year. Garmin
  emails a reminder about a week before expiry.
- The key is displayed **once**. Lost keys must be deleted and regenerated.
- Keys are revocable at any time; deleting one invalidates its access tokens.
- The key is not used directly. It is exchanged at
  `POST personal.connectapi.garmin.com/personalapitoken-service/personal-api/personal-api-key/token`
  with an `Authorization: ApiKey <key>` header for an OAuth2 access token.
- **Access tokens last 24 hours** or until the key expires, whichever is
  first. **Refresh tokens are not supported** — request a new token instead.

This matters for Phase 1a: the Garmin flow would need the same
resolve-at-launch treatment as Oura, and for the same reason. One helper
pattern covers both.

### Oura, for contrast

The current design is already right. Each user registers their own
application, so Oura's **10-user cap before approval never applies** — that
cap binds a single shared application. The API is free for personal and
commercial use.

Two things worth documenting that are not currently prominent:

- **Gen3 and later ring owners need an active Oura Membership** or the API
  returns nothing for them. *(secondary)*
- PAT deprecation in December 2025 is already handled thoroughly in
  `SETUP.md` and `CLAUDE.md`. *(verified in this repo; the deprecation itself
  is secondary — Oura's own docs still list PATs alongside OAuth2.)*

---

## 4. Proposed phases

Effort is relative, not estimated in hours.

### Phase 1 — Free, low risk, do these together

**1a. Fix credential resolution at launch and during requests.** Resolve the
Oura token when the MCP server starts and before each Oura API request rather
than through the user's shell profile. **Correction approved 2026-12-07:**
launch-time resolution alone cannot prevent expiry inside an existing server;
`oura-ring-mcp` 0.1.4 retains the token in its client. Runtime renewal is part
of Task 1. This removes profile editing and expiry-driven session restarts.
First-run disconnected servers still need reconnecting, and changed inherited
environment variables still require a new client session.

*Effort: low. Cost: $0. Risk: low — a local change to how an existing helper
is invoked.*

**1b. Submit to the official Claude plugin directory.** One listing "reaches
people on claude.ai, in Cowork, and in Claude Code." Submission is from
`claude.ai/directory/manage` and requires a paid claude.ai plan; on Pro, Max
and Ultra you submit from your own account. Run
`claude plugin validate ./your-plugin --strict` first, noting that "the portal
applies additional directory rules that the CLI doesn't check, so a clean
local run doesn't guarantee a clean portal validation." Some components are
Claude Code-only and do not load on claude.ai or Cowork — check per-component
support before submitting. No publishing fee is stated.

`.claude-plugin/marketplace.json` is **not** deprecated. A third-party blog
claimed it was being phased out for third-party plugins; the official
documentation does not say this and describes it as the current mechanism for
a self-hosted marketplace. The existing route keeps working.

*Effort: low. Cost: $0 beyond an existing paid plan. Risk: low. Biggest reach
per unit of work in this document. **Source: verified** from the official
publishing documentation.*

**1c. Make the zero-auth lane the front door.** The local-data route needs no
credentials, and Rule D is the standing proof that the framework needs no
server. Restructuring the entry point so "paste an export, ask a question"
comes first and live integrations are the upgrade would let someone evaluate
MetricBraid in about two minutes instead of an afternoon. For iPhone users,
Health Auto Export is $2.99 one-time for Basic, or $6.99/year to $24.99
lifetime for Premium background exports — the user's cost, not the project's.

*Effort: low, mostly documentation. Cost: $0. Risk: low.*

### Phase 2 — After Phase 1 lands

**2a. A Claude Desktop `.mcpb` bundle.** A double-click install without
hand-editing MCP configuration. Initial provider login retains the existing
terminal flows. Secrets are declared in `user_config` and passed as
`${user_config.KEY}`, with `"sensitive": true` masking the input and storing it
securely. MCPB bundles run over local stdio. The guide's "No OAuth required"
does not prohibit a server's own provider OAuth flow; the manifest defines no
host-managed OAuth registration or refresh mechanism. Oura retains the local
helper from 1a. Privately distributed bundles require manual updates.

**Approved 2026-12-07:** one combined local gateway, with unchanged
authentication and exact dependency pins. The MCPB v0.4 UV runtime reuses
`mcp==1.30.0`; providers default off, and configuration is read from a
user-selected registry. Framework and evidence ship unchanged. The local
builder excludes personal files and caches. See the
[desktop quick start](2026-12-07-claude-desktop-quick-start.md).

*Effort: medium. Cost: $0. **Source: verified** on 2026-12-07 from the
[official desktop guide](https://claude.com/docs/connectors/building/mcpb),
[manifest specification](https://github.com/modelcontextprotocol/mcpb/blob/main/MANIFEST.md),
and [private-update guidance](https://support.claude.com/en/articles/10949351-getting-started-with-local-mcp-servers-on-claude-desktop).
Native installation/UI, host UV compatibility and real-account checks remain
manual; CLI/schema validation is not proof of those behaviors.*

**2b. Device detection instead of a device interview.** `devices.yaml` is
currently authored by the user through an interview covering capability
classes, sensor placement and tiebreaks — the most conceptually demanding
step in setup, and the one most likely to be filled in wrongly. The connected
APIs can already report hardware: Garmin exposes `get_devices`, Oura exposes
`get_ring_info`. Detecting what is connected and presenting a drafted registry
for the user to **confirm or correct** turns authorship into review.

This must not weaken the existing safety property. The framework requires that
a device's presence declares capabilities only, and that a missing device is
asked about rather than inferred. So: detection drafts, the user confirms, and
nothing is routed from an unconfirmed draft. Detection is a convenience over
the interview, never a replacement for the user's declaration.

*Effort: medium. Cost: $0. Risk: medium — needs care not to let detection
become silent inference.*

**Task 5 local implementation, approved 2026-12-08:** setup offers only the
selected providers' hardware metadata and otherwise uses a manual interview.
The desktop gateway's read-only draft tool retains candidate identities, omits
serial/account identifiers and leaves capabilities and sensor placement
unresolved. It does not write a registry. All setup paths require review of
current use and declarations, then explicit confirmation of the exact diff;
changed proposals need confirmation again. Existing IDs, known defects and
preferences are preserved. No routing, authentication or pin changes.

Verified against the pinned sources: Garmin's
[`get_devices`](https://github.com/Taxuspt/garmin_mcp/blob/a2ca5fcac34524b83814fe2fcf3d479f8a75983f/src/garmin_mcp/devices.py)
returns a curated JSON device list (also wrapped by FastMCP); Oura's
[`oura-ring-mcp` 0.1.4](https://www.npmjs.com/package/oura-ring-mcp/v/0.1.4)
formats `get_ring_info` as Markdown hardware sections. Neither response proves
current wear, capability classes or sensor use. These are candidate inputs,
never active routing configuration.

### Phase 3 — Only if the Garmin terms permit

**3a. Offer the Garmin Personal API Key as the default route**, and retain the
unofficial server as an explicitly chosen option for users who want Garmin's
composite training metrics. Verification items 1 to 3 are now closed; see
section 3 for what each resolved to and the revised verdict in section 7.

*Effort: medium. Cost: $0. Risk: medium — a confirmed loss of composite
training metrics, offset by a legitimate, revocable, password-free route.
Read the Personal API Supplemental Terms at key creation first (item 4).*

### Rejected

**A hosted multi-user service.** Would require Garmin Starter approval, Oura
application approval past ten users, and hosting at roughly $5–50/month. The
decisive objection is not cost: it would make this project the custodian of
other people's health data, with the GDPR exposure, breach liability and
security burden that follows. The local-first, each-user-holds-their-own-
credentials architecture is a genuine feature of a personal health tool. Every
option that simplifies setup by centralising it transfers that risk to the
maintainer.

**A commercial aggregator.** Terra at roughly $399–499/month, ROOK around
$399/month, Thryve from about €499/month, Spike from about $450/month. These
solve multi-device OAuth elegantly and eliminate the economics of a free tool.
Relevant only if MetricBraid becomes a paid product. *(secondary, and largely
competitor-published — verify with vendors if this is ever revisited.)*

### Watch, do not adopt

**`open-health-sync`** (AGPL-3.0, Go plus Postgres) ships a read-only MCP
server over stdio and Streamable HTTP, and aims at Apple Health, Health
Connect, Oura, WHOOP, Withings, Fitbit and Dexcom. Conceptually it is the
right shape: one MCP server instead of one per provider, which would collapse
the integration layer entirely. But it sits at v0.0.1–0.1.0 with disputed
connector coverage — one review reported only two working connectors, and
forks list Oura and Garmin as planned rather than shipped. Not a dependency
yet. Worth adding to `evidence/watchlist.yaml` as an infrastructure item.

---

## 5. Beyond packaging

These are not distribution work, but two of them affect adoption more than
anything in Phase 2, and one is a correctness improvement.

**Make deduplication deterministic.** This is the strongest single
recommendation in this document. Deduplication is currently prose that a model
executes: a ±12 minute overlap buffer, within-source duplicate collapse,
activity-type and duration consistency checks, and the requirement not to
over-merge. That is interval arithmetic and set logic — precisely what code
does reliably and what language models do least reliably. A small local tool
that accepts candidate records and returns collapsed observations against
`spec/routed-observation.schema.json` would make the most error-prone step
auditable, reduce what the model must hold in context, and let the existing
fixtures grade a function instead of a behaviour. The schema already exists,
so there is a contract to code against. The model would keep the judgment
calls — whether two bouts inside the buffer are genuinely one event — while
the arithmetic stops being probabilistic.

**Task 6 local implementation, 2026-12-08:** a two-step JSON tool first
inspects intervals, then applies the caller's explicit event/channel plan.
The [contract and fictional example](2026-12-08-deterministic-deduplication.md)
document the CLI, gateway, audit output, mutual-overlap safeguard and bounded
batch size. It does not fetch records or establish complete daily coverage.
The maintainer approved clarifying `duplicate_collapsed` for confirmed
duplicates between auto-detected sources; no source-selection or confidence
rule changed. Task 5 merged in PR #35; Task 6 remains a separate change against main.

**Publish the conformance suite as a trust asset.** Twelve adversarial routing
cases with stated expected outcomes, a structured grading mode, and recorded
cross-agent behaviour reports is unusual rigour, and almost nobody will
discover it. Two moves: surface a conformance summary where a newcomer sees it,
and expose a self-test users can run against their own installation to confirm
their setup routes correctly. A framework that can demonstrate it routes
correctly is far easier to trust than one that asserts it, and this is already
built — it just is not visible.

**Task 7 local scope, 2026-12-08:** surface the existing suite in both READMEs
and add a [quick check guide](../fixtures/README.md#check-your-checkout).
Offline self-tests validate the fixture/grader machinery. Actual model
adherence needs a separate model run and prose review; host setup needs its
own verification prompt. The historical 24/24 routing result is dated and
qualified, never represented as a fresh benchmark or clinical validation.
No new runner, model call, integration, release or remote publication is part
of this documentation task.

**Cut the default project context cost — Task 8.** Before this task,
`CLAUDE.md` was 49,810 bytes and the plugin skill was 29,045 bytes. The earlier
claim that Codex loaded the full framework on every session was too broad:
its `AGENTS.md` already limits loading to analysis. The benefit here is the
smaller project entry file where `CLAUDE.md` is loaded automatically, not a
measured reduction in full-analysis context or a proven adherence improvement.

**Approved 2026-12-08:** keep the entry file and safety gates, and move the
complete rules to [one canonical reference](../spec/2026-12-08-routing-framework.md).
Analysis still reads the reference in full. Plugin setup installs both files
without overwriting existing work, the gateway returns the entire framework,
and tool-disabled fixture runners explicitly append it. Missing or changed
required references block analysis rather than silently falling back.
Packaged copies are generated from that canonical file. The condensed plugin
skill remains, so plugin analysis also incurs the full reference's context;
this conservative split claims no analysis-token or model-quality gain.
Native host loading and fresh model adherence remain separate verification.

**Lead with the before-and-after — addressed in Task 3.** The fictional
"12 workouts, 5,840 calories" answer is contrasted with six distinct sessions,
channel-specific routing and refusal of a calorie conclusion directly below
the README's opening statement. The original recommendation to move that
example to the first screen is complete; no duplicate example or additional
front-page restructuring is needed.

**Let users contribute evidence.** Device dossiers do not transfer between
devices, so coverage can only grow per device, and the maintainer cannot own
all of it. The source-quality bar is already written down and already excludes
vendor marketing, which makes contributions reviewable against a stated
standard. A contribution template for `evidence/devices/` plus a review
checklist would let the evidence layer scale with users instead of with
maintainer hours. Sharing `devices.yaml` presets for common setups would also
reduce the hardest setup step for the next person with the same hardware.

**Task 9 local implementation, 2026-12-08:** reuse the existing
[dossier template](../evidence/devices/TEMPLATE.md), strengthen source records,
and add a [contribution guide and reviewer checklist](../evidence/2026-12-08-contribution-guide.md).
The guide retains the existing validation bar and separates proposed findings,
reviewed candidates, pending full-text leads and excluded accuracy sources.
It accepts no evidence or confidence upgrade by itself. Existing commented
presets remain inactive and unchanged; new presets or registry changes need
separate scope rather than being bundled with a dossier contribution.

**Plan for the failure mode of success.** Easier installation means people
will arrive with unconfigured registries and medical questions. The safety
boundary and the "devices with no dossier" rules already handle this
correctly, and the system is unusually honest about how little some numbers
support. At larger scale that honesty needs to be more prominent, not better
hidden, and it should not be softened to make onboarding feel smoother.

---

## 6. Cost summary

| Path | Project cost | User cost | Effort | Verdict |
|---|---|---|---|---|
| Credential resolution at launch | $0 | $0 | Low | **Do (1a)** |
| Plugin directory listing | $0, needs paid claude.ai plan | $0 | Low | **Do (1b)** |
| Zero-auth front door | $0 | $0–25 one-time, optional | Low | **Do (1c)** |
| `.mcpb` desktop bundle | $0 | $0 | Medium | Phase 2 |
| Device detection | $0 | $0 | Medium | Phase 2 |
| Garmin Personal API Key | $0 | $0 | Medium | Viable; terms checked |
| Deterministic deduplication | $0 | $0 | Medium | Strongly recommended |
| Garmin Starter tier | $0, approval required | $0 | High | Not needed |
| Hosted service | $5–50/mo plus liability | $0 | High | Rejected |
| Commercial aggregator | $300–500/mo | $0 | Medium | Rejected |
| Garmin Enterprise | $1,000 + per-MAU from Apr 2027 | $0 | High | Rejected |

---

## 7. Verification queue

Updated 2026-12-07. Items 1 to 3 are closed; see section 3.

| # | Item | Status |
|---|---|---|
| 1 | Garmin AI-use restriction | **Closed.** AI clauses exist in the 2026 business agreement but impose transparency and end-user consent duties, not a prohibition. New in 2026. Does not block this route. |
| 2 | Garmin distribution scope | **Closed.** Garmin's FAQ names "developers, hobbyists, data enthusiasts, and individuals who want to build personal applications using their own Garmin data". Each-user-own-key fits; a hosted service does not. |
| 3 | Personal API endpoint coverage | **Closed, unfavourably.** 28 endpoints, enumerated in 3.5. VO2max is available. Training status, readiness, load balance, race predictions, endurance score, lactate threshold and recovery time are not. See 3.5. |
| 4 | **Personal API Supplemental Terms** | **Open — the remaining gap.** Login-gated at the key-creation screen. Read it on the acceptance screen before accepting. Confirm it contains no AI clause and permits a locally run tool. |
| 5 | Directory component support and credential policy | **Partly closed.** Approved exact pins applied locally and MCP discovery checked. Portal acceptance of Git revision pins remains unverified. Holds permit submission but require review before publication. Credential-cache eligibility, file/endpoint policy interpretation, Cowork setup, name availability and portal results remain unverified. |
| 6 | Oura PAT status and membership requirement | **Open.** Confirm against Oura's own documentation; the PAT deprecation is currently secondary, and Oura's docs still list PATs. |
| 7 | MCPB authentication boundary | **Closed for Task 4's design.** Local stdio and sensitive settings verified against primary docs. No host-managed OAuth mechanism is declared; the earlier blanket prohibition was too broad. Keep the existing provider helper and renewal flow. |

### Task 2 directory preflight — 2026-12-07

**Local preparation, not directory approval.** Claude Code **2.1.293** reports
`✔ Validation passed` for
`claude plugin validate ./plugins/metricbraid --strict`. Its JSON report has
`success: true`, with no errors or warnings. The
[publishing guide](https://code.claude.com/docs/en/plugins/publish)
distinguishes this syntax/schema check from the portal's additional checks.
Review also ran strict validation separately on `plugins/metricbraid/skills`
and `plugins/metricbraid/commands`; both passed. The brief's local preparation
criteria pass, but its finish line of submission without further investigation
is **not met** while the external decisions below remain open.

Inventory: 27 tracked plugin files; largest 50,052 bytes; README already above
40 words; manifest declares MIT. No tracked symlinks, top-level `bin/`, or
package-source configuration files were found. These are local observations,
not a portal validation result.

#### Component support

**V** = documented component support; **U** = bundle-specific operation not
verified. The official
[support table](https://claude.com/docs/plugins/platform-support) covers skill,
command and local-server loading. The
[skill resource guide](https://claude.com/docs/skills/how-to) covers referenced
files; it does not establish that top-level plugin helpers work in chat.

| Shipped component | claude.ai chat | Cowork | Claude Code |
|---|---|---|---|
| `skills/health-data-routing/SKILL.md` | V: loads | V: loads | V: loads |
| Skill `references/` | V: skill resources | V: skill resources | V: skill resources |
| `commands/metricbraid-init.md` | V: loads as a skill; setup U | V: command loads; setup U | V: command loads; full interactive setup U |
| `templates/CLAUDE.md`, `templates/devices.yaml`, `templates/food-log.example.csv` | U: top-level copy workflow | U: top-level copy workflow | Init copy paths inspected; assets, not automatic instructions; interactive copy U |
| `scripts/oura_auth.py` | U: standalone workflow | U: terminal, browser and home-cache access | Offline helper tests pass; real consent U |
| `scripts/oura_mcp_launch.py`, `oura_mcp_runtime.cjs` | V: local MCP route ignored | V: local-server type; runtime U | Offline renewal/path tests pass; live API U |
| `.mcp.json`: Garmin | V: ignored | V: local sessions only; auth U | V: local server; live auth U |
| `.mcp.json`: Oura | V: ignored | V: local sessions only; auth U | V: local server; live auth U |

Manifest metadata is read across surfaces; README/SETUP are documentation,
not executable components. See the official
[folder reference](https://claude.com/docs/plugins/build).
No authenticated host installation was performed. A registry must still be
supplied and confirmed before routing; an unavailable integration stays visible.

#### Known directory findings and unresolved decisions

The [directory checklist](https://claude.com/docs/plugins/pre-submission-checklist)
distinguishes **Blocks** (fix before submitting) from **Policy hold** (submission
allowed, reviewer decision before publication). Current findings are:

- **Pinning remediation applied locally:** the approved Garmin Git revision,
  MCP version and Oura package version now appear in the launch paths and
  matching setup command. The portal's treatment of a Git commit pin is still
  unverified; no portal pass is claimed.
- **Expected holds:** the Python MCP entry point, inherited credentials, and
  package execution even after pinning. These do not alone require a rewrite
  or prevent submission. Wrapping an unpinned launcher does not cure it.
- **Unknown until portal/reviewer:** name availability, security scan and
  acceptance of the private OAuth cache. No portal report was obtained.

Only the approved dependency references changed; credential flows remain
unchanged. The listing README discloses local code, downloads, provider/session
data flow and the existing non-diagnostic boundary.

The [Directory Policy](https://support.claude.com/en/articles/13145358-anthropic-software-directory-policy)
also calls for a privacy-policy link, verified support contact, reviewer test
account/sample data, three working examples, and endpoint ownership or an
approved-connector exception. `SECURITY.md` is not asserted to satisfy a
privacy policy. The README now gives three example requests; live execution
and reviewer-access arrangements remain unverified. The maintainer must
resolve their applicability; no terms were accepted or compliance claimed.

In particular, policy **1.G** restricts extraction from user-generated/uploaded
files, while **3.F** requires endpoint control with an approved-connector
exception. Their application to this export-based framework and third-party
local servers needs Anthropic clarification. User approval cannot waive these
requirements; no contact with Anthropic was made.

#### Approval and owner-action register

| Item | Approval or action needed | Recommended scope and practical effect |
|---|---|---|
| Exact dependency pins | **Approved 2026-12-07; applied locally** | Oura package, Garmin Git revision and MCP dependency frozen in launch definitions and matching setup commands. Startup and MCP discovery checks passed below. No provider migration, new library or credential change. Pins need deliberate future maintenance; transitive dependencies can still resolve and holds can remain. |
| Credential integration | **Conditional approval**, only if a change becomes necessary | Keep Task 1's working OAuth cache for now and seek reviewer clarification. A migration to sensitive `userConfig`, or removal of environment overrides, changes authentication and backward compatibility; propose it separately first. |
| Privacy/support and reviewer access | **Your factual input and approval of public commitments or access** | Confirm the privacy-policy/support contact and any retention statements. Agree on synthetic examples and, if required, a dedicated reviewer account. Do not share personal wearable credentials or real health records. No account was created or shared. |
| Portal, compliance and release | **Maintainer action and separate publication approval** | Validate the intended published commit in your account, review policy findings and terms, then explicitly approve submission/release. No portal, contact, webhook, version, tag or publication change is authorised by this local review. |

The **approved pins**, applied locally on 2026-12-07, are:
`oura-ring-mcp@0.1.4`, Garmin revision
`a2ca5fcac34524b83814fe2fcf3d479f8a75983f`, and `mcp==1.30.0`.
The [Garmin revision's project file](https://github.com/Taxuspt/garmin_mcp/blob/a2ca5fcac34524b83814fe2fcf3d479f8a75983f/pyproject.toml)
requires MCP `>=1.28.1,<2`; the pinned version meets that declared range. Package
versions were checked against the [Oura registry](https://registry.npmjs.org/oura-ring-mcp/0.1.4)
and [MCP registry](https://pypi.org/pypi/mcp/1.30.0/json).

Local compatibility verification installed the approved versions in disposable
storage with a separate home and package caches. Garmin imported with MCP
**1.30.0** under Python **3.12**, and the pinned `garmin-mcp-auth --help` command
passed. The actual Garmin server and Oura launcher/server both completed MCP
`initialize` and `tools/list` using protocol **2025-03-26**, exposing **157**
and **27** tools respectively with input-schema objects. Oura used Node
**20.20.2** and the Python **3.9.6** helper. Provider networking was disabled
after package installation; no `tools/call`, real account or health data was
used. The temporary installations and generated Oura cache were removed.

All **19** focused auth/runtime regressions passed after pinning, including
simulated expiry, refresh contention, reauthorisation recovery and static
overrides. The authentication helper and runtime renewal hook are unchanged.
This verifies installation, startup and MCP discovery compatibility, not live
credential-dependent API behavior or every operating system. Transitive
dependencies still resolve; no complete dependency lockfile was introduced.

Do not switch authentication merely to avoid a hold: the
[platform table](https://claude.com/docs/plugins/platform-support) says Cowork
does not prompt for `user_config` values and skips configurations when a
referenced option has no default. That trade-off needs testing and a separate
decision; no secret should be supplied as a default to work around it.

#### Maintainer handoff and release timing

After publishing the approved pins and resolving owner/policy questions, use Repository
`drleahzou/MetricBraid`, Plugin path `plugins/metricbraid`, and the intended
release branch/tag in the portal. These are the
[documented source fields](https://claude.com/docs/plugins/submit).
Validate that exact published commit, resolve blocking findings, inspect the
reported surfaces, and review the data-handling/contact fields before submission.
Name availability and portal/security-scan results remain unverified. No
submission, account change, webhook, tag or release was created in Task 2.

Metadata keeps the stable name, author, URLs, MIT license and version **0.3.0**.
Descriptions now qualify Claude Code setup and local integrations;
`source-routing` replaces the ambiguous `sensor-fusion` keyword/tag in both
manifests. GitHub's current repository description still fits; it was not changed.
Record each task in its PR. At the next approved release, increment the manifest
version, tag it and publish GitHub release notes together. Keeping 0.3.0 across
commits does not deliver those commits to existing plugin installs through
normal updates, as the publishing guide explains. A Phase 1 release after
Tasks 1–3 is the recommended default; an earlier release is a separate decision.
Do not use `evidence/CHANGELOG.md` for packaging-only release notes.

### Revised verdict on Phase 3

Not blocked on legality, and no longer blocked on terms in any way that looks
likely to bite. It is now a **product decision about composite scores**:

- Migrating gains a legitimate, officially supported, password-free route with
  revocable per-user keys — a material credibility and trust improvement, and
  the thing that makes the project defensible to recommend to strangers.
- Migrating loses Garmin's composite training metrics unless the framework
  derives its own from per-activity data and FIT files.

The least-risk path is **both**: official Personal API as the default and
recommended route, with the unofficial server retained as an explicitly chosen
option for users who want the composite training metrics and accept the
trade-off. That keeps the running workflow whole while making the default
honest. It also means the running workflow must state which route produced a
training-load number, because the two are not interchangeable — which is
precisely the kind of provenance the framework already requires.

## 8. Open questions for the maintainer

- Is the goal reach, or the right users? Phase 1 optimises for reach. A
  narrower entry point — one sharp question like "which heart rate should I
  trust for this workout, and why" — might convert better than a general
  framework, and would be a smaller promise to keep.
- Does the project want non-developer users at all? Phase 2 serves people who
  cannot read `devices.yaml`, and the registry is load-bearing for correctness.
  Serving them well may require more guardrails than serving developers.
- Is the unofficial Garmin route acceptable to keep recommending to strangers
  while the official one is unverified?
