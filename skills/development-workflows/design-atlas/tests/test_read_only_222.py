"""Public routing, evidence handoff and CLI checks for read-only diagnosis."""
import csv
import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from _task_fixtures import ROOT, cases_for, snapshot, stage


class Diagnosis(unittest.TestCase):
    def scan(self, project, *args, code=0):
        before = snapshot(project)
        run = subprocess.run(["node", ROOT / "scripts/slop_check.mjs", *args, "--json"],
                             cwd=project, capture_output=True, encoding="utf-8")
        self.assertEqual(before, snapshot(project))
        self.assertEqual(run.returncode, code, run.stderr or run.stdout)
        if code == 2:
            self.assertEqual(run.stdout, "")
            return run.stderr
        result = json.loads(run.stdout)
        self.assertEqual(set(result), {"summary", "findings"})
        return result

    def test_both_routes_reach_evidence_limits_before_scanning(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        index = (ROOT / "references/problem-index.md").read_text(encoding="utf-8")
        guide = (ROOT / "references/anti-slop.md").read_text(encoding="utf-8")
        audit = entry.split("### Audit branch", 1)[1].split("## Verification", 1)[0]
        self.assertIn("anti-slop.md#read-only-diagnosis", index)
        self.assertIn("## Read-only diagnosis", guide)
        before_scan = audit.split("slop_check.mjs", 1)[0]
        self.assertIn("anti-slop.md#read-only-diagnosis", before_scan)
        self.assertRegex(before_scan, r"(?i)screenshot[^.]*no scan")

    def test_screenshot_answer_separates_visible_terms_from_unverified_behavior(self):
        guide = (ROOT / "references/anti-slop.md").read_text(encoding="utf-8")
        image = guide.split("**Screenshot only**", 1)[1].split("**Source**", 1)[0].lower()
        for check in ("keep", "scroll", "source", "focus", "outcome", "provenance"):
            with self.subTest(check=check):
                self.assertIn(check, image)
        self.assertIn("unverified", image)
        self.assertIn("next check", image)

    def test_identical_mechanical_results_do_not_settle_the_task(self):
        inputs = cases_for(222)
        self.assertEqual(inputs["photo"]["files"], [])
        for slug, page in (("lookup", "index.html"), ("workshop", "workshop.html")):
            with self.subTest(case=slug), tempfile.TemporaryDirectory() as tmp:
                project = Path(tmp)
                stage(project, inputs[slug])
                self.assertEqual(set(snapshot(project)), {
                    Path(page), Path("notebook.css"), Path("DESIGN.md")})
                (project / ".cache/empty").mkdir(parents=True)
                (project / "DESIGN.md.bak").write_bytes(b"earlier\r\n")
                scan = self.scan(project, page, "notebook.css", "--design", "DESIGN.md")
                self.assertEqual(scan["summary"]["files"], 2)
                self.assertEqual(scan["summary"]["design"], "DESIGN.md")
                self.assertEqual(scan["findings"], [])

    def test_no_contract_replay_starts_without_scaffolding(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            stage(project, cases_for(222)["no-contract"])
            self.assertEqual(set(snapshot(project)), {Path("workshop.html"), Path("notebook.css")})

    def test_unscannable_input_is_distinct_from_an_invalid_invocation(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "notes.txt").write_text("Bench notes", encoding="utf-8")
            self.assertIn("mechanical gates did not run", self.scan(project, ".", code=2))
            self.assertIn("--scope must be", self.scan(project, ".", "--scope", "sheet", code=2))
        audit = (ROOT / "references/anti-slop.md").read_text(encoding="utf-8")
        self.assertTrue("empty stdout" in audit, "Explain when JSON is unavailable")
        self.assertTrue("summary.design" in audit, "Check which contract supplied waivers")

    def test_generic_page_diagnosis_checks_the_underlying_records(self):
        guide = (ROOT / "references/anti-slop.md").read_text(encoding="utf-8")
        section = guide.split("## Read-only diagnosis", 1)[1].split("## 1. Tiers", 1)[0]
        facts, structure = section.split("**Structure.**", 1)
        self.assertRegex(facts, r"(?i)recompute.*period")
        self.assertRegex(facts, r"(?i)report.*gate.*grade")
        self.assertRegex(structure, r"(?i)separating.*action")
        self.assertRegex(structure, r"(?i)visible.*narrow")

    def test_open_findings_reach_the_user_when_claims_conflict(self):
        index = (ROOT / "references/problem-index.md").read_text(encoding="utf-8")
        self.assertIn("(anti-slop.md#conflicting-claims)", index)
        guide = (ROOT / "references/anti-slop.md").read_text(encoding="utf-8")
        result = guide.split("### Conflicting claims", 1)[1].split("## 1. Tiers", 1)[0]
        self.assertIn("FAIL", result)
        self.assertIn("REFLEX", result)
        self.assertIn("Retest", result)
        self.assertIn("Keep", result)

    def test_same_page_has_declared_and_open_gradient_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            stage(project, cases_for(222)["paper"])
            with (project / "orders.csv").open(encoding="utf-8", newline="") as data:
                rows = list(csv.DictReader(data))
            self.assertEqual([row["week"] for row in rows], ["Jun 01", "Jun 08", "Jun 15", "Jun 22"])
            for period, expected in [(rows[:2], [11, 14]), (rows[2:], [12, 14])]:
                self.assertEqual([sum(int(r[key]) for r in period) for key in ("ready", "total")], expected)
            scan = self.scan(project, "paper.html", "--design", "DESIGN.md", code=1)
            hits = [row for row in scan["findings"] if row["gate"] == "2a"]
            self.assertCountEqual([row["grade"] for row in hits], ["FAIL", "WAIVED"])
            self.assertEqual(len({row["line"] for row in hits}), 2)
            self.assertIn(("74", "REFLEX"), [(f["gate"], f["grade"]) for f in scan["findings"]])
            self.assertEqual(scan["summary"]["files"], 1)

    def test_read_only_guide_orders_diagnosis_separately_from_repairs(self):
        guide = (ROOT / "references/anti-slop.md").read_text(encoding="utf-8")
        section = guide.split("## Read-only diagnosis", 1)[1].split("## 1. Tiers", 1)[0]
        self.assertLess(section.index("Facts and task"), section.index("Structure"))
        self.assertLess(section.index("Structure"), section.index("Presentation"))
        self.assertRegex(section, r"Floor.*task blockers.*House.*Reflex.*Finish")
