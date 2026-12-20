#!/usr/bin/env python3
"""Static audit CLI and three-track reference contract tests (Seam A & B, Ticket #161)."""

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
    parse_frontmatter,
    run_cli,
)

TRACK_FILES = (
    "references/tracks/track-1-3d-native-and-webgl.md",
    "references/tracks/track-2-2d-canvas-svg-seek.md",
    "references/tracks/track-3-product-motion-demo.md",
)


class TestCodeVideoAuditAndTracks(unittest.TestCase):
    def test_three_track_manuals_exist_routed_from_skill_md_and_carry_required_contracts(self) -> None:
        _, body = parse_frontmatter(SKILL_DIR / "SKILL.md")
        for rel in TRACK_FILES:
            path = SKILL_DIR / rel
            self.assertTrue(path.is_file(), f"Missing track reference: {rel}")
            self.assertIn(rel, body, f"SKILL.md must link on-demand track manual: {rel}")

        t1 = (SKILL_DIR / TRACK_FILES[0]).read_text(encoding="utf-8")
        for token in (
            "Metal",
            "Vulkan",
            "OpenGL",
            "WebGPU",
            "WebGL2",
            "Three.js",
            "Blender",
            "IK",
            "NiceKate AI",
            "0WK0ApniB3o",
            "2026-12-14",
            "source",
            "未验证",
            "31 GB",
        ):
            self.assertIn(token, t1, f"Track 1 manual missing '{token}'")

        t2 = (SKILL_DIR / TRACK_FILES[1]).read_text(encoding="utf-8")
        for token in ("Deterministic Seek Contract", "window.VIDEO", "window.seek(t)", "?render", ".preview-controls", "FFmpeg"):
            self.assertIn(token, t2, f"Track 2 manual missing '{token}'")

        t3 = (SKILL_DIR / TRACK_FILES[2]).read_text(encoding="utf-8")
        for token in ("ui_reconstruct", "scripted_capture", "1600", "Contact Sheet Gate", "Remotion", "HyperFrames", "OpenScreen"):
            self.assertIn(token, t3, f"Track 3 manual missing '{token}'")

    def test_fixtures_directory_has_no_executable_mjs_or_py_files(self) -> None:
        for path in FIXTURES_DIR.rglob("*"):
            if path.is_file():
                self.assertNotIn(
                    path.suffix.lower(),
                    (".mjs", ".py"),
                    f"tests/fixtures/ must use non-executable extensions, found {path.name}",
                )

    def test_audit_passes_clean_seek_and_preview_allowlists_via_file_bom_stdin_and_output(self) -> None:
        clean_file = FIXTURES_DIR / "audit_clean_seek_canvas.html.txt"
        p_file = run_cli(["audit", str(clean_file), "--json"])
        self.assertEqual(p_file.returncode, 0, p_file.stdout.decode("utf-8", errors="replace"))
        data = decode_json_stdout(p_file)
        self.assertTrue(data["ok"])
        self.assertEqual(data["violations"], [])

        # BOM stdin parity + --output UTF-8 LF
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "audit-clean.json"
            bom_bytes = b"\xef\xbb\xbf" + clean_file.read_bytes()
            p_stdin = run_cli(["audit", "-", "--json", "--output", str(out_path)], input_bytes=bom_bytes)
            self.assertEqual(p_stdin.returncode, 0, p_stdin.stdout.decode("utf-8", errors="replace"))
            raw = out_path.read_bytes()
            self.assertNotIn(b"\r\n", raw)
            self.assertTrue(json.loads(raw.decode("utf-8"))["ok"])

    def test_audit_catches_all_determinism_violations_in_html_and_cpp(self) -> None:
        bad_html = FIXTURES_DIR / "audit_bad_determinism.html.txt"
        proc = run_cli(["audit", str(bad_html), "--json"])
        self.assertEqual(proc.returncode, 1)
        data = decode_json_stdout(proc)
        self.assertFalse(data["ok"])
        rules = {v["rule"] for v in data["violations"]}
        for expected in (
            "det_wall_clock",
            "det_unseeded_random",
            "det_raf_in_render",
            "det_css_animation",
            "det_remote_dependency",
        ):
            self.assertIn(expected, rules, f"Expected determinism rule '{expected}' in {rules}")

        bad_cpp = FIXTURES_DIR / "audit_bad_cpp_clock.cpp.txt"
        p_cpp = run_cli(["audit", str(bad_cpp), "--json"])
        self.assertEqual(p_cpp.returncode, 1)
        cpp_rules = {v["rule"] for v in decode_json_stdout(p_cpp)["violations"]}
        self.assertIn("det_wall_clock", cpp_rules)
        self.assertIn("det_unseeded_random", cpp_rules)
        self.assertIn("pc_static_asset", cpp_rules)

    def test_audit_pure_code_and_hybrid_three_state_fail_closed(self) -> None:
        # 1. pure_code rejects static paste & base64 raster & external gen API
        p_paste = run_cli(["audit", str(FIXTURES_DIR / "audit_bad_pure_code_paste.html.txt"), "--mode", "pure_code", "--json"])
        self.assertEqual(p_paste.returncode, 1)
        self.assertIn("pc_static_asset", {v["rule"] for v in decode_json_stdout(p_paste)["violations"]})

        p_ext = run_cli(["audit", str(FIXTURES_DIR / "audit_bad_external_gen_api.js.txt"), "--mode", "pure_code", "--json"])
        self.assertEqual(p_ext.returncode, 1)
        self.assertIn("pc_external_gen_call", {v["rule"] for v in decode_json_stdout(p_ext)["violations"]})

        # 2. Same local asset under hybrid: 3-state verification
        hybrid_src = FIXTURES_DIR / "audit_hybrid_single_asset.html.txt"
        hybrid_bp = FIXTURES_DIR / "valid_track3_hybrid.json"

        # State A: pure_code rejects it (exit 1)
        p_pure_reject = run_cli(["audit", str(hybrid_src), "--mode", "pure_code", "--json"])
        self.assertEqual(p_pure_reject.returncode, 1)

        # State B: hybrid + blueprint where asset IS declared -> exit 0
        p_hyb_ok = run_cli(["audit", str(hybrid_src), "--mode", "hybrid", "--blueprint", str(hybrid_bp), "--json"])
        self.assertEqual(p_hyb_ok.returncode, 0, p_hyb_ok.stdout.decode("utf-8", errors="replace"))
        self.assertTrue(decode_json_stdout(p_hyb_ok)["ok"])

        # State C: hybrid + blueprint where asset is NOT declared -> exit 1
        with tempfile.TemporaryDirectory() as tmp:
            other_bp = copy.deepcopy(load_fixture_json("valid_track3_hybrid.json"))
            other_bp["declared_assets"] = ["assets/some-other-clip.mp4"]
            other_bp_path = Path(tmp) / "other_hybrid.json"
            other_bp_path.write_text(json.dumps(other_bp), encoding="utf-8")

            p_hyb_unlisted = run_cli(
                ["audit", str(hybrid_src), "--mode", "hybrid", "--blueprint", str(other_bp_path), "--json"]
            )
            self.assertEqual(p_hyb_unlisted.returncode, 1)
            self.assertIn("pc_static_asset", {v["rule"] for v in decode_json_stdout(p_hyb_unlisted)["violations"]})

        # State D: hybrid WITHOUT --blueprint -> fail-closed exit 2
        p_hyb_no_bp = run_cli(["audit", str(hybrid_src), "--mode", "hybrid", "--json"])
        self.assertEqual(p_hyb_no_bp.returncode, 2)

        # State E: hybrid with valid blueprint STILL blocks unauthorized external gen API calls
        p_hyb_ext = run_cli(
            [
                "audit",
                str(FIXTURES_DIR / "audit_bad_external_gen_api.js.txt"),
                "--mode",
                "hybrid",
                "--blueprint",
                str(hybrid_bp),
                "--json",
            ]
        )
        self.assertEqual(p_hyb_ext.returncode, 1)
        self.assertIn("pc_external_gen_call", {v["rule"] for v in decode_json_stdout(p_hyb_ext)["violations"]})

    def test_audit_catches_runtime_synthesized_host_paths_and_secrets(self) -> None:
        # Dynamically concatenate synthetic fragments at runtime so repo files remain zero-literal
        win_path = "C:" + "\\" + "Us" + "ers" + "\\" + "alice" + "\\" + "Desktop" + "\\" + "demo.mp4"
        win_path_lower = "c:" + "\\" + "us" + "ers" + "\\" + "alice" + "\\" + "demo.mp4"
        mac_path = "/" + "Us" + "ers" + "/" + "bob" + "/" + "Movies" + "/" + "raw.mov"
        lin_path = "/" + "ho" + "me" + "/" + "charlie" + "/" + "clips" + "/" + "out.mp4"
        fake_sk = "sk" + "-" + "live" + "1234567890abcdef12345678"
        fake_ghp = "gh" + "p_" + "AbCdEfGhIjKlMnOpQrStUvWxYz123456"

        for label, snippet, expected_rule in (
            ("win_user_path", f'const p = "{win_path}";\n', "priv_user_path"),
            ("win_user_path_lower", f'const p = "{win_path_lower}";\n', "priv_user_path"),
            ("mac_user_path", f'const p = "{mac_path}";\n', "priv_user_path"),
            ("lin_user_path", f'const p = "{lin_path}";\n', "priv_user_path"),
            ("openai_style_key", f'const k = "{fake_sk}";\n', "priv_secret_token"),
            ("github_pat", f'const t = "{fake_ghp}";\n', "priv_secret_token"),
        ):
            proc = run_cli(["audit", "-", "--json"], input_bytes=snippet.encode("utf-8"))
            self.assertEqual(proc.returncode, 1, f"{label} should exit 1")
            rules = {v["rule"] for v in decode_json_stdout(proc)["violations"]}
            self.assertIn(expected_rule, rules, f"{label} missing rule {expected_rule}: {rules}")

    def test_audit_blocks_comment_selector_css_svg_and_hybrid_bypass_edge_cases(self) -> None:
        # 1. JS apostrophe in comment inside preview guard must NOT allow unguarded rAF after closing brace
        raf_comment_bypass = (
            "<!doctype html><html><body><div>Don't break</div><script>\n"
            "if (!IS_RENDER) { // don't stop preview\n  requestAnimationFrame(loop);\n}\n"
            "function renderFrame() { requestAnimationFrame(renderFrame); }\n"
            "</script></body></html>\n"
        )
        p_raf = run_cli(["audit", "-", "--json"], input_bytes=raf_comment_bypass.encode("utf-8"))
        self.assertEqual(p_raf.returncode, 1)
        self.assertIn("det_raf_in_render", {v["rule"] for v in decode_json_stdout(p_raf)["violations"]})

        # 2. Commented fake preview guard must NOT create an allowlist span
        commented_guard = (
            "<script>\n// if (!IS_RENDER) {\nrequestAnimationFrame(tick);\n</script>\n"
        )
        p_cg = run_cli(["audit", "-", "--json"], input_bytes=commented_guard.encode("utf-8"))
        self.assertEqual(p_cg.returncode, 1)
        self.assertIn("det_raf_in_render", {v["rule"] for v in decode_json_stdout(p_cg)["violations"]})

        # 3. CSS selector bypasses (.preview-controls ~ .stage, .preview-controls-stage, comment spoofing) must FAIL
        for label, css_rule in (
            ("sibling_tilde", ".preview-controls ~ .stage { transition: opacity 0.3s; }"),
            ("prefix_collision", ".preview-controls-stage { transition: transform 0.3s; }"),
            ("comment_spoof", "/* .preview-controls */ .hero { transition: opacity 0.3s; }"),
        ):
            html = f"<style>{css_rule}</style>"
            p_css = run_cli(["audit", "-", "--json"], input_bytes=html.encode("utf-8"))
            self.assertEqual(p_css.returncode, 1, f"Expected CSS bypass '{label}' to fail audit")
            self.assertIn("det_css_animation", {v["rule"] for v in decode_json_stdout(p_css)["violations"]})

        # 4. CSS url() and SVG <image href=> raster pastes must be caught in pure_code
        for label, snippet in (
            ("css_url_png", '<style>.bg { background: url("assets/cheat.png"); }</style>'),
            ("svg_image_href", '<svg><image href="assets/cheat2.jpg" width="100" height="100"/></svg>'),
        ):
            p_img = run_cli(["audit", "-", "--mode", "pure_code", "--json"], input_bytes=snippet.encode("utf-8"))
            self.assertEqual(p_img.returncode, 1, f"Expected '{label}' to fail pure_code audit")
            self.assertIn("pc_static_asset", {v["rule"] for v in decode_json_stdout(p_img)["violations"]})

        # 5. hybrid mode rejects pure_code blueprint and rejects dual '-' stdin conflict with exit 2
        p_dual_stdin = run_cli(["audit", "-", "--mode", "hybrid", "--blueprint", "-"], input_bytes=b"ok")
        self.assertEqual(p_dual_stdin.returncode, 2)

        with tempfile.TemporaryDirectory() as tmp:
            pure_bp = copy.deepcopy(load_fixture_json("valid_track2_windows.json"))
            pure_bp["declared_assets"] = ["assets/clean-terminal-capture.mp4"]
            bp_file = Path(tmp) / "pure_mismatch.json"
            bp_file.write_text(json.dumps(pure_bp), encoding="utf-8")
            p_mismatch = run_cli(
                ["audit", str(FIXTURES_DIR / "audit_hybrid_single_asset.html.txt"), "--mode", "hybrid", "--blueprint", str(bp_file)]
            )
            self.assertEqual(p_mismatch.returncode, 2)


if __name__ == "__main__":
    unittest.main()
