#!/usr/bin/env python3
"""Deterministic contract tests for academic-diagram-prompt CLI (Seam A)."""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
CLI_PATH = SKILL_DIR / "scripts" / "diagram_prompt_cli.py"
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"

POSITIVE_START = "[POSITIVE_PROMPT_START]"
POSITIVE_END = "[POSITIVE_PROMPT_END]"
NEGATIVE_START = "[NEGATIVE_CONSTRAINTS_START]"
NEGATIVE_END = "[NEGATIVE_CONSTRAINTS_END]"


def run_cli(
    args: list[str],
    *,
    input_bytes: bytes | None = None,
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[bytes]:
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(CLI_PATH), *args],
        input=input_bytes,
        capture_output=True,
        cwd=str(cwd) if cwd else None,
        env=env,
        check=False,
    )


class TestDiagramPromptCli(unittest.TestCase):
    def test_cli_uses_python_stdlib_only(self) -> None:
        self.assertTrue(CLI_PATH.is_file(), f"Missing CLI script: {CLI_PATH}")
        tree = ast.parse(CLI_PATH.read_text(encoding="utf-8"), filename=str(CLI_PATH))
        stdlib = set(sys.stdlib_module_names) | {"__future__"}
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imported.add(alias.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                imported.add(node.module.split(".")[0])
        non_stdlib = sorted(imported - stdlib)
        self.assertEqual(non_stdlib, [], f"CLI must use stdlib only; found {non_stdlib}")

    def test_validate_valid_blueprint_passes(self) -> None:
        res = run_cli(["validate", str(FIXTURES_DIR / "valid_pipeline_telescoping.json"), "--json"])
        self.assertEqual(res.returncode, 0, res.stderr.decode("utf-8", "replace"))
        payload = json.loads(res.stdout.decode("utf-8"))
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["errors"], [])

    def test_validate_rejects_semantic_violations_with_exit_1(self) -> None:
        cases = [
            ("invalid_dangling_edge.json", "edge"),
            ("invalid_raw_latex.json", "latex"),
            ("invalid_scaffolding.json", "scaffolding"),
            ("invalid_forbidden_field.json", "forbidden"),
        ]
        for filename, keyword in cases:
            with self.subTest(fixture=filename):
                res = run_cli(["validate", str(FIXTURES_DIR / filename), "--json"])
                self.assertEqual(res.returncode, 1, f"{filename}: {res.stdout!r} {res.stderr!r}")
                payload = json.loads(res.stdout.decode("utf-8"))
                self.assertFalse(payload["ok"])
                joined = " ".join(e["code"] + " " + e["message"] for e in payload["errors"]).lower()
                self.assertIn(keyword, joined)

    def test_validate_rejects_unknown_preset_and_verbose_labels(self) -> None:
        bp = json.loads((FIXTURES_DIR / "valid_pipeline_telescoping.json").read_text(encoding="utf-8"))
        bp["preset"] = "unknown-neon-theme"
        res = run_cli(["validate", "-", "--json"], input_bytes=json.dumps(bp).encode("utf-8"))
        self.assertEqual(res.returncode, 1)

        bp2 = json.loads((FIXTURES_DIR / "valid_pipeline_telescoping.json").read_text(encoding="utf-8"))
        long_label = "This node label intentionally uses far more than fifteen words to describe an entire paragraph inside a diagram box"
        bp2["nodes"][0]["label"] = long_label
        bp2["visible_text"].append(long_label)
        res2 = run_cli(["validate", "-", "--json"], input_bytes=json.dumps(bp2).encode("utf-8"))
        self.assertEqual(res2.returncode, 1)

    def test_validate_malformed_input_and_missing_file_exit_2(self) -> None:
        missing = run_cli(["validate", str(FIXTURES_DIR / "does_not_exist.json")])
        self.assertEqual(missing.returncode, 2)

        bad_json = run_cli(["validate", "-"], input_bytes=b"{not valid json")
        self.assertEqual(bad_json.returncode, 2)

        bad_utf8 = run_cli(["validate", "-"], input_bytes=b"\xff\xfe\x00invalid")
        self.assertEqual(bad_utf8.returncode, 2)

    def test_compile_emits_partitioned_compact_english_and_passes_lint_roundtrip(self) -> None:
        res = run_cli(["compile", str(FIXTURES_DIR / "valid_pipeline_telescoping.json")])
        self.assertEqual(res.returncode, 0, res.stderr.decode("utf-8", "replace"))
        output = res.stdout.decode("utf-8")

        self.assertIn("Aspect Ratio: 16:9", output)
        self.assertIn("Visual Grammar Preset: telescoping-blueprint", output)
        self.assertIn(POSITIVE_START, output)
        self.assertIn(POSITIVE_END, output)
        self.assertIn(NEGATIVE_START, output)
        self.assertIn(NEGATIVE_END, output)

        pos = output.split(POSITIVE_START, 1)[1].split(POSITIVE_END, 1)[0].strip()
        neg = output.split(NEGATIVE_START, 1)[1].split(NEGATIVE_END, 1)[0].strip()
        self.assertTrue(pos)
        self.assertTrue(neg)
        self.assertNotIn("===", pos)
        self.assertNotIn("##", pos)
        self.assertNotIn("black background", pos.lower())
        self.assertIn("black background", neg.lower())

        # Round-trip full compiled output directly into lint via stdin
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            lint_res = run_cli(["lint", "-", "--json"], input_bytes=output.encode("utf-8"), cwd=tmp_path)
            self.assertEqual(lint_res.returncode, 0, lint_res.stdout.decode("utf-8", "replace"))
            lint_payload = json.loads(lint_res.stdout.decode("utf-8"))
            self.assertTrue(lint_payload["ok"])
            self.assertEqual(list(tmp_path.iterdir()), [], "stdin lint must not create temp files")

    def test_compile_output_writes_utf8_lf_and_supports_bom_stdin(self) -> None:
        raw_bytes = (FIXTURES_DIR / "valid_pipeline_telescoping.json").read_bytes()
        bom_bytes = b"\xef\xbb\xbf" + raw_bytes

        with tempfile.TemporaryDirectory() as tmp:
            out_file = Path(tmp) / "compiled_prompt.txt"
            res_file = run_cli(
                ["compile", str(FIXTURES_DIR / "valid_pipeline_telescoping.json"), "--output", str(out_file)]
            )
            self.assertEqual(res_file.returncode, 0, res_file.stderr.decode("utf-8", "replace"))
            written = out_file.read_bytes()
            self.assertFalse(written.startswith(b"\xef\xbb\xbf"), "output must not contain UTF-8 BOM")
            self.assertNotIn(b"\r\n", written, "output must use LF newlines")
            self.assertTrue(written.endswith(b"\n"), "output must end with LF")

            res_stdin = run_cli(["compile", "-"], input_bytes=bom_bytes, cwd=Path(tmp))
            self.assertEqual(res_stdin.returncode, 0, res_stdin.stderr.decode("utf-8", "replace"))
            self.assertEqual(res_stdin.stdout.replace(b"\r\n", b"\n"), written)

    def test_compile_does_not_write_output_file_on_validation_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_file = Path(tmp) / "should_not_exist.txt"
            res = run_cli(
                ["compile", str(FIXTURES_DIR / "invalid_dangling_edge.json"), "--output", str(out_file)]
            )
            self.assertEqual(res.returncode, 1)
            self.assertFalse(out_file.exists())

    def test_lint_partition_scoping_same_forbidden_term(self) -> None:
        clean_positive = (
            "Create a clean publication-grade wide 16:9 vector architecture diagram on a pure white canvas. "
            "Arrange three aligned stages from left to right: Input Signal, Dual-Stream Encoder, and Reconstructed Output. "
            "Connect Noisy Input ℝ^(N×D) to Spectral Filter italic F with subscript θ and Temporal Attention, merging into Gated Fusion. "
            "Render exact short labels in crisp sans-serif typography with crisp thin borders and unified solid vector arrows."
        )
        # Same term in positive zone MUST fail
        positive_leak = (
            f"{POSITIVE_START}\n{clean_positive} Use a black background for contrast.\n{POSITIVE_END}\n\n"
            f"{NEGATIVE_START}\nAvoid neon gradients.\n{NEGATIVE_END}\n"
        )
        res_fail = run_cli(["lint", "-", "--json"], input_bytes=positive_leak.encode("utf-8"))
        self.assertEqual(res_fail.returncode, 1)

        # Same term in negative block MUST pass
        negative_isolated = (
            f"{POSITIVE_START}\n{clean_positive}\n{POSITIVE_END}\n\n"
            f"{NEGATIVE_START}\nAvoid black background, neon gradients, and 3D bevels.\n{NEGATIVE_END}\n"
        )
        res_pass = run_cli(["lint", "-", "--json"], input_bytes=negative_isolated.encode("utf-8"))
        self.assertEqual(res_pass.returncode, 0, res_pass.stdout.decode("utf-8", "replace"))

    def test_lint_standalone_plain_text_rules_and_bom_stdin(self) -> None:
        clean = (
            "Create a crisp publication-grade 16:9 academic architecture diagram on a pure white background. "
            "Flow left to right across Input, Core Encoder, and Output stages using unified thin vector arrows "
            "and concise sans-serif labels for Input Tensor ℝ^(N×D), Encoder Block, and Prediction Head."
        )
        res_clean = run_cli(["lint", "-", "--json"], input_bytes=b"\xef\xbb\xbf" + clean.encode("utf-8"))
        self.assertEqual(res_clean.returncode, 0, res_clean.stdout.decode("utf-8", "replace"))

        violations = [
            ("raw_latex_command", clean + r" Show \theta and \mathbb{R}."),
            ("raw_latex_subscript", clean + " Render F_{\\theta} directly."),
            ("markdown_divider", "=== LAYOUT ===\n" + clean),
            ("markdown_heading", "## Purpose\n" + clean),
            ("markdown_list", clean + "\n- Input block\n- Output block"),
            ("negation_leak", clean + " Do not draw 3D gradients or shadows."),
            ("engineering_scaffolding", clean + " Connect DataLoader to ConfigParser and Logger."),
            ("in_image_caption", clean + ' Add "Figure 1: Overall architecture" at the bottom.'),
            ("black_background", clean + " Set a black background with glowing lines."),
        ]
        for case_name, text in violations:
            with self.subTest(case=case_name):
                res = run_cli(["lint", "-", "--json"], input_bytes=text.encode("utf-8"))
                self.assertEqual(res.returncode, 1, f"{case_name} should fail lint")

    def test_lint_invalid_utf8_and_missing_file_exit_2(self) -> None:
        self.assertEqual(run_cli(["lint", "-"], input_bytes=b"\x80\xff").returncode, 2)
        self.assertEqual(run_cli(["lint", str(FIXTURES_DIR / "missing.txt")]).returncode, 2)


if __name__ == "__main__":
    unittest.main()
