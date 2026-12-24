#!/usr/bin/env python3
"""Contract tests for DA13 motion-library judgement gate, hard-boundary isolation, and stack-split review prompt."""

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
MOTION_DOC = REFERENCES / "motion-libraries.md"
SLOP_CHECK_SCRIPT = SKILL_ROOT / "scripts" / "slop_check.mjs"
DA13_WAIVER_DIR = TESTS_DIR / "fixtures" / "slop" / "da13-waiver"

ALL_TOUCHED_FILES = (
    "references/anti-slop.md",
    "references/review-prompt.md",
    "scripts/slop_check.mjs",
    "tests/fixtures/slop/da13-waiver/DESIGN.md",
    "tests/fixtures/slop/da13-waiver/index.html",
    "tests/slop_check.test.mjs",
    "tests/test_da13_contract.py",
)

EXPECTED_DA1_TO_DA12 = (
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
)

PRESERVED_OWNERSHIP_GATES = (
    "`2a`",
    "`2b`",
    "`10a`",
    "`10b`",
    "`11`",
    "`12`",
    "`15`",
    "`27`",
    "`29`",
    "`33`",
    "`48`",
    "`74`",
    "`DA6`",
)


def extract_checklist_item(checklist: str, gate: str) -> str:
    match = re.search(
        rf"(?ms)^- \[ \] \*\*{re.escape(gate)}\*\*.*?(?=^- \[ \] \*\*|\Z)",
        checklist,
    )
    assert match is not None, f"Missing checklist item - [ ] **{gate}**"
    return match.group(0)


class DA13ContractTests(unittest.TestCase):
    def test_da13_registered_in_anti_slop_gate_table_and_preserves_da1_to_da12(self) -> None:
        anti_slop = ANTI_SLOP_DOC.read_text(encoding="utf-8")
        gate_table = section_body(anti_slop, "## 3. Gate table")

        for gate, tier, cls in EXPECTED_DA1_TO_DA12:
            with self.subTest(preserved_gate=gate):
                self.assertRegex(
                    gate_table,
                    rf"(?m)^\|\s*{gate}\s*\|\s*{tier}\s*\|\s*{cls}\s*\|",
                    f"Existing {gate} ({tier} / {cls}) row must remain untouched",
                )

        da13_row_match = re.search(r"(?m)^\|\s*DA13\s*\|\s*Reflex\s*\|\s*J\s*\|.*$", gate_table)
        self.assertIsNotNone(da13_row_match, "DA13 Reflex / J row missing from Gate table")
        assert da13_row_match is not None
        da13_row = da13_row_match.group(0)

        for token in (
            "[motion-libraries.md](motion-libraries.md)",
            "Post-Install Token Sanitation",
            "Motion Frequency Gate",
            "Motion Library Tier",
            "100+/day",
            'MotionConfig reducedMotion="user"',
            "matchMedia",
            "Radix",
            "Base UI",
            "ARIA",
            "Restyle",
            "Tier 3",
            "Libraries.dev",
            "magnetic",
            "voice-position",
            "mood-recognition",
            "Pro",
            "Commons Clause",
            "ADR-0005",
            "Track B",
            "<= 1",
            "60s",
            "WebGL",
            "feColorMatrix",
            *PRESERVED_OWNERSHIP_GATES,
        ):
            with self.subTest(gate_table_token=token):
                self.assertIn(token, da13_row)

        # Manual DA13 Reflex waivers must be restricted to discretionary motion/interaction choices
        # and must never override independent hard boundaries.
        self.assertRegex(
            da13_row,
            r"(?i)discretionary.*motion|manual.*waiver.*discretionary",
            "DA13 Gate table row must restrict manual waivers to discretionary motion/interaction choices",
        )
        self.assertRegex(
            da13_row,
            r"(?i)(?:never|not)\s+(?:override|waive|bypass|cover)",
            "DA13 Gate table row must state independent hard boundaries cannot be waived via DA13",
        )
        # Verify exact split-gate tier attribution (House 2a, Reflex 2b, Floor 10a, Reflex 10b).
        for boundary_re in (
            r"House\s+`?2a`?",
            r"Reflex\s+`?2b`?",
            r"Floor\s+`?10a`?",
            r"Reflex\s+`?10b`?",
            r"Floor\s+`?15`?",
            r"Floor\s+`?27`?",
            r"Floor\s+`?33`?",
            r"Floor\s+`?48`?",
        ):
            with self.subTest(ownership_tier=boundary_re):
                self.assertRegex(da13_row, boundary_re)

    def _assert_da13_checklist_item(self, checklist: str, *, use_subtests: bool = True) -> str:
        da13_block = extract_checklist_item(checklist, "DA13")
        self.assertNotIn("- [ ] **DA14**", da13_block)
        self.assertNotIn("- [ ] **DA15**", da13_block)

        for token in (
            "[motion-libraries.md](motion-libraries.md)",
            "`pass` / `fail` / `fixed` / `n/a` / `unverified`",
            "Post-Install Token Sanitation",
            "Motion Frequency Gate",
            "Motion Library Tier",
            "100+/day",
            'MotionConfig reducedMotion="user"',
            "matchMedia",
            "Restyle",
            "Tier 3",
            "Libraries.dev",
            "Commons Clause",
            "ADR-0005",
            "Track B",
            "<= 1",
            "60s",
            "reduce_motion",
            "with_spring",
            "Presence",
            *PRESERVED_OWNERSHIP_GATES,
        ):
            if use_subtests:
                with self.subTest(checklist_token=token):
                    self.assertIn(token, da13_block)
            else:
                self.assertIn(token, da13_block)

        # Explicit counter-example: a valid DA13 waiver exists yet an independent hard boundary still grades `fail`.
        self.assertRegex(
            da13_block,
            r"(?is)counter-example.*(?:waive|waiver).*DA13.*`fail`",
            "DA13 judged checklist must include an explicit counter-example where a valid DA13 waiver still grades `fail` on an independent hard boundary",
        )
        return da13_block

    def test_da13_registered_in_anti_slop_judged_checklist_with_hard_boundary_counter_example(self) -> None:
        anti_slop = ANTI_SLOP_DOC.read_text(encoding="utf-8")
        checklist = section_body(anti_slop, "## 6. Judged checklist")

        for gate, _tier, _cls in EXPECTED_DA1_TO_DA12:
            with self.subTest(preserved_checklist=gate):
                self.assertIn(f"- [ ] **{gate}**", checklist)

        self.assertIn("- [ ] **DA13**", checklist)
        self._assert_da13_checklist_item(checklist)

    def test_da13_checklist_slicing_stops_before_next_item(self) -> None:
        anti_slop = ANTI_SLOP_DOC.read_text(encoding="utf-8")
        checklist = section_body(anti_slop, "## 6. Judged checklist")
        da13_block = extract_checklist_item(checklist, "DA13")
        mutated = checklist.replace(da13_block, da13_block.replace("Post-Install Token Sanitation", ""), 1)
        mutated += "\n- [ ] **DA99** Post-Install Token Sanitation trailing decoy.\n"
        with self.assertRaises(AssertionError):
            self._assert_da13_checklist_item(mutated, use_subtests=False)

    def test_review_prompt_links_motion_libraries_preserves_question_numbers_and_splits_q9_by_stack(self) -> None:
        review_doc = REVIEW_PROMPT_DOC.read_text(encoding="utf-8")
        self.assertTrue(MOTION_DOC.is_file(), "references/motion-libraries.md must exist")

        # Top pointer before ## Prompt must link motion-libraries.md.
        header = review_doc[: review_doc.index("## Prompt")]
        header_targets = [t for t in inline_targets(header) if "://" not in t]
        resolved_header = {(REVIEW_PROMPT_DOC.parent / t).resolve() for t in header_targets}
        self.assertIn(
            MOTION_DOC.resolve(),
            resolved_header,
            "review-prompt.md header must include a pointer to [motion-libraries.md](motion-libraries.md)",
        )

        # Preserve exact question numbering 1..10 in ## Prompt and question 11 in ## Native window variant.
        prompt_sec = section_body(review_doc, "## Prompt")
        prompt_questions = [int(n) for n in re.findall(r"(?m)^(\d+)\.\s+", prompt_sec)]
        self.assertEqual(
            prompt_questions,
            list(range(1, 11)),
            f"review-prompt.md ## Prompt must preserve exact question numbering 1..10, got {prompt_questions}",
        )

        native_sec = section_body(review_doc, "## Native window variant")
        self.assertIn("Add question 11:", native_sec)
        self.assertIn("Track B", native_sec)

        # Question 9 must preserve all earlier contracts AND split Web vs Native / GPUI checks with unverified rules.
        q9_match = re.search(r"^9\..*?(?=^10\.)", prompt_sec, re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(q9_match, "review-prompt.md must retain question 9")
        assert q9_match is not None
        q9_text = q9_match.group(0)
        q9_lower = q9_text.lower()

        # Earlier spacing, hierarchy, and sidebar Q9 contract tokens preserved.
        for token in (
            "inner-gap <= container-padding < outer-gap",
            "intra-group < sibling-group < section",
            "focal budget",
            "metric context",
            "explanation chain",
            "46a",
            "sidebar",
            "scroll",
            "badge-count decoupling",
            "translucent",
            "3px",
            "0.85",
        ):
            with self.subTest(preserved_q9_token=token):
                self.assertIn(token, q9_lower)

        # Web branch inside Q9.
        for token in (
            "web",
            "token",
            "100+/day",
            "motionconfig",
            "matchmedia",
            "unverified",
        ):
            with self.subTest(web_q9_token=token):
                self.assertIn(token, q9_lower)
        self.assertRegex(
            q9_lower,
            r"single[- ]focal|<= 1.*focal|at most one.*animated",
            "Q9 Web branch must check single-focal motion budget",
        )
        self.assertRegex(
            q9_lower,
            r"(?:root|source|config).*unverified|unverified.*(?:root|source|config|frequency)",
            "Q9 Web branch must record unverified when root config/source or frequency evidence is missing",
        )

        # Native / GPUI branch inside Q9.
        for token in (
            "native / gpui",
            "reduce_motion",
            "with_spring",
            "presence",
            "track b",
        ):
            with self.subTest(native_q9_token=token):
                self.assertIn(token, q9_lower)
        self.assertRegex(
            q9_lower,
            r"skip\s+(?:js\s+)?motionconfig",
            "Q9 Native / GPUI branch must explicitly skip JS MotionConfig checks",
        )
        self.assertRegex(
            q9_lower,
            r"non-portable|webgl|gooey|backdrop-filter",
            "Q9 Native / GPUI branch must check non-portable red lines",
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

    def test_slop_check_registry_and_da13_waiver_fixture_exist(self) -> None:
        src = SLOP_CHECK_SCRIPT.read_text(encoding="utf-8")
        self.assertIn("'DA13': 'reflex'", src)
        self.assertIn("'DA13': 'J'", src)
        self.assertTrue((DA13_WAIVER_DIR / "DESIGN.md").is_file())
        self.assertTrue((DA13_WAIVER_DIR / "index.html").is_file())

    def test_touched_files_are_utf8_lf_without_trailing_whitespace_and_clean_room_holds(self) -> None:
        assert_files_utf8_lf_no_trailing_whitespace(
            self,
            ALL_TOUCHED_FILES,
            check_bare_catalog_path_in_md=True,
        )
        assert_clean_room_and_anti_doxxing(self)


if __name__ == "__main__":
    unittest.main()
