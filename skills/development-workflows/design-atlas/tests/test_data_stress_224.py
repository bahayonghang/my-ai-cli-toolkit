"""Public routes and isolated model inputs. Browser observations run separately."""

import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class DataStressTests(unittest.TestCase):
    def test_diagnosis_and_polish_share_the_replay_instructions(self):
        audit = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("### Audit branch", 1)[1]
        self.assertIn("references/data-stress.md", audit.partition("\n## ")[0])
        guides = ROOT / "references"
        for name in ("problem-index.md", "craft-polish.md"):
            with self.subTest(name=name):
                source = (guides / name).read_text(encoding="utf-8")
                links = re.findall(r"\]\(([^)#]+)", source)
                self.assertIn("data-stress.md", links)
                self.assertTrue((guides / "data-stress.md").is_file())

    def test_queue_replays_share_only_the_offline_project(self):
        cases = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        keyed = {case["expected_output"].split()[0]: case for case in cases}
        inputs = ["tests/fixtures/task-aware/queue/index.html", "tests/fixtures/task-aware/queue/samples.js"]
        for scenario in ("record-identity", "request-recovery"):
            with self.subTest(scenario=scenario):
                key = f"[#224:{scenario}]"
                self.assertIn(key, keyed.keys())
                self.assertCountEqual(keyed[key]["files"], inputs)
                for relative in inputs:
                    self.assertTrue((ROOT / relative).is_file(), relative)
