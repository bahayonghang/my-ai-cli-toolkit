#!/usr/bin/env python3
"""Release 0.17.0 contract tests for design-atlas entrypoint, evals, ADR-0008, Trellis specs, and clean-room rules."""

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
ADR_0008_PATH = REPO_ROOT / "docs" / "adr" / "0008-workbench-sidebar-architecture-and-da12-gate.md"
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
    "205",
    "70 styles",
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

LOCKED_0160_DESC_TOKENS = (
    "information hierarchy",
    "surface tiers",
    "focal budget",
    "信息层级",
    "KPI 卡",
    "工作台层次",
)

NEW_0170_DESC_TOKENS = (
    "workbench sidebar",
    "translucent rail",
    "工作台侧边栏",
    "毛玻璃侧栏",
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


class Release0170EntrypointContractTests(unittest.TestCase):
    def test_skill_md_0170_frontmatter_and_description_budget(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(skill_version(skill_md), (0, 17, 0))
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
            *NEW_0170_DESC_TOKENS,
        ):
            with self.subTest(token=token):
                self.assertIn(token, desc)

    def test_skill_md_workflow_restyle_audit_and_references_wired_for_0170(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")

        workflow = section_body(skill_md, "## Workflow")
        for token in (
            "references/sidebar-architecture.md",
            "Workbench Sidebar Anatomy",
            "Ballast Widget",
            "Badge-Count Decoupling",
            "DA12",
        ):
            with self.subTest(workflow_token=token):
                self.assertIn(token, workflow)

        restyle = subsection_body(workflow, "### Restyle branch")
        for token in (
            "references/sidebar-architecture.md",
            "Spacing-First Triage",
            "references/information-hierarchy.md",
        ):
            with self.subTest(restyle_token=token):
                self.assertIn(token, restyle)

        audit = subsection_body(workflow, "### Audit branch: `audit <path>`")
        for token in ("DA12", "Workbench Sidebar Anatomy"):
            with self.subTest(audit_token=token):
                self.assertIn(token, audit)

        refs = section_body(skill_md, "## References")
        self.assertTrue((SKILL_ROOT / "references" / "sidebar-architecture.md").is_file())
        self.assertIn("`references/sidebar-architecture.md`", refs)

    def test_readme_and_interface_yaml_synced_to_0170(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        for token in (
            "0.17.0",
            "references/sidebar-architecture.md",
            "Workbench Sidebar Anatomy",
            "Ballast Widget",
            "Badge-Count Decoupling",
            "Translucent Rail Wash",
            "DA12",
            "DA1`–`DA12",
            "ADR-0008",
            "@LawrenceW_Zen",
            "Selun",
            "@dobroslav_dev",
            "Never Copy",
            "github/awesome-copilot@macos-golden-gate-design",
            "dembrandt/dembrandt-skills@app-shell",
            "MengTo/Skills@glass-dark-ui",
            "fengshao1227/ccg-workflow@liquid-glass",
            "thedaviddias/ux-patterns-for-developers@sidebar",
            "NOASSERTION",
            "rating evidence unavailable",
            "missing evidence",
        ):
            with self.subTest(readme_token=token):
                self.assertIn(token, readme)

        anti_slop_sec = section_body(readme, "## Anti-AI-slop")
        self.assertIn("DA1`–`DA12", anti_slop_sec)
        self.assertNotIn("DA1`–`DA11", anti_slop_sec)

        limits = section_body(readme, "## 限制")
        for token in ("DA1`–`DA12", "DA12", "missing evidence"):
            with self.subTest(limits_token=token):
                self.assertIn(token, limits)
        self.assertNotIn("DA1`–`DA11", limits)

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
            "205",
            "references/sidebar-architecture.md",
            "Workbench Sidebar Anatomy",
            "Badge-Count Decoupling",
            "DA12",
        ):
            with self.subTest(interface_token=token):
                self.assertIn(token, interface_yaml)


class Release0170EvalsAdrSpecsAndCleanRoomTests(unittest.TestCase):
    def test_evals_preserve_1_to_96_and_lock_97_to_104(self) -> None:
        manifest = json.loads(EVALS_PATH.read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")
        self.assertEqual(sorted(by_id), list(range(1, 105)))

        case_37 = by_id[37]
        self.assertEqual(
            case_37["prompt"],
            "这是一个 Tauri 应用，前端是 React 加 Tailwind。用轻盈毛玻璃重做设置页。",
        )
        dumped_37 = json.dumps(case_37, ensure_ascii=False)
        self.assertIn("references/implementation-gpui.md", dumped_37)
        self.assertIn("references/implementation.md", dumped_37)

        expected_new = {
            97: (
                "references/sidebar-architecture.md",
                "3px",
                "Optical Lens",
                "Translucent Rail Wash",
                "ADR-0005",
            ),
            98: (
                "references/sidebar-architecture.md",
                "Ballast Widget",
                "Gestalt Spacing Hierarchy",
                "46a",
            ),
            99: (
                "DA12",
                "Reflex",
                "Workbench Sidebar Anatomy",
                "Badge-Count Decoupling",
                "F4",
            ),
            100: (
                "DA12",
                "slop_check.mjs",
                "40",
                "46a",
                "33",
                "waive",
            ),
            101: (
                "64",
                "67",
                "Never Copy",
                "DESIGN.md",
                "references/sidebar-architecture.md",
            ),
            102: (
                "Never Copy",
                "Solid",
                "alpha == 1.0",
                "Mica",
                "ADR-0005",
            ),
            103: (
                "image-to-ui-skill",
                "reproduce",
                "init --mode adapt",
                "Adaptation Boundary",
            ),
            104: (
                "ADR-0008",
                "205",
                "206",
                "style:riso",
                "slop_check.mjs",
                "validate",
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

    def test_adr_0008_glossary_and_trellis_specs_document_0170_contracts(self) -> None:
        self.assertTrue(ADR_0008_PATH.is_file())
        adr8 = ADR_0008_PATH.read_text(encoding="utf-8")
        for token in (
            "status: accepted",
            "DA12",
            "205",
            "206",
            "style:riso",
            "33",
            "64",
            "67",
            "Never Copy",
        ):
            with self.subTest(adr8_token=token):
                self.assertIn(token, adr8)

        glossary = GLOSSARY_PATH.read_text(encoding="utf-8")
        for term in (
            "Workbench Sidebar Anatomy",
            "Ballast Widget",
            "Badge-Count Decoupling",
            "Translucent Rail Wash",
        ):
            with self.subTest(glossary_term=term):
                self.assertIn(f"**{term}**", glossary)

        self.assertTrue(BACKEND_SPEC_PATH.is_file())
        backend_spec = BACKEND_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "0.17.0",
            "DA12",
            "TIERS",
            "CLASSES",
            "da12-waiver",
            "test_sidebar_architecture_contract.py",
            "test_release_0170_contract.py",
        ):
            with self.subTest(backend_token=token):
                self.assertIn(token, backend_spec)

        self.assertTrue(AUTHORING_SPEC_PATH.is_file())
        authoring_spec = AUTHORING_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "### Workbench sidebar architecture, judged DA12 parity, and ADR-0008 boundaries (design-atlas 0.17.0)",
            "references/sidebar-architecture.md",
            "DA12",
            "da12-waiver",
            "test_release_0160_contract.py",
            "test_release_0170_contract.py",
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
