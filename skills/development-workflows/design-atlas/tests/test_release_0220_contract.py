"""Public routing, release metadata and behavioural evals for design-atlas 0.22.0."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

from _contract_helpers import SKILL_ROOT, skill_version  # noqa: E402


class Release0220Tests(unittest.TestCase):
    def test_seed_and_report_only_requests_are_discoverable(self):
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(skill_version(skill), (0, 22, 0))
        desc = re.search(r'^description: "([^"<>]+)"$', skill, re.MULTILINE)
        self.assertIsNotNone(desc)
        self.assertLessEqual(len(desc[1]), 1024)
        for phrase in ("brand color", "read-only color audit", "品牌配色", "只读配色体检"):
            self.assertIn(phrase, desc[1])

        for target in ("references/color-audit.md", "references/implementation.md",
                       "assets/palette-preview.html"):
            self.assertIn(f"`{target}`", skill)
            self.assertTrue((SKILL_ROOT / target).is_file(), target)

    def test_keep_historical_evals_and_append_bilingual_routes_and_edge_cases(self):
        manifest = json.loads((SKILL_ROOT / "evals/evals.json").read_text(encoding="utf-8"))
        cases = manifest["evals"]
        canonical = json.dumps(cases[:136], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        self.assertEqual(hashlib.sha256(canonical.encode()).hexdigest(),
                         "bcedcf2120b98e8154b504722ea88794cd2e90b952ab937fe57429444c8d689f")
        self.assertEqual([case["id"] for case in cases], list(range(1, len(cases) + 1)))
        self.assertGreaterEqual(len(cases), 166)
        for zh, en in zip(cases[136:160:2], cases[137:160:2]):
            with self.subTest(route=zh["id"]):
                self.assertRegex(zh["prompt"], "[一-龥]")
                self.assertNotRegex(en["prompt"], "[一-龥]")
                self.assertRegex(en["prompt"], "[A-Za-z]")
        for case in cases[136:166]:
            with self.subTest(case=case["id"]):
                self.assertTrue(case["expected_output"].strip())
                self.assertGreaterEqual(len(set(case["assertions"])), 4)

    def test_documented_checks_distinguish_a_dark_only_regression_from_css_drift(self):
        cli = [sys.executable, "-X", "utf8", str(SKILL_ROOT / "scripts/design_catalog.py")]
        with tempfile.TemporaryDirectory() as directory:
            def run(*args, code=0):
                result = subprocess.run([*cli, *args], cwd=directory, encoding="utf-8", capture_output=True)
                self.assertEqual(result.returncode, code, result.stderr or result.stdout)
                return result.stdout

            # Exercise both public examples from the project directory, without a shell.
            help_text = run("validate", "--help")
            examples = re.findall(r"^ +python design_catalog\.py (validate .+)$", help_text, re.MULTILINE)
            self.assertEqual(len(examples), 2, help_text)
            contract_only, combined = [example.split() for example in examples]
            project = Path(directory)
            design = project / "DESIGN.md"
            design.write_text('---\nname: Sample\ncolors:\n  ink: "#767676"\n  canvas: "#FFFFFF"\n'
                              '  ink-dark: "#797677"\n  canvas-dark: "#FFFFFF"\n---\n# Sample\n', encoding="utf-8")
            css = project / "tokens.css"
            css.write_text(":root { --color-ink: #767676; } .dark { --color-ink: #767676; }", encoding="utf-8")
            contract = json.loads(run(*contract_only))
            pairs = {row["mode"]: row for row in contract["color_roles"]["pairs"]}
            self.assertEqual(pairs["light"]["status"], "pass")
            self.assertEqual(pairs["dark"]["status"], "fail")
            self.assertAlmostEqual(pairs["dark"]["ratio"], 4.4961, places=4)
            self.assertNotIn("token-drift", {d["rule"] for d in contract["diagnostics"]})
            after = json.loads(run(*combined, code=1))
            self.assertEqual(after["color_roles"], contract["color_roles"])
            drift, = (d for d in after["errors"] if d["rule"] == "token-drift")
            self.assertEqual(drift["token"], "colors.ink-dark")

if __name__ == "__main__":
    unittest.main()
