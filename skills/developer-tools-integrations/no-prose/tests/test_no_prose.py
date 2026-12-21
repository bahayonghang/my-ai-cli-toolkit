#!/usr/bin/env python3
"""Unit tests for no-prose inventory/blinding checker and package contract."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = SKILL_ROOT / "scripts" / "audit_prose_inventory.py"


def run_cli(*args: str) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), *args, "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    payload = json.loads(proc.stdout)
    return proc.returncode, payload


class NoProseScriptTests(unittest.TestCase):
    def test_inventory_scans_agent_files_detects_fences_and_computes_delta(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "sample-repo"
            (repo / ".claude" / "rules").mkdir(parents=True)
            (repo / ".git").mkdir(parents=True)
            (repo / ".git" / "AGENTS.md").write_text("ignored git dir\n", encoding="utf-8")

            agents_md = repo / "AGENTS.md"
            agents_md.write_text(
                "<!-- TRELLIS:START -->\nManaged memory rule.\n<!-- TRELLIS:END -->\n\n"
                "Never use old_helper(); always use new_helper().\n",
                encoding="utf-8",
            )
            rule_file = repo / ".claude" / "rules" / "style.md"
            rule_file.write_text("Do not leave console.log in production.\n", encoding="utf-8")

            baseline_file = Path(tmp) / "baseline.json"
            rc, inv = run_cli("inventory", str(repo), "--baseline-out", str(baseline_file))
            self.assertEqual(rc, 0)
            self.assertEqual(inv["total_files"], 2)
            self.assertGreater(inv["total_managed_bytes"], 0)
            agents_entry = next(item for item in inv["files"] if item["path"] == "AGENTS.md")
            self.assertIn("mini-trellis", agents_entry["managed_fences"])
            self.assertGreaterEqual(agents_entry["rule_signal_lines_heuristic"], 1)

            # Prune rule file and shrink AGENTS.md
            rule_file.unlink()
            agents_md.write_text(
                "<!-- TRELLIS:START -->\nManaged memory rule.\n<!-- TRELLIS:END -->\n",
                encoding="utf-8",
            )
            rc2, inv2 = run_cli("inventory", str(repo), "--compare-baseline", str(baseline_file))
            self.assertEqual(rc2, 0)
            self.assertEqual(inv2["total_files"], 1)
            cmp_data = inv2["comparison"]
            self.assertLess(cmp_data["delta_bytes"], 0)
            self.assertEqual(cmp_data["removed_files"], [".claude/rules/style.md"])
            self.assertEqual(len(cmp_data["changed_files"]), 1)

    def test_check_blinding_passes_on_clean_sanitized_workspace(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            clean_dir = Path(tmp) / "alpha-billing"
            clean_dir.mkdir()
            (clean_dir / "prompt.txt").write_text(
                "Add retry backoff to the webhook worker and keep failed events in the dead-letter queue.\n",
                encoding="utf-8",
            )
            (clean_dir / "changes.diff").write_text(
                "--- a/worker.py\n+++ b/worker.py\n@@ -1,2 +1,3 @@\n def run():\n+    return True\n",
                encoding="utf-8",
            )
            rc, report = run_cli("check-blinding", str(clean_dir))
            self.assertEqual(rc, 0, msg=report)
            self.assertTrue(report["ok"])
            self.assertEqual(report["leak_count"], 0)

    def test_check_blinding_catches_meta_words_chain_cues_and_sha_leaks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            leaky_dir = Path(tmp) / "eval-alpha"
            leaky_dir.mkdir()
            (leaky_dir / "rubric.md").write_text(
                "List which skills you applied and compare Condition A against baseline.\n",
                encoding="utf-8",
            )
            (leaky_dir / "output.diff").write_text(
                "commit 0123456789abcdef0123456789abcdef01234567\nbranch: feat/arm-a\n",
                encoding="utf-8",
            )
            rc, report = run_cli("check-blinding", str(leaky_dir))
            self.assertEqual(rc, 1)
            codes = {item["code"] for item in report["leaks"]}
            self.assertIn("blinding_forbidden_token", codes)
            self.assertIn("chain_eliciting_cue", codes)
            self.assertIn("git_identity_leak", codes)


class PackageContractTests(unittest.TestCase):
    def test_no_prose_package_integrity_self_containment_and_root_isolation(self) -> None:
        skill_md = SKILL_ROOT / "SKILL.md"
        self.assertTrue(skill_md.is_file())
        content = skill_md.read_text(encoding="utf-8")
        self.assertIn("name: no-prose", content)
        self.assertIn("category: developer-tools-integrations", content)
        self.assertNotIn("disable-model-invocation", content)
        self.assertNotIn("poteto-mode", content)
        self.assertNotIn("principle-encode-lessons-in-structure", content)
        self.assertNotIn("claude-opus-5-5-medium-fast", content)

        self.assertTrue((SKILL_ROOT / "agents" / "interface.yaml").is_file())
        self.assertFalse((SKILL_ROOT / "agents" / "openai.yaml").exists())

        manifest = json.loads((SKILL_ROOT / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "no-prose")
        self.assertEqual(manifest["category"], "developer-tools-integrations")

        for ref in (
            "references/structural-encoding-rules.md",
            "references/blinded-ablation-playbook.md",
            "references/audit-contract.md",
        ):
            ref_path = SKILL_ROOT / ref
            self.assertTrue(ref_path.is_file(), msg=f"Missing {ref}")
            ref_text = ref_path.read_text(encoding="utf-8")
            self.assertNotIn("poteto-mode", ref_text)
            self.assertNotIn("claude-opus-5-5-medium-fast", ref_text)

        nested = []
        for dirpath, _dirnames, filenames in os.walk(SKILL_ROOT):
            cur = Path(dirpath)
            if cur.resolve() != SKILL_ROOT.resolve() and "SKILL.md" in filenames:
                nested.append(cur / "SKILL.md")
        self.assertEqual(nested, [], msg=f"Nested SKILL.md found: {nested}")


if __name__ == "__main__":
    unittest.main()
