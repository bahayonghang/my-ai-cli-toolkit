#!/usr/bin/env python3
"""Contract tests for references/design-modules.md and the upgraded 0.13.0 design-contract docs."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES = SKILL_ROOT / "references"
DESIGN_MODULES_DOC = REFERENCES / "design-modules.md"

UPDATED_REFERENCES = (
    "references/design-modules.md",
    "references/design-md-format.md",
    "references/design-system-core.md",
    "references/implementation.md",
    "references/restyle.md",
)

REACHABILITY_SOURCES = (
    "SKILL.md",
    "references/design-md-format.md",
    "references/design-system-core.md",
    "references/implementation.md",
    "references/restyle.md",
)

COMPANION_MODULES = ("routes", "components", "icons", "motion", "interaction",
                     "effects", "shaders", "scenes")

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


def inline_targets(text: str) -> list[str]:
    return re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text)


class DesignModulesContractTests(unittest.TestCase):
    def test_design_modules_exists_and_is_reachable_from_all_owners(self) -> None:
        self.assertTrue(DESIGN_MODULES_DOC.is_file(), "references/design-modules.md must exist")
        for relative in REACHABILITY_SOURCES:
            with self.subTest(relative=relative):
                path = SKILL_ROOT / relative
                text = path.read_text(encoding="utf-8")
                targets = inline_targets(text)
                targets += re.findall(r"`(references/design-modules\.md)`", text)
                resolved = {(path.parent / target).resolve() for target in targets}
                self.assertIn(DESIGN_MODULES_DOC.resolve(), resolved)

    def test_local_links_in_new_and_updated_references_resolve_inside_skill(self) -> None:
        for relative in UPDATED_REFERENCES:
            path = SKILL_ROOT / relative
            text = path.read_text(encoding="utf-8")
            local_targets = [t for t in inline_targets(text) if "://" not in t]
            self.assertTrue(local_targets, f"{relative} should contain local cross-links")
            for target in local_targets:
                with self.subTest(file=relative, target=target):
                    resolved = (path.parent / target).resolve()
                    self.assertTrue(
                        resolved.is_relative_to(SKILL_ROOT.resolve()),
                        f"{relative}: link escapes SKILL_ROOT: {target}",
                    )
                    self.assertTrue(resolved.is_file(), f"{relative}: broken local link: {target}")

    def test_design_modules_covers_1_plus_8_system_priorities_boundary_and_verification(self) -> None:
        text = DESIGN_MODULES_DOC.read_text(encoding="utf-8")
        for mod in COMPANION_MODULES:
            with self.subTest(module=mod):
                self.assertIn(f"design/{mod}.md", text)
                self.assertIn(f"@design/{mod}.md", text)

        for token in (
            "1+8", "## Visual contract", "version", "items", "refs", "fallback",
            "purpose", "target", "trigger", "stop", "input",
            "backend", "parameters", "textures", "output", "unitless",
            "camera", "space", "chapters", "resources", "budget",
            "--add-modules", "backup:", "wrote:",
            "theme:*",
            "image-to-ui-skill",
            "reproduce",
            "@scenes/*",
            "Colourway Dial",
            "信息准确与操作可达",
            "无障碍可读性",
            "空间层级与零溢出",
            "品牌视觉特征",
            "局部微动效",
            "Adaptation Boundary",
            "Keep",
            "Replace",
            "Never Copy",
            "保留",
            "替换",
            "禁止照搬",
            "seed",
            "draft",
            "verified",
            "omitted",
            "Spec-First",
            "--check-drift",
            "--strict",
            "slop_check.mjs",
            "Agent Quick-Ref Card",
            "py -3",
            "<skill-dir>/scripts/design_catalog.py",
            "<skill-dir>/scripts/slop_check.mjs",
            "Google",
            "Vercel",
            "@tanglele0318",
        ):
            with self.subTest(token=token):
                self.assertIn(token, text)

        # Mount security rules must document absolute path, traversal, and symlink rejections.
        lowered = text.lower()
        for security_term in ("..", "symlink", "absolute", "exit `1`"):
            with self.subTest(security_term=security_term):
                self.assertIn(security_term, lowered)

        # 4-layer verification order must cite anti-slop and review-prompt.
        self.assertIn("[anti-slop.md](anti-slop.md)", text)
        self.assertIn("[review-prompt.md](review-prompt.md)", text)
        self.assertIn("[brand-boundary.md](brand-boundary.md)", text)

    def test_command_guide_covers_incremental_and_creation_variants(self) -> None:
        for doc in ("design-md-format.md", "commands.md", "design-modules.md"):
            text = (REFERENCES / doc).read_text(encoding="utf-8")
            with self.subTest(doc=doc):
                self.assertIn("--modules " + ",".join(COMPANION_MODULES), text)
                self.assertIn("--add-modules effects,shaders,scenes", text)
                self.assertIn("1+8", text)

    def test_no_bare_scripts_design_catalog_path_in_updated_references(self) -> None:
        bare_re = re.compile(r"(?<!<skill-dir>/)scripts/design_catalog\.py")
        for relative in UPDATED_REFERENCES:
            with self.subTest(file=relative):
                text = (SKILL_ROOT / relative).read_text(encoding="utf-8")
                self.assertIsNone(
                    bare_re.search(text),
                    f"{relative} must use <skill-dir>/scripts/design_catalog.py placeholder",
                )

    def test_upgraded_references_preserve_locked_contracts_and_add_0130_workflows(self) -> None:
        fmt_doc = (REFERENCES / "design-md-format.md").read_text(encoding="utf-8")
        for token in (
            "| `stitch` | 146 |",
            "| `theme` | 50 |",
            "| `legacy` | 11 |",
            "style:native-glass",
            "status",
            "omitted",
            "@design/",
            "<skill-dir>/scripts/design_catalog.py",
            "init --mode",
            "validate",
            "--check-drift",
            "--strict",
            "[design-modules.md](design-modules.md)",
        ):
            with self.subTest(doc="design-md-format.md", token=token):
                self.assertIn(token, fmt_doc)

        core_doc = (REFERENCES / "design-system-core.md").read_text(encoding="utf-8")
        for token in (
            "[craft-polish.md](craft-polish.md)",
            "[design-modules.md](design-modules.md)",
            "信息准确与操作可达",
            "无障碍可读性",
            "空间层级与零溢出",
            "品牌视觉特征",
            "局部微动效",
            "validate",
        ):
            with self.subTest(doc="design-system-core.md", token=token):
                self.assertIn(token, core_doc)

        impl_doc = (REFERENCES / "implementation.md").read_text(encoding="utf-8")
        self.assertNotIn("gpui-windows.md", impl_doc)
        for token in (
            "[implementation-tauri.md](implementation-tauri.md)",
            "[craft-polish.md](craft-polish.md)",
            "[design-modules.md](design-modules.md)",
            "Spec-First",
            "<skill-dir>/scripts/design_catalog.py",
            "--check-drift",
            "verified",
        ):
            with self.subTest(doc="implementation.md", token=token):
                self.assertIn(token, impl_doc)

        restyle_doc = (REFERENCES / "restyle.md").read_text(encoding="utf-8")
        for token in (
            "[craft-polish.md](craft-polish.md)",
            "[design-modules.md](design-modules.md)",
            "init --mode capture",
            "init --mode adapt",
            "Adaptation Boundary",
            "Keep",
            "Replace",
            "Never Copy",
            "image-to-ui-skill",
            "--check-drift",
            "<!-- captured from existing UI:",
        ):
            with self.subTest(doc="restyle.md", token=token):
                self.assertIn(token, restyle_doc)

    def test_updated_files_are_utf8_clean_room_without_trailing_whitespace(self) -> None:
        for relative in (*UPDATED_REFERENCES, "SKILL.md"):
            path = SKILL_ROOT / relative
            with self.subTest(file=relative):
                text = path.read_text(encoding="utf-8")
                for idx, line in enumerate(text.splitlines(), start=1):
                    self.assertEqual(
                        line,
                        line.rstrip(" \t"),
                        f"{relative}:{idx} has trailing whitespace",
                    )

        suffixes = {".md", ".json", ".yaml", ".yml", ".py", ".mjs", ".js", ".html", ".css", ".txt"}
        for path in sorted(SKILL_ROOT.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix not in suffixes:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            rel = path.relative_to(SKILL_ROOT).as_posix()
            with self.subTest(clean_room=rel):
                for bad in FORBIDDEN_TOKENS:
                    self.assertNotIn(bad, text)
                self.assertIsNone(LOCAL_USER_PATH.search(text))


if __name__ == "__main__":
    unittest.main()
