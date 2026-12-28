"""Regression entry points for the optional desktop-size Web replay."""

import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class DesktopReplayTests(unittest.TestCase):
    def test_keyboard_and_material_paths_reach_the_same_replay(self):
        index = (ROOT / "references/problem-index.md").read_text(encoding="utf-8")
        motion = (ROOT / "references/motion-libraries.md").read_text(encoding="utf-8")
        surface = (ROOT / "references/desktop-materials.md").read_text(encoding="utf-8")
        self.assertIn("(motion-libraries.md)", index.split("## Motion\n")[1].split("\n## ")[0])
        self.assertIn("(desktop-materials.md#material-decision)", index)
        self.assertIn("### Desktop replay\n", motion)
        steps = motion.split("### Desktop replay\n")[1].split("\n## ")[0]
        self.assertIn("(desktop-materials.md#material-decision)", steps)
        self.assertIn("(motion-libraries.md#desktop-replay)", surface)

    def test_both_tasks_supply_only_the_original_offline_project(self):
        cases = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        inputs = {c["expected_output"].split()[0]: c["files"] for c in cases}
        directory = ROOT / "tests/fixtures/task-aware/desktop-commands/project"
        files = sorted(p.relative_to(ROOT).as_posix() for p in directory.iterdir())
        self.assertCountEqual([Path(p).name for p in files], ["index.html", "DESIGN.md", "desk.js"])
        for case in ("[#225:command-repeat]", "[#225:desktop-overrides]"):
            with self.subTest(case=case):
                self.assertCountEqual(inputs.get(case, []), files)
