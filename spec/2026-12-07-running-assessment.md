# Running assessment and training planning

Load for running interpretation, forecasting or planning; factual lookups stay
bounded. Use the [assessment checklist](2026-12-07-holistic-assessment.md) and
existing routing rules. This is a first domain workflow, not an autonomous
coaching engine. Read [running evidence guidance](../evidence/2026-12-07-running-guidance.md)
only when its claims are needed.

## Bounded retrieval

Normally review **approximately 8–12 weeks of completed training**, with more
detail for the most recent **2–4 weeks**. Adapt to the question, availability,
interruptions and race horizon; report actual coverage, not the requested
window as though fully retrieved. Longer history is useful only when material.

| Capability | Inspect when relevant |
|---|---|
| Completed activities, including other sports | Weekly running distance/time, frequency, long runs, intensity/effort, interruptions and cross-training; partial weeks and missing pages visible |
| Activity details/notes/laps/splits | Candidate races, unusual sessions, mixed running, pauses, terrain, effort, selected pacing evidence; labels alone do not establish purpose |
| Scheduled workouts, workout library, plan providers | Existing coaching and plan commitments, including external providers; an empty Coach response or race calendar does not prove no plan |
| Recovery history and subjective context | Trends against personal baseline when material; underlying sleep/HRV/resting HR where available and valid, not just a proprietary score |
| Official event information | Correct race edition/year, date/time/timezone, official distance, course/terrain and preparation time; distinguish a calendar placeholder from verified race details |

Discover these across configured integrations without assuming a particular
vendor or a second device. If an integration has no capability, say so; do not
invent its endpoint. Summaries start retrieval, not end it when detail matters.
Do not require every split from every run. Check plausible race candidates by
date, distance, notes, effort and splits, including untagged activities.

Keep scheduled workouts and plans separate from completed sessions. Reconcile
completed copies using existing deduplication; scheduled distance never enters
completed totals. Report cross-training by sport/time/effort; do not silently
convert it to equivalent running kilometres.

## Two views of running

- **Total running workload:** running portions of ordinary runs, intervals,
  run/walk and mixed sessions, including known running warm-ups and cool-downs.
  Exclude non-running portions. Report distance/time and frequency with the
  counting convention (sessions or days) and known gaps; avoid double-counting
  parent sessions and laps.
- **Continuous-running evidence:** uninterrupted running bouts and their
  distance/time/effort. A mixed 9 km session containing rests is workload,
  not automatically evidence of a continuous 9 km endurance run. Separate
  pauses, recoveries and walk segments. Preserve uncertain classification or
  bounds if details cannot resolve it; do not silently discard the workload
  or assume continuity from a label or moving time.

Inspect both weekly distribution and consistency. Compare normal weeks with
peaks, interruptions and the recent return to training. One strong week is
demonstrated work, not established sustainable capacity. Clarify unexplained
gaps after checking coverage; do not diagnose a reason. Account for competing
sports and recovery demands when judging available training capacity.

## Performance and time basis

Keep these separate, each with source/date, distance, assumptions and use:

| Kind | Meaning |
|---|---|
| Vendor prediction | A provider model output; not an achieved result |
| Demonstrated performance | Completed race/test or training effort, with course, conditions, effort and continuity |
| Race-equivalence calculation | A named method applied to explicit performance inputs; assumptions may fail across distances/terrain |
| Current-fitness estimate | Coaching interpretation of evidence now, with limits |
| Future forecast | Conditional on preparation time, training, recovery and conditions |
| Target | A chosen goal, not a prediction or measurement |

Investigate material discrepancies before prescribing paces: recency, correct
distance, effort, pauses/time basis, terrain/weather, sensor quality, endurance
history and algorithm scope. Do not average these categories as though they
were competing sensors. A slower training run is not automatically a maximal
test; an optimistic vendor estimate is not automatically false.

For each material performance, distinguish **recorded/timer**, **moving**,
**elapsed**, and **official chip** time (gun time if relevant). Never relabel
one as another or infer chip time from moving time. State which was used.
GPS distance may differ from official distance; use the official distance for
official race pace when known, and disclose the distinction. If calculating
an equivalence, show inputs, formula/version, parameters and units; no single
formula is mandatory and no hill penalty is universal.

Verify the edition's official course and date through the host agent's browser
or supplied official material. Calculate preparation time from actual dates,
including travel, holidays and interruptions **before finalising** the plan.
If current official information cannot be verified, mark it as an assumption
and leave affected dates/paces conditional. Do not borrow a different edition.

## Context and plan construction

Use the conversation record and missing-only question bundle in the checklist.
Do not infer full recovery from a score or dismiss symptoms. Incorporate known
availability, coaching, other sports and travel; avoid stacking a second plan
over an existing one without resolving the user's intent.

For a detailed plan, give **individual dated sessions**, including rest days:
warm-up, work/repeats, recoveries, cool-down, effort and pace where justified,
terrain, rest between demanding sessions, interruptions and a taper appropriate
to the baseline and event. Specify whether the final repeat has a recovery.
Use effort when terrain or uncertain fitness makes a fixed pace misleading.
Explain important choices using applicable research versus coaching judgment.
Progression and intensity mix are individual decisions, not universal
percentages. A coaching range is **not a calculated confidence interval**.

## Validate before presenting

1. Check local dates, weekday labels, timezone, race date and preparation days.
   Include holidays, other sports, existing scheduled sessions and rest.
   Enumerate eligible training dates around interruptions and before race day;
   count that list, and check that narrative counts match it.
2. Normalise units. Sum warm-up + work + actual recoveries + cool-down for
   each session, then all sessions per declared week boundary. Include known
   running in mixed sessions; exclude planned work from historical totals.
3. **Timed steps have uncertain distance.** For “2 km warm-up + 5 × 3 min
   effort + 4 × 2 min jog + 10 min cool-down,” report 2 km plus 33 timed
   minutes. Give a distance estimate only with explicit pace assumptions and
   a range. Never subtract estimated interval distance from an exact total
   to prescribe a falsely exact distance-based cool-down. Show fixed distance
   and timed/estimated portions separately in weekly totals.
4. Review intensity/recovery placement, long-run continuity, taper and first
   week against the assessed normal/recent baseline and constraints. Do not
   fill lost holiday sessions with compressed catch-up training by default.
   Retrieve an available baseline even if calendar conflicts already block
   publication. Do not call suitability unassessed solely because it was not
   included in the initial payload when a discovered capability can supply it.
5. Resolve arithmetic or material context errors before calling the plan
   final. If uncertainty prevents validation, label the draft conditional and
   say exactly what is missing. Publication additionally needs the checklist's
   preflight; it never follows automatically from generating a plan.
