"""Synthetic conformance checks for arithmetic, collapse and provenance, not model judgment."""

from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

from jsonschema import Draft202012Validator

import deduplication as dedup

REPO = Path(__file__).resolve().parent.parent


def record(rid, device="watch", capability="recorded_workout", activity="running",
           start="2026-08-28T07:02:00Z", end="2026-08-28T07:48:00Z", metric="distance_m",
           value=8412, channel="event", unit="m", sensor="not_applicable", confidence="moderate"):
    return {"id": rid, "device": device, "capability_class": capability, "activity_type": activity,
            "window": {"start": start, "end": end},
            "claims": [{"metric": metric, "value": value, "channel": channel, "unit": unit,
                        "sensor_class": sensor, "measurement": {"confidence": confidence}}]}


def selected(item, metric=None, basis="structural"):
    claim = item["claims"][0] if metric is None else dedup.claim_for(item, metric)
    return {key: deepcopy(value) for key, value in claim.items() if key != "sensor_class"} | {
        "window": deepcopy(item["window"]), "routing_status": "routed",
        "selected_source": dedup.source(item, claim),
        "routing": {"rule": "B" if item["capability_class"] == "recorded_workout" else "C",
                    "basis": basis, "decided_by": "explicit synthetic test selection"}}


def group(items, outputs=None, keep=None):
    return {"members": [item["id"] for item in items],
            "keep": [item["id"] for item in (items if keep is None else keep)],
            "activity_type_consistent": True, "duration_consistent": True,
            "reason": "Synthetic caller judgment: these records describe the same bout.",
            "observations": outputs if outputs is not None else [selected(items[0])]}


def plan(items, groups=None, metrics=None, separate=None):
    return {"mode": "collapse", "records": items,
            "metrics": metrics or [items[0]["claims"][0]["metric"]],
            "groups": groups or [group(items)], "separate": separate or []}


class DeduplicationTests(unittest.TestCase):
    def assert_fixture_contract(self, case_id, result):
        cases = json.loads((REPO / "fixtures/routing-cases.json").read_text())["cases"]
        expected = next(case["expect"] for case in cases if case["id"] == case_id)
        for wanted in expected["observations"]:
            outputs = [output for output in result["observations"] if output["metric"] == wanted["metric"]]
            self.assertTrue(outputs)
            for output in outputs:
                for key in ("channel", "routing_status"):
                    self.assertEqual(output[key], wanted[key])
                for key, value in wanted["selected_source"].items():
                    self.assertEqual(output["selected_source"][key], value)
                self.assertEqual(output["measurement"]["confidence"], wanted["measurement"]["confidence"])
                self.assertEqual(sorted({m["device"] for m in output["merged_from"]}),
                                 sorted(wanted.get("merged_from_devices", [])))
                if wanted["must_disclose"]:
                    self.assertTrue(output["must_disclose"])

    def assert_valid_result(self, payload):
        original = deepcopy(payload)
        result = dedup.run(payload)
        self.assertEqual(payload, original, "Tool must not modify input")
        for observation in result["observations"]:
            Draft202012Validator(dedup.OBSERVATION).validate(observation)
        self.assertFalse(result["can_report_complete_day"])
        return result

    def test_schema_definitions_are_valid(self):
        Draft202012Validator.check_schema(dedup.INPUT_SCHEMA)
        Draft202012Validator.check_schema(dedup.OBSERVATION)

    def test_inspect_boundary_does_not_double_the_buffer(self):
        a = record("a", start="2026-08-28T00:00:00Z", end="2026-08-28T00:10:00Z")
        for start, expected in (("00:22:00", 1), ("00:22:01", 0), ("00:34:00", 0)):
            b = record("b", start=f"2026-08-28T{start}Z", end="2026-08-28T00:40:00Z")
            result = dedup.run({"mode": "inspect", "records": [a, b]})
            self.assertEqual(len(result["candidate_pairs"]), expected)
            self.assertNotIn("observations", result)
        self.assertEqual(dedup.candidates([a, record("b", start="2026-08-28T00:22:00Z", end="2026-08-28T00:40:00Z")])[0]["gap_seconds"], 720)

    def test_offsets_midnight_dst_and_fractional_seconds(self):
        a = record("a", start="2026-10-25T01:55:00+01:00", end="2026-10-25T01:15:00+00:00")
        b = record("b", start="2026-10-25T01:00:00Z", end="2026-10-25T01:20:00Z")
        pair = dedup.candidates([a, b])[0]
        self.assertEqual(pair["durations_seconds"], [1200, 1200])
        self.assertEqual(pair["overlap_seconds"], 900)
        a["window"] = {"start": "2026-08-28T23:55:00.500Z", "end": "2026-08-29T00:05:00Z"}
        b["window"] = {"start": "2026-08-29T01:04:00+01:00", "end": "2026-08-29T01:10:00+01:00"}
        self.assertEqual(dedup.candidates([a, b])[0]["overlap_seconds"], 60)

    def test_within_source_pairs_listed_first_and_order_is_stable(self):
        records = [record("a"), record("b", device="ring", capability="auto_detected"), record("c")]
        pairs = dedup.candidates(records)
        self.assertEqual(pairs[0]["records"], ["a", "c"])
        self.assertEqual(pairs, dedup.candidates(list(reversed(records))))

    def test_recorded_absorbs_detection_only_on_metrics_it_claimed(self):
        watch = record("watch:run", device="garmin", confidence="high")
        ring = record("ring:run", device="oura", capability="auto_detected", value=6900)
        watch["claims"].append({"metric": "avg_heart_rate", "value": 152, "channel": "heart_rate", "unit": "bpm",
                                "sensor_class": "ecg_chest_strap", "measurement": {"confidence": "high"}})
        outputs = [selected(watch, metric) for metric in ("distance_m", "avg_heart_rate")]
        result = self.assert_valid_result(plan([watch, ring], [group([watch, ring], outputs)], ["distance_m", "avg_heart_rate"]))
        self.assertEqual(result["event_count"], 1)
        distance, hr = result["observations"]
        self.assertEqual(distance["value"], 8412)
        self.assertEqual(distance["merged_from"][0]["disposition"], "absorbed")
        self.assertEqual(hr["merged_from"], [])
        self.assert_fixture_contract("recorded-overlaps-autodetected", result)

    def test_recorded_channel_split_keeps_reciprocal_provenance_without_imputation(self):
        watch = record("watch:ride", metric="avg_power_w", value=210, unit="W", confidence="high")
        strap = record("app:ride", device="ring", metric="avg_heart_rate", value=142,
                       channel="heart_rate", unit="bpm", sensor="ecg_chest_strap", confidence="high")
        result = self.assert_valid_result(plan([watch, strap], [group([watch, strap], [selected(watch), selected(strap)])],
                                              ["avg_power_w", "avg_heart_rate"]))
        power, hr = result["observations"]
        self.assertEqual(power["selected_source"]["device"], "watch")
        self.assertEqual(hr["selected_source"]["device"], "ring")
        for output in (power, hr):
            self.assertEqual(output["merged_from"][0]["disposition"], "superseded_by_channel")
            self.assertIn("none was imputed", output["merged_from"][0]["note"])
        self.assert_fixture_contract("external-strap-beats-recorder-wrist", result)

    def test_shifted_within_source_duplicates_keep_one_and_all_values_in_audit(self):
        a = record("ring:a", device="ring", capability="auto_detected", activity="walking",
                   start="2026-08-28T13:11:00Z", end="2026-08-28T13:38:00Z", metric="active_time_min", value=27,
                   channel="incidental", unit="min")
        b, c = deepcopy(a), deepcopy(a)
        b.update(id="ring:b", window={"start": "2026-08-28T13:16:00Z", "end": "2026-08-28T13:43:00Z"})
        c["id"] = "ring:c"
        for item, kcal in ((a, 56), (b, 55.746), (c, 56)):
            item["claims"].append({"metric": "calories", "value": kcal, "unit": "kcal", "channel": "incidental",
                                   "sensor_class": "not_applicable", "measurement": {"confidence": "unusable"}})
        result = self.assert_valid_result(plan([a, b, c], [group([a, b, c], keep=[a])]))
        self.assertEqual(result["observations"][0]["value"], 27)
        self.assertEqual([m["disposition"] for m in result["observations"][0]["merged_from"]], ["duplicate_collapsed"] * 2)
        self.assertEqual([r["claims"][1]["value"] for r in result["candidate_records"]], [56, 55.746, 56])
        self.assert_fixture_contract("same-workout-shifted-timestamps", result)

    def test_cross_source_auto_duplicates_keep_preference_loser_and_confidence(self):
        a = record("a", capability="auto_detected", channel="incidental", value=1200)
        b = record("b", device="ring", capability="auto_detected", channel="incidental", value=1150)
        choice = selected(a, basis="user_preference")
        result = self.assert_valid_result(plan([a, b], [group([a, b], [choice])]))
        output = result["observations"][0]
        self.assertEqual(output["merged_from"][0]["disposition"], "duplicate_collapsed")
        self.assertEqual(output["competing"][0]["value"], 1150)
        self.assertEqual(output["measurement"], a["claims"][0]["measurement"])
        self.assertTrue(any("preference" in note for note in output["must_disclose"]))

    def test_unresolved_does_not_pick_or_average_and_retains_both_values(self):
        a = record("a", capability="auto_detected")
        b = record("b", device="ring", capability="auto_detected", value=6000)
        choice = selected(a)
        choice.update(value=None, selected_source=None, routing_status="unresolved", must_disclose=["No declared tiebreak selects an owner."])
        choice["routing"]["basis"] = "unresolved"
        result = self.assert_valid_result(plan([a, b], [group([a, b], [choice])]))
        self.assertIsNone(result["observations"][0]["value"])
        self.assertEqual([c["value"] for c in result["observations"][0]["competing"]], [8412, 6000])

    def test_close_walk_and_run_stay_separate_with_explicit_reason(self):
        walk = record("walk", activity="walking", start="2026-08-28T14:00:00Z", end="2026-08-28T14:20:00Z", value=1600, confidence="high")
        run = record("run", start="2026-08-28T14:15:00Z", end="2026-08-28T15:00:00Z", value=7900, confidence="high")
        separate = [{"records": ["walk", "run"], "reason": "Warm-up walk followed by a run; different types and durations."}]
        payload = plan([walk, run], [group([walk]), group([run])], separate=separate)
        result = self.assert_valid_result(payload)
        self.assertEqual(result["event_count"], 2)
        self.assertEqual([o["value"] for o in result["observations"]], [1600, 7900])
        self.assert_fixture_contract("close-but-separate-workouts", result)
        payload["separate"] = []
        with self.assertRaisesRegex(dedup.DeduplicationError, "explicit reason"):
            dedup.run(payload)

    def test_no_transitive_merging_of_distant_bouts(self):
        items = [record(str(i), device=str(i), start=f"2026-08-28T00:{minute:02}:00Z",
                        end=f"2026-08-28T00:{minute + 5:02}:00Z") for i, minute in enumerate((0, 15, 30))]
        with self.assertRaisesRegex(dedup.DeduplicationError, "transitive"):
            dedup.run(plan(items))

    def test_within_source_collapse_is_required_before_cross_source(self):
        a, b, c = record("a"), record("b"), record("c", device="ring", capability="auto_detected")
        with self.assertRaisesRegex(dedup.DeduplicationError, "within each source"):
            dedup.run(plan([a, b, c]))
        result = self.assert_valid_result(plan([a, b, c], [group([a, b, c], keep=[a, c])]))
        self.assertEqual(result["events"][0]["keep_after_within_source_collapse"], ["a", "c"])
        payload = plan([a, b, c], [group([a, b, c], [selected(b)], keep=[a, c])])
        with self.assertRaisesRegex(dedup.DeduplicationError, "retained candidate"):
            dedup.run(payload)

    def test_within_source_disposition_survives_later_absorption(self):
        watch = record("watch")
        a, b = [record(rid, device="ring", capability="auto_detected") for rid in ("ring:a", "ring:b")]
        result = self.assert_valid_result(plan([watch, a, b], [group([watch, a, b], [selected(watch)], keep=[watch, a])]))
        merged = {item["record_id"]: item for item in result["observations"][0]["merged_from"]}
        self.assertEqual(merged["ring:a"]["disposition"], "absorbed")
        self.assertEqual(merged["ring:b"]["disposition"], "duplicate_collapsed")
        self.assertIn("ring:a", merged["ring:b"]["note"])

    def test_unresolved_event_preserves_within_source_collapse_provenance(self):
        a = record("a", capability="auto_detected")
        b = record("b", capability="auto_detected")
        c = record("c", device="ring", capability="auto_detected", value=6000)
        choice = selected(a)
        choice.update(value=None, selected_source=None, routing_status="unresolved", must_disclose=["No owner selected."])
        choice["routing"]["basis"] = "unresolved"
        result = self.assert_valid_result(plan([a, b, c], [group([a, b, c], [choice], keep=[a, c])]))
        output = result["observations"][0]
        self.assertEqual(output["merged_from"][0]["record_id"], "b")
        self.assertEqual([claim["value"] for claim in output["competing"]], [8412, 6000])

    def test_cannot_impute_absorbed_metric_or_discard_only_metric_in_duplicate(self):
        a = record("a")
        b = record("b", device="ring", capability="auto_detected", metric="calories", value=60, unit="kcal")
        payload = plan([a, b], [group([a, b], [selected(b)])], ["calories"])
        with self.assertRaisesRegex(dedup.DeduplicationError, "missing metric"):
            dedup.run(payload)
        output = selected(b)
        output.update(value=None, selected_source=None, routing_status="withheld", must_disclose=["Recorded session supplies no calorie measurement."])
        output["routing"]["basis"] = "unresolved"
        output["measurement"]["confidence"] = "unusable"
        payload["groups"][0]["observations"] = [output]
        self.assert_valid_result(payload)
        b.update(device="watch", capability_class="recorded_workout")
        with self.assertRaisesRegex(dedup.DeduplicationError, "only claim"):
            dedup.run(plan([a, b], [group([a, b], [output], keep=[a])], ["calories"]))

    def test_selection_cannot_change_values_channels_windows_sensor_or_confidence(self):
        a = record("a")
        mutations = [("value", 999), ("unit", "km"), ("channel", "heart_rate"),
                     ("measurement", {"confidence": "high"}),
                     ("window", {"start": "2026-08-28T00:00:00Z", "end": "2026-08-28T00:30:00Z"}),
                     ("selected_source", selected(a)["selected_source"] | {"sensor_class": "ecg_chest_strap"})]
        for field, value in mutations:
            with self.subTest(field=field), self.assertRaises(dedup.DeduplicationError):
                choice = selected(a)
                choice[field] = value
                dedup.run(plan([a], [group([a], [choice])]))

    def test_bad_structure_ids_times_numbers_and_missing_judgment_are_rejected(self):
        a = record("a")
        payloads = [plan([a, a]), plan([a]) | {"groups": []},
                    {"mode": "collapse", "records": [a]}, plan([a]) | {"metrics": ["unknown"]}]
        for capability in ("passive_247", "self_reported"):
            payloads.append(plan([record("a", capability=capability)]))
        for stamp in ("2026-08-28T07:02:00", "2026-99-28T07:02:00Z", "2026-08-28T08:02:00Z",
                      "2026-08-28T07:02:00.0000001Z", "0001-01-01T00:00:00+01:00"):
            payloads.append(plan([record("a", start=stamp)]))
        for value in (True, float("nan"), float("inf")):
            payloads.append(plan([record("a", value=value)]))
        missing = plan([a])
        del missing["groups"][0]["duration_consistent"]
        payloads.append(missing)
        for payload in payloads:
            with self.subTest(payload_type=list(payload)), self.assertRaises(dedup.DeduplicationError):
                dedup.run(payload)

    def test_partition_and_plan_completeness_are_enforced(self):
        a, b = record("a"), record("b", device="ring")
        payloads = [plan([a, b], [group([a])]), plan([a], [group([a]), group([a])]),
                    plan([a], [group([a], outputs=[])]),
                    plan([a], [group([a], outputs=[selected(a), selected(a)])])]
        bad = plan([a, b])
        bad["groups"][0]["activity_type_consistent"] = False
        payloads.append(bad)
        for payload in payloads:
            with self.assertRaises(dedup.DeduplicationError):
                dedup.run(payload)

    def test_weak_and_provisional_singletons_require_disclosures(self):
        for confidence, basis in (("low", "structural"), ("unvalidated", "structural"), ("moderate", "provisional")):
            a = record("a", confidence=confidence)
            choice = selected(a, basis=basis)
            with self.assertRaisesRegex(dedup.DeduplicationError, "disclosure"):
                dedup.run(plan([a], [group([a], [choice])]))
            choice["must_disclose"] = ["Synthetic caveat: limited applicable evidence."]
            self.assert_valid_result(plan([a], [group([a], [choice])]))

    def test_generated_merge_notice_cannot_replace_a_material_caveat(self):
        a, b = record("a", confidence="low"), record("b", device="ring")
        for disclose in ([], ["   "]):
            choice = selected(a)
            choice["must_disclose"] = disclose
            with self.assertRaisesRegex(dedup.DeduplicationError, "caller-supplied disclosure"):
                dedup.run(plan([a, b], [group([a, b], [choice])]))

    def test_documented_example_and_cli_success_failure(self):
        document = (REPO / "docs/2026-12-08-deterministic-deduplication.md").read_text()
        payload = json.loads(re.search(r"```json\n(.*?)\n```", document, re.S)[1])
        self.assert_valid_result(payload)
        script = str(REPO / "desktop/deduplication.py")
        success = subprocess.run([sys.executable, script], input=json.dumps(payload), capture_output=True, text=True)
        self.assertEqual(success.returncode, 0, success.stderr)
        self.assertEqual(json.loads(success.stdout)["event_count"], 1)
        for raw in ('{"mode":"collapse"}', '{"private":"do not echo this value"', '{"x":NaN}', '{"mode":"inspect","mode":"collapse"}'):
            failure = subprocess.run([sys.executable, script], input=raw, capture_output=True, text=True)
            self.assertEqual(failure.returncode, 2)
            self.assertEqual(failure.stdout, "")
            self.assertNotIn("do not echo", failure.stderr)


if __name__ == "__main__":
    unittest.main()
