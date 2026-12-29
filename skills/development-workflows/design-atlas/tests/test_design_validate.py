#!/usr/bin/env python3
"""Tests for DESIGN.md contract parser, CSS token scanner, and validate CLI."""

from __future__ import annotations

import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_ROOT / "scripts"
CATALOG = SKILL_ROOT / "assets" / "catalog"
CLI = SCRIPTS / "design_catalog.py"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import design_catalog as dc  # noqa: E402
import design_doc as dd  # noqa: E402


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def write_utf8(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


MINIMAL_VALID_DESIGN = """\
---
version: alpha
name: Clean Example
status: verified
omitted: []
colors:
  primary: "#1d4ed8"
  on-primary: "#ffffff"
  canvas: "#ffffff"
  ink: "#111827"
rounded:
  md: 8px
spacing:
  md: 16px
typography:
  body:
    fontFamily: "Inter, sans-serif"
    fontSize: 16px
components:
  button-primary:
    backgroundColor: "{colors.primary}"
    textColor: "{colors.on-primary}"
---

## Overview

Primary CTA uses {colors.primary} with {component.button-primary} and {rounded.md} radius.
"""


class CssTokenScannerTests(unittest.TestCase):
    def test_strip_css_comments_preserves_strings(self) -> None:
        css = (
            "/* top comment */\n"
            ":root {\n"
            '  --font-display: "Inter /* keep */", sans-serif; /* trailing */\n'
            "  /* --ignored: #000; */\n"
            "  --color-primary: #2563eb;\n"
            "}\n"
        )
        stripped = dc.strip_css_comments(css)
        self.assertNotIn("top comment", stripped)
        self.assertNotIn("--ignored", stripped)
        self.assertIn('"Inter /* keep */"', stripped)
        self.assertIn("--color-primary: #2563eb;", stripped)

    def test_dark_token_blocks_extracts_all_dark_selectors(self) -> None:
        css = """
        :root {
          --color-canvas: #ffffff;
          --color-ink: #111111;
        }
        .dark {
          /* --color-canvas: #ff0000; */
          --color-canvas: #0f1115;
          --color-ink: #f3f4f6;
        }
        [data-theme="dark"] {
          --color-surface: #181a20;
        }
        [data-theme='dark'] {
          --color-primary: #60a5fa;
        }
        @media (prefers-color-scheme: dark) {
          :root {
            --color-muted: #9ca3af;
          }
          .light {
            --color-muted: #4b5563;
          }
        }
        """
        dark = dc.dark_token_blocks(css)
        self.assertEqual(dark["--color-canvas"], "#0f1115")
        self.assertEqual(dark["--color-ink"], "#f3f4f6")
        self.assertEqual(dark["--color-surface"], "#181a20")
        self.assertEqual(dark["--color-primary"], "#60a5fa")
        self.assertEqual(dark["--color-muted"], "#9ca3af")

    def test_token_blocks_strips_comments_ignores_dark_media_and_reads_light_data_theme(self) -> None:
        css = """
        @media (prefers-color-scheme: dark) {
          :root {
            --color-canvas: #0f172a;
            --color-dark-only: #1e293b;
          }
        }
        [data-theme="dark"] {
          --color-canvas: #111827;
        }
        [data-theme='dark'] {
          --color-surface: #1f2937;
        }
        .dark {
          --color-ink: #f8fafc;
        }
        :root {
          /* --color-canvas: #000000; */
          --color-canvas: #ffffff;
          --color-ink: #111827;
        }
        [data-theme="light"] {
          --color-surface: #faf9f5;
        }
        [data-theme='light'] {
          --color-primary: #1d4ed8;
        }
        [data-theme] {
          --color-border: #e5e7eb;
        }
        """
        props = dc.token_blocks(css)
        self.assertEqual(props["--color-canvas"], "#ffffff")
        self.assertEqual(props["--color-ink"], "#111827")
        self.assertEqual(props["--color-surface"], "#faf9f5")
        self.assertEqual(props["--color-primary"], "#1d4ed8")
        self.assertEqual(props["--color-border"], "#e5e7eb")
        self.assertNotIn("--color-dark-only", props)

        light_only_css = '[data-theme="light"] {\n  --color-canvas: #faf9f5;\n}\n'
        self.assertEqual(dc.token_blocks(light_only_css), {"--color-canvas": "#faf9f5"})

        comment_only_css = ":root {\n  /* --color-canvas: #000000; */\n}\n"
        self.assertEqual(dc.token_blocks(comment_only_css), {})

    def test_scan_css_tokens_tracks_sources_and_preserves_signals_contract(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_utf8(
                root / "src" / "styles" / "tokens.css",
                '@import "tailwindcss";\n'
                ":root {\n"
                "  --color-canvas: #faf9f5;\n"
                "  --color-primary: #cc785c;\n"
                "  --font-body: Inter, sans-serif;\n"
                "}\n"
                ".dark {\n"
                "  --color-canvas: #141413;\n"
                "}\n",
            )
            scan = dc.scan_css_tokens(root)
            self.assertEqual(scan["files"], ["src/styles/tokens.css"])
            self.assertTrue(scan["tailwind"])
            self.assertEqual(scan["props"]["--color-canvas"], "#faf9f5")
            self.assertEqual(scan["sources"]["--color-canvas"], "src/styles/tokens.css")
            self.assertEqual(scan["dark_props"]["--color-canvas"], "#141413")
            self.assertEqual(scan["dark_sources"]["--color-canvas"], "src/styles/tokens.css")
            self.assertEqual(scan["notes"], [])

            signals = dc.collect_signals(root)
            self.assertEqual(
                set(signals.keys()),
                {
                    "root",
                    "project",
                    "dependency_hints",
                    "frameworks",
                    "palette",
                    "fonts",
                    "tailwind",
                    "design_md",
                    "notes",
                },
            )
            self.assertTrue(signals["tailwind"])
            self.assertEqual(signals["palette"]["paper_var"], "--color-canvas")
            self.assertEqual(signals["fonts"], ["Inter, sans-serif"])


class YamlParserAndMaskingTests(unittest.TestCase):
    def test_constants_exported(self) -> None:
        # The 1.0.0 list in ADR-0003 remains the prefix under ADR-0015 (#231).
        self.assertEqual(
            dd.COMPANION_MODULES,
            ("routes", "components", "icons", "motion", "interaction", "effects", "shaders", "scenes"),
        )
        self.assertEqual(dd.VALID_STATUSES, ("seed", "draft", "verified"))
        for mod in ("3d", "scene", "shader", "lighting", "webgl", "three", "threejs"):
            self.assertIn(mod, dd.OUT_OF_SCOPE_3D_MODULES)
        for mod in ("effects", "scenes", "shaders"):
            self.assertNotIn(mod, dd.OUT_OF_SCOPE_3D_MODULES)

    def test_split_frontmatter_bom_crlf_legacy_and_unterminated(self) -> None:
        fm, body, body_line = dd.split_frontmatter("\ufeff---\r\nname: Demo\r\n---\r\n# Hi\r\n")
        self.assertEqual(fm, "name: Demo")
        self.assertEqual(body, "# Hi\n")
        self.assertEqual(body_line, 4)

        fm_legacy, body_legacy, line_legacy = dd.split_frontmatter("# Legacy doc\r\nBody\r\n")
        self.assertIsNone(fm_legacy)
        self.assertEqual(body_legacy, "# Legacy doc\nBody\n")
        self.assertEqual(line_legacy, 1)

        with self.assertRaises(dd.YamlParseError) as ctx:
            dd.split_frontmatter("---\nname: Unterminated\n")
        self.assertEqual(ctx.exception.line, 1)

    def test_parse_yaml_features_and_line_map(self) -> None:
        fm_text = (
            'name: "Demo \\"Spec\\""  # inline comment\n'
            "quote: 'It''s fine'\n"
            "plain_apostrophe: Anthropic's Claude\n"
            "literal: |\n"
            "  line one\n"
            "  line two\n"
            "folded: >-\n"
            "  first part\n"
            "  second part\n"
            "keep: |+\n"
            "  kept\n"
            "\n"
            "omitted:\n"
            "- dark-mode\n"
            "- icons\n"
            "nested_seq:\n"
            "  - a\n"
            "  - b\n"
            "flow_list: [\"one\", 'two', 3, true, null]\n"
            "flow_map: {alpha: 1, beta: [2, 3], gamma: \"#fff\"}\n"
            "colors:\n"
            '  primary: "#0070d5" # DJI Blue\n'
        )
        data, line_map = dd.parse_yaml_frontmatter(fm_text, start_line=2)
        assert isinstance(data, dict)
        self.assertEqual(data["name"], 'Demo "Spec"')
        self.assertEqual(data["quote"], "It's fine")
        self.assertEqual(data["plain_apostrophe"], "Anthropic's Claude")
        self.assertEqual(data["literal"], "line one\nline two\n")
        self.assertEqual(data["folded"], "first part second part")
        self.assertEqual(data["keep"], "kept\n\n")
        self.assertEqual(data["omitted"], ["dark-mode", "icons"])
        self.assertEqual(data["nested_seq"], ["a", "b"])
        self.assertEqual(data["flow_list"], ["one", "two", 3, True, None])
        self.assertEqual(data["flow_map"], {"alpha": 1, "beta": [2, 3], "gamma": "#fff"})
        self.assertEqual(data["colors"], {"primary": "#0070d5"})
        self.assertEqual(line_map["name"], 2)
        self.assertEqual(line_map["colors"], 22)
        self.assertEqual(line_map["colors.primary"], 23)

    def test_parse_yaml_rejects_malformed_inputs(self) -> None:
        bad_cases = [
            ("tabs", "colors:\n\tprimary: \"#fff\""),
            ("unclosed double quote", 'name: "unclosed'),
            ("unclosed single quote", "name: 'unclosed"),
            ("unclosed flow list", "keywords: [a, b"),
            ("unclosed flow map", "meta: {a: 1"),
            ("malformed flow map", "meta: {a 1}"),
            ("missing flow comma", 'keywords: ["a" "b"]'),
            ("non-mapping line", "name: ok\njust_bare_text"),
            ("invalid dedent", "colors:\n    primary: \"#fff\"\n  bad: \"#000\""),
        ]
        for label, sample in bad_cases:
            with self.subTest(label=label):
                with self.assertRaises(dd.YamlParseError) as ctx:
                    dd.parse_yaml_frontmatter(sample, start_line=2)
                self.assertGreaterEqual(ctx.exception.line, 2)

    def test_mask_code_and_html_comments_preserve_line_numbers(self) -> None:
        body = (
            "Line 1 `{colors.bogus}` keep\n"
            "```css\n"
            "/* @../escape.md */\n"
            "color: {colors.bogus};\n"
            "```\n"
            "~~~~md\n"
            "```\n"
            "<placeholder> 高级感\n"
            "~~~~\n"
            "<!--\n"
            "multi-line comment @/etc/passwd.md {colors.bogus}\n"
            "-->\n"
            "Final visible line\n"
        )
        masked = dd.mask_html_comments(dd.mask_markdown_code(body))
        self.assertEqual(len(masked.split("\n")), len(body.split("\n")))
        self.assertNotIn("{colors.bogus}", masked)
        self.assertNotIn("@../escape.md", masked)
        self.assertNotIn("@/etc/passwd.md", masked)
        self.assertNotIn("<placeholder>", masked)
        self.assertNotIn("高级感", masked)
        self.assertEqual(masked.split("\n")[12], "Final visible line")


class CatalogCompatibilityTests(unittest.TestCase):
    def test_all_207_catalog_entries_pass_default_validate_with_zero_new_typography_warns(self) -> None:
        index = dc.load_index()
        all_items = dc.enrich(index)
        visible_items = dc.visible(all_items, False)
        superseded_ids = [item["id"] for item in all_items if item.get("superseded_by")]
        self.assertEqual(len(visible_items), 206)
        self.assertEqual(len(all_items), 207)
        self.assertEqual(superseded_ids, ["style:riso"])
        palettes = dc.colourway.load_palettes()

        new_warn_rules = {
            "typography-fixed-line-height",
            "typography-scale-inversion",
            "typography-body-floor",
            "translucent-contrast-below-aa",
            "ambiguous-hex-alpha",
        }
        results_by_id: dict[str, dict] = {}
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for item in all_items:
                entry_dir = base / item["id"].replace(":", "_")
                entry_dir.mkdir()
                with contextlib.redirect_stdout(io.StringIO()):
                    rc = dc.apply(
                        index,
                        item,
                        entry_dir,
                        force=True,
                        spec=palettes.get(item["id"]),
                    )
                self.assertEqual(rc, 0, f"apply failed for {item['id']}")
                res = dd.validate_design_file(
                    entry_dir / "DESIGN.md", root=entry_dir, catalog_dir=CATALOG
                )
                self.assertTrue(
                    res["ok"],
                    f"{item['id']} failed default validate: {res['errors']}",
                )
                self.assertEqual(res["summary"]["errors"], 0, item["id"])
                new_warns = [w for w in res["warnings"] if w["rule"] in new_warn_rules]
                self.assertEqual(
                    new_warns,
                    [],
                    f"{item['id']} triggered unexpected new WARN(s): {new_warns}",
                )
                results_by_id[item["id"]] = res

        self.assertIn("style:riso", results_by_id)
        self.assertIn("style:native-glass", results_by_id)
        self.assertIn("brand:nintendo-2001", results_by_id)
        self.assertIn("brand:vercel", results_by_id)

        mistral_result = results_by_id["brand:mistral.ai"]
        upstream_warns = [
            w for w in mistral_result["warnings"] if w["rule"] == "upstream-token-ref"
        ]
        self.assertTrue(upstream_warns, "brand:mistral.ai should warn upstream-token-ref")
        self.assertTrue(
            all(w["ref"] == "{colors.cream-soft}" for w in upstream_warns)
        )

        claude_result = results_by_id["brand:claude"]
        claude_contrast = [
            w
            for w in claude_result["warnings"]
            if w["rule"] == "contrast-below-aa"
            and w["fg"] == "on-primary"
            and w["bg"] == "primary"
        ]
        self.assertEqual(len(claude_contrast), 1)
        self.assertAlmostEqual(claude_contrast[0]["ratio"], 3.28, places=2)

        apple_result = results_by_id["brand:apple"]
        apple_off_grid = [
            w for w in apple_result["warnings"] if w["rule"] == "spacing-off-grid"
        ]
        self.assertEqual(
            apple_off_grid,
            [],
            f"brand:apple upstream spacing should be exempt: {apple_off_grid}",
        )

    def test_air_bloom_all_ten_presets_and_auto_pick_exempt_then_tamper_invalidates(self) -> None:
        spec = dc.colourway.load_palettes()["style:air-bloom"]
        presets = list(spec["presets"].keys())
        self.assertEqual(len(presets), 10)
        new_rules = {"translucent-contrast-below-aa", "ambiguous-hex-alpha"}

        # 1. All 10 presets pass default AND --strict validate with 0 errors and 0 new warnings
        for preset in presets:
            with self.subTest(preset=preset), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                ap = run_cli("apply", "style:air-bloom", "--root", str(root), "--palette", preset)
                self.assertEqual(ap.returncode, 0, ap.stderr)
                vp = run_cli("validate", "--root", str(root), "--format", "json")
                self.assertEqual(vp.returncode, 0, vp.stdout + vp.stderr)
                data = json.loads(vp.stdout)
                self.assertEqual(data["summary"]["errors"], 0)
                self.assertEqual(
                    [w for w in data["warnings"] if w["rule"] in new_rules],
                    [],
                )
                sp = run_cli("validate", "--root", str(root), "--strict", "--format", "json")
                self.assertEqual(sp.returncode, 0, sp.stdout + sp.stderr)

        # 2. apply auto-pick (CSS signal + prompt keyword) passes with 0 errors and 0 new warnings
        with tempfile.TemporaryDirectory() as tmp:
            root_prompt = Path(tmp) / "prompt-auto"
            root_prompt.mkdir()
            ap_prompt = run_cli(
                "apply",
                "style:air-bloom",
                "--root",
                str(root_prompt),
                "--prompt",
                "打造一个抹茶茶室官网",
            )
            self.assertEqual(ap_prompt.returncode, 0, ap_prompt.stderr)
            self.assertIn("matcha-dew", ap_prompt.stdout)
            vp_prompt = run_cli("validate", "--root", str(root_prompt), "--strict", "--format", "json")
            self.assertEqual(vp_prompt.returncode, 0, vp_prompt.stdout + vp_prompt.stderr)
            self.assertEqual(json.loads(vp_prompt.stdout)["diagnostics"], [])

            root = Path(tmp) / "signal-auto"
            root.mkdir()
            write_utf8(
                root / "tokens.css",
                ":root { --color-primary: #3B7CF6; }\n",
            )
            ap_auto = run_cli("apply", "style:air-bloom", "--root", str(root))
            self.assertEqual(ap_auto.returncode, 0, ap_auto.stderr)
            vp_auto = run_cli("validate", "--root", str(root), "--strict", "--format", "json")
            self.assertEqual(vp_auto.returncode, 0, vp_auto.stdout + vp_auto.stderr)
            auto_data = json.loads(vp_auto.stdout)
            self.assertEqual(auto_data["diagnostics"], [])

            design_path = root / "DESIGN.md"
            original = design_path.read_text(encoding="utf-8")

            # 3. Tamper ONLY foreground (muted) -> paired exemption fails for (muted, surface) only
            self.assertIn('  muted: "#4A5666"\n', original)
            fg_tampered = original.replace('  muted: "#4A5666"\n', '  muted: "#64748B"\n', 1)
            write_utf8(design_path, fg_tampered)
            p_fg = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(p_fg.returncode, 0, p_fg.stderr)
            fg_hits = [
                w
                for w in json.loads(p_fg.stdout)["warnings"]
                if w["rule"] == "translucent-contrast-below-aa"
            ]
            self.assertEqual({(w["fg"], w["bg"]) for w in fg_hits}, {("muted", "surface")})
            p_fg_strict = run_cli("validate", "--root", str(root), "--strict", "--format", "json")
            self.assertEqual(p_fg_strict.returncode, 1)

            # 4. Tamper ONLY background (surface alpha 0.78 -> 0.65, and sub-0.01 tweak 0.78 -> 0.776)
            self.assertIn('  surface: "rgba(255,255,255,0.78)"\n', original)
            for tweaked in ("rgba(255,255,255,0.65)", "rgba(255,255,255,0.776)"):
                with self.subTest(bg_tamper=tweaked):
                    bg_tampered = original.replace(
                        '  surface: "rgba(255,255,255,0.78)"\n',
                        f'  surface: "{tweaked}"\n',
                        1,
                    )
                    write_utf8(design_path, bg_tampered)
                    p_bg = run_cli("validate", "--root", str(root), "--format", "json")
                    self.assertEqual(p_bg.returncode, 0, p_bg.stderr)
                    bg_hits = [
                        w
                        for w in json.loads(p_bg.stdout)["warnings"]
                        if w["rule"] == "translucent-contrast-below-aa"
                    ]
                    self.assertEqual({(w["fg"], w["bg"]) for w in bg_hits}, {("muted", "surface")})
                    self.assertEqual(bg_hits[0]["worst_backdrop"], "#000000")

            # 5. Missing provenance -> exemption fails for both light and dark muted/surface pairs
            no_prov = re.sub(r"<!--\s*design-atlas:[^>]*-->\n?", "", original)
            write_utf8(design_path, no_prov)
            p_no_prov = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(p_no_prov.returncode, 0, p_no_prov.stderr)
            np_hits = [
                w
                for w in json.loads(p_no_prov.stdout)["warnings"]
                if w["rule"] == "translucent-contrast-below-aa"
            ]
            self.assertEqual(
                {(w["fg"], w["bg"]) for w in np_hits},
                {("muted", "surface"), ("muted-dark", "surface-dark")},
            )

            # 6. Invalid provenance entry or forged source -> exemption fails
            for label, bad_text in (
                (
                    "unknown-entry",
                    original.replace("entry=style:air-bloom;", "entry=style:nonexistent;", 1),
                ),
                (
                    "forged-source",
                    original.replace("source=first-party;", "source=fake-org/repo@1234567;", 1),
                ),
                (
                    "invalid-palette",
                    re.sub(
                        r"<!--\s*palette:\s+[^;]+;",
                        "<!-- palette: bogus-preset;",
                        original,
                        count=1,
                    ),
                ),
                (
                    "disallowed-hue-palette",
                    re.sub(
                        r"<!--\s*palette:\s+[^;]+;",
                        "<!-- palette: hue:185;",
                        original,
                        count=1,
                    ),
                ),
                (
                    "auto-palette-comment",
                    re.sub(
                        r"<!--\s*palette:\s+[^;]+;",
                        "<!-- palette: auto;",
                        original,
                        count=1,
                    ),
                ),
            ):
                with self.subTest(invalid_case=label):
                    write_utf8(design_path, bad_text)
                    p_inv = run_cli("validate", "--root", str(root), "--format", "json")
                    self.assertEqual(p_inv.returncode, 0, p_inv.stderr)
                    inv_hits = [
                        w
                        for w in json.loads(p_inv.stdout)["warnings"]
                        if w["rule"] == "translucent-contrast-below-aa"
                    ]
                    self.assertEqual(
                        {(w["fg"], w["bg"]) for w in inv_hits},
                        {("muted", "surface"), ("muted-dark", "surface-dark")},
                        f"{label} should invalidate baseline exemption",
                    )

    def test_upstream_typography_exemption_invalidated_on_single_token_mutation_and_strict(self) -> None:
        # 1. Upstream fixed lineHeight (brand:vercel) exempt verbatim, flagged when mutated
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            apply_proc = run_cli("apply", "brand:vercel", "--root", str(root))
            self.assertEqual(apply_proc.returncode, 0, apply_proc.stderr)

            default_proc = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(default_proc.returncode, 0, default_proc.stderr)
            default_data = json.loads(default_proc.stdout)
            self.assertEqual(default_data["summary"]["errors"], 0)
            self.assertEqual(
                [w for w in default_data["warnings"] if w["rule"] == "typography-fixed-line-height"],
                [],
            )

            design_path = root / "DESIGN.md"
            original = design_path.read_text(encoding="utf-8")
            target_block = (
                "  body-md:\n"
                "    fontFamily: Geist, Inter, system-ui, -apple-system, sans-serif\n"
                "    fontSize: 16px\n"
                "    fontWeight: 400\n"
                "    lineHeight: 24px\n"
            )
            mutated_block = (
                "  body-md:\n"
                "    fontFamily: Geist, Inter, system-ui, -apple-system, sans-serif\n"
                "    fontSize: 16px\n"
                "    fontWeight: 400\n"
                "    lineHeight: 26px\n"
            )
            self.assertIn(target_block, original)
            mutated = original.replace(target_block, mutated_block, 1)
            write_utf8(design_path, mutated)

            warn_proc = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(warn_proc.returncode, 0, warn_proc.stderr)
            warn_data = json.loads(warn_proc.stdout)
            fixed_hits = [
                w for w in warn_data["warnings"] if w["rule"] == "typography-fixed-line-height"
            ]
            self.assertEqual(len(fixed_hits), 1, fixed_hits)
            self.assertEqual(fixed_hits[0]["token"], "typography.body-md.lineHeight")
            self.assertEqual(fixed_hits[0]["value"], "26px")

            strict_proc = run_cli("validate", "--root", str(root), "--strict", "--format", "json")
            self.assertEqual(strict_proc.returncode, 1)
            strict_data = json.loads(strict_proc.stdout)
            self.assertEqual(
                [e["token"] for e in strict_data["errors"] if e["rule"] == "typography-fixed-line-height"],
                ["typography.body-md.lineHeight"],
            )

        # 2. Upstream < 14px body (brand:nintendo-2001) exempt verbatim, flagged when mutated
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            apply_proc = run_cli("apply", "brand:nintendo-2001", "--root", str(root))
            self.assertEqual(apply_proc.returncode, 0, apply_proc.stderr)

            default_proc = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(default_proc.returncode, 0, default_proc.stderr)
            default_data = json.loads(default_proc.stdout)
            self.assertEqual(
                [w for w in default_data["warnings"] if w["rule"] == "typography-body-floor"],
                [],
            )

            design_path = root / "DESIGN.md"
            original = design_path.read_text(encoding="utf-8")
            target_block = "  body:\n    fontFamily: Arial\n    fontSize: 12px\n"
            mutated_block = "  body:\n    fontFamily: Arial\n    fontSize: 11px\n"
            self.assertIn(target_block, original)
            write_utf8(design_path, original.replace(target_block, mutated_block, 1))

            warn_proc = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(warn_proc.returncode, 0, warn_proc.stderr)
            warn_data = json.loads(warn_proc.stdout)
            floor_hits = [w for w in warn_data["warnings"] if w["rule"] == "typography-body-floor"]
            self.assertEqual(len(floor_hits), 1, floor_hits)
            self.assertEqual(floor_hits[0]["token"], "typography.body.fontSize")
            self.assertEqual(floor_hits[0]["value"], "11px")
            self.assertEqual(floor_hits[0]["px"], 11)

            strict_proc = run_cli("validate", "--root", str(root), "--strict", "--format", "json")
            self.assertEqual(strict_proc.returncode, 1)
            strict_data = json.loads(strict_proc.stdout)
            self.assertTrue(
                any(
                    e["rule"] == "typography-body-floor" and e["token"] == "typography.body.fontSize"
                    for e in strict_data["errors"]
                )
            )

        # 3. First-party desktop entry (style:native-glass 13px body) exempt verbatim, flagged when mutated
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            apply_proc = run_cli("apply", "style:native-glass", "--root", str(root))
            self.assertEqual(apply_proc.returncode, 0, apply_proc.stderr)

            clean_strict = run_cli("validate", "--root", str(root), "--strict", "--format", "json")
            self.assertEqual(clean_strict.returncode, 0, clean_strict.stdout + clean_strict.stderr)

            design_path = root / "DESIGN.md"
            original = design_path.read_text(encoding="utf-8")
            self.assertIn("  body:\n", original)
            mutated = original.replace("    fontSize: 13px\n", "    fontSize: 11px\n", 1)
            self.assertNotEqual(mutated, original)
            write_utf8(design_path, mutated)

            warn_proc = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(warn_proc.returncode, 0, warn_proc.stderr)
            warn_data = json.loads(warn_proc.stdout)
            self.assertEqual(
                [w["token"] for w in warn_data["warnings"] if w["rule"] == "typography-body-floor"],
                ["typography.body.fontSize"],
            )

            strict_proc = run_cli("validate", "--root", str(root), "--strict", "--format", "json")
            self.assertEqual(strict_proc.returncode, 1)
            strict_data = json.loads(strict_proc.stdout)
            self.assertTrue(any(e["rule"] == "typography-body-floor" for e in strict_data["errors"]))

    def test_apple_upstream_spacing_exempt_then_flags_user_edits_and_strict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            apply_proc = run_cli("apply", "brand:apple", "--root", str(root))
            self.assertEqual(apply_proc.returncode, 0, apply_proc.stderr)

            default_proc = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(default_proc.returncode, 0, default_proc.stderr)
            default_data = json.loads(default_proc.stdout)
            self.assertEqual(default_data["summary"]["errors"], 0)
            self.assertEqual(
                [w for w in default_data["warnings"] if w["rule"] == "spacing-off-grid"],
                [],
            )

            design_path = root / "DESIGN.md"
            original = design_path.read_text(encoding="utf-8")
            self.assertIn("  md: 17px\n", original)
            mutated = original.replace("  md: 17px\n", "  md: 19px\n  card: 13px\n", 1)
            write_utf8(design_path, mutated)

            lines = mutated.splitlines()
            md_line = lines.index("  md: 19px") + 1
            card_line = lines.index("  card: 13px") + 1

            warn_proc = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(warn_proc.returncode, 0, warn_proc.stderr)
            warn_data = json.loads(warn_proc.stdout)
            off_grid = {
                w["token"]: w
                for w in warn_data["warnings"]
                if w["rule"] == "spacing-off-grid"
            }
            self.assertEqual(set(off_grid.keys()), {"spacing.md", "spacing.card"})
            self.assertEqual(off_grid["spacing.md"]["line"], md_line)
            self.assertEqual(off_grid["spacing.md"]["value"], "19px")
            self.assertEqual(off_grid["spacing.md"]["px"], 19)
            self.assertEqual(off_grid["spacing.card"]["line"], card_line)
            self.assertEqual(off_grid["spacing.card"]["value"], "13px")
            self.assertEqual(off_grid["spacing.card"]["px"], 13)

            strict_proc = run_cli("validate", "--root", str(root), "--strict", "--format", "json")
            self.assertEqual(strict_proc.returncode, 1)
            strict_data = json.loads(strict_proc.stdout)
            strict_tokens = {
                e["token"]
                for e in strict_data["errors"]
                if e["rule"] == "spacing-off-grid"
            }
            self.assertEqual(strict_tokens, {"spacing.md", "spacing.card"})

    def test_mistral_user_introduced_dangling_ref_is_error_and_strict_escalates_upstream(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            apply_proc = run_cli("apply", "brand:mistral.ai", "--root", str(root))
            self.assertEqual(apply_proc.returncode, 0, apply_proc.stderr)

            default_proc = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(default_proc.returncode, 0, default_proc.stderr)
            default_data = json.loads(default_proc.stdout)
            self.assertEqual(default_data["summary"]["errors"], 0)
            self.assertTrue(
                any(w["rule"] == "upstream-token-ref" for w in default_data["warnings"])
            )

            strict_proc = run_cli("validate", "--root", str(root), "--strict", "--format", "json")
            self.assertEqual(strict_proc.returncode, 1)
            strict_data = json.loads(strict_proc.stdout)
            self.assertTrue(
                any(e["rule"] == "upstream-token-ref" for e in strict_data["errors"])
            )

            design_path = root / "DESIGN.md"
            design_path.write_text(
                design_path.read_text(encoding="utf-8") + "\nUser added {colors.bogus} token.\n",
                encoding="utf-8",
                newline="\n",
            )
            bogus_proc = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(bogus_proc.returncode, 1)
            bogus_data = json.loads(bogus_proc.stdout)
            self.assertTrue(
                any(
                    e["rule"] == "dangling-token-ref" and e["ref"] == "{colors.bogus}"
                    for e in bogus_data["errors"]
                )
            )


class ValidateErrorRulesTests(unittest.TestCase):
    def _validate_text(self, text: str, *, extra_files: dict[str, str] | None = None) -> tuple[int, dict]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            design = write_utf8(root / "DESIGN.md", text)
            for rel, content in (extra_files or {}).items():
                write_utf8(root / rel, content)
            proc = run_cli("validate", "--design", str(design), "--root", str(root), "--format", "json")
            return proc.returncode, json.loads(proc.stdout)

    def test_yaml_syntax_and_root_type_errors(self) -> None:
        rc, data = self._validate_text("---\nname: Broken\n")
        self.assertEqual(rc, 1)
        self.assertEqual(data["errors"][0]["rule"], "yaml-syntax")

        rc, data = self._validate_text("---\ncolors:\n\tprimary: \"#fff\"\n---\n")
        self.assertEqual(rc, 1)
        self.assertEqual(data["errors"][0]["rule"], "yaml-syntax")

        rc, data = self._validate_text("---\n- item-one\n- item-two\n---\n")
        self.assertEqual(rc, 1)
        self.assertEqual(data["errors"][0]["rule"], "yaml-root-type")

    def test_invalid_status_and_invalid_omitted(self) -> None:
        rc, data = self._validate_text("---\nname: Demo\nstatus: wip\n---\n")
        self.assertEqual(rc, 1)
        self.assertTrue(any(e["rule"] == "invalid-status" for e in data["errors"]))

        rc, data = self._validate_text("---\nname: Demo\nomitted: dark-mode\n---\n")
        self.assertEqual(rc, 1)
        self.assertTrue(any(e["rule"] == "invalid-omitted" for e in data["errors"]))

        rc, data = self._validate_text("---\nname: Demo\nomitted:\n  - \"\"\n---\n")
        self.assertEqual(rc, 1)
        self.assertTrue(any(e["rule"] == "invalid-omitted" for e in data["errors"]))

        rc, data = self._validate_text(MINIMAL_VALID_DESIGN)
        self.assertEqual(rc, 0)
        self.assertEqual(data["summary"], {"errors": 0, "warnings": 0})

    def test_dangling_token_ref_frontmatter_and_body(self) -> None:
        doc = """\
---
name: Dangling Demo
colors:
  primary: "#1d4ed8"
components:
  btn:
    backgroundColor: "{colors.missing-fm}"
---

Body cites {colors.missing-body} and {component.missing-comp}.
"""
        rc, data = self._validate_text(doc)
        self.assertEqual(rc, 1)
        refs = {e["ref"] for e in data["errors"] if e["rule"] == "dangling-token-ref"}
        self.assertEqual(refs, {"{colors.missing-fm}", "{colors.missing-body}", "{component.missing-comp}"})

    def test_module_mounts_valid_emails_missing_traversal_absolute_and_symlink_containment(self) -> None:
        # Valid mount + email ignored
        rc, data = self._validate_text(
            "---\nname: Mounts\n---\n\nSee @design/routes.md and email user@example.md.\n",
            extra_files={"design/routes.md": "# Routes\n"},
        )
        self.assertEqual(rc, 0, data)

        # Invalid mounts: missing, .., POSIX abs, Windows abs
        bad_doc = (
            "---\nname: Bad Mounts\n---\n\n"
            "- @design/missing.md\n"
            "- @../secret.md\n"
            "- @/etc/passwd.md\n"
            "- @\\windows\\secret.md\n"
            "- @C:/secret.md\n"
            "- @C:\\secret.md\n"
        )
        rc, data = self._validate_text(bad_doc)
        self.assertEqual(rc, 1)
        mounts = [e["mount"] for e in data["errors"] if e["rule"] == "invalid-module-mount"]
        self.assertEqual(len(mounts), 6)

        # Deterministic path containment check (works on Windows without symlink privileges)
        with tempfile.TemporaryDirectory() as tmp_outer, tempfile.TemporaryDirectory() as tmp_root:
            outside_file = write_utf8(Path(tmp_outer) / "escaped.md", "# Secret\n")
            root = Path(tmp_root)
            inside_link = write_utf8(root / "design" / "routes.md", "# Placeholder\n")
            design = write_utf8(root / "DESIGN.md", "---\nname: Escape\n---\n\nSee @design/routes.md\n")

            real_resolve = Path.resolve

            def fake_resolve(self_path: Path, strict: bool = False) -> Path:
                if self_path == inside_link:
                    return outside_file.resolve()
                return real_resolve(self_path, strict=strict)

            with mock.patch.object(Path, "resolve", fake_resolve):
                res = dd.validate_design_file(design, root=root, catalog_dir=CATALOG)
            self.assertFalse(res["ok"])
            self.assertTrue(
                any(
                    e["rule"] == "invalid-module-mount" and "outside project root" in e["message"]
                    for e in res["errors"]
                )
            )

        # Real OS symlink test when environment allows symlink creation
        with tempfile.TemporaryDirectory() as tmp_outer, tempfile.TemporaryDirectory() as tmp_root:
            outside_file = write_utf8(Path(tmp_outer) / "outside.md", "# Secret\n")
            root = Path(tmp_root)
            (root / "design").mkdir()
            link_path = root / "design" / "routes.md"
            try:
                os.symlink(outside_file, link_path)
            except OSError:
                pass
            else:
                design = write_utf8(root / "DESIGN.md", "---\nname: Symlink\n---\n\nSee @design/routes.md\n")
                res = dd.validate_design_file(design, root=root, catalog_dir=CATALOG)
                self.assertFalse(res["ok"])
                self.assertTrue(
                    any(e["rule"] == "invalid-module-mount" for e in res["errors"])
                )

    def test_adaptation_boundary_rules(self) -> None:
        # Missing heading
        rc, data = self._validate_text("---\nname: Adapt\nmode: adapt\n---\n\n## Overview\n\nHi.\n")
        self.assertEqual(rc, 1)
        self.assertTrue(any(e["rule"] == "missing-adaptation-boundary" for e in data["errors"]))

        # Plain prose (not table or list)
        prose_doc = (
            "---\nname: Adapt\nmode: ADAPT\n---\n\n"
            "## Adaptation Boundary\n\n"
            "Keep grid, Replace copy, Never Copy logos.\n"
        )
        rc, data = self._validate_text(prose_doc)
        self.assertEqual(rc, 1)
        self.assertTrue(any(e["rule"] == "missing-adaptation-boundary" for e in data["errors"]))

        # Missing one pillar
        partial_doc = (
            "---\nname: Adapt\nmode: adapt\n---\n\n"
            "## Adaptation Boundary\n\n"
            "- Keep: layout rhythm\n"
            "- Replace: product copy\n"
        )
        rc, data = self._validate_text(partial_doc)
        self.assertEqual(rc, 1)
        self.assertTrue(any(e["rule"] == "missing-adaptation-boundary" for e in data["errors"]))

        # Valid EN table
        valid_en = (
            "---\nname: Adapt\nmode: adapt\n---\n\n"
            "## Adaptation Boundary\n\n"
            "| Pillar | Scope |\n"
            "| --- | --- |\n"
            "| Keep | Grid rhythm |\n"
            "| Replace | Copy and brand palette |\n"
            "| Never Copy | Logos and illustrations |\n"
        )
        rc, data = self._validate_text(valid_en)
        self.assertEqual(rc, 0, data)

        # Valid ZH list
        valid_zh = (
            "---\nname: 适配\nmode: adapt\n---\n\n"
            "## 迁移边界\n\n"
            "- 保留：版式与栅格节奏\n"
            "- 替换：品牌文案与主色\n"
            "- 严禁照搬：商标与插画资产\n"
        )
        rc, data = self._validate_text(valid_zh)
        self.assertEqual(rc, 0, data)

        # Valid subheadings (### / ####) with bullet items
        valid_subheadings = (
            "---\nname: Adapt Subheadings\nmode: adapt\n---\n\n"
            "## Adaptation Boundary\n\n"
            "### Keep\n"
            "- 8px spacing rhythm and surface contrast hierarchy\n\n"
            "### Replace\n"
            "- Brand hue, navigation taxonomy, and product copy\n\n"
            "#### Never Copy\n"
            "- Logos, trademarks, and proprietary illustrations\n"
        )
        rc, data = self._validate_text(valid_subheadings)
        self.assertEqual(rc, 0, data)

        # Subheadings with plain prose only (no table or list) must still fail
        prose_subheadings = (
            "---\nname: Adapt Prose Subheadings\nmode: adapt\n---\n\n"
            "## Adaptation Boundary\n\n"
            "### Keep\n"
            "Keep grid rhythm.\n\n"
            "### Replace\n"
            "Replace copy.\n\n"
            "### Never Copy\n"
            "Never copy logos.\n"
        )
        rc, data = self._validate_text(prose_subheadings)
        self.assertEqual(rc, 1)
        self.assertTrue(any(e["rule"] == "missing-adaptation-boundary" for e in data["errors"]))

        # Subheadings missing one pillar must still fail
        missing_pillar_subheadings = (
            "---\nname: Adapt Missing Pillar\nmode: adapt\n---\n\n"
            "## Adaptation Boundary\n\n"
            "### Keep\n"
            "- Grid rhythm\n\n"
            "### Replace\n"
            "- Product copy\n"
        )
        rc, data = self._validate_text(missing_pillar_subheadings)
        self.assertEqual(rc, 1)
        self.assertTrue(any(e["rule"] == "missing-adaptation-boundary" for e in data["errors"]))


class ValidateWarnAndStrictTests(unittest.TestCase):
    def _run_both(
        self,
        text: str,
        *,
        extra_files: dict[str, str] | None = None,
        check_drift: bool = False,
    ) -> tuple[tuple[int, dict], tuple[int, dict]]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            design = write_utf8(root / "DESIGN.md", text)
            for rel, content in (extra_files or {}).items():
                write_utf8(root / rel, content)
            base_args = ["validate", "--design", str(design), "--root", str(root), "--format", "json"]
            if check_drift:
                base_args.append("--check-drift")
            p_default = run_cli(*base_args)
            p_strict = run_cli(*base_args, "--strict")
            return (
                (p_default.returncode, json.loads(p_default.stdout)),
                (p_strict.returncode, json.loads(p_strict.stdout)),
            )

    def test_omitted_items_and_lifecycle_status(self) -> None:
        doc = "---\nname: Draft\nstatus: draft\nomitted:\n  - dark-mode\n  - motion\n---\n"
        (rc0, d0), (rc1, d1) = self._run_both(doc)
        self.assertEqual(rc0, 0)
        self.assertEqual(rc1, 1)
        rules0 = {w["rule"] for w in d0["warnings"]}
        self.assertEqual(rules0, {"lifecycle-status", "omitted-items"})
        omitted_msg = next(w["message"] for w in d0["warnings"] if w["rule"] == "omitted-items")
        self.assertIn("2", omitted_msg)
        self.assertIn("dark-mode", omitted_msg)
        self.assertIn("motion", omitted_msg)
        self.assertEqual({e["rule"] for e in d1["errors"]}, {"lifecycle-status", "omitted-items"})

    def test_unresolved_placeholder_ignores_html_bdi_and_autolinks(self) -> None:
        self.assertIn("bdi", dd.HTML_TAGS)
        doc = (
            "---\nname: <project-name>\n---\n\n"
            "Keep <br> and <strong>bold</strong> and <bdi>Pro X2</bdi> and <bdi dir=\"auto\">299 元</bdi> "
            "and <https://example.com> and <mailto:a@b.com>.\n"
            "Replace <primary-hex> here.\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(doc)
        self.assertEqual(rc0, 0)
        self.assertEqual(rc1, 1)
        found = [w["placeholder"] for w in d0["warnings"] if w["rule"] == "unresolved-placeholder"]
        self.assertEqual(found, ["<project-name>", "<primary-hex>"])
        self.assertEqual(len(d1["errors"]), 2)

        # Bare <bdi> / </bdi> alone in prose passes even under --strict with zero warnings
        clean_bdi_doc = (
            "---\nname: Clean Bidi\n---\n\n"
            "Wrap mixed inserts like <bdi>Pro X2</bdi> and bare <bdi> / </bdi> cleanly.\n"
        )
        (bdi_rc0, bdi_d0), (bdi_rc1, bdi_d1) = self._run_both(clean_bdi_doc)
        self.assertEqual(bdi_rc0, 0, bdi_d0)
        self.assertEqual(bdi_rc1, 0, bdi_d1)
        self.assertEqual(bdi_d0["diagnostics"], [])

    def test_unanchored_subjective_adjectives(self) -> None:
        doc = (
            '---\nname: Voice\ncolors:\n  primary: "#1d4ed8"\n---\n\n'
            "1. The layout is clean and modern.\n"
            "- The interface should feel sleek.\n"
            "- 页面整体要有高级感。\n"
            "- 页面保持呼吸感，段落间距 `24px`，行高 1.6。\n"
            "- Maintain a premium feel with `--color-canvas` and #111827 ink.\n"
            "- Deliver a clean aesthetic using {colors.primary} tokens.\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(doc)
        self.assertEqual(rc0, 0)
        self.assertEqual(rc1, 1)
        warns = [w for w in d0["warnings"] if w["rule"] == "unanchored-subjective-adjective"]
        self.assertEqual(len(warns), 3)
        self.assertEqual(
            {w["phrase"].lower() for w in warns},
            {"clean and modern", "should feel sleek", "高级感"},
        )

    def test_raw_style_dump_conditions_and_exclusions(self) -> None:
        # 1. File > 64KB
        big_doc = "---\nname: Big\n---\n\n" + ("a" * 66000) + "\n"
        (rc0, d0), (rc1, _d1) = self._run_both(big_doc)
        self.assertEqual(rc0, 0)
        self.assertEqual(rc1, 1)
        self.assertTrue(any(w["rule"] == "raw-style-dump" for w in d0["warnings"]))

        # 2. >80 frontmatter colors
        many_colors = "\n".join(f'  c{i}: "#{i:06x}"' for i in range(81))
        (rc0, d0), (rc1, _d1) = self._run_both(f"---\nname: Many\ncolors:\n{many_colors}\n---\n")
        self.assertEqual(rc0, 0)
        self.assertEqual(rc1, 1)
        self.assertTrue(any(w["rule"] == "raw-style-dump" for w in d0["warnings"]))

        # 3. >30 undeclared body raw color literals (but excluded inside fenced code & palette managed blocks)
        raw_hexes = " ".join(f"#{i + 1:06x}" for i in range(35))
        excluded_doc = (
            "---\nname: Excluded\n---\n\n"
            f"```css\n{raw_hexes}\n```\n\n"
            f"<!-- palette:begin colourway -->\n{raw_hexes}\n<!-- palette:end colourway -->\n"
        )
        (rc0, d0), _ = self._run_both(excluded_doc)
        self.assertEqual(rc0, 0)
        self.assertFalse(any(w["rule"] == "raw-style-dump" for w in d0["warnings"]))

        dumped_doc = f"---\nname: Dump\n---\n\nBody hex dump: {raw_hexes}\n"
        (rc0, d0), (rc1, _d1) = self._run_both(dumped_doc)
        self.assertEqual(rc0, 0)
        self.assertEqual(rc1, 1)
        self.assertTrue(any(w["rule"] == "raw-style-dump" for w in d0["warnings"]))

    def test_contrast_below_aa_unrounded_and_translucent_handling(self) -> None:
        # #797677 on #FFFFFF has unrounded WCAG 2.x ratio ~4.4961 (< 4.5 even though rounds to 4.50)
        doc = """\
---
name: Contrast
colors:
  canvas: "#FFFFFF"
  ink: "#797677"
  surface: "rgba(255, 255, 255, 0.50)"
  muted: "#CCCCCC"
  canvas-dark: "#101010"
  ink-dark: "#555555"
---
"""
        (rc0, d0), (rc1, d1) = self._run_both(doc)
        self.assertEqual(rc0, 0)
        self.assertEqual(rc1, 1)
        pairs = {(w["fg"], w["bg"]): w for w in d0["warnings"] if w["rule"] == "contrast-below-aa"}
        self.assertIn(("ink", "canvas"), pairs)
        self.assertLess(pairs[("ink", "canvas")]["ratio"], 4.5)
        self.assertIn(("ink-dark", "canvas-dark"), pairs)
        # Translucent background 'surface' routes to translucent-contrast-below-aa, not opaque contrast-below-aa
        self.assertNotIn(("ink", "surface"), pairs)
        self.assertNotIn(("muted", "surface"), pairs)
        t_pairs = {
            (w["fg"], w["bg"]): w
            for w in d0["warnings"]
            if w["rule"] == "translucent-contrast-below-aa"
        }
        self.assertIn(("ink", "surface"), t_pairs)
        self.assertIn(("muted", "surface"), t_pairs)
        self.assertTrue(any(e["rule"] == "contrast-below-aa" for e in d1["errors"]))
        self.assertTrue(any(e["rule"] == "translucent-contrast-below-aa" for e in d1["errors"]))

    def test_token_drift_light_dark_and_format_equivalence(self) -> None:
        design = """\
---
name: Drift Test
colors:
  canvas: "#ffffff"
  primary: "#1d4ed8"
  canvas-dark: "#0f1115"
  ink-dark: "#f3f4f6"
rounded:
  md: 8px
spacing:
  md: 16px
typography:
  body:
    fontFamily: '"Inter", sans-serif'
---
"""
        matching_css = """\
:root {
  --color-paper: #FFF;
  --color-accent: rgb(29, 78, 216);
  --radius-md: 8.0px;
  --space-md: 16px;
  --font-body: 'Inter', sans-serif;
}
.dark {
  --color-paper: #0F1115;
  --color-ink: #f3f4f6;
}
"""
        (rc0, d0), (rc1, _d1) = self._run_both(
            design,
            extra_files={"styles/tokens.css": matching_css},
            check_drift=True,
        )
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 0, d0)
        self.assertEqual(d0["warnings"], [])

        drifted_css = """\
:root {
  --color-paper: #ffffff;
  --color-accent: #dc2626;
  --radius-md: 12px;
  --space-md: 20px;
  --font-body: Roboto, sans-serif;
}
[data-theme="dark"] {
  --color-paper: #222222;
}
"""
        (rc0, d0), (rc1, d1) = self._run_both(
            design,
            extra_files={"src/tokens.css": drifted_css},
            check_drift=True,
        )
        self.assertEqual(rc0, 0)
        self.assertEqual(rc1, 1)
        drifts = {w["token"]: w for w in d0["warnings"] if w["rule"] == "token-drift"}
        self.assertEqual(
            set(drifts.keys()),
            {"colors.primary", "colors.canvas-dark", "rounded.md", "spacing.md", "typography.body"},
        )
        self.assertEqual(drifts["colors.primary"]["file"], "src/tokens.css")
        self.assertEqual(drifts["colors.primary"]["css_var"], "--color-accent")
        self.assertEqual(drifts["colors.primary"]["design_value"], "#1d4ed8")
        self.assertEqual(drifts["colors.primary"]["css_value"], "#dc2626")
        self.assertEqual(drifts["colors.canvas-dark"]["file"], "src/tokens.css")
        self.assertEqual(drifts["colors.canvas-dark"]["css_var"], "--color-paper")
        self.assertEqual(drifts["colors.canvas-dark"]["design_value"], "#0f1115")
        self.assertEqual(drifts["colors.canvas-dark"]["css_value"], "#222222")
        self.assertEqual(len(d1["errors"]), 5)

    def test_token_drift_ignores_commented_tokens_dark_media_before_root_and_dimension_fonts(self) -> None:
        design = """\
---
name: Clean CSS Edge Cases
colors:
  canvas: "#ffffff"
  canvas-dark: "#0f172a"
typography:
  body:
    fontFamily: "Inter, sans-serif"
---
"""
        css = """\
@media (prefers-color-scheme: dark) {
  :root {
    --color-canvas: #0f172a;
  }
}
:root {
  /* --color-canvas: #000000; */
  --color-canvas: #ffffff;
  --font-body: 16px;
}
"""
        (rc0, d0), (rc1, d1) = self._run_both(
            design,
            extra_files={"styles/tokens.css": css},
            check_drift=True,
        )
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 0, d1)
        self.assertEqual(d0["warnings"], [])

    def test_code_and_comment_masking_prevents_false_positives(self) -> None:
        doc = (
            MINIMAL_VALID_DESIGN
            + "\n"
            + "Inline `{colors.bogus}` `@../secret.md` `<placeholder>` `高级感` `clean and modern`.\n\n"
            + "```markdown\n"
            + "{colors.bogus}\n@../secret.md\n<placeholder>\n高级感\nclean and modern\n"
            + "```\n\n"
            + "~~~markdown\n"
            + "{colors.bogus}\n@/abs/path.md\n<placeholder>\n呼吸感\n"
            + "~~~\n\n"
            + "<!-- {colors.bogus} @../secret.md <placeholder> 高级感 premium feel -->\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(doc)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 0, d1)
        self.assertEqual(d0["diagnostics"], [])

    def test_spacing_off_grid_px_rem_line_numbers_and_strict(self) -> None:
        doc = (
            "---\n"                      # line 1
            "name: Spacing Grid\n"       # line 2
            "spacing:\n"                 # line 3
            "  card: 13px\n"             # line 4
            "  gap: 10px\n"              # line 5
            "  rem_bad: 0.625rem\n"      # line 6
            "  rem_ok_12: 0.75rem\n"     # line 7
            "  rem_ok_16: 1rem\n"        # line 8
            "  alias_bad: \"{spacing.card}\"\n"  # line 9
            "---\n"                      # line 10
        )
        (rc0, d0), (rc1, d1) = self._run_both(doc)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)

        warns = {w["token"]: w for w in d0["warnings"] if w["rule"] == "spacing-off-grid"}
        self.assertEqual(
            set(warns.keys()),
            {"spacing.card", "spacing.gap", "spacing.rem_bad", "spacing.alias_bad"},
        )
        expected = {
            "spacing.card": (4, "13px", 13),
            "spacing.gap": (5, "10px", 10),
            "spacing.rem_bad": (6, "0.625rem", 10),
            "spacing.alias_bad": (9, "13px", 13),
        }
        for tok, (exp_line, exp_val, exp_px) in expected.items():
            diag = warns[tok]
            self.assertEqual(diag["rule"], "spacing-off-grid")
            self.assertEqual(diag["line"], exp_line)
            self.assertEqual(diag["token"], tok)
            self.assertEqual(diag["value"], exp_val)
            self.assertEqual(diag["px"], exp_px)
            self.assertTrue(diag["message"])

        strict_errors = {e["token"] for e in d1["errors"] if e["rule"] == "spacing-off-grid"}
        self.assertEqual(strict_errors, set(expected.keys()))

    def test_spacing_off_grid_exemptions_zero_false_positives(self) -> None:
        doc = (
            "---\n"
            "name: Spacing Exemptions\n"
            "spacing:\n"
            "  zero_num: 0\n"
            "  zero_str: \"0\"\n"
            "  zero_px: 0px\n"
            "  hair_1: 1px\n"
            "  hair_2: 2px\n"
            "  rem_1: 0.0625rem\n"
            "  rem_2: 0.125rem\n"
            "  ok_4: 4px\n"
            "  ok_12: 0.75rem\n"
            "  ok_16: 1rem\n"
            "  sourceScale: \"4/8/12/16/24/32\"\n"
            "  baselineNote: \"8pt baseline grid\"\n"
            "  negative: -4px\n"
            "  fluid: 50%\n"
            "  flag: true\n"
            "---\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(doc)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 0, d1)
        self.assertEqual(
            [d for d in d0["diagnostics"] if d["rule"] == "spacing-off-grid"],
            [],
        )

    def test_spacing_hierarchy_inversion_ladders_gestalt_and_nested_containers(self) -> None:
        # 1. Size ladder inversion (sm > md and md == lg), deduplicated across overlapping ladders
        size_doc = (
            "---\n"                # line 1
            "name: Size Invert\n"  # line 2
            "spacing:\n"           # line 3
            "  xs: 8px\n"          # line 4
            "  sm: 24px\n"         # line 5
            "  md: 16px\n"         # line 6
            "  lg: 16px\n"         # line 7
            "  xl: 32px\n"         # line 8
            "---\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(size_doc)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)
        inv = [w for w in d0["warnings"] if w["rule"] == "spacing-hierarchy-inversion"]
        self.assertEqual(len(inv), 2, inv)
        by_pair = {(w["low_token"], w["high_token"]): w for w in inv}
        self.assertEqual(
            set(by_pair.keys()),
            {("spacing.sm", "spacing.md"), ("spacing.md", "spacing.lg")},
        )
        sm_md = by_pair[("spacing.sm", "spacing.md")]
        self.assertEqual(sm_md["line"], 6)
        self.assertEqual(sm_md["low_px"], 24)
        self.assertEqual(sm_md["high_px"], 16)
        self.assertTrue(sm_md["message"])
        md_lg = by_pair[("spacing.md", "spacing.lg")]
        self.assertEqual(md_lg["line"], 7)
        self.assertEqual(md_lg["low_px"], 16)
        self.assertEqual(md_lg["high_px"], 16)
        self.assertEqual(
            len([e for e in d1["errors"] if e["rule"] == "spacing-hierarchy-inversion"]),
            2,
        )

        # 2. Gestalt 5-tier semantic inversion (related: 24px > group: 16px)
        gestalt_doc = (
            "---\n"                   # line 1
            "name: Gestalt Invert\n"  # line 2
            "spacing:\n"              # line 3
            "  tight: 4px\n"          # line 4
            "  related: 24px\n"       # line 5
            "  group: 16px\n"         # line 6
            "  section: 48px\n"       # line 7
            "---\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(gestalt_doc)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)
        inv = [w for w in d0["warnings"] if w["rule"] == "spacing-hierarchy-inversion"]
        self.assertEqual(len(inv), 1, inv)
        self.assertEqual(inv[0]["low_token"], "spacing.related")
        self.assertEqual(inv[0]["high_token"], "spacing.group")
        self.assertEqual(inv[0]["low_px"], 24)
        self.assertEqual(inv[0]["high_px"], 16)
        self.assertEqual(inv[0]["line"], 6)

        # 3. 3-tier proximity inversion (intra / group / section)
        prox_doc = (
            "---\n"                 # line 1
            "name: Prox Invert\n"   # line 2
            "spacing:\n"            # line 3
            "  intra: 16px\n"       # line 4
            "  group: 12px\n"       # line 5
            "  section: 32px\n"     # line 6
            "---\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(prox_doc)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)
        inv = [w for w in d0["warnings"] if w["rule"] == "spacing-hierarchy-inversion"]
        self.assertEqual(len(inv), 1, inv)
        self.assertEqual(inv[0]["low_token"], "spacing.intra")
        self.assertEqual(inv[0]["high_token"], "spacing.group")
        self.assertEqual(inv[0]["line"], 5)

        # 4. Nested container valid: inner <= pad < outer (16 <= 16 < 24)
        nested_ok = (
            "---\n"
            "name: Nested OK\n"
            "spacing:\n"
            "  inner: 16px\n"
            "  pad: 16px\n"
            "  outer: 24px\n"
            "---\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(nested_ok)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 0, d1)
        self.assertEqual(
            [w for w in d0["diagnostics"] if w["rule"] == "spacing-hierarchy-inversion"],
            [],
        )

        # 5. Nested container invalid: inner > pad (20 > 16)
        nested_bad_inner = (
            "---\n"                    # line 1
            "name: Nested Bad Inner\n" # line 2
            "spacing:\n"               # line 3
            "  inner: 20px\n"          # line 4
            "  pad: 16px\n"            # line 5
            "  outer: 24px\n"          # line 6
            "---\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(nested_bad_inner)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)
        inv = [w for w in d0["warnings"] if w["rule"] == "spacing-hierarchy-inversion"]
        self.assertEqual(len(inv), 1, inv)
        self.assertEqual(inv[0]["low_token"], "spacing.inner")
        self.assertEqual(inv[0]["high_token"], "spacing.pad")
        self.assertEqual(inv[0]["low_px"], 20)
        self.assertEqual(inv[0]["high_px"], 16)
        self.assertEqual(inv[0]["line"], 5)

        # 6. Nested container invalid: pad >= outer (24 >= 24)
        nested_bad_outer = (
            "---\n"                    # line 1
            "name: Nested Bad Outer\n" # line 2
            "spacing:\n"               # line 3
            "  inner: 12px\n"          # line 4
            "  pad: 24px\n"            # line 5
            "  outer: 24px\n"          # line 6
            "---\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(nested_bad_outer)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)
        inv = [w for w in d0["warnings"] if w["rule"] == "spacing-hierarchy-inversion"]
        self.assertEqual(len(inv), 1, inv)
        self.assertEqual(inv[0]["low_token"], "spacing.pad")
        self.assertEqual(inv[0]["high_token"], "spacing.outer")
        self.assertEqual(inv[0]["low_px"], 24)
        self.assertEqual(inv[0]["high_px"], 24)
        self.assertEqual(inv[0]["line"], 6)

        # 7. Nested container double inversion: inner-gap > container-padding AND inner-gap >= outer-gap
        nested_double_bad = (
            "---\n"                          # line 1
            "name: Nested Double Bad\n"      # line 2
            "spacing:\n"                     # line 3
            "  inner-gap: 24px\n"            # line 4
            "  container-padding: 16px\n"    # line 5
            "  outer-gap: 20px\n"            # line 6
            "---\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(nested_double_bad)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)
        inv = [w for w in d0["warnings"] if w["rule"] == "spacing-hierarchy-inversion"]
        pairs = {(w["low_token"], w["high_token"]): w["line"] for w in inv}
        self.assertEqual(
            pairs,
            {
                ("spacing.inner-gap", "spacing.container-padding"): 5,
                ("spacing.inner-gap", "spacing.outer-gap"): 6,
            },
        )

    def test_typography_fixed_line_height_warn_strict_refs_and_exemptions(self) -> None:
        bad_doc = (
            "---\n"                            # line 1
            "name: Fixed Leading\n"            # line 2
            "leading:\n"                       # line 3
            "  fixed: 22px\n"                  # line 4
            "  unitless: 1.5\n"                # line 5
            "typography:\n"                    # line 6
            "  display:\n"                     # line 7
            "    fontSize: 40px\n"             # line 8
            "    lineHeight: 44px\n"           # line 9
            "  subtitle:\n"                    # line 10
            "    font-size: 20px\n"            # line 11
            "    line-height: 1.5rem\n"        # line 12
            "  h3:\n"                          # line 13
            "    fontSize: 18px\n"             # line 14
            "    lineHeight: 1.4em\n"          # line 15
            "  body:\n"                        # line 16
            "    fontSize: 16px\n"             # line 17
            "    lineHeight: 18pt\n"           # line 18
            "  caption:\n"                     # line 19
            "    fontSize: 12px\n"             # line 20
            "    lineHeight: 150%\n"           # line 21
            "  lead:\n"                        # line 22
            "    fontSize: 17px\n"             # line 23
            '    lineHeight: "{leading.fixed}"\n'  # line 24
            "  ok_ref:\n"                      # line 25
            "    fontSize: 16px\n"             # line 26
            '    lineHeight: "{leading.unitless}"\n'  # line 27
            "  plain_family: Inter, sans-serif\n"     # line 28
            "---\n"                            # line 29
        )
        (rc0, d0), (rc1, d1) = self._run_both(bad_doc)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)

        warns = {w["token"]: w for w in d0["warnings"] if w["rule"] == "typography-fixed-line-height"}
        self.assertEqual(
            set(warns.keys()),
            {
                "typography.display.lineHeight",
                "typography.subtitle.line-height",
                "typography.h3.lineHeight",
                "typography.body.lineHeight",
                "typography.caption.lineHeight",
                "typography.lead.lineHeight",
            },
        )
        expected = {
            "typography.display.lineHeight": (9, "44px"),
            "typography.subtitle.line-height": (12, "1.5rem"),
            "typography.h3.lineHeight": (15, "1.4em"),
            "typography.body.lineHeight": (18, "18pt"),
            "typography.caption.lineHeight": (21, "150%"),
            "typography.lead.lineHeight": (24, "22px"),
        }
        for tok, (exp_line, exp_val) in expected.items():
            diag = warns[tok]
            self.assertEqual(diag["line"], exp_line)
            self.assertEqual(diag["value"], exp_val)
            self.assertIn("unitless", diag["message"].lower())

        strict_tokens = {
            e["token"] for e in d1["errors"] if e["rule"] == "typography-fixed-line-height"
        }
        self.assertEqual(strict_tokens, set(expected.keys()))

        # Pure unitless numbers/strings, normal, clamp/calc, and string family mappings pass --strict
        ok_doc = (
            "---\n"
            "name: Clean Leading\n"
            "leading:\n"
            "  normal_ref: normal\n"
            "  ratio_ref: 1.5\n"
            "typography:\n"
            "  display: Inter, sans-serif\n"
            "  h1:\n"
            "    fontSize: 32px\n"
            "    lineHeight: 1.2\n"
            "  h2:\n"
            "    fontSize: 24px\n"
            '    lineHeight: "1.3"\n'
            "  h3:\n"
            "    fontSize: 20px\n"
            "    lineHeight: normal\n"
            "  h4:\n"
            "    fontSize: 18px\n"
            '    lineHeight: "{leading.normal_ref}"\n'
            "  body:\n"
            "    fontSize: 16px\n"
            '    lineHeight: "{leading.ratio_ref}"\n'
            "  fluid_note:\n"
            "    fontSize: 14px\n"
            "    lineHeight: calc(1 + 0.5)\n"
            "---\n"
        )
        (ok_rc0, ok_d0), (ok_rc1, ok_d1) = self._run_both(ok_doc)
        self.assertEqual(ok_rc0, 0, ok_d0)
        self.assertEqual(ok_rc1, 0, ok_d1)
        self.assertEqual(ok_d0["diagnostics"], [])

    def test_typography_body_floor_boundaries_rem_refs_and_unparseable_skips(self) -> None:
        # Exact 14px / 0.875rem boundary, unparseable expressions, non-body small roles, and family strings pass
        ok_doc = (
            "---\n"
            "name: Body Floor Pass\n"
            "sizes:\n"
            "  exact14: 14px\n"
            "  exact_rem: 0.875rem\n"
            "typography:\n"
            "  body:\n"
            '    fontSize: "{sizes.exact14}"\n'
            "    lineHeight: 1.5\n"
            "  body-md:\n"
            '    font-size: "{sizes.exact_rem}"\n'
            "    lineHeight: 1.5\n"
            "  base:\n"
            "    fontSize: 1rem\n"
            "  text-base:\n"
            "    fontSize: clamp(0.75rem, 1vw, 1rem)\n"
            "  caption:\n"
            "    fontSize: 12px\n"
            "  meta:\n"
            "    fontSize: 11px\n"
            "  sans: Inter, sans-serif\n"
            "---\n"
        )
        (ok_rc0, ok_d0), (ok_rc1, ok_d1) = self._run_both(ok_doc)
        self.assertEqual(ok_rc0, 0, ok_d0)
        self.assertEqual(ok_rc1, 0, ok_d1)
        self.assertEqual(ok_d0["diagnostics"], [])

        # Unparseable body expressions (calc / em / % / vw / keyword) safely skipped with zero warnings
        for label, expr in (
            ("clamp", "clamp(12px, 1vw, 16px)"),
            ("calc", "calc(1rem - 2px)"),
            ("em", "0.8em"),
            ("percent", "80%"),
            ("vw", "2vw"),
            ("keyword", "small"),
        ):
            with self.subTest(unparseable_body=label):
                skip_doc = f"---\nname: Skip {label}\ntypography:\n  body:\n    fontSize: {expr}\n---\n"
                (s_rc0, s_d0), (s_rc1, s_d1) = self._run_both(skip_doc)
                self.assertEqual(s_rc0, 0, s_d0)
                self.assertEqual(s_rc1, 0, s_d1)
                self.assertEqual(
                    [d for d in s_d0["diagnostics"] if d["rule"] == "typography-body-floor"],
                    [],
                )

        # Below 14px across all 4 body aliases (px, rem, kebab-case, {group.key} ref)
        bad_doc = (
            "---\n"                         # line 1
            "name: Body Floor Fail\n"       # line 2
            "sizes:\n"                      # line 3
            "  tiny: 13.5px\n"              # line 4
            "typography:\n"                 # line 5
            "  body:\n"                     # line 6
            "    fontSize: 13.99px\n"       # line 7
            "  body-md:\n"                  # line 8
            "    fontSize: 0.8125rem\n"     # line 9
            "  base:\n"                     # line 10
            "    font-size: 12px\n"         # line 11
            "  text-base:\n"                # line 12
            '    fontSize: "{sizes.tiny}"\n'  # line 13
            "---\n"                         # line 14
        )
        (rc0, d0), (rc1, d1) = self._run_both(bad_doc)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)

        warns = {w["token"]: w for w in d0["warnings"] if w["rule"] == "typography-body-floor"}
        self.assertEqual(
            set(warns.keys()),
            {
                "typography.body.fontSize",
                "typography.body-md.fontSize",
                "typography.base.font-size",
                "typography.text-base.fontSize",
            },
        )
        self.assertEqual(warns["typography.body.fontSize"]["line"], 7)
        self.assertEqual(warns["typography.body.fontSize"]["px"], 13.99)
        self.assertEqual(warns["typography.body-md.fontSize"]["line"], 9)
        self.assertEqual(warns["typography.body-md.fontSize"]["px"], 13)
        self.assertEqual(warns["typography.base.font-size"]["line"], 11)
        self.assertEqual(warns["typography.base.font-size"]["px"], 12)
        self.assertEqual(warns["typography.text-base.fontSize"]["line"], 13)
        self.assertEqual(warns["typography.text-base.fontSize"]["px"], 13.5)

        strict_tokens = {e["token"] for e in d1["errors"] if e["rule"] == "typography-body-floor"}
        self.assertEqual(strict_tokens, set(warns.keys()))

    def test_typography_scale_inversion_mixed_px_rem_aliases_refs_and_skips(self) -> None:
        # 1. Mixed px/rem valid descending hierarchy passes --strict
        valid_doc = (
            "---\n"
            "name: Valid Scale\n"
            "typography:\n"
            "  display:\n"
            "    fontSize: 2.5rem\n"   # 40px
            "  h1:\n"
            "    fontSize: 32px\n"
            "  h2:\n"
            "    fontSize: 1.5rem\n"   # 24px
            "  h3:\n"
            "    fontSize: 20px\n"
            "  h4:\n"
            "    fontSize: 1.125rem\n" # 18px
            "  body:\n"
            "    fontSize: 1rem\n"     # 16px
            "  body-md:\n"
            "    fontSize: 16px\n"
            "  mono: ui-monospace, monospace\n"
            "---\n"
        )
        (v_rc0, v_d0), (v_rc1, v_d1) = self._run_both(valid_doc)
        self.assertEqual(v_rc0, 0, v_d0)
        self.assertEqual(v_rc1, 0, v_d1)
        self.assertEqual(v_d0["diagnostics"], [])

        # 2. Mixed px/rem inversions across hero, h1..h4, and body (with {group.key} ref)
        inverted_doc = (
            "---\n"                          # line 1
            "name: Scale Inverted\n"         # line 2
            "sizes:\n"                       # line 3
            "  ref_h3: 1.75rem\n"            # line 4 -> 28px
            "typography:\n"                  # line 5
            "  hero:\n"                      # line 6
            "    fontSize: 24px\n"           # line 7
            "  h1:\n"                        # line 8
            "    fontSize: 1.5rem\n"         # line 9 -> 24px (h1 >= hero)
            "  h2:\n"                        # line 10
            "    fontSize: 24px\n"           # line 11 (h2 >= h1)
            "  h3:\n"                        # line 12
            '    fontSize: "{sizes.ref_h3}"\n'  # line 13 -> 28px (h3 >= h2)
            "  h4:\n"                        # line 14
            "    fontSize: 16px\n"           # line 15
            "  body:\n"                      # line 16
            "    font-size: 1.125rem\n"      # line 17 -> 18px (body >= h4)
            "---\n"                          # line 18
        )
        (rc0, d0), (rc1, d1) = self._run_both(inverted_doc)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)

        inv = [w for w in d0["warnings"] if w["rule"] == "typography-scale-inversion"]
        by_pair = {(w["low_role"], w["high_role"]): w for w in inv}
        self.assertEqual(
            set(by_pair.keys()),
            {
                ("h1", "hero"),
                ("h2", "hero"),
                ("h2", "h1"),
                ("h3", "hero"),
                ("h3", "h1"),
                ("h3", "h2"),
                ("body", "h4"),
            },
        )
        self.assertEqual(by_pair[("h1", "hero")]["low_px"], 24)
        self.assertEqual(by_pair[("h1", "hero")]["high_px"], 24)
        self.assertEqual(by_pair[("h1", "hero")]["line"], 9)
        self.assertEqual(by_pair[("h3", "h2")]["low_px"], 28)
        self.assertEqual(by_pair[("h3", "h2")]["high_px"], 24)
        self.assertEqual(by_pair[("h3", "h2")]["line"], 13)
        self.assertEqual(by_pair[("body", "h4")]["low_px"], 18)
        self.assertEqual(by_pair[("body", "h4")]["high_px"], 16)
        self.assertEqual(by_pair[("body", "h4")]["line"], 17)
        self.assertEqual(
            len([e for e in d1["errors"] if e["rule"] == "typography-scale-inversion"]),
            7,
        )

        # 3. Non-adjacent body >= h1 inversion caught even when h2 sits higher in between
        non_adj_doc = (
            "---\n"
            "name: Non-Adjacent Body Inversion\n"
            "typography:\n"
            "  h1:\n"
            "    fontSize: 20px\n"
            "  h2:\n"
            "    fontSize: 28px\n"
            "  body:\n"
            "    fontSize: 24px\n"
            "---\n"
        )
        (na_rc0, na_d0), (na_rc1, na_d1) = self._run_both(non_adj_doc)
        self.assertEqual(na_rc0, 0, na_d0)
        self.assertEqual(na_rc1, 1, na_d1)
        na_pairs = {
            (w["low_role"], w["high_role"])
            for w in na_d0["warnings"]
            if w["rule"] == "typography-scale-inversion"
        }
        self.assertEqual(na_pairs, {("h2", "h1"), ("body", "h1")})

        # 4. Unparseable expressions (clamp / calc / em / % / vw) safely skipped without false positives
        fluid_doc = (
            "---\n"
            "name: Fluid Skip\n"
            "typography:\n"
            "  display:\n"
            "    fontSize: clamp(2rem, 4vw, 3.5rem)\n"
            "  h1:\n"
            "    fontSize: calc(1.5rem + 1vw)\n"
            "  h2:\n"
            "    fontSize: 1.5em\n"
            "  h3:\n"
            "    fontSize: 120%\n"
            "  h4:\n"
            "    fontSize: 3vw\n"
            "  body:\n"
            "    fontSize: 1rem\n"
            "---\n"
        )
        (fl_rc0, fl_d0), (fl_rc1, fl_d1) = self._run_both(fluid_doc)
        self.assertEqual(fl_rc0, 0, fl_d0)
        self.assertEqual(fl_rc1, 0, fl_d1)
        self.assertEqual(fl_d0["diagnostics"], [])

    def test_non_adjacent_heading_inversion_and_mixed_alias_fields_cannot_bypass(self) -> None:
        # 1. Non-adjacent heading inversions (display=24, h1=30, h2=26, h3=24 -> h1>=display, h2>=display, h3>=display)
        non_adj_headings = (
            "---\n"
            "name: Non-Adjacent Headings\n"
            "typography:\n"
            "  display:\n"
            "    fontSize: 24px\n"
            "  h1:\n"
            "    fontSize: 30px\n"
            "  h2:\n"
            "    fontSize: 26px\n"
            "  h3:\n"
            "    fontSize: 24px\n"
            "---\n"
        )
        (nh_rc0, nh_d0), (nh_rc1, nh_d1) = self._run_both(non_adj_headings)
        self.assertEqual(nh_rc0, 0, nh_d0)
        self.assertEqual(nh_rc1, 1, nh_d1)
        nh_pairs = {
            (w["low_role"], w["high_role"])
            for w in nh_d0["warnings"]
            if w["rule"] == "typography-scale-inversion"
        }
        self.assertEqual(nh_pairs, {("h1", "display"), ("h2", "display"), ("h3", "display")})

        # 2. Mixed camelCase + kebab-case fields in the same role must not short-circuit bypass
        mixed_doc = (
            "---\n"
            "name: Mixed Alias Bypass Guard\n"
            "typography:\n"
            "  body:\n"
            "    fontSize: clamp(0.875rem, 1vw, 1rem)\n"
            "    font-size: 10px\n"
            "    lineHeight: 1.5\n"
            "    line-height: 20px\n"
            "---\n"
        )
        (mx_rc0, mx_d0), (mx_rc1, mx_d1) = self._run_both(mixed_doc)
        self.assertEqual(mx_rc0, 0, mx_d0)
        self.assertEqual(mx_rc1, 1, mx_d1)
        mx_rules = {(w["rule"], w["token"]) for w in mx_d0["warnings"]}
        self.assertEqual(
            mx_rules,
            {
                ("typography-body-floor", "typography.body.font-size"),
                ("typography-fixed-line-height", "typography.body.line-height"),
            },
        )

    def test_translucent_contrast_alpha_sweep_and_safe_suffix_elimination(self) -> None:
        # Dark frosted surface rgba(18, 18, 22, a) + light frosted surface rgba(250, 250, 252, a)
        # across alpha = 0.45 / 0.55 / 0.65 / 0.72 / 0.85 for primary and muted text.
        expected_failures = {
            0.45: {
                ("ink-dark", "surface-dark"): "#FFFFFF",
                ("muted-dark", "surface-dark"): "#FFFFFF",
                ("ink", "surface"): "#000000",
                ("muted", "surface"): "#000000",
            },
            0.55: {
                ("ink-dark", "surface-dark"): "#FFFFFF",
                ("muted-dark", "surface-dark"): "#FFFFFF",
                ("muted", "surface"): "#000000",
            },
            0.65: {
                ("muted-dark", "surface-dark"): "#FFFFFF",
                ("muted", "surface"): "#000000",
            },
            0.72: {
                ("muted-dark", "surface-dark"): "#FFFFFF",
                ("muted", "surface"): "#000000",
            },
            0.85: {},
        }
        verified_safe_suffixes: dict[tuple[str, str], float] = {}
        for alpha, exp_map in expected_failures.items():
            with self.subTest(alpha=alpha):
                doc = (
                    "---\n"
                    f"name: Frosted Sweep {alpha:.2f}\n"
                    "colors:\n"
                    f'  surface: "rgba(250, 250, 252, {alpha:.2f})"\n'
                    '  ink: "#111827"\n'
                    '  muted: "#52525B"\n'
                    f'  surface-dark: "rgba(18, 18, 22, {alpha:.2f})"\n'
                    '  ink-dark: "#F3F4F6"\n'
                    '  muted-dark: "#A1A1AA"\n'
                    "---\n"
                )
                (rc0, d0), (rc1, d1) = self._run_both(doc)
                self.assertEqual(rc0, 0, d0)
                hits = {
                    (w["fg"], w["bg"]): w
                    for w in d0["warnings"]
                    if w["rule"] == "translucent-contrast-below-aa"
                }
                self.assertEqual(set(hits.keys()), set(exp_map.keys()), hits)
                if exp_map:
                    self.assertEqual(rc1, 1, d1)
                    self.assertEqual(
                        {(e["fg"], e["bg"]) for e in d1["errors"] if e["rule"] == "translucent-contrast-below-aa"},
                        set(exp_map.keys()),
                    )
                else:
                    self.assertEqual(rc1, 0, d1)

                for pair, exp_backdrop in exp_map.items():
                    diag = hits[pair]
                    self.assertEqual(diag["worst_backdrop"], exp_backdrop)
                    self.assertLess(diag["ratio"], 4.5)
                    self.assertEqual(diag["min"], 4.5)
                    self.assertIn(exp_backdrop, diag["message"])
                    self.assertIsInstance(diag["min_safe_alpha"], float)
                    self.assertGreater(diag["min_safe_alpha"], alpha)
                    self.assertLessEqual(diag["min_safe_alpha"], 1.0)
                    verified_safe_suffixes.setdefault(pair, diag["min_safe_alpha"])

        # Raising bg alpha to reported min_safe_alpha eliminates the warning; min_safe_alpha - 0.01 still fails.
        pair_specs = {
            ("ink-dark", "surface-dark"): ("#F3F4F6", "18, 18, 22"),
            ("muted-dark", "surface-dark"): ("#A1A1AA", "18, 18, 22"),
            ("ink", "surface"): ("#111827", "250, 250, 252"),
            ("muted", "surface"): ("#52525B", "250, 250, 252"),
        }
        for pair, a_star in verified_safe_suffixes.items():
            fg_key, bg_key = pair
            fg_hex, bg_rgb = pair_specs[pair]
            with self.subTest(verify_safe_suffix=pair, a_star=a_star):
                pass_doc = (
                    "---\n"
                    "name: Safe Suffix Pass\n"
                    "colors:\n"
                    f'  {fg_key}: "{fg_hex}"\n'
                    f'  {bg_key}: "rgba({bg_rgb}, {a_star:.2f})"\n'
                    "---\n"
                )
                (p_rc0, p_d0), (p_rc1, _p_d1) = self._run_both(pass_doc)
                self.assertEqual(p_rc0, 0, p_d0)
                self.assertEqual(p_rc1, 0, p_d0)
                self.assertEqual(
                    [d for d in p_d0["diagnostics"] if d["rule"] == "translucent-contrast-below-aa"],
                    [],
                )

                below = round(a_star - 0.01, 2)
                fail_doc = (
                    "---\n"
                    "name: Safe Suffix Minus Step\n"
                    "colors:\n"
                    f'  {fg_key}: "{fg_hex}"\n'
                    f'  {bg_key}: "rgba({bg_rgb}, {below:.2f})"\n'
                    "---\n"
                )
                (f_rc0, f_d0), (f_rc1, _f_d1) = self._run_both(fail_doc)
                self.assertEqual(f_rc0, 0, f_d0)
                self.assertEqual(f_rc1, 1, f_d0)
                self.assertTrue(
                    any(
                        w["rule"] == "translucent-contrast-below-aa" and w["min_safe_alpha"] == a_star
                        for w in f_d0["warnings"]
                    ),
                    f_d0,
                )

    def test_translucent_contrast_non_monotonic_counterexample_and_unreachable_fg(self) -> None:
        # 1. Exact non-monotonic counterexample: fg = rgba(255, 255, 255, 0.459) on bg = rgba(0, 0, 51, a)
        # Passes on interior band 0.92..0.97, then drops back below 4.5:1 on 0.98..1.00.
        non_mono_doc = (
            "---\n"
            "name: Non-Monotonic Counterexample\n"
            "colors:\n"
            '  ink: "rgba(255, 255, 255, 0.459)"\n'
            '  surface: "rgba(0, 0, 51, 0.90)"\n'
            "---\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(non_mono_doc)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)
        hits = [w for w in d0["warnings"] if w["rule"] == "translucent-contrast-below-aa"]
        self.assertEqual(len(hits), 1, hits)
        diag = hits[0]
        self.assertIsNone(diag["min_safe_alpha"])
        self.assertEqual(diag["worst_backdrop"], "#FFFFFF")
        self.assertTrue(diag["feasible_alpha_bands"], f"expected interior feasible band: {diag}")
        lo, hi = diag["feasible_alpha_bands"][0]
        self.assertLessEqual(lo, 0.94)
        self.assertGreaterEqual(hi, 0.97)
        self.assertLess(hi, 0.98)
        self.assertIn(f"{lo:.2f}..{hi:.2f}", diag["message"])
        self.assertIn("adjust foreground or base fill", diag["message"].lower())

        # Verify interior point 0.95 passes while 0.98 fails again with min_safe_alpha = null
        mid_doc = non_mono_doc.replace("0.90", "0.95")
        (m_rc0, m_d0), (m_rc1, _m_d1) = self._run_both(mid_doc)
        self.assertEqual(m_rc0, 0, m_d0)
        self.assertEqual(m_rc1, 0, m_d0)
        self.assertEqual(m_d0["diagnostics"], [])

        late_doc = non_mono_doc.replace("0.90", "0.98")
        (l_rc0, l_d0), (l_rc1, _l_d1) = self._run_both(late_doc)
        self.assertEqual(l_rc0, 0, l_d0)
        self.assertEqual(l_rc1, 1, l_d0)
        late_hits = [w for w in l_d0["warnings"] if w["rule"] == "translucent-contrast-below-aa"]
        self.assertEqual(len(late_hits), 1, late_hits)
        self.assertIsNone(late_hits[0]["min_safe_alpha"])
        self.assertEqual(late_hits[0]["feasible_alpha_bands"], [])

        # 2. Completely unreachable foreground (mid-gray on mid-gray translucent surface)
        unreachable_doc = (
            "---\n"
            "name: Unreachable Foreground\n"
            "colors:\n"
            '  ink: "#888888"\n'
            '  surface: "rgba(120, 120, 120, 0.50)"\n'
            "---\n"
        )
        (u_rc0, u_d0), (u_rc1, u_d1) = self._run_both(unreachable_doc)
        self.assertEqual(u_rc0, 0, u_d0)
        self.assertEqual(u_rc1, 1, u_d1)
        u_hits = [w for w in u_d0["warnings"] if w["rule"] == "translucent-contrast-below-aa"]
        self.assertEqual(len(u_hits), 1, u_hits)
        self.assertIsNone(u_hits[0]["min_safe_alpha"])
        self.assertEqual(u_hits[0]["feasible_alpha_bands"], [])
        self.assertIn("adjust foreground or base fill", u_hits[0]["message"].lower())
        self.assertTrue(any(e["rule"] == "translucent-contrast-below-aa" for e in u_d1["errors"]))

        # 3. Zero-alpha surface (bg_alpha == 0.0) and {colors.ref} token alias + text format CLI output
        zero_ref_doc = (
            "---\n"
            "name: Zero Alpha Ref\n"
            "colors:\n"
            '  glass-base: "rgba(18, 18, 22, 0)"\n'
            '  surface: "{colors.glass-base}"\n'
            '  ink: "#F3F4F6"\n'
            "---\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            design = write_utf8(root / "DESIGN.md", zero_ref_doc)
            p_text = run_cli("validate", "--design", str(design), "--root", str(root), "--format", "text")
            self.assertEqual(p_text.returncode, 0, p_text.stderr)
            self.assertIn("translucent-contrast-below-aa", p_text.stdout)
            self.assertIn("#FFFFFF", p_text.stdout)
            p_json = run_cli("validate", "--design", str(design), "--root", str(root), "--format", "json")
            z_hits = [
                w
                for w in json.loads(p_json.stdout)["warnings"]
                if w["rule"] == "translucent-contrast-below-aa"
            ]
            self.assertEqual(len(z_hits), 1, z_hits)
            self.assertEqual(z_hits[0]["bg_alpha"], 0.0)
            self.assertEqual(z_hits[0]["worst_backdrop"], "#FFFFFF")
            self.assertIsInstance(z_hits[0]["min_safe_alpha"], float)

    def test_ambiguous_hex_alpha_warn_strict_and_allowed_formats(self) -> None:
        bad_doc = (
            "---\n"                     # line 1
            "name: Hex Alpha\n"         # line 2
            "colors:\n"                 # line 3
            '  canvas: "#FFFFFF"\n'     # line 4
            '  ink: "#111827"\n'        # line 5
            '  overlay: "#0008"\n'      # line 6
            '  scrim: "#12121680"\n'    # line 7
            '  solid8: "#FFFFFFCC"\n'   # line 8
            "---\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(bad_doc)
        self.assertEqual(rc0, 0, d0)
        self.assertEqual(rc1, 1, d1)
        warns = {w["token"]: w for w in d0["warnings"] if w["rule"] == "ambiguous-hex-alpha"}
        self.assertEqual(
            set(warns.keys()),
            {"colors.overlay", "colors.scrim", "colors.solid8"},
        )
        self.assertEqual(warns["colors.overlay"]["line"], 6)
        self.assertEqual(warns["colors.overlay"]["digits"], 4)
        self.assertTrue(warns["colors.overlay"]["suggested"].startswith("rgba(0, 0, 0,"))
        self.assertIn("rgba(", warns["colors.overlay"]["message"])
        self.assertEqual(warns["colors.scrim"]["line"], 7)
        self.assertEqual(warns["colors.scrim"]["digits"], 8)
        self.assertTrue(warns["colors.scrim"]["suggested"].startswith("rgba(18, 18, 22,"))
        self.assertEqual(warns["colors.solid8"]["line"], 8)
        self.assertEqual(warns["colors.solid8"]["digits"], 8)
        self.assertEqual(warns["colors.solid8"]["suggested"], "rgba(255, 255, 255, 0.8)")
        self.assertEqual(
            {e["token"] for e in d1["errors"] if e["rule"] == "ambiguous-hex-alpha"},
            {"colors.overlay", "colors.scrim", "colors.solid8"},
        )

        # Standard #RGB, #RRGGBB, rgb(), rgba(), hsl(), hsla(), oklch() produce zero ambiguous-hex-alpha warnings
        ok_doc = (
            "---\n"
            "name: Clean Formats\n"
            "colors:\n"
            '  short: "#FFF"\n'
            '  full: "#111827"\n'
            '  rgb_val: "rgb(17, 24, 39)"\n'
            '  rgba_val: "rgba(18, 18, 22, 0.85)"\n'
            '  hsl_val: "hsl(220, 15%, 10%)"\n'
            '  hsla_val: "hsla(220, 15%, 10%, 0.85)"\n'
            '  oklch_val: "oklch(0.6 0.15 240)"\n'
            '  oklch_alpha: "oklch(0.6 0.15 240 / 0.85)"\n'
            "---\n"
        )
        (ok_rc0, ok_d0), (ok_rc1, ok_d1) = self._run_both(ok_doc)
        self.assertEqual(ok_rc0, 0, ok_d0)
        self.assertEqual(ok_rc1, 0, ok_d1)
        self.assertEqual(
            [d for d in ok_d0["diagnostics"] if d["rule"] == "ambiguous-hex-alpha"],
            [],
        )


class ValidateCliContractTests(unittest.TestCase):
    def test_exit_2_on_missing_or_invalid_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # Missing DESIGN.md in root
            p1 = run_cli("validate", "--root", str(root))
            self.assertEqual(p1.returncode, 2)
            self.assertIn("no DESIGN.md", p1.stderr)

            # Non-existent --root
            p2 = run_cli("validate", "--root", str(root / "nope"))
            self.assertEqual(p2.returncode, 2)

            # Non-existent --design
            p3 = run_cli("validate", "--design", str(root / "missing.md"))
            self.assertEqual(p3.returncode, 2)

            # --design is a directory
            p4 = run_cli("validate", "--design", str(root))
            self.assertEqual(p4.returncode, 2)

    def test_case_insensitive_discovery_inferred_root_and_read_only_invariance(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            design = write_utf8(root / "design.md", MINIMAL_VALID_DESIGN)
            css = write_utf8(root / "tokens.css", ":root { --color-primary: #1d4ed8; }\n")

            before_snapshot = {
                p.relative_to(root).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in sorted(root.rglob("*"))
                if p.is_file()
            }

            p_root = run_cli("validate", "--root", str(root), "--check-drift", "--strict", "--format", "json")
            self.assertEqual(p_root.returncode, 0, p_root.stderr)
            data = json.loads(p_root.stdout)
            for key in (
                "design",
                "root",
                "format",
                "status",
                "mode",
                "omitted",
                "strict",
                "check_drift",
                "ok",
                "summary",
                "errors",
                "warnings",
                "diagnostics",
            ):
                self.assertIn(key, data)
            self.assertEqual(data["format"], "stitch")
            self.assertEqual(data["status"], "verified")
            self.assertTrue(data["ok"])

            # --design without --root uses design parent as root
            p_design = run_cli("validate", "--design", str(design), "--check-drift", "--format", "text")
            self.assertEqual(p_design.returncode, 0, p_design.stderr)
            self.assertIn("validate:", p_design.stdout)
            self.assertIn("summary: 0 error(s), 0 warning(s)", p_design.stdout)

            after_snapshot = {
                p.relative_to(root).as_posix(): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in sorted(root.rglob("*"))
                if p.is_file()
            }
            self.assertEqual(before_snapshot, after_snapshot)
            self.assertTrue(css.is_file())


    def test_translucent_inline_code_masking_gt_palette_comment_and_high_alpha_hex_suggestion(
        self,
    ) -> None:
        # 1. Inline code quoting provenance must NOT grant a baseline exemption.
        inline_prov_doc = (
            "---\n"
            "name: Inline Provenance Trap\n"
            "status: verified\n"
            "colors:\n"
            "  surface: rgba(255, 255, 255, 0.78)\n"
            "  ink: '#0F172A'\n"
            "  muted: '#475569'\n"
            "---\n"
            "Example provenance syntax: `<!-- design-atlas: entry=style:air-bloom; source=first-party; -->`\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_utf8(root / "DESIGN.md", inline_prov_doc)
            proc = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            payload = json.loads(proc.stdout)
            t_warns = [w for w in payload["warnings"] if w["rule"] == "translucent-contrast-below-aa"]
            self.assertGreaterEqual(len(t_warns), 1, payload)

        # 2. Inline code quoting a palette comment on a genuine applied style:air-bloom file
        # must NOT trigger duplicate palette comments or revoke valid exemption.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            applied = run_cli("apply", "style:air-bloom", "--root", str(root), "--palette", "glacier-mist")
            self.assertEqual(applied.returncode, 0, applied.stderr)
            design_path = root / "DESIGN.md"
            original = design_path.read_text(encoding="utf-8")
            design_path.write_text(
                original + "\nPalette comment example: `<!-- palette: foo; reason: bar -->`\n",
                encoding="utf-8",
            )
            proc = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(
                [w for w in payload["warnings"] if w["rule"] == "translucent-contrast-below-aa"],
                [],
                payload,
            )

            # 3. Real invalid palette comment containing `>` (e.g. `a -> b`) must be matched
            # and immediately revoke the paired baseline exemption.
            tampered_pal = re.sub(
                r"<!--\s*palette:[\s\S]*?-->",
                "<!-- palette: bogus-preset; reason: a -> b -->",
                original,
                count=1,
            )
            design_path.write_text(tampered_pal, encoding="utf-8")
            proc_bad_pal = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(proc_bad_pal.returncode, 0, proc_bad_pal.stderr)
            payload_bad_pal = json.loads(proc_bad_pal.stdout)
            self.assertGreaterEqual(
                len([w for w in payload_bad_pal["warnings"] if w["rule"] == "translucent-contrast-below-aa"]),
                1,
                payload_bad_pal,
            )

        # 4. Near-opaque 8-digit hex alpha (#FAFAFCFE, 254/255) must NOT round up to opaque `1`.
        high_alpha_doc = (
            "---\n"
            "name: High Alpha Hex\n"
            "status: verified\n"
            "colors:\n"
            "  surface: '#FAFAFCFE'\n"
            "  ink: '#0F172A'\n"
            "---\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_utf8(root / "DESIGN.md", high_alpha_doc)
            proc_hex = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(proc_hex.returncode, 0, proc_hex.stderr)
            payload_hex = json.loads(proc_hex.stdout)
            hex_warns = [w for w in payload_hex["warnings"] if w["rule"] == "ambiguous-hex-alpha"]
            self.assertEqual(len(hex_warns), 1, payload_hex)
            self.assertIn("rgba(250, 250, 252, 0.996)", hex_warns[0]["message"])
            self.assertNotIn("rgba(250, 250, 252, 1)", hex_warns[0]["message"])


if __name__ == "__main__":
    unittest.main()
