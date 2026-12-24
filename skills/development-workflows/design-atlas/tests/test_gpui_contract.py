#!/usr/bin/env python3
"""Deterministic reachability of the GPUI implementation reference; not a model or visual evaluation."""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES = SKILL_ROOT / "references"
GPUI_SPEC = REFERENCES / "implementation-gpui.md"
GPUI_WINDOWS_SPEC = REFERENCES / "gpui-windows.md"
SLOP_CHECK = SKILL_ROOT / "scripts" / "slop_check.mjs"

_spec = importlib.util.spec_from_file_location(
    "design_catalog_gpui_contract", SKILL_ROOT / "scripts" / "design_catalog.py"
)
dc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dc)

GPUI_MANIFEST = '[package]\nname = "desk"\n\n[dependencies]\ngpui = "0.2"\n'
TAURI_MANIFEST = '[package]\nname = "desk"\n\n[dependencies]\ntauri = "2"\n'

SECTIONS = (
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
PROBED = (
    "backdrop_blur",
    "radial_gradient",
    "inset",
    "add_fonts",
    "with_animation",
    "reduce_motion",
    "Opaque",
    "Transparent",
    "Blurred",
    "MicaBackdrop",
    "MicaAltBackdrop",
    "WindowControlArea",
    "FontFallbacks",
    "resolve_font",
    "get_font_for_id",
    "shadow_none",
    "ScrollHandle::bounds",
)
GPUI_KIT_PROBED = (
    "=0.3.0",
    "gpui_platform",
    "gpui-pre",
    "gpui-fast",
    "0.1.24",
    "gpui-pre-macros",
    "Theme::update",
    "apply_semantic_tokens",
    "Theme::sync_base",
    "SemanticThemeTokens",
    "Root",
    "LayoutDirection",
    "set_locale",
    "open_window",
    "gpui_kit::driver",
    "multiple",
    "selected_rows",
    "selected_indices",
    "on_reorder",
    "DockPlacement",
    "accessibility_id",
    "ime_marked_range",
    "unmark_text",
    "wrap_for_frame",
)
LINK_DEFINITION = re.compile(r"^\[([^\]]+)\]:\s*(\S+)\s*$", re.MULTILINE)
WINDOWS_SECTIONS = (
    "Window material and rendering pitfalls",
    "Native title bar, Snap Layouts, and high-DPI layout",
    "Fonts, CJK fallback, icons, and documented Windows system queries",
    "Non-intrusive native window verification protocol",
    "Upstream Windows GPUI limitations and patch boundary",
    "Opt-in HyperGlass external composition and Windows 10 layered fallback",
)
WINDOWS_DOCUMENTED_SYMBOLS = (
    "SPI_GETCLIENTAREAANIMATION",
    "UISettings",
    "UIColorType::Foreground",
    "AdvancedEffectsEnabled",
    "SPI_GETHIGHCONTRAST",
    "HIGHCONTRASTW",
    "RtlGetVersion",
    "DWMWA_SYSTEMBACKDROP_TYPE",
    "DWMWA_USE_IMMERSIVE_DARK_MODE",
    "HWND_BOTTOM",
    "SWP_NOACTIVATE",
    "Windows.Graphics.Capture",
    "PrintWindow",
    "UIAutomationClient",
)
# Clean-room blacklist. It is assembled from fragments so the forbidden strings never
# appear literally anywhere under the skill directory, this file included.
_FORBIDDEN_SOURCE_NAME = "".join(("Ar", "gus"))
FORBIDDEN_SOURCE_PATHS = (f"ref/{_FORBIDDEN_SOURCE_NAME}", f"ref/repo/{_FORBIDDEN_SOURCE_NAME}")
PRIVATE_VENDOR_PATCH_APIS = tuple(
    "_".join(parts)
    for parts in (
        ("set", "content", "zoom"),
        ("paint", "composition", "overlay"),
        ("hover", "fills", "in", "place"),
        ("request", "isolated", "animation", "frame"),
        ("report", "a11y", "text"),
    )
)
LOCAL_USER_PATH = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]|/home/[a-z]|/Users/[A-Za-z]")
STOCK_RUN = "**run** (stock gpui-pre 0.3.15)"
DEVSWEEP_RUN_PREFIX = re.compile(r"\([A-F](?:[\u2013-][A-F])?, (?:all )?$")
UNTESTED_OS_SWITCHES = (
    "a live OS light/dark switch under a pinned app theme",
    "system transparency effects off",
    "Windows high contrast on",
    "Bloom wallpapers",
    "Windows 10 or 11 21H2 release fallback",
    "en-US native screenshots",
    "150% display scaling",
    "the Snap Layouts flyout itself",
    "animation effects on",
)


def inline_targets(text: str) -> list[str]:
    return re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text)


def spec_text() -> str:
    return GPUI_SPEC.read_text(encoding="utf-8")


def windows_spec_text() -> str:
    return GPUI_WINDOWS_SPEC.read_text(encoding="utf-8")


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
    """Return the context of every **run** that names neither the stock anchor nor a devsweep#5 row."""
    bad = []
    for match in re.finditer(r"\*\*run\*\*", text):
        if text.startswith(STOCK_RUN[len("**run**") :], match.end()):
            continue
        before = text[max(0, match.start() - 12) : match.start()]
        if allow_devsweep and DEVSWEEP_RUN_PREFIX.search(before):
            continue
        bad.append(text[max(0, match.start() - 40) : match.end() + 40])
    return bad


def skill_version(skill_md: str) -> tuple[int, ...]:
    match = re.search(r"(?m)^version:\s*(\d+)\.(\d+)\.(\d+)$", skill_md)
    if match is None:
        raise AssertionError("SKILL.md frontmatter version missing")
    return tuple(int(part) for part in match.groups())


def signals(manifest: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "Cargo.toml").write_text(manifest, encoding="utf-8")
        return dc.collect_signals(Path(tmp))


class GpuiReferenceTests(unittest.TestCase):
    def _assert_reachable_from(self, spec_path: Path, relatives: tuple[str, ...]) -> None:
        rel_pattern = re.escape(spec_path.relative_to(SKILL_ROOT).as_posix())
        for relative in relatives:
            with self.subTest(relative=relative):
                path = SKILL_ROOT / relative
                text = path.read_text(encoding="utf-8")
                targets = inline_targets(text)
                targets += re.findall(rf"`({rel_pattern})`", text)
                resolved = {(path.parent / target).resolve() for target in targets}
                self.assertIn(spec_path.resolve(), resolved)

    def _assert_local_links_resolve_inside_skill(self, spec_path: Path, empty_msg: str) -> None:
        local_targets = [
            target for target in inline_targets(spec_path.read_text(encoding="utf-8")) if "://" not in target
        ]
        self.assertTrue(local_targets, empty_msg)
        for target in local_targets:
            with self.subTest(target=target):
                resolved = (spec_path.parent / target).resolve()
                self.assertTrue(resolved.is_relative_to(SKILL_ROOT.resolve()))
                self.assertTrue(resolved.is_file(), target)

    def _assert_reference_links_valid(self, text: str) -> dict[str, str]:
        defined = dict(LINK_DEFINITION.findall(text))
        used = set(re.findall(r"\]\[([^\]]+)\]", text))
        self.assertTrue(used)
        self.assertEqual(used, set(defined))
        for label, url in defined.items():
            with self.subTest(label=label):
                self.assertTrue(url.startswith("https://"), url)
        return defined

    def _assert_dated_sources_valid(
        self, text: str, defined: dict[str, str] | None = None
    ) -> list[tuple[str, str]]:
        if defined is None:
            defined = dict(LINK_DEFINITION.findall(text))
        stamps = re.findall(r"Last verified: (\d{4}-\d{2}-\d{2}) against \[[^\]]+\]\[([^\]]+)\]", text)
        self.assertTrue(stamps, "at least one `Last verified: <date> against <URL>` line")
        self.assertEqual(len(stamps), text.count("Last verified: 2"), "every stamp has a date and a source")
        for _date, label in stamps:
            self.assertIn(label, defined)
        return stamps

    def test_spec_is_reachable_from_skill_and_implementation(self) -> None:
        self._assert_reachable_from(
            GPUI_SPEC, ("SKILL.md", "references/implementation.md", "references/review-prompt.md")
        )

    def test_spec_local_links_resolve_inside_the_skill(self) -> None:
        self._assert_local_links_resolve_inside_skill(
            GPUI_SPEC, "the GPUI reference must link the files it replaces"
        )

    def test_every_reference_style_link_is_defined_and_used(self) -> None:
        self._assert_reference_links_valid(spec_text())

    def test_external_facts_carry_a_dated_source(self) -> None:
        self._assert_dated_sources_valid(spec_text())

    def test_spec_has_the_eleven_sections_in_order(self) -> None:
        headings = re.findall(r"^## (\d+)\. (.+)$", spec_text(), re.MULTILINE)
        self.assertEqual([title for _number, title in headings], list(SECTIONS))
        self.assertEqual([int(number) for number, _title in headings], list(range(1, 12)))

    def test_opening_defines_three_tier_evidence_policy(self) -> None:
        opening = spec_text().split("## 1. ", 1)[0]
        for token in (
            "**run**",
            "**source**",
            "**未验证**",
            "322cd509",
            "v0.12.0",
            "Microsoft Learn",
            "gpui-pre",
            "zed-industries/gpui",
            "v0.3.0",
            "531fd5df",
            "v1.1.0",
            "gpui v0.3.0",
            "gpui-kit v1.1.0",
        ):
            with self.subTest(token=token):
                self.assertIn(token, opening)

    def test_scope_tokens_and_verify_cover_workspace_union_and_dual_palette_models(self) -> None:
        text = spec_text()
        scope = section_body(text, "## 1. Scope and project root", "## 2. ")
        for token in ("[workspace] members", "exclude", "cargo metadata", "style:airy-glass", "style:ink-paper"):
            with self.subTest(section="scope", token=token):
                self.assertIn(token, scope)

        tokens = section_body(text, "## 3. Token layer", "## 4. ")
        for token in (
            "palette --format json",
            "airy-glass",
            "semantic-ink",
            "style:ink-paper",
            "canvas",
            "surface",
            "surface-raised",
            "dark.colors",
            "DESIGN.md",
        ):
            with self.subTest(section="tokens", token=token):
                self.assertIn(token, tokens)

        verify = section_body(text, "## 9. Verify", "## 10. ")
        for token in (
            "assets/reference/<slug>/index.html",
            "style:airy-glass",
            "style:ink-paper",
            "airy-glass",
            "semantic-ink",
            "dark.contrast",
            "DESIGN.md",
        ):
            with self.subTest(section="verify", token=token):
                self.assertIn(token, verify)

    def test_probe_table_names_the_required_symbols(self) -> None:
        probe = section_body(spec_text(), "## 2. Probe capabilities", "## 3. ")
        self.assertIn("gpui_platform_windows", probe)
        self.assertIn("gpui_renderer_d3d11", probe)
        upstream_table = subsection_body(probe, "Upstream GPUI (`v0.3.0` / `531fd5df`)")
        kit_table = subsection_body(probe, "gpui-kit (`v1.1.0`)")
        self.assertIn("At `v0.3.0`", upstream_table)
        self.assertIn("At `v1.1.0`", kit_table)
        for symbol in PROBED:
            with self.subTest(table="upstream", symbol=symbol):
                self.assertIn(symbol, upstream_table)
        for leaked in ("Theme::update", "apply_semantic_tokens", "LayoutDirection"):
            with self.subTest(table="upstream-no-leak", symbol=leaked):
                self.assertNotIn(leaked, upstream_table)
        for symbol in GPUI_KIT_PROBED:
            with self.subTest(table="gpui-kit", symbol=symbol):
                self.assertIn(symbol, kit_table)
        self.assertIn("Last verified: 2026-12-24 against ", kit_table)
        self.assertIn("14 locales", kit_table)
        self.assertIn("`ko`", kit_table)
        self.assertNotIn("0.1.23", kit_table)

    def test_every_material_row_cites_the_spike_or_is_marked_unverified(self) -> None:
        section = section_body(spec_text(), "## 4. Material translation", "## 5. ")
        airy = subsection_body(section, "style:airy-glass")
        table = airy.split("Last verified:", 1)[0]
        rows = parse_markdown_table(table)
        self.assertGreaterEqual(len(rows), 10)
        for row in rows:
            with self.subTest(item=row[0]):
                self.assertEqual(len(row), 4, row)
                cites_spike = re.match(r"[A-F]\b", row[2]) is not None
                self.assertTrue(cites_spike or "未验证" in row[3], row)
                self.assertTrue(row[3].lower().startswith(("run", "shadow")) or "未验证" in row[3], row)

    def test_rows_the_spike_did_not_measure_are_marked_unverified(self) -> None:
        section = section_body(spec_text(), "## 4. Material translation", "## 5. ")
        airy = subsection_body(section, "style:airy-glass")
        for item in ("Radius", "Focus ring", "Overlay, with blur"):
            rows = [line for line in airy.splitlines() if line.startswith(f"| {item} |")]
            with self.subTest(item=item):
                self.assertEqual(len(rows), 1)
                status = rows[0].rstrip().rstrip("|").rsplit("|", 1)[1].strip()
                self.assertTrue(status.startswith("未验证"), rows[0])

    def test_general_material_subsection_has_no_run_claims(self) -> None:
        section = section_body(spec_text(), "## 4. Material translation", "## 5. ")
        airy_pos = section.index("### style:airy-glass")
        gen_heading = "### General GPUI surfaces (opaque and semantic-ink)"
        self.assertIn(gen_heading, section)
        self.assertGreater(section.index(gen_heading), airy_pos)
        general = subsection_body(section, "General GPUI surfaces (opaque and semantic-ink)")
        for token in ("style:ink-paper", "semantic-ink", "canvas", "surface", "surface-raised"):
            with self.subTest(token=token):
                self.assertIn(token, general)
        rows = parse_markdown_table(general)
        self.assertGreaterEqual(len(rows), 4)
        for row in rows:
            status = row[-1]
            with self.subTest(item=row[0]):
                self.assertTrue("source" in status.lower() or "未验证" in status, row)
                self.assertIsNone(re.search(r"\brun\b", status, re.IGNORECASE), row)
        self.assertNotIn("**run**", general)

    def test_runtime_pitfalls_keep_the_original_six_unrun_and_scope_new_runs(self) -> None:
        text = spec_text()
        self.assertIn("### Runtime pitfalls", text)
        section7 = section_body(text, "## 7. Layout", "## 8. ")
        pitfalls = subsection_body(section7, "Runtime pitfalls")
        rows = parse_markdown_table(pitfalls)
        self.assertGreaterEqual(len(rows), 16)
        for marker in (
            ".hover()",
            "img()",
            "overflow_y_scroll",
            "ScrollHandle::bounds",
            "WindowKind::PopUp",
            "use super::*",
            "gpui::test",
            ".cached(",
            "open_window",
            "Task",
            "'static",
            "detach_and_log_err",
            "Colorize::mix",
            "Hsla::mix",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, pitfalls)
        for row in rows[:6]:
            status = row[-1]
            with self.subTest(original_pitfall=row[0]):
                self.assertTrue("source" in status.lower() or "未验证" in status, row)
                self.assertIsNone(re.search(r"\brun\b", status, re.IGNORECASE), row)
        for row in rows[6:14]:
            status = row[-1]
            with self.subTest(stock_pitfall=row[0]):
                self.assertIn(STOCK_RUN, status, row)
        for row in rows[14:]:
            status = row[-1]
            with self.subTest(v100_pitfall=row[0]):
                self.assertIn("source", status.lower(), row)
                self.assertIn("未验证", status, row)
                self.assertIsNone(re.search(r"\brun\b", status, re.IGNORECASE), row)
        for marker in (
            "window_control_hitboxes",
            "reuse_paint",
            "reuse_prepaint",
            "Location::caller()",
            ".dropdown_menu(",
            "Tooltip::new(",
            "shadow_md()",
            ".restrict_scroll_to_axis()",
            "sheet-solid",
        ):
            with self.subTest(stock_marker=marker):
                self.assertIn(marker, pitfalls)
        popup_rows = [row for row in rows if "PopUp" in " ".join(row)]
        self.assertEqual(len(popup_rows), 1)
        self.assertIn("未验证", popup_rows[0][-1])
        self.assertIn("gpui-pre", " ".join(popup_rows[0]))
        self.assertEqual(unanchored_run_claims(pitfalls, allow_devsweep=False), [])

    def test_gpui_kit_section_uses_verified_v110_symbols_and_scoped_run_claims(self) -> None:
        kit = section_body(spec_text(), "## 10. gpui-kit", "## 11. ")
        for token in (
            "v1.1.0",
            "=0.3.0",
            "0.1.24",
            "Theme::update",
            "apply_semantic_tokens",
            "Theme::sync_base",
            "SemanticThemeTokens",
            "Root",
            "FontFallbacks",
            "tnum",
            "line_height",
            "gpui_base::LayoutDirection",
            "set_locale",
            "14 locales",
            "ar",
            "da",
            "en",
            "es",
            "fr",
            "it",
            "ja",
            "ko",
            "pt-BR",
            "ru",
            "uk",
            "zh-CN",
            "zh-HK",
            "zh-TW",
            "TableState",
            "ListState",
            "TreeState",
            "multiple",
            "TabBar",
            "on_reorder",
            "DockPlacement::Bottom",
            "accessibility_id",
            "UIAutomationClient",
            "ime_marked_range",
            "unmark_text",
            "wrap_for_frame",
            "IconName",
            "#[non_exhaustive]",
            "gpui-kit-assets",
            "bundled",
            "gpui-kit#3598",
            "closed as not planned",
            "2026-11-27",
            "gpui_kit::driver",
            "GPUI_KIT_DRIVER",
            "debug_assertions",
            "Metal",
            "WGPU",
            "RootPlugin",
            "PopupMenu",
            "Button::tooltip",
            "source",
            "未验证",
        ):
            with self.subTest(token=token):
                self.assertIn(token, kit)
        self.assertNotIn("0.1.23", kit)
        self.assertEqual(unanchored_run_claims(kit, allow_devsweep=False), [])
        self.assertIsNone(re.search(r"\|\s*run\s*\|", kit, re.IGNORECASE))
        self.assertIn("Last verified: 2026-12-24 against ", kit)

    def test_clean_room_and_platform_status_invariants(self) -> None:
        text = spec_text()
        for forbidden in FORBIDDEN_SOURCE_PATHS:
            self.assertNotIn(forbidden, text)
        self.assertIn("No text in this file comes from the `longbridge/gpui-kit` skills.", text)
        self.assertIn("LICENSE-DOCS.md", text)
        self.assertIn("CC BY 4.0", text)
        self.assertIn("website/", text)
        defined = dict(LINK_DEFINITION.findall(text))
        gpui_links = [url for url in defined.values() if "zed-industries/gpui/blob/v0.3.0/" in url]
        self.assertGreaterEqual(len(gpui_links), 18)
        self.assertTrue(any("gpui_platform_windows" in url for url in gpui_links))
        self.assertTrue(any("gpui_renderer_d3d11" in url for url in gpui_links))
        kit_links = [url for url in defined.values() if "longbridge/gpui-kit/blob/v1.1.0/" in url]
        self.assertGreaterEqual(len(kit_links), 20)
        for url in defined.values():
            with self.subTest(url=url):
                self.assertNotIn("zed-industries/zed/blob/322cd509", url)
                self.assertNotIn("longbridge/gpui-kit/blob/v0.12.0/", url)
                self.assertNotIn("longbridge/gpui-kit/blob/v1.0.0/", url)
                self.assertNotIn("/skills/", url)
        platform = section_body(text, "## 11. Platform status and sources")
        for os_name in ("macOS", "Linux"):
            rows = [line for line in platform.splitlines() if line.startswith(f"| {os_name} |")]
            self.assertEqual(len(rows), 1)
            self.assertIn("未验证", rows[0])

    def test_signals_note_names_an_existing_file(self) -> None:
        notes = signals(GPUI_MANIFEST)["notes"]
        hints = [note for note in notes if dc.GPUI_SPEC in note]
        self.assertEqual(len(hints), 1, notes)
        self.assertEqual((SKILL_ROOT / dc.GPUI_SPEC).resolve(), GPUI_SPEC.resolve())
        self.assertTrue((SKILL_ROOT / dc.GPUI_SPEC).is_file())

    def test_a_project_without_gpui_gets_no_gpui_note(self) -> None:
        data = signals(TAURI_MANIFEST)
        self.assertEqual(data["frameworks"], ["tauri"])
        self.assertNotIn("gpui", data["frameworks"])
        self.assertFalse([note for note in data["notes"] if "implementation-gpui" in note], data["notes"])
        self.assertTrue([note for note in data["notes"] if dc.TAURI_SPEC in note], data["notes"])

    def test_windows_spec_exists_and_is_reachable_from_skill_gpui_and_review_only(self) -> None:
        self.assertTrue(GPUI_WINDOWS_SPEC.is_file(), "references/gpui-windows.md must exist")
        self._assert_reachable_from(
            GPUI_WINDOWS_SPEC,
            ("SKILL.md", "references/implementation-gpui.md", "references/review-prompt.md"),
        )

        web_impl = (REFERENCES / "implementation.md").read_text(encoding="utf-8")
        self.assertNotIn("gpui-windows.md", web_impl)

    def test_windows_spec_local_links_resolve_inside_the_skill(self) -> None:
        self._assert_local_links_resolve_inside_skill(
            GPUI_WINDOWS_SPEC, "gpui-windows.md must link back to the main GPUI reference"
        )

    def test_windows_spec_has_the_five_sections_in_order(self) -> None:
        headings = re.findall(r"^## (\d+)\. (.+)$", windows_spec_text(), re.MULTILINE)
        self.assertEqual([title for _number, title in headings], list(WINDOWS_SECTIONS))
        self.assertEqual([int(number) for number, _title in headings], list(range(1, 7)))

    def test_windows_spec_external_links_and_dated_sources_are_valid(self) -> None:
        text = windows_spec_text()
        defined = self._assert_reference_links_valid(text)
        for label, url in defined.items():
            with self.subTest(label=label):
                self.assertNotIn("/skills/", url)
                self.assertNotIn("zed-industries/zed/blob/322cd509", url)
        gpui_links = [url for url in defined.values() if "zed-industries/gpui/blob/v0.3.0/" in url]
        self.assertGreaterEqual(len(gpui_links), 13)
        self.assertTrue(any("gpui_platform_windows" in url for url in gpui_links))
        self.assertTrue(any("gpui_renderer_d3d11" in url for url in gpui_links))
        self.assertTrue(
            any(url.startswith("https://learn.microsoft.com/") for url in defined.values()),
            "gpui-windows.md must cite Microsoft Learn official docs",
        )
        self._assert_dated_sources_valid(text, defined)

    def test_windows_spec_covers_documented_queries_and_never_cites_learn_for_registry_keys(self) -> None:
        text = windows_spec_text()
        for symbol in WINDOWS_DOCUMENTED_SYMBOLS:
            with self.subTest(symbol=symbol):
                self.assertIn(symbol, text)

        sec3 = section_body(text, "## 3. Fonts, CJK fallback, icons, and documented Windows system queries", "## 4. ")
        for key in ("AppsUseLightTheme", "EnableTransparency"):
            for line in sec3.splitlines():
                if key in line:
                    self.assertIn("未验证", line, f"registry fallback {key} must be marked 未验证: {line}")
                    self.assertNotIn("][ms-", line, f"registry fallback {key} must not cite Microsoft Learn: {line}")

        sec5 = section_body(text, "## 5. Upstream Windows GPUI limitations and patch boundary")
        rows = parse_markdown_table(sec5)
        self.assertGreaterEqual(len(rows), 7, "section 5 must cover all 7 upstream Windows limitations")
        for marker in (
            "VSync",
            "WM_SIZE",
            "gasp",
            "WM_IME_ENDCOMPOSITION",
            "AccessKit",
            "ValidateRect",
            "Mica",
        ):
            with self.subTest(limitation=marker):
                self.assertIn(marker, sec5)

    def test_clean_room_and_no_private_patch_apis_in_gpui_references(self) -> None:
        """Mechanical clean-room/anti-doxxing scan; upstream zero-copy originality is source-review evidence, not replaced by regex tests."""
        main_text = spec_text()
        win_text = windows_spec_text()
        for doc_path in (GPUI_SPEC, GPUI_WINDOWS_SPEC, Path(__file__).resolve()):
            raw = doc_path.read_bytes()
            self.assertNotIn(b"\r", raw.replace(b"\r\n", b"\n"), f"{doc_path.name}: bare CR byte")
            decoded = raw.decode("utf-8").replace("\r\n", "\n")
            self.assertTrue(decoded.endswith("\n"), f"{doc_path.name}: missing trailing newline")
            self.assertFalse(decoded.endswith("\n\n"), f"{doc_path.name}: extra trailing blank line")
            for lineno, line in enumerate(decoded.splitlines(), start=1):
                self.assertEqual(line, line.rstrip(" \t"), f"{doc_path.name}:{lineno} trailing whitespace")
        for doc_name, text in (("implementation-gpui.md", main_text), ("gpui-windows.md", win_text)):
            for forbidden in FORBIDDEN_SOURCE_PATHS:
                self.assertNotIn(forbidden, text, doc_name)
            for api in PRIVATE_VENDOR_PATCH_APIS:
                with self.subTest(doc=doc_name, api=api):
                    self.assertNotIn(api, text)

        self.assertIn("AGPL-3.0", win_text)
        self.assertIn("longbridge/gpui-kit", win_text)
        self.assertIn("NOASSERTION", win_text)
        self.assertIn("gpui-pre", win_text)
        self.assertIn("未验证", win_text)
        # gpui-windows.md may claim a run only on the stock anchor; devsweep#5 rows stay in the main reference.
        self.assertEqual(unanchored_run_claims(win_text, allow_devsweep=False), [])
        self.assertGreater(win_text.count(STOCK_RUN), 0)
        self.assertIsNone(re.search(r"\|\s*run\s*\|", win_text, re.IGNORECASE))

    def test_slop_check_exits_2_on_rust_only_directory(self) -> None:
        node = shutil.which("node")
        self.assertIsNotNone(node, "node must be available to run slop_check.mjs")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Cargo.toml").write_text(GPUI_MANIFEST, encoding="utf-8")
            (root / "src").mkdir()
            (root / "src" / "main.rs").write_text("fn main() {}\n", encoding="utf-8")
            proc = subprocess.run(
                [node, str(SLOP_CHECK), str(root)],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                check=False,
            )
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertEqual(proc.stdout, "")
            self.assertIn("no scannable files", proc.stderr)


class DesignAtlasRelease0100ContractTests(unittest.TestCase):
    def test_skill_md_at_least_0100_preserving_length_and_090_keywords(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(skill_version(skill_md), (0, 10, 0))
        m = re.search(r'^description:\s*"([^"]+)"', skill_md, re.MULTILINE)
        self.assertIsNotNone(m, "SKILL.md frontmatter description missing")
        assert m is not None
        desc = m.group(1)
        self.assertLessEqual(len(desc), 1024, f"SKILL.md description is {len(desc)} chars (> 1024)")
        for token in ("206", "71 styles", "纸墨", "Flexoki", "GPUI"):
            with self.subTest(token=token):
                self.assertIn(token, desc)

        refs_match = re.search(r"^## References\n(?P<body>.*?)(?=^## |\Z)", skill_md, re.M | re.S)
        self.assertIsNotNone(refs_match, "SKILL.md is missing a References section")
        assert refs_match is not None
        refs_body = refs_match.group("body")
        self.assertIn("`references/implementation-gpui.md`", refs_body)
        self.assertIn("`references/gpui-windows.md`", refs_body)

    def test_agents_interface_yaml_keeps_three_keys_and_0100_gpui_routing(self) -> None:
        raw = (SKILL_ROOT / "agents" / "interface.yaml").read_text(encoding="utf-8")
        keys: list[str] = []
        for line in raw.splitlines():
            if line.startswith("  ") and not line.startswith("    ") and ":" in line:
                keys.append(line.strip().split(":", 1)[0])
        self.assertEqual(keys, ["display_name", "short_description", "default_prompt"])
        self.assertNotIn("203", raw)
        self.assertNotIn("204", raw)
        for token in (
            "206",
            "style:ink-paper",
            "Flexoki",
            "references/implementation-gpui.md",
            "references/gpui-windows.md",
            "semantic-ink",
            "gpui-kit",
        ):
            with self.subTest(token=token):
                self.assertIn(token, raw)

    def test_readme_covers_0100_gpui_capabilities_and_honest_limits(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        for token in (
            "references/implementation-gpui.md",
            "references/gpui-windows.md",
            "style:ink-paper",
            "semantic-ink",
            "gpui-kit",
            "v0.12.0",
            "workspace",
            "[patch.*]",
            "cargo metadata",
            "devsweep#5",
            "macOS",
            "Linux",
            "未验证",
            "slop_check.mjs",
            "退出码 2",
            "no scannable files",
        ):
            with self.subTest(token=token):
                self.assertIn(token, readme)
        for forbidden in FORBIDDEN_SOURCE_PATHS:
            self.assertNotIn(forbidden, readme)
        for api in PRIVATE_VENDOR_PATCH_APIS:
            with self.subTest(private_api=api):
                self.assertNotIn(api, readme)

    def test_evals_json_preserves_1_to_57_and_adds_four_gpui_0100_cases(self) -> None:
        manifest = json.loads((SKILL_ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")

        for existing_id in range(1, 58):
            self.assertIn(existing_id, by_id)
        # Spot-check preserved GPUI (35-36), Tauri negative (37), and ink-paper (55-57) IDs.
        self.assertIn("Tauri", by_id[37]["prompt"])
        self.assertIn("implementation-gpui.md", json.dumps(by_id[37], ensure_ascii=False))
        self.assertIn("style:ink-paper", json.dumps(by_id[55], ensure_ascii=False))

        for new_id in (58, 59, 60, 61):
            with self.subTest(eval_id=new_id):
                self.assertIn(new_id, by_id)
                case = by_id[new_id]
                self.assertTrue(case["prompt"].strip())
                self.assertTrue(case["expected_output"].strip())
                self.assertIsInstance(case["files"], list)
                self.assertGreaterEqual(len(case["assertions"]), 4)

        case_58 = json.dumps(by_id[58], ensure_ascii=False)
        for token in ("style:ink-paper", "semantic-ink", "palette --format json", "airy-glass", "slop_check.mjs"):
            with self.subTest(eval_id=58, token=token):
                self.assertIn(token, case_58)

        case_59 = json.dumps(by_id[59], ensure_ascii=False)
        for token in ("gpui-kit", "cargo metadata", "FontFallbacks", "tnum", "line_height", "longbridge/gpui-kit"):
            with self.subTest(eval_id=59, token=token):
                self.assertIn(token, case_59)

        case_60 = json.dumps(by_id[60], ensure_ascii=False)
        for token in (
            "references/gpui-windows.md",
            "RtlGetVersion",
            "22621",
            "Opaque",
            "DWMWA_USE_IMMERSIVE_DARK_MODE",
            "FontFallbacks",
            "HWND_BOTTOM",
            "SWP_NOACTIVATE",
            "UIAutomationClient",
            "未验证",
        ):
            with self.subTest(eval_id=60, token=token):
                self.assertIn(token, case_60)

        case_61 = json.dumps(by_id[61], ensure_ascii=False)
        for token in ("signals", "--root", "[patch", "cargo metadata", "vendor"):
            with self.subTest(eval_id=61, token=token):
                self.assertIn(token, case_61)


class DesignAtlasRelease0110ContractTests(unittest.TestCase):
    """0.11.0: stock gpui-pre 0.3.15 Mica/Fluent evidence, scoped runs, and corrected Windows advice."""

    def test_skill_md_is_0110_with_locked_description_words(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(skill_version(skill_md), (0, 11, 0))
        m = re.search(r'^description:\s*"([^"]+)"', skill_md, re.MULTILINE)
        assert m is not None
        desc = m.group(1)
        self.assertLessEqual(len(desc), 1024)
        self.assertNotRegex(desc, r"[<>]")
        for token in ("206", "71 styles", "纸墨", "Flexoki", "GPUI", "轻盈毛玻璃"):
            with self.subTest(token=token):
                self.assertIn(token, desc)
        workflow = section_body(skill_md, "## Workflow", "## ")
        for token in ("system backdrop", "style:airy-glass", "dual-track", "Rust gates"):
            with self.subTest(workflow_token=token):
                self.assertIn(token, workflow)

    def test_every_run_claim_names_its_anchor(self) -> None:
        text = spec_text()
        opening = text.split("## 1. ", 1)[0]
        for token in ("`devsweep#5`", "`stock gpui-pre 0.3.15`", "=0.3.15", "Windows 11 Build 26300", "2026-12-06", "release build"):
            with self.subTest(opening_token=token):
                self.assertIn(token, opening)
        self.assertIn("未验证 on upstream `322cd509` until it is reproduced there", opening)
        body = "## 1. " + text.split("## 1. ", 1)[1].split("## 11. ", 1)[0]
        self.assertEqual(unanchored_run_claims(body), [])
        self.assertEqual(unanchored_run_claims(windows_spec_text(), allow_devsweep=False), [])

    def test_system_backdrop_subsection_and_decision_gate(self) -> None:
        section = section_body(spec_text(), "## 4. Material translation", "## 5. ")
        headings = re.findall(r"(?m)^### (.+)$", section)
        self.assertEqual(
            headings,
            [
                "Desktop glass decision gate",
                "System-backdrop Fluent/Mica surfaces (Windows 11 Mica / OS-native glass)",
                "Opt-in HyperGlass (external DirectComposition, Optical Lens & Liquid Control)",
                "style:airy-glass",
                "General GPUI surfaces (opaque and semantic-ink)",
            ],
        )
        gate = subsection_body(section, "Desktop glass decision gate")
        self.assertEqual(len(parse_markdown_table(gate)), 4)
        for token in ("System backdrop (default)", "Synthesized glass", "1.62:1", "1.80:1", "control-edge", "22621"):
            with self.subTest(gate_token=token):
                self.assertIn(token, gate)
        backdrop = subsection_body(section, "System-backdrop Fluent/Mica surfaces (Windows 11 Mica / OS-native glass)")
        rows = parse_markdown_table(backdrop.split("Last verified:", 1)[0])
        self.assertGreaterEqual(len(rows), 7)
        for row in rows:
            with self.subTest(row=row[0]):
                self.assertTrue(row[-1] == STOCK_RUN or row[-1] == "未验证", row)
        platform_rows = [row for row in rows if row[0] == "macOS and Linux"]
        self.assertEqual(len(platform_rows), 1)
        self.assertEqual(platform_rows[0][-1], "未验证")
        for token in ("RootPlugin", "transparent_black()", "ControlStrongStroke", "0.4458", "0.5442", "sheet-solid", "theme.shadow = false"):
            with self.subTest(backdrop_token=token):
                self.assertIn(token, backdrop)

    def test_fonts_use_two_weights_and_probe_family_resolution(self) -> None:
        fonts = section_body(spec_text(), "## 6. Fonts and icons", "## 7. ")
        for token in ("resolve_font", "get_font_for_id", "FontWeight::NORMAL", "FontWeight::SEMIBOLD", "never `FontWeight::MEDIUM`", ">= 1.25"):
            with self.subTest(token=token):
                self.assertIn(token, fonts)
        win_fonts = section_body(
            windows_spec_text(), "## 3. Fonts, CJK fallback, icons, and documented Windows system queries", "## 4. "
        )
        self.assertIn("never `FontWeight::MEDIUM` (500)", win_fonts)
        patched = [line for line in win_fonts.splitlines() if "preferred `500`" in line]
        self.assertEqual(len(patched), 1)
        self.assertIn("未验证", patched[0])
        self.assertIn("patched", patched[0])

    def test_window_material_and_verify_keep_exit_2_and_add_rust_gates(self) -> None:
        text = spec_text()
        material = section_body(text, "## 8. Window material", "## 9. ")
        for token in ("System-backdrop track", "Synthesized `style:airy-glass` track", "reads back `2`", "`opaque()` token set"):
            with self.subTest(material_token=token):
                self.assertIn(token, material)
        mac_linux = [line for line in material.splitlines() if line.startswith("- macOS and Linux")]
        self.assertEqual(len(mac_linux), 1)
        self.assertIn("未验证", mac_linux[0])
        verify = section_body(text, "## 9. Verify", "## 10. ")
        self.assertIn("On a Rust-only directory it exits 2 and prints `no scannable files`", verify)
        self.assertIn("Exit 2 is not a pass.", verify)
        for token in (
            "tests/style_guard.rs",
            "FontWeight::MEDIUM",
            ".dropdown_menu(",
            "Tooltip::new(",
            "Tokens::light().opaque()",
            "Tokens::dark().opaque()",
            "`<= 1` frame",
            "dual-track",
            "gpui_kit::driver",
            "--features driver",
            "debug_assertions",
            "GPUI_KIT_DRIVER",
            "Metal",
            "WGPU",
            "no offscreen",
            "Track A",
            "Track B",
        ):
            with self.subTest(verify_token=token):
                self.assertIn(token, verify)

    def test_gpui_kit_root_plugin_and_platform_boundaries(self) -> None:
        text = spec_text()
        kit = section_body(text, "## 10. gpui-kit", "## 11. ")
        for token in ("RootPlugin", "gpui_component::init(cx)", "line_height", "1.4", "theme.shadow = false", "PopupMenu", "Button::tooltip"):
            with self.subTest(kit_token=token):
                self.assertIn(token, kit)
        platform = section_body(text, "## 11. Platform status and sources")
        windows_row = [line for line in platform.splitlines() if line.startswith("| Windows |")]
        self.assertEqual(len(windows_row), 1)
        for token in ("`devsweep#5`", "`stock gpui-pre 0.3.15`", "CreateSwapChainForComposition", "release build"):
            with self.subTest(windows_token=token):
                self.assertIn(token, windows_row[0])
        os_line = [line for line in platform.splitlines() if line.startswith("Not run because the host's OS settings")]
        self.assertEqual(len(os_line), 1)
        self.assertIn("all 未验证", os_line[0])
        for item in UNTESTED_OS_SWITCHES:
            with self.subTest(untested=item):
                self.assertIn(item, os_line[0])
        self.assertEqual(os_line[0].count(";"), len(UNTESTED_OS_SWITCHES) - 1)
        self.assertIn("any reproduction of the `stock gpui-pre 0.3.15` rows on upstream `322cd509`", platform)
        for token in ("gpui v0.3.0", "gpui-kit v1.1.0", "devsweep#5", "stock gpui-pre 0.3.15"):
            with self.subTest(platform_token=token):
                self.assertIn(token, platform)
        self.assertRegex(
            platform,
            r"devsweep#5.*stock gpui-pre 0\.3\.15.*未验证.*gpui v0\.3\.0.*gpui-kit v1\.1\.0",
        )

    def test_windows_spec_tracks_gpui_kit_v110_a11y_ime_and_license_docs_boundary(self) -> None:
        text = windows_spec_text()
        opening = text.split("## 1. ", 1)[0]
        for token in (
            "longbridge/gpui-kit",
            "v1.1.0",
            "=0.3.0",
            "0.1.24",
            "LICENSE-DOCS.md",
            "CC BY 4.0",
            "website/",
            "NOASSERTION",
            "未验证",
        ):
            with self.subTest(opening_token=token):
                self.assertIn(token, opening)

        sec4 = section_body(text, "## 4. Non-intrusive native window verification protocol", "## 5. ")
        for token in (
            "accessibility_id",
            "v1.1.0",
            "UIAutomationClient",
            "gpui_kit::driver",
            "Metal",
            "WGPU",
            "Track A",
            "Track B",
            "2026-12-24",
        ):
            with self.subTest(sec4_token=token):
                self.assertIn(token, sec4)

        sec5 = section_body(text, "## 5. Upstream Windows GPUI limitations and patch boundary", "## 6. ")
        for token in (
            "v1.1.0",
            "ime_marked_range",
            "unmark_text",
            "WM_IME_ENDCOMPOSITION",
            "accessibility_id",
            "2026-12-24",
        ):
            with self.subTest(sec5_token=token):
                self.assertIn(token, sec5)

        defined = dict(LINK_DEFINITION.findall(text))
        kit_links = [url for url in defined.values() if "longbridge/gpui-kit/blob/v1.1.0/" in url]
        self.assertGreaterEqual(len(kit_links), 5)
        for url in defined.values():
            self.assertNotIn("longbridge/gpui-kit/blob/v1.0.0/", url)
            self.assertNotIn("/skills/", url)

    def test_windows_r1_table_dark_mode_sync_and_runtime_opaque_switch(self) -> None:
        sec1 = section_body(windows_spec_text(), "## 1. Window material and rendering pitfalls", "## 2. ")
        # The R1 table sits inside a list item, so dedent its lines before parsing.
        dedented = "\n".join(line.strip() for line in sec1.splitlines())
        rows = [row for row in parse_markdown_table(dedented) if row and row[0].isdigit()]
        self.assertEqual([row[0] for row in rows], ["1", "2", "3", "4", "5", "6", "7", "8", "9"])
        self.assertEqual(
            [row[2] for row in rows],
            [
                "`Opaque`",
                "`Opaque`",
                "`Opaque`",
                "`Opaque`",
                "`Opaque` (default; opt-in main-window `Blurred` or `Transparent` + external DComp)",
                "`MicaBackdrop` / `Opaque` placeholder → `Transparent` + external DComp",
                "`Blurred`",
                "`MicaBackdrop` / `MicaAltBackdrop`",
                "`MicaBackdrop` (or `Opaque` when `solid_cleartype = true`)",
            ],
        )
        for token in (
            "`< 22621`",
            "SPI_GETHIGHCONTRAST",
            "AdvancedEffectsEnabled == false",
            "cfg!(debug_assertions)",
            "release builds ignore it",
            "Rows 2 and 5 on a live host",
            "four moments, unconditionally",
            "Call `set_background_appearance` only when the resolved material changes",
            "still reads back `2`",
            "RootPlugin",
            "`opaque()` token set",
            "ControlStrongStroke",
            "sheet-solid",
        ):
            with self.subTest(sec1_token=token):
                self.assertIn(token, sec1)

    def test_windows_title_bar_dual_track_and_limitations(self) -> None:
        text = windows_spec_text()
        sec2 = section_body(text, "## 2. Native title bar, Snap Layouts, and high-DPI layout", "## 3. ")
        for token in ("Never wrap the custom title bar in `.cached(...)`", "window_control_hitboxes", "5/5", "The flyout itself is 未验证"):
            with self.subTest(sec2_token=token):
                self.assertIn(token, sec2)
        sec3 = section_body(text, "## 3. Fonts, CJK fallback, icons, and documented Windows system queries", "## 4. ")
        accent = [line for line in sec3.splitlines() if line.startswith("| System accent colour |")]
        self.assertEqual(len(accent), 1)
        for token in (">= 4.5:1", "input-wash", "keeps the default accent"):
            with self.subTest(accent_token=token):
                self.assertIn(token, accent[0])
        motion = [line for line in sec3.splitlines() if line.startswith("| Reduced motion |")]
        self.assertEqual(len(motion), 1)
        self.assertIn("animations-on smooth transitions **未验证**", motion[0])
        sec4 = section_body(text, "## 4. Non-intrusive native window verification protocol", "## 5. ")
        self.assertLess(sec4.index("Track A"), sec4.index("Track B"))
        for token in (
            "HWND_BOTTOM",
            "SWP_NOACTIVATE",
            "UIAutomationClient",
            "DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2",
            "GetDpiForWindow(hwnd) / 96",
            "GetForegroundWindow() == hwnd",
            "DwmGetWindowAttribute",
            "CreateSwapChainForComposition",
            "max(displayed_frames_v1, dxgi_present_frames)",
            "cold_start_ms = null",
            "150% display scaling is **未验证**",
        ):
            with self.subTest(sec4_token=token):
                self.assertIn(token, sec4)
        sec5 = section_body(text, "## 5. Upstream Windows GPUI limitations and patch boundary")
        access = [row for row in parse_markdown_table(sec5) if row[0].startswith("AccessKit")]
        self.assertEqual(len(access), 1)
        for token in ("reuse_prepaint", "Location::caller()", STOCK_RUN):
            with self.subTest(access_token=token):
                self.assertIn(token, " ".join(access[0]))
        gasp = [row for row in parse_markdown_table(sec5) if "gasp" in row[0]]
        self.assertEqual(len(gasp), 1)
        self.assertIn("FontWeight::MEDIUM", gasp[0][0])
        self.assertIn("未验证", gasp[0][1])
        hidden_paint = [row for row in parse_markdown_table(sec5) if "ValidateRect" in row[0]]
        self.assertEqual(len(hidden_paint), 1)
        hidden_text = " ".join(hidden_paint[0])
        for token in ("events.rs", "1386", "ValidateRect", "is_window_presentable", "RedrawWindow", "未验证"):
            with self.subTest(hidden_paint_token=token):
                self.assertIn(token, hidden_text)

    def test_review_prompt_native_variant_is_dual_track(self) -> None:
        review = (REFERENCES / "review-prompt.md").read_text(encoding="utf-8")
        native = section_body(review, "## Native window variant")
        for token in ("dual-track", "Track A", "Track B", "PER_MONITOR_AWARE_V2", "GetForegroundWindow", "HWND_BOTTOM", "UIAutomationClient"):
            with self.subTest(token=token):
                self.assertIn(token, native)

    def test_readme_and_interface_cover_0110(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        for token in (
            "0.11.0",
            "stock gpui-pre 0.3.15",
            "System-backdrop Fluent/Mica surfaces",
            "FontWeight::MEDIUM",
            "RootPlugin",
            "Tokens::opaque()",
            "PER_MONITOR_AWARE_V2",
            "tests/style_guard.rs",
            "Snap Layouts 弹出层本身",
            "150% 缩放",
            "upstream `322cd509` 上的复现",
            "205 条",
        ):
            with self.subTest(readme_token=token):
                self.assertIn(token, readme)
        raw = (SKILL_ROOT / "agents" / "interface.yaml").read_text(encoding="utf-8")
        for token in ("Mica", "RootPlugin", "R1", "style:airy-glass is named", "two-chain contrast"):
            with self.subTest(interface_token=token):
                self.assertIn(token, raw)

    def test_evals_refine_36_correct_60_and_add_62_to_64(self) -> None:
        manifest = json.loads((SKILL_ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")
        self.assertTrue(set(range(1, 65)).issubset(by_id))
        case_36 = json.dumps(by_id[36], ensure_ascii=False)
        for token in ("style:airy-glass", "decision gate", "does not switch to the system Mica backdrop"):
            with self.subTest(eval_id=36, token=token):
                self.assertIn(token, case_36)
        case_60 = json.dumps(by_id[60], ensure_ascii=False)
        self.assertNotIn("prefers weight 500", case_60)
        for token in ("FontWeight::SEMIBOLD", "never FontWeight::MEDIUM", "dual-track", "track B", "R1"):
            with self.subTest(eval_id=60, token=token):
                self.assertIn(token, case_60)
        expected_tokens = {
            62: ("System-backdrop Fluent/Mica surfaces", "R1", "RootPlugin", "ControlStrongStroke", "sheet-solid", "未验证"),
            63: (".dropdown_menu(", "Button::tooltip", "window_control_hitboxes", "Location::caller()", "FontWeight::MEDIUM", "tests/style_guard.rs"),
            64: ("PER_MONITOR_AWARE_V2", "DwmGetWindowAttribute", "max(displayed_frames_v1", "{light, dark}", "UIColorType::Accent", "未验证"),
        }
        for new_id, tokens in expected_tokens.items():
            case = by_id[new_id]
            with self.subTest(eval_id=new_id):
                self.assertTrue(case["prompt"].strip())
                self.assertTrue(case["expected_output"].strip())
                self.assertIsInstance(case["files"], list)
                self.assertGreaterEqual(len(case["assertions"]), 4)
            dumped = json.dumps(case, ensure_ascii=False)
            for token in tokens:
                with self.subTest(eval_id=new_id, token=token):
                    self.assertIn(token, dumped)

    def test_skill_directory_has_no_forbidden_sources_or_local_paths(self) -> None:
        suffixes = {".md", ".json", ".yaml", ".yml", ".py", ".mjs", ".js", ".html", ".css", ".txt"}
        scanned = 0
        for path in sorted(SKILL_ROOT.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix not in suffixes:
                continue
            scanned += 1
            text = path.read_text(encoding="utf-8", errors="replace")
            rel = path.relative_to(SKILL_ROOT).as_posix()
            with self.subTest(file=rel):
                for forbidden in FORBIDDEN_SOURCE_PATHS + PRIVATE_VENDOR_PATCH_APIS:
                    self.assertNotIn(forbidden, text)
                self.assertNotIn(_FORBIDDEN_SOURCE_NAME, text)
                self.assertIsNone(LOCAL_USER_PATH.search(text))
        self.assertGreater(scanned, 20)


if __name__ == "__main__":
    unittest.main()
