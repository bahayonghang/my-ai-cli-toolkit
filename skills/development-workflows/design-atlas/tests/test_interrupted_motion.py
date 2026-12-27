"""Check what readers and eval runners can reach without launching a browser."""

import json
import re
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]


class InterruptedMotionTests(unittest.TestCase):
    def test_motion_routes_cover_interrupted_actions_and_values(self):
        index = (SKILL / "references/problem-index.md").read_text(encoding="utf-8")
        motion = index.split("\n## Motion\n", 1)[1].split("\n## ", 1)[0]
        targets = set(re.findall(r"\]\((craft-polish\.md#[^)]+)\)", motion))
        for anchor in ("state-motion-and-interruption", "drag-target-and-cancellation",
                       "returning-to-a-list", "deleting-an-item", "scroll-driven-stories",
                       "changing-numbers"):
            with self.subTest(route=anchor):
                self.assertIn(f"craft-polish.md#{anchor}", targets)

    def test_motion_evals_provide_the_same_initial_problem_and_dense_control(self):
        cases = json.loads((SKILL / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        inputs = {c["expected_output"].split(" ")[0]: c["files"] for c in cases}
        for name in ("reverse-drag", "dense-feed", "delete-recovery"):
            with self.subTest(scenario=name):
                files = inputs[f"[#198:{name}]"]
                self.assertCountEqual(files, [
                    "tests/fixtures/motion/index.html", "tests/fixtures/motion/list.js"
                ])
                for path in files:
                    self.assertTrue((SKILL / path).is_file(), path)
