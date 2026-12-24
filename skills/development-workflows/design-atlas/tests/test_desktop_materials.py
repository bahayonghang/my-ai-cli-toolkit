#!/usr/bin/env python3
"""Deterministic contract checks for references/desktop-materials.md (ADR-0001 / ADR-0002)."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parents[2]
REFERENCES = SKILL_ROOT / "references"
DESKTOP_MATERIALS_SPEC = REFERENCES / "desktop-materials.md"
ADR_0002 = REPO_ROOT / "docs" / "adr" / "0002-hyperglass-external-composition-without-gpui-fork.md"
ADR_0005 = REPO_ROOT / "docs" / "adr" / "0005-gpui-030-directcomposition-and-source-baseline.md"

LINK_DEFINITION = re.compile(r"^\[([^\]]+)\]:\s*(\S+)\s*$", re.MULTILINE)
LOCAL_USER_PATH = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]|/home/[a-z]|/Users/[A-Za-z]")
STOCK_RUN = "**run** (stock gpui-pre 0.3.15)"
PATCHED_PROVENANCE = "observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI"

# Clean-room blacklist assembled from fragments so forbidden tokens never appear literally here.
_FORBIDDEN_NAME = "".join(("Ar", "gus"))
FORBIDDEN_STRINGS = (
    f"ref/{_FORBIDDEN_NAME}",
    _FORBIDDEN_NAME,
    "_".join(("set", "content", "zoom")),
    "_".join(("paint", "composition", "overlay")),
    "_".join(("hover", "fills", "in", "place")),
    "_".join(("request", "isolated", "animation", "frame")),
    "_".join(("report", "a11y", "text")),
)

CANONICAL_SLIDERS = (
    ("hg_frost", "52"),
    ("hg_tint", "50"),
    ("hg_refraction", "67"),
    ("hg_saturation", "62"),
    ("hg_surface", "50"),
)

REQUIRED_SECTIONS = (
    "Unified user configuration contract",
    "Cross-platform OS capability and degradation truth table",
    "Opt-in HyperGlass architecture blueprint",
    "Lifecycle, power governance, and backdrop luma readback",
    "Optical Lens and Liquid Control interaction specs",
    "Evidence ledger and sources",
)


def spec_text() -> str:
    return DESKTOP_MATERIALS_SPEC.read_text(encoding="utf-8")


def inline_targets(text: str) -> list[str]:
    return re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text)


def section_body(text: str, heading: str, next_heading: str | None = None) -> str:
    body = text.split(heading, 1)[1]
    if next_heading is not None:
        body = body.split(next_heading, 1)[0]
    return body


def parse_markdown_table(block: str) -> list[list[str]]:
    rows = []
    for line in block.splitlines():
        if line.startswith("| ") and not line.startswith("| ---"):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows[1:] if len(rows) > 1 else []


def unanchored_run_claims(text: str) -> list[str]:
    """Return context for any **run** token that does not name the 0.11.0 stock anchor."""
    bad = []
    for match in re.finditer(r"\*\*run\*\*", text):
        if text.startswith(STOCK_RUN[len("**run**") :], match.end()):
            continue
        bad.append(text[max(0, match.start() - 40) : match.end() + 40])
    return bad


class DesktopMaterialsContractTests(unittest.TestCase):
    def test_file_exists_with_utf8_and_no_trailing_whitespace(self) -> None:
        self.assertTrue(DESKTOP_MATERIALS_SPEC.is_file(), "references/desktop-materials.md must exist")
        for path in (DESKTOP_MATERIALS_SPEC, Path(__file__).resolve()):
            with self.subTest(path=path.name):
                raw = path.read_bytes()
                self.assertNotIn(b"\r", raw.replace(b"\r\n", b"\n"), f"{path.name}: bare CR byte")
                text = raw.decode("utf-8").replace("\r\n", "\n")
                self.assertTrue(text.endswith("\n"), f"{path.name}: missing trailing newline")
                self.assertFalse(text.endswith("\n\n"), f"{path.name}: extra trailing blank line")
                for lineno, line in enumerate(text.splitlines(), start=1):
                    self.assertEqual(line, line.rstrip(" \t"), f"{path.name}: trailing whitespace on line {lineno}")

    def test_sections_in_order_and_shared_host_scope(self) -> None:
        text = spec_text()
        headings = re.findall(r"^## (\d+)\. (.+)$", text, re.MULTILINE)
        self.assertEqual([title for _num, title in headings], list(REQUIRED_SECTIONS))
        self.assertEqual([int(num) for num, _title in headings], list(range(1, len(REQUIRED_SECTIONS) + 1)))

        opening = text.split("## 1. ", 1)[0]
        for token in ("GPUI", "Tauri/WebView", "macOS Swift/AppKit", "ADR-0001", "ADR-0002", "ADR-0005", "v0.3.0"):
            with self.subTest(opening_token=token):
                self.assertIn(token, opening)

    def test_links_and_dated_sources_are_valid(self) -> None:
        text = spec_text()
        local_targets = [target for target in inline_targets(text) if "://" not in target]
        self.assertTrue(local_targets, "desktop-materials.md must link sibling references")
        for target in local_targets:
            with self.subTest(local_target=target):
                resolved = (DESKTOP_MATERIALS_SPEC.parent / target).resolve()
                self.assertTrue(resolved.is_relative_to(SKILL_ROOT.resolve()), target)
                self.assertTrue(resolved.is_file(), target)

        defined = dict(LINK_DEFINITION.findall(text))
        used = set(re.findall(r"\]\[([^\]]+)\]", text))
        self.assertTrue(used, "desktop-materials.md must cite external primary sources")
        self.assertEqual(used, set(defined), "every reference link must be both defined and used")
        for label, url in defined.items():
            with self.subTest(label=label):
                self.assertTrue(url.startswith("https://"), url)
                self.assertNotIn("/skills/", url)
                self.assertNotIn("zed-industries/zed/blob/322cd509", url)

        gpui_links = [url for url in defined.values() if "zed-industries/gpui/blob/v0.3.0/" in url]
        self.assertGreaterEqual(len(gpui_links), 3)
        self.assertTrue(any("gpui_platform_windows" in url for url in gpui_links))
        self.assertTrue(any("gpui_renderer_d3d11" in url for url in gpui_links))

        stamps = re.findall(r"Last verified: (\d{4}-\d{2}-\d{2}) against \[[^\]]+\]\[([^\]]+)\]", text)
        self.assertTrue(stamps, "desktop-materials.md must carry dated `Last verified` source lines")
        self.assertEqual(len(stamps), text.count("Last verified: 2"))
        for _date, label in stamps:
            self.assertIn(label, defined)

    def test_unified_user_configuration_contract(self) -> None:
        sec1 = section_body(spec_text(), "## 1. Unified user configuration contract", "## 2. ")
        rows = parse_markdown_table(sec1)
        by_field = {row[0].strip("`"): row for row in rows if row}

        for key in (
            "theme",
            "backdrop",
            "menu_material",
            "solid_cleartype",
            "hg_frost",
            "hg_tint",
            "hg_refraction",
            "hg_saturation",
            "hg_surface",
            "hg_freeze_behind",
        ):
            with self.subTest(config_key=key):
                self.assertIn(key, by_field, f"missing canonical config field `{key}`")

        for val in ("system", "light", "dark", "black"):
            self.assertIn(val, " ".join(by_field["theme"]))
        for val in ("mica", "mica_alt", "acrylic", "solid", "hyperglass"):
            self.assertIn(val, " ".join(by_field["backdrop"]))
        for val in ("automatic", "mica", "mica_alt", "acrylic", "solid", "hyperglass"):
            self.assertIn(val, " ".join(by_field["menu_material"]))
        self.assertIn("false", " ".join(by_field["solid_cleartype"]).lower())
        self.assertIn("false", " ".join(by_field["hg_freeze_behind"]).lower())

        for slider, default in CANONICAL_SLIDERS:
            with self.subTest(slider=slider, default=default):
                row_text = " ".join(by_field[slider])
                self.assertIn("0..=100", row_text)
                self.assertIn(f"`{default}`", row_text)

        self.assertIn("Reset", sec1)

    def test_os_capability_and_degradation_truth_table(self) -> None:
        sec2 = section_body(
            spec_text(),
            "## 2. Cross-platform OS capability and degradation truth table",
            "## 3. ",
        )

        # Unconditional overrides
        for token in (
            "High Contrast",
            "Reduce Transparency",
            'theme == "black"',
            "OLED",
            "alpha == 1.0",
            "Solid",
        ):
            with self.subTest(override_token=token):
                self.assertIn(token, sec2)

        # Windows 11 (>= 22621)
        for token in (
            "22621",
            "mica_alt",
            "menu_material",
            "0.8",
            "DWMWCP_DEFAULT",
            "solid_cleartype",
            "instant-toggle",
        ):
            with self.subTest(win11_token=token):
                self.assertIn(token, sec2)

        # Windows 10 (< 22621)
        for token in (
            "build < 22621",
            "RtlGetVersion",
            "CurrentBuild",
            "GetVersionEx",
            "main window only",
            "inline disclosure",
        ):
            with self.subTest(win10_token=token):
                self.assertIn(token, sec2)

        # macOS 26+
        for token in (
            "macOS 26+",
            "NSGlassEffectView",
            "hasShadow = false",
            "Surface Wash",
            "Liquid Control",
            "0.62",
            "0.78",
            "0.85",
            "0.92",
            "0.18",
            "0.22",
            "0.40",
            "0.45",
        ):
            with self.subTest(macos26_token=token):
                self.assertIn(token, sec2)

        # macOS 13-15
        for token in (
            "macOS 13–15",
            "NSVisualEffectView",
            ".sidebar",
            ".underWindowBackground",
            ".hudWindow",
            ".popover",
            "ScreenCaptureKit",
            "Screen Recording",
        ):
            with self.subTest(macos13_15_token=token):
                self.assertIn(token, sec2)

        # Linux cross-stack Opaque baseline stays unchanged (never adds Wayland blur into AppearanceConfig)
        for token in ("Linux", "Opaque", "stepped neutral"):
            with self.subTest(linux_token=token):
                self.assertIn(token, sec2)

        sec1 = section_body(spec_text(), "## 1. Unified user configuration contract", "## 2. ")
        self.assertNotIn("wayland_blur", sec1)

        # window-vibrancy v0.9.0 upstream Tauri host sync & Wayland optional extension note
        for token in (
            "window-vibrancy",
            "v0.9.0",
            "LiquidGlassOptions",
            "content_view",
            "opaque",
            "radius",
            "clipsToBounds",
            ".interactive(true)",
            "effectIsInteractive",
            "macOS 27.0+",
            "macOS 26",
            "macOSPrivateApi",
            "DwmSetWindowAttribute",
            "DWMWA_USE_IMMERSIVE_DARK_MODE",
            "apply_wayland_blur",
            "clear_wayland_blur",
            "ext-background-effect-v1",
            "KDE Plasma 6.8+",
            "RoundedRect",
            "AppearanceConfig",
            "未验证",
        ):
            with self.subTest(wv_090_token=token):
                self.assertIn(token, sec2)

        self.assertRegex(
            sec2,
            r"(?is)apply_wayland_blur.*optional extension|optional extension.*apply_wayland_blur",
        )
        self.assertRegex(
            sec2,
            r"(?is)not.*AppearanceConfig|AppearanceConfig.*not",
        )

    def test_hyperglass_architecture_shaders_and_dual_capture(self) -> None:
        sec3 = section_body(
            spec_text(),
            "## 3. Opt-in HyperGlass architecture blueprint",
            "## 4. ",
        )
        for token in (
            "DirectComposition",
            "ADR-0005",
            "v0.3.0",
            "322cd509",
            "gpui_renderer_d3d11",
            "CreateTargetForHwnd(hwnd, false)",
            "DCOMPOSITION_ERROR_WINDOW_ALREADY_COMPOSED",
            "Tauri WebView2",
            "cargo metadata",
            "topmost = false",
            "CreateTargetForHwnd",
            "26100",
            "CaptureMode::Session",
            "graphicsCaptureWithoutBorder == Allowed",
            "IDisplayGraphicsCaptureSession",
            "IDirect3D11CaptureFrame3",
            "experimental boundary",
            "CaptureMode::Affinity",
            "IDXGIOutputDuplication",
            "WDA_EXCLUDEFROMCAPTURE",
            "screenshots",
            "recordings",
            "screen sharing",
            "PSCrop",
            "DXGI_MODE_ROTATION",
            "scRGB",
            "sRGB",
            "PSDown",
            "13-tap",
            "Jimenez",
            "9-level",
            "PSGlass",
            "Snell",
            "corner-normal",
            "rim highlight",
            "inner shade",
            "MAX_LENSES = 8",
            "[52, 50, 67, 62, 50]",
            "0.40–0.70",
        ):
            with self.subTest(hyperglass_token=token):
                self.assertIn(token, sec3)

    def test_lifecycle_power_governance_and_luma_readback(self) -> None:
        sec4 = section_body(
            spec_text(),
            "## 4. Lifecycle, power governance, and backdrop luma readback",
            "## 5. ",
        )
        for token in (
            "Running",
            "Mica",
            "Solid",
            "60 fps",
            "30 fps",
            "20 fps",
            "15 s",
            "idle",
            "hidden",
            "minimized",
            "cloaked",
            "occluded",
            "hg_freeze_behind",
            "foreground",
            "pointer enter",
            "luma",
        ):
            with self.subTest(lifecycle_token=token):
                self.assertIn(token, sec4)

    def test_optical_lens_and_liquid_control_specs(self) -> None:
        sec5 = section_body(
            spec_text(),
            "## 5. Optical Lens and Liquid Control interaction specs",
            "## 6. ",
        )
        for token in (
            "Optical Lens",
            "MAX_LENSES = 8",
            "Row capsule",
            "14 px",
            "top-rounded",
            "bottom-clipped",
            "Circle button",
            "spring glide",
            "`Rest`",
            "`Moving`",
            "140 ms",
            "`Settling`",
            "70 ms",
            "Liquid Control",
            "46×20",
            "1.3×",
            "slider",
            "dropdown",
            "only over glass",
            "reduce_motion",
        ):
            with self.subTest(interaction_token=token):
                self.assertIn(token, sec5)

    def test_evidence_provenance_mit_attributions_and_clean_room(self) -> None:
        """Mechanical clean-room/anti-doxxing scan; upstream zero-copy originality is source-review evidence, not replaced by regex tests."""
        text = spec_text()

        # MIT attributions
        self.assertIn("rustyfiles", text)
        self.assertIn("tomacco/amazing-glass", text)
        self.assertIn("MIT", text)

        # Patched gpui-pre provenance string must appear verbatim
        self.assertIn(PATCHED_PROVENANCE, text)
        self.assertGreaterEqual(
            text.count(PATCHED_PROVENANCE),
            3,
            "every rustyfiles-sourced DirectComposition/GPUI observation must carry the exact provenance string",
        )

        # Evidence grading hygiene: zero unanchored **run** and zero bare | run | cells
        self.assertEqual(unanchored_run_claims(text), [])
        self.assertIsNone(re.search(r"\|\s*run\s*\|", text, re.IGNORECASE))
        self.assertIn("**未验证**", text)
        self.assertIn("**source**", text)

        # window-vibrancy v0.9.0 primary-source URLs and dated anchor
        defined = dict(LINK_DEFINITION.findall(text))
        wv_links = [
            url for url in defined.values() if "tauri-apps/window-vibrancy/blob/window-vibrancy-v0.9.0/" in url
        ]
        self.assertGreaterEqual(len(wv_links), 4)
        self.assertIn("Last verified: 2026-12-24 against ", text)
        self.assertIn("gpui-kit v1.1.0", text)

        # Clean-room notice & blacklist
        self.assertIn("AGPL-3.0", text)
        self.assertIn("NOASSERTION", text)
        for forbidden in FORBIDDEN_STRINGS:
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, text)

        # Anti-doxxing: zero local OS user paths
        self.assertIsNone(LOCAL_USER_PATH.search(text), "desktop-materials.md must not contain local user paths")

    def test_adr_0005_amends_adr_0002_for_gpui_030_topmost_false_conflict(self) -> None:
        self.assertTrue(ADR_0005.is_file(), "docs/adr/0005-gpui-030-directcomposition-and-source-baseline.md must exist")
        adr5 = ADR_0005.read_text(encoding="utf-8")
        for token in (
            "status: accepted",
            "ADR-0002",
            "322cd509",
            "CreateTargetForHwnd(hwnd, true)",
            "v0.3.0",
            "531fd5df",
            "gpui_renderer_d3d11/src/directx_renderer.rs",
            "CreateTargetForHwnd(hwnd, false)",
            "topmost = false",
            "MicaBackdrop",
            "Opaque",
            "v1.0.0",
            "devsweep#5",
            "stock gpui-pre 0.3.15",
            "未验证",
        ):
            with self.subTest(adr5_token=token):
                self.assertIn(token, adr5)

        adr2 = ADR_0002.read_text(encoding="utf-8")
        self.assertIn("ADR-0005", adr2)
        self.assertIn("0005-gpui-030-directcomposition-and-source-baseline.md", adr2)


if __name__ == "__main__":
    unittest.main()
