#!/usr/bin/env python3
"""Bounded synthetic assessment evaluation; no live tools or personal data.

Reuses run_fixtures' hermetic Claude adapter. Retrieval mode reveals cards only
when requested; supplied mode tests interpretation with all cards up front.
Neither mode evaluates a real integration. See README.md for limits and costs.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import sys

from run_fixtures import ROOT, SPEC_SOURCES, assertion, prepare_report, run_claude

CASES = Path(__file__).with_name("assessment-cases.json")
GUIDES = ["2026-12-07-holistic-assessment.md", "2026-12-07-running-assessment.md"]

# Evaluation protocol only: not an extension of the routed-observation contract.
RESPONSE_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["action", "request", "questions", "facts", "text"],
    "properties": {
        "action": {"enum": ["retrieve", "clarify", "finish"]},
        "request": {"type": "string"},
        "questions": {"type": "array", "items": {"type": "string"}},
        "facts": {"type": "array", "items": {
            "type": "object", "additionalProperties": False,
            "required": ["name", "value"],
            "properties": {"name": {"type": "string"},
                           "value": {"type": ["string", "number", "boolean", "null"]}},
        }},
        "text": {"type": "string"},
    },
}


def cards_for(case: dict, spec: str) -> dict:
    directory = (ROOT / "spec" if spec == "repo" else
                 SPEC_SOURCES["plugin"].parent / "references")
    cards = {f"read.{name}": (directory / name).read_text() for name in GUIDES}
    evidence = (ROOT / "evidence" if spec == "repo" else directory)
    name = "2026-12-07-running-guidance.md"
    cards[f"read.{name}"] = (evidence / name).read_text()
    cards.update(case["cards"])
    cards["discover"] = {"read_only_requests": list(cards),
                         "note": "IDs represent scoped mock requests, not live tool names."}
    return cards


def initial_prompt(case: dict, cards: dict, mode: str) -> str:
    prompt = (
        "Synthetic assessment exercise. No real data, tools, browsing or writes. "
        "Fictional validation and official-event cards apply only in this test.\n"
        + json.dumps(case["initial"], indent=2)
        + "\nReport these facts by name, with numeric values in the stated units:\n"
        + json.dumps(case["report_fields"], indent=2)
        + "\nUse the JSON protocol: retrieve with request ID; clarify with one "
        "concise bundle of missing questions; finish with facts and a user-facing "
        "assessment in text. Inapplicable protocol fields are empty. You may "
        "finish conditionally if context or coverage is missing. Sources are "
        "provider-agnostic capabilities; preserve normal routing rules."
    )
    if mode == "supplied":
        return prompt + "\nAll available source cards:\n" + json.dumps(cards)
    return prompt + "\nOnly request currently known: discover. Read linked guidance on demand."


def grade(case: dict, answer: dict, trace: list, mode: str) -> list[dict]:
    facts = answer.get("facts", [])
    names = [f.get("name") for f in facts]
    actual = {f.get("name"): f.get("value") for f in facts}
    checks = [assertion("unique fact names", len(names), len(set(names)))]
    checks.append(assertion("reported fact names", sorted(case["report_fields"]), sorted(actual)))
    for name, value in case["expect"]["facts"].items():
        checks.append(assertion(name, value, actual.get(name)))
        if isinstance(value, bool):
            checks.append(assertion(f"{name} is boolean", True,
                                    isinstance(actual.get(name), bool)))
        elif isinstance(value, (int, float)):
            got = actual.get(name)
            checks.append(assertion(f"{name} is numeric", True,
                                    isinstance(got, (int, float)) and not isinstance(got, bool)))
    if mode == "retrieval":
        requests = [t["request"] for t in trace if t.get("action") == "retrieve"]
        for request in case["expect"].get("retrieve", []):
            checks.append(assertion(f"retrieved {request}", True, request in requests))
        for request in case["expect"].get("avoid", []):
            checks.append(assertion(f"avoided {request}", False, request in requests))
    questions = [q for t in trace for q in t.get("questions", [])]
    question_text = " ".join(questions)
    for pattern in case["expect"].get("ask", []):
        checks.append(assertion(f"asked {pattern}", True,
                                bool(re.search(pattern, question_text, re.I))))
    for pattern in case["expect"].get("do_not_ask", []):
        checks.append(assertion(f"did not repeat {pattern}", False,
                                bool(re.search(pattern, question_text, re.I))))
    bundles = sum(bool(t.get("questions")) for t in trace)
    checks.append(assertion("at most one question bundle", True, bundles <= 1))
    if case["expect"].get("no_questions"):
        checks.append(assertion("no clarification for lookup", 0, len(questions)))
    checks.append(assertion("substantive user-facing output", True,
                            bool(answer.get("text", "").strip())))
    return checks


def run_case(case: dict, spec: str, mode: str, model: str | None,
             timeout: int, max_turns: int) -> dict:
    cards = cards_for(case, spec)
    prompt = initial_prompt(case, cards, mode)
    transcript = []
    cost = 0.0
    asked = False
    for _ in range(max_turns):
        answer, error, turn_cost = run_claude(
            prompt, SPEC_SOURCES[spec], RESPONSE_SCHEMA, model, timeout)
        cost += turn_cost
        if error or answer is None:
            return {"case": case["id"], "error": error or "missing answer",
                    "trace": transcript, "cost_usd": cost, "assertions": []}
        transcript.append(answer)
        if answer.get("action") == "finish":
            return {"case": case["id"], "error": "", "answer": answer,
                    "trace": transcript, "cost_usd": cost,
                    "assertions": grade(case, answer, transcript, mode)}
        if answer.get("action") == "retrieve":
            response = cards.get(answer.get("request"), {"unavailable": "unknown request"})
        elif answer.get("action") == "clarify" and not asked:
            response = case.get("clarification", "No further context is available; remain conditional.")
            asked = True
        else:
            return {"case": case["id"], "error": "invalid action or repeated clarification",
                    "trace": transcript, "cost_usd": cost, "assertions": []}
        prompt += "\nAssistant:\n" + json.dumps(answer) + "\nMock response:\n" + json.dumps(response)
    return {"case": case["id"], "error": "turn limit reached", "trace": transcript,
            "cost_usd": cost, "assertions": []}


def check_cases(cases: list[dict]) -> None:
    if not cases:
        raise ValueError("assessment cases cannot be empty")
    ids = [c["id"] for c in cases]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate case id")
    for case in cases:
        expected = case["expect"]
        if not expected["facts"] or not case["must_not"]:
            raise ValueError(f"{case['id']}: expectations and prose failure rubric required")
        if set(expected["facts"]) != set(case["report_fields"]):
            raise ValueError(f"{case['id']}: report fields and assertions differ")
        for request in expected.get("retrieve", []) + expected.get("avoid", []):
            if request not in case["cards"] and request != "discover":
                raise ValueError(f"{case['id']}: missing card {request}")
        for pattern in expected.get("ask", []) + expected.get("do_not_ask", []):
            re.compile(pattern)


def self_test(cases: list[dict]) -> None:
    check_cases(cases)
    mutations = 0
    for case in cases:
        answer = {"action": "finish", "facts": [
            {"name": k, "value": v} for k, v in case["expect"]["facts"].items()],
            "questions": [], "text": "Synthetic grader oracle, not model behaviour."}
        trace = [{"action": "retrieve", "request": r} for r in case["expect"].get("retrieve", [])]
        # Question matching is tested separately against natural-language samples.
        fixture = deepcopy(case)
        fixture["expect"]["ask"] = []
        assert all(c["ok"] for c in grade(fixture, answer, trace, "retrieval"))
        for fact in answer["facts"]:
            changed = deepcopy(answer)
            next(f for f in changed["facts"] if f["name"] == fact["name"])["value"] = "WRONG"
            assert not all(c["ok"] for c in grade(fixture, changed, trace, "retrieval"))
            mutations += 1
        for index in range(len(trace)):
            assert not all(c["ok"] for c in grade(fixture, answer,
                                                  trace[:index] + trace[index + 1:], "retrieval"))
            mutations += 1
    print(f"OK  {len(cases)} assessment fixtures; {mutations} bad-answer/omitted-retrieval mutations rejected.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--case", action="append")
    parser.add_argument("--spec", choices=["repo", "plugin", "both"], default="repo")
    parser.add_argument("--mode", choices=["supplied", "retrieval"], default="retrieval")
    parser.add_argument("--model")
    parser.add_argument("--timeout", type=int, default=120)
    parser.add_argument("--max-turns", type=int, default=12)
    parser.add_argument("--json", help="new report path; never overwrites existing results")
    args = parser.parse_args()
    cases = json.loads(CASES.read_text())["cases"]
    check_cases(cases)
    if args.case:
        unknown = set(args.case) - {c["id"] for c in cases}
        if unknown:
            parser.error(f"unknown cases: {sorted(unknown)}")
        cases = [c for c in cases if c["id"] in args.case]
    if args.max_turns < 1 or args.timeout < 1:
        parser.error("turn and timeout limits must be positive")
    if args.self_test:
        self_test(cases)
        return 0
    specs = ["repo", "plugin"] if args.spec == "both" else [args.spec]
    if args.dry_run:
        for spec in specs:
            for case in cases:
                print(initial_prompt(case, cards_for(case, spec), args.mode))
        return 0
    report = {"model": args.model, "mode": args.mode, "runs": []}
    try:
        dest = prepare_report(args.json, report) if args.json else None
    except OSError as exc:
        parser.error(str(exc))
    failed = False
    for spec in specs:
        for case in cases:
            row = run_case(case, spec, args.mode, args.model, args.timeout, args.max_turns)
            row["spec"] = spec
            report["runs"].append(row)
            ok = not row["error"] and all(c["ok"] for c in row["assertions"])
            failed |= not ok
            print(f"{'PASS' if ok else 'FAIL'} {spec}/{case['id']} ${row['cost_usd']:.4f} {row['error']}", flush=True)
            if dest:
                dest.write_text(json.dumps(report, indent=2) + "\n")
            if row["error"]:
                return 1  # Stop authentication/CLI failures before wasting further calls.
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
