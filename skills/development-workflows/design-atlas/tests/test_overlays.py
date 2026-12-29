"""Check public interaction routes and replay inputs, without a browser dependency."""

import json
import re
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]


class OverlayTests(unittest.TestCase):
    def test_interaction_routes_separate_intent_from_space_and_focus(self):
        index = (SKILL / "references/problem-index.md").read_text(encoding="utf-8")
        section = index.split("\n## Interaction\n", 1)[1].split("\n## ", 1)[0]
        targets = set(re.findall(r"\]\((craft-polish\.md#[^)]+)\)", section))
        for anchor in (
            "pointer-safe-submenu-travel",
            "choose-an-overlay-by-its-content-and-task",
            "available-space-and-scrolling",
        ):
            with self.subTest(anchor=anchor):
                self.assertIn(f"craft-polish.md#{anchor}", targets)

    def test_replays_ship_the_problem_and_withhold_the_answer(self):
        cases = json.loads((SKILL / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        scenarios = {c["expected_output"].split(" ")[0]: c for c in cases}
        for name in ("menu-gap", "dialog-edge", "direct-click"):
            with self.subTest(name=name):
                key = f"[#195:{name}]"
                self.assertIn(key, scenarios.keys())
                inputs = scenarios[key]["files"]
                self.assertCountEqual(inputs, [
                    "tests/fixtures/overlays/index.html",
                    "tests/fixtures/overlays/menu.js",
                ])
                for path in inputs:
                    self.assertTrue((SKILL / path).is_file(), path)
