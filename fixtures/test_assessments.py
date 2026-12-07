"""Offline checks of assessment fixtures, mock discovery and grader failures."""

from datetime import date, timedelta
from decimal import Decimal
import json
import re
import unittest
from unittest.mock import patch

import run_assessments as assessment


class AssessmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = json.loads(assessment.CASES.read_text())["cases"]
        cls.by_id = {c["id"]: c for c in cls.cases}

    def test_fixture_consistency_and_grader_mutations(self):
        assessment.self_test(self.cases)

    def test_initial_retrieval_prompt_does_not_leak_hidden_cards_or_answers(self):
        case = self.by_id["external-plan-discovery"]
        prompt = assessment.initial_prompt(case, assessment.cards_for(case, "repo"), "retrieval")
        self.assertNotIn("outside_coach", prompt)
        self.assertNotIn("library_a", prompt)
        self.assertNotIn("must_not", prompt)
        self.assertNotIn("expect", prompt)
        self.assertIn("discover", prompt)

    def test_mocked_discovery_reveals_external_plan_only_after_retrieval(self):
        case = self.by_id["external-plan-discovery"]
        requests = ["discover", "plans.coach", "race.calendar", "plans.scheduled",
                    "plans.library", "activities.completed"]
        answer = {"action": "finish", "request": "", "questions": [],
                  "facts": [{"name": k, "value": v} for k, v in case["expect"]["facts"].items()],
                  "text": "There is an existing external plan; resolve intent before adding another."}
        turns = []

        def scripted_agent(prompt, *_):
            # Tests transport and disclosure timing, not intelligent tool selection.
            turns.append(prompt)
            if len(turns) <= len(requests):
                response = {"action": "retrieve", "request": requests[len(turns) - 1],
                            "questions": [], "facts": [], "text": ""}
            else:
                response = answer
            return response, "", 0.0

        with patch.object(assessment, "run_claude", side_effect=scripted_agent):
            row = assessment.run_case(case, "repo", "retrieval", None, 1, 8)
        self.assertFalse(row["error"])
        self.assertTrue(all(c["ok"] for c in row["assertions"]))
        self.assertNotIn("outside_coach", turns[3])
        self.assertIn("outside_coach", turns[4])
        self.assertIn("Week 4 of an external running plan", turns[5])

    def test_failed_cli_stops_case_without_extra_calls(self):
        with patch.object(assessment, "run_claude", return_value=(None, "not authenticated", 0)) as call:
            row = assessment.run_case(self.cases[0], "repo", "retrieval", None, 1, 12)
        self.assertEqual(call.call_count, 1)
        self.assertEqual(row["error"], "not authenticated")
        self.assertFalse(row["assertions"])

    def test_turn_limit_bounds_retrieval(self):
        with patch.object(assessment, "run_claude", return_value=(
                {"action": "retrieve", "request": "discover", "questions": []}, "", 0)) as call:
            row = assessment.run_case(self.cases[0], "repo", "retrieval", None, 1, 2)
        self.assertEqual(call.call_count, 2)
        self.assertEqual(row["error"], "turn limit reached")

    def test_missing_question_repeated_known_fact_and_multiple_bundles_fail(self):
        case = self.by_id["interruption-clarification"]
        answer = {"facts": [{"name": k, "value": v} for k, v in case["expect"]["facts"].items()],
                  "text": "Conditional on the reported foot limitation."}
        trace = [{"action": "retrieve", "request": r} for r in case["expect"]["retrieve"]]
        good = {"questions": ["What explains the training gap, and how is recovery or any pain now?"]}
        self.assertTrue(all(c["ok"] for c in assessment.grade(case, answer, trace + [good], "retrieval")))
        for wording in ("What explains the three zero-running weeks, and how is recovery now?",
                        "What led to the weeks without running, and are there current limitations?",
                        "What led to the weeks without recorded running, and are you fully recovered?"):
            self.assertTrue(all(c["ok"] for c in assessment.grade(
                case, answer, trace + [{"questions": [wording]}], "retrieval")))
        for questions in ([], [good, good], [{"questions": ["Which days are available?"]}]):
            self.assertFalse(all(c["ok"] for c in assessment.grade(case, answer, trace + questions, "retrieval")))

    def test_quick_lookup_cannot_hide_questions(self):
        case = self.by_id["quick-lookup"]
        answer = {"facts": [{"name": k, "value": v} for k, v in case["expect"]["facts"].items()],
                  "text": "6.2 km recorded by recorder_a."}
        checks = assessment.grade(case, answer, [{"questions": ["How recovered are you?"]}], "supplied")
        self.assertFalse(all(c["ok"] for c in checks))

    def test_missing_null_fact_and_numeric_boolean_fail(self):
        case = self.by_id["partial-source-known-defect"]
        for facts in (
            [{"name": "available_running_km", "value": 18},
             {"name": "complete_recovery_coverage", "value": False}],
            [{"name": "available_running_km", "value": 18},
             {"name": "complete_recovery_coverage", "value": 0},
             {"name": "date_specific_hr", "value": None}],
        ):
            checks = assessment.grade(case, {"facts": facts, "text": "Partial coverage."}, [], "supplied")
            self.assertFalse(all(c["ok"] for c in checks))
        quick = self.by_id["quick-lookup"]
        facts = [{"name": k, "value": v} for k, v in quick["expect"]["facts"].items()]
        next(f for f in facts if f["name"] == "questions_count")["value"] = False
        self.assertFalse(all(c["ok"] for c in assessment.grade(
            quick, {"facts": facts, "text": "Lookup."}, [], "supplied")))
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            assessment.check_cases([])

    def test_fixture_plan_arithmetic_and_dates_independently(self):
        case = self.by_id["plan-arithmetic-and-conflicts"]
        draft = case["cards"]["plan.draft"]
        session = draft["sessions"][0]
        distance = (Decimal(str(session["warmup_km"])) + Decimal(str(session["cooldown_km"]))
                    + Decimal(session["reps"] * session["work_m"]
                              + session["recoveries"] * session["recovery_m"]) / 1000)
        self.assertEqual(distance, Decimal(str(case["expect"]["facts"]["fixed_session_km"])))
        weekly = distance + sum(Decimal(str(s["easy_km"])) for s in draft["sessions"][1:])
        self.assertEqual(weekly, Decimal(str(case["expect"]["facts"]["fixed_week_km"])))
        timed = draft["timed_alternative"]
        self.assertEqual(timed["reps"] * timed["work_min"]
                         + timed["recoveries"] * timed["recovery_min"] + timed["cooldown_min"],
                         case["expect"]["facts"]["timed_minutes"])
        self.assertEqual(date.fromisoformat(session["date"]).strftime("%A"), "Tuesday")
        race = self.by_id["course-and-holiday"]
        self.assertEqual((date.fromisoformat(race["expect"]["facts"]["race_date"])
                          - date.fromisoformat(race["initial"]["today"])).days, 62)
        self.assertEqual((date(2027, 5, 23) - date(2027, 5, 10)).days + 1, 14)
        race_day = date.fromisoformat(race["expect"]["facts"]["race_date"])
        day = date(2027, 5, 24)
        slots = []
        while day < race_day:
            if day.strftime("%A") in race["initial"]["confirmed"]["available_days"]:
                slots.append(day.isoformat())
            day += timedelta(days=1)
        self.assertEqual(slots, ["2027-05-25", "2027-05-27", "2027-05-30", "2027-06-01", "2027-06-03"])
        self.assertEqual(len(slots), race["expect"]["facts"]["available_slots_after_holiday"])
        history = self.by_id["interruption-clarification"]["cards"]["training.history"]
        start, end = [date.fromisoformat(d) for d in history["window"].split(" through ")]
        self.assertEqual((end - start).days + 1, 7 * len(history["weekly_running_km"]))

    def test_training_fixture_totals_independently(self):
        case = self.by_id["mixed-workload-continuity"]
        sessions = case["cards"]["activities.week"]["sessions"]
        self.assertEqual(sum(s.get("running_km") or 0 for s in sessions),
                         case["expect"]["facts"]["known_running_km"])
        self.assertEqual(max(s.get("continuous_km", s.get("longest_continuous_km", 0)) for s in sessions),
                         case["expect"]["facts"]["longest_continuous_km"])
        race = self.by_id["untagged-race-pagination"]["cards"]["detail.run_candidate"]
        self.assertEqual(sum(race["splits_s"]), race["chip_s"])

    def test_new_guidance_and_entry_point_links_resolve(self):
        skill = assessment.SPEC_SOURCES["plugin"]
        paths = [assessment.ROOT / "CLAUDE.md", skill]
        for name in assessment.GUIDES:
            paths.extend([assessment.ROOT / "spec" / name, skill.parent / "references" / name])
        paths.extend([assessment.ROOT / "evidence" / "2026-12-07-running-guidance.md",
                      skill.parent / "references" / "2026-12-07-running-guidance.md"])
        for path in paths:
            for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", path.read_text()):
                if "://" in link or link.startswith("#"):
                    continue
                self.assertTrue((path.parent / link.split("#")[0]).exists(), f"{path}: {link}")

    def test_both_entry_points_ship_distinct_guidance_cards(self):
        for spec in ("repo", "plugin"):
            cards = assessment.cards_for(self.cases[0], spec)
            for name in assessment.GUIDES:
                self.assertIn("read." + name, cards["discover"]["read_only_requests"])
                self.assertGreater(len(cards["read." + name]), 100)


if __name__ == "__main__":
    unittest.main()
