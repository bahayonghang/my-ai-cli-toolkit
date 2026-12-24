#!/usr/bin/env python3
"""Tests for DESIGN.md contract parser, CSS token scanner, and validate CLI."""

from __future__ import annotations

import contextlib
import io
import json
import os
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
        self.assertEqual(
            dd.COMPANION_MODULES,
            ("routes", "components", "icons", "motion", "interaction"),
        )
        self.assertEqual(dd.VALID_STATUSES, ("seed", "draft", "verified"))
        for mod in ("3d", "scene", "scenes", "shader", "shaders", "lighting", "webgl", "three", "threejs"):
            self.assertIn(mod, dd.OUT_OF_SCOPE_3D_MODULES)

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
    def test_all_205_visible_catalog_entries_pass_default_validate(self) -> None:
        index = dc.load_index()
        items = dc.visible(dc.enrich(index), False)
        self.assertEqual(len(items), 206)
        palettes = dc.colourway.load_palettes()

        mistral_result = None
        claude_result = None
        apple_result = None
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for item in items:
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
                if item["id"] == "brand:mistral.ai":
                    mistral_result = res
                elif item["id"] == "brand:claude":
                    claude_result = res
                elif item["id"] == "brand:apple":
                    apple_result = res

        assert mistral_result is not None
        upstream_warns = [
            w for w in mistral_result["warnings"] if w["rule"] == "upstream-token-ref"
        ]
        self.assertTrue(upstream_warns, "brand:mistral.ai should warn upstream-token-ref")
        self.assertTrue(
            all(w["ref"] == "{colors.cream-soft}" for w in upstream_warns)
        )

        assert claude_result is not None
        claude_contrast = [
            w
            for w in claude_result["warnings"]
            if w["rule"] == "contrast-below-aa"
            and w["fg"] == "on-primary"
            and w["bg"] == "primary"
        ]
        self.assertEqual(len(claude_contrast), 1)
        self.assertAlmostEqual(claude_contrast[0]["ratio"], 3.28, places=2)

        assert apple_result is not None
        apple_off_grid = [
            w for w in apple_result["warnings"] if w["rule"] == "spacing-off-grid"
        ]
        self.assertEqual(
            apple_off_grid,
            [],
            f"brand:apple upstream spacing should be exempt: {apple_off_grid}",
        )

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

    def test_unresolved_placeholder_ignores_html_and_autolinks(self) -> None:
        doc = (
            "---\nname: <project-name>\n---\n\n"
            "Keep <br> and <strong>bold</strong> and <https://example.com> and <mailto:a@b.com>.\n"
            "Replace <primary-hex> here.\n"
        )
        (rc0, d0), (rc1, d1) = self._run_both(doc)
        self.assertEqual(rc0, 0)
        self.assertEqual(rc1, 1)
        found = [w["placeholder"] for w in d0["warnings"] if w["rule"] == "unresolved-placeholder"]
        self.assertEqual(found, ["<project-name>", "<primary-hex>"])
        self.assertEqual(len(d1["errors"]), 2)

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
        # Translucent background 'surface' must be skipped
        self.assertNotIn(("ink", "surface"), pairs)
        self.assertNotIn(("muted", "surface"), pairs)
        self.assertTrue(any(e["rule"] == "contrast-below-aa" for e in d1["errors"]))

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


if __name__ == "__main__":
    unittest.main()
