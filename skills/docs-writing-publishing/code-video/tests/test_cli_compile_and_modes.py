#!/usr/bin/env python3
"""Cross-model compile CLI and four-mode playbook contract tests (Seam A & B, Ticket #162)."""

from __future__ import annotations

import copy
import json
import tempfile
import unittest
from pathlib import Path

from _helpers import (
    FIXTURES_DIR,
    SKILL_DIR,
    decode_json_stdout,
    load_fixture_json,
    load_yaml_file,
    parse_frontmatter,
    run_cli,
)

PROFILE_FILES = {
    "astra": "references/profiles/astra.md",
    "neon": "references/profiles/neon.md",
    "opus": "references/profiles/opus.md",
    "generic": "references/profiles/generic.md",
}

MODE_FILES = {
    "plan": "references/modes/plan.md",
    "build": "references/modes/build.md",
    "prompt": "references/modes/prompt.md",
    "review": "references/modes/review.md",
}

CONTACT_AUDIO_FILE = "references/contact-sheet-and-audio.md"


class TestCompileAndModes(unittest.TestCase):
    def test_profiles_mode_playbooks_and_contact_audio_exist_and_are_routed_from_skill_md(self) -> None:
        _, body = parse_frontmatter(SKILL_DIR / "SKILL.md")
        all_refs = list(PROFILE_FILES.values()) + list(MODE_FILES.values()) + [CONTACT_AUDIO_FILE]
        for rel in all_refs:
            path = SKILL_DIR / rel
            self.assertTrue(path.is_file(), f"Missing reference file: {rel}")
            self.assertIn(rel, body, f"SKILL.md must route on-demand reference: {rel}")

        # Honest provenance & missing evidence across all 4 profile manuals
        for name, rel in PROFILE_FILES.items():
            text = (SKILL_DIR / rel).read_text(encoding="utf-8")
            self.assertIn("missing evidence", text, f"Profile '{name}' must disclose cross-model missing evidence")

        astra_text = (SKILL_DIR / PROFILE_FILES["astra"]).read_text(encoding="utf-8")
        for tok in ("AGENTS.md", "31 GB", "2026-12-14", "source"):
            self.assertIn(tok, astra_text)

        neon_text = (SKILL_DIR / PROFILE_FILES["neon"]).read_text(encoding="utf-8")
        for tok in ("1M", "Contact Sheet Gate", "seek(t)"):
            self.assertIn(tok, neon_text)

        opus_text = (SKILL_DIR / PROFILE_FILES["opus"]).read_text(encoding="utf-8")
        for tok in ("2–3", "Beat Sheet", "Contact Sheet Gate"):
            self.assertIn(tok, opus_text)

    def test_build_order_review_three_inputs_and_audio_contracts(self) -> None:
        build_text = (SKILL_DIR / MODE_FILES["build"]).read_text(encoding="utf-8")
        # Verify strict sequential 8-stage workflow ordering in build.md (validate strictly before coding)
        markers = [
            "Stage 1 — `doctor`",
            "Stage 2 — Video Blueprint",
            "Stage 3 — `validate`",
            "Stage 4 — Deterministic Rendering",
            "Stage 5 — `audit`",
            "Stage 6 — Contact Sheet Gate",
            "Stage 7 — Decoupled Audio",
            "Stage 8 — `plan-cleanup`",
        ]
        positions = [build_text.find(m) for m in markers]
        for m, pos in zip(markers, positions):
            self.assertGreater(pos, -1, f"build.md missing stage marker '{m}'")
        self.assertEqual(positions, sorted(positions), f"build.md stages out of order: {list(zip(markers, positions))}")
        self.assertIn("manual checklist only", build_text)
        self.assertIn("WebGL2", build_text)
        self.assertIn("no_local_render_toolchain", build_text)

        # review.md must lock default read-only, 3 input combinations, max 2 visual rounds, audio-only remux
        review_text = (SKILL_DIR / MODE_FILES["review"]).read_text(encoding="utf-8")
        for tok in (
            "missing evidence",
            "5-star",
            "4-star",
            "-c:v copy",
            "2",
            "read-only",
        ):
            self.assertIn(tok, review_text, f"review.md missing '{tok}'")
        # Must explicitly address all 3 input combinations
        self.assertIn("source", review_text.lower())
        self.assertIn("contact sheet", review_text.lower())
        self.assertIn("mp4", review_text.lower())

        # plan.md strictly read-only
        plan_text = (SKILL_DIR / MODE_FILES["plan"]).read_text(encoding="utf-8")
        self.assertIn("read-only", plan_text.lower())
        self.assertIn("Video Blueprint", plan_text)
        self.assertIn("Beat Sheet", plan_text)

        # contact-sheet-and-audio.md zero-credential decoupled audio + 6-12 frames + pose preview
        ca_text = (SKILL_DIR / CONTACT_AUDIO_FILE).read_text(encoding="utf-8")
        for tok in ("6–12", "Contact Sheet Gate", "Web Audio", "-c:v copy", "API"):
            self.assertIn(tok, ca_text, f"contact-sheet-and-audio.md missing '{tok}'")

        # Consistency of dual-axis degradation across SKILL.md, interface.yaml, build.md, prompt.md
        _, skill_body = parse_frontmatter(SKILL_DIR / "SKILL.md")
        iface = load_yaml_file(SKILL_DIR / "agents" / "interface.yaml")
        prompt_text = (SKILL_DIR / MODE_FILES["prompt"]).read_text(encoding="utf-8")
        for name, doc in (
            ("SKILL.md", skill_body),
            ("build.md", build_text),
            ("prompt.md", prompt_text),
            ("interface.yaml", json.dumps(iface, ensure_ascii=False)),
        ):
            self.assertIn("no_python_exec", doc, f"{name} missing no_python_exec")
            self.assertIn("manual checklist only", doc, f"{name} missing manual checklist only")
            self.assertIn("no_local_render_toolchain", doc, f"{name} missing no_local_render_toolchain")

    def test_compile_all_three_tracks_by_four_profiles_and_distinct_guardrails(self) -> None:
        track_fixtures = (
            "valid_track1_macos_metal.json",
            "valid_track2_windows.json",
            "valid_track3_hybrid.json",
        )
        profile_signatures = {
            "astra": ("AGENTS.md", "persistent", "31 GB"),
            "neon": ("1M", "multimodal", "Contact Sheet Gate"),
            "opus": ("2–3", "stage gate", "Beat Sheet"),
            "generic": ("conservative", "checkpoint", "preflight"),
        }

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outputs_by_profile: dict[str, str] = {}
            for fixture_name in track_fixtures:
                bp_path = FIXTURES_DIR / fixture_name
                for profile, markers in profile_signatures.items():
                    proc = run_cli(
                        [
                            "compile",
                            str(bp_path),
                            "--profile",
                            profile,
                            "--project-root",
                            str(root),
                            "--json",
                        ]
                    )
                    self.assertEqual(
                        proc.returncode,
                        0,
                        f"compile failed for {fixture_name} x {profile}: {proc.stderr.decode('utf-8', errors='replace')}",
                    )
                    data = decode_json_stdout(proc)
                    self.assertTrue(data["ok"])
                    self.assertEqual(data["profile"], profile)
                    md = data["prompt_markdown"]
                    self.assertIn("Pure-Code Contract", md)
                    self.assertIn("Deterministic Seek Contract", md)
                    self.assertIn("Contact Sheet Gate", md)
                    self.assertIn("5-star", md)
                    self.assertIn("4-star", md)
                    for marker in markers:
                        self.assertIn(
                            marker.lower(),
                            md.lower(),
                            f"Compiled output for {fixture_name} x {profile} missing signature '{marker}'",
                        )
                    outputs_by_profile[profile] = md

            # Ensure the 4 profile compilations are materially distinct
            self.assertEqual(len(set(outputs_by_profile.values())), 4)

            # Verify character_rig controls mandatory vs conditional IK/pose-preview wording
            p_no_rig = run_cli(["compile", str(FIXTURES_DIR / "valid_track1_macos_metal.json"), "--project-root", str(root), "--json"])
            self.assertEqual(p_no_rig.returncode, 0)
            self.assertNotIn("Procedural character requirement", decode_json_stdout(p_no_rig)["prompt_markdown"])

            rig_bp = copy.deepcopy(load_fixture_json("valid_track1_macos_metal.json"))
            rig_bp["character_rig"] = True
            p_with_rig = run_cli(["compile", "-", "--project-root", str(root), "--json"], input_bytes=json.dumps(rig_bp).encode("utf-8"))
            self.assertEqual(p_with_rig.returncode, 0)
            self.assertIn("Procedural character requirement", decode_json_stdout(p_with_rig)["prompt_markdown"])

    def test_compile_bom_stdin_output_lf_and_exit_codes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out_md = root / "compiled-brief.md"
            bom_bytes = b"\xef\xbb\xbf" + (FIXTURES_DIR / "valid_track2_windows.json").read_bytes()
            proc = run_cli(
                ["compile", "-", "--project-root", str(root), "--output", str(out_md)],
                input_bytes=bom_bytes,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", errors="replace"))
            raw = out_md.read_bytes()
            self.assertNotIn(b"\r\n", raw, "compile --output must write LF newlines")
            text = raw.decode("utf-8")
            self.assertIn("Ink-Wash Diffusion Explainer", text)
            self.assertIn("(no on-screen copy)", text)

            # Invalid blueprint -> exit 1
            bad_bp = copy.deepcopy(load_fixture_json("valid_track1_macos_metal.json"))
            bad_bp["target_os"] = "windows"
            p_invalid = run_cli(
                ["compile", "-", "--project-root", str(root), "--json"],
                input_bytes=json.dumps(bad_bp).encode("utf-8"),
            )
            self.assertEqual(p_invalid.returncode, 1)

            # Invalid JSON -> exit 2
            p_bad_json = run_cli(["compile", "-", "--project-root", str(root)], input_bytes=b"{broken")
            self.assertEqual(p_bad_json.returncode, 2)

    def test_compile_outputs_round_trip_audit_zero_for_pure_code_and_hybrid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Test both pure_code (Track 1, Track 2) and hybrid (Track 3) across all 4 profiles
            for fixture_name in (
                "valid_track1_macos_metal.json",
                "valid_track2_windows.json",
                "valid_track3_hybrid.json",
            ):
                bp_path = FIXTURES_DIR / fixture_name
                bp = load_fixture_json(fixture_name)
                asset_mode = bp["asset_mode"]
                for profile in ("astra", "neon", "opus", "generic"):
                    out_file = root / f"{fixture_name}-{profile}.md"
                    p_comp = run_cli(
                        [
                            "compile",
                            str(bp_path),
                            "--profile",
                            profile,
                            "--project-root",
                            str(root),
                            "--output",
                            str(out_file),
                        ]
                    )
                    self.assertEqual(p_comp.returncode, 0, p_comp.stderr.decode("utf-8", errors="replace"))

                    audit_args = ["audit", str(out_file), "--mode", asset_mode, "--json"]
                    if asset_mode == "hybrid":
                        audit_args.extend(["--blueprint", str(bp_path)])
                    p_aud = run_cli(audit_args)
                    self.assertEqual(
                        p_aud.returncode,
                        0,
                        f"Compiled brief for {fixture_name} ({asset_mode}) x {profile} failed audit: "
                        f"{p_aud.stdout.decode('utf-8', errors='replace')}",
                    )
                    self.assertTrue(decode_json_stdout(p_aud)["ok"])


if __name__ == "__main__":
    unittest.main()
