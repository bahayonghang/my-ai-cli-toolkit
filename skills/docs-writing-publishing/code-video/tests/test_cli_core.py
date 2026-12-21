#!/usr/bin/env python3
"""Deterministic black-box contract tests for code_video_cli.py core subcommands (Seam A, #160)."""

from __future__ import annotations

import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _helpers import (
    CLI_PATH,
    FIXTURES_DIR,
    decode_json_stdout,
    load_fixture_json,
    run_cli,
)


def _create_dir_link_or_junction(link_path: Path, target_dir: Path) -> bool:
    """Create a symlink or Windows directory junction pointing outside project_root."""
    try:
        os.symlink(str(target_dir), str(link_path), target_is_directory=True)
        return True
    except OSError:
        pass
    if sys.platform.startswith("win"):
        proc = subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link_path), str(target_dir)],
            capture_output=True,
            check=False,
        )
        return proc.returncode == 0
    return False


class TestCodeVideoCliCore(unittest.TestCase):
    def test_cli_exists_and_uses_only_stdlib(self) -> None:
        self.assertTrue(CLI_PATH.is_file(), "scripts/code_video_cli.py missing")
        # Running with -S (no site-packages) verifies zero third-party runtime dependencies
        proc = subprocess.run(
            [sys.executable, "-S", "-X", "utf8", str(CLI_PATH), "--help"],
            capture_output=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", errors="replace"))

    # --- doctor ---

    def test_doctor_tiered_disk_thresholds(self) -> None:
        # 2D track: < 5 GB warns (exit 0), >= 5 GB ok (exit 0)
        p_2d_warn = run_cli(
            [
                "doctor",
                "--track",
                "track2_2d",
                "--probe-os",
                "windows",
                "--probe-arch",
                "x86_64",
                "--probe-free-gb",
                "4.2",
                "--probe-tools",
                "chromium,ffmpeg,ffprobe",
                "--json",
            ]
        )
        self.assertEqual(p_2d_warn.returncode, 0, p_2d_warn.stderr.decode("utf-8", errors="replace"))
        data = decode_json_stdout(p_2d_warn)
        self.assertEqual(data["disk"]["status"], "warning")
        self.assertEqual(data["disk"]["warn_gb"], 5)

        p_2d_ok = run_cli(
            [
                "doctor",
                "--track",
                "track2_2d",
                "--probe-os",
                "windows",
                "--probe-arch",
                "x86_64",
                "--probe-free-gb",
                "6.0",
                "--probe-tools",
                "chromium,ffmpeg,ffprobe",
                "--json",
            ]
        )
        self.assertEqual(p_2d_ok.returncode, 0)
        self.assertEqual(decode_json_stdout(p_2d_ok)["disk"]["status"], "ok")

        # 3D track: 10..20 GB warns (exit 0); < 10 GB blocks (exit 1)
        p_3d_warn = run_cli(
            [
                "doctor",
                "--track",
                "track1_3d",
                "--probe-os",
                "macos",
                "--probe-arch",
                "arm64",
                "--probe-free-gb",
                "15.5",
                "--probe-tools",
                "clang++,metal,ffmpeg,ffprobe",
                "--json",
            ]
        )
        self.assertEqual(p_3d_warn.returncode, 0)
        d3_warn = decode_json_stdout(p_3d_warn)
        self.assertEqual(d3_warn["disk"]["status"], "warning")
        self.assertEqual(d3_warn["disk"]["warn_gb"], 20)
        self.assertEqual(d3_warn["disk"]["block_gb"], 10)

        p_3d_block = run_cli(
            [
                "doctor",
                "--track",
                "track1_3d",
                "--probe-os",
                "macos",
                "--probe-arch",
                "arm64",
                "--probe-free-gb",
                "9.8",
                "--probe-tools",
                "clang++,metal,ffmpeg,ffprobe",
                "--json",
            ]
        )
        self.assertEqual(p_3d_block.returncode, 1)
        self.assertEqual(decode_json_stdout(p_3d_block)["disk"]["status"], "block")

        # Persistent multi-round on 2D also enforces 20 GB warn / 10 GB block
        p_multi_block = run_cli(
            [
                "doctor",
                "--track",
                "track2_2d",
                "--persistent-multi-round",
                "--probe-os",
                "linux",
                "--probe-arch",
                "x86_64",
                "--probe-free-gb",
                "8.0",
                "--probe-tools",
                "chromium,ffmpeg",
                "--json",
            ]
        )
        self.assertEqual(p_multi_block.returncode, 1)
        self.assertEqual(decode_json_stdout(p_multi_block)["disk"]["status"], "block")

    def test_doctor_track1_prefers_webgl2_fallback_before_degrading(self) -> None:
        # Windows without C++ compiler, but Chromium + FFmpeg ready -> Track 1 picks webgl2_threejs fallback
        p_fallback = run_cli(
            [
                "doctor",
                "--track",
                "track1_3d",
                "--probe-os",
                "windows",
                "--probe-arch",
                "x86_64",
                "--probe-free-gb",
                "40.0",
                "--probe-tools",
                "chromium,playwright,ffmpeg,ffprobe",
                "--json",
            ]
        )
        self.assertEqual(p_fallback.returncode, 0, p_fallback.stderr.decode("utf-8", errors="replace"))
        data = decode_json_stdout(p_fallback)
        t1 = data["tracks"]["track1_3d"]
        self.assertEqual(t1["status"], "fallback_ready")
        self.assertEqual(t1["selected_backend"], "webgl2_threejs")
        self.assertIsNone(t1["degradation"])

        # Neither native C++ nor browser+ffmpeg ready -> triggers no_local_render_toolchain
        p_degraded = run_cli(
            [
                "doctor",
                "--track",
                "track1_3d",
                "--probe-os",
                "windows",
                "--probe-arch",
                "x86_64",
                "--probe-free-gb",
                "40.0",
                "--probe-tools",
                "",
                "--json",
            ]
        )
        self.assertEqual(p_degraded.returncode, 0)
        d_deg = decode_json_stdout(p_degraded)["tracks"]["track1_3d"]
        self.assertEqual(d_deg["status"], "degraded")
        self.assertIsNone(d_deg["selected_backend"])
        self.assertEqual(d_deg["degradation"], "no_local_render_toolchain")

    def test_doctor_output_writes_utf8_lf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_path = Path(tmp) / "doctor-report.json"
            proc = run_cli(
                [
                    "doctor",
                    "--track",
                    "track2_2d",
                    "--probe-os",
                    "linux",
                    "--probe-arch",
                    "x86_64",
                    "--probe-free-gb",
                    "25.0",
                    "--probe-tools",
                    "chromium,ffmpeg",
                    "--json",
                    "--output",
                    str(out_path),
                ]
            )
            self.assertEqual(proc.returncode, 0)
            raw = out_path.read_bytes()
            self.assertNotIn(b"\r\n", raw, "--output must use LF newlines")
            parsed = json.loads(raw.decode("utf-8"))
            self.assertEqual(parsed["os"], "linux")

    # --- validate ---

    def test_validate_accepts_valid_fixtures_and_bom_stdin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name in (
                "valid_track1_macos_metal.json",
                "valid_track2_windows.json",
                "valid_track3_hybrid.json",
            ):
                fixture = FIXTURES_DIR / name
                proc = run_cli(["validate", str(fixture), "--project-root", str(root), "--json"])
                self.assertEqual(proc.returncode, 0, f"{name} failed: {proc.stdout.decode('utf-8', errors='replace')}")
                res = decode_json_stdout(proc)
                self.assertTrue(res["ok"])

            # UTF-8 BOM via '-' stdin produces identical pass and writes zero files in cwd
            bom_bytes = b"\xef\xbb\xbf" + (FIXTURES_DIR / "valid_track2_windows.json").read_bytes()
            before = list(root.rglob("*"))
            proc_stdin = run_cli(
                ["validate", "-", "--project-root", str(root), "--json"],
                input_bytes=bom_bytes,
                cwd=root,
            )
            self.assertEqual(proc_stdin.returncode, 0, proc_stdin.stdout.decode("utf-8", errors="replace"))
            self.assertTrue(decode_json_stdout(proc_stdin)["ok"])
            self.assertEqual(list(root.rglob("*")), before, "stdin validate must write zero temp files")

    def test_validate_rejects_bad_resolution_fps_and_beat_fields(self) -> None:
        base = load_fixture_json("valid_track2_windows.json")
        cases = []

        # Non-positive / boolean resolution & fps
        bad_res = copy.deepcopy(base)
        bad_res["resolution"] = {"width": 0, "height": 1080}
        cases.append(("zero_width", bad_res, "resolution"))

        bad_bool_fps = copy.deepcopy(base)
        bad_bool_fps["fps"] = True
        cases.append(("bool_fps", bad_bool_fps, "fps"))

        # Missing visual_focus / empty camera_motion / empty string on_screen_copy (must be null or non-empty)
        bad_focus = copy.deepcopy(base)
        bad_focus["beat_sheet"][0]["visual_focus"] = "   "
        cases.append(("empty_visual_focus", bad_focus, "visual_focus"))

        bad_cam = copy.deepcopy(base)
        del bad_cam["beat_sheet"][0]["camera_motion"]
        cases.append(("missing_camera_motion", bad_cam, "camera_motion"))

        bad_copy = copy.deepcopy(base)
        bad_copy["beat_sheet"][1]["on_screen_copy"] = ""
        cases.append(("empty_str_copy", bad_copy, "on_screen_copy"))

        bad_sound = copy.deepcopy(base)
        bad_sound["beat_sheet"][1]["sound_cue"] = ""
        cases.append(("empty_str_sound", bad_sound, "sound_cue"))

        with tempfile.TemporaryDirectory() as tmp:
            for label, payload, expected_token in cases:
                proc = run_cli(
                    ["validate", "-", "--project-root", tmp, "--json"],
                    input_bytes=json.dumps(payload).encode("utf-8"),
                )
                self.assertEqual(proc.returncode, 1, f"Case {label} should exit 1")
                res = decode_json_stdout(proc)
                self.assertFalse(res["ok"])
                joined = " ".join(res["errors"]).lower()
                self.assertIn(expected_token, joined, f"Case {label} errors missing '{expected_token}': {res['errors']}")

    def test_validate_rejects_non_macos_metal_blender_timeline_gaps_and_asset_violations(self) -> None:
        base = load_fixture_json("valid_track1_macos_metal.json")

        # 1. Non-macOS selecting metal -> error + cross-platform alternative hint
        win_metal = copy.deepcopy(base)
        win_metal["target_os"] = "windows"
        with tempfile.TemporaryDirectory() as tmp:
            p1 = run_cli(["validate", "-", "--project-root", tmp, "--json"], input_bytes=json.dumps(win_metal).encode("utf-8"))
            self.assertEqual(p1.returncode, 1)
            errs = " ".join(decode_json_stdout(p1)["errors"]).lower()
            self.assertIn("metal", errs)
            self.assertIn("vulkan", errs)

            # 2. Blender rejected as default backend
            blender = copy.deepcopy(base)
            blender["backend"] = "blender"
            p_bl = run_cli(["validate", "-", "--project-root", tmp, "--json"], input_bytes=json.dumps(blender).encode("utf-8"))
            self.assertEqual(p_bl.returncode, 1)

            # 3. Beat Sheet gap
            gap = copy.deepcopy(base)
            gap["beat_sheet"][1]["start"] = 7.0
            p_gap = run_cli(["validate", "-", "--project-root", tmp, "--json"], input_bytes=json.dumps(gap).encode("utf-8"))
            self.assertEqual(p_gap.returncode, 1)
            self.assertIn("gap", " ".join(decode_json_stdout(p_gap)["errors"]).lower())

            # 4. Beat Sheet overlap
            overlap = copy.deepcopy(base)
            overlap["beat_sheet"][1]["start"] = 5.0
            p_ov = run_cli(["validate", "-", "--project-root", tmp, "--json"], input_bytes=json.dumps(overlap).encode("utf-8"))
            self.assertEqual(p_ov.returncode, 1)
            self.assertIn("overlap", " ".join(decode_json_stdout(p_ov)["errors"]).lower())

            # 5. Beat Sheet total duration mismatch
            mismatch = copy.deepcopy(base)
            mismatch["duration_seconds"] = 25.0
            p_mm = run_cli(["validate", "-", "--project-root", tmp, "--json"], input_bytes=json.dumps(mismatch).encode("utf-8"))
            self.assertEqual(p_mm.returncode, 1)
            self.assertIn("duration", " ".join(decode_json_stdout(p_mm)["errors"]).lower())

            # 6. pure_code with declared_assets -> rejected
            bad_pure = copy.deepcopy(base)
            bad_pure["declared_assets"] = ["assets/sneak.png"]
            p_pure = run_cli(["validate", "-", "--project-root", tmp, "--json"], input_bytes=json.dumps(bad_pure).encode("utf-8"))
            self.assertEqual(p_pure.returncode, 1)

            # 7. hybrid without declared_assets -> rejected
            bad_hybrid = copy.deepcopy(base)
            bad_hybrid["asset_mode"] = "hybrid"
            bad_hybrid["declared_assets"] = []
            p_hyb = run_cli(["validate", "-", "--project-root", tmp, "--json"], input_bytes=json.dumps(bad_hybrid).encode("utf-8"))
            self.assertEqual(p_hyb.returncode, 1)

            # 8. Invalid JSON -> exit 2
            p_bad_json = run_cli(["validate", "-", "--project-root", tmp, "--json"], input_bytes=b"{not-json")
            self.assertEqual(p_bad_json.returncode, 2)

    # --- path boundary & plan-cleanup ---

    def test_scratch_dir_path_security_across_validate_and_plan_cleanup(self) -> None:
        base = load_fixture_json("valid_track2_windows.json")
        with tempfile.TemporaryDirectory() as outer_tmp:
            outer = Path(outer_tmp)
            project_root = outer / "project"
            outside_target = outer / "outside-secret"
            project_root.mkdir()
            outside_target.mkdir()
            (outside_target / "secret.txt").write_text("do-not-touch", encoding="utf-8")

            link_path = project_root / "escape-link"
            link_created = _create_dir_link_or_junction(link_path, outside_target)

            bad_scratch_values = [
                "",
                ".",
                "..",
                "../outside-secret",
                "sub/../../outside-secret",
                str(outer.anchor or "/"),
                str(outside_target),
            ]
            if link_created:
                bad_scratch_values.append("escape-link")
                bad_scratch_values.append("escape-link/nested")

            for bad_val in bad_scratch_values:
                payload = copy.deepcopy(base)
                payload["scratch_dir"] = bad_val
                raw = json.dumps(payload).encode("utf-8")
                bp_file = project_root / "bp.json"
                bp_file.write_bytes(raw)

                for subcmd in ("validate", "plan-cleanup"):
                    for input_arg, stdin_bytes in ((str(bp_file), None), ("-", raw)):
                        proc = run_cli(
                            [subcmd, input_arg, "--project-root", str(project_root), "--json"],
                            input_bytes=stdin_bytes,
                            cwd=outer,
                        )
                        self.assertEqual(
                            proc.returncode,
                            1,
                            f"{subcmd} ({input_arg}) must reject unsafe scratch_dir={bad_val!r}, got {proc.returncode}: {proc.stdout.decode('utf-8', errors='replace')}",
                        )

            self.assertTrue(link_created, "Expected symlink or Windows junction to be created for escape test")

            # Verify default --project-root (omitted -> uses CWD) behaves consistently for file and '-' stdin
            good_payload = copy.deepcopy(base)
            good_raw = json.dumps(good_payload).encode("utf-8")
            good_bp = outer / "external-bp.json"
            good_bp.write_bytes(good_raw)
            for subcmd in ("validate", "plan-cleanup"):
                p_file_cwd = run_cli([subcmd, str(good_bp), "--json"], cwd=project_root)
                p_stdin_cwd = run_cli([subcmd, "-", "--json"], input_bytes=good_raw, cwd=project_root)
                self.assertEqual(p_file_cwd.returncode, 0, p_file_cwd.stdout.decode("utf-8", errors="replace"))
                self.assertEqual(p_stdin_cwd.returncode, 0, p_stdin_cwd.stdout.decode("utf-8", errors="replace"))
                self.assertEqual(
                    decode_json_stdout(p_file_cwd)["scratch_dir_relative"],
                    decode_json_stdout(p_stdin_cwd)["scratch_dir_relative"],
                )

    def test_plan_cleanup_three_write_boundary_scenarios(self) -> None:
        base = load_fixture_json("valid_track2_windows.json")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            scratch = root / ".code-video-scratch" / "ink-explainer"
            scratch.mkdir(parents=True)
            frame_a = scratch / "frame_0001.png"
            frame_b = scratch / "nested" / "frame_0002.png"
            frame_b.parent.mkdir()
            frame_a.write_bytes(b"A" * 128)
            frame_b.write_bytes(b"B" * 256)

            raw_bp = json.dumps(base).encode("utf-8")

            def snapshot(directory: Path) -> dict[str, bytes]:
                return {
                    p.relative_to(directory).as_posix(): p.read_bytes()
                    for p in sorted(directory.rglob("*"))
                    if p.is_file()
                }

            root_before = snapshot(root)
            scratch_before = snapshot(scratch)

            # Scenario 1: default stdout call -> ZERO disk writes anywhere
            p_stdout = run_cli(
                ["plan-cleanup", "-", "--project-root", str(root), "--json"],
                input_bytes=raw_bp,
                cwd=root,
            )
            self.assertEqual(p_stdout.returncode, 0, p_stdout.stderr.decode("utf-8", errors="replace"))
            data = decode_json_stdout(p_stdout)
            self.assertTrue(data["ok"])
            self.assertTrue(data["exists"])
            self.assertEqual(data["file_count"], 2)
            self.assertEqual(data["total_bytes"], 384)
            self.assertTrue(data["requires_user_confirmation"])
            self.assertEqual(snapshot(root), root_before, "Default stdout plan-cleanup must perform zero disk writes")

            # Scenario 2: explicit --output OUTSIDE scratch_dir -> writes report only, scratch_dir untouched
            out_report = root / "cleanup-plan.json"
            p_out = run_cli(
                ["plan-cleanup", "-", "--project-root", str(root), "--json", "--output", str(out_report)],
                input_bytes=raw_bp,
                cwd=root,
            )
            self.assertEqual(p_out.returncode, 0, p_out.stderr.decode("utf-8", errors="replace"))
            self.assertTrue(out_report.is_file())
            out_raw = out_report.read_bytes()
            self.assertNotIn(b"\r\n", out_raw)
            self.assertEqual(json.loads(out_raw.decode("utf-8"))["total_bytes"], 384)
            self.assertEqual(snapshot(scratch), scratch_before, "scratch_dir must remain untouched")

            # Scenario 3: --output INSIDE scratch_dir -> exit 2 refusal, no file created inside scratch_dir
            bad_out = scratch / "forbidden-report.json"
            p_bad_out = run_cli(
                ["plan-cleanup", "-", "--project-root", str(root), "--json", "--output", str(bad_out)],
                input_bytes=raw_bp,
                cwd=root,
            )
            self.assertEqual(p_bad_out.returncode, 2, "plan-cleanup --output inside scratch_dir must exit 2")
            self.assertFalse(bad_out.exists(), "Refused --output inside scratch_dir must not create file")
            self.assertEqual(snapshot(scratch), scratch_before)

    def test_review_regressions_declared_assets_file_scratch_and_validate_output_guard(self) -> None:
        base = load_fixture_json("valid_track3_hybrid.json")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # 1. Safe relative declared_assets containing 'home' or 'users' segments must PASS
            ok_rel = copy.deepcopy(base)
            ok_rel["declared_assets"] = ["assets/home/hero.png", "assets/users/list.mp4"]
            p_ok = run_cli(["validate", "-", "--project-root", str(root), "--json"], input_bytes=json.dumps(ok_rel).encode("utf-8"))
            self.assertEqual(p_ok.returncode, 0, p_ok.stdout.decode("utf-8", errors="replace"))

            # 2. Root-relative leading '/' or '\\' declared_assets must FAIL
            for bad_asset in ("/etc/passwd.png", "\\Windows\\win.png", "../escape.mp4"):
                bad_bp = copy.deepcopy(base)
                bad_bp["declared_assets"] = [bad_asset]
                p_bad = run_cli(["validate", "-", "--project-root", str(root), "--json"], input_bytes=json.dumps(bad_bp).encode("utf-8"))
                self.assertEqual(p_bad.returncode, 1, f"Expected reject for declared_asset={bad_asset!r}")

            # 3. Existing regular file at scratch_dir path must FAIL validate and plan-cleanup
            existing_file = root / "not-a-dir.txt"
            existing_file.write_text("file", encoding="utf-8")
            file_bp = copy.deepcopy(base)
            file_bp["scratch_dir"] = "not-a-dir.txt"
            for subcmd in ("validate", "plan-cleanup"):
                p_f = run_cli([subcmd, "-", "--project-root", str(root), "--json"], input_bytes=json.dumps(file_bp).encode("utf-8"))
                self.assertEqual(p_f.returncode, 1, f"{subcmd} must reject existing regular file as scratch_dir")

            # 4. validate and compile refuse --output inside scratch_dir (exit 2)
            scratch = root / ".code-video-scratch" / "cli-demo"
            scratch.mkdir(parents=True)
            bad_out = scratch / "report.json"
            raw_bp = json.dumps(base).encode("utf-8")
            for subcmd in ("validate", "compile"):
                p_out = run_cli([subcmd, "-", "--project-root", str(root), "--output", str(bad_out)], input_bytes=raw_bp)
                self.assertEqual(p_out.returncode, 2, f"{subcmd} must exit 2 when --output targets scratch_dir")
                self.assertFalse(bad_out.exists())

            # 5. doctor supports macos x86_64 metal consistency
            p_mac_x64 = run_cli(
                [
                    "doctor",
                    "--track",
                    "track1_3d",
                    "--probe-os",
                    "macos",
                    "--probe-arch",
                    "x86_64",
                    "--probe-free-gb",
                    "30.0",
                    "--probe-tools",
                    "clang++,metal,ffmpeg",
                    "--json",
                ]
            )
            self.assertEqual(p_mac_x64.returncode, 0)
            self.assertEqual(decode_json_stdout(p_mac_x64)["tracks"]["track1_3d"]["selected_backend"], "metal")


if __name__ == "__main__":
    unittest.main()
