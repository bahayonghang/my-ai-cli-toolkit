#!/usr/bin/env python3
"""Tests for the native-glass colourway dial engine and style:native-glass entry."""

from __future__ import annotations

import copy
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
CATALOG = SKILL_ROOT / "assets" / "catalog"
SCRIPTS = SKILL_ROOT / "scripts"
CLI = SCRIPTS / "design_catalog.py"
BUILD = SCRIPTS / "build_catalog.py"
sys.path.insert(0, str(SCRIPTS))

import design_catalog as dc  # noqa: E402
import palette  # noqa: E402

ENTRY = "style:native-glass"
EXPECTED_ROLES = (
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
EXPECTED_PRESETS = (
    "fluent-blue",
    "terracotta",
    "emerald",
    "violet",
    "rose",
    "graphite",
)
EXPECTED_BLOCKS = (
    "colourway",
    "colourway-dark",
    "colourway-oled",
    "colourway-opaque",
    "contrast",
    "contrast-dark",
    "contrast-oled",
    "contrast-opaque",
)


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class NativeGlassEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.spec = palette.spec_for(ENTRY)

    def test_model_and_17_canonical_roles_registered(self) -> None:
        self.assertIsNotNone(self.spec)
        assert self.spec is not None
        self.assertEqual(palette.model_of(self.spec), "native-glass")
        self.assertEqual(palette.NATIVE_GLASS_ROLES, EXPECTED_ROLES)
        self.assertEqual(len(palette.NATIVE_GLASS_ROLES), 17)
        self.assertEqual(self.spec["default"], "fluent-blue")
        self.assertEqual(tuple(self.spec["presets"].keys()), EXPECTED_PRESETS)

    def test_all_six_presets_pass_all_six_contrast_groups_and_opaque_alpha(self) -> None:
        assert self.spec is not None
        anchors = [self.spec["presets"][p]["anchor"] for p in EXPECTED_PRESETS]
        for i, a in enumerate(anchors):
            for b in anchors[i + 1 :]:
                self.assertGreater(palette.hue_distance(a, b), self.spec["match_degrees"])

        for preset_name in EXPECTED_PRESETS:
            with self.subTest(preset=preset_name):
                choice = palette.choose(self.spec, override=preset_name)
                self.assertEqual(choice["palette"], preset_name)
                self.assertEqual(tuple(choice["colors"].keys()), EXPECTED_ROLES)
                self.assertEqual(tuple(choice["dark"].keys()), EXPECTED_ROLES)
                self.assertEqual(tuple(choice["oled"].keys()), EXPECTED_ROLES)
                self.assertEqual(choice["oled"]["window-bg"].upper(), "#000000")
                self.assertEqual(set(choice["opaque"].keys()), {"light", "dark", "oled"})
                for mode_key in ("light", "dark", "oled"):
                    self.assertEqual(tuple(choice["opaque"][mode_key].keys()), EXPECTED_ROLES)
                    for role, value in choice["opaque"][mode_key].items():
                        _, alpha = palette._parse_color_rgba(value)
                        self.assertEqual(alpha, 1.0, f"{preset_name} opaque.{mode_key}.{role}={value}")
                for role, value in choice["oled"].items():
                    _, alpha = palette._parse_color_rgba(value)
                    self.assertEqual(alpha, 1.0, f"{preset_name} oled.{role}={value}")
                failed = palette.failed_gates(
                    choice["colors"],
                    choice["dark"],
                    self.spec.get("fixed"),
                    model="native-glass",
                    oled=choice["oled"],
                    opaque=choice["opaque"],
                )
                self.assertEqual(failed, [], f"{preset_name} failed: {failed}")

    def test_all_360_derived_hues_pass_all_six_contrast_groups(self) -> None:
        assert self.spec is not None
        for hue in range(360):
            derived = palette.derive(hue, self.spec)
            self.assertEqual(derived["hue"], hue)
            self.assertEqual(derived["oled"]["window-bg"].upper(), "#000000")
            failed = palette.failed_gates(
                derived["colors"],
                derived["dark"],
                self.spec.get("fixed"),
                model="native-glass",
                oled=derived["oled"],
                opaque=derived["opaque"],
            )
            self.assertEqual(failed, [], f"hue:{hue} failed: {failed}")

    def test_non_opaque_alpha_in_oled_or_opaque_group_fails_closed(self) -> None:
        assert self.spec is not None
        choice = palette.choose(self.spec, override="fluent-blue")
        broken_oled = dict(choice["oled"])
        broken_oled["card-bg"] = "rgba(22,22,22,0.85)"
        failed = palette.failed_gates(
            choice["colors"],
            choice["dark"],
            self.spec.get("fixed"),
            model="native-glass",
            oled=broken_oled,
            opaque=choice["opaque"],
        )
        self.assertTrue(any(f.startswith("oled ") for f in failed), failed)

        broken_opaque = copy.deepcopy(choice["opaque"])
        broken_opaque["light"]["card-bg"] = "rgba(255,255,255,0.75)"
        failed_op = palette.failed_gates(
            choice["colors"],
            choice["dark"],
            self.spec.get("fixed"),
            model="native-glass",
            oled=choice["oled"],
            opaque=broken_opaque,
        )
        self.assertTrue(any(f.startswith("opaque-light ") for f in failed_op), failed_op)

    def test_template_blocks_and_idempotent_render(self) -> None:
        assert self.spec is not None
        tpl = (CATALOG / "styles" / "native-glass.md").read_text(encoding="utf-8")
        choice = palette.choose(self.spec, override="emerald")
        rendered = palette.render(tpl, choice, self.spec)
        for block_name in EXPECTED_BLOCKS:
            self.assertIn(f"<!-- palette:begin {block_name} -->", rendered)
            self.assertIn(f"<!-- palette:end {block_name} -->", rendered)
        self.assertEqual(palette.render(rendered, choice, self.spec), rendered)

        bad_unknown = rendered + "\n<!-- palette:begin bogus-block -->\nx\n<!-- palette:end bogus-block -->\n"
        with self.assertRaises(ValueError):
            palette.render(bad_unknown, choice, self.spec)

        bad_missing = rendered.replace("<!-- palette:begin contrast-opaque -->", "<!-- removed -->")
        with self.assertRaises(ValueError):
            palette.render(bad_missing, choice, self.spec)


class NativeGlassCliAndCatalogTests(unittest.TestCase):
    def test_palette_cli_json_css_text_and_fail_closed_css(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            res_json = run("palette", ENTRY, "--root", tmp, "--palette", "fluent-blue", "--format", "json")
            self.assertEqual(res_json.returncode, 0, res_json.stderr)
            payload = json.loads(res_json.stdout)
            self.assertEqual(payload["entry"], ENTRY)
            self.assertEqual(payload["model"], "native-glass")
            self.assertEqual(payload["palette"], "fluent-blue")
            for key in ("colors", "contrast", "dark", "oled", "opaque"):
                self.assertIn(key, payload)
            self.assertEqual(set(payload["opaque"].keys()), {"light", "dark", "oled"})
            self.assertEqual(payload["oled"]["colors"]["window-bg"].upper(), "#000000")

            res_css = run("palette", ENTRY, "--root", tmp, "--palette", "hue:210", "--format", "css")
            self.assertEqual(res_css.returncode, 0, res_css.stderr)
            light_opq_sel = ':root[data-surface="opaque"]:not([data-theme="dark"]):not([data-theme="black"])'
            media_opq_sel = ':root[data-surface="opaque"]:not([data-theme="light"]):not([data-theme="black"])'
            dark_opq_sel = ':root[data-theme="dark"][data-surface="opaque"]'
            for selector in (
                ":root {",
                "@media (prefers-color-scheme: dark)",
                ':root[data-theme="dark"] {',
                ':root[data-theme="black"] {',
                f"{light_opq_sel} {{",
                f"{media_opq_sel} {{",
                f"{dark_opq_sel} {{",
            ):
                self.assertIn(selector, res_css.stdout)
            # OLED Pure Black must not be overridden by a bare :root[data-surface="opaque"] rule,
            # and system-dark opaque must appear after light opaque to beat it in cascade order.
            self.assertNotIn(':root[data-surface="opaque"] {', res_css.stdout)
            self.assertLess(res_css.stdout.index(light_opq_sel), res_css.stdout.index(media_opq_sel))
            # Ensure opaque selector blocks contain no pure #ffffff/#000000 (slop_check Gate 7a)
            for sel in (light_opq_sel, media_opq_sel, dark_opq_sel):
                m = re.search(rf"{re.escape(sel)}\s*\{{([^}}]*)\}}", res_css.stdout)
                self.assertIsNotNone(m, sel)
                assert m is not None
                block_lower = m.group(1).lower()
                self.assertNotIn("#ffffff", block_lower)
                self.assertNotIn("#000000", block_lower)
            # _preset and _preset_dark parity for native-glass
            spec = palette.spec_for(ENTRY)
            assert spec is not None
            self.assertEqual(palette._preset("fluent-blue", spec)["window-bg"], "#F3F3F3")
            self.assertEqual(palette._preset_dark("fluent-blue", spec)["window-bg"], "#202020")

            res_text = run("palette", ENTRY, "--root", tmp, "--palette", "terracotta", "--format", "text")
            self.assertEqual(res_text.returncode, 0, res_text.stderr)
            for heading in ("colors:", "dark colors:", "oled colors:", "opaque-light colors:"):
                self.assertIn(heading, res_text.stdout)

    def test_fail_closed_gate_failure_in_apply_and_palette_css(self) -> None:
        spec = copy.deepcopy(palette.spec_for(ENTRY))
        assert spec is not None
        spec["fixed"]["oled"]["ink"] = "#1A1A1A"  # Fails AA on #000000 OLED ground
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            choice = palette.choose(spec, override="fluent-blue")
            failed_rows = palette.failed_gate_rows(
                choice["colors"],
                choice["dark"],
                spec.get("fixed"),
                model="native-glass",
                oled=choice["oled"],
                opaque=choice["opaque"],
            )
            self.assertTrue(any(name.startswith("oled ") for name, _ in failed_rows), failed_rows)

            # Verify CLI apply and palette --format css fail closed with empty stdout and zero writes
            orig_load = palette.load_palettes
            try:
                palette.load_palettes = lambda path=None: {ENTRY: spec}
                import io, contextlib

                out_css, err_css = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out_css), contextlib.redirect_stderr(err_css):
                    rc_css = dc.main(["palette", ENTRY, "--root", str(root), "--palette", "fluent-blue", "--format", "css"])
                self.assertEqual(rc_css, 1)
                self.assertEqual(out_css.getvalue(), "")
                self.assertIn("oled ", err_css.getvalue())

                out_apply, err_apply = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out_apply), contextlib.redirect_stderr(err_apply):
                    rc_apply = dc.main(["apply", ENTRY, "--root", str(root), "--palette", "fluent-blue"])
                self.assertEqual(rc_apply, 1)
                self.assertFalse((root / "DESIGN.md").exists())
                self.assertIn("oled ", err_apply.getvalue())
            finally:
                palette.load_palettes = orig_load

    def test_apply_writes_provenance_and_palette_comment(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            res = run("apply", ENTRY, "--root", str(root), "--palette", "violet")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertIn("palette: violet", res.stdout)
            text = (root / "DESIGN.md").read_text(encoding="utf-8")
            self.assertIn("<!-- design-atlas: entry=style:native-glass; source=first-party; license=MIT -->", text)
            self.assertIn("<!-- palette: violet;", text)

    def test_search_hits_native_glass_via_manifest_description(self) -> None:
        for term in ("native-glass", "Mica", "Acrylic", "HyperGlass", "原生玻璃"):
            with self.subTest(term=term):
                res = run("search", term, "--kind", "style", "--format", "json")
                self.assertEqual(res.returncode, 0, res.stderr)
                ids = [item["id"] for item in json.loads(res.stdout)]
                self.assertIn(ENTRY, ids)

    def test_first_party_source_matches_catalog_copy_and_survives_build_merge(self) -> None:
        first_party = (CATALOG / "first-party" / "native-glass.md").read_bytes()
        catalog_copy = (CATALOG / "styles" / "native-glass.md").read_bytes()
        self.assertEqual(first_party, catalog_copy)
        self.assertNotIn(b"\r", first_party)
        for line in first_party.decode("utf-8").split("\n"):
            self.assertEqual(line, line.rstrip())

        import importlib.util

        spec = importlib.util.spec_from_file_location("build_catalog_ng", BUILD)
        bc = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bc)
        entries: list[dict] = []
        files: dict[str, str] = {}
        errors: list[str] = []
        known_categories = {c["id"] for c in dc.load_index()["categories"]}
        bc.merge_first_party(CATALOG, entries, files, known_categories, errors)
        self.assertEqual(errors, [])
        ng = next(e for e in entries if e["id"] == ENTRY)
        self.assertEqual(ng["source"], "first-party")
        self.assertEqual(files["styles/native-glass.md"].encode("utf-8"), first_party)


if __name__ == "__main__":
    unittest.main()
