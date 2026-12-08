# Evidence

Every routing rule loaded through [`CLAUDE.md`](../../../templates/CLAUDE.md) is backed by a dossier
here. Each records the claim, the studies behind it, methodology and sample
size, device generation, its grades on both confidence axes, and —
critically — **what the evidence does not establish.**

**Verdicts decay.** Firmware ships, generations change, a 2019 study
describes hardware nobody wears now. These rules are only trustworthy if the
evidence is kept honest, which is what the [changelog](CHANGELOG.md) and
[watchlist](https://github.com/drleahzou/MetricBraid/blob/main/evidence/watchlist.yaml) are for.

Accepted validation was read against the primary source on the date recorded
in each dossier. **Accuracy claims never rely on memory, an abstract or a
search summary alone.** Candidate screening is labelled separately as pending
full-text review and cannot support a confidence upgrade.

---

## Two axes: routing basis, and measurement confidence

A dossier answers two questions that are easy to run together and must not be.
The full definitions live in
[`routed-observation.md`](routed-observation.md); the short
form:

- **`routing_basis`** — how firmly we know *which source should own* the
  signal. `structural` (forced by the shape of the data, no accuracy contest
  needed) · `evidence_backed` (a cited dossier establishes the ordering) ·
  `provisional` (reasoned but not measured, with a named open gap) ·
  `user_preference` (a `devices.yaml` tiebreak decided it) · `unresolved`
  (nothing decided it).
- **`measurement_confidence`** — how much *the number itself* is worth.
  `high` · `moderate` · `low` · `unvalidated` · `unusable`.

They move independently, and the uncomfortable combinations are the common
ones. Rule C attributes an incidental bout with total certainty and reports its
calorie figure as unusable. Rule A's sleep-duration measurement is well
validated while the claim about which device should own it is not. A tiebreak
makes routing deterministic and teaches the measurement nothing.

The previous single "verified / provisional" label could not express any of
that, and read as though a routing decision had been scientifically validated.
Nothing about which source wins has changed — only what the labels claim.

**`unvalidated` is not `low`.** `low` means applicable accepted evidence found
poor performance in this regime. `unvalidated` means no applicable validation
meeting the source-quality bar has been verified here, not that no study exists
anywhere. Pending research and missing evidence license no accuracy claim.

## Two tiers, and why it matters

The routing model is hardware-agnostic; the evidence cannot be. It is split by
**how far it generalizes**, so that adapting this to other hardware is a
bounded job rather than a rewrite:

### 🌍 `general/` — applies to any consumer wearable

Multi-brand or mechanism-based. **Every setup inherits these, whatever you
own.** A device with no dossier of its own gets these and nothing more.

| Dossier | Covers | Basis |
|---|---|---|
| [general/sleep-tracking.md](general/sleep-tracking.md) | Sleep/wake duration, wake detection, sleep staging | 7 devices vs PSG (Chinoy); meta-analysis of 24 studies, 798 participants, 12+ brands (Lee) |
| [general/hr-sensor-placement.md](general/hr-sensor-placement.md) | The HR trust hierarchy — chest strap → armband → wrist → ring | 4 studies, 12+ devices, ECG-referenced; plus a within-brand placement split |
| [general/activity-and-energy.md](general/activity-and-energy.md) | Step counts, energy expenditure | Systematic review, 158 publications, 5,934 participants (Fuller) |

### 📟 `devices/` — specific to one device, transfers to none

| Dossier | Device |
|---|---|
| [devices/oura.md](devices/oura.md) | Oura Ring — staging bias by generation, ~15 ms RMSSD underestimate, uncited sub-signals |
| [devices/garmin.md](devices/garmin.md) | Garmin — model-specific wrist-optical figures, newer Cirqa tester evidence, and why running dynamics are not a strap proxy |
| [devices/TEMPLATE.md](devices/TEMPLATE.md) | **Adding your device — start here** |

**A number measured on one device says nothing about another.** Where a
device dossier and a general dossier disagree, the device dossier is more
specific and wins — *for that device only*.

### 📐 Rule-level dossiers

The reasoning connecting evidence to routing decisions:

| Rule | Covers | Routing basis | Measurement confidence | Dossier |
|---|---|---|---|---|
| **A** | Passive 24/7 signals — sleep, HRV, resting HR, temperature, stress | 🟡 `provisional` — two named gaps | Duration `high` · staging `low` · HRV trends `moderate` with applicable validation, `unvalidated` without it · temperature and stress `unvalidated` | [rule-a-passive.md](rule-a-passive.md) |
| **B** `event` | GPS, pace, distance, power, cadence, load | 🟢 `structural` — usually the only record carrying them | Per metric/use; derived estimates require their own validation | [rule-b-recorded-workouts.md](rule-b-recorded-workouts.md) |
| **B** `heart_rate` | In-workout HR | 🟢 `evidence_backed` — cited placement hierarchy | Set by sensor class and intensity: `high` → `unusable` | [rule-b-recorded-workouts.md](rule-b-recorded-workouts.md) |
| **C** | Incidental auto-detected activity | 🟢 `structural` — sole detector, logically forced | Steps `moderate` (≈9% low) · energy `unusable` | [rule-c-incidental.md](rule-c-incidental.md) |
| **D** | Self-reported intake | ⚪ Outside the capability model — declared, not sensed | Graded by capture method, not by a dossier | *(see the skill's Rule D section)* |

Rule D is self-reported rather than sensed, so no wearable validation bears
on it. Its reliability grading is how the entry was captured (barcode >
library/manual > photo estimate), not a research dossier.

---

## Every paper cited

Training research, estimate-validation candidates and provider documentation
for running have a separate [claim-appropriate guide](2026-12-07-running-guidance.md).
They do not change sensor routing or establish new accepted device grades.

Ten baseline studies. All independent of the manufacturers except where noted
in the dossier. Newer independent tester evidence and a reviewed
manufacturer-led candidate are recorded in the device dossiers, separately
from these baseline studies; see the [2026-10-04 review](CHANGELOG.md).

### Device-agnostic — sleep

| Study | Reference | Scale | Key finding |
|---|---|---|---|
| Chinoy et al. 2021, *SLEEP* — [doi](https://doi.org/10.1093/sleep/zsaa291) · [PubMed](https://pubmed.ncbi.nlm.nih.gov/33378539/) | PSG, 3 nights | n=34, **7 devices** | Sleep sensitivity ≥0.93; wake specificity only **0.18–0.54**; **30–50% misclassification** of deep and REM |
| Lee YJ et al. 2025, *J Clin Sleep Med* — [PMC11874098](https://pmc.ncbi.nlm.nih.gov/articles/PMC11874098/) · [doi](https://doi.org/10.5664/jcsm.11460) | PSG, meta-analysis | **24 studies, 798 participants**, 12+ brands incl. Whoop, Fitbit, Apple, Garmin | TST **−16.9 min**, sleep efficiency −4.7%, WASO +13.3 min. Staging explicitly excluded as unestablished |

### Device-agnostic — heart rate by placement

| Study | Reference | n | Key finding |
|---|---|---|---|
| Etiwy et al. 2019, *Cardiovasc Diagn Ther* — [doi](https://doi.org/10.21037/cdt.2019.04.08) | ECG (Mason-Likar) | 80 | Chest strap **rc=0.99**; wrist optical 0.52–0.80 across five brands |
| Pasadyn/Gillinov et al. 2019, *Cardiovasc Diagn Ther* — [PMC6732081](https://pmc.ncbi.nlm.nih.gov/articles/PMC6732081/) · [doi](https://doi.org/10.21037/cdt.2019.06.05) | 3-lead ECG | 50 | Chest strap rc=0.98; wrist optical degrades **as intensity rises** |
| Hettiarachchi et al. 2019, *PLOS One* — [doi](https://doi.org/10.1371/journal.pone.0217288) | 64-channel ECG | 24 | Optical armband **ICC 0.99** at forearm and upper arm; bias 0.27–0.33 bpm |
| Schweizer & Gilgen-Ammann 2025, *JMIR Cardio* — [PMC11951816](https://pmc.ncbi.nlm.nih.gov/articles/PMC11951816/) · [doi](https://doi.org/10.2196/67110) | Polar H10 ECG | 16 | **Same brand, same protocol**: upper arm MAE **1.43 bpm** / CCC 1.00 vs wrist MAE **6.41 bpm** / CCC 0.92 |

### Device-agnostic — activity and energy

| Study | Reference | Scale | Key finding |
|---|---|---|---|
| Fuller et al. 2020, *JMIR mHealth uHealth* — [full text](https://mhealth.jmir.org/2020/9/e18694/) · [doi](https://doi.org/10.2196/18694) | Systematic review | 158 publications, 169 studies, **5,934 participants** | Steps most-validated (mean ≈ **−9%**); **energy expenditure accurate for no brand** |

### Oura-specific

| Study | Reference | n | Generation | Key finding |
|---|---|---|---|---|
| de Zambotti et al. 2019, *Behav Sleep Med* — [PMC6095823](https://pmc.ncbi.nlm.nih.gov/articles/PMC6095823/) · [doi](https://doi.org/10.1080/15402002.2017.1300587) | PSG | 41 | Gen1 | Sensitivity 95.5%, wake specificity 48.1%; deep −20 min, REM +17 min |
| Ghorbani/Chee et al. 2021, *Nat Sci Sleep* — [PMC7894804](https://pmc.ncbi.nlm.nih.gov/articles/PMC7894804/) · [doi](https://doi.org/10.2147/NSS.S286070) | PSG, 8 nights | 53 | Gen2 | Sleep-wake 0.88–0.89; deep **over**estimated 32–47 min (opposite direction to Gen1) |
| Cao et al. 2022, *J Med Internet Res* — [PMC8808342](https://pmc.ncbi.nlm.nih.gov/articles/PMC8808342/) · [doi](https://doi.org/10.2196/27487) | Shimmer3 ECG | 35 | not stated | HR bias −0.44 bpm; **RMSSD −15 to −16 ms** — trend, not absolute |

### Cited but deliberately not relied upon

- **Svensson et al. 2024**, *Sleep Medicine* ([10.1016/j.sleep.2024.01.020](https://doi.org/10.1016/j.sleep.2024.01.020)) — reports improved Oura Gen3 / OSSA 2.0 staging, but carries a published methodological critique and author response. Recorded in [devices/oura.md](devices/oura.md), **not** treated as settled. This is the intended pattern: relevant evidence is logged even when it does not move a rule.

---

## Open gaps — recorded, not resolved

Tracked in [watchlist.yaml](https://github.com/drleahzou/MetricBraid/blob/main/evidence/watchlist.yaml). A gap stays open until evidence
meeting the source-quality bar closes it; it is never closed by preference.

- **Ring PPG during exercise (Rule B).** No qualifying independent exercise
  comparison supporting promotion over wrist optical has been verified here.
  The ring is **not** promoted. Keep the recorder's HR and grade against
  accepted, applicable validation; otherwise use Rule B's wrist-intensity
  fallbacks and keep ring exercise HR `unvalidated`.
- **No qualifying comparison establishing passive ordering (Rule A).** The rule says
  a 24/7 passive wearable is the governing source over a training watch for
  sleep and HRV. No qualifying clinical-reference comparison establishing
  that ordering has been verified here. This is **reasoned from
  device design, not measured** — which is why Rule A's routing basis stays
  `provisional` for *every* configuration, not just the bundled one. It is
  also why a `tiebreaks.passive_247` entry is `user_preference` rather than
  a finding.
- **Ring-class session recording accuracy (Rule B).** The reference
  configuration's ring shipped session recording on 2026-06-04 with GPS/pace
  and external monitor support. No test meeting the source-quality bar yet;
  consumer tech-press comparisons do not qualify.

## Why Rule A's routing basis is still provisional

It is the rule most people would assume is safest, and its routing is the
least settled. Beyond the head-to-head gap above, current-generation staging
replication is thin, and **temperature deviation and all-day stress have no
accepted accuracy validation for those uses here** — they remain `unvalidated`.

The assistant is required to say "this is provisional" out loud whenever an
answer leans on Rule A. That obligation is the point: a rule honest about
being unproven is more useful than one quietly wrong.

## Source-quality bar

In strict order:

1. Peer-reviewed validation against a clinical reference — PSG for sleep,
   ECG for HR/HRV
2. Independent testers publishing reference-device methodology
   ([The Quantified Scientist](https://www.youtube.com/@TheQuantifiedScientist),
   [DC Rainmaker](https://www.dcrainmaker.com/),
   [Marco Altini](https://marcoaltini.substack.com/))
3. **Never** vendor marketing, spec sheets, press coverage, or uncited
   recollection

Manufacturer-led research with a reference-device protocol can be recorded
as a reviewed candidate with its conflicts and limitations; it does not meet
the independent-validation bar by itself. Abstract-only screening stays
pending full-text review. Neither category upgrades confidence or routing.

## How a rule changes

A new finding is **never** an automatic rule change.

1. Something surfaces — a new study, new firmware, a device change.
   [`.github/workflows/evidence-watch.yml`](https://github.com/drleahzou/MetricBraid/blob/main/.github/workflows/evidence-watch.yml)
   checks [watchlist.yaml](https://github.com/drleahzou/MetricBraid/blob/main/evidence/watchlist.yaml) every Monday and opens an issue
   labelled `evidence-review` when it finds something. It reads PubMed and the
   RSS feeds of the watched testers; **it never edits a rule, a dossier, or
   this changelog.** Anything it cannot check automatically is reported as
   skipped and falls to the quarterly manual review.
2. It is raised and recorded — not silently applied.
3. Only then is a rule edit proposed.
4. The edit is logged in [CHANGELOG.md](CHANGELOG.md) — **including reviews
   concluding "no change."** A quiet rule change is indistinguishable from a
   bug.

## Contributing

Adding a device dossier is the most useful contribution to this repo. Start
from [devices/TEMPLATE.md](devices/TEMPLATE.md); it encodes the standards
above, including the requirement to state what your evidence does *not*
establish.

Use the [contribution guide and reviewer checklist](2026-12-08-contribution-guide.md)
for source records, applicability, conflicts, candidate handling and local
verification. Drafts remain proposals until maintainer review. Adding a
dossier does not select a governing source or configure somebody's hardware.

**Edit the dossiers here, not the copies under `plugins/`.** The plugin ships
its own copy of this tree so the skill is self-contained, but that copy is
generated by `scripts/sync_plugin.py` and will overwrite hand edits. Run the
script after changing anything in `evidence/`; CI checks it.

If a citation here is misread, superseded, or a rule overreaches its
evidence, please [open an issue](https://github.com/drleahzou/MetricBraid/issues)
quoting the row you're challenging. Corrections to the evidence are worth
more to this project than new features.

**Not medical advice.** These are consumer devices and this is tooling for
personal data analysis, not a diagnostic instrument.
