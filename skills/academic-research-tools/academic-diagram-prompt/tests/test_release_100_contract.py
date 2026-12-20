#!/usr/bin/env python3
"""Release 1.0.0 contract tests for academic-diagram-prompt (Seam B, Ticket #153).

Evidence scope notice:
- These tests lock deterministic package metadata, static bidirectional routing declarations,
  report honesty/presence, and three-layer clean-room invariants.
- Live image-generation comparison, human blind aesthetic review, live model routing accuracy,
  and live host-agent zero-write tool-call traces cannot be proven by deterministic tests and
  must remain explicitly declared as `missing evidence`.
"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

import yaml

SKILL_DIR = Path(__file__).resolve().parents[1]
CATEGORY_DIR = SKILL_DIR.parent
ACADEMIC_FIGURE_DIR = CATEGORY_DIR / "academic-figure"


def parse_frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    assert text.startswith("---\n"), f"{path} must start with YAML frontmatter"
    lines = text.splitlines()
    end_idx = lines[1:].index("---") + 1
    return yaml.safe_load("\n".join(lines[1:end_idx])), "\n".join(lines[end_idx + 1 :])


class TestRelease100Contract(unittest.TestCase):
    def test_release_metadata_locked_to_1_0_0_five_keys(self) -> None:
        fm, _ = parse_frontmatter(SKILL_DIR / "SKILL.md")
        self.assertEqual(set(fm.keys()), {"name", "description", "category", "tags", "version"})
        self.assertEqual(fm["name"], "academic-diagram-prompt")
        self.assertEqual(fm["category"], "academic-research-tools")
        self.assertEqual(str(fm["version"]), "1.0.0")
        self.assertLessEqual(len(str(fm["description"]).strip()), 1024)
        self.assertNotIn("<", str(fm["description"]))
        self.assertNotIn(">", str(fm["description"]))
        self.assertFalse((SKILL_DIR / "manifest.json").exists())
        self.assertFalse((SKILL_DIR / "package.json").exists())

    def test_static_bidirectional_routing_and_preconditions(self) -> None:
        # 1. academic-diagram-prompt routes elsewhere accurately
        _, diag_body = parse_frontmatter(SKILL_DIR / "SKILL.md")
        for target in ("academic-figure", "literature-mentor", "idea-bib-review", ".drawio"):
            self.assertIn(target, diag_body, f"academic-diagram-prompt SKILL.md missing route target {target}")
        self.assertIn("BibTeX", diag_body)

        # 2. academic-figure places Figure Intent Pre-Routing BEFORE Pick a mode
        _, fig_body = parse_frontmatter(ACADEMIC_FIGURE_DIR / "SKILL.md")
        self.assertIn("academic-diagram-prompt", fig_body)
        pre_route_idx = fig_body.find("academic-diagram-prompt")
        pick_mode_idx = fig_body.find("\n## Pick a mode")
        self.assertGreater(pre_route_idx, -1)
        self.assertGreater(pick_mode_idx, -1)
        self.assertLess(
            pre_route_idx,
            pick_mode_idx,
            "academic-figure SKILL.md must route conceptual/architecture diagrams to academic-diagram-prompt BEFORE Pick a mode",
        )
        route_elsewhere_idx = fig_body.find("\n## Route elsewhere")
        self.assertGreater(route_elsewhere_idx, pick_mode_idx)
        self.assertIn("academic-diagram-prompt", fig_body[route_elsewhere_idx:])

        # 3. academic-figure agents/interface.yaml synced
        fig_iface = yaml.safe_load((ACADEMIC_FIGURE_DIR / "agents" / "interface.yaml").read_text(encoding="utf-8"))
        self.assertIn("academic-diagram-prompt", fig_iface["interface"]["default_prompt"])

        # 4. Suite AGENTS.md documents 3-skill division & preserves idea-bib-review precondition
        suite_agents = (CATEGORY_DIR / "AGENTS.md").read_text(encoding="utf-8")
        for token in ("academic-figure", "academic-diagram-prompt", "idea-bib-review", "BibTeX"):
            self.assertIn(token, suite_agents, f"academic-research-tools/AGENTS.md missing {token}")

        # 5. academic-figure evals Case 15 locked + Case 38 cross-routing + Cases 17 & 27 intact
        fig_evals = json.loads((ACADEMIC_FIGURE_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        by_id = {item["id"]: item for item in fig_evals["evals"]}

        case15 = by_id[15]
        self.assertIn("academic-diagram-prompt", case15["expected_output"])
        self.assertTrue(any("Does NOT route to academic-figure" in a for a in case15["assertions"]))
        self.assertTrue(any("academic-diagram-prompt" in a for a in case15["assertions"]))

        # Cross-routing case with both journal venue and reference image for an architecture diagram
        cross_cases = [
            item
            for item in fig_evals["evals"]
            if item["id"] != 15
            and "academic-diagram-prompt" in item["expected_output"]
            and any("from-reference" in a or "academic-diagram-prompt" in a for a in item["assertions"])
        ]
        self.assertTrue(cross_cases, "academic-figure evals.json must add a journal+reference architecture cross-routing case")

        # Existing numeric-chart precedence cases 17 and 27 preserved
        self.assertIn("journal-spec", by_id[17]["expected_output"])
        self.assertIn("conflict rule 2", by_id[27]["expected_output"])

    def test_readme_product_page_and_missing_evidence_honesty(self) -> None:
        readme = SKILL_DIR / "README.md"
        self.assertTrue(readme.is_file(), "README.md missing")
        text = readme.read_text(encoding="utf-8")
        for required in (
            "academic-diagram-prompt",
            "construct",
            "diagnose",
            "revise",
            "from-reference",
            "telescoping-blueprint",
            "soft-zone-pastel",
            "token-flow",
            "closed-loop-grid",
            "reference-led",
            "no_native_image_gen",
            "no_python_exec",
            "manual checklist only",
            "missing evidence",
            "Troubleshooting",
        ):
            self.assertIn(required, text, f"README.md missing required section/term '{required}'")

    def test_evals_and_trigger_cases_complete(self) -> None:
        evals_payload = json.loads((SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(evals_payload["skill_name"], "academic-diagram-prompt")
        evals = evals_payload["evals"]
        self.assertGreaterEqual(len(evals), 15, "Expected full behavior eval suite (>= 15 cases)")

        all_text = json.dumps(evals, ensure_ascii=False)
        for token in (
            "construct",
            "diagnose",
            "revise",
            "from-reference",
            "telescoping-blueprint",
            "soft-zone-pastel",
            "token-flow",
            "closed-loop-grid",
            "reference-led",
            "no_python_exec",
            "no_native_image_gen",
            "Four-Axis Veto",
            "academic-figure",
            "literature-mentor",
            "idea-bib-review",
            ".drawio",
        ):
            self.assertIn(token, all_text, f"evals/evals.json missing coverage for '{token}'")

        # Ensure BOTH idea-bib-review (with argument + BibTeX) AND general multi-paper synthesis outside skill are covered
        has_bib_route = any(
            "BibTeX" in (e["prompt"] + " " + e["expected_output"]) and "idea-bib-review" in e["expected_output"]
            for e in evals
        )
        has_general_synthesis_outside = any(
            ("outside" in e["expected_output"].lower() or "outside" in " ".join(e["assertions"]).lower())
            and "idea-bib-review" in (e["expected_output"] + " " + " ".join(e["assertions"]))
            and ("multi-paper" in e["expected_output"].lower() or "synthesis" in e["expected_output"].lower())
            for e in evals
        )
        self.assertTrue(has_bib_route, "evals.json must test argument+BibTeX -> idea-bib-review")
        self.assertTrue(
            has_general_synthesis_outside,
            "evals.json must test general multi-paper synthesis staying outside skill (not unconditionally routed to idea-bib-review)",
        )

        trigger_cases = SKILL_DIR / "evals" / "trigger_cases.json"
        self.assertTrue(trigger_cases.is_file(), "evals/trigger_cases.json missing")
        tc = json.loads(trigger_cases.read_text(encoding="utf-8"))
        for bucket in ("should_trigger", "should_not_trigger", "near_neighbor"):
            self.assertTrue(isinstance(tc.get(bucket), list) and len(tc[bucket]) >= 3, f"trigger_cases.{bucket} too small")

    def test_reports_evidence_bundle_complete_and_honest(self) -> None:
        reports_dir = SKILL_DIR / "reports"
        prior_art = reports_dir / "prior-art-research.md"
        skill_ir = reports_dir / "skill-ir.json"
        trigger_eval = reports_dir / "trigger-eval.json"
        handoff = reports_dir / "creation-handoff.md"

        for path in (prior_art, skill_ir, trigger_eval, handoff):
            self.assertTrue(path.is_file(), f"Missing Library report: reports/{path.name}")

        pa_text = prior_art.read_text(encoding="utf-8")
        for candidate in (
            "Azhi-ss/academic-figure-skills@fig-draw",
            "LigphiDonk/academic-figure-generator@academic-figure-prompt",
            "dwzhu-pku/PaperBanana",
            "wanshuiyin/Auto-claude-code-research-in-sleep@paper-illustration",
            "2026-12-19",
            "rating evidence unavailable",
            "missing evidence",
        ):
            self.assertIn(candidate, pa_text, f"prior-art-research.md missing '{candidate}'")

        te_data = json.loads(trigger_eval.read_text(encoding="utf-8"))
        self.assertTrue(te_data["ok"], f"trigger-eval not ok: {te_data.get('failures')}")
        self.assertEqual(te_data["summary"]["false_positive"], 0, f"Trigger false positives: {te_data['failures']}")
        self.assertEqual(te_data["summary"]["false_negative"], 0, f"Trigger false negatives: {te_data['failures']}")
        self.assertEqual(te_data["missing_description_concepts"], [])
        self.assertGreaterEqual(te_data["summary"]["total"], 15)

        ir_data = json.loads(skill_ir.read_text(encoding="utf-8"))
        self.assertEqual(ir_data["package"]["name"], "academic-diagram-prompt")
        self.assertEqual(ir_data["evidence_boundary"]["missing_external_or_human_evidence_label"], "missing evidence")

        ho_text = handoff.read_text(encoding="utf-8")
        for label in ("design advantage", "validated advantage", "hypothesis", "missing evidence"):
            self.assertIn(label, ho_text.lower(), f"creation-handoff.md missing '{label}'")


if __name__ == "__main__":
    unittest.main()
