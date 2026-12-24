#!/usr/bin/env python3
"""Release 0.20.0 contract tests for design-atlas typography system, DA14, evals 1..126, ADR-0012, Trellis specs, and clean-room rules."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

from _contract_helpers import (  # noqa: E402
    BASELINE_0190_ALL_CATALOG_SHA256,
    BASELINE_0190_ENTRIES_SHA256,
    BASELINE_0190_FP_SHA256,
    BASELINE_0190_INDEX_SHA256,
    BASELINE_0190_OVERLAYS_SHA256,
    LOCKED_0120_DESC_TOKENS,
    LOCKED_0130_DESC_TOKENS,
    LOCKED_0140_DESC_TOKENS,
    LOCKED_0160_DESC_TOKENS,
    LOCKED_0170_DESC_TOKENS,
    REPO_ROOT,
    SKILL_ROOT,
    assert_adr_0012_and_glossary,
    assert_clean_room_and_anti_doxxing,
    assert_files_utf8_lf_no_trailing_whitespace,
    manifest_sha256,
    section_body,
    skill_version,
    subsection_body,
)

CATALOG = SKILL_ROOT / "assets" / "catalog"
EVALS_PATH = SKILL_ROOT / "evals" / "evals.json"
BACKEND_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "backend" / "skill-helper-command-contracts.md"
AUTHORING_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "guides" / "skill-authoring-conventions.md"

# Exact canonical JSON SHA-256 digest of 0.19.0 baseline evals IDs 1..118.
BASELINE_EVALS_1_118_SHA256 = "4bbc9fbf4d53334698f6ee97fbbfdd0619becad06e52f4747f59bed08a88c98a"

NEW_0180_DESC_TOKENS = (
    "motion libraries",
    "micro-interactions",
    "动效组件库",
    "微交互",
)

NEW_0190_DESC_TOKENS = (
    "206",
    "71 styles",
    "air-bloom",
    "柔雾渐变",
    "soft-mist gradients",
)

NEW_0200_DESC_TOKENS = (
    "typography",
    "modular scale",
    "字体排版",
    "模数比例",
    "混排防孤字",
)

TOUCHED_0200_FILES = (
    "SKILL.md",
    "README.md",
    "agents/interface.yaml",
    "evals/evals.json",
    "tests/test_release_0180_contract.py",
    "tests/test_release_0190_contract.py",
    "tests/test_release_0200_contract.py",
)


class Release0200EntrypointContractTests(unittest.TestCase):
    def test_skill_md_0200_frontmatter_budget_scope_and_workflow_wiring(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(skill_version(skill_md), (0, 20, 0))
        m = re.search(r'^description:\s*"([^"]+)"', skill_md, re.MULTILINE)
        self.assertIsNotNone(m, "SKILL.md description missing")
        assert m is not None
        desc = m.group(1)
        self.assertLessEqual(len(desc), 1024, f"description length {len(desc)} > 1024")
        self.assertNotRegex(desc, r"[<>]", "description must not contain angle brackets")

        for token in (
            *LOCKED_0120_DESC_TOKENS,
            *LOCKED_0130_DESC_TOKENS,
            *LOCKED_0140_DESC_TOKENS,
            *LOCKED_0160_DESC_TOKENS,
            *LOCKED_0170_DESC_TOKENS,
            *NEW_0180_DESC_TOKENS,
            *NEW_0190_DESC_TOKENS,
            *NEW_0200_DESC_TOKENS,
        ):
            with self.subTest(desc_token=token):
                self.assertIn(token, desc)

        scope = section_body(skill_md, "## Scope")
        for token in ("make-font", "kinetic-typography"):
            with self.subTest(scope_exclusion=token):
                self.assertIn(token, scope)

        workflow = section_body(skill_md, "## Workflow")
        for token in (
            "references/typography-system.md",
            "typography-fixed-line-height",
            "typography-scale-inversion",
            "typography-body-floor",
            "Modular Type Scale",
            "Orphan-Unit Binding",
            "DA14",
        ):
            with self.subTest(workflow_token=token):
                self.assertIn(token, workflow)

        restyle = subsection_body(workflow, "### Restyle branch")
        restyle_order = [
            restyle.index("references/spacing-gestalt.md"),
            restyle.index("references/information-hierarchy.md"),
            restyle.index("references/sidebar-architecture.md"),
            restyle.index("references/typography-system.md"),
            restyle.index("craft-polish.md"),
        ]
        self.assertEqual(
            restyle_order,
            sorted(restyle_order),
            "SKILL.md Restyle branch must order spacing -> information-hierarchy -> sidebar -> typography -> craft-polish",
        )

        audit = subsection_body(workflow, "### Audit branch: `audit <path>`")
        for token in ("DA13", "DA14"):
            with self.subTest(audit_token=token):
                self.assertIn(token, audit)

        refs = section_body(skill_md, "## References")
        self.assertTrue((SKILL_ROOT / "references" / "typography-system.md").is_file())
        self.assertIn("`references/typography-system.md`", refs)

    def test_readme_commands_0200_sections_da14_and_interface_yaml_synced(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")

        # Current ## 命令 section must report 206 visible / 207 total and 3 new typography validate WARNs.
        commands_sec = section_body(readme, "## 命令")
        self.assertNotIn("全部 205 条离线目录兼容", commands_sec)
        for token in (
            "206",
            "207",
            "style:riso",
            "typography-fixed-line-height",
            "typography-scale-inversion",
            "typography-body-floor",
            "<bdi>",
        ):
            with self.subTest(commands_token=token):
                self.assertIn(token, commands_sec)

        # Historical sections keep their historical counts untouched.
        self.assertIn("0.13.0 在保留 205 条离线目录", readme)

        # Active Anti-AI-slop and 限制 sections updated to DA1..DA14.
        anti_slop_sec = section_body(readme, "## Anti-AI-slop")
        self.assertIn("DA1`–`DA14", anti_slop_sec)
        self.assertNotIn("DA1`–`DA13", anti_slop_sec)

        limits_sec = section_body(readme, "## 限制")
        for token in ("DA1`–`DA14", "DA14", "missing evidence", "未验证"):
            with self.subTest(limits_token=token):
                self.assertIn(token, limits_sec)
        self.assertNotIn("DA1`–`DA13", limits_sec)

        for token in (
            "0.20.0",
            "references/typography-system.md",
            "Modular Type Scale",
            "Measured-vs-Preferred Typography",
            "Fluid Convergence Guard",
            "Orphan-Unit Binding",
            "<= 200 KB",
            "1 KB = 1024 B",
            "typography-fixed-line-height",
            "typography-scale-inversion",
            "typography-body-floor",
            "NORMAL (400)",
            "DA11",
            "DA14",
            "ADR-0012",
            "@ianneo_ai",
            "2136024654666207449",
            "@rch0618",
            "jakubkrehel/skills@better-typography",
            "wondelai/skills@web-typography",
            "mblode/agent-skills@typography-audit",
            "dembrandt/dembrandt-skills@modular-scale-typography",
            "arla6ka/design.how@make-font",
            "arla6ka/design.how@kinetic-typography",
            "iart-ai/kinetic-typography-skills",
            "rating evidence unavailable",
            "missing evidence",
            "未验证",
        ):
            with self.subTest(readme_token=token):
                self.assertIn(token, readme)

        interface_yaml = (SKILL_ROOT / "agents" / "interface.yaml").read_text(encoding="utf-8")
        keys = [
            line.strip().split(":", 1)[0]
            for line in interface_yaml.splitlines()
            if line.startswith("  ") and not line.startswith("    ") and ":" in line
        ]
        self.assertEqual(keys, ["display_name", "short_description", "default_prompt"])
        for stale in ("203", "204", "205"):
            self.assertNotIn(stale, interface_yaml)
        for token in (
            "206",
            "references/typography-system.md",
            "Modular Type Scale",
            "Orphan-Unit Binding",
            "typography-fixed-line-height",
            "typography-scale-inversion",
            "typography-body-floor",
            "DA14",
        ):
            with self.subTest(interface_token=token):
                self.assertIn(token, interface_yaml)


class Release0200CatalogEvalsAdrSpecsAndCleanRoomTests(unittest.TestCase):
    def test_catalog_206_visible_207_total_byte_invariant_against_0190_baseline(self) -> None:
        index = json.loads((CATALOG / "index.json").read_text(encoding="utf-8"))
        entries = index["entries"]
        self.assertEqual(len(entries), 207)
        visible = [e for e in entries if not e.get("superseded_by")]
        self.assertEqual(len(visible), 206)
        self.assertEqual([e["id"] for e in entries if e.get("superseded_by")], ["style:riso"])

        self.assertEqual(
            hashlib.sha256((CATALOG / "index.json").read_bytes()).hexdigest(),
            BASELINE_0190_INDEX_SHA256,
        )
        self.assertEqual(
            manifest_sha256([CATALOG / e["path"] for e in entries], CATALOG),
            BASELINE_0190_ENTRIES_SHA256,
        )
        self.assertEqual(
            manifest_sha256(list((CATALOG / "first-party").glob("*.md")), CATALOG),
            BASELINE_0190_FP_SHA256,
        )
        self.assertEqual(
            manifest_sha256(list((CATALOG / "overlays").glob("*.json")), CATALOG),
            BASELINE_0190_OVERLAYS_SHA256,
        )
        self.assertEqual(
            manifest_sha256([p for p in CATALOG.rglob("*") if p.is_file()], CATALOG),
            BASELINE_0190_ALL_CATALOG_SHA256,
        )

    def test_evals_preserve_1_to_118_canonical_digest_and_lock_119_to_126(self) -> None:
        manifest = json.loads(EVALS_PATH.read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")
        self.assertEqual(sorted(by_id), list(range(1, 127)))

        baseline_1_118 = [by_id[i] for i in range(1, 119)]
        canon = json.dumps(baseline_1_118, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        self.assertEqual(
            hashlib.sha256(canon).hexdigest(),
            BASELINE_EVALS_1_118_SHA256,
            "Baseline evals 1..118 must remain byte-identical in canonical content",
        )

        case_37 = by_id[37]
        self.assertEqual(
            case_37["prompt"],
            "这是一个 Tauri 应用，前端是 React 加 Tailwind。用轻盈毛玻璃重做设置页。",
        )

        expected_new = {
            119: ("Modular Type Scale", "<= 4", "H1", "Fluid Convergence Guard", "clamp(", "rem"),
            120: ("Measured-vs-Preferred Typography", "font-synthesis-", "18px", "16px", "200 KB", "1.2", "1.4"),
            121: ("蓝牙耳机 Pro X2 限时 299 元", "390", "320", "Orphan-Unit Binding", "word-break: keep-all", "Keep", "DA2"),
            122: ("19", "67", "54", "0.03em", "DECLARED['67']", "en-dash"),
            123: ("DirectWrite", "400", "600", "500", "DA11", "FontFallbacks", "source", "未验证"),
            124: ("typography-fixed-line-height", "typography-scale-inversion", "typography-body-floor", "1rem = 16px", "clamp(", "bdi", "207", "signals", "notes"),
            125: ("DA14", "Reflex", "33", "DA11", "400", "48", "55a", "review-prompt.md", "Unverified"),
            126: ("make-font", "kinetic-typography", "ADR-0012", "206", "207", "missing evidence"),
        }
        for eval_id, tokens in expected_new.items():
            case = by_id[eval_id]
            with self.subTest(eval_id=eval_id):
                self.assertTrue(case["prompt"].strip())
                self.assertTrue(case["expected_output"].strip())
                self.assertIsInstance(case["files"], list)
                self.assertGreaterEqual(len(case["assertions"]), 4)
            dumped = json.dumps(case, ensure_ascii=False)
            for token in tokens:
                with self.subTest(eval_id=eval_id, token=token):
                    self.assertIn(token, dumped)

    def test_adr_0012_glossary_trellis_specs_hygiene_and_clean_room(self) -> None:
        assert_adr_0012_and_glossary(self)

        backend_spec = BACKEND_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "0.20.0",
            "ADR-0012",
            "typography-fixed-line-height",
            "typography-scale-inversion",
            "typography-body-floor",
            "bdi",
            "TYPOGRAPHY_SYSTEM_SPEC",
            "DA14",
            "da14-waiver",
            "test_typography_system_contract.py",
            "test_typography_cross_stack_contract.py",
            "test_da14_contract.py",
            "test_release_0200_contract.py",
        ):
            with self.subTest(backend_token=token):
                self.assertIn(token, backend_spec)

        authoring_spec = AUTHORING_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "0.20.0",
            "ADR-0012",
            "references/typography-system.md",
            "DA14",
            "da14-waiver",
            "test_release_0180_contract.py",
            "test_release_0190_contract.py",
            "test_release_0200_contract.py",
            "missing evidence",
        ):
            with self.subTest(authoring_token=token):
                self.assertIn(token, authoring_spec)

        assert_files_utf8_lf_no_trailing_whitespace(self, TOUCHED_0200_FILES)
        assert_clean_room_and_anti_doxxing(self)


if __name__ == "__main__":
    unittest.main()
