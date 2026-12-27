"""Offline navigation and evaluation contracts. Interactive replay is opt-in."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class LocalEffectsTests(unittest.TestCase):
    def test_visual_questions_reach_both_local_effects_and_the_material_owner(self):
        refs = ROOT / "references"
        index = (refs / "problem-index.md").read_text(encoding="utf-8")
        visual = index.split("\n## Visual effects\n", 1)[1].split("\n## ", 1)[0]
        self.assertIn("](desktop-materials.md#material-decision)", visual)
        self.assertIn("](craft-polish.md#local-visual-effects)", visual)
        craft = (refs / "craft-polish.md").read_text(encoding="utf-8")
        guide = craft.split("\n### Local visual effects\n", 1)[1].split("\n### ", 1)[0]
        for owner in ("desktop-materials.md#material-decision", "information-hierarchy.md",
                      "motion-libraries.md", "anti-slop.md"):
            with self.subTest(owner=owner):
                self.assertIn(f"]({owner})", guide)

    def test_all_seven_case_numbers_resolve_to_their_local_advice(self):
        craft = (ROOT / "references/craft-polish.md").read_text(encoding="utf-8")
        guide = craft.split("\n### Local visual effects\n", 1)[1].split("\n### ", 1)[0]
        for number in ("003", "004", "006", "013", "018", "021", "034"):
            with self.subTest(case=number):
                self.assertRegex(guide, rf"\b{number}\b")

    def test_read_only_comparison_has_a_replay_and_an_out_of_scope_control(self):
        manifest = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))
        cases = {entry["expected_output"].split()[0]: entry for entry in manifest["evals"]}
        comparison = cases["[#201:edge-light]"]
        self.assertRegex(comparison["prompt"], "[一-龥]")
        self.assertEqual(len(comparison["files"]), 1)
        fixture = ROOT / comparison["files"][0]
        self.assertEqual(fixture.suffix, ".html")
        self.assertTrue(fixture.is_file())
        self.assertTrue(fixture.with_name("replay.py").is_file())
        self.assertNotRegex(cases["[#201:keep-rows]"]["prompt"], "[一-龥]")
        self.assertEqual(cases["[#201:shaders-only]"]["files"], [])
