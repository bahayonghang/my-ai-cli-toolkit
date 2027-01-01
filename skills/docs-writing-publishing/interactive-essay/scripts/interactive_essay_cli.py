#!/usr/bin/env python3
"""Zero-dependency Python 3 CLI for interactive-essay Blueprint validation and IE01-IE14 auditing.

Subcommands:
  validate <blueprint.json | -> [--json] [--output <path>]
  audit <target_path> [--json] [--format markdown|json] [--allow-warnings] [--output <path>]
  audit-runtime <url> [--viewports 1360x864,390x864] [--strict-runtime] [--json] [--output <path>]
"""

from __future__ import annotations

import argparse
import importlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Sequence

VALID_HOSTS = {"standalone-html", "vite-spa", "mdx-blog", "astro", "nextjs", "custom"}
VALID_MEDIA = {"html-css", "inline-svg", "canvas-2d", "canvas-worker"}
SCAN_EXTENSIONS = {
    ".html",
    ".htm",
    ".css",
    ".js",
    ".mjs",
    ".cjs",
    ".ts",
    ".tsx",
    ".jsx",
    ".mdx",
    ".vue",
    ".svelte",
}
SKIP_DIRS = {
    ".git",
    "node_modules",
    "dist",
    "build",
    "__pycache__",
    ".vitepress",
    ".cache",
    "coverage",
    "tests",
    "test",
}
KEBAB_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ASPECT_RATIO_RE = re.compile(
    r"^\s*(\d+(?:\.\d+)?\s*/\s*\d+(?:\.\d+)?|\d+(?:\.\d+)?\s*(px|rem|em|vh|dvh))\s*$"
)
HEAVY_LIB_RE = re.compile(
    r"""(?:from\s+["']|require\s*\(\s*["']|src\s*=\s*["'][^"']*?[/\-@])(chart\.js|echarts|plotly(?:\.js)?|highcharts|apexcharts|gsap|framer-motion|d3(?:-[a-z0-9]+)?)(?:["'/?@#]|$)""",
    re.IGNORECASE,
)

RUNTIME_MISSING_EVIDENCE = [
    {
        "check": "cls_measurement",
        "gate": "IE06/IE14",
        "detail": "Live Cumulative Layout Shift (layout-shift PerformanceObserver) during control interactions requires a real browser.",
    },
    {
        "check": "offscreen_pause_live",
        "gate": "IE05/IE14",
        "detail": "Confirm offscreen IntersectionObserver pause actually stops animations/timers when scrolled out of viewport.",
    },
    {
        "check": "paint_flashing",
        "gate": "IE02/IE14",
        "detail": "Inspect Chrome DevTools Rendering > Paint flashing during interactions and scrolling to detect unintended repaints.",
    },
    {
        "check": "vision_emulation",
        "gate": "IE11/IE14",
        "detail": "Run Chrome DevTools Command Menu vision emulations (no red / blurred vision / low contrast, then 'dont emul').",
    },
    {
        "check": "accessibility_tree_and_sr",
        "gate": "IE12/IE14",
        "detail": "Enable DevTools 'show accessibility tree' and verify readings with VoiceOver or NVDA.",
    },
    {
        "check": "devtools_fps_caveat",
        "gate": "IE14",
        "detail": "Frame Rendering Stats FPS counter is distorted downward when DevTools is open on DOM-heavy pages; treat it as directional only.",
    },
]

DEVTOOLS_MANUAL_STEPS = [
    "Open the page in Chrome/Chromium DevTools at 1360x864 (light) and 390x864 (dark).",
    "Cmd/Ctrl+Shift+P -> 'Show Rendering' -> enable 'Paint flashing' and interact with sliders/buttons/scroll.",
    "Cmd/Ctrl+Shift+P -> type 'no red' (protanopia), inspect low contrast and blurred vision emulations; turn off via 'dont emul'.",
    "In Elements panel, enable 'show accessibility tree' and verify controls, SVG titles, and slider ARIA values.",
    "Test VoiceOver (macOS) or NVDA (Windows) reading order across visual stage, controls, and explanation.",
    "Check Frame Rendering Stats with awareness that open DevTools reduces FPS on pages mutating the DOM heavily.",
]


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except OSError:
                pass


def write_output(text: str, output_path: str | None) -> None:
    if output_path:
        dest = Path(output_path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text + ("\n" if not text.endswith("\n") else ""), encoding="utf-8")
    else:
        print(text)


def has_waiver(lines: list[str], line_idx: int, gate: str) -> bool:
    pattern = re.compile(rf"ie-allow\s*:\s*[^*\n]*\b{re.escape(gate)}\b", re.IGNORECASE)
    start = max(0, line_idx - 1)
    for idx in range(start, min(len(lines), line_idx + 1)):
        if pattern.search(lines[idx]):
            return True
    return False


def line_number_at(text: str, offset: int) -> int:
    return text.count("\n", 0, max(0, offset)) + 1


def is_non_empty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_blueprint(data: Any) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(data, dict):
        return {
            "ok": False,
            "errors": ["Blueprint root must be a JSON object."],
            "warnings": [],
            "widget_count": 0,
        }

    for field in ("title", "narrative_hook"):
        if not is_non_empty_str(data.get(field)):
            errors.append(f"Missing or empty required field: {field}")

    host = data.get("host")
    if not isinstance(host, str) or host not in VALID_HOSTS:
        errors.append(
            f"Invalid or missing host '{host}'. Expected one of: {', '.join(sorted(VALID_HOSTS))}."
        )

    deps = data.get("library_dependencies", [])
    if not isinstance(deps, list):
        errors.append("library_dependencies must be a list.")
    else:
        for idx, dep in enumerate(deps):
            if isinstance(dep, str):
                errors.append(
                    f"library_dependencies[{idx}] ('{dep}') requires an object with name and explicit waiver_reason (IE13)."
                )
            elif isinstance(dep, dict):
                if not is_non_empty_str(dep.get("name")):
                    errors.append(f"library_dependencies[{idx}] missing non-empty name.")
                if not is_non_empty_str(dep.get("waiver_reason")):
                    errors.append(
                        f"library_dependencies[{idx}] ('{dep.get('name', '?')}') missing explicit waiver_reason (IE13)."
                    )
            else:
                errors.append(f"library_dependencies[{idx}] must be an object with name and waiver_reason.")

    widgets = data.get("widgets")
    if not isinstance(widgets, list) or not widgets:
        errors.append("widgets must be a non-empty array.")
        widgets = []

    seen_ids: set[str] = set()
    for idx, widget in enumerate(widgets):
        prefix = f"widgets[{idx}]"
        if not isinstance(widget, dict):
            errors.append(f"{prefix} must be an object.")
            continue

        wid = widget.get("id")
        if not is_non_empty_str(wid) or not KEBAB_RE.match(wid):
            errors.append(f"{prefix}.id must be a kebab-case string.")
        elif wid in seen_ids:
            errors.append(f"{prefix}.id duplicates '{wid}'.")
        else:
            seen_ids.add(wid)

        for req_str in (
            "concept",
            "state_model",
            "reduced_motion_fallback",
            "colorblind_secondary_channel",
        ):
            if not is_non_empty_str(widget.get(req_str)):
                errors.append(f"{prefix}.{req_str} must be a non-empty string.")

        medium = widget.get("medium")
        if not isinstance(medium, str) or medium not in VALID_MEDIA:
            errors.append(
                f"{prefix}.medium '{medium}' invalid. Expected one of: {', '.join(sorted(VALID_MEDIA))}."
            )
        elif medium.startswith("canvas-"):
            contract = widget.get("canvas_contract")
            if not isinstance(contract, dict):
                errors.append(
                    f"{prefix}.canvas_contract is required when medium is '{medium}' (IE03/IE04)."
                )
            else:
                if contract.get("sync_redraw_on_resize") is not True:
                    errors.append(
                        f"{prefix}.canvas_contract.sync_redraw_on_resize must be true (IE03)."
                    )
                if contract.get("dynamic_dpr_listener") is not True:
                    errors.append(
                        f"{prefix}.canvas_contract.dynamic_dpr_listener must be true (IE04)."
                    )
                if medium == "canvas-worker" and contract.get("offscreen_worker") is not True:
                    warnings.append(
                        f"{prefix}.canvas_contract.offscreen_worker should be true for canvas-worker."
                    )

        controls_pos = widget.get("controls_position")
        if controls_pos != "below-visual":
            if not is_non_empty_str(widget.get("controls_waiver")):
                errors.append(
                    f"{prefix}.controls_position must be 'below-visual' unless controls_waiver explains the exception (IE07)."
                )

        if widget.get("first_frame_explains") is not True:
            errors.append(f"{prefix}.first_frame_explains must be true (IE08).")

        aspect = widget.get("aspect_ratio")
        if not is_non_empty_str(aspect) or not ASPECT_RATIO_RE.match(aspect):
            errors.append(
                f"{prefix}.aspect_ratio must be a valid ratio like '16/9' or reserved length like '240px' (IE06)."
            )

        control_count = widget.get("control_count")
        if isinstance(control_count, int) and control_count > 8:
            warnings.append(
                f"{prefix}.control_count={control_count} exceeds recommended progressive-disclosure budget (<= 8)."
            )

    return {
        "ok": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "widget_count": len(widgets),
    }


def collect_source_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    files: list[Path] = []
    for path in sorted(target.rglob("*")):
        if not path.is_file():
            continue
        rel_parts = set(path.relative_to(target).parts[:-1])
        if rel_parts & SKIP_DIRS:
            continue
        name = path.name.lower()
        if name.endswith(".min.js") or name.endswith(".min.css") or name.endswith(".map"):
            continue
        if path.suffix.lower() in SCAN_EXTENSIONS:
            files.append(path)
    return files


def add_finding(
    findings: list[dict[str, Any]],
    gate: str,
    severity: str,
    file_label: str,
    line: int,
    message: str,
    fix: str,
) -> None:
    findings.append(
        {
            "gate": gate,
            "severity": severity,
            "file": file_label,
            "line": line,
            "message": message,
            "fix": fix,
        }
    )


def extract_css_blocks(text: str) -> list[tuple[int, str, str]]:
    """Return (start_line, selector, body) for top-level CSS rule blocks (skipping @media wrappers lightly)."""
    blocks: list[tuple[int, str, str]] = []
    for match in re.finditer(r"([^{}@;][^{}]*?)\{([^{}]*)\}", text, re.DOTALL):
        selector = " ".join(match.group(1).split())
        body = match.group(2)
        blocks.append((line_number_at(text, match.start()), selector, body))
    return blocks


def audit_single_file(path: Path, base: Path) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    try:
        rel = path.relative_to(base).as_posix()
    except ValueError:
        rel = path.name

    text = path.read_text(encoding="utf-8-sig", errors="replace")
    lines = text.splitlines()
    suffix = path.suffix.lower()
    is_css = suffix == ".css"
    is_script = suffix in {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".html", ".htm", ".vue", ".svelte"}
    has_canvas = bool(
        re.search(r"<canvas\b|getContext\s*\(|OffscreenCanvas|WebGL", text, re.IGNORECASE)
    )
    has_raf = "requestAnimationFrame(" in text

    # IE01: Non-canvas requestAnimationFrame
    if is_script and has_raf and not has_canvas:
        for match in re.finditer(r"requestAnimationFrame\s*\(", text):
            ln = line_number_at(text, match.start())
            if not has_waiver(lines, ln - 1, "IE01"):
                add_finding(
                    findings,
                    "IE01",
                    "error",
                    rel,
                    ln,
                    "requestAnimationFrame used without <canvas>/WebGL/OffscreenCanvas context.",
                    "Replace DOM/SVG frame stepping with CSS transitions, WAAPI, or discrete state steps; add 'ie-allow: IE01' only for justified canvas-free simulations.",
                )

    # IE02: innerHTML rebuilds inside animation loops or visual canvas containers
    if is_script:
        for match in re.finditer(
            r"\b([A-Za-z_$][\w$]*(?:canvas|svg|stage|scene|chart|plot|visual|host)[\w$]*)\s*\.innerHTML\s*=",
            text,
            re.IGNORECASE,
        ):
            ln = line_number_at(text, match.start())
            if not has_waiver(lines, ln - 1, "IE02"):
                add_finding(
                    findings,
                    "IE02",
                    "error",
                    rel,
                    ln,
                    f"Full innerHTML replacement on visual container '{match.group(1)}'.",
                    "Keep a persistent SVG/DOM root and patch attributes or targeted child nodes (avoid tearing down the host and losing focus or accessibility state).",
                )
        if has_raf:
            for match in re.finditer(r"\.innerHTML\s*=", text):
                ln = line_number_at(text, match.start())
                if any(
                    f["gate"] == "IE02" and f["file"] == rel and f["line"] == ln
                    for f in findings
                ):
                    continue
                if not has_waiver(lines, ln - 1, "IE02"):
                    add_finding(
                        findings,
                        "IE02",
                        "warning",
                        rel,
                        ln,
                        "innerHTML assignment present alongside requestAnimationFrame loop.",
                        "Confirm innerHTML is never called per frame; patch persistent nodes instead.",
                    )

    # IE03: Canvas resize clears buffer without synchronous redraw
    if is_script and has_canvas:
        for match in re.finditer(
            r"\b([A-Za-z_$][\w$]*)\s*\.\s*(?:width|height)\s*=",
            text,
        ):
            var_name = match.group(1)
            if var_name.lower() in {"style", "rect", "bounds", "box", "size", "img", "image", "iframe"}:
                continue
            ln = line_number_at(text, match.start())
            if has_waiver(lines, ln - 1, "IE03"):
                continue
            # Check surrounding 18 lines for a synchronous draw/render/paint call
            window = "\n".join(lines[ln - 1 : min(len(lines), ln + 18)])
            has_sync_draw = bool(
                re.search(
                    r"\b(?:draw\w*|render\w*|paint\w*|clearRect|fillRect|stroke|beginPath|drawImage)\s*\(",
                    window,
                    re.IGNORECASE,
                )
            )
            only_raf = "requestAnimationFrame(" in window and not re.search(
                r"\b(?:draw\w*|render\w*|paint\w*)\s*\(", window, re.IGNORECASE
            )
            if not has_sync_draw or only_raf:
                add_finding(
                    findings,
                    "IE03",
                    "error",
                    rel,
                    ln,
                    f"Canvas dimension mutation '{var_name}.width/height =' lacks an immediate synchronous redraw call.",
                    "Invoke draw()/render() synchronously right after resizing the canvas backing store so ResizeObserver never flashes blank frames.",
                )

    # IE04: Canvas missing devicePixelRatio or dynamic matchMedia DPR listener
    if is_script and has_canvas:
        is_2d_canvas = bool(re.search(r"<canvas\b|getContext\s*\(\s*['\"]2d['\"]", text, re.IGNORECASE))
        if is_2d_canvas:
            first_match = re.search(r"<canvas\b|getContext\s*\(", text, re.IGNORECASE)
            ln = line_number_at(text, first_match.start()) if first_match else 1
            if not has_waiver(lines, ln - 1, "IE04"):
                if "devicePixelRatio" not in text:
                    add_finding(
                        findings,
                        "IE04",
                        "error",
                        rel,
                        ln,
                        "Canvas 2D usage does not scale backing store by window.devicePixelRatio.",
                        "Multiply canvas.width/height by window.devicePixelRatio while keeping CSS width/height in logical pixels, then ctx.scale(dpr, dpr).",
                    )
                if not re.search(r"matchMedia\s*\([^)]*(?:resolution|dppx)", text, re.IGNORECASE):
                    add_finding(
                        findings,
                        "IE04",
                        "warning",
                        rel,
                        ln,
                        "Canvas 2D usage lacks a matchMedia('(resolution: ...dppx)') listener for dynamic DPR changes.",
                        "Re-arm a matchMedia resolution listener whenever window.devicePixelRatio changes (zoom or cross-monitor drag).",
                    )

    # IE05: Offscreen pause via IntersectionObserver & visibilitychange
    if is_script and (has_raf or re.search(r"\bsetInterval\s*\(", text)):
        trigger = re.search(r"requestAnimationFrame\s*\(|\bsetInterval\s*\(", text)
        ln = line_number_at(text, trigger.start()) if trigger else 1
        if not has_waiver(lines, ln - 1, "IE05"):
            if "IntersectionObserver" not in text:
                add_finding(
                    findings,
                    "IE05",
                    "error",
                    rel,
                    ln,
                    "Continuous animation/timer loop lacks IntersectionObserver offscreen pause.",
                    "Observe the widget root with IntersectionObserver and pause ticks/frames whenever !entry.isIntersecting.",
                )
            if "visibilitychange" not in text:
                add_finding(
                    findings,
                    "IE05",
                    "warning",
                    rel,
                    ln,
                    "Animation/timer loop lacks document 'visibilitychange' pause handling.",
                    "Pause animation playback when document.visibilityState === 'hidden'.",
                )

    # IE06: Reserved geometry and tabular-nums in CSS / HTML <canvas>
    if is_css:
        for ln, selector, body in extract_css_blocks(text):
            if has_waiver(lines, ln - 1, "IE06"):
                continue
            is_stage = bool(
                re.search(
                    r"(?:\.pt-scene-canvas|\[data-practice\]\s+output|\.essay-stage|\.widget-stage)\s*(?:,|$)",
                    selector,
                )
            )
            if is_stage and not re.search(r"\b(?:aspect-ratio|min-height|height)\s*:", body):
                add_finding(
                    findings,
                    "IE06",
                    "error",
                    rel,
                    ln,
                    f"Visual stage selector '{selector}' does not reserve geometry (missing aspect-ratio or min-height).",
                    "Add aspect-ratio (preferred) or min-height to prevent cumulative layout shift when content updates.",
                )
    if suffix in {".html", ".htm", ".tsx", ".jsx", ".mdx", ".vue", ".svelte"}:
        for match in re.finditer(r"<canvas\b[^>]*>", text, re.IGNORECASE):
            tag = match.group(0)
            ln = line_number_at(text, match.start())
            if has_waiver(lines, ln - 1, "IE06"):
                continue
            has_dims = ("width=" in tag and "height=" in tag) or "aspect-ratio" in tag
            if not has_dims:
                add_finding(
                    findings,
                    "IE06",
                    "warning",
                    rel,
                    ln,
                    "<canvas> element omits explicit width/height attributes or inline aspect-ratio.",
                    "Reserve intrinsic dimensions via width/height or CSS aspect-ratio.",
                )

    # IE07: Controls placed above visuals or explanation between visual and controls
    if is_script:
        for pattern, msg, fix in (
            (
                r"class\s*=\s*[\"'][^\"']*practice-controls[^\"']*[\"'][\s\S]{0,400}<output\b",
                "Controls block ('practice-controls') is rendered before its visual/output region.",
                "Place <output> (visual and core readout) above .practice-controls so mobile fingers never obscure the graphic.",
            ),
            (
                r"class\s*=\s*[\"'][^\"']*pt-scene-explanation[^\"']*[\"'][\s\S]{0,500}pt-player-controls",
                "Variable-height explanation block ('pt-scene-explanation') sits above player controls.",
                "Order the player strictly as: visual canvas -> playback controls & scrubber -> variable-height explanation.",
            ),
        ):
            for match in re.finditer(pattern, text):
                ln = line_number_at(text, match.start())
                if not has_waiver(lines, ln - 1, "IE07"):
                    add_finding(findings, "IE07", "error", rel, ln, msg, fix)

    # IE08: Preset switch forcing reset to hidden frame 0
    if is_script:
        for match in re.finditer(r"\brecompute\s*\(\s*true\s*\)", text):
            ln = line_number_at(text, match.start())
            ctx = "\n".join(lines[max(0, ln - 6) : min(len(lines), ln + 2)])
            if re.search(r"preset|reset", ctx, re.IGNORECASE) and not has_waiver(lines, ln - 1, "IE08"):
                add_finding(
                    findings,
                    "IE08",
                    "error",
                    rel,
                    ln,
                    "Preset/reset handler passes restart=true, hiding the complete result frame at progress=0.",
                    "Pass false so preset and reset interactions immediately show the complete explanatory state.",
                )

    # IE09: Fixed wide SVG min-width breaking 390px mobile scroll
    if is_css:
        for ln, selector, body in extract_css_blocks(text):
            if has_waiver(lines, ln - 1, "IE09"):
                continue
            if re.search(r"svg|canvas|\.pt-scene-canvas", selector, re.IGNORECASE):
                mw = re.search(r"min-width\s*:\s*(\d+)px", body, re.IGNORECASE)
                if mw and int(mw.group(1)) >= 480:
                    add_finding(
                        findings,
                        "IE09",
                        "error",
                        rel,
                        ln,
                        f"Selector '{selector}' hardcodes min-width: {mw.group(1)}px, causing nested horizontal scroll traps on 390px mobile screens.",
                        "Use width: 100%; height: auto; with responsive SVG viewBox scaling instead of a >=480px minimum width.",
                    )

    # IE10: pointermove/mousemove dragging without setPointerCapture
    if is_script:
        for match in re.finditer(
            r"""addEventListener\s*\(\s*["'](?:pointermove|mousemove)["']""",
            text,
        ):
            ln = line_number_at(text, match.start())
            if not has_waiver(lines, ln - 1, "IE10") and "setPointerCapture" not in text:
                add_finding(
                    findings,
                    "IE10",
                    "error",
                    rel,
                    ln,
                    "Drag/pointermove listener found without setPointerCapture.",
                    "Call setPointerCapture(event.pointerId) on a persistent host container on pointerdown and release on pointerup/pointercancel, plus keyboard stepping.",
                )

    # IE11: Colour-only status encoding (red/green prose or circle-only status markers)
    if is_script:
        for match in re.finditer(r"红绿(?:比例|总数|点)|红点和绿点|red\s+and\s+green\s+dots", text, re.IGNORECASE):
            ln = line_number_at(text, match.start())
            if not has_waiver(lines, ln - 1, "IE11"):
                add_finding(
                    findings,
                    "IE11",
                    "warning",
                    rel,
                    ln,
                    f"Copy '{match.group(0)}' describes status solely by red/green colour.",
                    "Encode state with a second non-colour channel (e.g., circle vs diamond/triangle, solid vs dashed stroke, or ✓/✗) and name both shape and colour.",
                )
        for match in re.finditer(
            r"<circle\b[^>]*fill\s*=\s*[\"'][^\"']*(?:red|teal|green)[^\"']*[\"'][^>]*>",
            text,
            re.IGNORECASE,
        ):
            ln = line_number_at(text, match.start())
            if has_waiver(lines, ln - 1, "IE11"):
                continue
            # Look at a local +/- 18-line window for dual-channel cues (polygon, rect, path, text symbol, dashed stroke)
            ctx = "\n".join(lines[max(0, ln - 18) : min(len(lines), ln + 18)])
            has_dual_in_block = bool(
                re.search(
                    r"<polygon\b|data-point-status|stroke-dasharray|✓|✗|diamond|triangle",
                    ctx,
                    re.IGNORECASE,
                )
            )
            # Only flag when inside a drift/scatter loop that actually alternates teal/green and red
            if (
                re.search(r"scene-teal|green", ctx, re.IGNORECASE)
                and re.search(r"scene-red|\bred\b", ctx, re.IGNORECASE)
                and not has_dual_in_block
            ):
                add_finding(
                    findings,
                    "IE11",
                    "error",
                    rel,
                    ln,
                    "Chart encodes opposing status points purely as red vs teal/green <circle> elements without secondary shape differentiation.",
                    "Render opposing status points with distinct geometry (e.g. filled <circle> vs <polygon> diamond/triangle) so colourblind readers can distinguish them.",
                )

    # IE12: Inline SVG accessibility labels
    if is_script:
        for match in re.finditer(r"<svg\b([^>]*)>", text, re.IGNORECASE):
            attrs = match.group(1)
            ln = line_number_at(text, match.start())
            if has_waiver(lines, ln - 1, "IE12"):
                continue
            is_hidden = bool(re.search(r'aria-hidden\s*=\s*["\']true["\']', attrs, re.IGNORECASE))
            if is_hidden:
                continue
            has_a11y = bool(
                re.search(r"aria-label|aria-labelledby", attrs, re.IGNORECASE)
            )
            tail = text[match.end() : match.end() + 260]
            has_title = "<title" in tail.lower()
            if not has_a11y and not has_title:
                add_finding(
                    findings,
                    "IE12",
                    "warning",
                    rel,
                    ln,
                    "Inline <svg> lacks aria-label/aria-labelledby or <title> (and is not marked aria-hidden='true').",
                    "Add role='img', aria-label, and a <title> inside informative SVGs, or aria-hidden='true' for decorative icons.",
                )

    # IE13: Heavy third-party chart / animation libraries
    if is_script:
        for match in HEAVY_LIB_RE.finditer(text):
            ln = line_number_at(text, match.start())
            if not has_waiver(lines, ln - 1, "IE13"):
                add_finding(
                    findings,
                    "IE13",
                    "error",
                    rel,
                    ln,
                    f"Heavy external library '{match.group(1)}' detected without explicit IE13 waiver.",
                    "Prefer zero-heavy-library Web-native primitives (CSS/WAAPI, persistent inline SVG, HiDPI Canvas). If justified, document waiver_reason in Blueprint and add 'ie-allow: IE13 — <reason>'.",
                )

    return findings


def run_audit(target_path: str) -> dict[str, Any]:
    target = Path(target_path)
    if not target.exists():
        return {"ok": False, "error": f"Target path not found: {target_path}"}

    base = target.parent if target.is_file() else target
    files = collect_source_files(target)
    findings: list[dict[str, Any]] = []

    css_texts: list[tuple[Path, str]] = []
    for fpath in files:
        findings.extend(audit_single_file(fpath, base))
        if fpath.suffix.lower() == ".css":
            css_texts.append((fpath, fpath.read_text(encoding="utf-8-sig", errors="replace")))

    # Project-level CSS checks (aggregated across scanned stylesheets)
    if css_texts:
        combined_css = "\n".join(txt for _, txt in css_texts)
        first_css_rel = css_texts[0][0].relative_to(base).as_posix() if not target.is_file() else css_texts[0][0].name
        if not re.search(r"touch-action\s*:\s*manipulation", combined_css, re.IGNORECASE):
            if not re.search(r"ie-allow\s*:\s*[^*\n]*\bIE09\b", combined_css, re.IGNORECASE):
                add_finding(
                    findings,
                    "IE09",
                    "error",
                    first_css_rel,
                    1,
                    "No CSS rule sets 'touch-action: manipulation' on interactive buttons/controls.",
                    "Add 'touch-action: manipulation;' to button/summary/[role='button']/range rules to eliminate mobile double-tap zoom delays.",
                )
        has_motion = bool(re.search(r"\b(?:animation|transition)\s*:", combined_css, re.IGNORECASE))
        if has_motion and "prefers-reduced-motion" not in combined_css:
            if not re.search(r"ie-allow\s*:\s*[^*\n]*\bIE12\b", combined_css, re.IGNORECASE):
                add_finding(
                    findings,
                    "IE12",
                    "error",
                    first_css_rel,
                    1,
                    "Stylesheet uses CSS animations/transitions without any '@media (prefers-reduced-motion: reduce)' guard.",
                    "Add a prefers-reduced-motion: reduce fallback disabling non-essential transitions and animations.",
                )

    errors = sum(1 for f in findings if f["severity"] == "error")
    warnings = sum(1 for f in findings if f["severity"] == "warning")
    by_gate: dict[str, int] = {}
    for f in findings:
        by_gate[f["gate"]] = by_gate.get(f["gate"], 0) + 1

    return {
        "ok": errors == 0,
        "target": str(target.as_posix()),
        "files_scanned": len(files),
        "summary": {
            "errors": errors,
            "warnings": warnings,
            "total": len(findings),
            "by_gate": dict(sorted(by_gate.items())),
        },
        "findings": findings,
        "runtime_missing_evidence": RUNTIME_MISSING_EVIDENCE,
    }


def format_audit_markdown(report: dict[str, Any]) -> str:
    if "error" in report:
        return f"# Interactive Essay Audit Error\n\n{report['error']}\n"
    s = report["summary"]
    lines = [
        "# Interactive Essay Static Audit (`IE01–IE14`)",
        "",
        f"- Target: `{report['target']}`",
        f"- Files scanned: `{report['files_scanned']}`",
        f"- Errors: `{s['errors']}` | Warnings: `{s['warnings']}` | Total: `{s['total']}`",
        "",
        "## Findings",
        "",
    ]
    if not report["findings"]:
        lines.append("No static `IE01–IE13` findings detected.")
    else:
        lines.append("| Gate | Severity | Location | Finding | Fix |")
        lines.append("| --- | --- | --- | --- | --- |")
        for f in report["findings"]:
            loc = f"`{f['file']}:{f['line']}`"
            lines.append(f"| `{f['gate']}` | `{f['severity']}` | {loc} | {f['message']} | {f['fix']} |")
    lines.extend(["", "## Runtime `missing evidence` (`IE14`)", ""])
    for item in report["runtime_missing_evidence"]:
        lines.append(f"- **`{item['check']}`** (`{item['gate']}`): {item['detail']}")
    return "\n".join(lines) + "\n"


def run_audit_runtime(url: str, viewports_raw: str) -> dict[str, Any]:
    viewports: list[tuple[int, int]] = []
    for part in viewports_raw.split(","):
        part = part.strip().lower()
        if not part:
            continue
        m = re.fullmatch(r"(\d+)x(\d+)", part)
        if not m:
            return {"status": "error", "error": f"Invalid viewport '{part}'. Use WIDTHxHEIGHT."}
        viewports.append((int(m.group(1)), int(m.group(2))))
    if not viewports:
        viewports = [(1360, 864), (390, 864)]

    try:
        pw_mod = importlib.import_module("playwright.sync_api")
        if not callable(getattr(pw_mod, "sync_playwright", None)):
            raise ImportError("playwright.sync_api has no callable sync_playwright")
    except Exception as exc:  # noqa: BLE001
        return {
            "status": "missing_evidence",
            "url": url,
            "reason": f"Playwright unavailable in current Python interpreter: {type(exc).__name__}",
            "missing_evidence": RUNTIME_MISSING_EVIDENCE,
            "manual_devtools_steps": DEVTOOLS_MANUAL_STEPS,
            "reproducible_command": (
                f'python "<skill-dir>/scripts/interactive_essay_cli.py" audit-runtime "{url}" '
                f'--viewports "{viewports_raw}" --json'
            ),
        }

    results: list[dict[str, Any]] = []
    overall_ok = True
    try:
        with pw_mod.sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                for idx, (width, height) in enumerate(viewports):
                    scheme = "dark" if width <= 500 else "light"
                    page = browser.new_page(
                        viewport={"width": width, "height": height},
                        color_scheme=scheme,
                    )
                    page.set_default_timeout(10000)
                    page_errors: list[str] = []
                    page.on("pageerror", lambda e: page_errors.append(str(e)))
                    page.add_init_script(
                        """
                        window.__ieCls = 0;
                        try {
                          new PerformanceObserver((list) => {
                            for (const entry of list.getEntries()) {
                              if (!entry.hadRecentInput) window.__ieCls += entry.value;
                            }
                          }).observe({ type: 'layout-shift', buffered: true });
                        } catch {}
                        """
                    )
                    page.goto(url, wait_until="domcontentloaded")
                    page.wait_for_timeout(400)
                    metrics = page.evaluate(
                        """
                        () => {
                          const scrollWidth = document.documentElement.scrollWidth;
                          const innerWidth = window.innerWidth;
                          const btns = Array.from(document.querySelectorAll('button')).filter(
                            (b) => b.offsetParent !== null
                          );
                          const badTouch = btns.filter(
                            (b) => getComputedStyle(b).touchAction !== 'manipulation'
                          ).length;
                          const pairs = [];
                          const visual = document.querySelector('.pt-scene-canvas');
                          const controls = document.querySelector('.pt-player-controls');
                          if (visual && controls) {
                            const vr = visual.getBoundingClientRect();
                            const cr = controls.getBoundingClientRect();
                            pairs.push({
                              pair: 'pt-scene-canvas -> pt-player-controls',
                              ok: cr.top >= vr.bottom - 2,
                              visualBottom: Math.round(vr.bottom),
                              controlsTop: Math.round(cr.top),
                            });
                          }
                          const explanation = document.querySelector('.pt-scene-explanation');
                          if (controls && explanation) {
                            const cr = controls.getBoundingClientRect();
                            const er = explanation.getBoundingClientRect();
                            pairs.push({
                              pair: 'pt-player-controls -> pt-scene-explanation',
                              ok: er.top >= cr.bottom - 2,
                              controlsBottom: Math.round(cr.bottom),
                              explanationTop: Math.round(er.top),
                            });
                          }
                          document.querySelectorAll('[data-practice]').forEach((node) => {
                            const out = node.querySelector('output');
                            const ctl = node.querySelector('.practice-controls');
                            if (out && ctl) {
                              const or = out.getBoundingClientRect();
                              const cr = ctl.getBoundingClientRect();
                              pairs.push({
                                pair: `practice:${node.getAttribute('data-practice')}`,
                                ok: cr.top >= or.bottom - 2,
                                visualBottom: Math.round(or.bottom),
                                controlsTop: Math.round(cr.top),
                              });
                            }
                          });
                          return {
                            scrollWidth,
                            innerWidth,
                            overflow: scrollWidth > innerWidth + 1,
                            cls: Number((window.__ieCls || 0).toFixed(4)),
                            visibleButtons: btns.length,
                            buttonsWithoutTouchManipulation: badTouch,
                            geometryPairs: pairs,
                            title: document.title,
                            h1: document.querySelector('h1')?.textContent?.trim() || '',
                          };
                        }
                        """
                    )
                    # Optional accessibility snapshot if supported by installed Playwright version
                    a11y_summary: dict[str, Any]
                    if hasattr(page, "accessibility"):
                        snap = page.accessibility.snapshot()
                        a11y_summary = {
                            "available": bool(snap),
                            "root_role": snap.get("role") if isinstance(snap, dict) else None,
                            "child_count": len(snap.get("children", [])) if isinstance(snap, dict) else 0,
                        }
                    else:
                        a11y_summary = {"available": False, "note": "accessibility.snapshot() unavailable in this Playwright build"}

                    vp_ok = (
                        not metrics["overflow"]
                        and metrics["cls"] < 0.05
                        and metrics["buttonsWithoutTouchManipulation"] == 0
                        and all(p["ok"] for p in metrics["geometryPairs"])
                        and not page_errors
                    )
                    if not vp_ok:
                        overall_ok = False
                    results.append(
                        {
                            "viewport": f"{width}x{height}",
                            "color_scheme": scheme,
                            "ok": vp_ok,
                            "metrics": metrics,
                            "accessibility_tree": a11y_summary,
                            "page_errors": page_errors,
                        }
                    )
                    page.close()
            finally:
                browser.close()
    except Exception as exc:  # noqa: BLE001
        return {
            "status": "error",
            "url": url,
            "error": str(exc),
            "missing_evidence": RUNTIME_MISSING_EVIDENCE,
        }

    return {
        "status": "pass" if overall_ok else "fail",
        "url": url,
        "viewports": results,
        "still_missing_evidence": [
            "DevTools Paint Flashing visual review",
            "Colourblind/blur/low-contrast vision emulation review",
            "Human VoiceOver/NVDA screen-reader walkthrough",
            "DevTools FPS caveat (open DevTools depresses DOM-heavy FPS)",
        ],
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="interactive_essay_cli",
        description="Validate Essay Blueprints and audit interactive technical essays (IE01-IE14).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_val = sub.add_parser("validate", help="Validate an Essay Blueprint JSON file (or '-' for stdin).")
    p_val.add_argument("blueprint", help="Path to blueprint JSON file, or '-' to read stdin.")
    p_val.add_argument("--json", action="store_true", help="Emit JSON output.")
    p_val.add_argument("--output", default=None, help="Write UTF-8 output to file.")

    p_aud = sub.add_parser("audit", help="Run offline IE01-IE13 static audit with IE14 missing_evidence.")
    p_aud.add_argument("target", help="File or directory path to audit.")
    p_aud.add_argument("--json", action="store_true", help="Emit JSON output.")
    p_aud.add_argument("--format", choices=("json", "markdown"), default="json")
    p_aud.add_argument("--allow-warnings", action="store_true", help="Exit 0 when only warnings occur.")
    p_aud.add_argument("--output", default=None, help="Write UTF-8 output to file.")

    p_rt = sub.add_parser("audit-runtime", help="Optional Playwright dual-viewport runtime audit.")
    p_rt.add_argument("url", help="Local preview URL to audit.")
    p_rt.add_argument("--viewports", default="1360x864,390x864")
    p_rt.add_argument("--strict-runtime", action="store_true", help="Exit 2 when Playwright is missing.")
    p_rt.add_argument("--json", action="store_true", help="Emit JSON output.")
    p_rt.add_argument("--output", default=None, help="Write UTF-8 output to file.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    configure_stdio()
    args = build_parser().parse_args(argv)

    if args.command == "validate":
        try:
            raw = sys.stdin.read() if args.blueprint == "-" else Path(args.blueprint).read_text(encoding="utf-8-sig")
            data = json.loads(raw)
        except (OSError, json.JSONDecodeError) as exc:
            report = {"ok": False, "errors": [f"Failed to load blueprint: {exc}"], "warnings": [], "widget_count": 0}
            write_output(json.dumps(report, ensure_ascii=False, indent=2), args.output)
            return 1
        report = validate_blueprint(data)
        if args.json:
            write_output(json.dumps(report, ensure_ascii=False, indent=2), args.output)
        else:
            lines = [f"Blueprint validation: {'PASS' if report['ok'] else 'FAIL'} ({report['widget_count']} widgets)"]
            lines.extend(f"  ERROR: {e}" for e in report["errors"])
            lines.extend(f"  WARN: {w}" for w in report["warnings"])
            write_output("\n".join(lines), args.output)
        return 0 if report["ok"] else 1

    if args.command == "audit":
        report = run_audit(args.target)
        if "error" in report:
            write_output(json.dumps(report, ensure_ascii=False, indent=2), args.output)
            return 1
        fmt = "json" if args.json else args.format
        rendered = (
            json.dumps(report, ensure_ascii=False, indent=2)
            if fmt == "json"
            else format_audit_markdown(report)
        )
        write_output(rendered, args.output)
        if report["summary"]["errors"] > 0:
            return 1
        if not args.allow_warnings and report["summary"]["warnings"] > 0:
            return 0
        return 0

    if args.command == "audit-runtime":
        report = run_audit_runtime(args.url, args.viewports)
        write_output(json.dumps(report, ensure_ascii=False, indent=2), args.output)
        if report["status"] == "missing_evidence":
            return 2 if args.strict_runtime else 0
        return 0 if report["status"] == "pass" else 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
