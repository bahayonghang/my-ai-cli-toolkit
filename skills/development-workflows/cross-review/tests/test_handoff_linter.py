#!/usr/bin/env python3
"""Unit tests for skills/development-workflows/cross-review handoff prompt linter and budget."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = SKILL_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import lint_review_handoff as linter  # noqa: E402


class ReviewHandoffLinterTests(unittest.TestCase):
    def _extract_template(self, lang_heading: str) -> str:
        text = (SKILL_DIR / "references" / "handoff-prompt.md").read_text(encoding="utf-8")
        pattern = rf"## {re.escape(lang_heading)}\s+```text\n(.*?)\n```"
        match = re.search(pattern, text, re.DOTALL)
        self.assertIsNotNone(match, f"template section {lang_heading} not found")
        assert match is not None
        return match.group(1)

    def _fill(self, template: str, report_rel: str) -> str:
        html_rel = report_rel.removesuffix(".md") + ".html"
        replacements = {
            "{{repo_ref}}": "owner/demo-repo",
            "{{run_id}}": "20261206T030000Z-worktree-a1b2c3d4",
            "{{scope_summary}}": "worktree",
            "{{run_status}}": "complete",
            "{{reviewers}}": "internal (complete), codex (complete)",
            "{{report_rel}}": report_rel,
            "{{html_rel}}": html_rel,
            "{{fingerprint}}": "0123456789abcdef" * 4,
            "{{finding_counts}}": "P0 0 / P1 2 / P2 1",
        }
        filled = template
        for key, value in replacements.items():
            filled = filled.replace(key, value)
        return filled

    def test_filled_zh_and_en_templates_pass_with_zero_errors_and_warnings(self) -> None:
        report = "reports/cross-review/20261206T030000Z-worktree-a1b2c3d4.md"
        for heading in ("Chinese", "English"):
            with self.subTest(heading=heading):
                prompt = self._fill(self._extract_template(heading), report)
                result = linter.lint_handoff(prompt, report_rel=report)
                self.assertTrue(result["ok"], result)
                self.assertEqual(result["warnings"], [], result)

    def test_final_response_accepts_valid_reply_and_rejects_bad_fences(self) -> None:
        report = "reports/cross-review/20261206T030000Z-worktree-a1b2c3d4.md"
        prompt = self._fill(self._extract_template("Chinese"), report)
        block = f"```text\n{prompt}\n```"
        summary = f"审查完成。\n\nMarkdown：{report}\n\n"

        ok_res = linter.lint_final_response(f"{summary}{block}\n \t\n", report_rel=report)
        self.assertTrue(ok_res["ok"], ok_res)

        for name, draft_end, expected_error in (
            ("plain paragraphs", prompt, "missing_handoff_block"),
            ("multiple blocks", f"{block}\n\n{block}", "multiple_handoff_blocks"),
            ("unclosed fence", f"```text\n{prompt}", "unclosed_handoff_block"),
            ("trailing prose", f"{block}\n\n补充一句。", "trailing_content_after_handoff"),
            ("report only in summary", block.replace(report, "该报告"), "missing_report_pointer"),
        ):
            with self.subTest(name=name):
                res = linter.lint_final_response(summary + draft_end, report_rel=report)
                self.assertFalse(res["ok"])
                self.assertIn(expected_error, {item["code"] for item in res["errors"]})

    def test_linter_catches_missing_verification_gate_and_rejection_guardrails(self) -> None:
        report = "reports/cross-review/20261206T030000Z-worktree-a1b2c3d4.md"
        for heading, markers in (
            (
                "Chinese",
                (
                    "审查结果独立分析与验证",
                    "仅通过项允许修改",
                    "只有经上述分析与验证判定为「核验通过」",
                    "核验不通过・驳回",
                    "严禁修改对应代码",
                    "驳回",
                ),
            ),
            (
                "English",
                (
                    "Review-the-Review Gate",
                    "Verify Before Any Edit",
                    "ONLY findings judged Confirmed",
                    "only verified-pass findings",
                    "Rejected (false positive",
                    "HARD STOP on modifying code",
                    "Rejected, Stale, and Unverified findings must not modify code",
                ),
            ),
        ):
            with self.subTest(heading=heading):
                prompt = self._fill(self._extract_template(heading), report)
                stripped = "\n".join(
                    line
                    for line in prompt.splitlines()
                    if not any(marker.lower() in line.lower() for marker in markers)
                )
                result = linter.lint_handoff(stripped, report_rel=report)
                self.assertFalse(result["ok"])
                codes = {item["code"] for item in result["errors"]}
                self.assertIn("missing_finding_verification_gate", codes)
                self.assertIn("missing_false_positive_rejection", codes)

    def test_linter_catches_placeholders_backrefs_and_personal_path_leaks(self) -> None:
        raw_zh = self._extract_template("Chinese")
        res_raw = linter.lint_handoff(raw_zh)
        self.assertFalse(res_raw["ok"])
        self.assertIn("unresolved_placeholder", {e["code"] for e in res_raw["errors"]})

        report = "reports/cross-review/20261206T030000Z-worktree-a1b2c3d4.md"
        bad = self._fill(raw_zh, report) + "\n见上一条消息，路径 C:\\Users\\alice\\repo。\n"
        res_bad = linter.lint_handoff(bad, report_rel=report)
        codes = {e["code"] for e in res_bad["errors"]}
        self.assertIn("chat_backreference", codes)
        self.assertIn("personal_path_leak", codes)

    def test_cli_final_response_json_mode(self) -> None:
        report = "reports/cross-review/20261206T030000Z-worktree-a1b2c3d4.md"
        prompt = self._fill(self._extract_template("English"), report)
        reply = f"Review finished. Report: {report}\n\n```text\n{prompt}\n```\n"
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS_DIR / "lint_review_handoff.py"),
                "--final-response",
                "--report-rel",
                report,
                "--json",
            ],
            input=reply,
            capture_output=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["ok"])

    def test_skill_links_and_production_byte_budget(self) -> None:
        skill_md = SKILL_DIR / "SKILL.md"
        raw = skill_md.read_bytes()
        self.assertLess(len(raw), 14_000, f"SKILL.md exceeded 14000 bytes: {len(raw)}")
        text = raw.decode("utf-8")
        for rel in re.findall(r"\]\(([^)]+\.(?:md|py|json)(?:#[^)]+)?)\)", text):
            if rel.startswith(("http://", "https://", "#")):
                continue
            target = rel.split("#", 1)[0]
            self.assertTrue((SKILL_DIR / target).is_file(), f"missing linked file: {target}")


if __name__ == "__main__":
    unittest.main()
