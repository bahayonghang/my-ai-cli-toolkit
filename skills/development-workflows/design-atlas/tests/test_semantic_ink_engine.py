#!/usr/bin/env python3
"""Tests for the generalized colourway dial: semantic-ink model and CSS export (#94)."""

from __future__ import annotations

import argparse
import contextlib
import copy
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
CLI = SKILL_ROOT / "scripts" / "design_catalog.py"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import design_catalog as dc  # noqa: E402
import palette  # noqa: E402

AIRY_SPEC = palette.load_palettes()["style:airy-glass"]
HEX_RE = re.compile(r"^#[0-9A-F]{6}$")

EXPECTED_SLOP_DEFAULTS = [
    "#FFFFFF",
    "#0F172A",
    "#6366F1",
    "#EF4444",
    "#FACC15",
    "#22C55E",
    "#3B82F6",
    "#06B6D4",
    "#A855F7",
    "#EC4899",
]

# Synthetic default preset whose light.ink == dark.canvas == dark.on-accent == #100F0F
# and light.canvas == light.on-accent == #FFFCF0 (deliberately colliding hexes across
# roles/modes to prove by-(mode, role) rendering never cross-contaminates).
SYNTH_WARM_LIGHT = {
    "canvas": "#FFFCF0",
    "surface": "#F2F0E5",
    "surface-raised": "#E6E4D9",
    "border-subtle": "#CECDC3",
    "subtle": "#B7B5AC",
    "control-edge": "#6F6E69",
    "muted": "#575653",
    "ink": "#100F0F",
    "on-accent": "#FFFCF0",
    "accent-fill": "#BC5215",
    "accent-text": "#9D4310",
    "accent-wash": "#FFE7CE",
    "danger-fill": "#AF3029",
    "danger-text": "#AF3029",
    "danger-wash": "#FFE1D5",
    "warning-fill": "#8E6B01",
    "warning-text": "#664D01",
    "warning-wash": "#FAEEC6",
    "success-fill": "#536907",
    "success-text": "#536907",
    "success-wash": "#EDEECF",
    "info-fill": "#205EA6",
    "info-text": "#205EA6",
    "info-wash": "#E1ECEB",
    "code-fill": "#1C6C66",
    "code-text": "#1C6C66",
    "code-wash": "#DDF1E4",
    "syntax-fill": "#5E409D",
    "syntax-text": "#5E409D",
    "syntax-wash": "#F0EAEC",
    "series-fill": "#A02F6F",
    "series-text": "#A02F6F",
    "series-wash": "#FEE4E5",
}

SYNTH_WARM_DARK = {
    "canvas": "#100F0F",
    "surface": "#1C1B1A",
    "surface-raised": "#282726",
    "border-subtle": "#403E3C",
    "subtle": "#575653",
    "control-edge": "#878580",
    "muted": "#9F9D96",
    "ink": "#CECDC3",
    "on-accent": "#100F0F",
    "accent-fill": "#DA702C",
    "accent-text": "#EC8B49",
    "accent-wash": "#40200D",
    "danger-fill": "#E8705F",
    "danger-text": "#E8705F",
    "danger-wash": "#3E1715",
    "warning-fill": "#D0A215",
    "warning-text": "#D0A215",
    "warning-wash": "#3A2D04",
    "success-fill": "#879A39",
    "success-text": "#879A39",
    "success-wash": "#252D09",
    "info-fill": "#4385BE",
    "info-text": "#66A0C8",
    "info-wash": "#12253B",
    "code-fill": "#3AA99F",
    "code-text": "#3AA99F",
    "code-wash": "#122F2C",
    "syntax-fill": "#8B7EC8",
    "syntax-text": "#A699D0",
    "syntax-wash": "#261C39",
    "series-fill": "#CE5D97",
    "series-text": "#E47DA8",
    "series-wash": "#39172B",
}

# Synthetic second preset that splits every previously-shared hex into distinct values:
# light.ink (#1A1918) != dark.canvas (#121110) != dark.on-accent (#141311),
# light.canvas (#F7F5F0) != light.on-accent (#FFFDF8).
SYNTH_SPLIT_LIGHT = {
    "canvas": "#F7F5F0",
    "surface": "#EEEAE2",
    "surface-raised": "#E3DED3",
    "border-subtle": "#CCC6BA",
    "subtle": "#ADA79B",
    "control-edge": "#68645D",
    "muted": "#524F49",
    "ink": "#1A1918",
    "on-accent": "#FFFDF8",
    "accent-fill": "#A63A2B",
    "accent-text": "#923123",
    "accent-wash": "#F8E5E0",
    "danger-fill": "#A52E2B",
    "danger-text": "#962724",
    "danger-wash": "#FAE2E1",
    "warning-fill": "#825D07",
    "warning-text": "#694A04",
    "warning-wash": "#F7ECD2",
    "success-fill": "#3C6B42",
    "success-text": "#2F5B35",
    "success-wash": "#E2F0E4",
    "info-fill": "#275A8A",
    "info-text": "#1F4D78",
    "info-wash": "#E0ECF6",
    "code-fill": "#1F6868",
    "code-text": "#185959",
    "code-wash": "#DFF0F0",
    "syntax-fill": "#5C438E",
    "syntax-text": "#4D367B",
    "syntax-wash": "#EDE8F5",
    "series-fill": "#8F3663",
    "series-text": "#7D2C55",
    "series-wash": "#F5E4EC",
}

SYNTH_SPLIT_DARK = {
    "canvas": "#121110",
    "surface": "#1D1C1A",
    "surface-raised": "#282623",
    "border-subtle": "#413E39",
    "subtle": "#5B5751",
    "control-edge": "#8C877E",
    "muted": "#A8A298",
    "ink": "#EBE7DF",
    "on-accent": "#141311",
    "accent-fill": "#C2A676",
    "accent-text": "#D4BC92",
    "accent-wash": "#383022",
    "danger-fill": "#E0766D",
    "danger-text": "#EB8E86",
    "danger-wash": "#3D1D1B",
    "warning-fill": "#D4A847",
    "warning-text": "#DFB861",
    "warning-wash": "#382E15",
    "success-fill": "#7EAD83",
    "success-text": "#94BE98",
    "success-wash": "#1E3021",
    "info-fill": "#72A2CE",
    "info-text": "#8DB7DD",
    "info-wash": "#18293A",
    "code-fill": "#63B0AE",
    "code-text": "#7DC2C0",
    "code-wash": "#162E2E",
    "syntax-fill": "#A391D1",
    "syntax-text": "#B7A8DF",
    "syntax-wash": "#28223A",
    "series-fill": "#D27EA6",
    "series-text": "#E097BA",
    "series-wash": "#381E2B",
}


def make_synth_spec() -> dict:
    return {
        "model": "semantic-ink",
        "default": "warm-paper",
        "match_degrees": 20,
        "min_accent_chroma": 0.03,
        "min_accent_lightness": 0.25,
        "presets": {
            "warm-paper": {
                "anchor": 44,
                "label": {"zh": "合成暖纸", "en": "synthetic warm paper"},
                "source": {
                    "kind": "first-party",
                    "license": "MIT",
                    "license_file": "LICENSE",
                    "adoption": "synthetic",
                },
                "light": dict(SYNTH_WARM_LIGHT),
                "dark": dict(SYNTH_WARM_DARK),
                "keywords_en": ["notebook", "knowledge base", "reading", "editorial"],
                "keywords_zh": ["知识库", "笔记", "阅读", "纸墨"],
            },
            "stone-split": {
                "anchor": 225,
                "label": {"zh": "合成石材", "en": "synthetic stone"},
                "source": {
                    "kind": "first-party",
                    "license": "MIT",
                    "license_file": "LICENSE",
                    "adoption": "synthetic",
                },
                "light": dict(SYNTH_SPLIT_LIGHT),
                "dark": dict(SYNTH_SPLIT_DARK),
                "keywords_en": ["architecture", "museum", "gallery", "atelier"],
                "keywords_zh": ["建筑", "画廊", "博物馆", "静奢"],
            },
        },
    }


def make_synth_template() -> str:
    light_yaml = "\n".join(f'  {role}: "{SYNTH_WARM_LIGHT[role]}"' for role in palette.SEMANTIC_INK_ROLES)
    dark_yaml = "\n".join(
        f'  {role}-dark: "{SYNTH_WARM_DARK[role]}"' for role in palette.SEMANTIC_INK_ROLES
    )
    return (
        "---\n"
        "version: alpha\n"
        "name: 合成纸墨\n"
        'description: "Synthetic semantic-ink template for engine tests."\n'
        "colors:\n"
        f"{light_yaml}\n"
        f"{dark_yaml}\n"
        "spacing:\n"
        "  md: 16px\n"
        "---\n\n"
        "## Overview\n\n"
        "Body references `{colors.ink}` on `{colors.canvas}` and `{colors.canvas-dark}`.\n\n"
        "<!-- palette:begin colourway -->\nplaceholder\n<!-- palette:end colourway -->\n\n"
        "<!-- palette:begin colourway-dark -->\nplaceholder\n<!-- palette:end colourway-dark -->\n\n"
        "<!-- palette:begin tokens-css -->\nplaceholder\n<!-- palette:end tokens-css -->\n\n"
        "<!-- palette:begin replacements -->\nplaceholder\n<!-- palette:end replacements -->\n\n"
        "<!-- palette:begin contrast -->\nplaceholder\n<!-- palette:end contrast -->\n\n"
        "<!-- palette:begin contrast-dark -->\nplaceholder\n<!-- palette:end contrast-dark -->\n"
    )


def parse_frontmatter_colors(markdown: str) -> dict[str, str]:
    assert markdown.startswith("---\n")
    end = markdown.index("\n---\n", 4)
    fm = markdown[4:end].splitlines()
    idx = fm.index("colors:") + 1
    out: dict[str, str] = {}
    while idx < len(fm) and fm[idx].startswith("  "):
        key, raw = fm[idx].strip().split(":", 1)
        out[key.strip()] = raw.strip().strip('"').strip("'")
        idx += 1
    return out


def parse_css_vars(css: str) -> tuple[dict[str, str], dict[str, str], dict[str, str]]:
    """Return (:root vars, @media dark vars, [data-theme=dark] vars)."""
    def extract(block: str) -> dict[str, str]:
        return {k: v.strip() for k, v in re.findall(r"(--[a-z0-9-]+)\s*:\s*([^;]+);", block)}

    root_m = re.search(r"(?<![\[a-zA-Z0-9_-]):root\s*\{([^}]*)\}", css)
    media_m = re.search(
        r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{\s*:root:not\(\[data-theme=\"light\"\]\)\s*\{([^}]*)\}\s*\}",
        css,
        re.S,
    )
    attr_m = re.search(r':root\[data-theme="dark"\]\s*\{([^}]*)\}', css)
    assert root_m, f"missing :root block:\n{css}"
    assert media_m, f"missing @media dark block:\n{css}"
    assert attr_m, f"missing [data-theme=dark] block:\n{css}"
    return extract(root_m.group(1)), extract(media_m.group(1)), extract(attr_m.group(1))


class ModelDispatchAndGatesTests(unittest.TestCase):
    def test_model_discriminator_defaults_to_airy_glass(self) -> None:
        self.assertEqual(palette.model_of(AIRY_SPEC), "airy-glass")
        self.assertEqual(palette.model_of(make_synth_spec()), "semantic-ink")
        with self.assertRaises(ValueError):
            palette.model_of({"model": "unknown-model"})

    def test_compliant_semantic_ink_passes_all_146_gated_and_12_reported_rows(self) -> None:
        for preset_name, light, dark in (
            ("warm-paper", SYNTH_WARM_LIGHT, SYNTH_WARM_DARK),
            ("stone-split", SYNTH_SPLIT_LIGHT, SYNTH_SPLIT_DARK),
        ):
            light_rows = palette.gates(light, theme="light", model="semantic-ink")
            dark_rows = palette.gates(dark, theme="dark", model="semantic-ink")
            for mode_name, rows in (("light", light_rows), ("dark", dark_rows)):
                gated = [r for r in rows if r["min"] is not None]
                reported = [r for r in rows if r["min"] is None]
                self.assertEqual(len(gated), 73, f"{preset_name} {mode_name}")
                self.assertEqual(len(reported), 6, f"{preset_name} {mode_name}")
                self.assertTrue(all(r["pass"] is True for r in gated), f"{preset_name} {mode_name}")
                self.assertTrue(all(r["pass"] is None for r in reported), f"{preset_name} {mode_name}")
                reported_ids = {r["id"] for r in reported}
                self.assertEqual(
                    reported_ids,
                    {
                        "border-subtle-canvas",
                        "border-subtle-surface",
                        "border-subtle-surface-raised",
                        "subtle-canvas",
                        "subtle-surface",
                        "subtle-surface-raised",
                    },
                )
            self.assertEqual(
                palette.failed_gates(light, dark, model="semantic-ink"), [], preset_name
            )

    def test_unrounded_contrast_threshold_rejects_ratio_below_4_5_that_rounds_to_4_50(self) -> None:
        # #767676 on #FDFDFD has unrounded contrast ~4.46; find a pair in [4.495, 4.50)
        # #777676 on #FFFFFF -> verify exact unrounded ratio is < 4.5 while round(r, 2) == 4.50
        # Let's pick #767777 on #FFFFFF and verify its math directly in this test.
        fg = "#767777"
        bg = "#FFFFFF"
        exact = palette.contrast(fg, bg)
        # If #767777 isn't in [4.495, 4.5), locate a verified hex in that exact window.
        if not (4.495 <= exact < 4.5):
            found = None
            for b in range(0x70, 0x80):
                for g in range(0x70, 0x80):
                    cand = f"#76{g:02X}{b:02X}"
                    r = palette.contrast(cand, "#FFFFFF")
                    if 4.495 <= r < 4.5:
                        found = cand
                        break
                if found:
                    break
            assert found is not None
            fg = found
            exact = palette.contrast(fg, bg)
        self.assertLess(exact, 4.5)
        self.assertEqual(round(exact, 2), 4.5)

        colors = {**SYNTH_WARM_LIGHT, "canvas": bg, "muted": fg}
        rows = {r["id"]: r for r in palette.gates(colors, theme="light", model="semantic-ink")}
        self.assertEqual(rows["muted-canvas"]["ratio"], 4.5)
        self.assertIs(rows["muted-canvas"]["pass"], False)
        self.assertIn("muted-canvas", palette.failures(list(rows.values())))

    def test_each_semantic_ink_failure_category_reports_exact_gate_ids(self) -> None:
        # 1. on-accent vs a fill < 4.5:1 (light and dark)
        bad_light_fill = {**SYNTH_WARM_LIGHT, "warning-fill": "#D0A215"}
        self.assertIn(
            "on-accent-warning-fill",
            palette.failed_gates(bad_light_fill, SYNTH_WARM_DARK, model="semantic-ink"),
        )
        bad_dark_fill = {**SYNTH_WARM_DARK, "danger-fill": "#AF3029"}
        self.assertIn(
            "dark on-accent-danger-fill",
            palette.failed_gates(SYNTH_WARM_LIGHT, bad_dark_fill, model="semantic-ink"),
        )

        # 2. surface-raised conflict with ink / muted / control-edge / semantic text / semantic fill
        bad_raised_light = {**SYNTH_WARM_LIGHT, "surface-raised": "#575653"}
        failed_raised = palette.failed_gates(bad_raised_light, SYNTH_WARM_DARK, model="semantic-ink")
        for expected_id in (
            "ink-surface-raised",
            "muted-surface-raised",
            "control-edge-surface-raised",
            "accent-text-surface-raised",
            "accent-fill-surface-raised",
        ):
            self.assertIn(expected_id, failed_raised)

        bad_raised_dark = {**SYNTH_WARM_DARK, "surface-raised": "#9F9D96"}
        failed_raised_dark = palette.failed_gates(
            SYNTH_WARM_LIGHT, bad_raised_dark, model="semantic-ink"
        )
        for expected_id in (
            "dark ink-surface-raised",
            "dark muted-surface-raised",
            "dark control-edge-surface-raised",
            "dark accent-text-surface-raised",
            "dark accent-fill-surface-raised",
        ):
            self.assertIn(expected_id, failed_raised_dark)

        # 3. light & dark muted on surface < 4.5:1
        bad_light_muted = {**SYNTH_WARM_LIGHT, "muted": "#6F6E69"}  # 4.47:1 on #F2F0E5
        self.assertIn(
            "muted-surface",
            palette.failed_gates(bad_light_muted, SYNTH_WARM_DARK, model="semantic-ink"),
        )
        bad_dark_muted = {**SYNTH_WARM_DARK, "muted": "#6F6E69"}
        self.assertIn(
            "dark muted-surface",
            palette.failed_gates(SYNTH_WARM_LIGHT, bad_dark_muted, model="semantic-ink"),
        )

        # 4. control-edge < 3.0:1
        bad_edge = {**SYNTH_WARM_LIGHT, "control-edge": "#CECDC3"}
        failed_edge = palette.failed_gates(bad_edge, SYNTH_WARM_DARK, model="semantic-ink")
        for surf in ("canvas", "surface", "surface-raised"):
            self.assertIn(f"control-edge-{surf}", failed_edge)

        # 5. semantic text on wash < 4.5:1
        bad_wash = {**SYNTH_WARM_LIGHT, "info-wash": "#66A0C8"}
        self.assertIn(
            "info-text-wash",
            palette.failed_gates(bad_wash, SYNTH_WARM_DARK, model="semantic-ink"),
        )
        bad_dark_wash = {**SYNTH_WARM_DARK, "code-wash": "#5ABDAC"}
        self.assertIn(
            "dark code-text-wash",
            palette.failed_gates(SYNTH_WARM_LIGHT, bad_dark_wash, model="semantic-ink"),
        )

        # 6. border-subtle and subtle low contrast never fail
        faint_deco = {
            **SYNTH_WARM_LIGHT,
            "border-subtle": "#FAF8EE",
            "subtle": "#F6F4EA",
        }
        self.assertEqual(
            palette.failed_gates(faint_deco, SYNTH_WARM_DARK, model="semantic-ink"), []
        )


class CuratedSelectionTests(unittest.TestCase):
    def test_semantic_ink_rejects_hue_override_and_derive(self) -> None:
        spec = make_synth_spec()
        with self.assertRaises(ValueError) as ctx:
            palette.parse_override("hue:210", spec)
        msg = str(ctx.exception)
        self.assertIn("warm-paper", msg)
        self.assertIn("stone-split", msg)
        with self.assertRaises(ValueError):
            palette.derive(210, spec)

    def test_auto_selection_order_and_out_of_window_fallthrough(self) -> None:
        spec = make_synth_spec()
        # Explicit preset wins over signals and keywords
        explicit = palette.choose(
            spec,
            signal={"band": "light", "accents": [{"var": "--primary", "hue": 45, "C": 0.15, "hex": "#BC5215"}]},
            prompt="知识库",
            override="stone-split",
        )
        self.assertEqual(explicit["palette"], "stone-split")
        self.assertEqual(explicit["reason"], "explicit --palette stone-split")

        # High-chroma accent within match_degrees picks matching preset
        near = palette.choose(
            spec,
            signal={"band": "light", "accents": [{"var": "--primary", "hue": 230, "C": 0.18, "hex": "#275A8A"}]},
            prompt="知识库",
        )
        self.assertEqual(near["palette"], "stone-split")
        self.assertIn("--primary", near["reason"])

        # High-chroma accent OUTSIDE match_degrees does NOT derive or error; falls through to keywords
        far_with_kw = palette.choose(
            spec,
            signal={"band": "light", "accents": [{"var": "--primary", "hue": 140, "C": 0.18, "hex": "#2E8B57"}]},
            prompt="architecture gallery",
        )
        self.assertEqual(far_with_kw["palette"], "stone-split")
        self.assertIn("keywords", far_with_kw["reason"])
        self.assertTrue(any("140" in n for n in far_with_kw["notes"]))

        # Far accent with no keywords falls back to default
        far_default = palette.choose(
            spec,
            signal={"band": "light", "accents": [{"var": "--primary", "hue": 140, "C": 0.18, "hex": "#2E8B57"}]},
        )
        self.assertEqual(far_default["palette"], "warm-paper")
        self.assertIn("fallback", far_default["reason"])


class AntiCrossContaminationRenderTests(unittest.TestCase):
    def test_shared_default_hex_splits_cleanly_across_yaml_json_css_and_blocks(self) -> None:
        spec = make_synth_spec()
        tpl = make_synth_template()
        choice = palette.choose(spec, override="stone-split")
        rendered = palette.render(tpl, choice, spec)

        # 1. YAML frontmatter colors split cleanly (zero cross-contamination)
        fm_colors = parse_frontmatter_colors(rendered)
        self.assertEqual(fm_colors["ink"], "#1A1918")
        self.assertEqual(fm_colors["canvas-dark"], "#121110")
        self.assertEqual(fm_colors["on-accent-dark"], "#141311")
        self.assertEqual(fm_colors["canvas"], "#F7F5F0")
        self.assertEqual(fm_colors["on-accent"], "#FFFDF8")
        for role in palette.SEMANTIC_INK_ROLES:
            self.assertEqual(fm_colors[role], SYNTH_SPLIT_LIGHT[role], role)
            self.assertEqual(fm_colors[f"{role}-dark"], SYNTH_SPLIT_DARK[role], f"{role}-dark")

        # 2. JSON payload splits cleanly
        payload = palette.as_json("style:synth", choice, spec)
        self.assertEqual(payload["model"], "semantic-ink")
        self.assertEqual(payload["colors"]["ink"], "#1A1918")
        self.assertEqual(payload["dark"]["colors"]["canvas"], "#121110")
        self.assertEqual([r["from"] for r in payload["replacements"]], EXPECTED_SLOP_DEFAULTS)

        # 3. CSS export splits cleanly
        css = palette.format_css("style:synth", choice, spec)
        light_vars, media_vars, attr_vars = parse_css_vars(css)
        self.assertEqual(media_vars, attr_vars)
        self.assertEqual(light_vars["--color-ink"], "#1A1918")
        self.assertEqual(light_vars["--color-canvas"], "#F7F5F0")
        self.assertEqual(light_vars["--color-on-accent"], "#FFFDF8")
        self.assertEqual(attr_vars["--color-canvas"], "#121110")
        self.assertEqual(attr_vars["--color-on-accent"], "#141311")
        for role in palette.SEMANTIC_INK_ROLES:
            self.assertEqual(light_vars[f"--color-{role}"], SYNTH_SPLIT_LIGHT[role], role)
            self.assertEqual(attr_vars[f"--color-{role}"], SYNTH_SPLIT_DARK[role], f"dark {role}")

        # 4. Managed blocks reflect target preset without stale default hexes
        self.assertIn("`#1A1918`", rendered)
        self.assertIn("`#121110`", rendered)
        self.assertIn("`#FFFDF8`", rendered)
        self.assertIn("`#141311`", rendered)
        for slop_hex in EXPECTED_SLOP_DEFAULTS:
            self.assertIn(f"| `{slop_hex}` |", rendered)

        # 5. Re-rendering is idempotent and round-trips cleanly back to default
        self.assertEqual(palette.render(rendered, choice, spec), rendered)
        back = palette.render(rendered, palette.choose(spec, override="warm-paper"), spec)
        back_fm = parse_frontmatter_colors(back)
        self.assertEqual(back_fm["ink"], "#100F0F")
        self.assertEqual(back_fm["canvas-dark"], "#100F0F")

    def test_render_rejects_missing_frontmatter_key_or_unknown_block(self) -> None:
        spec = make_synth_spec()
        choice = palette.choose(spec, override="stone-split")
        missing_key_tpl = make_synth_template().replace('  ink-dark: "#CECDC3"\n', "")
        with self.assertRaises(ValueError):
            palette.render(missing_key_tpl, choice, spec)
        extra_block_tpl = make_synth_template() + "\n<!-- palette:begin bogus -->\nx\n<!-- palette:end bogus -->\n"
        with self.assertRaises(ValueError):
            palette.render(extra_block_tpl, choice, spec)


class TwoModelThreeFormatCliMatrixTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _call_show_colourway(
        self, entry: dict, spec: dict, fmt: str, palette_arg: str | None = None
    ) -> tuple[int, str, str]:
        args = argparse.Namespace(
            root=self.root, prompt=None, palette=palette_arg, format=fmt
        )
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = dc.show_colourway(entry, spec, args)
        return code, out.getvalue(), err.getvalue()

    def test_airy_glass_css_pass_and_fail_contract(self) -> None:
        entry = next(e for e in dc.load_index()["entries"] if e["id"] == "style:airy-glass")
        code, out, err = self._call_show_colourway(entry, AIRY_SPEC, "css", "mint")
        self.assertEqual(code, 0, err)
        self.assertEqual(err, "")
        self.assertIn("entry=style:airy-glass", out)
        self.assertIn("palette=mint", out)
        # airy-glass CSS must NOT include the 10-item semantic-ink AI replacement table
        self.assertNotIn("#6366F1", out)
        self.assertNotIn("AI-slop", out)
        light_vars, media_vars, attr_vars = parse_css_vars(out)
        self.assertEqual(media_vars, attr_vars)
        self.assertEqual(light_vars["--color-input"], "#187A56")
        self.assertEqual(attr_vars["--color-input"], "#5FD6A8")

        # Fail path for airy-glass --format css: stdout STRICTLY empty, stderr full diagnostics
        weak = copy.deepcopy(AIRY_SPEC)
        weak["presets"]["sky"]["dark"]["input"] = "#3F8F70"
        code, out, err = self._call_show_colourway(entry, weak, "css", "sky")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("dark input-solid", err)
        self.assertIn("3.96:1", err)
        self.assertIn(">= 4.5:1", err)

        # Subprocess CLI verification for --format css flag parsing
        proc = subprocess.run(
            [
                sys.executable,
                str(CLI),
                "palette",
                "style:airy-glass",
                "--root",
                str(self.root),
                "--palette",
                "mint",
                "--format",
                "css",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stderr, "")
        self.assertIn(":root {", proc.stdout)
        self.assertIn(':root[data-theme="dark"] {', proc.stdout)

    def test_semantic_ink_three_formats_pass_and_fail_contract(self) -> None:
        spec = make_synth_spec()
        entry = {"id": "style:synth-ink", "path": "styles/synth-ink.md", "source": "first-party"}

        # PASS: text, json, css
        for fmt in ("text", "json", "css"):
            code, out, err = self._call_show_colourway(entry, spec, fmt, "stone-split")
            self.assertEqual(code, 0, f"{fmt}: {err}")
            self.assertEqual(err, "", fmt)
            if fmt == "text":
                self.assertIn("entry: style:synth-ink", out)
                self.assertIn("palette: stone-split", out)
                self.assertIn("replacements:", out)
                self.assertNotIn("FAIL", out)
            elif fmt == "json":
                data = json.loads(out)
                self.assertEqual(data["model"], "semantic-ink")
                self.assertEqual(data["palette"], "stone-split")
                self.assertEqual(len(data["replacements"]), 10)
                self.assertTrue(
                    all(r["pass"] in (True, None) for r in [*data["contrast"], *data["dark"]["contrast"]])
                )
            else:
                self.assertIn("entry=style:synth-ink", out)
                self.assertIn("palette=stone-split", out)
                for slop_hex in EXPECTED_SLOP_DEFAULTS:
                    self.assertIn(slop_hex, out)
                light_vars, media_vars, attr_vars = parse_css_vars(out)
                self.assertEqual(media_vars, attr_vars)
                self.assertEqual(light_vars["--color-ink"], "#1A1918")
                self.assertEqual(attr_vars["--color-canvas"], "#121110")

        # FAIL: break dark on-accent vs danger-fill AND light muted on surface
        weak = copy.deepcopy(spec)
        weak["presets"]["stone-split"]["light"]["muted"] = "#A09A90"
        weak["presets"]["stone-split"]["dark"]["danger-fill"] = "#5A1E1B"

        # text fail -> diagnostic stdout + stderr failed IDs + exit 1
        code, out, err = self._call_show_colourway(entry, weak, "text", "stone-split")
        self.assertEqual(code, 1)
        self.assertIn("FAIL", out)
        self.assertIn("muted-surface", err)
        self.assertIn("dark on-accent-danger-fill", err)

        # json fail -> diagnostic JSON stdout + stderr failed IDs + exit 1
        code, out, err = self._call_show_colourway(entry, weak, "json", "stone-split")
        self.assertEqual(code, 1)
        data = json.loads(out)
        self.assertTrue(any(r["id"] == "muted-surface" and r["pass"] is False for r in data["contrast"]))
        self.assertTrue(
            any(r["id"] == "on-accent-danger-fill" and r["pass"] is False for r in data["dark"]["contrast"])
        )
        self.assertIn("muted-surface", err)
        self.assertIn("dark on-accent-danger-fill", err)

        # css fail -> stdout STRICTLY EMPTY, stderr full diagnostics with ratio & min, exit 1
        code, out, err = self._call_show_colourway(entry, weak, "css", "stone-split")
        self.assertEqual(code, 1)
        self.assertEqual(out, "")
        self.assertIn("muted-surface", err)
        self.assertIn("dark on-accent-danger-fill", err)
        self.assertIn(">= 4.5:1", err)

    def test_semantic_ink_cli_hue_override_exits_2_and_apply_fail_keeps_existing_design_md(self) -> None:
        spec = make_synth_spec()
        entry = {"id": "style:synth-ink", "path": "styles/synth-ink.md", "source": "first-party"}
        existing = self.root / "design.md"
        existing.write_bytes(b"keep-me\n")

        # colourway_spec rejects hue:210 with exit 2 and lists available presets
        orig_load = palette.load_palettes
        try:
            palette.load_palettes = lambda path=None: {"style:synth-ink": spec}
            args = argparse.Namespace(
                command="apply", palette="hue:210", prompt=None
            )
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                got_spec, code = dc.colourway_spec(entry, args)
            self.assertEqual(code, 2)
            self.assertIsNone(got_spec)
            self.assertEqual(out.getvalue(), "")
            self.assertIn("warm-paper", err.getvalue())
            self.assertIn("stone-split", err.getvalue())
        finally:
            palette.load_palettes = orig_load

        # apply with failing semantic-ink gate exits 1, writes nothing, does not rename existing even with --force
        weak = copy.deepcopy(spec)
        weak["presets"]["stone-split"]["dark"]["control-edge"] = "#302E2B"
        with tempfile.TemporaryDirectory() as cat_tmp:
            cat = Path(cat_tmp)
            (cat / "styles").mkdir()
            (cat / "styles" / "synth-ink.md").write_text(make_synth_template(), encoding="utf-8")
            orig_cat = dc.CATALOG
            try:
                dc.CATALOG = cat
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = dc.apply(
                        {"sources": {}}, entry, self.root, True, spec=weak, override="stone-split"
                    )
                self.assertEqual(code, 1)
                self.assertEqual(out.getvalue(), "")
                self.assertIn("dark control-edge-surface-raised", err.getvalue())
                self.assertEqual([p.name for p in self.root.iterdir()], ["design.md"])
                self.assertEqual(existing.read_bytes(), b"keep-me\n")

                # Passing apply with --force backs up existing and writes rendered DESIGN.md
                out_ok, err_ok = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out_ok), contextlib.redirect_stderr(err_ok):
                    code_ok = dc.apply(
                        {"sources": {}}, entry, self.root, True, spec=spec, override="stone-split"
                    )
                self.assertEqual(code_ok, 0, err_ok.getvalue())
                self.assertEqual(err_ok.getvalue(), "")
                self.assertIn("palette: stone-split (explicit --palette stone-split)", out_ok.getvalue())
                written = (self.root / "DESIGN.md").read_text(encoding="utf-8")
                self.assertIn("<!-- design-atlas: entry=style:synth-ink; source=first-party; license=MIT -->", written)
                self.assertIn("<!-- palette: stone-split; reason: explicit --palette stone-split -->", written)
                fm_colors = parse_frontmatter_colors(written)
                self.assertEqual(fm_colors["ink"], "#1A1918")
                self.assertEqual(fm_colors["canvas-dark"], "#121110")
            finally:
                dc.CATALOG = orig_cat


if __name__ == "__main__":
    unittest.main()
