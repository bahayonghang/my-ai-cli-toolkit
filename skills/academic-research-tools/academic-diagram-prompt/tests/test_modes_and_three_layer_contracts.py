#!/usr/bin/env python3
"""Three-layer separated contract tests for Wave 3 (#152):
1. Lexical single-prompt lint fixtures.
2. Before-vs-after Diagram Blueprint locked-field comparison (catches dropped locked nodes and reversed edges
   even when the revised compiled prompt is lexically valid).
3. CLI-level diagnose zero-write workspace snapshot assertion (live host-agent zero-write behavior without a
   tool-trace harness remains documented as `missing evidence`).
"""

from __future__ import annotations

import hashlib
import json
import shutil
import tempfile
import unittest
from pathlib import Path

from _helpers import FIXTURES_DIR, SKILL_DIR, run_cli

REFERENCES_DIR = SKILL_DIR / "references"
MODES_DIR = REFERENCES_DIR / "modes"


def snapshot_dir(root: Path) -> dict[str, str]:
    snap: dict[str, str] = {}
    for p in sorted(root.rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_file():
            snap[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
        elif p.is_dir():
            snap[rel + "/"] = "DIR"
    return snap


class TestModesAndThreeLayerContracts(unittest.TestCase):
    def test_delivery_veto_audit_and_mode_playbooks_exist_and_align(self) -> None:
        delivery_doc = REFERENCES_DIR / "dual-mode-delivery-and-veto-audit.md"
        self.assertTrue(delivery_doc.is_file(), "Missing dual-mode-delivery-and-veto-audit.md")
        delivery_text = delivery_doc.read_text(encoding="utf-8")

        for token in (
            "Faithfulness",
            "Conciseness",
            "Readability",
            "Aesthetics",
            "2",
            "manual checklist only",
            "no_python_exec",
            "no_native_image_gen",
            "只写 prompt",
            ".drawio",
            "TikZ",
            "SVG",
        ):
            self.assertIn(token, delivery_text, f"Missing '{token}' in dual-mode-delivery-and-veto-audit.md")

        for mode_file, required_tokens in (
            ("construct.md", ("visual-grammar-presets.md", "archetypes-and-layout.md", "dual-mode-delivery-and-veto-audit.md")),
            ("diagnose.md", ("read-only", "zero", "lint", "missing evidence")),
            ("revise.md", ("check-delta", "locked", "Delta", "dual-mode-delivery-and-veto-audit.md")),
            ("from-reference.md", ("reference-led", "visual-grammar-presets.md", "canvas_tone", "Never Copy", "construct")),
        ):
            path = MODES_DIR / mode_file
            self.assertTrue(path.is_file(), f"Missing mode playbook: references/modes/{mode_file}")
            content = path.read_text(encoding="utf-8")
            for tok in required_tokens:
                self.assertIn(tok, content, f"Mode playbook {mode_file} missing '{tok}'")

        # Ensure SKILL.md links to all 4 mode playbooks and delivery/veto doc
        skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        for ref in (
            "references/dual-mode-delivery-and-veto-audit.md",
            "references/modes/construct.md",
            "references/modes/diagnose.md",
            "references/modes/revise.md",
            "references/modes/from-reference.md",
        ):
            self.assertIn(ref, skill_text, f"SKILL.md must link {ref}")

    def test_layer1_lexical_lint_fixtures_cover_core_rules(self) -> None:
        bad_prompt = (
            "=== ARCHITECTURE ===\n"
            "Draw a black background neural framework with F_{\\theta}, DataLoader, "
            'and "Figure 1: System Overview". Do not draw gradients.'
        )
        res = run_cli(["lint", "-", "--json"], input_bytes=bad_prompt.encode("utf-8"))
        self.assertEqual(res.returncode, 1)
        payload = json.loads(res.stdout.decode("utf-8"))
        codes = {e["code"] for e in payload["errors"]}
        self.assertTrue(
            {"markdown_section_divider", "black_background", "raw_latex_brace_script", "engineering_scaffolding", "in_image_caption", "negation_style_leak"}.issubset(codes),
            f"Expected all core lexical rules to trigger, got {codes}",
        )

    def test_layer2_revise_check_delta_catches_dropped_node_and_reversed_edge(self) -> None:
        base_path = FIXTURES_DIR / "valid_pipeline_telescoping.json"
        valid_delta = FIXTURES_DIR / "revise_valid_delta.json"
        dropped_node = FIXTURES_DIR / "revise_dropped_locked_node.json"
        reversed_edge = FIXTURES_DIR / "revise_reversed_locked_edge.json"

        # Valid additive revision passes check-delta
        ok_res = run_cli(["check-delta", str(base_path), str(valid_delta), "--json"])
        self.assertEqual(ok_res.returncode, 0, ok_res.stdout.decode("utf-8", "replace"))

        # Dropped locked node: compiled prompt is lexically valid, yet check-delta MUST fail (exit 1)
        comp_drop = run_cli(["compile", str(dropped_node)])
        self.assertEqual(comp_drop.returncode, 0)
        lint_drop = run_cli(["lint", "-", "--json"], input_bytes=comp_drop.stdout)
        self.assertEqual(lint_drop.returncode, 0, "Dropped-node fixture must be lexically valid to prove Layer 2 separation")

        delta_drop = run_cli(["check-delta", str(base_path), str(dropped_node), "--json"])
        self.assertEqual(delta_drop.returncode, 1, delta_drop.stdout.decode("utf-8", "replace"))
        drop_codes = {e["code"] for e in json.loads(delta_drop.stdout.decode("utf-8"))["errors"]}
        self.assertIn("locked_node_dropped", drop_codes)

        # Reversed locked edge: compiled prompt is lexically valid, yet check-delta MUST fail (exit 1)
        comp_rev = run_cli(["compile", str(reversed_edge)])
        self.assertEqual(comp_rev.returncode, 0)
        lint_rev = run_cli(["lint", "-", "--json"], input_bytes=comp_rev.stdout)
        self.assertEqual(lint_rev.returncode, 0, "Reversed-edge fixture must be lexically valid to prove Layer 2 separation")

        delta_rev = run_cli(["check-delta", str(base_path), str(reversed_edge), "--json"])
        self.assertEqual(delta_rev.returncode, 1, delta_rev.stdout.decode("utf-8", "replace"))
        rev_codes = {e["code"] for e in json.loads(delta_rev.stdout.decode("utf-8"))["errors"]}
        self.assertIn("locked_edge_reversed", rev_codes)

        # Duplicate '-' stdin for check-delta exits 2
        dup_stdin = run_cli(["check-delta", "-", "-"])
        self.assertEqual(dup_stdin.returncode, 2)

        # Locked node label/region edit, locked edge style edit, and locked_fields drift MUST fail check-delta
        with tempfile.TemporaryDirectory() as tmp:
            prev = json.loads(base_path.read_text(encoding="utf-8"))
            prev["locked_fields"] = ["preset", "aspect_ratio", "reading_order"]
            prev_file = Path(tmp) / "prev_locked.json"
            prev_file.write_text(json.dumps(prev, ensure_ascii=False), encoding="utf-8", newline="\n")

            mut_node = json.loads(json.dumps(prev))
            mut_node["nodes"][2]["label"] = "Renamed Attention"
            mut_node["visible_text"].append("Renamed Attention")
            res_mn = run_cli(["check-delta", str(prev_file), "-", "--json"], input_bytes=json.dumps(mut_node).encode("utf-8"))
            self.assertEqual(res_mn.returncode, 1)
            self.assertIn("locked_node_modified", {e["code"] for e in json.loads(res_mn.stdout.decode("utf-8"))["errors"]})

            mut_edge = json.loads(json.dumps(prev))
            mut_edge["edges"][0]["style"] = "dashed"
            res_me = run_cli(["check-delta", str(prev_file), "-", "--json"], input_bytes=json.dumps(mut_edge).encode("utf-8"))
            self.assertEqual(res_me.returncode, 1)
            self.assertIn("locked_edge_modified", {e["code"] for e in json.loads(res_me.stdout.decode("utf-8"))["errors"]})

            mut_field = json.loads(json.dumps(prev))
            mut_field["aspect_ratio"] = "21:9"
            res_mf = run_cli(["check-delta", str(prev_file), "-", "--json"], input_bytes=json.dumps(mut_field).encode("utf-8"))
            self.assertEqual(res_mf.returncode, 1)
            self.assertIn("locked_field_changed", {e["code"] for e in json.loads(res_mf.stdout.decode("utf-8"))["errors"]})

    def test_layer3_diagnose_cli_zero_write_workspace_snapshot(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            candidate = ws / "existing_prompt.txt"
            candidate.write_text(
                "## Broken Prompt\nRender F_{\\theta} on a black background with DataLoader.\n",
                encoding="utf-8",
                newline="\n",
            )
            shutil.copy2(FIXTURES_DIR / "valid_pipeline_telescoping.json", ws / "blueprint.json")

            before = snapshot_dir(ws)

            # Run diagnose-path CLI operations (file lint, stdin lint, validate)
            res1 = run_cli(["lint", str(candidate), "--json"], cwd=ws)
            self.assertEqual(res1.returncode, 1)
            res2 = run_cli(["lint", "-", "--json"], input_bytes=candidate.read_bytes(), cwd=ws)
            self.assertEqual(res2.returncode, 1)
            res3 = run_cli(["validate", str(ws / "blueprint.json"), "--json"], cwd=ws)
            self.assertEqual(res3.returncode, 0)

            after = snapshot_dir(ws)
            self.assertEqual(before, after, "diagnose CLI operations must leave workspace byte-identical")


if __name__ == "__main__":
    unittest.main()
