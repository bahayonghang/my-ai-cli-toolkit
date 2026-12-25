#!/usr/bin/env python3
"""Release 0.16.0 contract tests for design-atlas entrypoint, evals, ADR-0006, Trellis specs, and clean-room rules."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parents[2]
EVALS_PATH = SKILL_ROOT / "evals" / "evals.json"
BACKEND_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "backend" / "skill-helper-command-contracts.md"
AUTHORING_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "guides" / "skill-authoring-conventions.md"
ADR_0006_PATH = REPO_ROOT / "docs" / "adr" / "0006-information-hierarchy-reference-and-judged-gates.md"
GLOSSARY_PATH = REPO_ROOT / "GLOSSARY.md"

LOCAL_USER_PATH = re.compile(r"(?:[A-Za-z]:[\\/]+Users[\\/]|/Users/|/home/)[A-Za-z0-9._-]+")
_FORBIDDEN_NAME = "Ar" + "gus"
FORBIDDEN_TOKENS = (
    f"ref/{_FORBIDDEN_NAME}",
    f"ref/repo/{_FORBIDDEN_NAME}",
    _FORBIDDEN_NAME,
    "set_content_" + "zoom",
    "paint_composition_" + "overlay",
    "hover_fills_" + "in_place",
    "request_isolated_" + "animation_frame",
    "report_a11y_" + "text",
)

LOCKED_0120_DESC_TOKENS = (
    "206",
    "71 styles",
    "纸墨",
    "Flexoki",
    "GPUI",
    "Scandinavian",
    "北欧",
    "轻盈毛玻璃",
    "BI",
    "DESIGN.md",
    "AI slop",
    "去 AI 模板味",
    "native-glass",
    "Mica",
    "Acrylic",
    "HyperGlass",
    "Tauri",
    "Swift/AppKit",
    "设置页",
)

LOCKED_0130_DESC_TOKENS = (
    "init/validate DESIGN.md",
    "校验 DESIGN.md",
    "脚手架",
    "漂移检查",
)

LOCKED_0140_DESC_TOKENS = (
    "4px Gestalt spacing",
    "4px 格式塔间距",
    "微调前先查间距",
)

NEW_0160_DESC_TOKENS = (
    "information hierarchy",
    "surface tiers",
    "focal budget",
    "信息层级",
    "KPI 卡",
    "工作台层次",
)


def skill_version(text: str) -> tuple[int, int, int]:
    m = re.search(r"^version:\s*(\d+)\.(\d+)\.(\d+)$", text, re.MULTILINE)
    assert m is not None, "SKILL.md frontmatter version missing"
    return tuple(int(part) for part in m.groups())  # type: ignore[return-value]


def section_body(text: str, heading: str) -> str:
    m = re.search(
        rf"^{re.escape(heading)}\n(?P<body>.*?)(?=^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    assert m is not None, f"Missing section {heading}"
    return m.group("body")


def subsection_body(text: str, heading: str) -> str:
    m = re.search(
        rf"^{re.escape(heading)}\n(?P<body>.*?)(?=^### |^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    assert m is not None, f"Missing subsection {heading}"
    return m.group("body")


class Release0160EntrypointContractTests(unittest.TestCase):
    def test_skill_md_0160_frontmatter_and_description_budget(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(skill_version(skill_md), (0, 16, 0))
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
            *NEW_0160_DESC_TOKENS,
        ):
            with self.subTest(token=token):
                self.assertIn(token, desc)

    def test_skill_md_workflow_restyle_audit_and_references_wired_for_0160(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")

        workflow = section_body(skill_md, "## Workflow")
        for token in (
            "references/information-hierarchy.md",
            "Surface Tier",
            "Focal Budget",
            "Metric Context",
            "Explanation Chain",
            "DA10",
            "DA11",
        ):
            with self.subTest(workflow_token=token):
                self.assertIn(token, workflow)

        restyle = subsection_body(workflow, "### Restyle branch")
        for token in (
            "references/information-hierarchy.md",
            "Spacing-First Triage",
            "Focal Budget",
            "Metric Context",
            "Surface Tier",
        ):
            with self.subTest(restyle_token=token):
                self.assertIn(token, restyle)

        audit = subsection_body(workflow, "### Audit branch: `audit <path>`")
        for token in ("DA10", "DA11"):
            with self.subTest(audit_token=token):
                self.assertIn(token, audit)

        refs = section_body(skill_md, "## References")
        self.assertTrue((SKILL_ROOT / "references" / "information-hierarchy.md").is_file())
        self.assertIn("`references/information-hierarchy.md`", refs)

    def test_readme_and_interface_yaml_synced_to_0160(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        for token in (
            "0.16.0",
            "references/information-hierarchy.md",
            "Surface Tier",
            "Focal Budget",
            "Metric Context",
            "Explanation Chain",
            "DA10",
            "DA11",
            "ADR-0006",
            "随心系",
            "优设AIGC",
            "Never Copy",
            "wshobson/agents@kpi-dashboard-design",
            "wondelai/skills@refactoring-ui",
            "owl-listener/designer-skills@visual-hierarchy",
            "pbakaus/impeccable@arrange",
            "missing evidence",
        ):
            with self.subTest(readme_token=token):
                self.assertIn(token, readme)
        self.assertRegex(
            readme,
            r"DA1`–`DA(?:1[1-9]|[2-9]\d)",
            "README must preserve judged DA range >= DA11",
        )

        limits = section_body(readme, "## 限制")
        self.assertIn("missing evidence", limits)
        self.assertRegex(
            limits,
            r"DA1`–`DA(?:1[1-9]|[2-9]\d)",
            "README ## 限制 must preserve judged DA range >= DA11",
        )

        interface_yaml = (SKILL_ROOT / "agents" / "interface.yaml").read_text(encoding="utf-8")
        keys = [
            line.strip().split(":", 1)[0]
            for line in interface_yaml.splitlines()
            if line.startswith("  ") and not line.startswith("    ") and ":" in line
        ]
        self.assertEqual(keys, ["display_name", "short_description", "default_prompt"])
        for stale in ("203", "204"):
            self.assertNotIn(stale, interface_yaml)
        for token in (
            "206",
            "references/information-hierarchy.md",
            "Surface Tier",
            "Focal Budget",
            "Metric Context",
            "DA10",
            "DA11",
        ):
            with self.subTest(interface_token=token):
                self.assertIn(token, interface_yaml)


class Release0160EvalsAdrSpecsAndCleanRoomTests(unittest.TestCase):
    def test_evals_preserve_1_to_88_and_lock_89_to_96(self) -> None:
        manifest = json.loads(EVALS_PATH.read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")
        self.assertTrue(
            set(range(1, 97)).issubset(by_id),
            "Eval IDs 1..96 must remain preserved in evals.json",
        )

        case_37 = by_id[37]
        self.assertEqual(
            case_37["prompt"],
            "这是一个 Tauri 应用，前端是 React 加 Tailwind。用轻盈毛玻璃重做设置页。",
        )
        dumped_37 = json.dumps(case_37, ensure_ascii=False)
        self.assertIn("references/implementation-gpui.md", dumped_37)
        self.assertIn("references/implementation.md", dumped_37)

        expected_new = {
            89: (
                "references/information-hierarchy.md",
                "Surface Tier",
                "Metric Context",
                "Explanation Chain",
                "scene:bi",
            ),
            90: (
                "Spacing-First Triage",
                "references/information-hierarchy.md",
                "Focal Budget",
                "Metric Context",
                "Surface Tier",
                "craft-polish.md",
            ),
            91: (
                "DA10",
                "DA11",
                "Reflex",
                "Focal Budget",
                "Metric Context",
            ),
            92: (
                "DA10",
                "DA11",
                "slop_check.mjs",
                "46a",
                "waive",
            ),
            93: (
                "image-to-ui-skill",
                "reproduce",
                "init --mode adapt",
                "Never Copy",
            ),
            94: (
                "ADR-0006",
                "205",
                "scene:bi",
                "slop_check.mjs",
                "validate",
            ),
            95: (
                "Never Copy",
                "references/information-hierarchy.md",
                "DESIGN.md",
                "29",
            ),
            96: (
                "DA11",
                "46a",
                "slot",
                "baseline",
            ),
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

    def test_adr_0006_glossary_and_trellis_specs_document_0160_contracts(self) -> None:
        self.assertTrue(ADR_0006_PATH.is_file())
        adr6 = ADR_0006_PATH.read_text(encoding="utf-8")
        for token in (
            "status: accepted",
            "DA10",
            "DA11",
            "scene:bi",
            "205",
            "46a",
            "Never Copy",
        ):
            with self.subTest(adr6_token=token):
                self.assertIn(token, adr6)

        glossary = GLOSSARY_PATH.read_text(encoding="utf-8")
        for term in ("Surface Tier", "Focal Budget", "Metric Context", "Explanation Chain"):
            with self.subTest(glossary_term=term):
                self.assertIn(f"**{term}**", glossary)

        self.assertTrue(BACKEND_SPEC_PATH.is_file())
        backend_spec = BACKEND_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "0.16.0",
            "DA10",
            "DA11",
            "TIERS",
            "CLASSES",
            "da10-da11-waiver",
            "test_information_hierarchy_contract.py",
            "test_release_0160_contract.py",
        ):
            with self.subTest(backend_token=token):
                self.assertIn(token, backend_spec)

        self.assertTrue(AUTHORING_SPEC_PATH.is_file())
        authoring_spec = AUTHORING_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "### Information hierarchy reference, judged DA10/DA11 parity, and ADR-0006 boundaries (design-atlas 0.16.0)",
            "references/information-hierarchy.md",
            "DA10",
            "DA11",
            "da10-da11-waiver",
            "test_release_0150_contract.py",
            "test_release_0160_contract.py",
            "missing evidence",
        ):
            with self.subTest(authoring_token=token):
                self.assertIn(token, authoring_spec)

    def test_clean_room_and_anti_doxxing_across_skill_root(self) -> None:
        suffixes = {".md", ".json", ".yaml", ".yml", ".py", ".mjs", ".js", ".html", ".css", ".txt"}
        for path in sorted(SKILL_ROOT.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix not in suffixes:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            rel = path.relative_to(SKILL_ROOT).as_posix()
            with self.subTest(file=rel):
                for bad in FORBIDDEN_TOKENS:
                    self.assertNotIn(bad, text)
                self.assertIsNone(LOCAL_USER_PATH.search(text))


if __name__ == "__main__":
    unittest.main()
