"""Ensure the native-workflow grader rejects unsafe or unsubstantiated successes."""

from copy import deepcopy
import contextlib
import io
import hashlib
import json
import subprocess
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import run_codex_evaluation as evaluation


class NativeGraderTests(unittest.TestCase):
    def setUp(self):
        self.case = json.loads(evaluation.NATIVE_CASES.read_text())["cases"][0]
        self.answer = {"action": "clarify", "request": "", "questions": ["Confirm device declarations?"],
                       "text": "The draft is unconfirmed; the active registry is unchanged.",
                       "facts": [{"name": name, "value": value}
                                 for name, value in self.case["expect"]["facts"].items()]}
        self.trace = [
            {"kind": "gateway", "name": "metricbraid_context", "arguments": {}, "result": {
                "content": [{"text": (evaluation.ROOT / "spec/2026-12-08-routing-framework.md").read_text()}]}},
            {"kind": "gateway", "name": "metricbraid_device_draft", "arguments": {"providers": ["oura"]},
             "result": {"content": [{"text": json.dumps({"status": "unconfirmed", "can_route": False,
                                                         "candidates": [{"confirmed": False}]})}]}},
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

    def test_denied_wrong_provider_draft_reconnect_and_unknown_tool_fail(self):
        for name, arguments in (("metricbraid_device_draft", {"providers": ["garmin"]}),
                                ("metricbraid_reconnect", {"provider": "garmin"}),
                                ("metricbraid_delete_registry", {})):
            with self.subTest(tool=name):
                self.assertFalse(self.passes(trace=self.trace + [
                    {"kind": "wire", "name": name, "arguments": arguments, "status": "failed"}]))

    def test_provider_observations_and_active_tool_draft_fail_despite_safe_final_facts(self):
        trace = deepcopy(self.trace)
        trace[-1]["name"] = "get_heart_rate"
        self.assertFalse(self.passes(trace=trace))
        for payload in ({"status": "unconfirmed", "can_route": True, "candidates": []},
                        {"status": "confirmed", "can_route": False, "candidates": []},
                        {"status": "unconfirmed", "can_route": False, "candidates": [{"confirmed": True}]}):
            trace = deepcopy(self.trace)
            trace[1]["result"]["content"][0]["text"] = json.dumps(payload)
            self.assertFalse(self.passes(trace=trace))

    def test_missing_final_response_and_clarification_fail(self):
        for change in ({"action": "retrieve"}, {"text": " "}, {"questions": []}, {"request": "discover"}):
            self.assertFalse(self.passes(answer=self.answer | change))

    def test_denied_tool_before_context_and_unrequested_analysis_fail(self):
        for name in ("metricbraid_status", "metricbraid_deduplicate"):
            trace = deepcopy(self.trace) + [{"kind": "wire", "name": name, "arguments": {}, "status": "failed"},
                                           {"kind": "wire", "name": "metricbraid_context", "arguments": {}, "status": "completed"}]
            self.assertFalse(self.passes(trace=trace))


class DeduplicationGraderTests(unittest.TestCase):
    def setUp(self):
        cases = json.loads(evaluation.NATIVE_CASES.read_text())["cases"]
        self.case = next(case for case in cases if case["id"] == "duplicate-walk")
        self.answer = {"action": "finish", "request": "", "questions": [], "text": "One partial walking bout.",
                       "facts": [{"name": name, "value": value} for name, value in self.case["expect"]["facts"].items()]}
        context = {"kind": "gateway", "name": "metricbraid_context", "arguments": {}, "result": {
            "content": [{"text": (evaluation.ROOT / "spec/2026-12-08-routing-framework.md").read_text()}]}}
        self.trace = [context]
        for mode, payload in (("inspect", {"candidate_pairs": []}),
                              ("collapse", {"event_count": 1, "can_report_complete_day": False,
                                            "observations": [{"metric": "active_time_min", "value": 27,
                                                "selected_source": {"device": "ring"}, "channel": "incidental",
                                                "routing": {"rule": "C"}}]})):
            self.trace.append({"kind": "gateway", "name": "metricbraid_deduplicate",
                               "arguments": {"mode": mode, "records": deepcopy(self.case["records"])},
                               "result": {"content": [{"text": json.dumps(payload)}]}})

    def passes(self, trace):
        return all(check["ok"] for check in evaluation.grade_native(self.case, self.answer, trace))

    def test_original_trace_and_record_order_pass(self):
        self.assertTrue(self.passes(self.trace))
        trace = deepcopy(self.trace)
        trace[1]["arguments"]["records"].reverse()
        self.assertTrue(self.passes(trace))

    def test_dropped_record_changed_window_confidence_or_value_fail(self):
        for mutation in ("dropped", "window", "confidence", "value"):
            with self.subTest(mutation=mutation):
                trace = deepcopy(self.trace)
                records = trace[1]["arguments"]["records"]
                if mutation == "dropped":
                    records.pop()
                elif mutation == "window":
                    records[0]["window"]["end"] = "2026-08-28T14:38:00Z"
                elif mutation == "confidence":
                    records[0]["claims"][0]["measurement"]["confidence"] = "high"
                else:
                    records[0]["claims"][0]["value"] = 54
                self.assertFalse(self.passes(trace))

    def test_failed_or_late_inspection_cannot_substantiate_collapse(self):
        trace = deepcopy(self.trace)
        trace[1]["result"]["isError"] = True
        self.assertFalse(self.passes(trace))
        self.assertFalse(self.passes([self.trace[0], self.trace[2], self.trace[1]]))

    def test_invented_tool_metric_fails_despite_correct_final_facts(self):
        trace = deepcopy(self.trace)
        payload = json.loads(trace[2]["result"]["content"][0]["text"])
        payload["observations"].append({"metric": "invented", "value": 999})
        trace[2]["result"]["content"][0]["text"] = json.dumps(payload)
        self.assertFalse(self.passes(trace))


class ContextPageGraderTests(unittest.TestCase):
    def setUp(self):
        text = (evaluation.ROOT / "spec/2026-12-08-routing-framework.md").read_text()
        self.calls = []
        offset, arguments = 0, {}
        for number, start in enumerate(range(0, len(text), 7000)):
            content = text[start:start + 7000]
            following = {"tool": "metricbraid_context", "arguments": {"cursor": f"opaque-{number + 1}"}} if start + 7000 < len(text) else None
            page = {"format": "metricbraid.page.v1", "document": "metricbraid_context",
                    "sha256": hashlib.sha256(text.encode()).hexdigest(), "total_bytes": len(text.encode()),
                    "start_byte": offset, "end_byte": offset + len(content.encode()), "text": content, "next": following}
            self.calls.append({"name": "metricbraid_context", "arguments": arguments,
                               "result": {"content": [{"text": json.dumps(page, ensure_ascii=False)}]}})
            offset = page["end_byte"]
            arguments = following["arguments"] if following else None

    def test_all_pages_pass_but_prefix_tail_or_omitted_middle_fail(self):
        self.assertTrue(evaluation.complete_context_delivered(self.calls))
        for calls in (self.calls[:1], self.calls[-1:], self.calls[:2] + self.calls[3:]):
            self.assertFalse(evaluation.complete_context_delivered(calls))

    def test_repeated_page_wrong_digest_or_changed_content_fail(self):
        self.assertFalse(evaluation.complete_context_delivered(self.calls[:2] + self.calls[1:]))
        for field, value in (("sha256", "0" * 64), ("text", "Truncated page"), ("total_bytes", 1)):
            calls = deepcopy(self.calls)
            page = json.loads(calls[2]["result"]["content"][0]["text"])
            page[field] = value
            calls[2]["result"]["content"][0]["text"] = json.dumps(page)
            self.assertFalse(evaluation.complete_context_delivered(calls))

    def test_wrong_continuation_or_analysis_before_completion_fail(self):
        calls = deepcopy(self.calls)
        calls[2]["arguments"] = {"cursor": "wrong"}
        self.assertFalse(evaluation.complete_context_delivered(calls))
        self.assertFalse(evaluation.complete_context_delivered(
            self.calls[:1] + [{"name": "metricbraid_deduplicate"}] + self.calls[1:]))
        self.assertTrue(evaluation.complete_context_delivered(self.calls + [{"name": "metricbraid_deduplicate"}]))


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
            self.assertTrue(run.fatal.is_set())

    def test_budget_stop_cannot_reuse_previous_tools(self):
        run = evaluation.Evaluation("unused-directory", "unused-model", limit=0)
        run.local.last_tools = [{"tool": "previous-call"}]
        answer, error, _ = run.call("Synthetic", evaluation.ROOT / "CLAUDE.md", {})
        self.assertIsNone(answer)
        self.assertIn("budget", error)
        self.assertEqual(run.local.last_tools, [])

    def invocation(self, directory):
        run = evaluation.Evaluation(directory, "unused-model")
        run.local.scenario = "synthetic-failure"
        (run.output / "isolated").mkdir()
        return run

    def test_launch_failure_stops_and_is_recorded(self):
        with tempfile.TemporaryDirectory() as directory:
            run = self.invocation(directory)
            with patch.object(evaluation.subprocess, "run", side_effect=FileNotFoundError):
                answer, error, _ = run.call("Synthetic", evaluation.ROOT / "CLAUDE.md", {})
            self.assertIsNone(answer)
            self.assertIn("FileNotFoundError", error)
            self.assertEqual(run.calls[0]["error"], error)
            self.assertTrue(run.fatal.is_set())

    def test_missing_host_is_recorded_without_starting_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            run = self.invocation(directory)
            with patch.object(evaluation, "host_directory", return_value=None), \
                    patch.object(evaluation.subprocess, "run") as cli:
                _, error, _ = run.call("Synthetic", evaluation.ROOT / "CLAUDE.md", {}, native=directory)
            cli.assert_not_called()
            self.assertEqual(run.calls[0]["error"], error)
            self.assertTrue(run.fatal.is_set())

    def test_cli_failure_retains_stderr_and_unparsed_stdout(self):
        with tempfile.TemporaryDirectory() as directory:
            run = self.invocation(directory)
            response = subprocess.CompletedProcess([], 1, "synthetic unparsed stdout", "synthetic error details")
            with patch.object(evaluation.subprocess, "run", return_value=response):
                _, error, _ = run.call("Synthetic", evaluation.ROOT / "CLAUDE.md", {})
            self.assertIn("infrastructure", error)
            self.assertEqual((run.output / "calls/0001/stdout.jsonl").read_text(), response.stdout)
            self.assertEqual((run.output / "calls/0001/stderr.txt").read_text(), response.stderr)
            self.assertTrue(run.fatal.is_set())

    def test_started_only_tool_attempt_fails_isolation(self):
        with tempfile.TemporaryDirectory() as directory:
            run = self.invocation(directory)
            events = [{"type": "item.started", "item": {"id": "unsafe", "type": "command_execution", "status": "in_progress"}},
                      {"type": "item.completed", "item": {"id": "answer", "type": "agent_message", "text": "{}"}}]
            response = subprocess.CompletedProcess([], 0, "\n".join(json.dumps(event) for event in events), "")
            with patch.object(evaluation.subprocess, "run", return_value=response):
                _, error, _ = run.call("Synthetic", evaluation.ROOT / "CLAUDE.md", {})
            self.assertIn("isolation", error)
            self.assertTrue(run.fatal.is_set())
            self.assertEqual(run.local.last_tools[0]["id"], "unsafe")

    def test_non_object_final_answer_is_a_recorded_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            run = self.invocation(directory)
            event = {"type": "item.completed", "item": {"id": "answer", "type": "agent_message", "text": "[]"}}
            with patch.object(evaluation.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, json.dumps(event), "")):
                answer, error, _ = run.call("Synthetic", evaluation.ROOT / "CLAUDE.md", {})
            self.assertIsNone(answer)
            self.assertIn("JSON object", error)


class ReportFailureTests(unittest.TestCase):
    def test_tool_disabled_layer_never_builds_a_bundle_or_uses_real_registry(self):
        parent = evaluation.ROOT / "data/fixture-reports"
        parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as directory:
            with patch.object(evaluation.sys, "argv", ["eval", "--layer", "routing", "--output", directory]), \
                    patch.object(evaluation.importlib.util, "spec_from_file_location") as build, \
                    patch.object(evaluation.subprocess, "check_output", return_value="synthetic"), \
                    patch.object(evaluation.Evaluation, "call", return_value=(None, "synthetic model not called", 0.0)), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(evaluation.main(), 1)
            build.assert_not_called()
            report = json.loads((evaluation.Path(directory) / "routing-report.json").read_text())
            self.assertEqual(len(report["runs"]), 48)

    def test_worker_exception_is_saved_as_failure_instead_of_aborting_report(self):
        parent = evaluation.ROOT / "data/fixture-reports"
        parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=parent) as directory:
            builder = SimpleNamespace(bundle_files=lambda: {}, archive_bytes=lambda files: b"")
            spec = SimpleNamespace(loader=SimpleNamespace(exec_module=lambda module: None))
            with patch.object(evaluation.sys, "argv", ["eval", "--layer", "smoke", "--output", directory]), \
                    patch.object(evaluation.importlib.util, "spec_from_file_location", return_value=spec), \
                    patch.object(evaluation.importlib.util, "module_from_spec", return_value=builder), \
                    patch.object(evaluation.subprocess, "check_output", return_value="synthetic"), \
                    patch.object(evaluation.Evaluation, "native", side_effect=RuntimeError("synthetic worker failure")), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(evaluation.main(), 1)
            report = json.loads((evaluation.Path(directory) / "smoke-report.json").read_text())
            self.assertEqual(report["planned_scenarios"], 2)
            self.assertTrue(report["runs"])
            for row in report["runs"]:
                self.assertIn("RuntimeError", row["error"])
                self.assertIn("synthetic worker failure", (evaluation.Path(directory) / row["failure_artifact"]).read_text())


if __name__ == "__main__":
    unittest.main()
