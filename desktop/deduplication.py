"""Local interval arithmetic and provenance; the caller supplies event/routing judgments."""

import argparse
from copy import deepcopy
from datetime import datetime, timezone
from itertools import combinations
import json
import math
from pathlib import Path
import re
import sys

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
SCHEMA_PATH = ROOT / "framework/spec/routed-observation.schema.json"
if not SCHEMA_PATH.exists():
    SCHEMA_PATH = ROOT.parent / "spec/routed-observation.schema.json"
OBSERVATION = json.loads(SCHEMA_PATH.read_text())
BUFFER_SECONDS = 12 * 60


def obj(properties, required=None):
    return {"type": "object", "properties": properties,
            "required": list(properties) if required is None else required,
            "additionalProperties": False}


def array(items, **limits):
    return {"type": "array", "items": items, **limits}


TEXT = {"type": "string", "minLength": 1, "pattern": r"\S"}
IDS = array(TEXT, minItems=1, uniqueItems=True)
CLAIM = obj({name: OBSERVATION["properties"][name] for name in
             ("metric", "channel", "value", "unit", "measurement")}
            | {"metric": TEXT, "sensor_class": {"$ref": "#/$defs/sensor_class"}})
RECORD = obj({"id": TEXT, "device": TEXT,
              "capability_class": {"enum": ["recorded_workout", "auto_detected"]},
              "activity_type": TEXT, "window": OBSERVATION["properties"]["window"],
              "claims": array(CLAIM, minItems=1)})
GROUP = obj({"members": IDS, "keep": IDS,
             "activity_type_consistent": {"const": True},
             "duration_consistent": {"const": True}, "reason": TEXT,
             "observations": array({"$ref": "#/$defs/observation"})})
SEPARATE = obj({"records": array(TEXT, minItems=2, maxItems=2, uniqueItems=True), "reason": TEXT})
INPUT_SCHEMA = obj({"mode": {"enum": ["inspect", "collapse"]},
                    "records": array(RECORD, minItems=1, maxItems=200),
                    "metrics": IDS, "groups": array(GROUP, minItems=1),
                    "separate": array(SEPARATE)}, required=["mode", "records"])
INPUT_SCHEMA["$defs"] = deepcopy(OBSERVATION["$defs"])
INPUT_SCHEMA["$defs"]["observation"] = {key: value for key, value in OBSERVATION.items()
                                        if key not in ("$defs", "$id", "$schema")}


class DeduplicationError(ValueError):
    """An invalid or incomplete plan; messages contain no candidate values."""


def require(condition, message):
    if not condition:
        raise DeduplicationError(message)


def validate(schema, value):
    error = next(Draft202012Validator(schema).iter_errors(value), None)
    if error is not None:
        path = ".".join(str(part) for part in error.absolute_path) or "input"
        raise DeduplicationError(f"Invalid structure at {path}; check the input contract")


def instant(value):
    require(bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})", value)),
            "Activity windows require RFC3339 timestamps with explicit offsets")
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (ValueError, OverflowError):
        raise DeduplicationError("Invalid activity timestamp") from None


def finite(value):
    if isinstance(value, float):
        require(math.isfinite(value), "Non-finite numbers are not accepted")
    elif isinstance(value, dict):
        for item in value.values():
            finite(item)
    elif isinstance(value, list):
        for item in value:
            finite(item)


def candidates(records):
    """Inspect all pairs, within-source first. Expand one interval by 12 min, not both."""
    spans = {record["id"]: tuple(instant(record["window"][edge]) for edge in ("start", "end"))
             for record in records}
    require(all(start < end for start, end in spans.values()), "Activity windows must have positive duration")
    pairs = []
    for left, right in combinations(sorted(records, key=lambda record: record["id"]), 2):
        a, b = spans[left["id"]], spans[right["id"]]
        gap = max(0, (max(a[0], b[0]) - min(a[1], b[1])).total_seconds())
        if gap > BUFFER_SECONDS:
            continue
        durations = [(end - start).total_seconds() for start, end in (a, b)]
        pairs.append({"records": [left["id"], right["id"]],
                      "within_source": left["device"] == right["device"],
                      "gap_seconds": gap,
                      "overlap_seconds": max(0, (min(a[1], b[1]) - max(a[0], b[0])).total_seconds()),
                      "activity_types": [left["activity_type"], right["activity_type"]],
                      "durations_seconds": durations,
                      "duration_difference_seconds": abs(durations[0] - durations[1])})
    return sorted(pairs, key=lambda pair: (not pair["within_source"], pair["records"]))


def claim_for(record, metric):
    return next((claim for claim in record["claims"] if claim["metric"] == metric), None)


def source(record, claim):
    return {"device": record["device"], "record_id": record["id"],
            "capability_class": record["capability_class"], "sensor_class": claim["sensor_class"]}


def competitor(record, claim):
    return {key: value for key, value in source(record, claim).items() if key != "record_id"} | {
        "value": claim["value"], "unit": claim["unit"], "note": f"Record {record['id']}; {claim['channel']} channel"}


def observation(plan, members, keep, reason):
    """Validate a caller's source selection; never generate or average a value."""
    result = deepcopy(plan)
    require(not result.get("merged_from") and not result.get("competing"),
            "Supply empty provenance/competing lists; the tool builds them from candidates")
    metric, status = result["metric"], result["routing_status"]
    eligible = [record for record in keep if claim_for(record, metric)]
    selected = None
    if status == "routed":
        selected = next((record for record in eligible
                         if source(record, claim_for(record, metric)) == result.get("selected_source")), None)
        require(selected is not None, "Selected source must identify a retained candidate claim exactly")
        claim = claim_for(selected, metric)
        for field in ("channel", "value", "unit", "measurement"):
            require(result.get(field) == claim[field], "A selection cannot change a candidate value, channel or measurement assessment")
        require(result["window"] == selected["window"], "A selection cannot change the candidate window")
        require(result["value"] is not None, "A routed observation needs a measured value")
        if any(record["capability_class"] == "recorded_workout" for record in keep):
            require(selected["capability_class"] == "recorded_workout",
                    "An absorbed auto-detection cannot supply a recorded event's missing metric")
        require(result["routing"]["basis"] != "unresolved", "Routed observations cannot have unresolved ownership")
    else:
        require(result.get("value") is None and result.get("selected_source") is None,
                "Unresolved/withheld observations must have null value and selected_source")
        require(result["routing"]["basis"] == "unresolved", "Unselected observations need unresolved ownership")

    require(bool(result["routing"]["decided_by"].strip()), "Routing must name its decision mechanism")
    needs_explanation = (status != "routed" or result["routing"]["basis"] == "provisional"
                         or result["measurement"]["confidence"] in {"low", "unvalidated", "unusable"})
    require(not needs_explanation or any(note.strip() for note in result.get("must_disclose", [])),
            "Weak, provisional, unresolved or withheld observations need a caller-supplied disclosure")

    merged = []
    representatives = {(record["device"], record["capability_class"]): record for record in keep}
    if selected:
        for record in members:
            if record["id"] == selected["id"]:
                continue
            other_claim = claim_for(record, metric)
            both_recorded = record["capability_class"] == selected["capability_class"] == "recorded_workout"
            same_source = (record["device"], record["capability_class"]) == (selected["device"], selected["capability_class"])
            representative = representatives[(record["device"], record["capability_class"])]
            within_duplicate = record["id"] != representative["id"]
            if not other_claim and not both_recorded:
                continue
            disposition = ("duplicate_collapsed" if same_source or within_duplicate else
                           "superseded_by_channel" if both_recorded else
                           "absorbed" if selected["capability_class"] == "recorded_workout" else
                           "duplicate_collapsed")
            supplied = ", ".join(sorted({claim["channel"] for claim in record["claims"]}))
            note = f"Same event: {reason} Supplied channels: {supplied}."
            if within_duplicate:
                note += f" Collapsed within-source into {representative['id']} before cross-source comparison."
            if not other_claim:
                note += f" No {metric} measurement was supplied; none was imputed."
            merged.append({"device": record["device"], "record_id": record["id"],
                           "window": f"{record['window']['start']}/{record['window']['end']}",
                           "disposition": disposition, "note": note})
    else:
        for record in members:
            representative = representatives[(record["device"], record["capability_class"])]
            if record["id"] == representative["id"] or not claim_for(record, metric):
                continue
            merged.append({"device": record["device"], "record_id": record["id"],
                           "window": f"{record['window']['start']}/{record['window']['end']}",
                           "disposition": "duplicate_collapsed",
                           "note": f"Collapsed within-source into {representative['id']}; ownership remains unselected. {reason}"})
    result["merged_from"] = merged
    result["competing"] = ([competitor(record, claim_for(record, metric)) for record in eligible
                            if record is not selected]
                           if status != "routed" or result["routing"]["basis"] == "user_preference" else [])
    disclose = result.setdefault("must_disclose", [])
    if len(members) > 1:
        disclose.append("These candidate records represent one event and must not be counted separately: "
                        + ", ".join(record["id"] for record in members) + ". " + reason)
    if result["routing"]["basis"] == "user_preference":
        disclose.append("Source selection used user preference; measurement confidence did not improve.")
    validate(OBSERVATION, result)
    return result


def run(payload):
    finite(payload)
    validate(INPUT_SCHEMA, payload)
    records = payload["records"]
    by_id = {record["id"]: record for record in records}
    require(len(by_id) == len(records), "Record IDs must be unique across the batch")
    for record in records:
        metrics = [claim["metric"] for claim in record["claims"]]
        require(len(set(metrics)) == len(metrics), "Each record can carry only one claim per metric")
        require(all(claim["value"] is not None for claim in record["claims"]), "Candidate claims require actual values")
    pairs = candidates(records)
    result = {"buffer_seconds": BUFFER_SECONDS, "candidate_pairs": pairs,
              "can_report_complete_day": False,
              "coverage": "Only supplied candidate activity records; source availability and day coverage are not verified."}
    if payload["mode"] == "inspect":
        require(not (set(payload) & {"groups", "metrics", "separate"}), "Inspect accepts records only; it does not apply a plan")
        return result | {"needs_event_judgment": True}

    require(all(key in payload for key in ("groups", "metrics", "separate")),
            "Collapse requires metrics, groups and explicit separate-pair reasons")
    require(set(payload["metrics"]) <= {claim["metric"] for record in records for claim in record["claims"]},
            "Requested metrics must exist in the candidate records; missing data cannot be invented")
    groups = payload["groups"]
    membership = {}
    for index, group in enumerate(groups):
        for record_id in group["members"]:
            require(record_id in by_id and record_id not in membership, "Groups must partition the candidate records exactly once")
            membership[record_id] = index
    require(set(membership) == set(by_id), "Groups must cover every candidate record")
    pair_ids = {tuple(pair["records"]) for pair in pairs}
    separate = {}
    for decision in payload["separate"]:
        pair = tuple(sorted(decision["records"]))
        require(pair in pair_ids and pair not in separate, "Separate decisions must name unique buffered candidate pairs")
        require(membership[pair[0]] != membership[pair[1]], "A pair cannot be both merged and kept separate")
        separate[pair] = decision["reason"]
    require(set(separate) == {pair for pair in pair_ids if membership[pair[0]] != membership[pair[1]]},
            "Every nearby pair kept separate needs an explicit reason")

    events, observations = [], []
    for group in groups:
        ids = sorted(group["members"])
        require(all(tuple(pair) in pair_ids for pair in combinations(ids, 2)),
                "Every pair in an event must fit the buffer; transitive overlap is insufficient")
        require(set(group["keep"]) <= set(ids), "Retained records must belong to their event")
        members = [by_id[record_id] for record_id in ids]
        keep = [by_id[record_id] for record_id in sorted(group["keep"])]
        buckets = {(record["device"], record["capability_class"]) for record in members}
        kept_buckets = [(record["device"], record["capability_class"]) for record in keep]
        require(set(kept_buckets) == buckets and len(kept_buckets) == len(buckets),
                "Collapse within each source/class first: retain exactly one representative per source/class")
        wanted = set(payload["metrics"]) & {claim["metric"] for record in members for claim in record["claims"]}
        require(wanted <= {claim["metric"] for record in keep for claim in record["claims"]},
                "Within-source collapse cannot discard the only claim for a requested metric")
        planned = [item["metric"] for item in group["observations"]]
        require(len(planned) == len(set(planned)) and set(planned) == wanted,
                "Supply exactly one observation per requested metric present in each event")
        output = [observation(item, members, keep, group["reason"]) for item in group["observations"]]
        for pair, reason in separate.items():
            if set(pair) & set(ids):
                for item in output:
                    item["must_disclose"].append(f"Kept separate: {pair[0]} and {pair[1]}. {reason}")
        observations.extend(output)
        events.append({"members": ids, "keep_after_within_source_collapse": [record["id"] for record in keep],
                       "reason": group["reason"], "observations": output})
    return result | {"event_count": len(events), "events": events, "observations": observations,
                     "separate": payload["separate"], "candidate_records": deepcopy(records),
                     "must_disclose": ["Candidate records were deduplicated by event before totals; report each selected metric's source.",
                                       "This result does not establish a complete daily total or verify configured source availability."]}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "Duplicate JSON object keys are ambiguous")
        result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", help="JSON input file; otherwise read stdin. No files are written.")
    args = parser.parse_args()
    try:
        if args.input:
            with open(args.input) as stream:
                payload = json.load(stream, object_pairs_hook=unique_object)
        else:
            payload = json.load(sys.stdin, object_pairs_hook=unique_object)
        print(json.dumps(run(payload), indent=2, allow_nan=False))
    except (OSError, ValueError):
        # Detailed diagnostics could echo private candidate data or file paths.
        print("Invalid deduplication input or incomplete plan; inspect the contract and candidate pairs.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
