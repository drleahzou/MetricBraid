# Device dossier — <DEVICE NAME>

<!--
Copy this file to evidence/devices/<device>.md when adding a device.
A dossier is not required to USE a device — routing works from capability
classes alone. A dossier is required to make ACCURACY claims about it.

Rules for filling this in:
  - Every row must have been read against the primary source. Never cite from
    memory, and never from a search summary or an abstract alone.
  - Source-quality bar, in order:
      1. Peer-reviewed validation vs a clinical reference (PSG for sleep,
         ECG for HR/HRV)
      2. Independent testers who publish their reference-device methodology
      3. NEVER vendor marketing, spec sheets, or press coverage
  - Record the device GENERATION. A 2019 finding may describe hardware nobody
    wears now.
  - Record conflicts of interest, including manufacturer-supplied hardware
    or data.
  - Say what the evidence does NOT establish. That section is not optional —
    it is the most useful part of every dossier in this repo.
-->

**Device-specific. These numbers do NOT transfer to other devices.** For
baselines applying to any consumer wearable, see [`../general/`](../general/).

**Draft proposal — pending maintainer review.** Follow the
[contribution guide and reviewer checklist](../2026-12-08-contribution-guide.md).
Do not treat this draft as accepted validation or change a routing rule from it.

Declared capabilities: `<passive_247 | recorded_workout | auto_detected>`.
HR sensor: `<ecg_chest_strap | optical_armband | wrist_optical | ring_ppg>`.

**A dossier grades measurements, not routing.** The confidence column below is
`measurement_confidence` — `high | moderate | low | unvalidated | unusable`,
defined in [`../../spec/routed-observation.md`](../../spec/routed-observation.md).
Nothing you write here changes a rule's `routing_basis`: capability classes
decide which source owns a signal, and evidence decides what that source's
number is worth. Adding a dossier for a device does not promote it over
another device.

## Evidence

Propose only findings read in full against a qualifying primary source here.
Assign each source a stable local label such as `S1` and cite it in each row.
Keep manufacturer-led candidates and pending full-text leads in their separate
sections below; neither supplies a new measurement grade.

| Date read | Source (journal, PMC/DOI links) | Methodology & reference standard | Generation | Measurement confidence | Findings |
|---|---|---|---|---|---|
| YYYY-MM-DD | | | | | |

## Source records

Repeat this block for each cited source; use “not reported” for absent details.

### Source `S1` — replace this label for each source

- Full citation, DOI/stable primary link, date read, and full-text access:
- Exact model/generation, firmware and algorithm version when reported:
- Metric and intended use; sensor placement and reference device/standard:
- Participants, population and number of nights/sessions/observations:
- Protocol, intensity/regime, setting, matching and exclusions:
- Funding, employment, affiliate links and supplied hardware/data:
- Finding locator (table/figure/passage), statistic, units, denominator and
  reported uncertainty:
- Applicability limits, conflicting findings and methodological critiques:
- Proposed per-metric confidence and rationale, subject to maintainer review:

## Reviewed candidates — not accepted validation

- <full-text manufacturer-led reference-device research, with methods,
  conflicts, findings and limitations; no new confidence grade or routing change>

## Pending full-text review

- <citation, what was actually accessible, and what still needs reading;
  abstract-only screening supports no accepted accuracy finding>

## What these numbers oblige

- <what may now be said, and how confidently — per signal, since one device
  can be `high` on duration and `low` on staging>

## What this evidence does NOT establish

- <the gaps — be specific. Which metrics are uncited? Which generation is
  untested? What comparison was never made?>

## Uncited sub-signals

- <metrics the device reports that have no validation at all>

## Proposed review outcome

- <specific findings proposed for acceptance, or “no change,” with reasons;
  preserve the distinction between source handling and measurement confidence>
- <evidence-index and changelog updates for the maintainer-reviewed outcome;
  any routing proposal is separate and requires an explicit decision>
