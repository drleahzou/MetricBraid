# Evidence changelog

Every accepted change to the routing model lands here — including quarterly
reviews that conclude "no change".

## 2026-12-08 — Preserve full rules behind a smaller project entry file

The maintainer approved Task 8's conservative loading split. The main-branch
framework moves from `CLAUDE.md` to
`spec/2026-12-08-routing-framework.md`, preserving its complete text apart from
relative-link adjustments. The entry file retains safety gates and section
anchors and requires reading the entire matching local reference before any
analysis. Missing references block analysis; summaries and remote versions
are not fallbacks. No scientific rule, source ordering, confidence grade,
observation-contract field or evidence claim changes.

Plugin project templates and skill references are generated from the full
canonical file. Init preserves existing files and requires a matching readable
companion. The gateway returns the entire reference, and tool-disabled routing
and assessment runners explicitly append it before model calls. Offline
regressions check these loading boundaries and isolated project assets; they
do not establish native installer behavior or fresh model adherence.

The default `CLAUDE.md` shrinks from 49,810 to 6,610 bytes, about 87%. Analysis
still needs the full rules; the plugin skill now also requires the complete
reference. Codex already loaded the framework only for analysis. No token,
latency or behavior improvement is claimed. Authentication, exact dependencies,
provider commands and actual device settings remain unchanged. Tasks 5–7
merged before Task 8 publication; no tagged release is created.

## 2026-12-08 — Clarify duplicate-detection provenance and implement local arithmetic

The maintainer approved extending the description of `duplicate_collapsed`
to confirmed same-event duplicates between auto-detected sources as well as
within one source. The existing MULTIPLE DEVICES, SAME CLASS rule already
requires these detections to be deduplicated; this closes a provenance-contract
gap rather than establishing a new source hierarchy. Qualified Rule C's
sole-detector explanation to avoid contradicting that existing rule. Canonical
prose, the observation guide/schema and shipped skill agree; plugin mirrors
are regenerated. Fields, types and enum members remain unchanged; no migration
or new scientific evidence is involved.

Task 6 adds a local interval/provenance tool through the gateway and CLI.
The caller retains same-event, activity/duration, source/channel and evidence
judgments. The tool preserves measured values and confidence, within-source
collapse, metric-specific absorption, reciprocal recorded provenance and
unresolved/preference competitors. Candidate claims remain auditable and
complete-day coverage is never inferred. Offline tests exercise four existing
routing-fixture contracts and additional boundary/provenance cases; they do
not replace model behavior evaluation or real-account/native-host checks.
Authentication, dependency pins, provider commands and actual device settings
remain unchanged. Implementation is local for review; no release is created.

## 2026-12-07 — Prepare v0.3.0: assessment and running planning

The plugin manifest advances from `0.2.3` to `0.3.0` for the new proportional
assessment workflow and first running assessment/planning domain merged in
[PR #28](https://github.com/drleahzou/MetricBraid/pull/28). This feature increment
also carries the validation and provenance clarifications recorded below.

Marketplace/plugin descriptions and both READMEs now describe the assessment
capabilities alongside routing, deduplication, confidence and provenance.
The GitHub About description was also updated to match the merged capabilities.
Documentation distinguishes the source manifest version from published GitHub
release tags and preserves the limits around missing data, host browsing,
calendar authorisation and watch delivery. This entry prepares the source
version; creating a tagged GitHub release remains a separate publishing step.

This metadata/documentation update changes no routing or assessment behaviour,
confidence grades, observation-contract fields, device defaults, authentication,
integrations, dependencies or CI settings. Generated evidence mirrors are
regenerated from the canonical sources.

## 2026-12-07 — Resolve provenance evaluation ambiguities

Clarified reciprocal event provenance for recorded/recorded channel merges:
retain the other recording with `superseded_by_channel` even when it supplied
only another channel, with an explicit note that no missing measurement was
supplied. Metric-specific absorption remains the rule for auto-detections
absorbed into a recorded session, so an auto-detection without HR gains no HR
merge. The power-channel merge fixture expectation is unchanged.

Clarified `sensor_class` as HR sensing for HR/HRV, rather than the input list
of a derived sleep algorithm. Sleep duration and stage minutes use
`not_applicable` for selected and competing sources; nightly HR/HRV retain
their declared sensor class. Corrected the two sleep fixture metadata labels
and the sleep example to match. Source selection, confidence grades, values,
schema fields/types/enums/required properties and device settings are unchanged.
Schema edits affect descriptions only; no stored data migration is required.

Aligned canonical instructions, the routed-observation guide and shipped skill;
regenerated plugin mirrors. All 24 structured Codex routing evaluations pass
(12 cases against each entry point), plus four quick-lookup/mixed-workload
checks. The five mismatches from the preceding evaluation are resolved in
this run. Twenty-two local unit tests, fixture consistency, grader self-tests
and plugin sync pass. Evaluations used synthetic data and disabled native
tools; actual provider APIs, publication and watch delivery remain unverified.

## 2026-12-07 — Codex behaviour validation follow-up

Synthetic Codex evaluation of both entry points exposed two assessment issues:
one run labelled a discoverable baseline missing after finding calendar
conflicts, and another miscounted remaining post-holiday training dates in its
prose. Core/checklist instructions now require checking relevant discovered
context before declaring it missing, checking baseline even with blocked
publication, and enumerating eligible dates before counting them.

Corrected an eight-week fixture's ten-week label, accepted equivalent gap
question wording, and added an independently checked post-holiday slot count.
All 16 targeted reruns pass after offline regrading with the corrected matcher;
raw results remain preserved. Local unit, fixture, grader and plugin-sync
checks pass. No new accuracy evidence, confidence grade, source hierarchy,
observation-contract field or device/integration setting changed.

The existing routing model evaluation remains 19/24: five provenance/sensor-label
mismatches need a focused follow-up. All governing-source and confidence
decisions matched. Actual native provider/tool use and publication remain
unverified. See the [evaluation record](https://github.com/drleahzou/MetricBraid/blob/main/fixtures/README.md#2026-12-07-codex-behaviour-validation)
for scope, limitations and the temporary Codex adapter method.

## 2026-12-07 — Proportional assessments and running workflow

Added a bounded assessment checklist and on-demand running guidance: relevant
capability discovery, coverage and detail retrieval, personal baseline and
missing context, separate workload/continuity and performance-estimate types,
plan validation and explicitly requested publication preflight. Both core
entry points link to the guidance; plugin references/templates are generated.

Corrected Rule B's blanket event-confidence wording. Channel ownership never
validated derived VO2max, load or race predictions. Grade the intended use
against applicable evidence; `unvalidated` does not establish inaccuracy.
No source hierarchy, schema field, confidence axis, device default or provider
integration changed. Existing routing fixture expectations are unchanged;
three cases now explicitly supply fictional validation for their existing
high-confidence event expectations.

[Running evidence notes](2026-12-07-running-guidance.md) distinguish training
research, sensor/estimate validation, official race facts and provider docs.
The taper review's methods/results/limits and an example provider manual were
read; IOC full text and the listed INTERLIVE correction were inaccessible.
No new device grade or quantitative prediction rule is accepted from them.
INTERLIVE also declares technology-company participation/funding; it is a
research starting point with these limits, not new independent validation.

Ten synthetic assessment cases and a bounded adapter distinguish supplied
observations from model-selected mock retrieval. Offline grader, arithmetic,
discovery-transport and link checks pass. Actual model attempts failed because
the CLI OAuth session expired and could not refresh; no model answers or cost
were reported. Reproduction and native tool-use limitations are documented in
the [fixture guide](https://github.com/drleahzou/MetricBraid/blob/main/fixtures/README.md#assessment-regressions-three-different-verification-levels).
No personal health data or live publication was used; broader coaching,
persistent profiles and provider adapters remain separate work.

## 2026-10-04 — v0.2.3: scoped HR evidence claims

[PR #17](https://github.com/drleahzou/MetricBraid/pull/17) records the focused
evidence-watch review, including Apple's manufacturer-led 2026 HR comparison
and DC Rainmaker's Cirqa testing. It corrects overbroad claims about the absence
of ring exercise research, distinguishes pending candidates from accepted
independent validation, and makes the existing wrist confidence grades explicit
fallbacks for applicable device-specific evidence. The review and its remaining
full-text and model-evaluation limitations are recorded below.

The plugin manifest advances from `0.2.2` to `0.2.3` so installed plugins can
detect the revised operating specifications and evidence references. A patch
release is appropriate because this is a compatible clarification: the source
hierarchy, current default confidence grades, observation schema and device
configuration values are unchanged. This release does not establish new
empirical validation or promote a sensor's confidence.

## 2026-10-04 — Research watch triage and scoped HR evidence wording

Reviewed the strongest candidates raised in the September evidence-watch
issues ([initial backlog #11](https://github.com/drleahzou/MetricBraid/issues/11),
[latest #14](https://github.com/drleahzou/MetricBraid/issues/14)) and the
additional Apple paper supplied by the user. This is a focused review, not
completion of every item in issues #11–#14. Pending items are not recorded as
accepted validation, and the watch's seen-state and GitHub issues are unchanged.

**Read against primary sources:**

- **Manufacturer-led HR comparison:** methods, collection table and results
  figures reviewed; recorded separately from accepted independent validation
  in [`devices/oura.md`](devices/oura.md). No confidence or routing upgrade.
- **DC Rainmaker's Cirqa comparison:** full article reviewed, including
  reference straps, placement, differing exercise outcomes and affiliate
  disclosure. Recorded in [`devices/garmin.md`](devices/garmin.md). The
  independent workout methodology qualifies for the tester tier, but small-group
  qualitative results do not justify a universal grade upgrade. Sleep/HRV
  comparisons lack the clinical references needed to establish passive ordering.

**Screened, pending full-text or reference-methodology review:**

| Candidate | Material actually read | Outcome and remaining work |
|---|---|---|
| Agostinho et al. 2026, [sleep-tracker meta-analysis](https://doi.org/10.1080/15402002.2026.2673893), [PubMed 42175611](https://pubmed.ncbi.nlm.nih.gov/42175611/) | Publisher abstract and disclosures; full text requires subscription access | Abstract reports heterogeneous performance and no consistently superior device. Check included generations, bias, heterogeneity and stage results before changing sleep confidence. No change now. |
| Tan et al. 2026, [vivosmart 5 versus Holter ECG](https://doi.org/10.1080/07420528.2026.2669593), [PubMed 42099266](https://pubmed.ncbi.nlm.nih.gov/42099266/) | Publisher abstract, funding and disclosures; full text requires subscription access | Candidate for device-specific free-living HR validation. Inspect averaging, agreement limits, missing data and activity coverage before grading; do not extrapolate to exercise peaks or other Garmin models. No change now. |
| Jouvencel et al. 2026, [temperature around sleep onset](https://doi.org/10.1016/j.sleep.2026.109074), [PubMed 42330816](https://pubmed.ncbi.nlm.nih.gov/42330816/) | PubMed abstract and conflict statement; publisher blocked by human verification | Oura temperature patterns were compared with EEG-defined sleep onset. Chee declares Oura advisory-board membership. Review full methods and sensor/reference scope; this is not validation of nightly temperature deviation or proprietary stress. No change now. |
| [The Quantified Scientist's Apple Recovery HRV review](https://www.youtube.com/watch?v=FpaKsB3vRKk) and other flagged videos | Watch listings; opened the HRV video, but captions/transcript were unavailable | No numerical result or methodology accepted from titles. Inspect the actual reference method, sampling and individual data before adding validation. Remaining videos and other PubMed candidates are unreviewed. |

**Wording changes, without changing current routing or upgrading grades:**

- Replace claims that no ring exercise study exists with the narrower fact
  that no qualifying independent exercise validation supporting promotion has
  been verified here. Keep the gap open.
- Define `unvalidated` by applicable accepted evidence, not by a universal
  claim that nobody has studied a signal. Manufacturer-led reference research
  may be recorded as a candidate; vendor marketing stays excluded.
- Make wrist-intensity grades explicit fallbacks. More specific accepted
  validation must match model, generation, placement, activity, conditions and
  reported statistic. It does not change the placement-based routing order.
- Do not infer ring accuracy during yoga or stretching from nocturnal
  validation. Surface disagreement, and call agreement a validated cross-check
  only when both measurement regimes have applicable evidence.

Rule A remains provisional; sleep-stage, HRV, temperature and stress grades
remain unchanged. No default HR grade is upgraded. Historical changelog
entries retain their original wording; this entry supersedes their statements
about the absence of exercise research. Canonical dossiers, operating specs
and the watchlist were aligned, and the plugin reference copies regenerated.
The observation-contract wording, introductory README and registry comments
were aligned too; schema fields and device configuration values are unchanged.

Local verification: plugin sync, fixture/schema checks, offline grader
self-tests, seven existing unit tests, internal Markdown links and diff
whitespace checks passed. A focused four-case structured evaluation against
both operating specs could not run: the local Claude CLI reported "Not logged
in" for every case. Routing/disclosure regressions were reviewed in the diff;
model behavior and Mode B prose remain unverified by this review. No live
provider or personal health data was used.

## 2026-10-04 — v0.2.2: routing consistency and reliable fixture reports

[PR #15](https://github.com/drleahzou/MetricBraid/pull/15) aligns the repo and
plugin operating specifications with the routed-observation contract. This is
a clarification of routing and evidence handling, not new empirical validation.

- **Deduplication:** clarify collapse versus within-source checking, recognise
  partial auto-detections of recorded sessions, and retain genuinely separate
  bouts. An absorbed record contributes merge provenance only for metrics it
  actually supplied.
- **Confidence:** missing applicable validation is `unvalidated`, not evidence
  of an `unusable` measurement, and does not prevent capability-based routing.
  HRV trend confidence requires applicable within-device validation. A single
  device retains that validation while lacking a second source to cross-check it.
- **Conflict handling:** preserve losing measurements after a tiebreak and
  keep routing authority separate from measurement confidence. An incomplete
  daily activity total is withheld with unresolved ownership and unusable
  confidence for the complete-day inference; available bouts remain partial.
- **Provenance:** use metric-specific sensor classes rather than copying a
  device's heart-rate sensor into distance, steps or active minutes.
- **Evaluation:** define the batch deduplication, abstention and competitor
  fields explicitly, correct four contradictory or underspecified fixtures,
  and label supplied validation context as fictional. Revised scores are not
  an unchanged-suite comparison.
- **Reports:** create missing JSON-report directories before model calls,
  reject existing or unwritable destinations, and save each completed spec.
  Seven offline regressions cover report preservation and contract invariants;
  the grader now tests mutations across the reported failure classes.

Both synthetic spec evaluations on the published routing commit passed all
12 cases each (358/358 assertions overall). Offline checks and PR/main CI also
passed. Model responses can vary, and disclosure wording still requires human
review; live device connections and real health data were not exercised.

Schema fields, types and enum values remain unchanged, as do dependencies,
runtime integration settings and credentials. Affected plugin reference copies
were regenerated. The plugin manifest advances from `0.2.1` to `0.2.2` so
installed plugins can detect this update.

## 2026-08-31 — Status model split; provenance made structural

A refactor of how the model *describes* itself. **No verdict changed and no
routing outcome changed** — logged here because the discipline requires
recording reviews that move nothing as well as ones that do, and because the
labels every dossier carries are different afterwards.

**The single status label was doing two jobs.** "Rule C — VERIFIED for
attribution" read as though a step count had been validated, when what is
certain is only that nothing else recorded the bout. Rules now carry two
independent grades:

- **`routing_basis`** — `structural` · `evidence_backed` · `provisional` ·
  `user_preference` · `unresolved`. How firmly we know which source should
  own the signal.
- **`measurement_confidence`** — `high` · `moderate` · `low` ·
  `unvalidated` · `unusable`. What the number itself is worth, graded per
  signal rather than per rule.

The mapping is deliberate rather than cosmetic. Rule A: routing
`provisional` (unchanged in substance), measurements graded individually —
duration `high`, staging `low`, HRV `moderate` as a trend, temperature and
all-day stress `unvalidated`. Rule B: the two channels never shared a status
in substance, so they no longer share one on paper — `event` is `structural`,
`heart_rate` is `evidence_backed` with measurement set by sensor class and
intensity. Rule C: `structural` attribution, `moderate` steps, `unusable`
energy.

**`unvalidated` is now distinguished from `low` throughout.** Ring PPG during
exercise is unstudied; wrist optical at effort is studied and poor. Only the
second lets you say how wrong a number is likely to be, which is the whole
reason the ring is not promoted when no strap is worn. The old vocabulary had
one word for both.

**A tiebreak is graded `user_preference`, and that grade now travels with the
number.** It resolves routing deterministically and improves measurement
confidence by nothing. `devices.yaml` says so where the tiebreaks are set.

**Provenance became a structure rather than a habit.** `spec/routed-observation.md`
defines the canonical form a routed metric takes — metric, channel, window,
selected source (device *and* sensor, separately), routing rule and basis,
measurement confidence with its dossier paths, absorbed records, preserved
competing values, and what must be disclosed. Three worked examples cover a
channel split, an unresolved conflict and a withheld observation.

**Twelve adversarial fixtures** in `fixtures/` pin the behaviour that a prompt
or model change could otherwise loosen silently, including the four cases where
the system is supposed to decline. `check_fixtures.py` enforces that they, the
spec examples and the schema share one vocabulary.

**The plugin's copy of this tree became generated rather than
hand-maintained.** A self-contained plugin needs its own dossiers, so they
exist twice; maintaining both by hand meant a dossier could disagree with
itself depending on which copy you read, and the skill had already drifted out
of sync with `devices.yaml` on device capabilities before this was noticed.
`scripts/sync_plugin.py` now generates every plugin copy from the canonical
file, declares the link rewrites each destination needs, and fails when a
rewrite stops matching its source — which caught three stale rewrites and a
broken link the moment it was first run. Two duplicate copies with no reader
at all (a second OAuth helper, a second copy of the routed-observation spec
inside the same plugin) were deleted outright.

**One substantive rule addition**, which is why this is not purely
terminological: deduplication now states that **overlap is necessary but not
sufficient**. Two genuinely separate bouts can fall inside the ±12 min buffer,
and over-merging destroys a real session in a way that is much harder to notice
afterwards than double-counting. Previously the rules only guarded one
direction.

## 2026-08-30 — Evidence watch: made the automation claim true

`watchlist.yaml` declared `automated: weekly` and referenced a "weekly job →
`evidence-review` issues". **No such job existed** — there was no
`.github/workflows` directory at all. In a repo whose premise is not making
claims it cannot back, a documented process that does not run is the exact
failure mode it exists to prevent. Fixed by building it rather than by
softening the claim.

**Added `scripts/evidence_watch.py` and a weekly workflow.** Checks PubMed via
NCBI E-utilities and the RSS feeds of the watched testers, compares against
`evidence/.watch-state.json` so a hit is reported once rather than every week,
and opens an issue labelled `evidence-review`. Verified working before commit:
the PubMed query returns 118 hits, all four sources resolve, and a second run
correctly reports "No new material."

**All four sources turned out to be automatable**, so the scope did not have
to be reduced: the YouTube channel exposes an Atom feed (channel id resolved
from the handle), and both blogs publish RSS. Feed entries are filtered by the
`match` keywords already in the watchlist — without that, every unrelated post
fires. A source with no `feed:` and no query is reported as skipped and left
to the quarterly manual review, so the automation cannot silently appear to
cover more than it does.

**The separation is enforced in code, not just in prose:** the script opens an
issue and writes state. It has no path that edits a rule, a dossier, or this
file. Triage stays human, and the issue body carries the source-quality
checklist and the requirement to log the outcome *including* "no change".

**The seen-state ships empty deliberately.** A local verification run had
populated it, which would have marked 33 existing items as reviewed without
anyone reading them — quiet, and precisely what this repo forbids. Reset so
the first scheduled run opens a backlog issue.

**Notable on the very first run**, pending triage: The Quantified Scientist
published "Oura Ring 5 Scientific Review (1 Month Of Data)" (2026-08-08), and
DC Rainmaker an accuracy deep-dive comparing Garmin Cirqa, Whoop 5.0, Fitbit
Air, Amazfit Helio and Polar Loop (2026-08-03). Both bear on Rule A's
provisional status and on the device dossiers. **Not yet reviewed, and
therefore not yet reflected in any rule.**

## 2026-08-30 — Intensity-scoped HR confidence; first known-defect record

Prompted by a user asking whether strap use is detectable from the API, and
whether a ring is more accurate than a watch when no strap is worn.

**Strap detection: confirmed NOT possible from the exposed data.** Tested
empirically against user-declared ground truth (strap for strength/cardio/
running/cycling; none for yoga/stretching/pilates/swimming). Findings:
- `device_manufacturer` reports `GARMIN` on every activity — it names the
  recorder, not the sensor.
- No sensor or HR-source field exists on the activity payload.
- `min_hr_bpm` **looks** discriminating (strap sessions 70/73/82, no-strap
  yoga 48 and pilates 51) but is confounded with intensity — a no-strap pool
  swim returned 71, inside the strap range. Rejected as a heuristic.
- The available FIT-data tool is cycling-specific (shifting, power, climbs)
  and does not surface `device_info` sensor records, which is where paired
  sensors would be listed. That route remains the only definitive one and
  would need a parser this server does not provide.

Conclusion unchanged: **user declaration is the correct mechanism.** Now
recorded with the evidence for *why*, so it is not re-litigated.

**Rule refined — the wrist-optical penalty is intensity-dependent.** The
previous wording applied a blanket low-confidence flag to every strap-less
session. Both Cleveland Clinic studies actually report that all devices are
**accurate at rest**, with accuracy falling *as intensity rises*; Etiwy's
rc=0.52 is an exercise figure, not an all-conditions one. So:
- Near-resting sessions (yoga, stretching, pilates): wrist optical is inside
  its validated-good regime. Report normally, note the absence once.
- Moderate/high intensity: explicit low-confidence flag.
- Intervals: lowest non-water confidence — optical lags transitions, so
  averages can look fine while peaks and recoveries are wrong.
- Swimming: unreliable from **every** sensor class. Water defeats wrist
  optical, and BLE/ANT+ does not transmit through water, so a strap cannot
  help unless it records onboard.

This also creates a usable asymmetry, now stated in the rules: at
near-resting intensity both wrist and ring are inside validated regimes and
should broadly agree, making a low-intensity session a genuine cross-check.
A large disagreement there is a signal worth reporting. At higher intensity
the comparison loses its footing.

**"Is the ring more accurate without a strap?" — still unanswerable, and now
for two reasons.** The evidence gap stands (no ECG-referenced ring PPG study
during exercise). Additionally, the tool that would allow an empirical
comparison is broken — see below.

**New: `known_defects` in `devices.yaml`, and a rules section requiring it be
checked.** Provider bugs that return plausible-looking data rather than an
error cannot be caught by checking for failures, so they need an explicit
registry.
- **Oura `get_heart_rate` ignores the date range.** Requests for 2026-08-19,
  2026-08-29 and 2026-07-02 each returned a byte-identical summary (1000
  readings, avg 78 bpm, range 50–180, awake 42 / rest 107 / workout 851).
  Any date-specific HR claim from this tool is unreliable, and Oura-vs-other
  HR comparison is currently impossible. Rule: say the data is unavailable
  rather than reporting what it returns.
- **Oura `get_workouts` duplicate bouts** — already handled by intra-source
  dedup, now also recorded here. Root cause not confirmed as a server bug:
  the client only range-filters single-date queries, but the observed
  triplicates came from a multi-day query, so the API itself may be returning
  multiple records per bout. Not reported upstream without a confirmed cause.

**Root cause found and reported upstream.** Read the server's source rather
than stopping at the symptom: `getHeartRate()` sends `start_date`/`end_date`,
but `/v2/usercollection/heartrate` takes `start_datetime`/`end_datetime` —
Oura discards the unrecognized params and returns a default window. Every
*other* method in that file is correct, since the daily endpoints do take
`start_date`. Compounded by the client having no pagination at all
(`next_token` is declared but never consumed), so results truncate at one
page regardless. Filed as
[mitchhankins01/oura-ring-mcp#12](https://github.com/mitchhankins01/oura-ring-mcp/issues/12)
with a suggested fix. Isolation step worth repeating: `get_sleep` returned
correctly date-scoped data on the same account, which localized the fault to
one method rather than to date handling generally.

## 2026-08-30 — Generalized beyond the reference pairing

Prompted by the observation that this is a public repo and the rules were
still written for one person's hardware. **No verdict changed.** Two new
device-agnostic dossiers were added and existing evidence was reorganized by
how far it generalizes.

**New evidence — device-agnostic sleep tracking (2 citations, both read
against the primary source).**
- Chinoy et al. 2021, *SLEEP* 44(5) ([10.1093/sleep/zsaa291](https://doi.org/10.1093/sleep/zsaa291)):
  seven consumer devices vs PSG, n=34, 3 nights. Sleep sensitivity **≥0.93**;
  wake specificity **0.18–0.54**; **30–50% misclassification** of deep and REM.
- Lee YJ et al. 2025, *J Clin Sleep Med* ([10.5664/jcsm.11460](https://doi.org/10.5664/jcsm.11460)):
  meta-analysis, **24 studies / 798 participants**, 12+ brands including
  Whoop, Fitbit, Apple and Garmin. TST **−16.9 min**, sleep efficiency
  −4.7%, WASO +13.3 min. Staging explicitly excluded as unestablished.

**Why this matters more than the numbers:** the Oura-specific findings this
repo already carried are **instances of a class-wide pattern**, not device
quirks. High sleep sensitivity with poor wake specificity, and unreliable
staging, recur across seven unrelated devices. So Rule A's practical
obligations — trust duration, trend the stages, never state stages as fact —
are now **device-agnostic and evidence-backed**, and survive a change of
hardware. Previously a non-Oura user inherited nothing.

**Evidence restructured into two tiers.**
- `evidence/general/` — multi-brand or mechanism-based; inherited by every
  setup regardless of hardware. Three dossiers: sleep tracking, HR sensor
  placement (the hierarchy lifted out of Rule B, where it was buried), steps
  and energy expenditure.
- `evidence/devices/` — per-device numbers that transfer to nothing else
  (Oura's RMSSD offset and staging bias; Garmin's model-specific
  wrist-optical figures). Plus `TEMPLATE.md` for contributions.
- Rule dossiers keep the reasoning and cite the tables rather than
  duplicating them, so a fact has one home and cannot drift.

**Rules de-hardcoded.** Rule A said "(in this pairing, Oura)"; the capability
preamble named both devices. Capability-to-device binding now comes from a
new **`devices.yaml`** registry — the only file most users need to edit.
Ships with commented presets for Whoop, Apple Watch, Fitbit, Polar, Coros,
Suunto and Samsung. Presets declare **capabilities only**; they carry no
accuracy claims, since none has a dossier.

**New cases handled explicitly:**
- *Devices with no dossier* — route normally, inherit `general/` only, and
  **never** borrow another device's numbers.
- *Two devices, same class* — `tiebreaks` in `devices.yaml`; if unset, report
  both with provenance rather than picking silently. A tiebreak is user
  preference, not evidence, and must be declared as such. (There is no study
  establishing that one 24/7 wearable beats another for passive signals —
  this is the same gap that keeps Rule A provisional, now stated as applying
  to *every* pairing rather than just the reference one.)
- *Single-device setups* — valid, but confidence goes **down**: nothing
  cross-validates, and dedup across sources becomes a no-op.

**Limitation recorded, not hidden.** The rules are device-agnostic; the
bundled MCP servers are not — only Oura and Garmin ship. Other hardware needs
a community MCP server or manual export. The README states this plainly and
notes Rule D (nutrition) has always worked this way, which is the proof it
degrades gracefully.

## 2026-08-30 — Rule B split into event and HR channels

Prompted by a user question about setups without a chest strap, third-party
straps, and Oura's new recording capability. **No new accuracy evidence was
introduced** — this re-scopes existing citations and records a gap.

**Device change (verified against the vendor, 2026-08-30):** Oura shipped
**Live Activity Tracking** on 2026-06-04 (Gen3+), which records workouts with
live GPS/pace and supports **external BLE heart-rate straps**. The ring does
not stream live HR without an external monitor paired. This means Oura now
declares `recorded_workout` in addition to `passive_247` and `auto_detected`,
so "Garmin records, Oura detects" is no longer a safe assumption anywhere in
the model.

**Rule B: VERIFIED → VERIFIED (scope refined, status unchanged).**
- Split into an **EVENT channel** (richer recorder wins — unchanged) and an
  **HR channel** (best sensor class wins, regardless of recorder).
- Rationale from existing citations: both reference-grade measurements
  (Etiwy rc=0.99, Pasadyn rc=0.98) came from a **Polar H7** strap in non-Polar
  setups. The evidence was always about the *sensor class*, never the
  manufacturer. The previous wording ("Garmin is the source of truth") encoded
  a brand where the model claims to encode a capability — an internal
  inconsistency, now fixed. Rule A was de-branded the same way.
- Consequence: a third-party strap synced to a Garmin watch carries full
  authority, and a strap paired to the **Oura** app beats a strap-less Garmin
  watch for HR while Garmin still owns pace/GPS/power for the same session.

**New evidence — optical armbands are their own tier (2 citations added,
both read against the primary source 2026-08-30).** Prompted by the question
"does 'chest strap' include arm-worn monitors?" — it does not, and the
distinction is load-bearing:
- Hettiarachchi et al. 2019, *PLOS One* ([10.1371/journal.pone.0217288](https://doi.org/10.1371/journal.pone.0217288)):
  Polar OH1 at forearm/upper arm/temple vs 64-channel ECG, n=24. ICC **0.99**
  at all sites, bias **0.27–0.33 bpm**.
- Schweizer & Gilgen-Ammann 2025, *JMIR Cardio* ([10.2196/67110](https://doi.org/10.2196/67110)):
  Verity Sense (arm) vs Vantage V2 (wrist) against a Polar H10 ECG criterion,
  n=16, nine activities to HIIT. Upper arm MAE **1.43 bpm** / CCC **1.00**;
  wrist MAE **6.41 bpm** / CCC 0.92. **Arm beats wrist ~4.5× on MAE in the
  same protocol, within the same brand.**

Consequence: the HR hierarchy is keyed on **placement**, not on strap-vs-not.
`external_hr_monitor` becomes the routing class with two ranked subtypes —
`ecg_chest_strap` (highest; it is the criterion the armband is validated
against) and `optical_armband` (high). Armbands are **not** demoted to the
wrist tier. Two caveats recorded: armbands lag on rapid HR transitions and
are placement-sensitive, so a chest strap stays preferable for intervals.
A fifth class `other_ble` (earbuds, gym equipment) is defined as uncited and
treated as undeclared.

**New recorded gap — in-workout HR with no external monitor.** Choice is between a known-bad
value (wrist optical, rc≈0.52) and an unvalidated one (ring PPG — Rule A's
citations are nocturnal/at-rest only; there is **no** ECG-referenced study of
ring PPG during exercise). Resolution: keep the recording device's HR with a
mandatory low-confidence flag; **do not** promote ring PPG. Closes only when
an independent ECG-referenced exercise comparison for ring PPG exists. Added
to `watchlist.yaml`.

**Rule C: clarified, not changed.** Matching was described in terms of
"auto-detected", but Oura's `source` field returns `confirmed` for
user-confirmed detections (all workouts in the test account carried
`confirmed`, never `autodetected`). Rule C now matches on **the absence of a
competing recorded session**, not on a source label. Status stays VERIFIED —
this corrects a description, not a verdict.

**Deduplication: two cases added.**
- *Recorded vs recorded* — now possible via Oura Live Activity. Merge by
  channel rather than picking one record; `merged_from` records both.
- *Duplicates within a single source* — observed in live data: Oura returned
  one `walking 1:11–1:38 PM` bout **three times** on 2026-08-28 (calories
  56 / 56 / 55.746), and a second bout three times the same day. Dedup
  previously only compared across providers, so these inflated daily totals.
  Intra-source dedup now runs first.

**Implementation note (not evidence):** neither API exposes the HR sensor.
`device_manufacturer` names the recorder. Running dynamics are not a strap
proxy on a Forerunner 955, which generates them at the wrist. Strap use is
therefore user-declared, and undeclared sessions count as no-strap for
confidence purposes.

## 2026-07-14 — Sprint 1 evidence verification

Compiled and **verified against primary sources in-session** the first real
citations for all three rules. Every entry was read from the actual paper on
this date; nothing cited from memory. Source-quality bar (peer-reviewed vs
PSG/ECG > independent reference-device testers > never vendor marketing) held.

**Rule B — recorded workouts: PROVISIONAL → VERIFIED (non-provisional).**
- Etiwy et al. 2019 (*Cardiovasc Diagn Ther*, Cleveland Clinic, vs ECG): chest
  strap rc=0.99; Garmin Forerunner 235 wrist optical rc=0.52 during exercise.
- Pasadyn/Gillinov et al. 2019 (*Cardiovasc Diagn Ther*, vs ECG): chest strap
  rc=0.98; wrist optical degrades as intensity rises.
- Rationale to flip: independent, ECG-referenced, and the failure mode (motion
  artifact on wrist PPG) is physical → generation-robust. One scoped caveat
  recorded in the dossier for strap-less wrist-optical in-workout HR.

**Rule C — incidental auto-detected activity: PROVISIONAL → VERIFIED
(non-provisional).**
- Fuller et al. 2020 (*JMIR mHealth uHealth*, systematic review, 158 pubs):
  step count is the most-validated consumer metric; Garmin comparable to Fitbit;
  tendency to underestimate; free-living worse than lab.
- Rationale to flip: the rule's action (attribute a solo-detected bout to the
  sole detector) is logically forced — no competing record exists, so dedup
  never fires and totals can't double-count. Citation bounds magnitude trust;
  a scoped caveat (treat totals as approximate) is recorded in the dossier.

**Rule A — passive sleep/HRV: STAYS PROVISIONAL (now with verified citations).**
- de Zambotti et al. 2019 (Gen1, vs PSG): sleep sensitivity 95.5%, wake
  specificity 48.1%, staging biases (deep −20 min, REM +17 min).
- Chee/Ghorbani et al. 2021 (Gen2, multi-night vs PSG): sleep-wake ~0.88–0.89;
  staging biases persist.
- Cao et al. 2022 (vs ECG): HR bias −0.44 bpm; RMSSD underestimate ~15 ms.
- Kept provisional because verified evidence does **not** close two gaps: (1) no
  independent Oura-vs-Garmin head-to-head for passive signals (the "wins over a
  training watch" comparison is reasoned, not measured), and (2) current-gen
  (Gen3/OSSA-2.0) independent staging replication is thin/contested. Temperature
  and all-day stress sub-signals have no citation yet.

Also: `rules.rule_is_provisional()` refactored from "all rules provisional" to a
per-rule lookup so flags can move independently, with engine tests asserting the
current A=provisional, B/C=verified state.

## 2026-07-14 — initial import

- Initial rule set (A/B/C) ported from the private personal rig. All rules
  marked **provisional**: the model originated from The Quantified Scientist's
  device testing, but citations had not yet been verified against primary
  sources. (Superseded by the verification entry above the same day.)
