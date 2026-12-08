# Deterministic activity deduplication

Task 6 implements the existing [deduplication rules](../CLAUDE.md#deduplication-critical--do-this-before-any-analysis).
It automates interval arithmetic and provenance. The caller still reads the
confirmed device registry, checks source availability, normalizes provider
records, judges activity/duration consistency, selects channels under the
rules, and assesses measurement confidence against evidence. The tool cannot
verify those judgments or make a complete daily total from partial records.

## Run locally

In the desktop gateway, call `metricbraid_deduplicate` with the JSON payload.
Read this document using `metricbraid_reference` if using the bundle.
For Codex, Claude Code or another agent in a checkout, use the same function
through its command-line interface:

```bash
uv run --no-project --python 3.12 --with mcp==1.30.0 python desktop/deduplication.py data/deduplication.json
```

The SDK pin is unchanged. Its existing `jsonschema` dependency validates
inputs and outputs; no new library is introduced. Omitting the filename reads
stdin. Success prints JSON to stdout; invalid input exits 2, prints a generic
error to stderr and emits no partial result. No file is written and no network
or provider request is made by the tool. UV may resolve the existing runtime
on first use. Keep personal input/output under an ignored private directory
such as `data/`; do not commit real observations.

## Inspect before deciding

Send `{"mode":"inspect","records":[...]}`. Every normalized record has:

- A globally unique `id` (the original record ID, source-qualified if needed),
  confirmed registry `device` ID, `capability_class` (`recorded_workout` or
  `auto_detected`), and explicit `activity_type`.
- `window.start` and `window.end`, RFC3339 timestamps with seconds and a UTC
  offset, with up to six fractional second digits. Windows must have positive
  duration. Offset conversion precedes comparisons, including across midnight
  and daylight-saving changes.
- Nonempty `claims`, one per metric. Each has `metric`, `channel`, `value`,
  `unit`, `sensor_class` and `measurement`, using the canonical observation
  vocabulary. Values must be present; sensor/measurement assessments come
  from the caller, never from hardware detection or this tool.

The result lists every overlapping or nearby pair, within-source pairs first,
with actual overlap, gap, both durations, their difference and activity labels.
The buffer admits a gap of **at most 720 seconds**, inclusive: compare one
interval against the other expanded by 12 minutes, rather than expanding both
and accidentally admitting 24 minutes. Overlap does not establish identity.
There is no automatic label similarity or duration-ratio threshold.

## Apply an explicit plan

Send `mode: collapse` with the same records, requested `metrics`, `groups`,
and `separate`. Groups must partition every record exactly once.

For each group supply `members`, `keep`, a meaningful `reason`, explicit
`activity_type_consistent: true` and `duration_consistent: true`, and final
`observations` conforming to the [existing schema](../spec/routed-observation.schema.json).
`keep` selects exactly one representative per device/capability class before
cross-source merging. It cannot discard the only requested metric claim.
Every pair in a group must fit the buffer; a chain of overlaps does not
silently turn distant bouts into one event. Larger ambiguous chains that fail
this conservative check require manual analysis; the tool does not relax it.
For every buffered pair in different groups, `separate` must contain
`{"records":["id-a","id-b"],"reason":"why these are separate bouts"}`.

Supply exactly one output observation for each requested metric present in
each event. A routed selection must identify a retained record exactly via
`selected_source`, including `record_id` and `sensor_class`. Its channel,
value, unit, window and measurement assessment must match that record's
claim. Routing is explicitly supplied by the caller. No value is averaged,
transferred to another channel, or assigned improved confidence.

If a recorded session absorbs detections, a detection cannot fill a metric
the recorded session did not supply. Withhold that requested metric explicitly
rather than imputing it. Unresolved/withheld results require null `value` and
`selected_source`, unresolved ownership and an explanation in `must_disclose`.
The tool preserves competing claims for these statuses and preference choices.
It checks structure and bookkeeping, not whether a supplied routing rationale
or confidence grade is scientifically justified.

Leave input `merged_from` and `competing` empty or absent. The tool builds
them, including reciprocal recorded/recorded provenance even for a metric the
other recorder did not supply, metric-specific absorption, and
`duplicate_collapsed` for within-source and cross-source auto-detected
duplicates. `candidate_records` retains every original claim, including
unrequested metrics and losing values. `events` supplies the collapse audit;
`event_count` counts only this batch. Surface `must_disclose`, merges, separate
pair reasons and each metric's source when presenting counts or totals.

The bounded input allows up to 200 candidate activity records per call. Do not
partition overlapping events across calls or sum independently processed
batches as a complete day. Passive sleep/biometrics, intake, source coverage,
aggregation, provider adapters and persistent storage are outside this tool.

## Fictional example

Two emissions of a single walking bout, with the same duration and slightly
shifted timestamps. This is test data, not a user's observations or evidence.
Inspect its `records` first, then apply this explicit plan:

```json
{
  "mode": "collapse",
  "records": [
    {"id":"ring:a","device":"ring","capability_class":"auto_detected","activity_type":"walking",
     "window":{"start":"2026-08-28T13:11:00Z","end":"2026-08-28T13:38:00Z"},
     "claims":[{"metric":"active_time_min","channel":"incidental","value":27,"unit":"min","sensor_class":"not_applicable","measurement":{"confidence":"moderate"}}]},
    {"id":"ring:b","device":"ring","capability_class":"auto_detected","activity_type":"walking",
     "window":{"start":"2026-08-28T13:16:00Z","end":"2026-08-28T13:43:00Z"},
     "claims":[{"metric":"active_time_min","channel":"incidental","value":27,"unit":"min","sensor_class":"not_applicable","measurement":{"confidence":"moderate"}}]}
  ],
  "metrics":["active_time_min"],
  "groups":[{
    "members":["ring:a","ring:b"],"keep":["ring:a"],
    "activity_type_consistent":true,"duration_consistent":true,
    "reason":"Same walking bout emitted twice, with identical duration and shifted boundaries.",
    "observations":[{
      "metric":"active_time_min","channel":"incidental","value":27,"unit":"min",
      "window":{"start":"2026-08-28T13:11:00Z","end":"2026-08-28T13:38:00Z"},
      "routing_status":"routed",
      "selected_source":{"device":"ring","record_id":"ring:a","capability_class":"auto_detected","sensor_class":"not_applicable"},
      "routing":{"rule":"C","basis":"structural","decided_by":"sole_detector after within-source collapse"},
      "measurement":{"confidence":"moderate"}
    }]
  }],
  "separate":[]
}
```

The result contains one event and 27 active minutes, with `ring:b` in
`merged_from` as `duplicate_collapsed`. Both source claims survive in the
audit, and `can_report_complete_day` remains false.
