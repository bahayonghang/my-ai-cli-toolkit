"""Check the public navigation routes. Browser behavior has a separate replay."""

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class SidebarNavigationTests(unittest.TestCase):
    def test_layout_routes_to_structure_and_navigation_before_materials(self):
        index = (ROOT / "references/problem-index.md").read_text(encoding="utf-8")
        layout = index.split("\n## Typography and layout\n", 1)[1].split("\n## ", 1)[0]
        targets = re.findall(r"\]\(sidebar-architecture\.md#([^)]+)\)", layout)
        for topic in ("sidebar-geometry", "narrow-navigation"):
            with self.subTest(topic=topic):
                self.assertIn(topic, targets)

    def test_workbench_eval_ships_the_failure_and_the_short_page_control(self):
        cases = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        scenarios = {case["expected_output"].split()[0]: case["files"] for case in cases}
        for scenario in ("pane-preference", "short-page"):
            with self.subTest(scenario=scenario):
                key = f"[#200:{scenario}]"
                self.assertIn(key, scenarios.keys())
                self.assertCountEqual(scenarios[key], [
                    "tests/fixtures/sidebar/index.html", "tests/fixtures/sidebar/navigation.js",
                ])
                for path in scenarios[key]:
                    self.assertTrue((ROOT / path).is_file(), path)
