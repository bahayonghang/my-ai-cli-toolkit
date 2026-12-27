"""Reachability of the public controls recipes. Browser replay is opt-in."""

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"


class ControlChoiceTests(unittest.TestCase):
    def test_component_questions_lead_to_their_recipes(self):
        index = (REFERENCES / "problem-index.md").read_text(encoding="utf-8")
        components = index.split("\n## Components\n", 1)[1].split("\n## ", 1)[0]
        for anchor in ("choice-and-commit", "tactile-button-feedback", "feedback-and-recovery"):
            with self.subTest(recipe=anchor):
                self.assertIn(f"](craft-polish.md#{anchor})", components)
        craft = (REFERENCES / "craft-polish.md").read_text(encoding="utf-8")
        feedback = re.search(r"(?ms)^### Feedback and recovery\n(.*?)(?=^##|\Z)", craft)
        self.assertIsNotNone(feedback)
        self.assertIn("](#numbers-loading-and-streaming-content)", feedback[1])

    def test_save_diagnosis_ships_an_offline_example_and_a_keep_case(self):
        cases = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        controls = {case["expected_output"].split()[0]: case for case in cases
                    if case["expected_output"].startswith("[#196:")}
        diagnosis = controls["[#196:save-order]"]
        self.assertRegex(diagnosis["prompt"], "[一-龥]")
        self.assertNotRegex(controls["[#196:keep-draft]"]["prompt"], "[一-龥]")
        self.assertEqual(len(diagnosis["files"]), 1)
        sample = ROOT / diagnosis["files"][0]
        self.assertEqual(sample.suffix, ".html")
        self.assertTrue(sample.is_file())
        self.assertTrue(sample.with_name("replay.py").is_file())


if __name__ == "__main__":
    unittest.main()
