#!/usr/bin/env python3
"""Tests for desktop-shell-settings.md and the offline style:native-glass reference page."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES = SKILL_ROOT / "references"
SCRIPTS = SKILL_ROOT / "scripts"
CLI = SCRIPTS / "design_catalog.py"
SLOP_CHECK = SCRIPTS / "slop_check.mjs"
DOC_PATH = REFERENCES / "desktop-shell-settings.md"
REFERENCE_PAGE = SKILL_ROOT / "assets" / "reference" / "native-glass" / "index.html"
sys.path.insert(0, str(SCRIPTS))

import palette  # noqa: E402

ENTRY = "style:native-glass"
EXPECTED_PRESETS = (
    "fluent-blue",
    "terracotta",
    "emerald",
    "violet",
    "rose",
    "graphite",
)
EXPECTED_HG_DEFAULTS = {
    "hg_frost": "52",
    "hg_tint": "50",
    "hg_refraction": "67",
    "hg_saturation": "62",
    "hg_surface": "50",
}
EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA70-\U0001FAFF"
    "\U00002600-\U000027BF"
    "]"
)


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def extract_css_vars(css: str, selector_pattern: str) -> dict[str, str]:
    pattern = re.compile(rf"(?:^|\n)\s*{selector_pattern}\s*\{{([^}}]*)\}}", re.S)
    match = pattern.search(css)
    if match is None:
        return {}
    out: dict[str, str] = {}
    for prop, val in re.findall(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", match.group(1)):
        out[prop.strip()] = val.strip()
    return out


def resolve_var(value: str, env: dict[str, str]) -> str:
    cur = value.strip()
    for _ in range(5):
        m = re.fullmatch(r"var\(\s*(--[a-z0-9-]+)\s*\)", cur)
        if not m:
            break
        cur = env.get(m.group(1), cur).strip()
    return cur


class DesktopShellSettingsDocTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = DOC_PATH.read_bytes()
        cls.text = cls.raw.decode("utf-8")

    def test_file_hygiene_utf8_and_no_trailing_whitespace(self) -> None:
        self.assertTrue(DOC_PATH.is_file(), f"missing {DOC_PATH}")
        for idx, line in enumerate(self.text.splitlines(), start=1):
            self.assertEqual(line, line.rstrip(), f"trailing whitespace at line {idx}")

    def test_window_chrome_surface_layering_and_joined_selection_pill(self) -> None:
        for token in (
            "40 px",
            "32 px",
            "48 px",
            "44 px",
            "38 px",
            "8 px",
            "6 px",
            "3 px",
            "8 px` top outer inset",
            "1 px` bottom joined inset",
            "System Backdrop",
            "Surface Wash",
            "Optical Lens",
            "Liquid Control",
            "rustyfiles",
            "MIT",
        ):
            self.assertIn(token, self.text, f"missing chrome/material contract token: {token}")

    def test_two_pane_settings_expander_and_live_search_grammar(self) -> None:
        for token in (
            "232 px",
            "980 px",
            "< Category",
            "64 px",
            "18 px",
            "120 px",
            "56 px",
            "48 px",
            "1 px",
            "icon-only strip",
            "closed expanders",
            "scrollIntoView",
            "temporary accent highlight",
        ):
            self.assertIn(token, self.text, f"missing settings/expander contract token: {token}")

    def test_appearance_canonical_keys_hyperglass_and_home_onboarding(self) -> None:
        for key in (
            "`theme`",
            "`black`",
            "`icon_theme`",
            "`backdrop`",
            "`solid_cleartype`",
            "`menu_material`",
            "`accent_follow_os`",
            "`accent_custom`",
            "`background_color`",
            "`background_image`",
            "`theme_folder`",
            "`font_family`",
            "`text_size`",
            "`ui_scale`",
            "`hg_frost`",
            "`hg_tint`",
            "`hg_refraction`",
            "`hg_saturation`",
            "`hg_surface`",
            "`hg_freeze_behind`",
            "52 / 50 / 67 / 62 / 50",
            "Quick Setup",
            "completed / total",
            "Quick Access",
            "prefers-reduced-motion",
            ":focus-visible",
        ):
            self.assertIn(key, self.text, f"missing appearance/onboarding key: {key}")


class NativeGlassReferencePageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw = REFERENCE_PAGE.read_bytes()
        cls.html = cls.raw.decode("utf-8")
        style_match = re.search(r"<style>(.*?)</style>", cls.html, re.S)
        assert style_match is not None, "missing <style> block"
        cls.css = style_match.group(1)

    def test_file_hygiene_and_zero_external_runtime_requests(self) -> None:
        self.assertTrue(REFERENCE_PAGE.is_file(), f"missing {REFERENCE_PAGE}")
        self.assertNotIn(b"\r", self.raw, "CR line endings found in index.html")
        for idx, line in enumerate(self.html.split("\n"), start=1):
            self.assertEqual(line, line.rstrip(), f"trailing whitespace at line {idx}")

        lower = self.html.lower()
        for forbidden_net in (
            "http://",
            "https://",
            "//cdn",
            "@import",
            "fonts.googleapis.com",
            "fonts.gstatic.com",
            'rel="stylesheet"',
        ):
            self.assertNotIn(forbidden_net, lower, f"external runtime reference found: {forbidden_net}")

        self.assertIn("<svg", self.html, "expected inline SVG icons")
        self.assertIsNone(EMOJI_RE.search(self.html), "emoji icon found in native-glass reference page")

    def test_required_selectors_and_17_token_parity_against_palette_cli(self) -> None:
        for selector in (
            ":root {",
            "@media (prefers-color-scheme: dark)",
            ':root[data-theme="dark"] {',
            ':root[data-theme="black"] {',
            ':root[data-surface="opaque"]:not([data-theme="dark"]):not([data-theme="black"]) {',
            ':root[data-surface="opaque"]:not([data-theme="light"]):not([data-theme="black"]) {',
            ':root[data-theme="dark"][data-surface="opaque"] {',
        ):
            self.assertIn(selector, self.css, f"missing required selector: {selector}")

        media_m = re.search(r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{(.*?)\n\}", self.css, re.S)
        self.assertIsNotNone(media_m, "missing @media (prefers-color-scheme: dark) block")
        assert media_m is not None
        media_css = media_m.group(1)

        base_light = extract_css_vars(self.css, r":root")
        base_dark = extract_css_vars(self.css, r':root\[data-theme="dark"\]')
        base_media_dark = extract_css_vars(
            media_css, r':root:not\(\[data-theme="light"\]\):not\(\[data-theme="black"\]\)'
        )
        base_oled = extract_css_vars(self.css, r':root\[data-theme="black"\]')
        light_opq_sel = ':root[data-surface="opaque"]:not([data-theme="dark"]):not([data-theme="black"])'
        media_opq_sel = ':root[data-surface="opaque"]:not([data-theme="light"]):not([data-theme="black"])'
        self.assertNotIn(':root[data-surface="opaque"] {', self.css)
        self.assertIn(media_opq_sel, self.css)
        self.assertLess(self.css.index(light_opq_sel), self.css.index(media_opq_sel))
        opaque_light_rules = extract_css_vars(self.css, re.escape(light_opq_sel))
        opaque_dark_rules = extract_css_vars(self.css, r':root\[data-theme="dark"\]\[data-surface="opaque"\]')
        opaque_media_dark_rules = extract_css_vars(self.css, re.escape(media_opq_sel))
        self.assertEqual(opaque_media_dark_rules, opaque_dark_rules)

        # Ensure opaque blocks never contain pure #000000/#FFFFFF literals (Gate 7a)
        for sel_label, block in (("opaque-light", opaque_light_rules), ("opaque-dark", opaque_dark_rules)):
            joined = " ".join(block.values()).lower()
            self.assertNotIn("#ffffff", joined, f"{sel_label} contains pure #ffffff")
            self.assertNotIn("#000000", joined, f"{sel_label} contains pure #000000")

        with tempfile.TemporaryDirectory() as tmp:
            for preset in EXPECTED_PRESETS:
                with self.subTest(preset=preset):
                    res = run_cli("palette", ENTRY, "--root", tmp, "--palette", preset, "--format", "json")
                    self.assertEqual(res.returncode, 0, res.stderr)
                    payload = json.loads(res.stdout)

                    if preset == "fluent-blue":
                        light_env = dict(base_light)
                        dark_env = {**base_light, **base_dark}
                        media_env = {**base_light, **base_media_dark}
                        oled_env = {**base_light, **base_oled}
                    else:
                        p_light = extract_css_vars(self.css, rf':root\[data-color-preset="{re.escape(preset)}"\]')
                        p_dark = extract_css_vars(
                            self.css, rf':root\[data-color-preset="{re.escape(preset)}"\]\[data-theme="dark"\]'
                        )
                        p_media = extract_css_vars(
                            media_css,
                            rf':root\[data-color-preset="{re.escape(preset)}"\]:not\(\[data-theme="light"\]\):not\(\[data-theme="black"\]\)',
                        )
                        p_oled = extract_css_vars(
                            self.css, rf':root\[data-color-preset="{re.escape(preset)}"\]\[data-theme="black"\]'
                        )
                        light_env = {**base_light, **p_light}
                        dark_env = {**base_light, **p_light, **base_dark, **p_dark}
                        media_env = {**base_light, **p_light, **base_media_dark, **p_media}
                        oled_env = {**base_light, **p_light, **base_oled, **p_oled}

                    opq_light_env = {
                        **light_env,
                        **{k: resolve_var(v, light_env) for k, v in opaque_light_rules.items()},
                    }
                    opq_dark_env = {
                        **dark_env,
                        **{k: resolve_var(v, dark_env) for k, v in opaque_dark_rules.items()},
                    }

                    for role in palette.NATIVE_GLASS_ROLES:
                        css_var = f"--color-{role}"
                        self.assertEqual(light_env.get(css_var), payload["colors"][role], f"{preset} light {role}")
                        self.assertEqual(dark_env.get(css_var), payload["dark"]["colors"][role], f"{preset} dark {role}")
                        self.assertEqual(media_env.get(css_var), payload["dark"]["colors"][role], f"{preset} media {role}")
                        self.assertEqual(oled_env.get(css_var), payload["oled"]["colors"][role], f"{preset} oled {role}")
                        self.assertEqual(
                            opq_light_env.get(css_var),
                            payload["opaque"]["light"]["colors"][role],
                            f"{preset} opaque-light {role}",
                        )
                        self.assertEqual(
                            opq_dark_env.get(css_var),
                            payload["opaque"]["dark"]["colors"][role],
                            f"{preset} opaque-dark {role}",
                        )

        # Verify every canonical token is actually consumed in CSS rules
        for role in palette.NATIVE_GLASS_ROLES:
            self.assertIn(f"var(--color-{role})", self.css, f"unused token --color-{role}")

    def test_interactive_controls_hyperglass_sliders_lens_and_settings_present(self) -> None:
        # Material tiers & theme modes
        for snippet in (
            'data-set-theme="light"',
            'data-set-theme="dark"',
            'data-set-theme="black"',
            'data-set-material="mica"',
            'data-set-material="mica_alt"',
            'data-set-material="acrylic"',
            'data-set-material="solid"',
            'data-set-material="hyperglass"',
            "opaqueToggleBtn",
            "optical-lens",
            "liquid-switch",
            "liquid-range",
            "liquid-select",
            "hg_freeze_behind",
            "solid_cleartype",
            "resetHyperGlassBtn",
            "quickSetupBox",
            "quickSetupCount",
            "dismissQuickSetupBtn",
            "restoreSetupSwitch",
            'aria-expanded="false"',
            "is-search-hit",
        ):
            self.assertIn(snippet, self.html, f"missing interactive element: {snippet}")

        # All 5 HyperGlass sliders with exact canonical defaults
        for key, default_val in EXPECTED_HG_DEFAULTS.items():
            pattern = re.compile(
                rf'<input[^>]*id="{re.escape(key)}"[^>]*value="{re.escape(default_val)}"',
                re.I,
            )
            self.assertRegex(self.html, pattern, f"slider {key} missing default value {default_val}")

        # Required CSS accessibility and layout hygiene
        self.assertIn(":focus-visible", self.css)
        self.assertIn("prefers-reduced-motion: reduce", self.css)
        self.assertIn("overflow-x: clip", self.css)

    def test_slop_check_passes_next_to_apply_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            applied = run_cli("apply", ENTRY, "--root", str(root))
            self.assertEqual(applied.returncode, 0, applied.stderr)
            (root / "index.html").write_bytes(REFERENCE_PAGE.read_bytes())
            checked = subprocess.run(
                ["node", str(SLOP_CHECK), str(root), "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(
                checked.returncode,
                0,
                f"slop_check failed:\nstdout:\n{checked.stdout}\nstderr:\n{checked.stderr}",
            )
            report = json.loads(checked.stdout)
            summary = report.get("summary", {})
            self.assertEqual(summary.get("fail"), 0, json.dumps(report, ensure_ascii=False, indent=2))
            self.assertEqual(summary.get("reflex"), 0, json.dumps(report, ensure_ascii=False, indent=2))
            blocking = [
                f
                for f in report.get("findings", [])
                if f.get("grade") in ("FAIL", "REFLEX") and not f.get("waived")
            ]
            self.assertEqual(blocking, [], json.dumps(blocking, ensure_ascii=False, indent=2))


class CleanRoomAndAntiDoxxingTests(unittest.TestCase):
    def test_no_forbidden_strings_or_local_paths_in_deliverables(self) -> None:
        forbidden_name = "Ar" + "gus"
        forbidden_tokens = (
            f"ref/{forbidden_name}",
            forbidden_name,
            "set_content_" + "zoom",
            "paint_composition_" + "overlay",
            "hover_fills_" + "in_place",
            "request_isolated_" + "animation_frame",
            "report_a11y_" + "text",
        )
        local_path_re = re.compile(r"(?:[A-Za-z]:\\Users\\|/Users/|/home/)")
        for path in (DOC_PATH, REFERENCE_PAGE):
            text = path.read_text(encoding="utf-8")
            for bad in forbidden_tokens:
                self.assertNotIn(bad, text, f"forbidden clean-room token in {path.name}")
            self.assertIsNone(local_path_re.search(text), f"local user path leaked in {path.name}")


if __name__ == "__main__":
    unittest.main()
