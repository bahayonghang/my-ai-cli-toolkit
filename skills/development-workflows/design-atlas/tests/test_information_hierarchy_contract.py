#!/usr/bin/env python3
"""Contract tests for references/information-hierarchy.md and 0.16.0 lightweight hierarchy pointers."""

from __future__ import annotations

import json
import os
import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES = SKILL_ROOT / "references"
CATALOG = SKILL_ROOT / "assets" / "catalog"
INFO_HIERARCHY_DOC = REFERENCES / "information-hierarchy.md"

POINTER_REFERENCES = (
    "references/design-system-core.md",
    "references/implementation.md",
    "references/restyle.md",
    "references/review-prompt.md",
    "references/spacing-gestalt.md",
    "references/craft-polish.md",
)

ALL_TOUCHED_DOCS = (
    "references/information-hierarchy.md",
    *POINTER_REFERENCES,
)

ALL_TOUCHED_FILES = (
    *ALL_TOUCHED_DOCS,
    "tests/test_information_hierarchy_contract.py",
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

UNANCHORED_HYPE_PATTERNS = (
    re.compile(r"高级感"),
    re.compile(r"赏心悦目"),
    re.compile(r"\bsleek\b", re.IGNORECASE),
    re.compile(r"\bstunning\b", re.IGNORECASE),
)


def inline_targets(text: str) -> list[str]:
    return re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text)


class InformationHierarchyContractTests(unittest.TestCase):
    def test_information_hierarchy_exists_and_is_reachable_from_all_six_references(self) -> None:
        self.assertTrue(
            INFO_HIERARCHY_DOC.is_file(),
            "references/information-hierarchy.md must exist",
        )
        for relative in POINTER_REFERENCES:
            with self.subTest(relative=relative):
                path = SKILL_ROOT / relative
                text = path.read_text(encoding="utf-8")
                targets = inline_targets(text)
                resolved = {(path.parent / target).resolve() for target in targets if "://" not in target}
                self.assertIn(
                    INFO_HIERARCHY_DOC.resolve(),
                    resolved,
                    f"{relative} must link [information-hierarchy.md](information-hierarchy.md)",
                )

    def test_local_links_in_hierarchy_and_pointer_references_resolve_inside_skill(self) -> None:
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

    def test_information_hierarchy_covers_rules_anchors_do_dont_pairs_ownership_and_sources(self) -> None:
        text = INFO_HIERARCHY_DOC.read_text(encoding="utf-8")

        for token in (
            "Surface Tier",
            "canvas",
            "card",
            "inset",
            "2%–5%",
            "1px",
            "frame > card > inset > control",
            "inner-radius = outer-radius - gap",
            "Focal Budget",
            "Metric Context",
            "2.5x",
            "500",
            "tabular-nums",
            "Explanation Chain",
            "Two-line",
            "List row",
            "Key-value",
            "4.5:1",
            "Now",
            "N more",
            "Never Copy",
            "[anti-slop.md](anti-slop.md)",
            "[spacing-gestalt.md](spacing-gestalt.md)",
            "[craft-polish.md](craft-polish.md)",
            "<skill-dir>/scripts/design_catalog.py",
            "py -3",
            "scene:bi",
            "ADR-0006",
            "missing evidence",
            "wshobson/agents@kpi-dashboard-design",
            "wondelai/skills@refactoring-ui",
            "owl-listener/designer-skills@visual-hierarchy",
            "pbakaus/impeccable@arrange",
        ):
            with self.subTest(token=token):
                self.assertIn(token, text)

        # Every core rule section pairs Do and Don't.
        do_count = len(re.findall(r"\*\*Do:\*\*", text))
        dont_count = len(re.findall(r"\*\*Don't:\*\*", text))
        self.assertGreaterEqual(do_count, 9, f"Expected >= 9 **Do:** anchors, got {do_count}")
        self.assertEqual(do_count, dont_count, "Every **Do:** must pair with a **Don't:**")

        # Existing gate owners stay preserved without redefinition.
        for gate_pattern in (
            r"\bDA1\b",
            r"\bDA3\b",
            r"\bDA4\b",
            r"\bDA5\b",
            r"\bDA9\b",
            r"\bF4\b",
            r"\b2a\b",
            r"\bGate\s*`?3`?\b|\bGates?\b[^.\n]*`?3`?",
            r"\bGate\s*`?4`?\b|\bGates?\b[^.\n]*`?4`?",
            r"\b29\b",
            r"\b40\b",
            r"\b46a\b",
            r"\b64\b",
            r"\b67\b",
        ):
            with self.subTest(gate_pattern=gate_pattern):
                self.assertRegex(text, gate_pattern)

        # Keep prose anchored; reject subjective hype phrases outside the clean-room title citation.
        body_without_title_quote = text.replace("《【B端】如何让Ui界面赏心悦目？》", "")
        for bad_re in UNANCHORED_HYPE_PATTERNS:
            with self.subTest(hype=bad_re.pattern):
                self.assertIsNone(bad_re.search(body_without_title_quote))

    def test_no_bare_scripts_design_catalog_path_in_touched_references(self) -> None:
        bare_re = re.compile(r"(?<!<skill-dir>/)scripts/design_catalog\.py")
        for relative in ALL_TOUCHED_DOCS:
            with self.subTest(file=relative):
                text = (SKILL_ROOT / relative).read_text(encoding="utf-8")
                self.assertIsNone(
                    bare_re.search(text),
                    f"{relative} must use <skill-dir>/scripts/design_catalog.py placeholder",
                )

    def test_pointer_references_preserve_locked_contracts_and_add_hierarchy_pointers(self) -> None:
        core_doc = (REFERENCES / "design-system-core.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(
            core_doc.count("[information-hierarchy.md](information-hierarchy.md)"),
            2,
            "design-system-core.md should link information-hierarchy.md in Token rules and QA checklist",
        )
        for token in ("Surface Tier", "Focal Budget", "Metric Context"):
            with self.subTest(doc="design-system-core.md", token=token):
                self.assertIn(token, core_doc)

        impl_doc = (REFERENCES / "implementation.md").read_text(encoding="utf-8")
        self.assertNotIn("gpui-windows.md", impl_doc)
        for token in (
            "[information-hierarchy.md](information-hierarchy.md)",
            "Surface Tier",
            "Focal Budget",
            "Metric Context",
        ):
            with self.subTest(doc="implementation.md", token=token):
                self.assertIn(token, impl_doc)

        restyle_doc = (REFERENCES / "restyle.md").read_text(encoding="utf-8")
        for token in (
            "[information-hierarchy.md](information-hierarchy.md)",
            "Spacing-First Triage",
            "Focal Budget",
            "Metric Context",
            "Surface Tier",
        ):
            with self.subTest(doc="restyle.md", token=token):
                self.assertIn(token, restyle_doc)

        review_doc = (REFERENCES / "review-prompt.md").read_text(encoding="utf-8")
        self.assertIn("[information-hierarchy.md](information-hierarchy.md)", review_doc)
        self.assertIn("[spacing-gestalt.md](spacing-gestalt.md)", review_doc)

        spacing_doc = (REFERENCES / "spacing-gestalt.md").read_text(encoding="utf-8")
        for token in (
            "[information-hierarchy.md](information-hierarchy.md)",
            "Surface Tier",
            "Focal Budget",
        ):
            with self.subTest(doc="spacing-gestalt.md", token=token):
                self.assertIn(token, spacing_doc)

        craft_doc = (REFERENCES / "craft-polish.md").read_text(encoding="utf-8")
        self.assertIn("[information-hierarchy.md](information-hierarchy.md)", craft_doc)
        for forbidden_gate in (r"\bDA9\b", r"\bDA10\b", r"\bDA11\b"):
            with self.subTest(doc="craft-polish.md", forbidden_gate=forbidden_gate):
                self.assertNotRegex(craft_doc, forbidden_gate)

    def test_da10_da11_registered_in_anti_slop_and_review_prompt_q9(self) -> None:
        anti_slop = (REFERENCES / "anti-slop.md").read_text(encoding="utf-8")
        gate_table_match = re.search(
            r"^## 3\. Gate table\n(?P<body>.*?)(?=^## |\Z)",
            anti_slop,
            re.MULTILINE | re.DOTALL,
        )
        self.assertIsNotNone(gate_table_match)
        assert gate_table_match is not None
        gate_table = gate_table_match.group("body")
        self.assertRegex(gate_table, r"(?m)^\|\s*DA10\s*\|\s*Reflex\s*\|\s*J\s*\|", "DA10 row missing")
        self.assertRegex(gate_table, r"(?m)^\|\s*DA11\s*\|\s*Reflex\s*\|\s*J\s*\|", "DA11 row missing")
        for token in (
            "[information-hierarchy.md](information-hierarchy.md)",
            "46a",
            "Explanation Chain",
        ):
            self.assertIn(token, gate_table)

        checklist_match = re.search(
            r"^## 6\. Judged checklist\n(?P<body>.*?)(?=^## |\Z)",
            anti_slop,
            re.MULTILINE | re.DOTALL,
        )
        self.assertIsNotNone(checklist_match)
        assert checklist_match is not None
        checklist = checklist_match.group("body")
        self.assertIn("- [ ] **DA10**", checklist)
        self.assertIn("- [ ] **DA11**", checklist)
        da10_idx = checklist.index("- [ ] **DA10**")
        da11_idx = checklist.index("- [ ] **DA11**")
        da10_block = checklist[da10_idx:da11_idx]
        da11_block = checklist[da11_idx:]
        for token in ("Focal Budget", "2a", "29", "F4", "[information-hierarchy.md](information-hierarchy.md)"):
            with self.subTest(da10_token=token):
                self.assertIn(token, da10_block)
        for token in ("Metric Context", "Explanation Chain", "46a", "3", "DA1", "DA3", "[information-hierarchy.md](information-hierarchy.md)"):
            with self.subTest(da11_token=token):
                self.assertIn(token, da11_block)

        review_doc = (REFERENCES / "review-prompt.md").read_text(encoding="utf-8")
        q9_match = re.search(r"^9\..*?(?=^10\.)", review_doc, re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(q9_match, "review-prompt.md must retain question 9")
        assert q9_match is not None
        q9_text = q9_match.group(0).lower()
        for token in ("focal budget", "metric context", "explanation chain", "46a"):
            with self.subTest(q9_token=token):
                self.assertIn(token, q9_text)

    def test_catalog_count_and_scene_bi_invariance(self) -> None:
        scene_bi = (CATALOG / "scenes" / "analytics" / "bi.md").read_bytes()
        first_party_bi = (CATALOG / "first-party" / "bi.md").read_bytes()
        self.assertEqual(scene_bi, first_party_bi)
        index = json.loads((CATALOG / "index.json").read_text(encoding="utf-8"))
        entries = index["entries"]
        self.assertGreaterEqual(len(entries), 206)
        visible = [e for e in entries if not e.get("superseded_by")]
        self.assertGreaterEqual(len(visible), 205)
        self.assertEqual([e["id"] for e in entries if e["kind"] == "scene"], ["scene:bi"])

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
