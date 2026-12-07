"""Offline regressions for evaluation contracts and report preservation."""

import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import check_fixtures
import run_fixtures


class ReportTests(unittest.TestCase):
    def test_missing_parents_are_created(self):
        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory) / "missing" / "nested" / "report.json"
            payload = {"model": None, "runs": []}
            run_fixtures.prepare_report(str(dest), payload)
            self.assertEqual(json.loads(dest.read_text()), payload)

    def test_existing_report_is_preserved_without_model_calls(self):
        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory) / "report.json"
            dest.write_text("existing results\n")
            with patch.object(sys, "argv", ["run_fixtures.py", "--json", str(dest)]), \
                    patch.object(run_fixtures, "run_claude") as call, \
                    contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as error:
                    run_fixtures.main()
                self.assertEqual(error.exception.code, 2)
                call.assert_not_called()
            self.assertEqual(dest.read_text(), "existing results\n")

    def test_unwritable_report_fails_before_model_calls(self):
        with patch.object(sys, "argv", ["run_fixtures.py", "--json", "blocked.json"]), \
                patch.object(run_fixtures, "prepare_report", side_effect=PermissionError), \
                patch.object(run_fixtures, "run_claude") as call, \
                contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as error:
                run_fixtures.main()
            self.assertEqual(error.exception.code, 2)
            call.assert_not_called()

    def test_answers_and_failures_are_saved(self):
        answer = {"observations": [], "deduplication": "none",
                  "abstains": True, "competing_preserved": []}
        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory) / "report.json"
            argv = ["run_fixtures.py", "--case", "single-device-setup", "--json", str(dest)]
            with patch.object(sys, "argv", argv), \
                    patch.object(run_fixtures, "run_claude", return_value=(answer, "", 0.1)), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(run_fixtures.main(), 1)
            row = json.loads(dest.read_text())["runs"][0]["cases"][0]
            self.assertEqual(row["answer"], answer)
            self.assertTrue(any(not a["ok"] for a in row["assertions"]))

    def test_first_spec_survives_later_interruption(self):
        def fake_call(prompt, spec_file, schema, model, timeout):
            if spec_file == run_fixtures.SPEC_SOURCES["plugin"]:
                raise RuntimeError("simulated interruption")
            return None, "simulated CLI error", 0.0

        with tempfile.TemporaryDirectory() as directory:
            dest = Path(directory) / "report.json"
            argv = ["run_fixtures.py", "--spec", "both", "--case",
                    "single-device-setup", "--json", str(dest)]
            with patch.object(sys, "argv", argv), \
                    patch.object(run_fixtures, "run_claude", side_effect=fake_call), \
                    contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(RuntimeError, "simulated interruption"):
                    run_fixtures.main()
            runs = json.loads(dest.read_text())["runs"]
            self.assertEqual(len(runs), 1)
            self.assertEqual(runs[0]["spec"], "repo")
            self.assertEqual(runs[0]["cases"][0]["error"], "simulated CLI error")


class ContractTests(unittest.TestCase):
    def test_recorded_channel_merge_keeps_hr_only_record_on_power(self):
        cases = json.loads(run_fixtures.FIXTURES.read_text())["cases"]
        case = next(c for c in cases if c["id"] == "external-strap-beats-recorder-wrist")
        expect = case["expect"]
        power = next(o for o in expect["observations"] if o["metric"] == "avg_power_w")
        self.assertEqual(power["merged_from_devices"], ["ring"])
        answer = {"deduplication": "collapse", "abstains": False,
                  "competing_preserved": [], "observations": expect["observations"]}
        self.assertTrue(all(a["ok"] for a in run_fixtures.grade(case, answer)))
        changed = json.loads(json.dumps(answer))
        changed["observations"][0]["merged_from_devices"] = []
        self.assertFalse(all(a["ok"] for a in run_fixtures.grade(case, changed)))

    def test_autodetection_without_hr_does_not_gain_hr_merge(self):
        cases = json.loads(run_fixtures.FIXTURES.read_text())["cases"]
        case = next(c for c in cases if c["id"] == "recorded-overlaps-autodetected")
        observations = {o["metric"]: o for o in case["expect"]["observations"]}
        self.assertEqual(observations["distance_m"]["merged_from_devices"], ["oura"])
        self.assertEqual(observations["avg_heart_rate"]["merged_from_devices"], [])

    def test_sleep_metadata_does_not_inherit_hr_sensor_but_hrv_keeps_it(self):
        cases = json.loads(run_fixtures.FIXTURES.read_text())["cases"]
        sleep_metrics = {"total_sleep_time", "deep_sleep_min"}
        for case in cases:
            for obs in case["expect"]["observations"]:
                if obs["metric"] in sleep_metrics:
                    self.assertEqual(obs["selected_source"]["sensor_class"], "not_applicable")
                if obs["metric"] == "hrv_rmssd_night" and obs["selected_source"]:
                    self.assertIn(obs["selected_source"]["sensor_class"], ["wrist_optical", "ring_ppg"])
        example = json.loads((run_fixtures.ROOT / "spec/examples/passive-conflict.json").read_text())
        sleep, hrv = example
        self.assertEqual(sleep["selected_source"]["sensor_class"], "not_applicable")
        self.assertTrue(all(c["sensor_class"] == "not_applicable" for c in sleep["competing"]))
        self.assertEqual({c["sensor_class"] for c in hrv["competing"]}, {"ring_ppg", "wrist_optical"})

    def check_mutation(self, directory, change):
        payload = json.loads(run_fixtures.FIXTURES.read_text())
        change(payload["cases"][0]["expect"])
        dest = Path(directory) / "cases.json"
        dest.write_text(json.dumps(payload))
        with patch.object(check_fixtures, "FIXTURES", dest), \
                patch.object(check_fixtures, "errors", []):
            check_fixtures.check_fixtures(check_fixtures.load_enums())
            return list(check_fixtures.errors)

    def test_abstention_must_match_routing_status(self):
        with tempfile.TemporaryDirectory() as directory:
            errors = self.check_mutation(directory, lambda e: e.update(abstains=True))
        self.assertTrue(any("abstains must" in e for e in errors))

    def test_merges_cannot_be_hidden_as_no_collapse(self):
        with tempfile.TemporaryDirectory() as directory:
            errors = self.check_mutation(directory, lambda e: e.update(deduplication="none"))
        self.assertTrue(any("collapse must" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
