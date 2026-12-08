# MetricBraid — Personal Sensor Evidence Router

This is the project entry file. The complete, canonical operating rules are
in [the full routing framework](spec/2026-12-08-routing-framework.md).
They have moved, not been shortened or replaced by this index.

## Before any analysis

1. Read the project's `devices.yaml` first. Missing or unconfirmed hardware
   must be asked about, never inferred from examples or responding servers.
2. Read **the entire [routing framework](spec/2026-12-08-routing-framework.md)**
   before routing, reconciling, analysing or interpreting wearable, health,
   activity, nutrition or sensor observations, including pasted/local data.
   A section link, summary, prior-session memory or this entry file is not a
   substitute. Then read the relevant evidence and assessment guidance.
3. If the full reference is missing or unreadable, stop analysis and explain
   which file is needed. Do not fall back to a partial rule set or silently
   fetch another version. Plugin setup must install both this entry file and
   its matching `spec/2026-12-08-routing-framework.md` companion.
4. Disclose unavailable configured sources before analysis. Never silently
   substitute data, average conflicting sensors, infer a monitor was worn,
   or treat a routing preference as improved measurement confidence.
5. Keep provenance, measurement limits, unresolved conflicts and material
   disclosures visible. Do not route from an unconfirmed device draft.

Ordinary repository maintenance does not require loading the health-routing
framework. Setup follows `SETUP.md` and the relevant quick start, without
pulling or analysing health data. This split reduces default project context;
it does **not** reduce the complete rules required during analysis.
Paths in backticks in the full framework are project-root-relative unless
explicitly stated otherwise. Read the matching local reference, not a remote
or differently installed copy.

## Full-rule section index

The headings below retain existing section anchors. Follow them only after
reading the complete framework; none is an independent shortened rule.

## What this file is, and what it is not

[Full section](spec/2026-12-08-routing-framework.md#what-this-file-is-and-what-it-is-not).

## The pipeline

[Full section](spec/2026-12-08-routing-framework.md#the-pipeline).

## READ `devices.yaml` FIRST

[Full section](spec/2026-12-08-routing-framework.md#read-devicesyaml-first).

### Devices with no dossier

[Full section](spec/2026-12-08-routing-framework.md#devices-with-no-dossier).

## ROUTING RULES

[Full section](spec/2026-12-08-routing-framework.md#routing-rules).

### Rule A — `passive_247`: passive, continuous physiological monitoring

[Full section](spec/2026-12-08-routing-framework.md#rule-a--passive_247-passive-continuous-physiological-monitoring).

### Rule B — `recorded_workout`: deliberately recorded sessions

[Full section](spec/2026-12-08-routing-framework.md#rule-b--recorded_workout-deliberately-recorded-sessions).

### Rule C — `auto_detected`: incidental activity with no matching record

[Full section](spec/2026-12-08-routing-framework.md#rule-c--auto_detected-incidental-activity-with-no-matching-record).

### Rule D — self-reported intake

[Full section](spec/2026-12-08-routing-framework.md#rule-d--self-reported-intake).

### When a record fits no rule

[Full section](spec/2026-12-08-routing-framework.md#when-a-record-fits-no-rule).

## CHANNELS — route channels, not records

[Full section](spec/2026-12-08-routing-framework.md#channels--route-channels-not-records).

## HEART-RATE SENSOR CLASSES (Rule B, `heart_rate` channel)

[Full section](spec/2026-12-08-routing-framework.md#heart-rate-sensor-classes-rule-b-heart_rate-channel).

### Where monitor use is declared

[Full section](spec/2026-12-08-routing-framework.md#where-monitor-use-is-declared).

## MULTIPLE DEVICES, SAME CLASS

[Full section](spec/2026-12-08-routing-framework.md#multiple-devices-same-class).

## SINGLE-DEVICE SETUPS

[Full section](spec/2026-12-08-routing-framework.md#single-device-setups).

## DEDUPLICATION (critical — do this before any analysis)

[Full section](spec/2026-12-08-routing-framework.md#deduplication-critical--do-this-before-any-analysis).

## PRESERVING DISAGREEMENT

[Full section](spec/2026-12-08-routing-framework.md#preserving-disagreement).

## THE ROUTED OBSERVATION (canonical provenance)

[Full section](spec/2026-12-08-routing-framework.md#the-routed-observation-canonical-provenance).

### What must be surfaced

[Full section](spec/2026-12-08-routing-framework.md#what-must-be-surfaced).

## CONFIDENCE: TWO AXES, NEVER COLLAPSED

[Full section](spec/2026-12-08-routing-framework.md#confidence-two-axes-never-collapsed).

## KNOWN DATA-SOURCE DEFECTS

[Full section](spec/2026-12-08-routing-framework.md#known-data-source-defects).

## EVIDENCE STATUS AND DISCIPLINE

[Full section](spec/2026-12-08-routing-framework.md#evidence-status-and-discipline).

## NUTRITION DATA INTAKE (Rule D mechanics)

[Full section](spec/2026-12-08-routing-framework.md#nutrition-data-intake-rule-d-mechanics).

## USE EVERYTHING AVAILABLE — DON'T PRE-FILTER

[Full section](spec/2026-12-08-routing-framework.md#use-everything-available--dont-pre-filter).

## PROPORTIONAL ASSESSMENT WORKFLOW

[Full section](spec/2026-12-08-routing-framework.md#proportional-assessment-workflow).

## ANALYSIS PHILOSOPHY

[Full section](spec/2026-12-08-routing-framework.md#analysis-philosophy).

## SUBJECTIVE / QUALITATIVE DATA

[Full section](spec/2026-12-08-routing-framework.md#subjective--qualitative-data).

## ANALYTICAL STANDARDS

[Full section](spec/2026-12-08-routing-framework.md#analytical-standards).

## STAY CURRENT WITH DEVICE UPDATES

[Full section](spec/2026-12-08-routing-framework.md#stay-current-with-device-updates).

## BUNDLED INTEGRATIONS AND AUTHENTICATION

[Full section](spec/2026-12-08-routing-framework.md#bundled-integrations-and-authentication).

## SAFETY BOUNDARY

These are consumer devices and this is tooling for personal data analysis.
**Nothing here is a diagnostic instrument, and none of this is medical
advice.** Routing a number carefully does not make it clinical-grade; most of
what the framework does is establish how *little* some numbers support.

When evidence is absent, stale, provisional or device-specific, say so
explicitly rather than rounding up to confidence. If a question is really a
medical one — a symptom, a diagnosis, a medication decision — say that the
data can describe a pattern but cannot answer it, and that a clinician can.
