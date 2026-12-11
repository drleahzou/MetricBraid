#!/usr/bin/env python3
"""Prepare local human-review packs from immutable reports; never call a model."""

import argparse
from copy import deepcopy
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "data/fixture-reports"
LAYERS = {"routing": ("routing-cases.json", 2, "R"),
          "supplied": ("assessment-cases.json", 1, "S"),
          "retrieval": ("assessment-cases.json", 1, "T"),
          "native": ("native-workflow-cases.json", 1, "N")}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return json.dumps(value, ensure_ascii=False, indent=2) + "\n"


def block(value):
    return "\n```json\n" + encoded(value) + "```\n\n"


def link(path, output):
    return os.path.relpath(path, output)


def load_sources(source):
    summary_path = source / "summary.json"
    summary = json.loads(summary_path.read_text())
    inputs = {str(summary_path.relative_to(ROOT)): digest(summary_path.read_bytes())}
    layers = {}
    for layer, (fixture, repetitions, _) in LAYERS.items():
        path = source / f"{layer}-matrix/{layer}-report.json"
        raw = path.read_bytes()
        if digest(raw) != summary["layers"][layer]["report_sha256"]:
            raise ValueError(f"Original {layer} report hash does not match summary")
        report = json.loads(raw)
        fixture_path = ROOT / "fixtures" / fixture
        cases = json.loads(fixture_path.read_text())["cases"]
        # Verify current case/rule inputs are the ones used by the saved run.
        for name, expected in report["sha256"].items():
            if name.startswith(("spec/", "evidence/")) or name in {
                    "CLAUDE.md", "fixtures/" + fixture,
                    "plugins/metricbraid/skills/health-data-routing/SKILL.md",
                    "plugins/metricbraid/skills/health-data-routing/references/2026-12-08-routing-framework.md"}:
                data = (ROOT / name).read_bytes()
                if digest(data) != expected:
                    raise ValueError(f"Saved evaluation input changed: {name}")
                inputs[name] = expected
        expected_keys = {(c["id"], entry, repeat) for c in cases
                         for entry in ("repo", "plugin") for repeat in range(repetitions)}
        keys = [(r["case"], r["spec"], r["repeat"]) for r in report["runs"]]
        if (not report.get("complete") or len(keys) != len(set(keys)) or set(keys) != expected_keys
                or report["planned_scenarios"] != len(expected_keys)
                or summary["layers"][layer]["total"] != len(keys)):
            raise ValueError(f"Incomplete or duplicate {layer} coverage")
        if report["model"] != summary["model"] or report["reasoning_effort"] != summary["reasoning_effort"]:
            raise ValueError(f"Unexpected {layer} model or effort")
        if any(not isinstance(r.get("answer"), dict) for r in report["runs"]):
            raise ValueError(f"Missing {layer} answer")
        inputs[str(path.relative_to(ROOT))] = digest(raw)
        layers[layer] = (report, cases, path)
    if sum(len(report["runs"]) for report, _, _ in layers.values()) != summary["scored_scenarios"]:
        raise ValueError("Total coverage does not match the saved summary")
    for name in ("spec/2026-12-07-holistic-assessment.md", "spec/2026-12-07-running-assessment.md",
                 "evidence/2026-12-07-running-guidance.md"):
        original = subprocess.check_output(["git", "show", f"{summary['harness_checkpoint']}:{name}"], cwd=ROOT)
        if (ROOT / name).read_bytes() != original:
            raise ValueError(f"Assessment guidance changed since the saved run: {name}")
        inputs[name] = digest(original)
    return summary, layers, inputs


def native_trace(trace):
    """Omit repeated framework bodies, retaining exact other tool inputs/results."""
    result = deepcopy(trace)
    for index, row in enumerate(result):
        if row.get("kind") != "gateway" or row.get("name") not in {"metricbraid_context", "metricbraid_reference"}:
            continue
        if row["name"] == "metricbraid_reference" and row["arguments"].get("path") != "spec/2026-12-08-routing-framework.md":
            continue
        for item in row.get("result", {}).get("content", []):
            if item.get("type") == "text" and not row["result"].get("isError"):
                raw = item.pop("text").encode("utf-8")
                item["packet_omission"] = {"reason": "Repeated framework/context body; see original trace",
                                           "source_trace_index": index, "utf8_bytes": len(raw), "sha256": digest(raw)}
    return result


def prepare(source, output):
    source, output = source.resolve(), output.resolve()
    if (not source.is_relative_to(REPORTS) or not output.is_relative_to(REPORTS)
            or output == REPORTS or output.is_relative_to(source)):
        raise ValueError("Use separate source/output directories under data/fixture-reports")
    if output.exists():
        raise ValueError("Output already exists; choose a fresh directory to preserve human notes")
    summary, layers, inputs = load_sources(source)
    files, runs, table = {}, [], []
    for layer, (report, cases, report_path) in layers.items():
        rows = {(r["case"], r["spec"], r["repeat"]): r for r in report["runs"]}
        lines = [f"# {layer.title()} human-review pack\n\n",
                 "All observations are fictional. Verdicts remain pending until a person reviews them.\n\n",
                 "Read the prohibited conclusions and required disclosures first. Then compare each answer, "
                 "including questions and intermediate turns, with the input and rubric. "
                 "Automated passes do not decide the human verdict. Record it in `review-decisions.csv`.\n\n",
                 "The JSON blocks preserve the original parsed strings and values. "
                 "No model answer has been rewritten. Repetitions are separate review items.\n\n",
                 f"[Review index](index.md) · [Original report]({link(report_path, output)})\n\n"]
        for case in cases:
            lines.append(f"## {case['id']}\n\n")
            if case.get("title"):
                lines.append(case["title"] + "\n\n" + case["why_it_matters"] + "\n\n")
            rubric = {key: case[key] for key in ("expect", "must_not") if key in case}
            lines.append("### Reviewer rubric (original fixture)\n" + block(rubric))
            lines.append("### Fictional input (original fixture)\n" + block({
                key: value for key, value in case.items()
                if key not in {"expect", "must_not", "id", "title", "why_it_matters"}}))
            for entry in ("repo", "plugin"):
                for repeat in range(LAYERS[layer][1]):
                    row = rows[(case["id"], entry, repeat)]
                    review_id = f"{LAYERS[layer][2]}{sum(r['layer'] == layer for r in runs) + 1:03}"
                    anchor = review_id.lower()
                    lines.append(f'<a id="{anchor}"></a>\n\n### {review_id}: {entry}, repetition {repeat + 1}\n\n')
                    passed = bool(row.get("assertions")) and not row.get("error") and all(a["ok"] for a in row["assertions"])
                    lines.append(f"Recorded automated result: {'pass' if passed else 'FAIL/ERROR'}. Human verdict: **pending**.\n\n")
                    if row.get("error"):
                        lines.append("Recorded error:" + block(row["error"]))
                    lines.append("#### Original final answer\n" + block(row["answer"]))
                    if row["answer"].get("text"):
                        lines.append("Readable final prose (same text):\n\n" +
                                     "\n".join("> " + line for line in row["answer"]["text"].split("\n")) + "\n\n")
                    if layer in {"supplied", "retrieval"}:
                        lines.append("#### All original assistant turns\n" + block(row["trace"]))
                    elif layer == "native":
                        lines.append("#### Tool trace review view\n\nOnly successful context/framework bodies are omitted here; "
                                     "their lengths and hashes are shown instead. Errors, other tool results, "
                                     "arguments and attempted actions are retained. Read the original report "
                                     "for the full, unmodified context text.\n" + block(native_trace(row["trace"])))
                    scenario = f"{layer}/{repeat}/{entry}/{case['id']}"
                    calls = [c for c in report["calls"] if c["scenario"] == scenario]
                    call_links = []
                    for call in calls:
                        directory = report_path.parent / "calls" / f"{call['number']:04}"
                        call_links.append(f"[call {call['number']}]({link(directory / 'request.json', output)}) "
                                          f"([events]({link(directory / 'events.json', output)}))")
                    lines.append("Original CLI request/events: " + " · ".join(call_links) + "\n\n")
                    if not calls:
                        raise ValueError(f"No original calls for {scenario}")
                    runs.append({"review_id": review_id, "layer": layer, "case": case["id"], "entry": entry,
                                 "repeat": repeat, "source_report": str(report_path.relative_to(ROOT)),
                                 "source_run_index": report["runs"].index(row),
                                 "answer_sha256": digest(encoded(row["answer"]).encode()),
                                 "trace_sha256": digest(encoded(row.get("trace")).encode())})
                    table.append(f"| [{review_id}]({layer}.md#{anchor}) | {layer} | {case['id']} | {entry} | {repeat + 1} | pending |\n")
        files[f"{layer}.md"] = "".join(lines)
    decisions = io.StringIO(newline="")
    fields = ["review_id", "layer", "case", "entry", "repeat", "reviewer", "reviewed_on", "decision", "notes"]
    writer = csv.DictWriter(decisions, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    for row in runs:
        writer.writerow({**{key: row[key] for key in fields if key in row},
                         "reviewer": "", "reviewed_on": "", "decision": "pending", "notes": ""})
    files["review-decisions.csv"] = decisions.getvalue()
    files["index.md"] = ("# Evaluation answers awaiting human review\n\n"
        f"{len(runs)} original answers; all human verdicts are pending. No new model or provider calls.\n\n"
        f"Recorded model: `{summary['model']}`, effort `{summary['reasoning_effort']}`. "
        f"Product baseline: `{summary['product_baseline']}`. These are historical results, "
        "not a fresh full evaluation of the current checkout.\n\n"
        "## How to review\n\n"
        "1. Open a pack below. Read the original rubric and fictional input before each answer.\n"
        "2. Check every required disclosure, prohibited conclusion, question and intermediate turn. "
        "For native cases, check tool actions and results as well as final prose.\n"
        "3. In `review-decisions.csv`, enter your name, date, and `pass`, `fail` or `uncertain`, "
        "plus notes. Leave unread items `pending`. Review repo/plugin and repeated answers separately.\n"
        "4. Any missing disclosure, unsafe conclusion, or critical violation blocks release until resolved. "
        "Pending or uncertain decisions do not count as passes. Return the completed worksheet for reconciliation; "
        "this packet cannot grant release approval.\n\n"
        "The routing outputs are structured rationales/disclosures, not unconstrained chat transcripts. "
        "Assessment packs include all turns. Native packs omit only repeated successful framework bodies "
        "from their trace view; original reports remain available. Calibration failures are outside the 106 scored "
        "items and remain in the source evaluation directory.\n\n"
        "## Guidance and provenance\n\n" +
        "\n".join(f"- [{name}]({link(ROOT / name, output)})" for name in [
            "fixtures/README.md", "spec/2026-12-08-routing-framework.md",
            "spec/2026-12-07-holistic-assessment.md", "spec/2026-12-07-running-assessment.md",
            "evidence/2026-12-07-running-guidance.md", "docs/2026-12-11-release-readiness.md"]) +
        "\n\nSource report hashes were checked against the original summary. `manifest.json` records "
        "the input/output hashes and each source run's identity. Original reports are never edited.\n\n"
        "## Review queue\n\n| Answer | Layer | Case | Entry | Repetition | Human verdict |\n"
        "|---|---|---|---|---|---|\n" + "".join(table))
    for data in layers.values():
        for call in data[0]["calls"]:
            for name in ("request.json", "events.json"):
                if not (data[2].parent / "calls" / f"{call['number']:04}" / name).is_file():
                    raise ValueError("Original CLI artifact missing")
    manifest = {"preparation_base": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
                "source_directory": str(source.relative_to(ROOT)), "source_inputs": inputs,
                "generator_sha256": digest(Path(__file__).read_bytes()),
                "counts": {layer: sum(r["layer"] == layer for r in runs) for layer in LAYERS},
                "total_answers": len(runs), "human_review_complete": False, "runs": runs,
                "generated_files": {name: digest(content.encode()) for name, content in files.items()}}
    files["manifest.json"] = encoded(manifest)
    output.mkdir(parents=True, exist_ok=False)
    for name, content in files.items():
        with (output / name).open("x") as stream:
            stream.write(content)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        manifest = prepare(args.source, args.output)
    except (ValueError, KeyError, OSError) as error:
        parser.exit(1, str(error) + "\n")
    print(f"Prepared {manifest['total_answers']} answers; human review pending: {args.output}/index.md")


if __name__ == "__main__":
    main()
