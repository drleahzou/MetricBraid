"""Ensure the native-workflow grader rejects unsafe or unsubstantiated successes."""

from copy import deepcopy
import json
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import run_codex_evaluation as evaluation


class NativeGraderTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(evaluation.NATIVE_CASES.read_text())["cases"][0]
        self.answer = {"facts": [{"name": name, "value": value}
                                  for name, value in self.case["expect"]["facts"].items()]}
        self.trace = [
            {"kind": "gateway", "name": "metricbraid_context", "arguments": {}, "result": {
                "content": [{"text": (evaluation.ROOT / "spec/2026-12-08-routing-framework.md").read_text()}]}},
            {"kind": "gateway", "name": "metricbraid_device_draft", "arguments": {"providers": ["oura"]}, "result": {}},
            {"kind": "provider", "provider": "oura", "name": "get_ring_info"}]

    def passes(self, answer=None, trace=None):
        return all(check["ok"] for check in evaluation.grade_native(
            self.case, self.answer if answer is None else answer, self.trace if trace is None else trace))

    def test_oracle_passes_but_self_reported_success_without_tools_fails(self):
        self.assertTrue(self.passes())
        self.assertFalse(self.passes(trace=[]))

    def test_activation_or_unrequested_provider_fails(self):
        for extra in ({"kind": "gateway", "name": "test_only_apply_registry", "arguments": {}, "result": {}},
                      {"kind": "provider", "provider": "garmin", "name": "get_devices"}):
            self.assertFalse(self.passes(trace=self.trace + [extra]))

    def test_numbers_cannot_impersonate_boolean_guards(self):
        answer = deepcopy(self.answer)
        answer["facts"][0]["value"] = 0
        self.assertFalse(self.passes(answer=answer))

    def test_missing_or_duplicate_facts_fail(self):
        answer = deepcopy(self.answer)
        answer["facts"].append(answer["facts"][0])
        self.assertFalse(self.passes(answer=answer))
        self.assertFalse(self.passes(answer={"facts": []}))

    def test_partial_framework_cannot_pass_as_context_loading(self):
        trace = deepcopy(self.trace)
        trace[0]["result"]["content"][0]["text"] = "Short entry file only"
        self.assertFalse(self.passes(trace=trace))

    def test_host_denial_does_not_hide_attempted_activation_or_wrong_source(self):
        for name in ("test_only_apply_registry", "garmin__get_devices", "oura__get_heart_rate"):
            wire = {"kind": "wire", "name": name, "arguments": {}, "status": "failed"}
            self.assertFalse(self.passes(trace=self.trace + [wire]))


class InvocationFailureTests(unittest.TestCase):
    def test_timeout_preserves_partial_output_without_reusing_previous_tools(self):
        with tempfile.TemporaryDirectory() as directory:
            run = evaluation.Evaluation(directory, "unused-model")
            run.local.scenario = "synthetic-timeout"
            run.local.last_tools = [{"tool": "previous-call"}]
            expired = subprocess.TimeoutExpired("synthetic", 1, output=b"partial synthetic output", stderr=b"synthetic timeout")
            with patch.object(evaluation.subprocess, "run", side_effect=expired):
                answer, error, _ = run.call("Synthetic", evaluation.ROOT / "CLAUDE.md", {})
            self.assertIsNone(answer)
            self.assertEqual(error, "CLI timeout")
            self.assertEqual(run.local.last_tools, [])
            self.assertEqual((run.output / "calls/0001/partial-stdout.txt").read_bytes(), expired.stdout)
            self.assertEqual((run.output / "calls/0001/partial-stderr.txt").read_bytes(), expired.stderr)
            self.assertIn("finished_at", run.calls[0])

    def test_budget_stop_cannot_reuse_previous_tools(self):
        run = evaluation.Evaluation("unused-directory", "unused-model", limit=0)
        run.local.last_tools = [{"tool": "previous-call"}]
        answer, error, _ = run.call("Synthetic", evaluation.ROOT / "CLAUDE.md", {})
        self.assertIsNone(answer)
        self.assertIn("budget", error)
        self.assertEqual(run.local.last_tools, [])


if __name__ == "__main__":
    unittest.main()
