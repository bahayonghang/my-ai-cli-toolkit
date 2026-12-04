"""Public internal-review workflow and executable state-recovery examples (#109)."""
import json
from pathlib import Path

from support import FIXTURES, Harness


class StateReviewTest(Harness):
    def prepare_sample(self, name):
        self.git("commit", "-q", "--allow-empty", "-m", "initial")
        self.write(name, (FIXTURES / name).read_text(encoding="utf-8"))
        self.git("add", name)
        return self.prepare("--reviewer", "internal", "worktree")

    def test_desktop_finding_and_unknown_plugin_reach_the_report(self):
        info = self.prepare_sample("outline.py")
        prompt = Path(info["prompt"]).read_text(encoding="utf-8")
        self.assertIn("## State ownership and recovery", prompt)
        finding = {
            "priority": "P2", "path": "outline.py", "layer": "staged", "line": 26,
            "problem": "Selecting A then B can leave title B above body A when A returns last.",
            "verify": "Select A then B, release B's callbacks first, and check both fields stay B.",
        }
        limit = "Inspect thumbnails.offer or deliver revisions 2 then 1 to the real plugin."
        self.cli("submit", info["run-id"], "--reviewer", "internal", "--batch", "1",
                 stdin=json.dumps({"findings": [finding], "limits": [limit]}), code=0)
        report = self.finalize(info["run-id"])
        for expected in ("[P2] `outline.py:26`", finding["problem"], finding["verify"], limit):
            self.assertIn(expected, report)

    def test_recovery_check_reaches_internal_reviewer(self):
        info = self.prepare_sample("local_index.py")
        prompt = Path(info["prompt"]).read_text(encoding="utf-8")
        self.assertIn("first durable effect", prompt)
        finding = {
            "priority": "P2", "path": "local_index.py", "layer": "staged", "line": 25,
            "problem": "A notes row persists before its checkpoint. A retry appends it again.",
            "verify": "Fail the checkpoint after the row write, restart, and count rows for that ID.",
        }
        self.cli("submit", info["run-id"], "--reviewer", "internal", "--batch", "1",
                 stdin=json.dumps({"findings": [finding], "limits": []}), code=0)
        report = self.finalize(info["run-id"])
        for expected in ("[P2] `local_index.py:25`", finding["problem"], finding["verify"]):
            self.assertIn(expected, report)
