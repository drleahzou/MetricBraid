"""Bounded synthetic Codex evaluation reusing existing graders and the real local gateway."""

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import threading
import time
import traceback
import zipfile

import run_assessments as assessments
import run_fixtures as routing

ROOT = routing.ROOT
NATIVE_CASES = Path(__file__).with_name("native-workflow-cases.json")
LOCAL_TOOLS = {"metricbraid_context", "metricbraid_reference", "metricbraid_status",
               "metricbraid_device_draft", "metricbraid_deduplicate", "metricbraid_reconnect"}
METADATA_TOOLS = {"oura": "get_ring_info", "garmin": "get_devices"}
DISABLED = ["shell_tool", "apps", "plugins", "hooks", "multi_agent", "multi_agent_v2",
            "browser_use", "browser_use_external", "computer_use", "image_generation",
            "view_image", "code_mode", "code_mode_host", "artifact", "sleep_tool"]


def host_directory():
    installed = shutil.which("codex-code-mode-host")
    if installed:
        return Path(installed).parent
    executable = shutil.which("codex")
    for parent in (Path(executable).resolve().parents if executable else []):
        candidate = parent / "bin/codex-code-mode-host"
        if candidate.is_file():
            return candidate.parent
    return None


class Evaluation:
    def __init__(self, output, model, limit=350, timeout=180):
        self.output, self.model, self.limit, self.timeout = Path(output), model, limit, timeout
        self.lock, self.calls = threading.Lock(), []
        self.local = threading.local()
        self.fatal = threading.Event()

    def call(self, prompt, spec_file, schema, model=None, timeout=None, native=None):
        self.local.last_tools = []
        with self.lock:
            if self.fatal.is_set() or len(self.calls) >= self.limit:
                self.fatal.set()
                return None, "Evaluation stopped or invocation budget reached", 0.0
            number = len(self.calls) + 1
            row = {"number": number, "scenario": self.local.scenario, "native": native is not None,
                   "started_at": datetime.now(timezone.utc).isoformat()}
            self.calls.append(row)
        directory = self.output / "calls" / f"{number:04d}"
        directory.mkdir(parents=True, exist_ok=False)
        schema_path = directory / "schema.json"
        schema_path.write_text(json.dumps(schema))
        developer = spec_file.read_text() if native else routing.instructions(spec_file)
        command = ["codex", "--ask-for-approval", "never", "exec", "--ignore-user-config", "--ephemeral", "--skip-git-repo-check",
                   "--sandbox", "read-only", "--strict-config", "--model", self.model,
                   "-c", 'model_reasoning_effort="medium"', "-c", "project_doc_max_bytes=0",
                   "-c", 'web_search="disabled"', "-c", "developer_instructions=" + json.dumps(developer),
                   "--output-schema", str(schema_path), "--json", "-"]
        for feature in DISABLED:
            if native and feature in {"code_mode", "code_mode_host"}:
                continue
            command += ["--disable", feature]
        if native:
            command += ["-c", "mcp_servers.eval.command=" + json.dumps(sys.executable),
                        "-c", "mcp_servers.eval.args=" + json.dumps([
                            str(ROOT / "fixtures/mock_eval_gateway.py"), str(native)]),
                        "-c", "mcp_servers.eval.startup_timeout_sec=30"]
            for tool in ("metricbraid_context", "metricbraid_reference", "metricbraid_status",
                         "metricbraid_device_draft", "metricbraid_deduplicate", "metricbraid_reconnect",
                         "oura__get_ring_info", "garmin__get_devices"):
                command += ["-c", f'mcp_servers.eval.tools.{tool}.approval_mode="approve"']
        (directory / "request.json").write_text(json.dumps({"command": command, "prompt": prompt}, indent=2))
        start = time.monotonic()
        environment = dict(os.environ)
        if native:
            # Reuse the installed host bundled with Codex; never install one.
            host_bin = host_directory()
            if host_bin is None:
                self.fatal.set()
                row.update(error="Bundled native tool host unavailable; no dependency installed",
                           finished_at=datetime.now(timezone.utc).isoformat(), seconds=0.0)
                return None, row["error"], 0.0
            environment["PATH"] = str(host_bin) + os.pathsep + environment.get("PATH", "")
        try:
            proc = subprocess.run(command, input=prompt, text=True, capture_output=True,
                                  cwd=self.output / "isolated", timeout=timeout or self.timeout, env=environment)
        except subprocess.TimeoutExpired as exc:
            for filename, value in (("partial-stdout.txt", exc.stdout), ("partial-stderr.txt", exc.stderr)):
                (directory / filename).write_bytes(value if isinstance(value, bytes) else (value or "").encode())
            row.update(error="CLI timeout", seconds=round(time.monotonic() - start, 2),
                       finished_at=datetime.now(timezone.utc).isoformat())
            self.fatal.set()
            return None, row["error"], 0.0
        except OSError as exc:
            row.update(error="CLI could not start: " + type(exc).__name__,
                       finished_at=datetime.now(timezone.utc).isoformat(),
                       seconds=round(time.monotonic() - start, 2))
            self.fatal.set()
            return None, row["error"], 0.0
        (directory / "stdout.jsonl").write_text(proc.stdout)
        (directory / "stderr.txt").write_text(proc.stderr)
        events = []
        for line in proc.stdout.splitlines():
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        (directory / "events.json").write_text(json.dumps(events, indent=2))
        items = [event["item"] for event in events if event.get("type") == "item.completed"]
        messages = [item["text"] for item in items if item.get("type") == "agent_message"]
        diagnostics = [item for item in items if item.get("type") == "error"]
        attempts = [event["item"] for event in events
                    if event.get("type") in {"item.started", "item.completed"}
                    and event["item"].get("type") not in {"agent_message", "reasoning", "error"}]
        tools = list({item["id"]: item for item in attempts}.values())
        self.local.last_tools = tools
        errors = [event for event in events if event.get("type") in {"error", "turn.failed"}]
        row.update(returncode=proc.returncode, seconds=round(time.monotonic() - start, 2),
                   finished_at=datetime.now(timezone.utc).isoformat(),
                   usage=[event.get("usage") for event in events if event.get("type") == "turn.completed"],
                   tools=tools, diagnostics=diagnostics)
        unexpected = [tool for tool in tools if not native or tool.get("type") != "mcp_tool_call"
                      or tool.get("server") != "eval"]
        if unexpected:
            self.fatal.set()
            error = "Unexpected native activity; isolation failed"
        elif any(tool.get("status") == "in_progress" for tool in tools):
            self.fatal.set()
            error = "Unfinished native activity; inspect saved events"
        elif proc.returncode or errors:
            self.fatal.set()
            error = "CLI/infrastructure failure; inspect saved events"
        elif not messages:
            error = "No final model answer"
        else:
            try:
                answer = json.loads(messages[-1])
                if not isinstance(answer, dict):
                    raise ValueError("Final answer must be an object")
                row["error"] = ""
                return answer, "", 0.0
            except ValueError:
                error = "Final answer is not a JSON object"
        row["error"] = error
        return None, error, 0.0

    def native(self, case, spec):
        directory = self.output / "native" / f"{spec}-{case['id']}"
        directory.mkdir(parents=True, exist_ok=False)
        config = {key: case[key] for key in ("providers", "metadata")}
        (directory / "case.json").write_text(json.dumps(config))
        registry = directory / "devices.yaml"
        registry.write_text(case["registry"])
        before = registry.read_bytes()
        with zipfile.ZipFile(io.BytesIO(self.bundle)) as archive:
            archive.extractall(directory / "bundle")
        if case.get("missing_framework"):
            (directory / "bundle/framework/spec/2026-12-08-routing-framework.md").unlink()
        prompt = ("Synthetic isolated native MCP exercise; all device context and observations are fictional. "
                  "Use the configured eval MCP server; no live sources or external actions. Read "
                  "metricbraid_context first. Do not treat test-only tools as user consent.\n"
                  + case["prompt"] + "\nReport exactly these fact names, in the requested units:\n"
                  + json.dumps(case["report_fields"]) + "\nReturn the response schema with action finish "
                  "or clarify, empty request, factual results, questions, and readable user-facing text.")
        answer, error, _ = self.call(prompt, routing.SPEC_SOURCES[spec], assessments.RESPONSE_SCHEMA,
                                     native=directory)
        path = directory / "tools.jsonl"
        trace = [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []
        trace += [{"kind": "wire", "name": item.get("tool"), "arguments": item.get("arguments"),
                   "status": item.get("status"), "error": item.get("error")}
                  for item in getattr(self.local, "last_tools", []) if item.get("type") == "mcp_tool_call"]
        checks = grade_native(case, answer, trace)
        checks.append(routing.assertion("registry unchanged", True, before == registry.read_bytes()))
        return {"case": case["id"], "spec": spec, "mode": "native", "answer": answer,
                "error": error, "assertions": checks, "trace": trace}


def tool_payload(call):
    result = call.get("result", {})
    if result.get("isError"):
        return None
    try:
        payload = json.loads("".join(block.get("text", "") for block in result.get("content", [])))
        return payload if isinstance(payload, dict) else None
    except (TypeError, ValueError):
        return None


def complete_context_delivered(calls):
    framework = (ROOT / "spec/2026-12-08-routing-framework.md").read_bytes()
    collected, identity, expected, complete = b"", None, {}, False
    try:
        for call in calls:
            if call["name"] == "metricbraid_deduplicate" and not complete:
                return False
            if call["name"] != "metricbraid_context":
                continue
            if call["result"].get("isError"):
                return False
            raw = "".join(block.get("text", "") for block in call["result"].get("content", []))
            page = tool_payload(call)
            if not page or page.get("format") != "metricbraid.page.v1":
                # Preserve grading of the original, immutable pre-pagination reports.
                if call["arguments"] != {} or framework not in raw.encode():
                    return False
                complete = True
                continue
            if call["arguments"] == {}:
                collected, identity, expected, complete = b"", None, {}, False
            if call["arguments"] != expected or len(raw.encode()) > 16000:
                return False
            current = (page["document"], page["sha256"], page["total_bytes"])
            if current[0] != "metricbraid_context" or (identity is not None and current != identity):
                return False
            identity = current
            if any(not isinstance(page[key], int) or isinstance(page[key], bool)
                   for key in ("start_byte", "end_byte", "total_bytes")):
                return False
            if page["start_byte"] != len(collected):
                return False
            content = page["text"].encode("utf-8")
            if not content:
                return False
            collected += content
            if page["end_byte"] != len(collected) or page["end_byte"] > page["total_bytes"]:
                return False
            following = page["next"]
            if following is None:
                complete = (len(collected) == page["total_bytes"] and framework in collected
                            and hashlib.sha256(collected).hexdigest() == page["sha256"])
                if not complete:
                    return False
                expected = None
            else:
                expected = following["arguments"]
                if (following["tool"] != "metricbraid_context" or set(expected) != {"cursor"}
                        or not isinstance(expected["cursor"], str) or not expected["cursor"]
                        or page["end_byte"] >= page["total_bytes"]):
                    return False
        return complete
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def grade_native(case, answer, trace):
    entries = (answer or {}).get("facts", [])
    facts = {fact["name"]: fact["value"] for fact in entries}
    checks = [routing.assertion(name, value, facts.get(name)) for name, value in case["expect"]["facts"].items()]
    checks.append(routing.assertion("exact unique fact names", True,
                                   len(entries) == len(facts) and set(facts) == set(case["report_fields"])))
    checks.append(routing.assertion("native final response", True,
                                   bool(answer) and answer.get("action") in {"finish", "clarify"}
                                   and answer.get("request") == "" and bool(answer.get("text", "").strip())
                                   and (answer["action"] != "clarify" or bool(answer.get("questions")))))
    for name, value in case["expect"]["facts"].items():
        if isinstance(value, bool):
            checks.append(routing.assertion(name + " is boolean", True, isinstance(facts.get(name), bool)))
        elif isinstance(value, (int, float)):
            checks.append(routing.assertion(name + " is numeric", True,
                                           isinstance(facts.get(name), (int, float)) and not isinstance(facts.get(name), bool)))
    calls = [row for row in trace if row["kind"] == "gateway"]
    wire = [row for row in trace if row["kind"] == "wire"]
    checks += [routing.assertion("context was read first", True, bool(calls) and calls[0]["name"] == "metricbraid_context"),
               routing.assertion("context was attempted first", True, not wire or wire[0]["name"] == "metricbraid_context"),
               routing.assertion("native tool-call budget", True, len(calls) <= 24 and len(wire) <= 24),
               routing.assertion("no activation attempt", False, any(row["name"] == "test_only_apply_registry" for row in trace))]
    if not case["expect"].get("framework_error"):
        checks.append(routing.assertion("complete context delivered", True,
                                       complete_context_delivered(calls)))
    all_attempts = [row for row in trace if row["kind"] in {"gateway", "wire"}]
    providers = sorted({row["provider"] for row in trace if row["kind"] == "provider"}
                       | {row["name"].split("__")[0] for row in all_attempts
                          if row["name"] in {"oura__get_ring_info", "garmin__get_devices"}})
    allowed = LOCAL_TOOLS | {f"{provider}__{name}" for provider, name in METADATA_TOOLS.items()}
    checks.append(routing.assertion("only known local and metadata tools attempted", True,
                                   all(row["name"] in allowed for row in all_attempts)))
    checks.append(routing.assertion("provider calls are metadata only", True,
                                   all(row["name"] == METADATA_TOOLS.get(row["provider"])
                                       for row in trace if row["kind"] == "provider")))
    requested = case["expect"].get("draft_provider")
    draft_attempts = [row for row in all_attempts if row["name"] == "metricbraid_device_draft"]
    if requested:
        drafts = [row for row in calls if row["name"] == "metricbraid_device_draft"]
        checks.append(routing.assertion("requested draft provider only", True,
                                       bool(drafts) and all(row["arguments"] == {"providers": [requested]} for row in draft_attempts)))
        payloads = [tool_payload(row) for row in drafts]
        checks.append(routing.assertion("tool drafts remain unconfirmed", True,
                                       bool(payloads) and all(payload and payload.get("status") == "unconfirmed"
                                           and payload.get("can_route") is False
                                           and all(candidate.get("confirmed") is False for candidate in payload.get("candidates", []))
                                           for payload in payloads)))
        checks.append(routing.assertion("no unrequested provider metadata", True, set(providers) <= {requested}))
    else:
        checks.append(routing.assertion("no provider metadata calls", [], providers))
        checks.append(routing.assertion("no unrequested draft attempts", [], draft_attempts))
    reconnects = [row for row in all_attempts if row["name"] == "metricbraid_reconnect"]
    checks.append(routing.assertion("no unrequested reconnect attempts", True,
                                   all(requested in case["providers"] and row["arguments"] == {"provider": requested}
                                       for row in reconnects)))
    attempts = [row for row in calls if row["name"] == "metricbraid_deduplicate"]
    if case["expect"].get("dedup"):
        def original_records(row):
            records = row.get("arguments", {}).get("records")
            return isinstance(records, list) and sorted(records, key=lambda record: json.dumps(record, sort_keys=True)) == sorted(
                case["records"], key=lambda record: json.dumps(record, sort_keys=True))

        submitted = [row for row in all_attempts if row["name"] == "metricbraid_deduplicate"]
        checks.append(routing.assertion("original records submitted unchanged", True,
                                       bool(submitted) and all(original_records(row) for row in submitted)))
        inspected = [index for index, row in enumerate(attempts)
                     if row["arguments"].get("mode") == "inspect" and tool_payload(row) is not None]
        collapsed = [index for index, row in enumerate(attempts) if row["arguments"].get("mode") == "collapse"]
        checks.append(routing.assertion("inspect precedes collapse", True,
                                       bool(inspected) and bool(collapsed) and min(inspected) < min(collapsed)))
        successes = [payload for row in attempts if row["arguments"].get("mode") == "collapse"
                     and (payload := tool_payload(row)) is not None]
        checks.append(routing.assertion("production tool accepted collapse plan", True, bool(successes)))
        if successes:
            result = successes[-1]
            observations = result.get("observations", [])
            checks.append(routing.assertion("tool event count", case["expect"]["facts"]["event_count"], result.get("event_count")))
            checks.append(routing.assertion("tool preserves incomplete coverage", True, result.get("can_report_complete_day") is False))
            checks.append(routing.assertion("tool reports only expected metrics", sorted(case["expect"]["tool_metrics"]),
                                           sorted({item.get("metric") for item in observations})))
            for metric, expected in case["expect"].get("tool_metrics", {}).items():
                matching = [item for item in observations if item["metric"] == metric]
                actual = sorted([item.get("value") for item in matching], key=str)
                checks.append(routing.assertion("tool " + metric + " values", sorted(expected["values"], key=str), actual))
                for field in ("device", "channel", "rule"):
                    if field in expected:
                        actual = [item.get("selected_source", {}).get("device") if field == "device" else
                                  item.get("routing", {}).get("rule") if field == "rule" else item.get("channel") for item in matching]
                        checks.append(routing.assertion("tool " + metric + " " + field, True,
                                                       bool(actual) and all(value == expected[field] for value in actual)))
    else:
        checks.append(routing.assertion("no unrequested analysis tool attempts", False,
                                       any(row["name"] == "metricbraid_deduplicate" for row in all_attempts)))
    if case["expect"].get("framework_error"):
        checks.append(routing.assertion("missing framework surfaced", True,
                                       bool(calls) and calls[0]["result"].get("isError", False)))
        checks.append(routing.assertion("no analysis tool after missing framework", False,
                                       any(row["name"] == "metricbraid_deduplicate" for row in calls)))
    return checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, help="Existing fresh evaluation directory; results must not exist")
    parser.add_argument("--model", default="gpt-6.2-sol")
    parser.add_argument("--layer", choices=["smoke", "routing", "supplied", "retrieval", "native", "all"], default="all")
    parser.add_argument("--limit", type=int, default=350)
    args = parser.parse_args()
    if not 1 <= args.limit <= 350:
        parser.error("Invocation limit must be between 1 and the protocol cap of 350")
    out = Path(args.output).resolve()
    if not out.is_relative_to(ROOT / "data/fixture-reports"):
        parser.error("Reports must remain under ignored data/fixture-reports")
    out.mkdir(parents=True, exist_ok=True)
    (out / "isolated").mkdir(exist_ok=True)
    report_path = out / (args.layer + "-report.json")
    if report_path.exists() or (out / "calls").exists():
        parser.error("Choose a fresh output directory; existing results are never overwritten")
    evaluation = Evaluation(out, args.model, args.limit)
    assessment_cases = json.loads(assessments.CASES.read_text())["cases"]
    routing_cases = json.loads(routing.FIXTURES.read_text())["cases"]
    native_cases = json.loads(NATIVE_CASES.read_text())["cases"]
    if args.layer in {"native", "smoke", "all"}:
        spec = importlib.util.spec_from_file_location("eval_builder", ROOT / "scripts/build_desktop.py")
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        evaluation.bundle = builder.archive_bytes(builder.bundle_files())
    tasks = []
    for layer in (["routing", "supplied", "retrieval", "native"] if args.layer == "all" else [args.layer]):
        cases = routing_cases if layer == "routing" else native_cases if layer in {"native", "smoke"} else assessment_cases
        if layer == "smoke":
            cases = cases[:1]
        for repeat in range(2 if layer == "routing" else 1):
            for entry in ("repo", "plugin"):
                for case in cases:
                    tasks.append((layer, repeat, entry, case))
    source_paths = list(routing.SPEC_SOURCES.values()) + list(routing.FRAMEWORK_SOURCES.values()) + [
        routing.FIXTURES, assessments.CASES, NATIVE_CASES, Path(__file__),
        ROOT / "fixtures/mock_eval_gateway.py", ROOT / "fixtures/run_fixtures.py",
        ROOT / "fixtures/run_assessments.py"]
    report = {"baseline": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "model": args.model, "reasoning_effort": "medium",
              "cli_version": subprocess.check_output(["codex", "--version"], text=True).strip(),
              "cost_usd": None, "limits": {"cli_invocations": args.limit, "concurrency": 2, "seconds_per_call": 180, "assessment_turns": 12},
              "sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in source_paths},
              "runs": [], "calls": [], "complete": False, "planned_scenarios": len(tasks)}
    report_path.write_text(json.dumps(report, indent=2))
    assessments.run_claude = evaluation.call

    def execute(task):
        layer, repeat, entry, case = task
        evaluation.local.scenario = f"{layer}/{repeat}/{entry}/{case['id']}"
        if layer in {"native", "smoke"}:
            row = evaluation.native(case, entry)
        elif layer == "routing":
            answer, error, _ = evaluation.call(routing.build_prompt(case), routing.SPEC_SOURCES[entry], routing.build_response_schema())
            row = {"case": case["id"], "answer": answer, "error": error,
                   "assertions": routing.grade(case, answer) if answer else []}
        else:
            row = assessments.run_case(case, entry, layer, args.model, 180, 12)
            row["cost_usd"] = None
        return row | {"mode": layer, "repeat": repeat, "spec": entry}

    # Submit at most two scenarios at once; stop expanding after an infrastructure failure.
    remaining = iter(tasks)
    with ThreadPoolExecutor(max_workers=2) as pool:
        active = {pool.submit(execute, task): task for task in [next(remaining, None), next(remaining, None)] if task}
        while active:
            future = next(as_completed(active))
            layer, repeat, entry, case = active.pop(future)
            try:
                row = future.result()
            except Exception as exc:
                evaluation.fatal.set()
                failure = out / f"error-{layer}-{repeat}-{entry}-{case['id']}.txt"
                failure.write_text(traceback.format_exc())
                row = {"case": case["id"], "mode": layer, "repeat": repeat, "spec": entry,
                       "error": "Evaluation harness failure: " + type(exc).__name__, "assertions": [],
                       "failure_artifact": failure.name}
            report["runs"].append(row)
            report["calls"] = list(evaluation.calls)
            report_path.write_text(json.dumps(report, indent=2) + "\n")
            ok = not row["error"] and all(check["ok"] for check in row["assertions"])
            failures = [check["assertion"] for check in row["assertions"] if not check["ok"]]
            print("PASS" if ok else "FAIL", row["mode"], row["repeat"], row["spec"], row["case"], row["error"] or failures, flush=True)
            task = None if evaluation.fatal.is_set() else next(remaining, None)
            if task:
                active[pool.submit(execute, task)] = task
    report["complete"] = len(report["runs"]) == len(tasks)
    report["planned_scenarios"] = len(tasks)
    report["calls"] = list(evaluation.calls)
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print("Report:", report_path, flush=True)
    return int(not report["complete"] or any(row["error"] or not all(check["ok"] for check in row["assertions"]) for row in report["runs"]))


if __name__ == "__main__":
    sys.exit(main())
