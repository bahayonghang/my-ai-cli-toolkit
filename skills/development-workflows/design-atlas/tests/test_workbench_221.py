"""Workbench inputs and public composition path for ticket #221."""

import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class WorkbenchTests(unittest.TestCase):
    def test_composition_reaches_the_workbench_decision(self):
        guide = read("references/implementation.md").partition("## 4. Compose pages\n")[2]
        self.assertIn("(information-hierarchy.md#workbench-decisions)", guide.split("\n## ")[0])
        self.assertIn("\n## Workbench decisions\n", read("references/information-hierarchy.md"))

    def test_web_detail_path_covers_return_after_removal(self):
        web = read("references/implementation.md").split("### Web tasks", 1)[1].split("### Motion", 1)[0]
        self.assertIn("(information-hierarchy.md#workbench-decisions)", web)
        self.assertIn("selected ID", web)
        self.assertIn("visible IDs", web)
        self.assertIn("filtered order", web)
        self.assertIn("#task-checks", web)

    def case(self, name):
        cases = json.loads(read("evals/evals.json"))["evals"]
        matches = [c for c in cases if c["expected_output"].startswith(f"[#221:{name}] ")]
        self.assertEqual(len(matches), 1, name)
        return matches[0]

    def test_two_decisions_start_with_the_same_unselected_press_inventory(self):
        comparison, trace = self.case("compare"), self.case("trace")
        self.assertEqual(comparison["files"], trace["files"])
        contract, source = comparison["files"]
        fixture = "tests/fixtures/task-aware/presses"
        self.assertEqual(contract, f"{fixture}/input/DESIGN.md")
        self.assertEqual(source, f"{fixture}/input/presses.js")
        self.assertIn("Demo", read(contract))
        self.assertTrue(read(f"{fixture}/example/DESIGN.md").startswith(read(contract)))
        rows = json.loads(read(source).split("const presses = ", 1)[1].rstrip(";\n"))
        by_id = {r["id"]: r for r in rows}
        self.assertEqual([r["id"] for r in rows], [f"P-{i:02d}" for i in range(1, 25)])
        for key, width, speed in (("P-03", 420, 70), ("P-04", 520, 60)):
            row = by_id[key]
            self.assertEqual((row["hall"], row["widthMm"], row["sheetsPerMin"]), ("West", width, speed))
        self.assertEqual([r["id"] for r in rows if r["state"] != "Running"], ["P-17"])
        self.assertEqual((by_id["P-17"]["blocked"], by_id["P-17"]["log"]), (12, "Feed sensor F3 stopped"))
        west = [r["id"] for r in rows if r["hall"] == "West"]
        self.assertEqual(west[west.index("P-17") + 1], "P-19")
        for case in (comparison, trace):
            self.assertNotIn("P-17", case["prompt"])
            self.assertNotIn("F3", case["prompt"])

    def test_keep_uses_the_original_directory_without_a_replacement(self):
        control = self.case("keep")
        old = next(c for c in json.loads(read("evals/evals.json"))["evals"] if c["id"] == 48)
        self.assertEqual(control["files"], old["files"])
        for item in control["files"]:
            self.assertTrue((ROOT / item).is_file())
