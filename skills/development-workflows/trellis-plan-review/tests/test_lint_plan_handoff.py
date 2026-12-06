#!/usr/bin/env python3
"""Unit tests for skills/development-workflows/trellis-plan-review handoff linter."""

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

import lint_plan_handoff as linter  # noqa: E402


class PlanHandoffLinterTests(unittest.TestCase):
    def _extract_template(self, lang_heading: str) -> str:
        text = (SKILL_DIR / "references" / "handoff-prompt.md").read_text(encoding="utf-8")
        pattern = rf"## {re.escape(lang_heading)}\s+```text\n(.*?)\n```"
        match = re.search(pattern, text, re.DOTALL)
        self.assertIsNotNone(match, f"template section {lang_heading} not found")
        assert match is not None
        return match.group(1)

    def _fill(self, template: str, report_rel: str) -> str:
        replacements = {
            "{{repo_root}}": "/workspace/demo-repo",
            "{{root_task_name}}": "08-26-root-task",
            "{{root_task_dir}}": "/workspace/demo-repo/.trellis/tasks/08-26-root-task",
            "{{root_task_rel}}": ".trellis/tasks/08-26-root-task",
            "{{review_scope}}": "task-tree",
            "{{task_count}}": "2",
            "{{task_members}}": "  - 08-26-root-task (.trellis/tasks/08-26-root-task)\n  - 08-26-child (.trellis/tasks/08-26-child)",
            "{{task_statuses}}": "  - 08-26-root-task: planning\n  - 08-26-child: planning",
            "{{report_path}}": f"/workspace/demo-repo/{report_rel}",
            "{{report_rel}}": report_rel,
            "{{verdict}}": "需返回规划" if "定位" in template else "Return to planning",
            "{{counts}}": "阻断 1 / 应修 2 / 提示 1" if "定位" in template else "blocking 1 / should-fix 2 / notes 1",
        }
        filled = template
        for key, value in replacements.items():
            filled = filled.replace(key, value)
        return filled

    def test_filled_zh_and_en_templates_pass_with_zero_errors_and_warnings(self) -> None:
        report = ".trellis/reviews/08-26-root-task.md"
        for heading in ("Chinese", "English"):
            with self.subTest(heading=heading):
                prompt = self._fill(self._extract_template(heading), report)
                result = linter.lint_handoff(prompt, report_rel=report)
                self.assertTrue(result["ok"], result)
                self.assertEqual(result["warnings"], [], result)

    def test_final_response_allows_trailing_gitignore_note_and_rejects_bad_fences(self) -> None:
        report = ".trellis/reviews/08-26-root-task.md"
        prompt = self._fill(self._extract_template("Chinese"), report)
        block = f"```text\n{prompt}\n```"
        summary = f"需返回规划 — 阻断 1 / 应修 2 / 提示 1\n\n报告：{report}\n\n"
        trailing_note = "\n\n注意：`.trellis/reviews/08-26-root-task.md` 尚未被忽略或追踪，由项目自行决定是否加入 `.gitignore`。\n"

        ok_reply = linter.lint_final_response(summary + block + trailing_note, report_rel=report)
        self.assertTrue(ok_reply["ok"], ok_reply)

        for name, draft, expected_error in (
            ("missing fence", summary + prompt, "missing_handoff_block"),
            ("multiple blocks", summary + block + "\n\n" + block, "multiple_handoff_blocks"),
            ("unclosed fence", summary + f"```text\n{prompt}", "unclosed_handoff_block"),
        ):
            with self.subTest(name=name):
                res = linter.lint_final_response(draft, report_rel=report)
                self.assertFalse(res["ok"])
                self.assertIn(expected_error, {item["code"] for item in res["errors"]})

    def test_linter_catches_missing_verification_gate_and_rejection_guardrails(self) -> None:
        report = ".trellis/reviews/08-26-root-task.md"
        for heading, markers in (
            (
                "Chinese",
                (
                    "审查结果独立分析与验证",
                    "仅通过项允许修改",
                    "只有经上述分析与验证判定为「核验通过」",
                    "仅对核验通过",
                    "核验不通过・驳回",
                    "严禁修改对应规划产物",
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
                    "HARD STOP on editing planning artifacts",
                    "Rejected, Stale, and Unverified findings must not modify planning artifacts",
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

    def test_linter_catches_placeholders_backrefs_and_missing_boundaries(self) -> None:
        raw_zh = self._extract_template("Chinese")
        res_raw = linter.lint_handoff(raw_zh)
        self.assertFalse(res_raw["ok"])
        self.assertIn("unresolved_placeholder", {e["code"] for e in res_raw["errors"]})

        minimal = "见上一条消息，请直接修改。"
        res_min = linter.lint_handoff(minimal, report_rel=".trellis/reviews/08-26-root-task.md")
        codes = {e["code"] for e in res_min["errors"]}
        for required in (
            "chat_backreference",
            "missing_report_pointer",
            "missing_read_report_order",
            "missing_finding_verification_gate",
            "missing_false_positive_rejection",
            "missing_confirmation_gate",
            "missing_no_code_boundary",
            "missing_no_start_boundary",
        ):
            self.assertIn(required, codes)

    def test_cli_json_mode(self) -> None:
        report = ".trellis/reviews/08-26-root-task.md"
        prompt = self._fill(self._extract_template("English"), report)
        reply = f"Return to planning\n\nReport: {report}\n\n```text\n{prompt}\n```\n"
        proc = subprocess.run(
            [
                sys.executable,
                str(SCRIPTS_DIR / "lint_plan_handoff.py"),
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


if __name__ == "__main__":
    unittest.main()
