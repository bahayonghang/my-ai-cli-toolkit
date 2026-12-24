#!/usr/bin/env python3
"""Contract tests for DA14 typography judgement gate, hard-boundary isolation, and narrowed stack-split review prompt."""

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
TYPOGRAPHY_DOC = REFERENCES / "typography-system.md"
SLOP_CHECK_SCRIPT = SKILL_ROOT / "scripts" / "slop_check.mjs"
DA14_WAIVER_DIR = TESTS_DIR / "fixtures" / "slop" / "da14-waiver"

ALL_TOUCHED_FILES = (
    "references/anti-slop.md",
    "references/review-prompt.md",
    "scripts/slop_check.mjs",
    "tests/fixtures/slop/da14-waiver/DESIGN.md",
    "tests/fixtures/slop/da14-waiver/index.html",
    "tests/slop_check.test.mjs",
    "tests/test_da14_contract.py",
)

EXPECTED_DA1_TO_DA13 = (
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
)

PRESERVED_OWNERSHIP_GATES = (
    "`1`",
    "`19`",
    "`37`",
    "`38i`",
    "`38iii`",
    "`40`",
    "`48`",
    "`49a`",
    "`50`",
    "`54`",
    "`55a`",
    "`63`",
    "`64`",
    "`67`",
    "`F21`",
    "`F23`",
    "`F26`",
    "`DA2`",
    "`DA3`",
    "`DA7`",
    "`DA11`",
)


def extract_checklist_item(checklist: str, gate: str) -> str:
    match = re.search(
        rf"(?ms)^- \[ \] \*\*{re.escape(gate)}\*\*.*?(?=^- \[ \] \*\*|\Z)",
        checklist,
    )
    assert match is not None, f"Missing checklist item - [ ] **{gate}**"
    return match.group(0)


class DA14ContractTests(unittest.TestCase):
    def test_da14_registered_in_anti_slop_gate_table_and_preserves_da1_to_da13(self) -> None:
        anti_slop = ANTI_SLOP_DOC.read_text(encoding="utf-8")
        gate_table = section_body(anti_slop, "## 3. Gate table")

        for gate, tier, cls in EXPECTED_DA1_TO_DA13:
            with self.subTest(preserved_gate=gate):
                self.assertRegex(
                    gate_table,
                    rf"(?m)^\|\s*{gate}\s*\|\s*{tier}\s*\|\s*{cls}\s*\|",
                    f"Existing {gate} ({tier} / {cls}) row must remain untouched",
                )

        da14_row_match = re.search(r"(?m)^\|\s*DA14\s*\|\s*Reflex\s*\|\s*J\s*\|.*$", gate_table)
        self.assertIsNotNone(da14_row_match, "DA14 Reflex / J row missing from Gate table")
        assert da14_row_match is not None
        da14_row = da14_row_match.group(0)

        for token in (
            "[typography-system.md](typography-system.md)",
            "[brand-boundary.md](brand-boundary.md)",
            "[gpui-windows.md](gpui-windows.md)",
            "Modular Type Scale",
            "<= 4",
            "Design Contract",
            "Fluid Convergence Guard",
            "clamp()",
            "vw",
            ">= 1.4",
            ">= 3",
            "1.1–1.25",
            "1.2",
            "WCAG 1.4.12",
            "1.5",
            "< 18px",
            "100–300",
            "font-synthesis",
            "font-variation-settings",
            "font-feature-settings",
            "tabular-nums",
            "<input>",
            "16px",
            "<= 200 KB",
            "1 KB = 1024 B",
            "> 200 KB",
            "swap",
            "user-select: none",
            "Orphan-Unit Binding",
            "390",
            "320px",
            "word-break: keep-all",
            "<br>",
            "min-inline-size: 0",
            "DirectWrite",
            "NORMAL (400)",
            "SEMIBOLD (600)",
            "500",
            *PRESERVED_OWNERSHIP_GATES,
        ):
            with self.subTest(gate_table_token=token):
                self.assertIn(token, da14_row)

        # TKR-11: New-build scale/<=4 defaults vs declared contract violation or convergence/collapse defect.
        self.assertRegex(
            da14_row,
            r"(?i)new-build\s+default.*(?:contradict|violat|break).*Design Contract|Design Contract.*Fluid Convergence Guard",
            "DA14 Gate table row must separate new-build scale defaults from declared contract or convergence failures",
        )
        # TKR-05: Distinguish 1.2 two-line heading pass vs 1.2 three-line card description fail.
        self.assertRegex(
            da14_row,
            r"(?i)1\.2.*(?:2-line|two-line).*heading.*(?:pass|compliant).*1\.2.*(?:3-line|three-line).*(?:card|description).*(?:fail|violat)",
            "DA14 Gate table row must contrast a compliant 1.2 two-line heading against a failing 1.2 three-line card description",
        )
        # TKR-04: Windows GPUI dark-mode DA11 headline metric must remain NORMAL (400), never bumped to 600.
        self.assertRegex(
            da14_row,
            r"(?i)Windows GPUI.*DA11.*NORMAL \(400\).*(?:never|not).*600",
            "DA14 Gate table row must hold Windows GPUI dark-mode DA11 metrics at NORMAL (400) and ban bumping to 600",
        )
        # Manual DA14 Reflex waivers must stay discretionary and never override hard boundaries.
        self.assertRegex(
            da14_row,
            r"(?i)discretionary.*typography|manual.*waiver.*discretionary",
            "DA14 Gate table row must restrict manual waivers to discretionary typography choices",
        )
        self.assertRegex(
            da14_row,
            r"(?i)(?:never|not)\s+(?:override|waive|bypass|cover).*(?:commercial|licens)",
            "DA14 Gate table row must state independent hard boundaries cannot be waived via DA14",
        )
        for boundary_re in (
            r"Reflex\s+`?1`?",
            r"House\s+`?19`?",
            r"Reflex\s+`?37`?",
            r"Floor\s+`?38i`?",
            r"Reflex\s+`?38iii`?",
            r"Floor\s+`?40`?",
            r"Floor\s+`?48`?",
            r"Floor\s+`?49a`?",
            r"Floor\s+`?50`?",
            r"House\s+`?54`?",
            r"Floor\s+`?55a`?",
            r"House\s+`?63`?",
            r"Reflex\s+`?64`?",
            r"House\s+`?67`?",
            r"Finish\s+`?F21`?",
            r"Floor\s+`?DA2`?",
            r"Reflex\s+`?DA3`?",
            r"Floor\s+`?DA7`?",
            r"Reflex\s+`?DA11`?",
        ):
            with self.subTest(ownership_tier=boundary_re):
                self.assertRegex(da14_row, boundary_re)

    def _assert_da14_checklist_item(self, checklist: str, *, use_subtests: bool = True) -> str:
        da14_block = extract_checklist_item(checklist, "DA14")
        self.assertNotIn("- [ ] **DA15**", da14_block)

        for token in (
            "[typography-system.md](typography-system.md)",
            "[brand-boundary.md](brand-boundary.md)",
            "[gpui-windows.md](gpui-windows.md)",
            "`pass` / `fail` / `fixed` / `n/a` / `unverified`",
            "Modular Type Scale",
            "<= 4",
            "Fluid Convergence Guard",
            ">= 1.4",
            ">= 3",
            "1.1–1.25",
            "WCAG 1.4.12",
            "<= 200 KB",
            "1 KB = 1024 B",
            "> 200 KB",
            "204,800",
            "tabular-nums",
            "16px",
            "Orphan-Unit Binding",
            "390",
            "320px",
            "DirectWrite",
            "NORMAL (400)",
            "SEMIBOLD (600)",
            "500",
            *PRESERVED_OWNERSHIP_GATES,
        ):
            if use_subtests:
                with self.subTest(checklist_token=token):
                    self.assertIn(token, da14_block)
            else:
                self.assertIn(token, da14_block)

        # TKR-05: 1.2 two-line heading pass vs 1.2 three-line card description fail contrast.
        self.assertRegex(
            da14_block,
            r"(?is)1\.2.*(?:2-line|two-line).*heading.*`pass`.*1\.2.*(?:3-line|three-line).*(?:card|description).*`fail`",
            "DA14 checklist must contrast a 1.2 two-line heading (`pass`) against a 1.2 three-line card description (`fail`)",
        )
        # TKR-04: DA11 x Windows GPUI dark-mode cross-rule counter-example.
        self.assertRegex(
            da14_block,
            r"(?is)Windows GPUI.*DA11.*NORMAL \(400\).*(?:never|not).*600",
            "DA14 checklist must carry the Windows GPUI dark-mode DA11 NORMAL (400) vs 600 cross-rule guard",
        )
        # Explicit hard-boundary waiver counter-example: valid DA14 waiver + hard boundary breach still grades `fail`.
        self.assertRegex(
            da14_block,
            r"(?is)counter-example.*(?:waive|waiver).*DA14.*(?:commercial|licens|tracing).*(?:DirectWrite|500).*Floor.*`fail`",
            "DA14 judged checklist must include an explicit counter-example where a valid DA14 waiver still grades `fail` on commercial font, GPUI DirectWrite, or Floor breaches",
        )
        return da14_block

    def test_da14_registered_in_anti_slop_judged_checklist_with_contrast_and_counter_examples(self) -> None:
        anti_slop = ANTI_SLOP_DOC.read_text(encoding="utf-8")
        checklist = section_body(anti_slop, "## 6. Judged checklist")

        for gate, _tier, _cls in EXPECTED_DA1_TO_DA13:
            with self.subTest(preserved_checklist=gate):
                self.assertIn(f"- [ ] **{gate}**", checklist)

        self.assertIn("- [ ] **DA14**", checklist)
        self._assert_da14_checklist_item(checklist)

    def test_da14_checklist_slicing_cannot_be_rescued_by_following_da15_item(self) -> None:
        anti_slop = ANTI_SLOP_DOC.read_text(encoding="utf-8")
        checklist = section_body(anti_slop, "## 6. Judged checklist")
        da14_block = extract_checklist_item(checklist, "DA14")

        # Removing a DA14-unique clause must fail even if the following DA15 paragraph contains that exact clause.
        mutated_unique = checklist.replace(
            da14_block,
            da14_block.replace("Orphan-Unit Binding", ""),
            1,
        )
        if "- [ ] **DA15**" in mutated_unique:
            mutated_unique = mutated_unique.replace(
                "- [ ] **DA15**",
                "- [ ] **DA15** Orphan-Unit Binding decoy",
                1,
            )
        else:
            mutated_unique += "\n- [ ] **DA15** Orphan-Unit Binding decoy.\n"
        with self.assertRaises(AssertionError):
            self._assert_da14_checklist_item(mutated_unique, use_subtests=False)

        # Removing a shared ownership token from DA14 must also fail even when DA15 legitimately cites it.
        mutated_shared = checklist.replace(
            da14_block,
            da14_block.replace("`40`", "").replace("40/", ""),
            1,
        )
        with self.assertRaises(AssertionError):
            self._assert_da14_checklist_item(mutated_shared, use_subtests=False)

    def test_review_prompt_narrows_contract_clearance_and_closes_da14_stack_inputs_and_unverified(self) -> None:
        review_doc = REVIEW_PROMPT_DOC.read_text(encoding="utf-8")
        self.assertTrue(TYPOGRAPHY_DOC.is_file(), "references/typography-system.md must exist")

        # Header before ## Prompt must link typography-system.md alongside prior references.
        header = review_doc[: review_doc.index("## Prompt")]
        header_targets = [t for t in inline_targets(header) if "://" not in t]
        resolved_header = {(REVIEW_PROMPT_DOC.parent / t).resolve() for t in header_targets}
        self.assertIn(
            TYPOGRAPHY_DOC.resolve(),
            resolved_header,
            "review-prompt.md header must include a pointer to [typography-system.md](typography-system.md)",
        )

        # TKR-13: How to run it allows optional 320px, intermediate viewport, and font-loading evidence.
        how_to = section_body(review_doc, "## How to run it")
        for token in ("320px", "768px", "200 KB"):
            with self.subTest(how_to_token=token):
                self.assertIn(token, how_to)

        prompt_sec = section_body(review_doc, "## Prompt")

        # Preserve exact question numbering 1..10 in ## Prompt and question 11 in ## Native window variant.
        prompt_questions = [int(n) for n in re.findall(r"(?m)^(\d+)\.\s+", prompt_sec)]
        self.assertEqual(
            prompt_questions,
            list(range(1, 11)),
            f"review-prompt.md ## Prompt must preserve exact question numbering 1..10, got {prompt_questions}",
        )

        # TKR-06: Narrowed opening contract-declaration clearance rule before Q1.
        opening = prompt_sec[: prompt_sec.index("First screen")]
        self.assertNotIn(
            "A choice the contract declares is not a fault.",
            opening,
            "review-prompt.md must narrow the unqualified blanket contract clearance sentence",
        )
        for token in (
            "320px",
            "768px",
            "200 KB",
            "1 KB = 1024 B",
            "Floor",
            "DirectWrite",
            "400",
            "600",
            "500",
            "DA11",
            "Tier 3",
            "ADR-0005",
            "Track B",
            "DA14",
        ):
            with self.subTest(opening_token=token):
                self.assertIn(token, opening)
        self.assertRegex(
            opening,
            r"(?is)only\s+when.*discretionary.*(?:style|house|reflex)",
            "Opening contract rule must restrict clearance to discretionary style, House, or Reflex choices",
        )
        self.assertRegex(
            opening,
            r"(?is)never\s+(?:clear|override|waive|excuse).*Floor.*(?:commercial|licens).*(?:clean-room|tracing).*DirectWrite",
            "Opening contract rule must explicitly state waivers never clear Floor, licensing/clean-room, or DirectWrite boundaries",
        )
        self.assertRegex(
            opening,
            r"(?is)(?:valid\s+DA14|DA14\s+or\s+DA13\s+waiver).*(?:remains\s+a\s+fault|still\s+a\s+fault|still\s+fails?)",
            "Opening contract rule must include an explicit counter-example that a valid DA14 waiver never clears hard boundary faults",
        )

        # Question 7: split Web vs Native / GPUI typography checks.
        q7_match = re.search(r"^7\..*?(?=^8\.)", prompt_sec, re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(q7_match, "review-prompt.md must retain question 7")
        assert q7_match is not None
        q7_text = q7_match.group(0)
        q7_lower = q7_text.lower()
        for token in (
            "tracked capitals",
            "monospace",
            "1.1–1.25",
            ">= 1.4",
            ">= 3",
            "55a",
            "web",
            "fluid convergence guard",
            "clamp()",
            "16px",
            "orphan-unit binding",
            "390",
            "320px",
            "word-break: keep-all",
            "native / gpui",
            "fontfallbacks",
            "directwrite",
            "400",
            "600",
            "500",
            "da11",
            "tabular-nums",
            "unverified",
        ):
            with self.subTest(q7_token=token):
                self.assertIn(token, q7_lower)
        self.assertRegex(
            q7_lower,
            r"skip\s+web\s+css",
            "Q7 Native / GPUI branch must explicitly skip Web CSS-only typography checks",
        )

        # Question 9: preserve prior checks AND add stack-split typography & font-loading checks.
        q9_match = re.search(r"^9\..*?(?=^10\.)", prompt_sec, re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(q9_match, "review-prompt.md must retain question 9")
        assert q9_match is not None
        q9_lower = q9_match.group(0).lower()
        for token in (
            "<= 200 kb",
            "1 kb = 1024 b",
            "woff2",
            "swap",
            "@font-face",
            "user-select: none",
            "fontfallbacks",
            "set_rem_size",
            "da11",
            "400",
            "600",
            "unverified",
        ):
            with self.subTest(q9_typography_token=token):
                self.assertIn(token, q9_lower)

        # TKR-13: Answer format preserves verdict/<=5 issues AND adds dedicated optional Unverified line.
        answer_fmt = prompt_sec[prompt_sec.index("Answer format"):]
        for token in ("ship", "fix", "rebuild", "at most five issues", "Unverified:"):
            with self.subTest(answer_format_token=token):
                self.assertIn(token, answer_fmt)

        # TKR-13: Native window variant retains question 11 + dual-track AND syncs Q7 & Q9 typography replacements.
        native_sec = section_body(review_doc, "## Native window variant")
        self.assertIn("Add question 11:", native_sec)
        for token in (
            "In question 7",
            "In question 9",
            "FontFallbacks",
            "DirectWrite",
            "400",
            "600",
            "500",
            "DA11",
            "tabular-nums",
            "set_rem_size",
            "Unverified",
        ):
            with self.subTest(native_token=token):
                self.assertIn(token, native_sec)

        # TKR-13: Recording the result preserves independent/self-check note AND records Unverified lines.
        recording_sec = section_body(review_doc, "## Recording the result")
        self.assertIn("Unverified:", recording_sec)
        self.assertIn("自检，非独立复核", recording_sec)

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

    def test_slop_check_registry_and_da14_waiver_fixture_exist(self) -> None:
        src = SLOP_CHECK_SCRIPT.read_text(encoding="utf-8")
        self.assertIn("'DA14': 'reflex'", src)
        self.assertIn("'DA14': 'J'", src)
        design_path = DA14_WAIVER_DIR / "DESIGN.md"
        html_path = DA14_WAIVER_DIR / "index.html"
        self.assertTrue(design_path.is_file())
        self.assertTrue(html_path.is_file())
        design_text = design_path.read_text(encoding="utf-8")
        waivers = [line for line in design_text.splitlines() if re.match(r"^-\s+waive\b", line.strip())]
        self.assertLessEqual(len(waivers), 3, "da14-waiver DESIGN.md must keep total waivers <= 3")
        self.assertTrue(any(re.match(r"^-\s+waive\s+DA14\b", w.strip()) for w in waivers))
        self.assertTrue(any(re.match(r"^-\s+waive\s+48\b", w.strip()) for w in waivers))
        self.assertTrue(any(re.match(r"^-\s+waive\s+55a\b", w.strip()) for w in waivers))

    def test_touched_files_are_utf8_lf_without_trailing_whitespace_and_clean_room_holds(self) -> None:
        assert_files_utf8_lf_no_trailing_whitespace(
            self,
            ALL_TOUCHED_FILES,
            check_bare_catalog_path_in_md=True,
        )
        assert_clean_room_and_anti_doxxing(self)


if __name__ == "__main__":
    unittest.main()
