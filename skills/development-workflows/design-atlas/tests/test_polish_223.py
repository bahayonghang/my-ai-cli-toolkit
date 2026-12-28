"""Public Restyle decisions and the paired project inputs for #223."""
import json
from pathlib import Path
import tempfile
import unittest

from test_read_only_222 import ROOT, snapshot, stage


def inputs():
    rows = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
    return {row["expected_output"].split("]", 1)[0].split(":", 1)[1]: row
            for row in rows if row["expected_output"].startswith("[#223:")}


class Polish(unittest.TestCase):
    def test_stop_before_capture_even_with_conditional_permission(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        branch = entry.split("### Restyle branch")[1].split("### Audit branch")[0]
        before_capture = branch.split("init --mode capture")[0]
        self.assertRegex(before_capture, r"(?i)stop.*no change")
        guide = (ROOT / "references/restyle.md").read_text(encoding="utf-8")
        decision = guide.split("## 4. Pick the design source")[0]
        self.assertIn("anti-slop.md#read-only-diagnosis", decision)
        self.assertRegex(decision, r"(?i)stop.*capture.*backup")
        craft = (ROOT / "references/craft-polish.md").read_text(encoding="utf-8")
        self.assertIn("restyle.md#before-writing", craft)
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            stage(project, inputs()["conditional"])
            self.assertEqual(set(snapshot(project)), {Path("index.html"), Path("notebook.css")})

    def test_approved_layout_stays_within_one_object_and_keeps_required_copy(self):
        guide = (ROOT / "references/restyle.md").read_text(encoding="utf-8")
        decision = guide.split("### Before writing")[1].split("## 4.")[0]
        self.assertRegex(decision, r"(?i)approved layout.*one object")
        self.assertRegex(decision, r"(?i)Floor.*scope")
        self.assertIn("Spec-First", guide.split("## 6. Fix order")[1].split("## 7.")[0])
        craft = (ROOT / "references/craft-polish.md").read_text(encoding="utf-8")
        self.assertRegex(craft, r"(?i)before removing.*(lose|lost|loss)")
        pair = inputs()
        self.assertEqual(pair["inspect"]["files"], pair["edit"]["files"])
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            stage(project, pair["edit"])
            self.assertEqual(set(snapshot(project)), {
                Path("pickup.html"), Path("desk.css"), Path("DESIGN.md")})

    def test_replay_keeps_the_start_and_the_second_state_comparable(self):
        guide = (ROOT / "references/restyle.md").read_text(encoding="utf-8")
        checks = guide.split("## 8. Verify")[1]
        for field in ("sort", "filter", "selection", "theme", "viewport", "scroll",
                      "trigger", "second state", "neutral", "diff"):
            with self.subTest(field=field):
                self.assertIn(field, checks)
