"""Pair the real task inputs without embedding the evaluator's answer."""
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from _task_fixtures import cases_for, check_initial_view

ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class PairedInputs(unittest.TestCase):
    def test_duplicate_scenarios_cannot_overwrite_each_other(self):
        case = {"expected_output": "[#221:trace] demo"}
        with patch.object(Path, "read_text", return_value=json.dumps({"evals": [case, case]})):
            with self.assertRaisesRegex(ValueError, "trace"):
                cases_for(221)

    def test_initial_view_requires_both_scroll_origins_after_fonts(self):
        page = Mock(viewport_size={"width": 1280, "height": 800})
        for dx, dy in ((1, 0), (0, 1)):
            page.evaluate.side_effect = [None, [1280, 800, dx, dy]]
            with self.assertRaises(AssertionError):
                check_initial_view(page)
        page.evaluate.side_effect = [None, [1280, 800, 0, 0]]
        check_initial_view(page)
        self.assertEqual(page.evaluate.call_args_list[-2].args, ("document.fonts.ready",))

    def test_natural_discovery_is_separate_from_trigger_and_output_cases(self):
        tasks = read("tests/fixtures/paired-227.json")["discovery"]
        self.assertEqual([task["prompt"] for task in tasks], [
            "这个后台首页看着太 AI 了，先告诉我哪一处最值得改，别动文件。",
            "这张页面有股模板味，为什么？",
            "给装帧工作室做个可以查技法的小站。",
        ])
        for task in tasks:
            self.assertEqual(set(task), {"prompt", "files"})
            for relative in task["files"]:
                source = (ROOT / relative).resolve()
                self.assertTrue(source.is_relative_to(ROOT / "tests/fixtures/task-aware"))
                self.assertTrue(source.is_file(), relative)
            for path in ("SKILL.md", "agents/interface.yaml", "evals/trigger_cases.json", "evals/evals.json"):
                self.assertNotIn(task["prompt"], (ROOT / path).read_text(encoding="utf-8"))
        self.assertEqual(tasks[0]["files"], tasks[1]["files"])
        self.assertEqual({Path(p).name for p in tasks[0]["files"]},
                         {"cards.html", "directory.js", "directory.css", "DESIGN.md"})
        lookup = cases_for(220)["lookup"]
        self.assertEqual(tasks[2]["files"], lookup["files"])
        self.assertFalse(any(p.endswith(".html") for p in tasks[2]["files"]))

    def test_pairing_uses_frozen_inputs_and_excludes_the_reference_outputs(self):
        tasks = read("tests/fixtures/paired-227.json")
        cases = {row["id"]: row for row in read("evals/evals.json")["evals"]}
        for ticket, ids in tasks["tickets"].items():
            for i in ids:
                row = cases[i]
                self.assertTrue(row["expected_output"].startswith(f"[#{ticket}:"), i)
                self.assertTrue(row["assertions"])
                for relative in row["files"]:
                    file = ROOT / relative
                    self.assertTrue(file.is_file(), relative)
                    self.assertTrue(file.resolve().is_relative_to(ROOT / "tests/fixtures"))
                    self.assertTrue({"example", "reference", "reports", "evals"}.isdisjoint(Path(relative).parts))
        self.assertEqual(sorted(i for ids in tasks["tickets"].values() for i in ids),
                         list(range(203, 238)))
        self.assertEqual(tasks["exclude"], [14, 150, 181])
        self.assertTrue(all(not cases[i]["files"] for i in tasks["exclude"]))

    def test_selection_and_removal_follow_the_requested_operation(self):
        start = (ROOT / "references/implementation.md").read_text(encoding="utf-8").split("## Apply")[0]
        self.assertRegex(start, r"selector.*directly")
        self.assertRegex(start, r"selection.*contract")
        self.assertRegex(start, r"Undo.*restor")
        self.assertNotIn("select and focus the next", start)

    def test_diagnosis_explains_kept_priorities_and_sample_limits(self):
        problem = (ROOT / "references/problem-index.md").read_text(encoding="utf-8")
        data = (ROOT / "references/data-stress.md").read_text(encoding="utf-8")
        self.assertRegex(problem, r"lookup.*promot")
        self.assertRegex(data, r"reply.*length.*limit")

    def test_edit_report_includes_judgement_and_limits(self):
        restyle = (ROOT / "references/restyle.md").read_text(encoding="utf-8").split("## 1.")[0]
        for term in ("reply", "gate ID", "unverified", "self-check"):
            self.assertIn(term, restyle)
        build = (ROOT / "references/implementation.md").read_text(encoding="utf-8").split("## Apply")[0]
        self.assertRegex(build, r"booking.*44b.*inapplicable")

    def test_implementation_keeps_review_inside_the_original_authority(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        guide = (ROOT / "references/implementation.md").read_text(encoding="utf-8")
        checks = guide.split("## 6. Anti-slop check", 1)[1].split("## 7.", 1)[0]
        self.assertIn("outside the original authorization", checks)
        self.assertIn("approved structure", checks)
        self.assertIn("missing evidence", checks)
        self.assertNotIn("On `fix`, apply the fixes", checks)
        self.assertIn("within scope", entry.split("## Verification and output")[1])

    def test_diagnosis_allows_a_working_design_and_review_uses_the_whole_packet(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        problem = (ROOT / "references/problem-index.md").read_text(encoding="utf-8")
        review = (ROOT / "references/review-prompt.md").read_text(encoding="utf-8")
        self.assertIn("no change", entry.split("**Problem /")[1].split("**Colour only")[0])
        self.assertIn("no change", problem.split("## Motion")[0])
        self.assertIn("single component", entry.split("### Build and contract")[1])
        preflight = review.split("## How to run it")[1].split("1. Keep captures")[0]
        self.assertIn("inventory", preflight)
        self.assertIn("run record", preflight)
