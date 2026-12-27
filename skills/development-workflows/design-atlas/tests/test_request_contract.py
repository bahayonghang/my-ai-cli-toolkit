"""Offline checks for the public async paths. Browser replay runs separately."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RequestContractTests(unittest.TestCase):
    def test_components_reaches_list_stream_and_image_recovery(self):
        index = (ROOT / "references/problem-index.md").read_text(encoding="utf-8")
        section = index.split("\n## Components\n")[1].split("\n## ")[0]
        anchors = set(re.findall(r"\]\(craft-polish\.md#([a-z-]+)\)", section))
        for topic in ("list-waiting-and-empty-states", "conversation-and-approval", "generated-images"):
            self.assertIn(topic, anchors)

    def test_eval_manifest_includes_diagnosis_recovery_and_controls(self):
        manifest = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))
        scenarios = {
            match[1]: case for case in manifest["evals"]
            if (match := re.match(r"\[#197:([a-z-]+)\] ", case["expected_output"]))
        }
        for name in ("list-recovery", "late-reply", "decode-failure", "instant-result", "backend-only"):
            self.assertIn(name, scenarios)
        self.assertEqual(scenarios["backend-only"]["files"], [])

    def test_six_sources_point_to_their_guides_and_an_offline_replay(self):
        report = ROOT / "reports/197.md"
        evidence = report.read_text(encoding="utf-8")
        sources = re.findall(r"https://vibedesign\.tips/zh/(\d{3})-", evidence)
        self.assertCountEqual(sources, ["012", "017", "022", "024", "030", "031"])
        for name in ("index.html", "replay.py"):
            target = f"../tests/fixtures/request-lifecycle/{name}"
            self.assertIn(f"]({target})", evidence)
            self.assertTrue((report.parent / target).is_file())
