"""Public problem routes and independent inputs for dense content checks."""

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class DenseLayoutTests(unittest.TestCase):
    def test_readers_can_go_straight_to_each_dense_layout_problem(self):
        index = (ROOT / "references/problem-index.md").read_text(encoding="utf-8")
        section = index.partition("\n## Typography and layout\n")[2].partition("\n## ")[0]
        links = re.findall(r"\]\(([^)]+)\)", section)
        for topic in (
            "typography-system.md#mixed-script-line-breaks",
            "typography-system.md#distinguishing-similar-identifiers",
            "typography-system.md#moving-click-targets",
            "information-hierarchy.md#dense-records",
        ):
            with self.subTest(topic=topic):
                self.assertIn(topic, links)

    def test_review_repair_and_roomy_control_start_from_same_problem(self):
        cases = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        by_name = {case["expected_output"].split()[0]: case for case in cases}
        for scenario in ("audit-drawer", "repair-drawer", "roomy-drawer"):
            with self.subTest(scenario=scenario):
                key = f"[#199:{scenario}]"
                self.assertIn(key, by_name.keys())
                files = by_name[key]["files"]
                self.assertEqual(files, ["tests/fixtures/dense-drawer/index.html"])
                self.assertTrue((ROOT / files[0]).is_file())
