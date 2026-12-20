#!/usr/bin/env python3
"""Contract tests for references/sidebar-architecture.md, ADR-0008, glossary terms, and 0.17.0 pointers."""

from __future__ import annotations

import hashlib
import json
import os
import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parents[2]
REFERENCES = SKILL_ROOT / "references"
CATALOG = SKILL_ROOT / "assets" / "catalog"
SIDEBAR_DOC = REFERENCES / "sidebar-architecture.md"
ADR_0008_PATH = REPO_ROOT / "docs" / "adr" / "0008-workbench-sidebar-architecture-and-da12-gate.md"
GLOSSARY_PATH = REPO_ROOT / "GLOSSARY.md"

POINTER_REFERENCES = (
    "references/desktop-shell-settings.md",
    "references/desktop-materials.md",
    "references/information-hierarchy.md",
    "references/spacing-gestalt.md",
    "references/design-system-core.md",
    "references/implementation.md",
    "references/restyle.md",
    "references/review-prompt.md",
)

ALL_TOUCHED_DOCS = (
    "references/sidebar-architecture.md",
    *POINTER_REFERENCES,
)

ALL_TOUCHED_FILES = (
    *ALL_TOUCHED_DOCS,
    "tests/test_sidebar_architecture_contract.py",
)

# Exact SHA-256 baseline digests captured from the 0.16.0 release catalog (pinned LF via .gitattributes).
BASELINE_INDEX_SHA256 = "fbc584fab9406f4246a4888dac8aa8e114fa2f89ed974f8c02829672346cfe71"
BASELINE_ALL_ENTRIES_MANIFEST_SHA256 = "65548a79666db268ff5876108406671827e62a354092bfa8c60aa4d274872732"
BASELINE_FIRST_PARTY_MANIFEST_SHA256 = "32f3696d4188cd5c22f38ae8cd717ad013442e590458ff07349a415d20302422"
BASELINE_OVERLAYS_MANIFEST_SHA256 = "13435e574f4bdd7becc5d3667beaf3b36022aabd29808724fa24763aeb1e884c"
BASELINE_ALL_CATALOG_MANIFEST_SHA256 = "ca6be31d1e088d748e70cfc28f937a08512c90fa5f54040ddba13e62e3f7c31c"
BASELINE_KEY_FILES_SHA256 = {
    "index.json": BASELINE_INDEX_SHA256,
    "overlays/dedup.json": "24152c98f1d364c152657a2faeb0b91b0e1fac3fce231de75cd301c8e8016d96",
    "overlays/routing.json": "0323ef8bfefc6b18aadfd078477b80ee54d4e7e5b89196ecf2a0d4c7d7d1615c",
    "overlays/palettes.json": "d4fa5898e93925d569bb3930e5c8a549b5a096e91eb13e7e304181612b647bba",
    "styles/airy-glass.md": "07706fc3912f0830e03e719aefc25bdf40de3b6bddcd1ac119f637940378ad0d",
    "styles/native-glass.md": "2c499b7e8feb69c4168d4cf1ae97e24e6b587b9a59712d71ec20cd738ff67062",
    "styles/riso.md": "5eb019f5518294d588e3be67492a5dbd8b702f3e1da2a6c7483341467441c67a",
    "scenes/analytics/bi.md": "1fd9f35a9cc36d6edbab2bcfdd0f1dad788154da130a2afb762e44470aa0b6f3",
}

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


def manifest_sha256(paths: list[Path], base: Path) -> str:
    h = hashlib.sha256()
    for p in sorted(paths):
        rel = p.relative_to(base).as_posix()
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        h.update(f"{rel}\0{digest}\n".encode("utf-8"))
    return h.hexdigest()


class SidebarArchitectureContractTests(unittest.TestCase):
    def test_glossary_and_adr_0008_lock_domain_baseline(self) -> None:
        glossary = GLOSSARY_PATH.read_text(encoding="utf-8")
        for term in (
            "Workbench Sidebar Anatomy",
            "Ballast Widget",
            "Badge-Count Decoupling",
            "Translucent Rail Wash",
        ):
            with self.subTest(glossary_term=term):
                self.assertIn(f"**{term}**:", glossary)

        self.assertTrue(ADR_0008_PATH.is_file(), "docs/adr/0008-*.md must exist")
        adr8 = ADR_0008_PATH.read_text(encoding="utf-8")
        for token in (
            "status: accepted",
            "0.17.0",
            "references/sidebar-architecture.md",
            "DA12",
            "Reflex",
            "33",
            "205",
            "206",
            "style:riso",
            "64",
            "67",
            "Never Copy",
            "Workbench Sidebar Anatomy",
            "Ballast Widget",
            "Badge-Count Decoupling",
            "Translucent Rail Wash",
        ):
            with self.subTest(adr8_token=token):
                self.assertIn(token, adr8)

    def test_sidebar_doc_exists_and_is_reachable_from_all_eight_references(self) -> None:
        self.assertTrue(
            SIDEBAR_DOC.is_file(),
            "references/sidebar-architecture.md must exist",
        )
        for relative in POINTER_REFERENCES:
            with self.subTest(relative=relative):
                path = SKILL_ROOT / relative
                text = path.read_text(encoding="utf-8")
                targets = inline_targets(text)
                resolved = {(path.parent / target).resolve() for target in targets if "://" not in target}
                self.assertIn(
                    SIDEBAR_DOC.resolve(),
                    resolved,
                    f"{relative} must link [sidebar-architecture.md](sidebar-architecture.md)",
                )

    def test_local_links_in_sidebar_doc_and_pointer_references_resolve_inside_skill(self) -> None:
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

    def test_sidebar_doc_covers_anatomy_regimes_fixes_degradation_patterns_never_copy_and_sources(self) -> None:
        text = SIDEBAR_DOC.read_text(encoding="utf-8")

        for token in (
            # Core terminology & four-zone anatomy
            "Workbench Sidebar Anatomy",
            "Ballast Widget",
            "Badge-Count Decoupling",
            "Translucent Rail Wash",
            "0` or `1",
            "3–6",
            "overflow-y: auto",
            "min-height: 0",
            "720–900px",
            "1px",
            "tabular-nums",
            # Sparse sidebar & Selun clean-room observation
            "Selun",
            "46a",
            # Regime A: native System Backdrop & Settings coexistence + breakpoint examples
            "style:native-glass",
            "System Backdrop",
            "232px",
            "232–264px",
            "<= 760px",
            "52–56px",
            "aria-label",
            "3px",
            # Regime B: floating-island geometry separated from platform rendering capabilities
            "8–12px",
            "16–20px",
            "NSGlassEffectView",
            "hasShadow = false",
            "Surface Wash",
            "Liquid Control",
            "HyperGlass",
            "Optical Lens",
            "14px",
            "140ms",
            "70ms",
            "Rest",
            "Moving",
            "Settling",
            "0.40–0.70",
            "0.12",
            "reduce_motion",
            # Regime C: airy-glass & general CSS backdrop-filter
            "style:airy-glass",
            "Synthesized Glass",
            ">= 2",
            ">= 16px",
            "<= 6",
            "backdrop-filter",
            "0.76–0.84",
            "0.76–0.86",
            "prefers-reduced-transparency",
            "prefers-contrast",
            # Five translucent failure fixes & unified degradation precedence
            "<= 2",
            "inset 0 1px 0",
            "4.5:1",
            "0.20–0.28",
            "control-edge",
            "3.0:1",
            "0.85–1.0",
            "0.90",
            "Solid",
            "alpha == 1.0",
            "#000000",
            "build >= 22621",
            "topmost = false",
            "ADR-0005",
            "Mica",
            # Domain-optional patterns & Never Copy + Gate 64/67 non-conflict
            "16:9",
            "Never Copy",
            "1:3",
            "image-to-ui-skill",
            # Cross-links, CLI placeholder, ADR-0008 & clean-room precedents
            "[desktop-shell-settings.md](desktop-shell-settings.md)",
            "[desktop-materials.md](desktop-materials.md)",
            "[information-hierarchy.md](information-hierarchy.md)",
            "[spacing-gestalt.md](spacing-gestalt.md)",
            "[anti-slop.md](anti-slop.md)",
            "<skill-dir>/scripts/design_catalog.py",
            "py -3",
            "ADR-0008",
            "@LawrenceW_Zen",
            "@dobroslav_dev",
            "Quire",
            "Voxwell",
            "Splice",
            "Roster",
            "Pulse",
            "Criterion",
            "Accord",
            "Parcel",
            "Atrium",
            "Tempo",
            "rating evidence unavailable",
            "github/awesome-copilot@macos-golden-gate-design",
            "dembrandt/dembrandt-skills@app-shell",
            "MengTo/Skills@glass-dark-ui",
            "fengshao1227/ccg-workflow@liquid-glass",
            "thedaviddias/ux-patterns-for-developers@sidebar",
            "NOASSERTION",
            "missing evidence",
        ):
            with self.subTest(token=token):
                self.assertIn(token, text)

        # Breakpoint examples on both sides of 760px (> 760px expanded and <= 760px collapsed).
        self.assertRegex(text, r"(?:960px|1024px|1280px)")
        self.assertRegex(text, r"(?:720px|680px|640px)")

        # Every core rule section pairs Do and Don't.
        do_count = len(re.findall(r"\*\*Do:\*\*", text))
        dont_count = len(re.findall(r"\*\*Don't:\*\*", text))
        self.assertGreaterEqual(do_count, 7, f"Expected >= 7 **Do:** anchors, got {do_count}")
        self.assertEqual(do_count, dont_count, "Every **Do:** must pair with a **Don't:**")

        # Existing gate owners preserved without redefinition.
        for gate_pattern in (
            r"\bGate\s*`?4`?\b|\bGates?\b[^.\n]*`?4`?",
            r"\b40\b",
            r"\b46a\b",
            r"\b49a\b",
            r"\b64\b",
            r"\b67\b",
            r"\bDA4\b",
            r"\bDA8\b",
            r"\bDA9\b",
            r"\bDA10\b",
            r"\bF4\b",
        ):
            with self.subTest(gate_pattern=gate_pattern):
                self.assertRegex(text, gate_pattern)

        for bad_re in UNANCHORED_HYPE_PATTERNS:
            with self.subTest(hype=bad_re.pattern):
                self.assertIsNone(bad_re.search(text))

    def test_no_bare_scripts_design_catalog_path_in_touched_references(self) -> None:
        bare_re = re.compile(r"(?<!<skill-dir>/)scripts/design_catalog\.py")
        for relative in ALL_TOUCHED_DOCS:
            with self.subTest(file=relative):
                text = (SKILL_ROOT / relative).read_text(encoding="utf-8")
                self.assertIsNone(
                    bare_re.search(text),
                    f"{relative} must use <skill-dir>/scripts/design_catalog.py placeholder",
                )

    def test_pointer_references_preserve_locked_contracts_and_add_sidebar_pointers(self) -> None:
        impl_doc = (REFERENCES / "implementation.md").read_text(encoding="utf-8")
        self.assertNotIn("gpui-windows.md", impl_doc)
        self.assertIn("[sidebar-architecture.md](sidebar-architecture.md)", impl_doc)

        restyle_doc = (REFERENCES / "restyle.md").read_text(encoding="utf-8")
        self.assertIn("[sidebar-architecture.md](sidebar-architecture.md)", restyle_doc)

        review_doc = (REFERENCES / "review-prompt.md").read_text(encoding="utf-8")
        self.assertIn("[sidebar-architecture.md](sidebar-architecture.md)", review_doc)

        for rel in (
            "desktop-shell-settings.md",
            "desktop-materials.md",
            "information-hierarchy.md",
            "spacing-gestalt.md",
            "design-system-core.md",
        ):
            with self.subTest(doc=rel):
                self.assertIn("[sidebar-architecture.md](sidebar-architecture.md)", (REFERENCES / rel).read_text(encoding="utf-8"))

    def test_da12_registered_in_anti_slop_and_review_prompt_q9(self) -> None:
        anti_slop = (REFERENCES / "anti-slop.md").read_text(encoding="utf-8")
        gate_table_match = re.search(
            r"^## 3\. Gate table\n(?P<body>.*?)(?=^## |\Z)",
            anti_slop,
            re.MULTILINE | re.DOTALL,
        )
        self.assertIsNotNone(gate_table_match)
        assert gate_table_match is not None
        gate_table = gate_table_match.group("body")
        da12_row_match = re.search(r"(?m)^\|\s*DA12\s*\|\s*Reflex\s*\|\s*J\s*\|.*$", gate_table)
        self.assertIsNotNone(da12_row_match, "DA12 Reflex / J row missing from Gate table")
        assert da12_row_match is not None
        da12_row = da12_row_match.group(0)
        for token in (
            "[sidebar-architecture.md](sidebar-architecture.md)",
            "0` or `1",
            "0.85–1.0",
            "0.90",
            "alpha == 1.0",
            "3px",
            "Optical Lens",
            "Mica",
            "ADR-0005",
            "desktop-materials.md",
            "46a",
            "49a",
            "64",
            "67",
            "DA4",
            "DA8",
            "DA9",
            "DA10",
            "F4",
        ):
            with self.subTest(gate_table_token=token):
                self.assertIn(token, da12_row)

        checklist_match = re.search(
            r"^## 6\. Judged checklist\n(?P<body>.*?)(?=^## |\Z)",
            anti_slop,
            re.MULTILINE | re.DOTALL,
        )
        self.assertIsNotNone(checklist_match)
        assert checklist_match is not None
        checklist = checklist_match.group("body")
        self.assertIn("- [ ] **DA12**", checklist)
        da12_block = checklist[checklist.index("- [ ] **DA12**"):]
        for token in (
            "Workbench Sidebar Anatomy",
            "Badge-Count Decoupling",
            "Ballast Widget",
            "0` or `1",
            "overflow-y: auto",
            "3px",
            "Optical Lens",
            "0.85–1.0",
            "0.90",
            "alpha == 1.0",
            "Mica",
            "ADR-0005",
            "[sidebar-architecture.md](sidebar-architecture.md)",
            "`pass` / `fail` / `fixed` / `n/a` / `unverified`",
            "40",
            "46a",
            "49a",
            "64",
            "67",
            "DA4",
            "DA8",
            "DA9",
            "DA10",
        ):
            with self.subTest(da12_checklist_token=token):
                self.assertIn(token, da12_block)

        review_doc = (REFERENCES / "review-prompt.md").read_text(encoding="utf-8")
        q9_match = re.search(r"^9\..*?(?=^10\.)", review_doc, re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(q9_match, "review-prompt.md must retain question 9")
        assert q9_match is not None
        q9_text = q9_match.group(0).lower()
        for token in (
            "sidebar",
            "scroll",
            "badge-count decoupling",
            "translucent",
            "3px",
            "0.85",
        ):
            with self.subTest(q9_token=token):
                self.assertIn(token, q9_text)

    def test_catalog_count_and_byte_invariance_against_release_baseline(self) -> None:
        index_path = CATALOG / "index.json"
        index = json.loads(index_path.read_text(encoding="utf-8"))
        entries = index["entries"]
        self.assertEqual(len(entries), 206)
        visible = [e for e in entries if not e.get("superseded_by")]
        self.assertEqual(len(visible), 205)
        superseded = [e["id"] for e in entries if e.get("superseded_by")]
        self.assertEqual(superseded, ["style:riso"])

        for rel, expected_sha in BASELINE_KEY_FILES_SHA256.items():
            with self.subTest(catalog_file=rel):
                actual = hashlib.sha256((CATALOG / rel).read_bytes()).hexdigest()
                self.assertEqual(actual, expected_sha, f"assets/catalog/{rel} bytes changed")

        entry_paths = [CATALOG / e["path"] for e in entries]
        fp_paths = list((CATALOG / "first-party").glob("*.md"))
        overlay_paths = list((CATALOG / "overlays").glob("*.json"))
        all_files = [p for p in CATALOG.rglob("*") if p.is_file()]

        self.assertEqual(len(entry_paths), 206)
        self.assertEqual(len(fp_paths), 5)
        self.assertEqual(len(overlay_paths), 3)
        self.assertEqual(len(all_files), 225)

        self.assertEqual(
            manifest_sha256(entry_paths, CATALOG),
            BASELINE_ALL_ENTRIES_MANIFEST_SHA256,
            "One or more catalog entry files changed bytes",
        )
        self.assertEqual(
            manifest_sha256(fp_paths, CATALOG),
            BASELINE_FIRST_PARTY_MANIFEST_SHA256,
            "One or more first-party catalog files changed bytes",
        )
        self.assertEqual(
            manifest_sha256(overlay_paths, CATALOG),
            BASELINE_OVERLAYS_MANIFEST_SHA256,
            "One or more catalog overlay files changed bytes",
        )
        self.assertEqual(
            manifest_sha256(all_files, CATALOG),
            BASELINE_ALL_CATALOG_MANIFEST_SHA256,
            "One or more files under assets/catalog/ changed bytes",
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
