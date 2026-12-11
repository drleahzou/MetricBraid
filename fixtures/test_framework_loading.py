"""Offline loading regressions: installed assets and tool-disabled evaluations."""

import contextlib
import io
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import run_fixtures as runner

ROOT = runner.ROOT
NAME = "2026-12-08-routing-framework.md"


class FrameworkLoadingTests(unittest.TestCase):
    def test_small_entry_retains_all_section_anchors(self):
        entry = (ROOT / "CLAUDE.md").read_text()
        full = (ROOT / "spec" / NAME).read_text()
        self.assertLess(len(entry.encode()), 8000)
        for heading in re.findall(r"^#{2,6} .+$", full, re.M):
            self.assertIn(heading, entry)
        self.assertIn("entire", entry)
        self.assertIn("stop analysis", entry)

    def test_project_template_works_without_repository_or_plugin_paths(self):
        templates = ROOT / "plugins/metricbraid/templates"
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory).resolve()
            (project / "spec").mkdir()
            for source, target in ((templates / "CLAUDE.md", project / "CLAUDE.md"),
                                   (templates / "spec" / NAME, project / "spec" / NAME),
                                   (templates / "devices.yaml", project / "devices.yaml")):
                shutil.copyfile(source, target)
            entry = (project / "CLAUDE.md").read_text()
            self.assertIn(f"(spec/{NAME})", entry)
            full = (project / "spec" / NAME).read_text()
            self.assertIn("## SAFETY BOUNDARY", full)
            self.assertIn("### Rule D — self-reported intake", full)
            for path in (project / "CLAUDE.md", project / "spec" / NAME):
                for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", path.read_text()):
                    if link.startswith(("http", "#", "mailto")):
                        continue
                    target = (path.parent / link.split("#")[0]).resolve()
                    self.assertTrue(target.is_relative_to(project))
                    self.assertTrue(target.exists(), link)

    def test_each_evaluation_entry_supplies_the_entire_matching_reference(self):
        for spec in runner.SPEC_SOURCES.values():
            with self.subTest(spec=spec):
                reference = runner.FRAMEWORK_SOURCES[spec].read_text()

                def model_call(command, **kwargs):
                    path = Path(command[command.index("--append-system-prompt-file") + 1])
                    text = path.read_text()
                    self.assertIn(spec.read_text(), text)
                    self.assertIn(reference, text)
                    self.assertEqual(command[command.index("--tools") + 1], "")
                    return SimpleNamespace(stdout=json.dumps({"structured_output": {"observations": []}}))

                with patch.object(runner.subprocess, "run", side_effect=model_call) as model:
                    _, error, cost = runner.run_claude("Synthetic input", spec, {}, None, 1)
                self.assertEqual(error, "")
                self.assertEqual(cost, 0)
                model.assert_called_once()

    def test_missing_required_reference_never_calls_model(self):
        with tempfile.TemporaryDirectory() as directory:
            for spec in runner.SPEC_SOURCES.values():
                with patch.dict(runner.FRAMEWORK_SOURCES, {spec: Path(directory) / "missing.md"}), \
                        patch.object(runner.subprocess, "run") as model:
                    answer, error, cost = runner.run_claude("Synthetic input", spec, {}, None, 1)
                self.assertIsNone(answer)
                self.assertIn("no model call made", error)
                self.assertEqual(cost, 0)
                model.assert_not_called()

    def test_dry_run_includes_full_rules_for_both_entry_points(self):
        output = io.StringIO()
        with patch.object(sys, "argv", ["run_fixtures.py", "--spec", "both", "--dry-run"]), \
                patch.object(runner, "run_claude") as model, contextlib.redirect_stdout(output):
            self.assertEqual(runner.main(), 0)
        for reference in runner.FRAMEWORK_SOURCES.values():
            self.assertIn(reference.read_text(), output.getvalue())
        model.assert_not_called()

    def test_empty_or_undecodable_reference_never_calls_model(self):
        with tempfile.TemporaryDirectory() as directory:
            reference = Path(directory) / "invalid.md"
            spec = runner.SPEC_SOURCES["repo"]
            for content in (b"  \n", b"\xff"):
                reference.write_bytes(content)
                with patch.dict(runner.FRAMEWORK_SOURCES, {spec: reference}), \
                        patch.object(runner.subprocess, "run") as model:
                    answer, error, _ = runner.run_claude("Synthetic input", spec, {}, None, 1)
                self.assertIsNone(answer)
                self.assertIn("no model call made", error)
                model.assert_not_called()

    def test_dry_run_missing_reference_returns_error_without_model_calls(self):
        spec = runner.SPEC_SOURCES["repo"]
        with tempfile.TemporaryDirectory() as directory, \
                patch.dict(runner.FRAMEWORK_SOURCES, {spec: Path(directory) / "missing.md"}), \
                patch.object(sys, "argv", ["run_fixtures.py", "--dry-run"]), \
                patch.object(runner, "run_claude") as model, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(runner.main(), 2)
        model.assert_not_called()


if __name__ == "__main__":
    unittest.main()
