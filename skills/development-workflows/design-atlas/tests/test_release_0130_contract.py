#!/usr/bin/env python3
"""Release 0.13.0 contract tests for design-atlas entrypoint, evals, Trellis specs, and clean-room rules."""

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

NEW_0130_DESC_TOKENS = (
    "init/validate DESIGN.md",
    "校验 DESIGN.md",
    "脚手架",
    "漂移检查",
)

COMPANION_MODULES = ("routes", "components", "icons", "motion", "interaction")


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


class Release0130EntrypointContractTests(unittest.TestCase):
    def test_skill_md_0130_frontmatter_and_description_budget(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(skill_version(skill_md), (0, 13, 0))
        m = re.search(r'^description:\s*"([^"]+)"', skill_md, re.MULTILINE)
        self.assertIsNotNone(m, "SKILL.md description missing")
        assert m is not None
        desc = m.group(1)
        self.assertLessEqual(len(desc), 1024, f"description length {len(desc)} > 1024")
        self.assertNotRegex(desc, r"[<>]", "description must not contain angle brackets")

        for token in (*LOCKED_0120_DESC_TOKENS, *NEW_0130_DESC_TOKENS):
            with self.subTest(token=token):
                self.assertIn(token, desc)

    def test_skill_md_commands_workflow_restyle_and_references(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")

        commands = section_body(skill_md, "## Commands")
        for token in (
            'design_catalog.py" init --mode scratch\\|adapt\\|capture',
            'design_catalog.py" validate [--design <DESIGN.md> \\| --root "<project-root>"]',
            "--check-drift",
            "--strict",
            "reproduce",
            "image-to-ui-skill",
            "3d",
            "scenes",
            "omitted",
            "NOTE",
        ):
            with self.subTest(commands_token=token):
                self.assertIn(token, commands)

        workflow = section_body(skill_md, "## Workflow")
        for token in (
            "init --mode scratch|adapt|capture",
            "validate --root",
            "--check-drift",
            "--strict",
            "Spec-First",
            "seed -> draft -> verified",
            "omitted",
            "init --mode capture",
            "init --mode adapt",
            "Adaptation Boundary",
            "Keep / Replace / Never Copy",
            "system backdrop",
            "style:airy-glass",
            "dual-track",
            "Rust gates",
            "style:native-glass",
        ):
            with self.subTest(workflow_token=token):
                self.assertIn(token, workflow)

        refs = section_body(skill_md, "## References")
        self.assertTrue((SKILL_ROOT / "references" / "design-modules.md").is_file())
        self.assertIn("`references/design-modules.md`", refs)

    def test_readme_and_interface_yaml_synced_to_0130(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        for token in (
            "0.13.0",
            "init",
            "validate",
            "--check-drift",
            "--strict",
            "--format json",
            "references/design-modules.md",
            *COMPANION_MODULES,
            "image-to-ui-skill",
            "reproduce",
            "Spec-First",
            "Keep / Replace / Never Copy",
            "design-omitted",
            "design-status",
            "Google `design.md`",
            "Vercel `design.md`",
            "@tanglele0318",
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
        for token in (
            "205",
            "init",
            "validate",
            "--check-drift",
            "references/design-modules.md",
            "Spec-First",
            "omitted",
            "image-to-ui-skill",
            "reproduce",
        ):
            with self.subTest(interface_token=token):
                self.assertIn(token, interface_yaml)


class Release0130EvalsSpecsAndCleanRoomTests(unittest.TestCase):
    def test_evals_preserve_id_37_verbatim_and_lock_72_to_78(self) -> None:
        manifest = json.loads(EVALS_PATH.read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")
        self.assertTrue(set(range(1, 79)).issubset(by_id))

        case_37 = by_id[37]
        self.assertEqual(
            case_37["prompt"],
            "这是一个 Tauri 应用，前端是 React 加 Tailwind。用轻盈毛玻璃重做设置页。",
        )
        dumped_37 = json.dumps(case_37, ensure_ascii=False)
        self.assertIn("references/implementation-gpui.md", dumped_37)
        self.assertIn("references/implementation.md", dumped_37)

        expected_new = {
            72: ("init --mode scratch", "routes,components,motion", "status: seed", "omitted", "@design/", "Agent Quick-Ref Card", "validate"),
            73: ("init --mode adapt", "brand:linear.app", "Adaptation Boundary", "Keep / Replace / Never Copy", "brand-boundary.md", "Spec-First"),
            74: ("init --mode capture", "<!-- captured from existing UI:", "status: draft", "omitted", "validate --check-drift", "--strict", "raw style dump"),
            75: ("validate", "YAML", "{group.token}", "..", "unanchored subjective", "4.5:1", "--strict", "omitted"),
            76: ("slop_check.mjs", "NOTE", "design-omitted", "design-status", "draft", "omitted", "Floor"),
            77: ("reproduce", "exits 2", "image-to-ui-skill", "Adaptation Boundary"),
            78: ("3d", "scenes", "@scenes/", "exit 2", "theme:*", "embedded content"),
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

    def test_trellis_specs_document_0130_contracts(self) -> None:
        self.assertTrue(BACKEND_SPEC_PATH.is_file())
        backend_spec = BACKEND_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "## Scenario: design-atlas Design Contract CLI (init, validate, slop_check NOTE)",
            "scan_css_tokens",
            "CAPTURE_MAX_COLORS=24",
            "upstream-token-ref",
            "design-omitted",
            "design-status",
            "palette.TEXT_MIN",
        ):
            with self.subTest(backend_token=token):
                self.assertIn(token, backend_spec)

        self.assertTrue(AUTHORING_SPEC_PATH.is_file())
        authoring_spec = AUTHORING_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "### Design Contract scaffolding, validation, and 1+5 modules (design-atlas 0.13.0)",
            "image-to-ui-skill",
            "theme:*",
            "test_release_0130_contract.py",
            "@tanglele0318",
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
