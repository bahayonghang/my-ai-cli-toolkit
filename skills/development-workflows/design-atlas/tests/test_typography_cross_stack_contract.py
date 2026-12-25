#!/usr/bin/env python3
"""Cross-stack typography alignment contract tests for GPUI, Windows GPUI, Tauri, and macOS Swift/AppKit (#173)."""

from __future__ import annotations

import re
import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

from _contract_helpers import (  # noqa: E402
    SKILL_ROOT,
    assert_clean_room_and_anti_doxxing,
    assert_files_utf8_lf_no_trailing_whitespace,
    inline_targets,
    section_body,
)

REFERENCES = SKILL_ROOT / "references"
TYPOGRAPHY_DOC = REFERENCES / "typography-system.md"
GPUI_SPEC = REFERENCES / "implementation-gpui.md"
GPUI_WINDOWS_SPEC = REFERENCES / "gpui-windows.md"
TAURI_SPEC = REFERENCES / "implementation-tauri.md"
MACOS_SPEC = REFERENCES / "implementation-macos.md"

CROSS_STACK_DOCS = (
    "references/implementation-gpui.md",
    "references/gpui-windows.md",
    "references/implementation-tauri.md",
    "references/implementation-macos.md",
)

WHITELISTED_FILES = (
    "scripts/design_doc.py",
    *CROSS_STACK_DOCS,
    "tests/test_design_validate.py",
    "tests/test_typography_cross_stack_contract.py",
)

EXPECTED_GPUI_SECTIONS = (
    "Scope and project root",
    "Probe capabilities",
    "Token layer",
    "Material translation",
    "Component states and motion",
    "Fonts and icons",
    "Layout",
    "Window material",
    "Verify",
    "gpui-kit",
    "Platform status and sources",
)
EXPECTED_WINDOWS_SECTIONS = (
    "Window material and rendering pitfalls",
    "Native title bar, Snap Layouts, and high-DPI layout",
    "Fonts, CJK fallback, icons, and documented Windows system queries",
    "Non-intrusive native window verification protocol",
    "Upstream Windows GPUI limitations and patch boundary",
    "Opt-in HyperGlass external composition and Windows 10 layered fallback",
)
EXPECTED_TAURI_SECTIONS = (
    "Scope and project layout",
    "Transparent WebView window configuration",
    "Rust host backdrop wiring by OS tier",
    "Canonical IPC configuration and state synchronization",
    "In-WebView CSS tokens, Surface Wash, Optical Lens & Liquid Control",
    "Verification (WebView + Native Window)",
    "Evidence ledger and sources",
)
EXPECTED_MACOS_SECTIONS = (
    "Scope and project root",
    "Stratified material wiring (macOS 26+ -> macOS 13–15 -> Solid)",
    "Asymmetric Light / Dark Surface Wash compensation curves",
    "Accessibility, appearance observers, and OLED Pure Black override",
    "Cached `Palette` and WCAG contrast helpers",
    "Liquid Control AppKit views and Reduce Motion",
    "Two-pane `SettingsCardView` layout anatomy",
    "Verification and evidence ledger",
)

LINK_DEFINITION = re.compile(r"^\[([^\]]+)\]:\s*(\S+)\s*$", re.MULTILINE)
DATED_STAMP = re.compile(r"Last verified: (\d{4}-\d{2}-\d{2}) against \[[^\]]+\]\[([^\]]+)\]")
STOCK_RUN = "**run** (stock gpui-pre 0.3.15)"
DEVSWEEP_RUN_PREFIX = re.compile(r"\([A-F](?:[\u2013-][A-F])?, (?:all )?$")


def _unanchored_run_claims(text: str, *, allow_devsweep: bool = True) -> list[str]:
    bad: list[str] = []
    for match in re.finditer(r"\*\*run\*\*", text):
        if text.startswith(STOCK_RUN[len("**run**") :], match.end()):
            continue
        before = text[max(0, match.start() - 12) : match.start()]
        if allow_devsweep and DEVSWEEP_RUN_PREFIX.search(before):
            continue
        bad.append(text[max(0, match.start() - 40) : match.end() + 40])
    return bad


class CrossStackTypographyContractTests(unittest.TestCase):
    def test_all_four_cross_stack_references_link_typography_system_and_local_links_resolve(self) -> None:
        self.assertTrue(TYPOGRAPHY_DOC.is_file())
        for relative in CROSS_STACK_DOCS:
            path = SKILL_ROOT / relative
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=relative):
                self.assertIn("[typography-system.md](typography-system.md)", text)
                local_targets = [t for t in inline_targets(text) if "://" not in t]
                self.assertTrue(local_targets)
                for target in local_targets:
                    resolved = (path.parent / target).resolve()
                    self.assertTrue(
                        resolved.is_relative_to(SKILL_ROOT.resolve()),
                        f"{relative}: link escapes SKILL_ROOT: {target}",
                    )
                    self.assertTrue(resolved.is_file(), f"{relative}: broken link: {target}")

    def test_original_section_headings_reference_links_dated_stamps_and_honest_grading_intact(self) -> None:
        expected_map = (
            (GPUI_SPEC, EXPECTED_GPUI_SECTIONS, True, True),
            (GPUI_WINDOWS_SPEC, EXPECTED_WINDOWS_SECTIONS, True, False),
            (TAURI_SPEC, EXPECTED_TAURI_SECTIONS, False, False),
            (MACOS_SPEC, EXPECTED_MACOS_SECTIONS, False, False),
        )
        for path, expected_headings, allow_stock_run, allow_devsweep in expected_map:
            text = path.read_text(encoding="utf-8")
            with self.subTest(file=path.name):
                headings = re.findall(r"^## (\d+)\. (.+)$", text, re.MULTILINE)
                self.assertEqual([title for _n, title in headings], list(expected_headings))
                self.assertEqual(
                    [int(n) for n, _title in headings],
                    list(range(1, len(expected_headings) + 1)),
                )

                defined = dict(LINK_DEFINITION.findall(text))
                used = set(re.findall(r"\]\[([^\]]+)\]", text))
                self.assertTrue(used)
                self.assertEqual(used, set(defined), f"{path.name}: unused or undefined reference link")
                for label, url in defined.items():
                    self.assertTrue(url.startswith("https://"), f"{path.name}: [{label}] must be https://")

                stamps = DATED_STAMP.findall(text)
                self.assertTrue(stamps, f"{path.name}: missing dated Last verified anchor")
                self.assertEqual(
                    len(stamps),
                    text.count("Last verified: 2"),
                    f"{path.name}: every Last verified line must carry a date and reference link",
                )
                for _date, label in stamps:
                    self.assertIn(label, defined)

                if allow_stock_run:
                    run_scope = (
                        "## 1. " + text.split("## 1. ", 1)[1].split("## 11. ", 1)[0]
                        if path == GPUI_SPEC
                        else text
                    )
                    self.assertEqual(
                        _unanchored_run_claims(run_scope, allow_devsweep=allow_devsweep),
                        [],
                    )
                else:
                    self.assertNotIn("**run**", text, f"{path.name}: must never claim **run**")

                self.assertIn("source", text.lower())
                self.assertIn("未验证", text)

    def test_gpui_and_windows_gpui_lock_directwrite_two_weights_da11_and_runtime_rem(self) -> None:
        gpui_text = GPUI_SPEC.read_text(encoding="utf-8")
        gpui_sec6 = section_body(gpui_text, "## 6. Fonts and icons")
        gpui_sec10 = section_body(gpui_text, "## 10. gpui-kit")

        for token in (
            "[typography-system.md](typography-system.md)",
            "FontWeight::NORMAL",
            "400",
            "FontWeight::SEMIBOLD",
            "600",
            "FontWeight::MEDIUM",
            "500",
            "DA11",
            "<= 500",
            ">= 2.5x",
            "FontFallbacks",
            "FontFeatures",
            "tnum",
            "tabular-nums",
            "set_rem_size",
            "1rem = 16px",
            "未验证",
        ):
            with self.subTest(doc="implementation-gpui.md#sec6", token=token):
                self.assertIn(token, gpui_sec6)

        self.assertRegex(
            gpui_sec6,
            r"(?is)DA11.*NORMAL`?\s*\(?400\)?|NORMAL`?\s*\(?400\)?.*DA11",
        )
        self.assertRegex(
            gpui_sec6,
            r"(?is)SEMIBOLD`?\s*\(?600\)?.*(no stricter|without a stricter|uncapped)",
        )
        self.assertIn("set_rem_size", gpui_sec10)
        self.assertIn("[typography-system.md](typography-system.md)", gpui_sec10)

        win_text = GPUI_WINDOWS_SPEC.read_text(encoding="utf-8")
        win_sec3 = section_body(
            win_text, "## 3. Fonts, CJK fallback, icons, and documented Windows system queries"
        )
        for token in (
            "[typography-system.md](typography-system.md)",
            "DirectWrite",
            "NORMAL",
            "400",
            "SEMIBOLD",
            "600",
            "FontWeight::MEDIUM",
            "500",
            "DA11",
            "<= 500",
            ">= 2.5x",
            "FontFallbacks",
            "FontFeatures",
            "tnum",
            "tabular-nums",
            "set_rem_size",
            "1rem = 16px",
            "未验证",
        ):
            with self.subTest(doc="gpui-windows.md#sec3", token=token):
                self.assertIn(token, win_sec3)

        self.assertRegex(
            win_sec3,
            r"(?is)DA11.*NORMAL`?\s*\(?400\)?|NORMAL`?\s*\(?400\)?.*DA11",
        )
        self.assertRegex(
            win_sec3,
            r"(?is)SEMIBOLD`?\s*\(?600\)?.*(no stricter|without a stricter|uncapped)",
        )

    def test_tauri_and_macos_cover_transparent_webview_and_dynamic_optical_cjk_typography(self) -> None:
        tauri_text = TAURI_SPEC.read_text(encoding="utf-8")
        tauri_sec5 = section_body(
            tauri_text, "## 5. In-WebView CSS tokens, Surface Wash, Optical Lens & Liquid Control"
        )
        for token in (
            "[typography-system.md](typography-system.md)",
            "14px",
            "400",
            "18px",
            "4.5:1",
            "Surface Wash",
            "solid_cleartype",
            "ClearType",
            "tabular-nums",
            "Orphan-Unit Binding",
            "user-select: none",
            "未验证",
        ):
            with self.subTest(doc="implementation-tauri.md#sec5", token=token):
                self.assertIn(token, tauri_sec5)

        macos_text = MACOS_SPEC.read_text(encoding="utf-8")
        macos_sec5 = section_body(macos_text, "## 5. Cached `Palette` and WCAG contrast helpers")
        for token in (
            "[typography-system.md](typography-system.md)",
            "preferredFont(forTextStyle:)",
            "systemFont(ofSize:weight:)",
            "monospacedDigitSystemFont(ofSize:weight:)",
            "SF Pro Text",
            "SF Pro Display",
            "DA11",
            "<= 500",
            "PingFang SC",
            "NSFontDescriptor",
            "Orphan-Unit Binding",
            "source",
            "未验证",
        ):
            with self.subTest(doc="implementation-macos.md#sec5", token=token):
                self.assertIn(token, macos_sec5)

        macos_sec8 = section_body(macos_text, "## 8. Verification and evidence ledger")
        self.assertIn("NSFont", macos_sec8)
        self.assertIn("未验证", macos_sec8)

    def test_whitelisted_files_utf8_lf_and_clean_room_anti_doxxing(self) -> None:
        assert_files_utf8_lf_no_trailing_whitespace(
            self,
            WHITELISTED_FILES,
            check_bare_catalog_path_in_md=True,
        )
        assert_clean_room_and_anti_doxxing(self)


if __name__ == "__main__":
    unittest.main()
