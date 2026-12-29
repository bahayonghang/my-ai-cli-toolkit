#!/usr/bin/env python3
"""Contract tests for 0.12.0 GPUI & Windows native-glass / HyperGlass upgrades (Issue #122)."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES = SKILL_ROOT / "references"
GPUI_SPEC = REFERENCES / "implementation-gpui.md"
GPUI_WINDOWS_SPEC = REFERENCES / "gpui-windows.md"

NATIVE_GLASS_ROLES = (
    "window-bg",
    "content-bg",
    "tile-bg",
    "card-bg",
    "bar-bg",
    "hover",
    "pressed",
    "selection",
    "border",
    "divider",
    "control-edge",
    "ink",
    "muted",
    "accent",
    "accent-text",
    "on-accent",
    "danger",
)

FLUENT_0110_ROLES = (
    "window-bg",
    "sheet",
    "layer-strong",
    "well",
    "control-face",
    "hover",
    "press",
    "sheet-edge",
    "stroke-strong",
    "control-edge",
    "ink",
    "muted",
    "flyout",
    "sheet-solid",
)

HG_CANONICAL_KEYS = (
    "hg_frost",
    "hg_tint",
    "hg_refraction",
    "hg_saturation",
    "hg_surface",
    "hg_freeze_behind",
)

PATCHED_PROVENANCE = "observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI"
STOCK_RUN = "**run** (stock gpui-pre 0.3.15)"
DEVSWEEP_RUN_PREFIX = re.compile(r"\([A-F](?:[\u2013-][A-F])?, (?:all )?$")
LINK_DEFINITION = re.compile(r"^\[([^\]]+)\]:\s*(\S+)\s*$", re.MULTILINE)

# Split clean-room fragments so forbidden strings never appear literally in the skill tree.
_FORBIDDEN_NAME = "".join(("Ar", "gus"))
_FORBIDDEN_PATHS = (f"ref/{_FORBIDDEN_NAME}", f"ref/repo/{_FORBIDDEN_NAME}")
_LOCAL_USER_PATH = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]|/home/[a-z]|/Users/[A-Za-z]")


def section_body(text: str, heading: str, next_heading: str | None = None) -> str:
    body = text.split(heading, 1)[1]
    if next_heading is not None:
        body = body.split(next_heading, 1)[0]
    return body


def subsection_body(section: str, heading: str) -> str:
    parts = re.split(r"(?m)^### ", section)
    for part in parts[1:]:
        title, _, rest = part.partition("\n")
        if title.strip() == heading:
            return rest
    raise AssertionError(f"missing subsection ### {heading}")


def parse_markdown_table(block: str) -> list[list[str]]:
    rows = []
    for line in block.splitlines():
        if line.startswith("| ") and not line.startswith("| ---"):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows[1:] if len(rows) > 1 else []


def unanchored_run_claims(text: str, *, allow_devsweep: bool = True) -> list[str]:
    bad = []
    for match in re.finditer(r"\*\*run\*\*", text):
        if text.startswith(STOCK_RUN[len("**run**") :], match.end()):
            continue
        before = text[max(0, match.start() - 12) : match.start()]
        if allow_devsweep and DEVSWEEP_RUN_PREFIX.search(before):
            continue
        bad.append(text[max(0, match.start() - 40) : match.end() + 40])
    return bad


class GpuiNativeGlass0120Tests(unittest.TestCase):
    def setUp(self) -> None:
        self.gpui_text = GPUI_SPEC.read_text(encoding="utf-8")
        self.win_text = GPUI_WINDOWS_SPEC.read_text(encoding="utf-8")

    def test_implementation_gpui_integrates_native_glass_in_sections_1_3_9(self) -> None:
        sec1 = section_body(self.gpui_text, "## 1. Scope and project root", "## 2. ")
        self.assertIn("style:native-glass", sec1)

        sec3 = section_body(self.gpui_text, "## 3. Token layer", "## 4. ")
        for token in (
            "style:native-glass",
            "native-glass",
            "17 canonical roles",
            "colors",
            "dark.colors",
            "oled.colors",
            "opaque.{light,dark,oled}",
            "6-group contrast gates",
        ):
            with self.subTest(sec="3", token=token):
                self.assertIn(token, sec3)

        sec9 = section_body(self.gpui_text, "## 9. Verify", "## 10. ")
        for token in (
            "style:native-glass",
            "oled.colors",
            "opaque.{light,dark,oled}",
            "6-group contrast gates",
            "Tokens::oled()",
        ):
            with self.subTest(sec="9", token=token):
                self.assertIn(token, sec9)

    def test_explicit_17_role_mapping_table_covers_native_glass_and_0110_fluent_roles(self) -> None:
        sec3 = section_body(self.gpui_text, "## 3. Token layer", "## 4. ")
        rows = parse_markdown_table(sec3)
        self.assertEqual(len(rows), 17, "mapping table must list all 17 canonical native-glass roles")
        mapped_native = [row[0].strip("`") for row in rows]
        self.assertEqual(mapped_native, list(NATIVE_GLASS_ROLES))

        fluent_col = " ".join(row[1] for row in rows)
        for role in FLUENT_0110_ROLES:
            with self.subTest(fluent_role=role):
                self.assertIn(f"`{role}`", fluent_col)

    def test_section_4_decision_gate_and_opt_in_hyperglass_subsection(self) -> None:
        sec4 = section_body(self.gpui_text, "## 4. Material translation", "## 5. ")
        headings = re.findall(r"(?m)^### (.+)$", sec4)
        self.assertEqual(len(headings), 5)
        self.assertIn(
            "Opt-in HyperGlass (external DirectComposition, Optical Lens & Liquid Control)",
            headings,
        )

        gate = subsection_body(sec4, "Desktop glass decision gate")
        gate_rows = parse_markdown_table(gate)
        self.assertEqual(len(gate_rows), 4)
        self.assertTrue(any("Opt-in HyperGlass" in row[1] for row in gate_rows))

        hg = subsection_body(
            sec4,
            "Opt-in HyperGlass (external DirectComposition, Optical Lens & Liquid Control)",
        )
        for token in (
            "desktop-materials.md",
            "desktop-shell-settings.md",
            "ADR-0005",
            "322cd509",
            "v0.3.0",
            "gpui_renderer_d3d11",
            "CreateTargetForHwnd(hwnd, false)",
            "topmost = false",
            "topmost = true",
            "CreateTargetForHwnd",
            "CreateSwapChainForComposition",
            "DCOMPOSITION_ERROR_WINDOW_ALREADY_COMPOSED",
            "cargo metadata",
            "Running",
            "MicaBackdrop",
            "Opaque",
            "未验证",
            PATCHED_PROVENANCE,
            "Optical Lens",
            "canvas",
            "Rest",
            "Moving",
            "Settling",
            "Liquid Control",
            "reduce_motion",
            *HG_CANONICAL_KEYS,
        ):
            with self.subTest(token=token):
                self.assertIn(token, hg)

        self.assertEqual(unanchored_run_claims(hg, allow_devsweep=False), [])
        self.assertNotIn("**run**", hg)

    def test_sections_7_and_8_link_shared_desktop_specs(self) -> None:
        sec7 = section_body(self.gpui_text, "## 7. Layout", "## 8. ")
        sec8 = section_body(self.gpui_text, "## 8. Window material", "## 9. ")
        for name, body in (("sec7", sec7), ("sec8", sec8)):
            with self.subTest(section=name):
                self.assertIn("desktop-shell-settings.md", body)
                self.assertIn("desktop-materials.md", body)
        self.assertIn(PATCHED_PROVENANCE, sec8)
        for token in ("ADR-0005", "v0.3.0", "CreateTargetForHwnd(hwnd, false)", "MicaBackdrop", "Opaque"):
            with self.subTest(sec8_token=token):
                self.assertIn(token, sec8)

    def test_windows_9_row_r1_table_and_section_6_contracts(self) -> None:
        sec1 = section_body(self.win_text, "## 1. Window material and rendering pitfalls", "## 2. ")
        dedented = "\n".join(line.strip() for line in sec1.splitlines())
        rows = [row for row in parse_markdown_table(dedented) if row and row[0].isdigit()]
        self.assertEqual(len(rows), 9)
        self.assertIn("SPI_GETHIGHCONTRAST", rows[0][1])
        # #193 migrates the original Windows order to desktop-materials §2.
        self.assertIn("desktop-materials.md", sec1)
        self.assertIn("AdvancedEffectsEnabled == false", rows[1][1])
        self.assertNotIn("follow system", rows[1][1].lower())
        self.assertIn("In-app reduce transparency = on", rows[2][1])
        self.assertIn('theme = "black"', rows[3][1])
        self.assertNotIn("explicit allow", rows[7][1])
        self.assertIn("< 22621", rows[4][1])
        self.assertIn("popups/menus/secondary windows forced `Opaque`", rows[4][1])
        self.assertIn('backdrop = "hyperglass"', rows[5][1])
        self.assertIn('backdrop = "acrylic"', rows[6][1])
        self.assertIn("DWMWCP_DEFAULT", rows[6][4])
        self.assertIn("0.8", rows[6][4])
        self.assertIn("Mica", rows[7][1])
        self.assertIn('backdrop = "solid"', rows[8][1])
        self.assertIn("solid_cleartype", rows[8][2])

        sec6 = section_body(
            self.win_text,
            "## 6. Opt-in HyperGlass external composition and Windows 10 layered fallback",
        )
        # Keep Section 6 table-free so Section 5 table parsers stay isolated.
        self.assertEqual(parse_markdown_table(sec6), [])
        for token in (
            "desktop-materials.md",
            "desktop-shell-settings.md",
            "ADR-0005",
            "322cd509",
            "v0.3.0",
            "gpui_renderer_d3d11",
            "CreateTargetForHwnd(hwnd, false)",
            "CreateTargetForHwnd",
            "topmost = false",
            "topmost = true",
            "DCOMPOSITION_ERROR_WINDOW_ALREADY_COMPOSED",
            "cargo metadata",
            "MicaBackdrop",
            "Opaque",
            "IDisplayGraphicsCaptureSession",
            "IDirect3D11CaptureFrame3",
            "graphicsCaptureWithoutBorder == Allowed",
            "IDXGIOutputDuplication",
            "WDA_EXCLUDEFROMCAPTURE",
            "screenshots",
            "< 22621",
            "main window only",
            "menu_material",
            "0.8",
            "DWMWCP_DEFAULT",
            "solid_cleartype",
            'theme = "black"',
            "Optical Lens",
            "canvas",
            "Rest",
            "Moving",
            "Settling",
            "Liquid Control",
            "SPI_GETCLIENTAREAANIMATION",
            "未验证",
            PATCHED_PROVENANCE,
        ):
            with self.subTest(sec6_token=token):
                self.assertIn(token, sec6)

        self.assertEqual(unanchored_run_claims(self.win_text, allow_devsweep=False), [])
        self.assertIsNone(re.search(r"\|\s*run\s*\|", self.win_text, re.IGNORECASE))

    def test_reference_links_dated_stamps_and_clean_room_invariants(self) -> None:
        for name, text in (("implementation-gpui.md", self.gpui_text), ("gpui-windows.md", self.win_text)):
            with self.subTest(doc=name):
                defined = dict(LINK_DEFINITION.findall(text))
                used = set(re.findall(r"\]\[([^\]]+)\]", text))
                self.assertEqual(used, set(defined))
                stamps = re.findall(r"Last verified: (\d{4}-\d{2}-\d{2}) against \[[^\]]+\]\[([^\]]+)\]", text)
                self.assertEqual(len(stamps), text.count("Last verified: 2"))
                for _date, label in stamps:
                    self.assertIn(label, defined)
                for forbidden in (_FORBIDDEN_NAME, *_FORBIDDEN_PATHS):
                    self.assertNotIn(forbidden, text)
                self.assertIsNone(_LOCAL_USER_PATH.search(text))

        self_text = Path(__file__).read_text(encoding="utf-8")
        for forbidden in (_FORBIDDEN_NAME, *_FORBIDDEN_PATHS):
            self.assertNotIn(forbidden, self_text)
        self.assertIsNone(_LOCAL_USER_PATH.search(self_text))


if __name__ == "__main__":
    unittest.main()
