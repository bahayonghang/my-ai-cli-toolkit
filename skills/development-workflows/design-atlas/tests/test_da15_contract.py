#!/usr/bin/env python3
"""Contract tests for DA15 cross-engine governance judgement gate, hard-boundary isolation, and 4-stack native review prompt."""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

from _contract_helpers import (  # noqa: E402
    SKILL_ROOT,
    assert_clean_room_and_anti_doxxing,
    assert_files_utf8_lf_no_trailing_whitespace,
    inline_targets,
    section_body,
)

REFERENCES = SKILL_ROOT / "references"
ANTI_SLOP_DOC = REFERENCES / "anti-slop.md"
REVIEW_PROMPT_DOC = REFERENCES / "review-prompt.md"
CORE_DOC = REFERENCES / "design-system-core.md"
SHELL_DOC = REFERENCES / "desktop-shell-settings.md"
TAURI_DOC = REFERENCES / "implementation-tauri.md"
MACOS_DOC = REFERENCES / "implementation-macos.md"
NSH_DOC = REFERENCES / "implementation-nsh.md"
SLOP_CHECK_SCRIPT = SKILL_ROOT / "scripts" / "slop_check.mjs"
DA15_WAIVER_DIR = TESTS_DIR / "fixtures" / "slop" / "da15-waiver"

ALL_TOUCHED_FILES = (
    "references/anti-slop.md",
    "references/review-prompt.md",
    "scripts/slop_check.mjs",
    "tests/fixtures/slop/da15-waiver/DESIGN.md",
    "tests/fixtures/slop/da15-waiver/index.html",
    "tests/slop_check.test.mjs",
    "tests/test_da13_contract.py",
    "tests/test_da14_contract.py",
    "tests/test_da15_contract.py",
)

EXPECTED_DA1_TO_DA14 = (
    ("DA1", "House", "J"),
    ("DA2", "Floor", "J"),
    ("DA3", "Reflex", "J"),
    ("DA4", "Finish", "J"),
    ("DA5", "Reflex", "J"),
    ("DA6", "Reflex", "J"),
    ("DA7", "Floor", "J"),
    ("DA8", "Reflex", "J"),
    ("DA9", "Reflex", "J"),
    ("DA10", "Reflex", "J"),
    ("DA11", "Reflex", "J"),
    ("DA12", "Reflex", "J"),
    ("DA13", "Reflex", "J"),
    ("DA14", "Reflex", "J"),
)

PRESERVED_OWNERSHIP_GATES = (
    "`4`",
    "`19`",
    "`26a`",
    "`27`",
    "`30a`",
    "`40`",
    "`48`",
    "`54`",
    "`63`",
    "`67`",
    "`DA1`",
    "`DA2`",
    "`DA4`",
    "`DA8`",
    "`DA9`",
    "`DA10`",
    "`DA12`",
    "`DA13`",
    "`DA14`",
)


def extract_checklist_item(checklist: str, gate: str) -> str:
    match = re.search(
        rf"(?ms)^- \[ \] \*\*{re.escape(gate)}\*\*.*?(?=^- \[ \] \*\*|\Z)",
        checklist,
    )
    assert match is not None, f"Missing checklist item - [ ] **{gate}**"
    return match.group(0)


class DA15ContractTests(unittest.TestCase):
    def test_da15_registered_in_anti_slop_gate_table_and_preserves_da1_to_da14(self) -> None:
        anti_slop = ANTI_SLOP_DOC.read_text(encoding="utf-8")
        gate_table = section_body(anti_slop, "## 3. Gate table")

        for gate, tier, cls in EXPECTED_DA1_TO_DA14:
            with self.subTest(preserved_gate=gate):
                self.assertRegex(
                    gate_table,
                    rf"(?m)^\|\s*{gate}\s*\|\s*{tier}\s*\|\s*{cls}\s*\|",
                    f"Existing {gate} ({tier} / {cls}) row must remain untouched",
                )

        da15_row_match = re.search(r"(?m)^\|\s*DA15\s*\|\s*Reflex\s*\|\s*J\s*\|.*$", gate_table)
        self.assertIsNotNone(da15_row_match, "DA15 Reflex / J row missing from Gate table")
        assert da15_row_match is not None
        da15_row = da15_row_match.group(0)

        for token in (
            "[design-system-core.md](design-system-core.md)",
            "[desktop-shell-settings.md](desktop-shell-settings.md)",
            "[implementation-tauri.md](implementation-tauri.md)",
            "[implementation-gpui.md](implementation-gpui.md)",
            "[implementation-nsh.md](implementation-nsh.md)",
            "[sidebar-architecture.md](sidebar-architecture.md)",
            "[brand-boundary.md](brand-boundary.md)",
            # Dimension 1: UI Layer Boundary
            "UI Layer Boundary",
            "src/ui/",
            "nsh/base",
            "gpui-base",
            "Radix",
            "Base UI",
            "variant",
            "size",
            # Dimension 2: Desktop anti-Web-inertia & overlay/icon discipline
            "GPUI",
            "Tauri",
            "Swift/AppKit",
            "NSH",
            "cursor: pointer",
            "mailto:",
            "overscroll-behavior: none",
            "Escape",
            "▾",
            "✕",
            "No Double Padding",
            # Dimension 3: Context Economy
            "Context Economy",
            "Management",
            "管理",
            "Module",
            "模块",
            "Operation",
            "操作",
            "OK",
            "确定",
            "Delete",
            "删除",
            # Dimension 4: Accent-Masked Hierarchy & optical pass discipline + exemptions
            "Accent-Masked Hierarchy Check",
            "glassEffect",
            "backdrop-filter",
            "backdrop_blur",
            "Surface Wash",
            "<= 2",
            "0.85–1.0",
            # Hard boundaries
            "ADR-0005",
            "Track B",
            "<= 1",
            "60s",
            *PRESERVED_OWNERSHIP_GATES,
        ):
            with self.subTest(gate_table_token=token):
                self.assertIn(token, da15_row)

        # Manual DA15 Reflex waivers stay discretionary and never override hard boundaries.
        self.assertRegex(
            da15_row,
            r"(?i)discretionary.*(?:interaction|copy)|manual.*waiver.*discretionary",
            "DA15 Gate table row must restrict manual waivers to discretionary interaction/copy choices",
        )
        self.assertRegex(
            da15_row,
            r"(?i)(?:never|not)\s+(?:override|waive|bypass|cover).*Floor.*(?:licens|clean-room).*ADR-0005",
            "DA15 Gate table row must isolate Floor, license/clean-room, and ADR-0005 hard boundaries",
        )
        self.assertRegex(
            da15_row,
            r"(?i)exempt.*Surface Wash.*DA12.*implementation-tauri\.md",
            "DA15 Gate table row must explicitly exempt alpha Surface Wash, DA12 backing plates, and Tauri §5 overlays",
        )

        for boundary_re in (
            r"House\s+`?4`?",
            r"House\s+`?19`?",
            r"Floor\s+`?26a`?",
            r"Floor\s+`?27`?",
            r"House\s+`?30a`?",
            r"Floor\s+`?40`?",
            r"Floor\s+`?48`?",
            r"House\s+`?54`?",
            r"House\s+`?63`?",
            r"House\s+`?67`?",
            r"House\s+`?DA1`?",
            r"Floor\s+`?DA2`?",
            r"Finish\s+`?DA4`?",
            r"Reflex\s+`?DA8`?",
            r"Reflex\s+`?DA9`?",
            r"Reflex\s+`?DA10`?",
            r"Reflex\s+`?DA12`?",
            r"Reflex\s+`?DA13`?",
            r"Reflex\s+`?DA14`?",
        ):
            with self.subTest(ownership_tier=boundary_re):
                self.assertRegex(da15_row, boundary_re)

    def _assert_da15_checklist_item(self, checklist: str, *, use_subtests: bool = True) -> str:
        da15_block = extract_checklist_item(checklist, "DA15")
        self.assertNotIn("- [ ] **DA16**", da15_block)

        for token in (
            "[design-system-core.md](design-system-core.md)",
            "[desktop-shell-settings.md](desktop-shell-settings.md)",
            "[implementation-tauri.md](implementation-tauri.md)",
            "[implementation-nsh.md](implementation-nsh.md)",
            "[sidebar-architecture.md](sidebar-architecture.md)",
            "[brand-boundary.md](brand-boundary.md)",
            "`pass` / `fail` / `fixed` / `n/a` / `unverified`",
            "UI Layer Boundary",
            "src/ui/",
            "nsh/base",
            "gpui-base",
            "Radix",
            "Base UI",
            "cursor: pointer",
            "mailto:",
            "overscroll-behavior: none",
            "Escape",
            "▾",
            "✕",
            "No Double Padding",
            "Context Economy",
            "Management",
            "管理",
            "Module",
            "模块",
            "Operation",
            "操作",
            "OK",
            "确定",
            "Delete",
            "删除",
            "Accent-Masked Hierarchy Check",
            "glassEffect",
            "backdrop-filter",
            "backdrop_blur",
            "Surface Wash",
            "<= 2",
            "0.85–1.0",
            "ADR-0005",
            "Track B",
            *PRESERVED_OWNERSHIP_GATES,
        ):
            if use_subtests:
                with self.subTest(checklist_token=token):
                    self.assertIn(token, da15_block)
            else:
                self.assertIn(token, da15_block)

        # Paired valid (`pass`) vs violating (`fail`) glass/blur contrast examples.
        self.assertRegex(
            da15_block,
            r"(?is)valid.*`pass`.*Surface Wash.*0\.85–1\.0.*implementation-tauri\.md",
            "DA15 judged checklist must include explicit valid (`pass`) optical examples covering Surface Wash, DA12 plates, and Tauri §5 overlays",
        )
        self.assertRegex(
            da15_block,
            r"(?is)violat.*`fail`.*glassEffect.*glassEffect.*backdrop-filter.*backdrop_blur",
            "DA15 judged checklist must include explicit violating (`fail`) optical examples for nested glassEffect, stacked backdrop-filter, and fake backdrop_blur veil",
        )
        # Hard-boundary waiver counter-example.
        self.assertRegex(
            da15_block,
            r"(?is)counter-example.*(?:waive|waiver).*DA15.*Floor.*(?:licens|clean-room).*ADR-0005.*Track B.*`fail`",
            "DA15 judged checklist must include an explicit counter-example where a valid DA15 waiver still grades `fail` on Floor, license/clean-room, ADR-0005, or Track B breaches",
        )
        return da15_block

    def test_da15_registered_in_anti_slop_judged_checklist_with_optical_examples_and_counter_example(self) -> None:
        anti_slop = ANTI_SLOP_DOC.read_text(encoding="utf-8")
        checklist = section_body(anti_slop, "## 6. Judged checklist")

        for gate, _tier, _cls in EXPECTED_DA1_TO_DA14:
            with self.subTest(preserved_checklist=gate):
                self.assertIn(f"- [ ] **{gate}**", checklist)

        self.assertIn("- [ ] **DA15**", checklist)
        self._assert_da15_checklist_item(checklist)

    def test_da15_checklist_slicing_stops_before_next_item(self) -> None:
        anti_slop = ANTI_SLOP_DOC.read_text(encoding="utf-8")
        checklist = section_body(anti_slop, "## 6. Judged checklist")
        da15_block = extract_checklist_item(checklist, "DA15")
        mutated = checklist.replace(
            da15_block,
            da15_block.replace("Accent-Masked Hierarchy Check", ""),
            1,
        )
        mutated += "\n- [ ] **DA16** Accent-Masked Hierarchy Check trailing decoy.\n"
        with self.assertRaises(AssertionError):
            self._assert_da15_checklist_item(mutated, use_subtests=False)

    def test_review_prompt_integrates_da15_and_splits_native_q7_q9_across_four_stacks(self) -> None:
        review_doc = REVIEW_PROMPT_DOC.read_text(encoding="utf-8")
        for doc in (CORE_DOC, SHELL_DOC, TAURI_DOC, MACOS_DOC, NSH_DOC):
            self.assertTrue(doc.is_file(), f"Missing reference file {doc.name}")

        # Header before ## Prompt links cross-engine governance & stack adapters.
        header = review_doc[: review_doc.index("## Prompt")]
        header_targets = [t for t in inline_targets(header) if "://" not in t]
        resolved_header = {(REVIEW_PROMPT_DOC.parent / t).resolve() for t in header_targets}
        for doc in (CORE_DOC, SHELL_DOC, TAURI_DOC, MACOS_DOC, NSH_DOC):
            with self.subTest(header_link=doc.name):
                self.assertIn(doc.resolve(), resolved_header)

        prompt_sec = section_body(review_doc, "## Prompt")

        # Preserve exact question numbering 1..10.
        prompt_questions = [int(n) for n in re.findall(r"(?m)^(\d+)\.\s+", prompt_sec)]
        self.assertEqual(
            prompt_questions,
            list(range(1, 11)),
            f"review-prompt.md ## Prompt must preserve exact question numbering 1..10, got {prompt_questions}",
        )

        # Opening hard-boundary statement includes DA15 and GPUI no-local-element-blur.
        opening = prompt_sec[: prompt_sec.index("First screen")]
        for token in ("DA15", "DA14", "DA13", "ADR-0005", "Track B", "Floor"):
            with self.subTest(opening_token=token):
                self.assertIn(token, opening)
        self.assertRegex(
            opening,
            r"(?is)DA15.*(?:remains\s+a\s+fault|still\s+a\s+fault)",
            "Opening hard-boundary statement must include DA15 among waivers that never clear hard boundaries",
        )

        # Q8 weaves Context Economy checks.
        q8_match = re.search(r"^8\..*?(?=^9\.)", prompt_sec, re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(q8_match, "review-prompt.md must retain question 8")
        assert q8_match is not None
        q8_text = q8_match.group(0)
        for token in (
            "Context Economy",
            "Management",
            "管理",
            "Module",
            "模块",
            "Operation",
            "操作",
            "OK",
            "确定",
            "Delete",
            "删除",
            "lexicon",
        ):
            with self.subTest(q8_token=token):
                self.assertIn(token, q8_text)

        # Q9 weaves UI Layer Boundary, desktop anti-Web-inertia, Accent-Masked Hierarchy Check, and optical blur discipline.
        q9_match = re.search(r"^9\..*?(?=^10\.)", prompt_sec, re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(q9_match, "review-prompt.md must retain question 9")
        assert q9_match is not None
        q9_text = q9_match.group(0)
        for token in (
            "UI Layer Boundary",
            "src/ui/",
            "nsh/base",
            "gpui-base",
            "cursor: pointer",
            "overscroll-behavior: none",
            "Escape",
            "▾",
            "✕",
            "No Double Padding",
            "Accent-Masked Hierarchy Check",
            "glassEffect",
            "backdrop_blur",
            "Surface Wash",
            "DA15",
        ):
            with self.subTest(q9_da15_token=token):
                self.assertIn(token, q9_text)

        # Answer format preserves verdict, <= 5 issues, and optional Unverified line.
        answer_fmt = prompt_sec[prompt_sec.index("Answer format"):]
        for token in ("ship", "fix", "rebuild", "at most five issues", "Unverified:"):
            with self.subTest(answer_format_token=token):
                self.assertIn(token, answer_fmt)

        # Native window variant preserves Q11 + dual-track GPUI AND splits Q7 and Q9 across all 4 stacks.
        native_sec = section_body(review_doc, "## Native window variant")
        self.assertIn("Add question 11:", native_sec)

        q7_native_match = re.search(
            r"In question 7.*?(?=\n\s*-\s*In question 9)",
            native_sec,
            re.DOTALL,
        )
        self.assertIsNotNone(q7_native_match, "Native window variant must contain an In question 7 clause")
        assert q7_native_match is not None
        q7_native = q7_native_match.group(0)

        for token in (
            "GPUI",
            "FontFallbacks",
            "DirectWrite",
            "400",
            "600",
            "500",
            "DA11",
            "Tauri",
            "Orphan-Unit Binding",
            "clamp()",
            "WKWebView",
            "Swift/AppKit",
            "NSFont",
            "NSH",
            "<Text>",
            "Unverified",
        ):
            with self.subTest(native_q7_token=token):
                self.assertIn(token, q7_native)

        self.assertRegex(
            q7_native,
            r"(?is)Tauri.*(?:keep|retain).*WebView.*clamp\(\).*Orphan-Unit Binding",
            "Native variant Q7 Tauri branch must keep WebView CSS typography and CJK Orphan-Unit Binding checks",
        )
        self.assertRegex(
            q7_native,
            r"(?is)Swift/AppKit.*skip.*Web.*GPUI.*(?:FontFallbacks|set_rem_size)",
            "Native variant Q7 Swift/AppKit branch must skip non-applicable Web CSS and GPUI-only checks",
        )
        self.assertRegex(
            q7_native,
            r"(?is)NSH.*skip.*Web.*GPUI.*(?:FontFallbacks|set_rem_size)",
            "Native variant Q7 NSH branch must skip non-applicable Web CSS and GPUI-only checks",
        )

        q9_native_match = re.search(
            r"In question 9.*?(?=\n\s*-\s*Add question 11:)",
            native_sec,
            re.DOTALL,
        )
        self.assertIsNotNone(q9_native_match, "Native window variant must contain an In question 9 clause")
        assert q9_native_match is not None
        q9_native = q9_native_match.group(0)

        for token in (
            # GPUI branch
            "GPUI",
            "reduce_motion",
            "with_spring",
            "Presence",
            "ADR-0005",
            "Track B",
            "FontFallbacks",
            "set_rem_size",
            "DA11",
            "400",
            "600",
            # Tauri branch (keeps WebView CSS/WOFF2/MotionConfig + host/WKWebView + DA15)
            "Tauri",
            "200 KB",
            "WOFF2",
            "MotionConfig",
            "WKWebView",
            "window.confirm",
            "overscroll-behavior: none",
            # Swift/AppKit branch
            "Swift/AppKit",
            "NSGlassEffectView",
            "NSVisualEffectView",
            "ScreenCaptureKit",
            # NSH branch
            "NSH",
            "nsh/base",
            "src/ui/",
            "props",
            "<Text>",
            "window.backdrop",
            "glassEffect",
            "PointerEvents::None",
            "nsh test",
            # Cross-stack DA15 & Unverified
            "DA15",
            "Unverified",
        ):
            with self.subTest(native_q9_token=token):
                self.assertIn(token, q9_native)

        # Ensure Tauri explicitly keeps WebView checks while Swift/AppKit and NSH skip non-applicable Web/GPUI rules.
        self.assertRegex(
            q9_native,
            r"(?is)Tauri.*(?:keep|retain).*WebView.*200 KB.*WOFF2.*MotionConfig",
            "Native variant Q9 Tauri branch must explicitly keep WebView <= 200 KB WOFF2 and JS MotionConfig checks",
        )
        self.assertRegex(
            q9_native,
            r"(?is)Swift/AppKit.*skip.*(?:Web|GPUI).*(?:FontFallbacks|set_rem_size)",
            "Native variant Q9 Swift/AppKit branch must skip non-applicable Web CSS and GPUI-only checks",
        )
        self.assertRegex(
            q9_native,
            r"(?is)NSH.*skip.*(?:Web|GPUI).*(?:FontFallbacks|set_rem_size)",
            "Native variant Q9 NSH branch must skip non-applicable Web CSS and GPUI-only checks",
        )

    def test_local_links_in_anti_slop_and_review_prompt_resolve_inside_skill(self) -> None:
        for path in (ANTI_SLOP_DOC, REVIEW_PROMPT_DOC):
            text = path.read_text(encoding="utf-8")
            local_targets = [t for t in inline_targets(text) if "://" not in t]
            self.assertTrue(local_targets, f"{path.name} should contain local cross-links")
            for target in local_targets:
                with self.subTest(file=path.name, target=target):
                    resolved = (path.parent / target).resolve()
                    self.assertTrue(
                        resolved.is_relative_to(SKILL_ROOT.resolve()),
                        f"{path.name}: link escapes SKILL_ROOT: {target}",
                    )
                    self.assertTrue(resolved.is_file(), f"{path.name}: broken local link: {target}")

    def test_slop_check_registry_and_da15_waiver_fixture_exist(self) -> None:
        src = SLOP_CHECK_SCRIPT.read_text(encoding="utf-8")
        self.assertIn("'DA15': 'reflex'", src)
        self.assertIn("'DA15': 'J'", src)
        design_path = DA15_WAIVER_DIR / "DESIGN.md"
        html_path = DA15_WAIVER_DIR / "index.html"
        self.assertTrue(design_path.is_file())
        self.assertTrue(html_path.is_file())
        design_text = design_path.read_text(encoding="utf-8")
        waivers = [line for line in design_text.splitlines() if re.match(r"^-\s+waive\b", line.strip())]
        self.assertLessEqual(len(waivers), 3, "da15-waiver DESIGN.md must keep total waivers <= 3")
        self.assertTrue(any(re.match(r"^-\s+waive\s+DA15\b", w.strip()) for w in waivers))
        self.assertTrue(any(re.match(r"^-\s+waive\s+26a\b", w.strip()) for w in waivers))
        self.assertTrue(any(re.match(r"^-\s+waive\s+40\b", w.strip()) for w in waivers))

    def test_touched_files_are_utf8_lf_without_trailing_whitespace_and_clean_room_holds(self) -> None:
        assert_files_utf8_lf_no_trailing_whitespace(
            self,
            ALL_TOUCHED_FILES,
            check_bare_catalog_path_in_md=True,
        )
        assert_clean_room_and_anti_doxxing(self)


if __name__ == "__main__":
    unittest.main()
