#!/usr/bin/env python3
"""Zero-dependency Python stdlib deterministic CLI for the code-video skill.

Subcommands:
  doctor        Read-only OS/toolchain probe and tiered disk preflight.
  validate      Validate Video Blueprint JSON structure, OS/track fit, Beat Sheet,
                Pure-Code Contract, decoupled audio, and safe scratch_dir.
  compile       Compile a validated Video Blueprint into a model-tailored execution
                brief and second-round iteration template (Astra/Neon/Opus/Generic).
  audit         Static audit for Deterministic Seek Contract, Pure-Code Contract
                (fail-closed hybrid allowlist), and source/script privacy leaks.
  plan-cleanup  Read-only inventory of declared scratch_dir with confirmation guide.

Exit codes:
  0  Passed / ready / warning-only
  1  Validation failure, audit violation, unsafe scratch_dir, or disk block
  2  CLI usage error, invalid/unreadable input, missing required flag, or unsafe --output
"""

from __future__ import annotations

import argparse
import ctypes
import json
import math
import os
import platform
import re
import shutil
import sys
from pathlib import Path, PurePosixPath
from typing import Any, Sequence

VALID_TRACKS = ("track1_3d", "track2_2d", "track3_product")
VALID_OS = ("macos", "windows", "linux")
VALID_PROFILES = ("astra", "neon", "opus", "generic")
VALID_ASSET_MODES = ("pure_code", "hybrid")
VALID_AUDIO_MODES = ("none", "procedural_webaudio", "user_supplied_file", "local_tts")

TRACK_BACKENDS: dict[str, tuple[str, ...]] = {
    "track1_3d": ("metal", "vulkan", "opengl", "webgpu", "webgl2_threejs"),
    "track2_2d": ("canvas2d_svg", "webgl2_threejs"),
    "track3_product": ("ui_reconstruct", "scripted_capture"),
}

DISK_WARN_2D_GB = 5
DISK_WARN_3D_GB = 20
DISK_BLOCK_3D_GB = 10
TIMELINE_EPS = 1e-6


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", newline="\n")


def is_strict_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def is_strict_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def normalize_os_name(raw: str | None = None) -> str:
    if raw:
        low = raw.strip().lower()
        if low in ("darwin", "mac", "macos", "osx"):
            return "macos"
        if low in ("win", "win32", "windows"):
            return "windows"
        if low == "linux":
            return "linux"
        return low
    sys_name = platform.system().lower()
    if sys_name == "darwin":
        return "macos"
    if sys_name.startswith("win"):
        return "windows"
    return "linux"


def normalize_arch(raw: str | None = None) -> str:
    val = (raw or platform.machine() or "unknown").strip().lower()
    if val in ("arm64", "aarch64"):
        return "arm64"
    if val in ("amd64", "x86_64", "x64"):
        return "x86_64"
    return val


def norm_fs_path(path: str | Path) -> str:
    resolved = os.path.realpath(os.path.abspath(str(path)))
    if sys.platform.startswith("win"):
        return os.path.normcase(resolved)
    return resolved


def is_link_or_junction(path: str | Path) -> bool:
    raw = str(path)
    if not os.path.lexists(raw):
        return False
    try:
        if os.path.islink(raw):
            return True
        os_isjunction = getattr(os.path, "isjunction", None)
        if callable(os_isjunction) and os_isjunction(raw):
            return True
    except OSError:
        return True
    if sys.platform.startswith("win"):
        try:
            get_attrs = ctypes.windll.kernel32.GetFileAttributesW
            get_attrs.argtypes = [ctypes.c_wchar_p]
            get_attrs.restype = ctypes.c_uint32
            attrs = int(get_attrs(raw))
            if attrs != 0xFFFFFFFF and (attrs & 0x400):
                return True
        except Exception:
            return False
    return False


def _base_prefix(base: Path) -> tuple[str, str]:
    b = norm_fs_path(base)
    sep = os.sep
    return b, b if b.endswith(sep) else b + sep


def is_strictly_under(child: Path, base: Path) -> bool:
    c = norm_fs_path(child)
    _, b_prefix = _base_prefix(base)
    return c.startswith(b_prefix)


def is_same_or_under(child: Path, base: Path) -> bool:
    c = norm_fs_path(child)
    b, b_prefix = _base_prefix(base)
    return c == b or c.startswith(b_prefix)


def _has_windows_drive_or_unc(raw: str) -> bool:
    if raw.startswith("\\\\") or raw.startswith("//"):
        return True
    if len(raw) >= 2 and raw[0].isalpha() and raw[1] == ":":
        return True
    return False


def resolve_safe_scratch_dir(raw_scratch: Any, project_root: Path) -> tuple[Path | None, list[str]]:
    """Resolve scratch_dir strictly within trusted project_root, blocking escapes and links/junctions."""
    errors: list[str] = []
    if not isinstance(raw_scratch, str) or not raw_scratch.strip():
        return None, ["scratch_dir must be a non-empty relative path inside project_root"]

    cleaned = raw_scratch.strip()
    if cleaned in (".", "./", ".\\", "/", "\\"):
        return None, ["scratch_dir must not be empty, '.', or filesystem root"]

    if Path(cleaned).is_absolute() or _has_windows_drive_or_unc(cleaned) or cleaned.startswith(("/", "\\")):
        return None, [
            f"scratch_dir '{cleaned}' must be a relative path inside project_root "
            "(absolute, root, or out-of-bounds paths are rejected)"
        ]

    posix_parts = PurePosixPath(cleaned.replace("\\", "/")).parts
    if not posix_parts or any(part == ".." for part in posix_parts):
        return None, [f"scratch_dir '{cleaned}' must not contain parent directory traversal ('..')"]

    norm_parts = [p for p in posix_parts if p not in ("", ".")]
    if not norm_parts:
        return None, ["scratch_dir must name a subdirectory inside project_root"]

    root_real = Path(os.path.realpath(str(project_root)))

    # Walk every segment from project_root downward to catch existing symlinks or Windows junctions
    cur = root_real
    for part in norm_parts:
        cur = cur / part
        if is_link_or_junction(cur):
            target_real = Path(os.path.realpath(str(cur)))
            if not is_strictly_under(target_real, root_real):
                return None, [
                    f"scratch_dir '{cleaned}' traverses a symlink or junction ('{part}') "
                    "whose real target escapes project_root"
                ]
            return None, [
                f"scratch_dir '{cleaned}' must not traverse a symlink or junction ('{part}')"
            ]

    resolved = Path(os.path.realpath(str(cur)))
    if not is_strictly_under(resolved, root_real):
        return None, [f"scratch_dir '{cleaned}' resolves outside project_root"]
    if resolved.exists() and not resolved.is_dir():
        return None, [f"scratch_dir '{cleaned}' points to an existing file rather than a directory"]

    return resolved, errors


def read_input_text(source: str) -> tuple[str | None, str | None]:
    """Read UTF-8 (with optional BOM) from file path or '-' stdin without creating temp files."""
    if source == "-":
        try:
            raw = sys.stdin.buffer.read()
            return raw.decode("utf-8-sig"), None
        except Exception as exc:
            return None, f"Failed to read UTF-8 input from stdin: {exc}"
    path = Path(source)
    if not path.is_file():
        return None, f"Input file not found: {source}"
    try:
        return path.read_text(encoding="utf-8-sig"), None
    except Exception as exc:
        return None, f"Failed to read UTF-8 file '{source}': {exc}"


def load_json_input(source: str) -> tuple[dict[str, Any] | None, str | None]:
    text, err = read_input_text(source)
    if err is not None or text is None:
        return None, err
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        return None, f"Invalid JSON input: {exc}"
    if not isinstance(data, dict):
        return None, "Video Blueprint root must be a JSON object"
    return data, None


def write_utf8_lf(path: Path, content: str) -> None:
    normalized = content.replace("\r\n", "\n").replace("\r", "\n")
    if not normalized.endswith("\n"):
        normalized += "\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(normalized)


def emit_output(
    payload: dict[str, Any],
    human_text: str,
    *,
    as_json: bool,
    output_path: str | None,
) -> None:
    rendered = json.dumps(payload, ensure_ascii=False, indent=2) if as_json else human_text
    if output_path:
        write_utf8_lf(Path(output_path), rendered)
    print(rendered)


# --- doctor implementation ---


def _probe_live_tools(os_name: str) -> set[str]:
    found: set[str] = set()
    binary_map = {
        "clang++": ("clang++",),
        "g++": ("g++",),
        "cl": ("cl",),
        "vulkan": ("vulkaninfo", "glslc", "glslangValidator"),
        "opengl": ("glxinfo", "wglinfo", "eglinfo"),
        "webgpu": ("tint", "dawn", "wgpu-info"),
        "chromium": ("chromium", "chromium-browser", "google-chrome", "chrome", "msedge"),
        "playwright": ("playwright",),
        "node": ("node",),
        "ffmpeg": ("ffmpeg",),
        "ffprobe": ("ffprobe",),
    }
    for canonical, candidates in binary_map.items():
        if any(shutil.which(cmd) for cmd in candidates):
            found.add(canonical)
    if os_name == "macos":
        if shutil.which("xcrun"):
            found.add("metal")
        if Path("/System/Library/Frameworks/OpenGL.framework").exists():
            found.add("opengl")
    elif os_name == "windows":
        sys_root = os.environ.get("SystemRoot")
        if sys_root and (Path(sys_root) / "System32" / "opengl32.dll").is_file():
            found.add("opengl")
    elif os_name == "linux":
        for gl_lib in ("/usr/lib/x86_64-linux-gnu/libGL.so.1", "/usr/lib/aarch64-linux-gnu/libGL.so.1", "/usr/lib64/libGL.so.1"):
            if Path(gl_lib).exists():
                found.add("opengl")
                break
    if os.environ.get("VULKAN_SDK"):
        found.add("vulkan")
    if os.environ.get("DAWN_ROOT") or os.environ.get("WGPU_NATIVE_PATH"):
        found.add("webgpu")
    return found


def _evaluate_track_toolchain(track: str, os_name: str, arch: str, tools: set[str]) -> dict[str, Any]:
    has_cpp = bool(tools & {"clang++", "g++", "cl"})
    has_browser = bool(tools & {"chromium", "playwright"})
    has_ffmpeg = "ffmpeg" in tools

    if track == "track1_3d":
        if os_name == "macos":
            primary_backend = "metal"
            primary_ready = has_cpp and ("metal" in tools) and has_ffmpeg
            primary_missing = [
                item
                for item, ok in (("C++ compiler (clang++/g++)", has_cpp), ("Metal SDK (xcrun/metal)", "metal" in tools), ("ffmpeg", has_ffmpeg))
                if not ok
            ]
        else:
            native_gpu = next((g for g in ("vulkan", "opengl", "webgpu") if g in tools), None)
            primary_backend = native_gpu or "vulkan"
            primary_ready = has_cpp and (native_gpu is not None) and has_ffmpeg
            primary_missing = [
                item
                for item, ok in (
                    ("C++ compiler (clang++/g++/cl)", has_cpp),
                    ("Native GPU SDK (vulkan/opengl/webgpu)", native_gpu is not None),
                    ("ffmpeg", has_ffmpeg),
                )
                if not ok
            ]

        if primary_ready:
            return {
                "track": track,
                "status": "ready",
                "primary_backend": primary_backend,
                "fallback_backend": "webgl2_threejs",
                "selected_backend": primary_backend,
                "degradation": None,
                "missing_tools": [],
                "note": f"Primary native 3D backend '{primary_backend}' is available.",
            }

        fallback_ready = has_browser and has_ffmpeg
        if fallback_ready:
            return {
                "track": track,
                "status": "fallback_ready",
                "primary_backend": primary_backend,
                "fallback_backend": "webgl2_threejs",
                "selected_backend": "webgl2_threejs",
                "degradation": None,
                "missing_tools": primary_missing,
                "note": (
                    f"Primary native backend '{primary_backend}' unavailable ({', '.join(primary_missing)}); "
                    "selected declared zero-toolchain fallback 'webgl2_threejs' (browser capture + ffmpeg)."
                ),
            }

        fallback_missing = [
            item
            for item, ok in (("chromium/playwright", has_browser), ("ffmpeg", has_ffmpeg))
            if not ok
        ]
        return {
            "track": track,
            "status": "degraded",
            "primary_backend": primary_backend,
            "fallback_backend": "webgl2_threejs",
            "selected_backend": None,
            "degradation": "no_local_render_toolchain",
            "missing_tools": sorted(set(primary_missing + fallback_missing)),
            "note": (
                "Neither native C++ GPU backend nor WebGL2/Three.js fallback has minimum tools; "
                "degrade cleanly to Video Blueprint + compiled cross-model prompt package."
            ),
        }

    primary_backend = "canvas2d_svg" if track == "track2_2d" else "ui_reconstruct"
    missing = [
        item
        for item, ok in (("chromium/playwright", has_browser), ("ffmpeg", has_ffmpeg))
        if not ok
    ]
    if not missing:
        return {
            "track": track,
            "status": "ready",
            "primary_backend": primary_backend,
            "fallback_backend": None,
            "selected_backend": primary_backend,
            "degradation": None,
            "missing_tools": [],
            "note": f"Local browser capture + ffmpeg toolchain ready for {track}.",
        }
    return {
        "track": track,
        "status": "degraded",
        "primary_backend": primary_backend,
        "fallback_backend": None,
        "selected_backend": None,
        "degradation": "no_local_render_toolchain",
        "missing_tools": missing,
        "note": (
            f"Missing {', '.join(missing)} for {track}; "
            "degrade cleanly to Video Blueprint + compiled cross-model prompt package."
        ),
    }


def _evaluate_disk(free_gb: float, track_arg: str, persistent_multi_round: bool) -> dict[str, Any]:
    is_heavy = persistent_multi_round or track_arg in ("track1_3d", "all")
    if is_heavy:
        warn_gb = DISK_WARN_3D_GB
        block_gb: int | None = DISK_BLOCK_3D_GB
        tier = "3d_or_persistent_multi_round"
        if free_gb < block_gb:
            status = "block"
            message = (
                f"Free disk space {free_gb:.2f} GB is below {block_gb} GB block threshold "
                "for 3D or persistent multi-round rendering."
            )
        elif free_gb < warn_gb:
            status = "warning"
            message = (
                f"Free disk space {free_gb:.2f} GB is below {warn_gb} GB warning threshold "
                "for 3D or persistent multi-round rendering."
            )
        else:
            status = "ok"
            message = f"Free disk space {free_gb:.2f} GB meets >= {warn_gb} GB threshold."
    else:
        warn_gb = DISK_WARN_2D_GB
        block_gb = None
        tier = "2d_or_product_demo"
        if free_gb < warn_gb:
            status = "warning"
            message = (
                f"Free disk space {free_gb:.2f} GB is below {warn_gb} GB warning threshold "
                "for 2D/product-demo rendering."
            )
        else:
            status = "ok"
            message = f"Free disk space {free_gb:.2f} GB meets >= {warn_gb} GB threshold."

    return {
        "free_gb": round(free_gb, 2),
        "tier": tier,
        "warn_gb": warn_gb,
        "block_gb": block_gb,
        "status": status,
        "message": message,
    }


def cmd_doctor(args: argparse.Namespace) -> int:
    os_name = normalize_os_name(args.probe_os)
    if os_name not in VALID_OS:
        print(f"Unsupported --probe-os value: {args.probe_os}", file=sys.stderr)
        return 2
    arch = normalize_arch(args.probe_arch)

    if args.probe_free_gb is not None:
        if not math.isfinite(args.probe_free_gb) or args.probe_free_gb < 0:
            print("--probe-free-gb must be a non-negative finite number", file=sys.stderr)
            return 2
        free_gb = float(args.probe_free_gb)
    else:
        target = Path(args.path).resolve()
        if not target.exists():
            print(f"Path does not exist for disk check: {args.path}", file=sys.stderr)
            return 2
        usage = shutil.disk_usage(str(target))
        free_gb = usage.free / (1024 ** 3)

    if args.probe_tools is not None:
        tools = {tok.strip().lower() for tok in args.probe_tools.split(",") if tok.strip()}
    else:
        tools = _probe_live_tools(os_name)

    selected_tracks = list(VALID_TRACKS) if args.track == "all" else [args.track]
    track_reports = {t: _evaluate_track_toolchain(t, os_name, arch, tools) for t in selected_tracks}
    disk_report = _evaluate_disk(free_gb, args.track, bool(args.persistent_multi_round))

    ok = disk_report["status"] != "block"
    payload = {
        "ok": ok,
        "command": "doctor",
        "os": os_name,
        "arch": arch,
        "detected_tools": sorted(tools),
        "disk": disk_report,
        "tracks": track_reports,
        "python_cli_axis": "available",
    }

    lines = [
        f"code-video doctor ({os_name}/{arch})",
        f"Disk [{disk_report['status'].upper()}]: {disk_report['message']}",
    ]
    for t, rep in track_reports.items():
        lines.append(
            f"  - {t}: {rep['status']} (selected={rep['selected_backend'] or 'none'}, "
            f"degradation={rep['degradation'] or 'none'})"
        )

    emit_output(payload, "\n".join(lines), as_json=args.json, output_path=args.output)
    return 0 if ok else 1


# --- validate implementation ---


def _validate_declared_assets(raw_assets: Any, asset_mode: Any) -> tuple[list[str], list[str]]:
    """Validate declared_assets entries as safe relative paths matching asset_mode."""
    errors: list[str] = []
    normalized: list[str] = []
    if not isinstance(raw_assets, list) or not all(isinstance(a, str) and a.strip() for a in raw_assets):
        return [], ["declared_assets must be a list of non-empty relative path strings"]

    for asset in raw_assets:
        cleaned = asset.strip()
        if (
            cleaned.startswith(("/", "\\"))
            or Path(cleaned).is_absolute()
            or _has_windows_drive_or_unc(cleaned)
            or ".." in PurePosixPath(cleaned.replace("\\", "/")).parts
        ):
            errors.append(f"declared_assets entry '{cleaned}' must be a safe relative path without leading slash or '..'")
            continue
        if any(pat.search(cleaned) for pat in _USER_PATH_PATTERNS):
            errors.append(f"declared_assets entry '{cleaned}' must not contain host user directory paths")
            continue
        normalized.append(_normalize_asset_ref(cleaned))

    if asset_mode == "pure_code" and raw_assets:
        errors.append(
            "asset_mode 'pure_code' forbids declared_assets; remove them or explicitly switch to asset_mode='hybrid'"
        )
    if asset_mode == "hybrid" and not raw_assets:
        errors.append("asset_mode 'hybrid' requires at least one allowlisted path in declared_assets")
    return normalized, errors


def validate_blueprint_data(data: dict[str, Any], project_root: Path) -> tuple[bool, list[str], list[str], Path | None]:
    errors: list[str] = []
    warnings: list[str] = []

    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        errors.append("title must be a non-empty string")

    track = data.get("track")
    if track not in VALID_TRACKS:
        errors.append(f"track must be one of {list(VALID_TRACKS)}, got {track!r}")

    target_os = data.get("target_os")
    if target_os not in VALID_OS:
        errors.append(f"target_os must be one of {list(VALID_OS)}, got {target_os!r}")

    backend = data.get("backend")
    if isinstance(backend, str) and backend.strip().lower() == "blender":
        errors.append(
            "backend 'blender' is rejected as default renderer (ADR-0009); "
            "use metal (macOS), vulkan/opengl/webgpu (Windows/Linux), or webgl2_threejs fallback"
        )
    elif track in TRACK_BACKENDS:
        allowed_backends = TRACK_BACKENDS[track]
        if backend not in allowed_backends:
            errors.append(f"backend {backend!r} is not valid for track '{track}' (allowed: {list(allowed_backends)})")
        elif backend == "metal" and target_os != "macos":
            errors.append(
                f"backend 'metal' is only supported on target_os='macos' (got target_os={target_os!r}); "
                "use cross-platform alternatives: 'vulkan', 'opengl', 'webgpu', or zero-toolchain 'webgl2_threejs'"
            )

    profile = data.get("profile")
    if profile not in VALID_PROFILES:
        errors.append(f"profile must be one of {list(VALID_PROFILES)}, got {profile!r}")

    asset_mode = data.get("asset_mode")
    if asset_mode not in VALID_ASSET_MODES:
        errors.append(f"asset_mode must be one of {list(VALID_ASSET_MODES)}, got {asset_mode!r}")

    _, asset_errors = _validate_declared_assets(data.get("declared_assets", []), asset_mode)
    errors.extend(asset_errors)

    # Resolution & FPS
    res = data.get("resolution")
    if not isinstance(res, dict):
        errors.append("resolution must be an object with positive integer width and height")
    else:
        w = res.get("width")
        h = res.get("height")
        if not is_strict_int(w) or w <= 0:
            errors.append(f"resolution.width must be a positive integer, got {w!r}")
        if not is_strict_int(h) or h <= 0:
            errors.append(f"resolution.height must be a positive integer, got {h!r}")

    fps = data.get("fps")
    if not is_strict_int(fps) or fps <= 0:
        errors.append(f"fps must be a positive integer, got {fps!r}")

    duration_seconds = data.get("duration_seconds")
    if not is_strict_number(duration_seconds) or float(duration_seconds) <= 0:
        errors.append(f"duration_seconds must be a positive number, got {duration_seconds!r}")

    # Decoupled zero-credential audio
    audio = data.get("audio")
    if not isinstance(audio, dict):
        errors.append("audio must be an object declaring decoupled zero-credential audio strategy")
    else:
        if audio.get("decoupled") is not True:
            errors.append("audio.decoupled must be true (audio rendering/muxing must stay decoupled from video frames)")
        if audio.get("mode") not in VALID_AUDIO_MODES:
            errors.append(f"audio.mode must be one of {list(VALID_AUDIO_MODES)}, got {audio.get('mode')!r}")
        if audio.get("external_api_required", False) is not False:
            errors.append("audio.external_api_required must be false (zero-credential contract)")

    # Safe scratch_dir relative to project_root
    resolved_scratch, scratch_errors = resolve_safe_scratch_dir(data.get("scratch_dir"), project_root)
    errors.extend(scratch_errors)

    # Beat Sheet validation: gapless, non-overlapping, exact duration closure, required semantics
    beats = data.get("beat_sheet")
    if not isinstance(beats, list) or not beats:
        errors.append("beat_sheet must be a non-empty list of beat objects")
    else:
        cursor = 0.0
        for idx, beat in enumerate(beats):
            prefix = f"beat_sheet[{idx}]"
            if not isinstance(beat, dict):
                errors.append(f"{prefix} must be an object")
                continue

            start = beat.get("start")
            dur = beat.get("duration")
            if not is_strict_number(start) or float(start) < 0:
                errors.append(f"{prefix}.start must be a non-negative number, got {start!r}")
            if not is_strict_number(dur) or float(dur) <= 0:
                errors.append(f"{prefix}.duration must be a positive number, got {dur!r}")

            if is_strict_number(start) and is_strict_number(dur):
                s_val = float(start)
                d_val = float(dur)
                if idx == 0 and abs(s_val) > TIMELINE_EPS:
                    errors.append(f"{prefix}.start must begin at 0.0 (got {s_val})")
                elif idx > 0:
                    if s_val > cursor + TIMELINE_EPS:
                        errors.append(f"{prefix} has timeline gap: expected start {cursor:.3f}, got {s_val:.3f}")
                    elif s_val < cursor - TIMELINE_EPS:
                        errors.append(f"{prefix} has timeline overlap: expected start {cursor:.3f}, got {s_val:.3f}")
                cursor = s_val + d_val

            vfocus = beat.get("visual_focus")
            if not isinstance(vfocus, str) or not vfocus.strip():
                errors.append(f"{prefix}.visual_focus must be a non-empty string")

            cmotion = beat.get("camera_motion")
            if not isinstance(cmotion, str) or not cmotion.strip():
                errors.append(f"{prefix}.camera_motion must be a non-empty string")

            if "on_screen_copy" not in beat:
                errors.append(f"{prefix}.on_screen_copy is required (use null for no on-screen copy)")
            else:
                copy_val = beat["on_screen_copy"]
                if copy_val is not None and (not isinstance(copy_val, str) or not copy_val.strip()):
                    errors.append(f"{prefix}.on_screen_copy must be a non-empty string or null")

            if "sound_cue" not in beat:
                errors.append(f"{prefix}.sound_cue is required (use 'none' or null for silent beats)")
            else:
                cue_val = beat["sound_cue"]
                if cue_val is not None and (not isinstance(cue_val, str) or not cue_val.strip()):
                    errors.append(f"{prefix}.sound_cue must be a non-empty string, 'none', or null")

        if is_strict_number(duration_seconds) and float(duration_seconds) > 0:
            if abs(cursor - float(duration_seconds)) > TIMELINE_EPS:
                errors.append(
                    f"beat_sheet total duration ({cursor:.3f}s) does not match duration_seconds ({float(duration_seconds):.3f}s)"
                )

    return len(errors) == 0, errors, warnings, resolved_scratch


def _resolve_project_root(raw: str | None) -> tuple[Path | None, str | None]:
    root = Path(raw) if raw else Path.cwd()
    if not root.is_dir():
        return None, f"--project-root is not an existing directory: {root}"
    return Path(os.path.realpath(str(root))), None


def cmd_validate(args: argparse.Namespace) -> int:
    project_root, root_err = _resolve_project_root(args.project_root)
    if root_err or project_root is None:
        print(root_err, file=sys.stderr)
        return 2

    data, err = load_json_input(args.blueprint)
    if err is not None or data is None:
        print(err, file=sys.stderr)
        return 2

    ok, errors, warnings, resolved_scratch = validate_blueprint_data(data, project_root)
    if args.output and resolved_scratch is not None and _output_targets_scratch(args.output, resolved_scratch):
        print(
            "Error: --output must not point inside scratch_dir (CLI writes only outside scratch_dir).",
            file=sys.stderr,
        )
        return 2

    rel_scratch = None
    if resolved_scratch is not None:
        rel_scratch = resolved_scratch.relative_to(project_root).as_posix()

    payload = {
        "ok": ok,
        "command": "validate",
        "track": data.get("track"),
        "target_os": data.get("target_os"),
        "backend": data.get("backend"),
        "profile": data.get("profile"),
        "asset_mode": data.get("asset_mode"),
        "scratch_dir_relative": rel_scratch,
        "beat_count": len(data["beat_sheet"]) if isinstance(data.get("beat_sheet"), list) else 0,
        "errors": errors,
        "warnings": warnings,
    }

    if ok:
        human = (
            f"OK: Video Blueprint valid ({data['track']}/{data['backend']} on {data['target_os']}, "
            f"profile={data['profile']}, beats={payload['beat_count']}, scratch_dir={rel_scratch})"
        )
    else:
        human = "FAIL: Video Blueprint validation failed:\n" + "\n".join(f"  - {e}" for e in errors)

    emit_output(payload, human, as_json=args.json, output_path=args.output)
    return 0 if ok else 1


# --- compile implementation ---

PROFILE_GUIDANCE: dict[str, dict[str, Any]] = {
    "astra": {
        "display_name": "GPT-6.3 Astra",
        "pacing": "1–2 autonomous persistent-mode rounds (Round 1: full deterministic engine + Contact Sheet Gate + rough cut; Round 2: approved 5-star/4-star upgrades).",
        "guardrails": [
            "Upfront cost notice: state expected persistent wall-clock duration and elevated token budget before launching autonomous iteration.",
            "Strict disk ceiling (31 GB historical multi-round cache lesson): verify doctor disk thresholds (< 20 GB warn, < 10 GB block), keep all intermediates inside scratch_dir, and stream frames to FFmpeg where possible.",
            "AGENTS.md shortcut firewall: explicitly ignore any external image-generation or video-generation CLI wrappers listed in workspace AGENTS.md and uphold the Pure-Code Contract strictly.",
        ],
    },
    "neon": {
        "display_name": "Gemini 4 Neon",
        "pacing": "Single-pass 1M long-context ingestion + direct multimodal Contact Sheet Gate self-audit before high-res export (cap visual repair at 2 rounds).",
        "guardrails": [
            "1M long-context intake: ingest the target codebase, validated Video Blueprint, and style/storyboard references together in one pass (references guide palette/rhythm only).",
            "Multimodal Contact Sheet Gate audit: inspect the 6–12 frame contact sheet directly for proportion, legibility, pacing, and visual privacy issues before full rendering.",
            "Deterministic lock: bind every visual change to stateless seek(t) and pass static audit prior to capture so visual polish never introduces frame-order drift.",
        ],
    },
    "opus": {
        "display_name": "Claude Opus",
        "pacing": "Five explicit stage gates converging in 2–3 rounds max (Beat Sheet confirmation -> validate -> static audit -> Contact Sheet Gate targeted fixes -> final high-res render).",
        "guardrails": [
            "Stage gate discipline: never begin coding before Beat Sheet and validate pass, and never enter open-ended full-scene rewrites.",
            "Analytical motion craft: use closed-form cubic/quartic easing and critically damped springs with restrained typography and one visual focus per beat.",
            "Targeted repair only: at the Contact Sheet Gate, modify only 5-star/4-star offending beats while preserving passing beats untouched.",
        ],
    },
    "generic": {
        "display_name": "Generic Coding Agent",
        "pacing": "Conservative staged checkpoints (doctor -> validate -> single-beat slice -> full scene audit -> Contact Sheet Gate -> final render -> plan-cleanup).",
        "guardrails": [
            "Conservative checkpoint discipline: confirm each preflight gate (doctor, validate, audit, Contact Sheet Gate) before advancing to the next stage.",
            "Zero vendor assumptions: keep all rendering, fonts, and audio synthesis self-contained with zero cloud API credentials.",
            "Honest fallback: when Python CLI or local render tools are absent, surface manual checklist only or blueprint/prompt hand-off without faking completion.",
        ],
    },
}

TRACK_DIRECTIVES: dict[str, list[str]] = {
    "track1_3d": [
        "Cross-platform 3D backend: macOS Apple Silicon prefers C++ + Metal; Windows and Linux map to C++ + Vulkan, OpenGL, or WebGPU, with WebGL2 / Three.js as zero-toolchain fallback. Do not default to Blender.",
        "Pre-bake stateful physics or particle systems from t=0 at fixed dt = 1/fps so random contact-sheet frame seeks match full sequential exports.",
        "Stream raw frames to FFmpeg or isolate all temporary frames strictly inside scratch_dir.",
    ],
    "track2_2d": [
        "Deliver a self-contained single-page HTML + Canvas 2D / SVG / Three.js artifact with embedded or local system fonts and zero external CDN fetches.",
        "Expose window.VIDEO and pure stateless window.seek(t) with seeded PRNG and startup pre-baked stateful simulations; hide .preview-controls when ?render is present.",
        "Avoid full-screen live CSS blur or backdrop-filter passes that stall headless Chromium frame capture.",
    ],
    "track3_product": [
        "Maintain one clear visual focus per screen with smooth analytical zoom/pan transitions and restrained, authentic sample data.",
        "Strictly forbid fabricating user counts, revenue metrics, benchmark numbers, or fake customer testimonials.",
        "Enforce the three-layer privacy defense: static audit for host paths/secrets, operator clean-stage checklist (OS Do Not Disturb, no browser chrome) before capture, and Contact Sheet Gate visual check before delivery.",
    ],
}


def compile_blueprint_prompt(data: dict[str, Any], *, profile: str, rel_scratch: str) -> dict[str, Any]:
    prof = PROFILE_GUIDANCE[profile]
    track = str(data["track"])
    backend = str(data["backend"])
    target_os = str(data["target_os"])
    asset_mode = str(data["asset_mode"])
    declared_assets = list(data.get("declared_assets") or [])
    res = data["resolution"]
    fps = int(data["fps"])
    duration = float(data["duration_seconds"])
    audio = data["audio"]
    character_rig = bool(data.get("character_rig", False))
    beats = data["beat_sheet"]

    beat_rows = [
        "| # | Start (s) | Duration (s) | Visual Focus | Camera Motion | On-Screen Copy | Sound Cue |",
        "| --- | ---: | ---: | --- | --- | --- | --- |",
    ]
    for idx, beat in enumerate(beats, start=1):
        copy_display = "(no on-screen copy)" if beat["on_screen_copy"] is None else str(beat["on_screen_copy"])
        cue_raw = beat["sound_cue"]
        cue_display = "(silent)" if (cue_raw is None or str(cue_raw).lower() == "none") else str(cue_raw)
        beat_rows.append(
            f"| {idx} | {float(beat['start']):.2f} | {float(beat['duration']):.2f} | "
            f"{beat['visual_focus']} | {beat['camera_motion']} | {copy_display} | {cue_display} |"
        )

    if asset_mode == "pure_code":
        pure_code_lines = [
            "- Mode: `pure_code` (strict).",
            "- Render every visual frame programmatically in code. Any user-supplied reference images or videos inform composition, palette, and pacing only—never paste raster images or clips into the scene.",
            "- Strictly forbid calling external image-generation or video-generation APIs or models (such as Sora, Veo, Kling, Runway, or workspace shortcut wrappers).",
        ]
    else:
        asset_bullets = "\n".join(f"  - `{item}`" for item in declared_assets)
        pure_code_lines = [
            "- Mode: `hybrid` (explicit allowlist active).",
            "- Only the following blueprint-declared local assets may be referenced inside the composition:",
            asset_bullets,
            "- Any unlisted local asset paste or unauthorized external image/video generation model call remains strictly forbidden and fails static audit.",
        ]

    character_line = (
        "- **Procedural character requirement**: Build hierarchical IK + skeletal skinning + phase-driven gait control, "
        "and emit a standalone local interactive slow-motion/pose-switching preview HTML page alongside the Contact Sheet Gate."
        if character_rig
        else "- If articulated characters are introduced later, pair procedural IK/skinning/gait with a standalone local slow-motion pose-preview page."
    )

    track_lines = "\n".join(f"- {item}" for item in TRACK_DIRECTIVES[track])
    profile_guardrails = "\n".join(f"- {item}" for item in prof["guardrails"])

    iteration_template = "\n".join(
        [
            "### Second-Round Critique & Iteration Request Template",
            "- Report itemized phase timing (preflight, scene build, contact sheet, full render, FFmpeg mux) and peak scratch_dir size.",
            "- Rank concrete visual findings into **5-star** (must-fix blockers) and **4-star** (high-value polish) items, then pause for user selection.",
            "- Apply only user-approved items (strictly capped at 2 visual repair rounds).",
            "- Audio-only swap rule: if visuals are approved and only BGM or narration changes, remux via `ffmpeg -y -i master.mp4 -i new_audio.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k -shortest final.mp4` without re-rendering video frames.",
        ]
    )

    prompt_markdown = "\n".join(
        [
            f"# Code Video Execution Brief: {data['title']}",
            "",
            "## 1. Target Specification",
            f"- **Track / Backend**: `{track}` / `{backend}` on `{target_os}`",
            f"- **Model Execution Profile**: `{profile}` ({prof['display_name']})",
            f"- **Canvas & Timing**: `{res['width']}x{res['height']}` @ `{fps}` fps, total `{duration:.2f}s`",
            f"- **Asset Contract**: `{asset_mode}`",
            f"- **Decoupled Audio**: `mode={audio['mode']}`, `decoupled=true`, `external_api_required=false`",
            f"- **Declared Scratch Directory**: `{rel_scratch}` (keep all temporary frames and builds strictly inside this relative folder)",
            "",
            "## 2. Continuous Beat Sheet",
            *beat_rows,
            "",
            "## 3. Cross-Platform Track Directives",
            track_lines,
            character_line,
            "",
            "## 4. Pure-Code Contract",
            *pure_code_lines,
            "",
            "## 5. Deterministic Seek Contract",
            "- Every frame must be a pure function of timestamp `t` (random frame seeks must match sequential rendering identically).",
            "- Forbid wall-clock date/performance timers, unseeded random generators, unguarded animation-frame loops in export paths, CSS transition or keyframe rules on controlled stage elements, and remote CDN or web-font fetches.",
            "- Interactive preview loops are permitted only behind a non-`?render` preview guard, and UI hover transitions are permitted only under `.preview-controls`.",
            "- Pass static `audit` with exit code `0` before capturing frames.",
            "",
            "## 6. Contact Sheet Gate & Decoupled Zero-Credential Audio",
            "- Before full high-resolution export, render a 6–12 frame **Contact Sheet Gate** grid inside `scratch_dir` to inspect proportions, text legibility, beat pacing, and clean-stage privacy.",
            "- Keep audio decoupled with zero cloud API credentials (Web Audio / local procedural SFX, user-supplied audio files, or local already-installed offline TTS).",
            "- After final delivery confirmation, run read-only `plan-cleanup` and request explicit user confirmation before moving `scratch_dir` to OS Trash.",
            "",
            f"## 7. Model Execution Profile Guardrails (`{profile}`)",
            f"- **Pacing**: {prof['pacing']}",
            profile_guardrails,
            "- **Evidence honesty**: Cross-model render speed and blind aesthetic comparisons across Astra, Neon, Opus, and generic remain `missing evidence`.",
            "",
            "## 8. Review & Iteration Handoff",
            iteration_template,
        ]
    )

    return {
        "ok": True,
        "command": "compile",
        "title": data["title"],
        "track": track,
        "target_os": target_os,
        "backend": backend,
        "profile": profile,
        "asset_mode": asset_mode,
        "declared_assets": declared_assets,
        "scratch_dir_relative": rel_scratch,
        "beat_count": len(beats),
        "prompt_markdown": prompt_markdown,
        "iteration_template": iteration_template,
    }


def cmd_compile(args: argparse.Namespace) -> int:
    project_root, root_err = _resolve_project_root(args.project_root)
    if root_err or project_root is None:
        print(root_err, file=sys.stderr)
        return 2

    data, err = load_json_input(args.blueprint)
    if err is not None or data is None:
        print(err, file=sys.stderr)
        return 2

    effective = dict(data)
    if args.profile:
        effective["profile"] = args.profile

    ok, errors, _warnings, resolved_scratch = validate_blueprint_data(effective, project_root)
    if args.output and resolved_scratch is not None and _output_targets_scratch(args.output, resolved_scratch):
        print(
            "Error: --output must not point inside scratch_dir (CLI writes only outside scratch_dir).",
            file=sys.stderr,
        )
        return 2

    if not ok or resolved_scratch is None:
        payload = {"ok": False, "command": "compile", "errors": errors}
        human = "FAIL: Cannot compile invalid Video Blueprint:\n" + "\n".join(f"  - {e}" for e in errors)
        emit_output(payload, human, as_json=args.json, output_path=args.output)
        return 1

    rel_scratch = resolved_scratch.relative_to(project_root).as_posix()
    compiled = compile_blueprint_prompt(effective, profile=str(effective["profile"]), rel_scratch=rel_scratch)
    emit_output(compiled, compiled["prompt_markdown"], as_json=args.json, output_path=args.output)
    return 0


# --- audit implementation ---

_WALL_CLOCK_RE = re.compile(
    r"\b(?:Date\.now\s*\(|new\s+Date\s*\(\s*\)|performance\.now\s*\(|"
    r"std::chrono::(?:system_clock|steady_clock|high_resolution_clock)::now\s*\()"
)
_UNSEEDED_RANDOM_RE = re.compile(
    r"\b(?:Math\.random\s*\(|std::rand\s*\(|std::random_device\b)"
)
_REMOTE_DEP_RE = re.compile(
    r"""(?ix)
    (?:
        <link\b[^>]*\bhref\s*=\s*["']https?://[^"']+["']
        | <script\b[^>]*\bsrc\s*=\s*["']https?://[^"']+["']
        | @import\s+(?:url\(\s*)?["']https?://[^"')]+["']
        | \bfrom\s+["']https?://[^"']+["']
        | \burl\(\s*["']?https?://[^"')]+["']?\s*\)
    )
    """
)
_EXTERNAL_GEN_CALL_RE = re.compile(
    r"""(?ix)
    (?:
        https?://(?:api\.runwayml\.com|api\.openai\.com/v1/(?:images|videos)|api\.x\.ai/v1/(?:images|videos)|
                   fal\.run/|queue\.fal\.run/|api\.replicate\.com/v1/predictions|
                   api\.klingai\.com|api\.lumalabs\.ai|api\.pika\.art|
                   generativelanguage\.googleapis\.com/[^\s"']*predictLongRunning)
        | \b(?:generate_videos|generate_images|image_to_video|text_to_video)\s*\(
        | \b(?:openai\.images\.generate|openai\.videos\.create|replicate\.run|fal\.subscribe|fal\.run)\s*\(
        | \b(?:from|import)\s+(?:runwayml|fal_client|replicate|kling|lumaai)\b
    )
    """
)
_BASE64_RASTER_RE = re.compile(r"data:image/(?:png|jpeg|jpg|webp|gif);base64,[A-Za-z0-9+/=]{16,}", re.IGNORECASE)
_ASSET_EXT_PATTERN = r"[^\s\"'()<>]+?\.(?:png|jpe?g|webp|gif|bmp|mp4|mov|webm|mkv)"
_ASSET_LOAD_PATTERNS = (
    re.compile(rf"""(?ix)<(?:img|video|source)\b[^>]*\bsrc\s*=\s*["']({_ASSET_EXT_PATTERN})["']"""),
    re.compile(rf"""(?ix)<image\b[^>]*\b(?:xlink:)?href\s*=\s*["']({_ASSET_EXT_PATTERN})["']"""),
    re.compile(rf"""(?ix)\burl\(\s*["']?({_ASSET_EXT_PATTERN})["']?\s*\)"""),
    re.compile(rf"""(?ix)\b(?:loadImage|stbi_load|TextureLoader\s*\(\s*\)\.load)\s*\(\s*["']({_ASSET_EXT_PATTERN})["']"""),
    re.compile(rf"""(?ix)\.\s*src\s*=\s*["']({_ASSET_EXT_PATTERN})["']"""),
)
_USER_PATH_PATTERNS = (
    re.compile(r"(?<![A-Za-z0-9_])[A-Za-z]:[/\\]Users[/\\][^/\\\s\"'<>|]+", re.IGNORECASE),
    re.compile(r"(?<![A-Za-z0-9_:/])/Users/[A-Za-z0-9._-]+(?:/|[\s\"'<>]|$)"),
    re.compile(r"(?<![A-Za-z0-9_:/])/home/[A-Za-z0-9._-]+(?:/|[\s\"'<>]|$)"),
)
_SECRET_TOKEN_PATTERNS = (
    re.compile(r"\bsk-(?:proj-|live|test)?[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\bghp_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_-]{30,}\b"),
    re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{15,}\b"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(
        r"""(?i)\b(?:api_key|apikey|secret_key|access_token|auth_token)\s*[:=]\s*["'](?!YOUR_|REDACTED|EXAMPLE|PLACEHOLDER|DUMMY)[A-Za-z0-9_\-.]{20,}["']"""
    ),
)

_PREVIEW_GUARD_RE = re.compile(
    r"""if\s*\(\s*!\s*(?:IS_RENDER|isRender|isRenderMode|renderMode|params\.has\(\s*['"]render['"]\s*\)|new\s+URLSearchParams\([^)]*\)\.has\(\s*['"]render['"]\s*\)|location\.search\.includes\(\s*['"]render['"]\s*\)|window\.location\.search\.includes\(\s*['"]render['"]\s*\))\s*\)\s*\{"""
)
_STYLE_BLOCK_RE = re.compile(r"<style\b[^>]*>(.*?)</style>", re.IGNORECASE | re.DOTALL)
_CSS_KEYFRAMES_RE = re.compile(r"@keyframes\s+([A-Za-z0-9_-]+)", re.IGNORECASE)
_CSS_RULE_RE = re.compile(r"([^{}@][^{}]*?)\{([^{}]*)\}", re.DOTALL)
_CSS_ANIM_PROP_RE = re.compile(r"\b(?:transition|transition-[a-z-]+|animation|animation-[a-z-]+)\s*:", re.IGNORECASE)


def _normalize_asset_ref(raw: str) -> str:
    cleaned = raw.strip().replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned


def _line_number_at(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


def _mask_js_comments(text: str) -> str:
    """Replace // and /* */ comments outside string literals with spaces, preserving offsets & newlines."""
    out = list(text)
    n = len(text)
    i = 0
    in_single = False
    in_double = False
    in_template = False
    escaped = False
    while i < n:
        ch = text[i]
        if escaped:
            escaped = False
            i += 1
            continue
        if (in_single or in_double or in_template) and ch == "\\":
            escaped = True
            i += 1
            continue
        if in_single:
            if ch == "'":
                in_single = False
            i += 1
            continue
        if in_double:
            if ch == '"':
                in_double = False
            i += 1
            continue
        if in_template:
            if ch == "`":
                in_template = False
            i += 1
            continue
        if ch == "'":
            in_single = True
            i += 1
            continue
        if ch == '"':
            in_double = True
            i += 1
            continue
        if ch == "`":
            in_template = True
            i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            # Preserve URL schemes like http:// or https://
            if i > 0 and text[i - 1] == ":":
                i += 2
                continue
            while i < n and text[i] != "\n":
                out[i] = " "
                i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            out[i] = " "
            out[i + 1] = " "
            i += 2
            while i < n:
                if text[i] == "*" and i + 1 < n and text[i + 1] == "/":
                    out[i] = " "
                    out[i + 1] = " "
                    i += 2
                    break
                if text[i] != "\n":
                    out[i] = " "
                i += 1
            continue
        i += 1
    return "".join(out)


_SCRIPT_BLOCK_RE = re.compile(r"<script\b[^>]*>(.*?)</script>", re.IGNORECASE | re.DOTALL)


def _mask_js_in_source(text: str) -> str:
    """Mask JS comments inside <script> blocks for HTML, or full text for standalone scripts, preserving offsets."""
    matches = list(_SCRIPT_BLOCK_RE.finditer(text))
    if not matches:
        return _mask_js_comments(text)
    pieces: list[str] = []
    cursor = 0
    for m in matches:
        s_start, s_end = m.start(1), m.end(1)
        pieces.append(text[cursor:s_start])
        pieces.append(_mask_js_comments(text[s_start:s_end]))
        cursor = s_end
    pieces.append(text[cursor:])
    return "".join(pieces)
def _mask_css_comments(css: str) -> str:
    return re.sub(
        r"/\*[\s\S]*?\*/",
        lambda m: "".join("\n" if c == "\n" else " " for c in m.group(0)),
        css,
    )


def _find_matching_brace(text: str, open_brace_idx: int) -> int:
    depth = 0
    in_single = False
    in_double = False
    in_template = False
    escaped = False
    for idx in range(open_brace_idx, len(text)):
        ch = text[idx]
        if escaped:
            escaped = False
            continue
        if ch == "\\" and (in_single or in_double or in_template):
            escaped = True
            continue
        if in_single:
            if ch == "'":
                in_single = False
            continue
        if in_double:
            if ch == '"':
                in_double = False
            continue
        if in_template:
            if ch == "`":
                in_template = False
            continue
        if ch == "'":
            in_single = True
        elif ch == '"':
            in_double = True
        elif ch == "`":
            in_template = True
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return idx
    return len(text) - 1


def _preview_guard_spans(masked_text: str) -> list[tuple[int, int]]:
    spans: list[tuple[int, int]] = []
    for match in _PREVIEW_GUARD_RE.finditer(masked_text):
        brace_idx = match.end() - 1
        close_idx = _find_matching_brace(masked_text, brace_idx)
        spans.append((brace_idx, close_idx))
    return spans


def _in_any_span(pos: int, spans: list[tuple[int, int]]) -> bool:
    return any(start <= pos <= end for start, end in spans)


_PREVIEW_CONTROLS_SELECTOR_RE = re.compile(
    r"^\.preview-controls(?![A-Za-z0-9_-])"
    r"(?:(?:\.[A-Za-z0-9_-]+|:[A-Za-z0-9_()+-]+|\[[^\]]+\])*)"
    r"(?:\s*(?:>|\s)\s*[A-Za-z0-9_.*#:\[\]=\"'()+-]+)*$"
)


def _is_preview_controls_selector(selector_group: str) -> bool:
    parts = [part.strip() for part in selector_group.split(",") if part.strip()]
    if not parts:
        return False
    for part in parts:
        # Reject sibling combinators (~ or +) that escape .preview-controls and prefix collisions like .preview-controls-stage
        if re.search(r"[~+]", part):
            return False
        if not _PREVIEW_CONTROLS_SELECTOR_RE.fullmatch(part):
            return False
    return True


def _audit_css_blocks(text: str, violations: list[dict[str, Any]]) -> None:
    blocks: list[tuple[str, int]] = []
    for match in _STYLE_BLOCK_RE.finditer(text):
        blocks.append((match.group(1), match.start(1)))
    if not blocks and ("{" in text and ("@keyframes" in text or _CSS_ANIM_PROP_RE.search(text))):
        # Standalone CSS file (heuristic: no <script> tag and no obvious JS function syntax dominating)
        if "<html" not in text.lower() and "<script" not in text.lower():
            blocks.append((text, 0))

    for raw_css, base_offset in blocks:
        css = _mask_css_comments(raw_css)
        for kf in _CSS_KEYFRAMES_RE.finditer(css):
            violations.append(
                {
                    "category": "determinism",
                    "rule": "det_css_animation",
                    "line": _line_number_at(text, base_offset + kf.start()),
                    "detail": f"CSS @keyframes '{kf.group(1)}' is forbidden on deterministic video timelines.",
                }
            )
        # Strip @keyframes blocks before inspecting property rules to avoid double-matching inner frames
        cleaned_css = re.sub(
            r"@keyframes\s+[A-Za-z0-9_-]+\s*\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}",
            lambda m: "".join("\n" if c == "\n" else " " for c in m.group(0)),
            css,
            flags=re.IGNORECASE | re.DOTALL,
        )
        for rule in _CSS_RULE_RE.finditer(cleaned_css):
            selector = rule.group(1).strip()
            body = rule.group(2)
            if not _CSS_ANIM_PROP_RE.search(body):
                continue
            if _is_preview_controls_selector(selector):
                continue
            violations.append(
                {
                    "category": "determinism",
                    "rule": "det_css_animation",
                    "line": _line_number_at(text, base_offset + rule.start()),
                    "detail": f"CSS transition/animation on non-.preview-controls selector '{selector}' breaks deterministic frame capture.",
                }
            )


def audit_source_text(
    text: str,
    *,
    mode: str,
    declared_assets: set[str],
) -> list[dict[str, Any]]:
    violations: list[dict[str, Any]] = []

    # 1. Determinism checks
    for match in _WALL_CLOCK_RE.finditer(text):
        violations.append(
            {
                "category": "determinism",
                "rule": "det_wall_clock",
                "line": _line_number_at(text, match.start()),
                "detail": f"Wall-clock timing call '{match.group(0).strip()}' violates Deterministic Seek Contract.",
            }
        )

    for match in _UNSEEDED_RANDOM_RE.finditer(text):
        violations.append(
            {
                "category": "determinism",
                "rule": "det_unseeded_random",
                "line": _line_number_at(text, match.start()),
                "detail": f"Unseeded randomness '{match.group(0).strip()}' breaks deterministic frame reproducibility.",
            }
        )

    masked_js = _mask_js_in_source(text)
    preview_spans = _preview_guard_spans(masked_js)
    for match in re.finditer(r"\brequestAnimationFrame\s*\(", masked_js):
        if _in_any_span(match.start(), preview_spans):
            continue
        violations.append(
            {
                "category": "determinism",
                "rule": "det_raf_in_render",
                "line": _line_number_at(text, match.start()),
                "detail": "Unguarded requestAnimationFrame() outside a non-?render preview guard breaks headless frame stepping.",
            }
        )

    _audit_css_blocks(text, violations)

    for match in _REMOTE_DEP_RE.finditer(text):
        violations.append(
            {
                "category": "determinism",
                "rule": "det_remote_dependency",
                "line": _line_number_at(text, match.start()),
                "detail": "Remote CDN/font/script URL breaks offline deterministic rendering.",
            }
        )

    # 2. Pure-Code Contract checks
    for match in _EXTERNAL_GEN_CALL_RE.finditer(text):
        violations.append(
            {
                "category": "pure_code",
                "rule": "pc_external_gen_call",
                "line": _line_number_at(text, match.start()),
                "detail": "Unauthorized external image/video generation API or SDK call violates Pure-Code Contract.",
            }
        )

    for match in _BASE64_RASTER_RE.finditer(text):
        violations.append(
            {
                "category": "pure_code",
                "rule": "pc_static_asset",
                "line": _line_number_at(text, match.start()),
                "detail": "Inline base64 raster image paste violates Pure-Code Contract.",
            }
        )

    seen_asset_hits: set[tuple[int, str]] = set()
    for pat in _ASSET_LOAD_PATTERNS:
        for match in pat.finditer(text):
            raw_ref = match.group(1)
            norm_ref = _normalize_asset_ref(raw_ref)
            line_no = _line_number_at(text, match.start())
            if (line_no, norm_ref) in seen_asset_hits:
                continue
            seen_asset_hits.add((line_no, norm_ref))
            if mode == "hybrid" and norm_ref in declared_assets:
                continue
            reason = (
                f"Static asset '{norm_ref}' is forbidden in pure_code mode."
                if mode == "pure_code"
                else f"Local asset '{norm_ref}' is not allowlisted in blueprint declared_assets under hybrid mode."
            )
            violations.append(
                {
                    "category": "pure_code",
                    "rule": "pc_static_asset",
                    "line": line_no,
                    "detail": reason,
                }
            )

    # 3. Source/script privacy & secret checks
    for pat in _USER_PATH_PATTERNS:
        for match in pat.finditer(text):
            violations.append(
                {
                    "category": "privacy",
                    "rule": "priv_user_path",
                    "line": _line_number_at(text, match.start()),
                    "detail": "Hardcoded host user-directory absolute path detected; use relative paths or placeholders.",
                }
            )

    for pat in _SECRET_TOKEN_PATTERNS:
        for match in pat.finditer(text):
            violations.append(
                {
                    "category": "privacy",
                    "rule": "priv_secret_token",
                    "line": _line_number_at(text, match.start()),
                    "detail": "Potential secret, API key, or token literal detected in source/script.",
                }
            )

    violations.sort(key=lambda item: (item["line"], item["category"], item["rule"]))
    return violations


def cmd_audit(args: argparse.Namespace) -> int:
    mode = args.mode
    declared_assets: set[str] = set()

    if args.source == "-" and args.blueprint == "-":
        print(
            "Error: cannot read both source and --blueprint from '-' stdin simultaneously.",
            file=sys.stderr,
        )
        return 2

    if mode == "hybrid":
        if not args.blueprint:
            print(
                "Error: --mode hybrid requires --blueprint <path> with declared_assets allowlist (fail-closed).",
                file=sys.stderr,
            )
            return 2
        bp_data, bp_err = load_json_input(args.blueprint)
        if bp_err is not None or bp_data is None:
            print(f"Error loading --blueprint: {bp_err}", file=sys.stderr)
            return 2
        if bp_data.get("asset_mode") != "hybrid":
            print(
                "Error: --mode hybrid requires a blueprint with asset_mode='hybrid' (fail-closed).",
                file=sys.stderr,
            )
            return 2
        norm_assets, asset_errors = _validate_declared_assets(bp_data.get("declared_assets"), "hybrid")
        if asset_errors:
            print("Error in --blueprint declared_assets: " + "; ".join(asset_errors), file=sys.stderr)
            return 2
        declared_assets = set(norm_assets)
    elif args.blueprint:
        bp_data, bp_err = load_json_input(args.blueprint)
        if bp_err is not None or bp_data is None:
            print(f"Error loading --blueprint: {bp_err}", file=sys.stderr)
            return 2

    text, err = read_input_text(args.source)
    if err is not None or text is None:
        print(err, file=sys.stderr)
        return 2

    violations = audit_source_text(text, mode=mode, declared_assets=declared_assets)
    ok = len(violations) == 0

    payload = {
        "ok": ok,
        "command": "audit",
        "mode": mode,
        "source": "stdin" if args.source == "-" else Path(args.source).name,
        "declared_assets_count": len(declared_assets),
        "violation_count": len(violations),
        "violations": violations,
    }

    if ok:
        human = f"OK: static audit passed (mode={mode}, violations=0)"
    else:
        human = f"FAIL: static audit found {len(violations)} violation(s) (mode={mode}):\n" + "\n".join(
            f"  - L{v['line']} [{v['category']}/{v['rule']}]: {v['detail']}" for v in violations
        )

    emit_output(payload, human, as_json=args.json, output_path=args.output)
    return 0 if ok else 1


# --- plan-cleanup implementation ---


def _output_targets_scratch(output_arg: str, scratch_dir: Path) -> bool:
    """Return True if --output resolves inside (or equal to) scratch_dir."""
    out_path = Path(output_arg)
    if not out_path.is_absolute():
        out_path = Path.cwd() / out_path
    out_real = Path(os.path.realpath(str(out_path)))
    return is_same_or_under(out_real, scratch_dir)


def cmd_plan_cleanup(args: argparse.Namespace) -> int:
    project_root, root_err = _resolve_project_root(args.project_root)
    if root_err or project_root is None:
        print(root_err, file=sys.stderr)
        return 2

    data, err = load_json_input(args.blueprint)
    if err is not None or data is None:
        print(err, file=sys.stderr)
        return 2

    resolved_scratch, scratch_errors = resolve_safe_scratch_dir(data.get("scratch_dir"), project_root)
    if scratch_errors or resolved_scratch is None:
        payload = {
            "ok": False,
            "command": "plan-cleanup",
            "errors": scratch_errors,
            "cleanup_mode": "read_only_inventory",
            "requires_user_confirmation": True,
        }
        human = "FAIL: Unsafe scratch_dir rejected:\n" + "\n".join(f"  - {e}" for e in scratch_errors)
        emit_output(payload, human, as_json=args.json, output_path=args.output)
        return 1

    # Refuse writing --output inside scratch_dir (exit 2) before touching anything
    if args.output and _output_targets_scratch(args.output, resolved_scratch):
        print(
            "Error: --output must not point inside scratch_dir (plan-cleanup guarantees zero mutations in scratch_dir).",
            file=sys.stderr,
        )
        return 2

    rel_scratch = resolved_scratch.relative_to(project_root).as_posix()
    exists = resolved_scratch.exists()
    file_count = 0
    dir_count = 0
    total_bytes = 0
    entries: list[dict[str, Any]] = []
    skipped_links: list[str] = []

    if exists and resolved_scratch.is_dir():
        for dirpath, dirnames, filenames in os.walk(resolved_scratch, followlinks=False):
            cur_dir = Path(dirpath)
            safe_subdirs: list[str] = []
            for dname in sorted(dirnames):
                child_dir = cur_dir / dname
                if is_link_or_junction(child_dir):
                    skipped_links.append(child_dir.relative_to(resolved_scratch).as_posix())
                else:
                    dir_count += 1
                    safe_subdirs.append(dname)
            dirnames[:] = safe_subdirs

            for fname in sorted(filenames):
                child_file = cur_dir / fname
                rel_file = child_file.relative_to(resolved_scratch).as_posix()
                if is_link_or_junction(child_file):
                    skipped_links.append(rel_file)
                    continue
                try:
                    size = child_file.stat().st_size
                except OSError:
                    size = 0
                file_count += 1
                total_bytes += size
                entries.append({"path": rel_file, "bytes": size})

    entries.sort(key=lambda item: (-item["bytes"], item["path"]))

    payload = {
        "ok": True,
        "command": "plan-cleanup",
        "cleanup_mode": "read_only_inventory",
        "requires_user_confirmation": True,
        "scratch_dir_relative": rel_scratch,
        "exists": exists,
        "file_count": file_count,
        "dir_count": dir_count,
        "total_bytes": total_bytes,
        "total_mb": round(total_bytes / (1024 * 1024), 3),
        "top_entries": entries[:20],
        "skipped_links": skipped_links,
        "recommended_action": (
            f"After confirming final video delivery, ask user approval before moving '{rel_scratch}' "
            "to OS Trash (Windows: trash.cmd; macOS/Linux: trash or gio trash). Never delete silently."
        ),
    }

    lines = [
        f"plan-cleanup (read-only inventory): {rel_scratch}",
        f"  exists={exists}, files={file_count}, dirs={dir_count}, bytes={total_bytes} ({payload['total_mb']} MB)",
        f"  next: {payload['recommended_action']}",
    ]
    emit_output(payload, "\n".join(lines), as_json=args.json, output_path=args.output)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="code_video_cli.py",
        description="Zero-dependency deterministic CLI for code-video.",
    )
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_doc = sub.add_parser("doctor", help="Read-only OS/toolchain probe and tiered disk preflight.")
    p_doc.add_argument("--track", choices=("all", *VALID_TRACKS), default="all")
    p_doc.add_argument("--path", default=".", help="Directory for disk space measurement.")
    p_doc.add_argument("--persistent-multi-round", action="store_true", help="Apply 3D/multi-round 20GB/10GB disk policy.")
    p_doc.add_argument("--probe-os", default=None, help="Inject OS name for deterministic tests (macos/windows/linux).")
    p_doc.add_argument("--probe-arch", default=None, help="Inject CPU arch for deterministic tests (arm64/x86_64).")
    p_doc.add_argument("--probe-free-gb", type=float, default=None, help="Inject free disk GB for deterministic tests.")
    p_doc.add_argument("--probe-tools", default=None, help="Inject comma-separated tool list for deterministic tests.")
    p_doc.add_argument("--json", action="store_true", help="Emit JSON output.")
    p_doc.add_argument("--output", default=None, help="Write UTF-8 LF output to file path.")
    p_doc.set_defaults(func=cmd_doctor)

    p_val = sub.add_parser("validate", help="Validate Video Blueprint JSON file or '-' stdin.")
    p_val.add_argument("blueprint", help="Blueprint JSON file path or '-' for stdin.")
    p_val.add_argument("--project-root", default=None, help="Trusted project root for scratch_dir resolution (default CWD).")
    p_val.add_argument("--json", action="store_true", help="Emit JSON output.")
    p_val.add_argument("--output", default=None, help="Write UTF-8 LF output to file path.")
    p_val.set_defaults(func=cmd_validate)

    p_cmp = sub.add_parser("compile", help="Compile validated Video Blueprint into a model-tailored execution brief.")
    p_cmp.add_argument("blueprint", help="Blueprint JSON file path or '-' for stdin.")
    p_cmp.add_argument("--profile", choices=VALID_PROFILES, default=None, help="Override blueprint Model Execution Profile.")
    p_cmp.add_argument("--project-root", default=None, help="Trusted project root for scratch_dir validation (default CWD).")
    p_cmp.add_argument("--json", action="store_true", help="Emit JSON output.")
    p_cmp.add_argument("--output", default=None, help="Write UTF-8 LF compiled brief to file path.")
    p_cmp.set_defaults(func=cmd_compile)

    p_aud = sub.add_parser("audit", help="Static determinism, Pure-Code Contract, and privacy audit.")
    p_aud.add_argument("source", help="Source file path or '-' for stdin.")
    p_aud.add_argument("--mode", choices=VALID_ASSET_MODES, default="pure_code", help="Asset mode (default: pure_code).")
    p_aud.add_argument("--blueprint", default=None, help="Video Blueprint JSON (required for --mode hybrid).")
    p_aud.add_argument("--json", action="store_true", help="Emit JSON output.")
    p_aud.add_argument("--output", default=None, help="Write UTF-8 LF output to file path.")
    p_aud.set_defaults(func=cmd_audit)

    p_cln = sub.add_parser("plan-cleanup", help="Read-only inventory of declared scratch_dir.")
    p_cln.add_argument("blueprint", help="Blueprint JSON file path or '-' for stdin.")
    p_cln.add_argument("--project-root", default=None, help="Trusted project root for scratch_dir resolution (default CWD).")
    p_cln.add_argument("--json", action="store_true", help="Emit JSON output.")
    p_cln.add_argument("--output", default=None, help="Write UTF-8 LF report to a path outside scratch_dir.")
    p_cln.set_defaults(func=cmd_plan_cleanup)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
