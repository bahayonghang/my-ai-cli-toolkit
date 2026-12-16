#!/usr/bin/env python3
"""Contract tests for references/spacing-gestalt.md and 0.14.0 lightweight spacing pointers."""

from __future__ import annotations

import os
import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES = SKILL_ROOT / "references"
SPACING_GESTALT_DOC = REFERENCES / "spacing-gestalt.md"

POINTER_REFERENCES = (
    "references/design-system-core.md",
    "references/design-md-format.md",
    "references/design-modules.md",
    "references/implementation.md",
    "references/restyle.md",
    "references/craft-polish.md",
    "references/review-prompt.md",
)

ALL_TOUCHED_DOCS = (
    "references/spacing-gestalt.md",
    *POINTER_REFERENCES,
)

ALL_TOUCHED_FILES = (
    *ALL_TOUCHED_DOCS,
    "tests/test_spacing_gestalt_contract.py",
)

SCALE_STEPS = (
    "0",
    "4px",
    "8px",
    "12px",
    "16px",
    "20px",
    "24px",
    "32px",
    "40px",
    "48px",
    "64px",
)

SEMANTIC_ROLES = ("tight", "related", "inset", "group", "section")

THEME_FALLBACK_VARS = (
    "--space-3xs",
    "--space-2xs",
    "--space-xs",
    "--space-sm",
    "--space-md",
    "--space-lg",
    "--space-xl",
)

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


class SpacingGestaltContractTests(unittest.TestCase):
    def test_spacing_gestalt_exists_and_is_reachable_from_all_seven_references(self) -> None:
        self.assertTrue(SPACING_GESTALT_DOC.is_file(), "references/spacing-gestalt.md must exist")
        for relative in POINTER_REFERENCES:
            with self.subTest(relative=relative):
                path = SKILL_ROOT / relative
                text = path.read_text(encoding="utf-8")
                targets = inline_targets(text)
                resolved = {(path.parent / target).resolve() for target in targets if "://" not in target}
                self.assertIn(
                    SPACING_GESTALT_DOC.resolve(),
                    resolved,
                    f"{relative} must link [spacing-gestalt.md](spacing-gestalt.md)",
                )

    def test_local_links_in_spacing_and_pointer_references_resolve_inside_skill(self) -> None:
        for relative in ALL_TOUCHED_DOCS:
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

    def test_spacing_gestalt_covers_scale_tokens_invariants_theme_fallback_triage_and_sources(self) -> None:
        text = SPACING_GESTALT_DOC.read_text(encoding="utf-8")

        for step in SCALE_STEPS:
            with self.subTest(scale_step=step):
                self.assertRegex(text, rf"\b{re.escape(step)}\b")

        for role in SEMANTIC_ROLES:
            with self.subTest(semantic_role=role):
                self.assertRegex(text, rf"\b{re.escape(role)}\b")

        for css_var in THEME_FALLBACK_VARS:
            with self.subTest(theme_var=css_var):
                self.assertIn(css_var, text)

        for token in (
            "4px Spacing Scale",
            "1px",
            "2px",
            "17px",
            "10px",
            "Gestalt Spacing Hierarchy",
            "intra-group < sibling-group < section",
            "inner-gap <= container-padding < outer-gap",
            "DA4",
            "inner-radius = outer-radius - gap",
            "[anti-slop.md](anti-slop.md)",
            "[craft-polish.md](craft-polish.md)",
            "theme:*",
            "Spacing-First Triage",
            "<skill-dir>/scripts/design_catalog.py",
            "py -3",
            "spacing-off-grid",
            "spacing-hierarchy-inversion",
            "@Kubai087",
            "@MichaelFilipiuk",
            "wshobson/agents@visual-design-foundations",
            "pbakaus/impeccable",
            "julianoczkowski/designer-skills@design-tokens",
            "missing evidence",
        ):
            with self.subTest(token=token):
                self.assertIn(token, text)

        # Must preserve Gate 3 / 4 / 9 responsibilities without redefining them.
        for gate_pattern in (r"\bGate\s*`?3`?\b|\bGates?\b[^.\n]*`?3`?", r"\bGate\s*`?4`?\b|\bGates?\b[^.\n]*`?4`?", r"\bGate\s*`?9`?\b|\bGates?\b[^.\n]*`?9`?"):
            with self.subTest(gate_pattern=gate_pattern):
                self.assertRegex(text, gate_pattern)

    def test_no_bare_scripts_design_catalog_path_in_touched_references(self) -> None:
        bare_re = re.compile(r"(?<!<skill-dir>/)scripts/design_catalog\.py")
        for relative in ALL_TOUCHED_DOCS:
            with self.subTest(file=relative):
                text = (SKILL_ROOT / relative).read_text(encoding="utf-8")
                self.assertIsNone(
                    bare_re.search(text),
                    f"{relative} must use <skill-dir>/scripts/design_catalog.py placeholder",
                )

    def test_pointer_references_preserve_locked_contracts_and_add_spacing_pointers(self) -> None:
        core_doc = (REFERENCES / "design-system-core.md").read_text(encoding="utf-8")
        for token in (
            "[spacing-gestalt.md](spacing-gestalt.md)",
            "4px Spacing Scale",
            "Gestalt Spacing Hierarchy",
        ):
            with self.subTest(doc="design-system-core.md", token=token):
                self.assertIn(token, core_doc)

        fmt_doc = (REFERENCES / "design-md-format.md").read_text(encoding="utf-8")
        for token in (
            "[spacing-gestalt.md](spacing-gestalt.md)",
            "--space-*",
            "spacing-off-grid",
            "spacing-hierarchy-inversion",
        ):
            with self.subTest(doc="design-md-format.md", token=token):
                self.assertIn(token, fmt_doc)

        mod_doc = (REFERENCES / "design-modules.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(
            mod_doc.count("[spacing-gestalt.md](spacing-gestalt.md)"),
            2,
            "design-modules.md should point to spacing-gestalt.md across consumption, priority, and verification",
        )

        impl_doc = (REFERENCES / "implementation.md").read_text(encoding="utf-8")
        self.assertNotIn("gpui-windows.md", impl_doc)
        self.assertIn("[spacing-gestalt.md](spacing-gestalt.md)", impl_doc)

        restyle_doc = (REFERENCES / "restyle.md").read_text(encoding="utf-8")
        for token in (
            "[spacing-gestalt.md](spacing-gestalt.md)",
            "Spacing-First Triage",
            "Gestalt Spacing Hierarchy",
        ):
            with self.subTest(doc="restyle.md", token=token):
                self.assertIn(token, restyle_doc)

        craft_doc = (REFERENCES / "craft-polish.md").read_text(encoding="utf-8")
        self.assertNotRegex(
            craft_doc,
            r"\bDA9\b",
            "craft-polish.md routes spacing triage via spacing-gestalt.md rather than duplicating DA9 ownership",
        )
        for token in (
            "[spacing-gestalt.md](spacing-gestalt.md)",
            "Spacing-First Triage",
        ):
            with self.subTest(doc="craft-polish.md", token=token):
                self.assertIn(token, craft_doc)

        review_doc = (REFERENCES / "review-prompt.md").read_text(encoding="utf-8")
        self.assertIn("[spacing-gestalt.md](spacing-gestalt.md)", review_doc)
        q9_match = re.search(r"^9\..*?(?=^10\.)", review_doc, re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(q9_match, "review-prompt.md must retain question 9")
        assert q9_match is not None
        q9_text = q9_match.group(0)
        for token in (
            "inner-gap <= container-padding < outer-gap",
            "intra-group < sibling-group < section",
        ):
            with self.subTest(doc="review-prompt.md#q9", token=token):
                self.assertIn(token, q9_text)
        self.assertRegex(
            q9_text.lower(),
            r"border|box",
            "review-prompt.md question 9 must check whether redundant borders/boxes mask flat spacing",
        )

    def test_touched_files_are_utf8_lf_without_trailing_whitespace_and_clean_room_holds(self) -> None:
        for relative in ALL_TOUCHED_FILES:
            path = SKILL_ROOT / relative
            with self.subTest(file=relative):
                raw = path.read_bytes()
                self.assertNotIn(b"\r", raw.replace(b"\r\n", b"\n"), f"{relative} has bare CR bytes")
                if os.name != "nt":
                    self.assertNotIn(b"\r\n", raw, f"{relative} must use LF line endings")
                text = raw.decode("utf-8").replace("\r\n", "\n")
                self.assertTrue(text.endswith("\n"), f"{relative} must end with a single newline")
                self.assertFalse(text.endswith("\n\n"), f"{relative} must not have extra trailing blank lines")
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
