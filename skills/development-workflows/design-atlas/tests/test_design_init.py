#!/usr/bin/env python3
"""Test 1+8 Design Contract creation and incremental mounting through the CLI."""

from __future__ import annotations

import contextlib
import errno
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

SKILL_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL_ROOT / "scripts"
CLI = SCRIPTS / "design_catalog.py"
LEGACY = ("routes", "components", "icons", "motion", "interaction")
VISUAL = ("effects", "shaders", "scenes")

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import design_catalog as dc  # noqa: E402
import design_doc as dd  # noqa: E402


def run_cli(*args: str) -> SimpleNamespace:
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
        try:
            code = dc.main(list(args))
        except SystemExit as exc:
            code = exc.code if isinstance(exc.code, int) else 1
    return SimpleNamespace(returncode=code, stdout=out_buf.getvalue(), stderr=err_buf.getvalue())


def run_cli_subprocess(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def write_utf8(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def assert_clean_utf8_lf(test: unittest.TestCase, path: Path) -> str:
    raw = path.read_bytes()
    test.assertNotIn(b"\r", raw, f"CR byte found in {path}")
    text = raw.decode("utf-8")
    test.assertTrue(text.endswith("\n"), f"missing trailing LF in {path}")
    test.assertFalse(text.endswith("\n\n"), f"extra trailing blank line in {path}")
    for idx, line in enumerate(text.split("\n"), 1):
        test.assertEqual(
            line,
            line.rstrip(" \t"),
            f"trailing whitespace on line {idx} of {path}: {line!r}",
        )
    return text


def extract_section_lines(md_text: str, heading: str) -> list[str]:
    lines = md_text.splitlines()
    start = None
    for idx, line in enumerate(lines):
        if line.strip() == heading:
            start = idx + 1
            break
    if start is None:
        return []
    out: list[str] = []
    for line in lines[start:]:
        if line.startswith("## "):
            break
        out.append(line)
    return out


class ParseModulesArgTests(unittest.TestCase):
    def test_none_and_valid_modules_dedup_order(self) -> None:
        self.assertEqual(dd.parse_modules_arg(None), ())
        self.assertEqual(dd.parse_modules_arg("routes"), ("routes",))
        self.assertEqual(
            dd.parse_modules_arg(" motion , routes , motion , interaction "),
            ("motion", "routes", "interaction"),
        )
        self.assertEqual(
            dd.parse_modules_arg("routes,components,icons,motion,interaction"),
            LEGACY,
        )
        self.assertEqual(dd.COMPANION_MODULES, LEGACY + VISUAL)

    def test_rejects_empty_and_trailing_comma(self) -> None:
        for bad in ("", "   ", "routes,", ",routes", "routes,,motion"):
            with self.subTest(raw=bad):
                with self.assertRaises(ValueError):
                    dd.parse_modules_arg(bad)

    def test_rejects_3d_out_of_scope_modules_with_explicit_reason(self) -> None:
        cases = (
            "3d",
            "scene",
            "3d,scenes",
            "shader",
            "shaders,lighting",
            "lighting",
            "webgl",
            "three",
            "threejs",
            "scenes/hero",
            "3d-stage",
            "routes,shader",
        )
        for bad in cases:
            with self.subTest(raw=bad):
                with self.assertRaises(ValueError) as ctx:
                    dd.parse_modules_arg(bad)
                msg = str(ctx.exception)
                self.assertIn("out of scope", msg.lower())
                self.assertIn("@scenes/*", msg)
                for allowed in dd.COMPANION_MODULES:
                    self.assertIn(allowed, msg)

    def test_rejects_unknown_module_listing_allowed(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            dd.parse_modules_arg("routes,animations")
        msg = str(ctx.exception)
        for allowed in dd.COMPANION_MODULES:
            self.assertIn(allowed, msg)


class CaptureTokensTests(unittest.TestCase):
    def test_captures_semantic_groups_and_resolves_vars(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_utf8(
                root / "src" / "styles" / "tokens.css",
                ":root {\n"
                "  --raw-blue: #1d4ed8;\n"
                "  --color-canvas: #faf9f5;\n"
                "  --color-surface: #ffffff;\n"
                "  --color-ink: #141413;\n"
                "  --color-primary: var(--raw-blue);\n"
                "  --primary: #999999;\n"
                "  --color-on-primary: #ffffff;\n"
                "  --color-overlay: rgba(15, 23, 42, 0.5);\n"
                '  --font-display: "Space Grotesk", sans-serif;\n'
                "  --font-body: Inter, sans-serif;\n"
                "  --font-size-body: 16px;\n"
                "  --radius-sm: 4px;\n"
                "  --rounded-sm: 99px;\n"
                "  --rounded-lg: 12px;\n"
                "  --space-sm: 8px;\n"
                "  --spacing-sm: 99px;\n"
                "  --spacing-md: 16px;\n"
                "}\n"
                ".dark {\n"
                "  --color-canvas: #141413;\n"
                "  --color-ink: #f5f5f4;\n"
                "}\n",
            )
            captured = dd.capture_tokens_from_project(root)
            self.assertEqual(captured["files"], ["src/styles/tokens.css"])
            self.assertEqual(captured["colors"]["canvas"], "#faf9f5")
            self.assertEqual(captured["colors"]["primary"], "#1d4ed8")
            self.assertEqual(captured["colors"]["canvas-dark"], "#141413")
            self.assertEqual(captured["colors"]["ink-dark"], "#f5f5f4")
            self.assertEqual(captured["colors"]["overlay"], "rgba(15, 23, 42, 0.5)")
            self.assertIn("display", captured["typography"])
            self.assertIn("body", captured["typography"])
            self.assertNotIn("size-body", captured["typography"])
            self.assertEqual(captured["rounded"]["sm"], "4px")
            self.assertEqual(captured["rounded"]["lg"], "12px")
            self.assertEqual(captured["spacing"]["sm"], "8px")
            self.assertEqual(captured["spacing"]["md"], "16px")
            self.assertTrue(captured["omitted"])

    def test_caps_oversized_css_token_dump_and_keeps_canonical_roles(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            light_lines = [
                "  --color-canvas: #ffffff;",
                "  --color-surface: #f8fafc;",
                "  --color-ink: #0f172a;",
                "  --color-muted: #475569;",
                "  --color-primary: #1d4ed8;",
                "  --color-on-primary: #ffffff;",
                "  --color-border: #cbd5e1;",
            ]
            for i in range(50):
                light_lines.append(f"  --color-extra-{i:02d}: #{(i * 5) % 256:02x}33{(i * 7) % 256:02x};")
            dark_lines = [
                "  --color-canvas: #0f172a;",
                "  --color-ink: #f8fafc;",
            ]
            for i in range(25):
                dark_lines.append(f"  --color-dextra-{i:02d}: #{(i * 3) % 256:02x}22{(i * 9) % 256:02x};")
            font_lines = [f"  --font-f{i:02d}: Font{i}, sans-serif;" for i in range(12)]
            radius_lines = [f"  --radius-r{i:02d}: {i + 2}px;" for i in range(12)]
            space_lines = [f"  --space-s{i:02d}: {(i + 1) * 4}px;" for i in range(15)]

            css = (
                ":root {\n"
                + "\n".join(light_lines + font_lines + radius_lines + space_lines)
                + "\n}\n.dark {\n"
                + "\n".join(dark_lines)
                + "\n}\n"
            )
            write_utf8(root / "styles.css", css)

            captured = dd.capture_tokens_from_project(root)
            self.assertEqual(len(captured["light_colors"]), dd.CAPTURE_MAX_COLORS)
            self.assertEqual(len(captured["dark_colors"]), dd.CAPTURE_MAX_DARK_COLORS)
            self.assertEqual(len(captured["typography"]), dd.CAPTURE_MAX_TYPOGRAPHY)
            self.assertEqual(len(captured["rounded"]), dd.CAPTURE_MAX_ROUNDED)
            self.assertEqual(len(captured["spacing"]), dd.CAPTURE_MAX_SPACING)
            for canonical in ("canvas", "surface", "ink", "muted", "primary", "on-primary", "border"):
                self.assertIn(canonical, captured["light_colors"])
            self.assertIn("canvas-dark", captured["dark_colors"])
            self.assertIn("ink-dark", captured["dark_colors"])
            joined_notes = "\n".join(captured["notes"])
            joined_omitted = "\n".join(captured["omitted"])
            self.assertIn("capped-colors", joined_notes)
            self.assertIn("capped-colors", joined_omitted)
            self.assertIn("capped-dark-colors", joined_notes)

    def test_empty_project_supplies_aa_fallbacks_and_records_omitted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            captured = dd.capture_tokens_from_project(root)
            self.assertEqual(captured["files"], [])
            self.assertTrue(captured["colors"])
            self.assertTrue(captured["typography"])
            self.assertTrue(captured["rounded"])
            self.assertTrue(captured["spacing"])
            omitted_blob = "\n".join(captured["omitted"]).lower()
            self.assertIn("dark", omitted_blob)
            self.assertIn("interactive", omitted_blob)


class InitCliModesAndStructureTests(unittest.TestCase):
    def _assert_common_sections(self, text: str) -> None:
        for heading in (
            "## Overview",
            "## Colors",
            "## Typography",
            "## Layout",
            "## Shapes",
            "## Layered Verification",
            "## Do's and Don'ts",
            "## Known Gaps",
            "## Agent Quick-Ref Card",
        ):
            self.assertIn(heading, text)
        # 5-level conflict priority order
        for level in (
            "信息准确与操作可达",
            "无障碍可读性",
            "空间层级与零溢出",
            "品牌视觉特征",
            "局部微动效",
        ):
            self.assertIn(level, text)
        # 4-layer verification order
        for layer in (
            "文档结构",
            "素材与 Token 对齐",
            "多屏排版与状态",
            "交互与防 AI 味",
        ):
            self.assertIn(layer, text)
        self.assertIn("### Do", text)
        self.assertIn("### Don't", text)
        # Exact 3-line Agent Quick-Ref Card
        card_lines = [line for line in extract_section_lines(text, "## Agent Quick-Ref Card") if line.strip()]
        self.assertEqual(len(card_lines), 3, f"expected 3 lines in Agent Quick-Ref Card, got: {card_lines}")
        for line in card_lines:
            self.assertTrue(line.startswith("- "), f"expected bullet line, got: {line!r}")

    def test_init_scratch_mode_and_validate_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proc = run_cli_subprocess("init", "--mode", "scratch", "--root", str(root), "--name", "Acme Workbench")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            design_path = root / "DESIGN.md"
            self.assertTrue(design_path.is_file())
            self.assertFalse((root / "design").exists())

            text = assert_clean_utf8_lf(self, design_path)
            self.assertIn("mode: scratch", text)
            self.assertIn("status: seed", text)
            self.assertIn("<!-- design-atlas: init=scratch -->", text)
            self._assert_common_sections(text)

            val = run_cli_subprocess("validate", "--root", str(root), "--format", "json")
            self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
            payload = json.loads(val.stdout)
            self.assertTrue(payload["ok"])
            self.assertEqual(payload["summary"]["errors"], 0)
            self.assertEqual(payload["status"], "seed")
            self.assertEqual(payload["mode"], "scratch")
            self.assertTrue(payload["omitted"])
            warn_rules = {d["rule"] for d in payload["warnings"]}
            self.assertTrue(
                warn_rules.issubset({"lifecycle-status", "omitted-items"}),
                f"unexpected warnings: {payload['warnings']}",
            )

    def test_init_adapt_mode_catalog_brand_and_freetext_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root_brand = Path(tmp) / "brand-proj"
            root_brand.mkdir()
            proc = run_cli(
                "init",
                "--mode",
                "adapt",
                "--root",
                str(root_brand),
                "--name",
                "Linear Adapted App",
                "--source",
                "brand:linear",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            text = assert_clean_utf8_lf(self, root_brand / "DESIGN.md")
            self.assertIn("mode: adapt", text)
            self.assertIn("status: seed", text)
            self.assertIn("brand:linear", text)
            self.assertIn("references/brand-boundary.md", text)
            self.assertIn("## Adaptation Boundary", text)
            self.assertIn("Keep", text)
            self.assertIn("保留", text)
            self.assertIn("Replace", text)
            self.assertIn("替换", text)
            self.assertIn("Never Copy", text)
            self.assertIn("禁止照搬", text)
            self.assertIn("image-to-ui-skill", text)
            self._assert_common_sections(text)

            val = run_cli("validate", "--root", str(root_brand), "--format", "json")
            self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
            payload = json.loads(val.stdout)
            self.assertEqual(payload["summary"]["errors"], 0)
            warn_rules = {d["rule"] for d in payload["warnings"]}
            self.assertTrue(warn_rules.issubset({"lifecycle-status", "omitted-items"}))

            # Free-text --source
            root_free = Path(tmp) / "free-proj"
            root_free.mkdir()
            proc_free = run_cli(
                "init",
                "--mode",
                "adapt",
                "--root",
                str(root_free),
                "--source",
                "Warm editorial newsletter layout",
            )
            self.assertEqual(proc_free.returncode, 0, proc_free.stderr)
            free_text = assert_clean_utf8_lf(self, root_free / "DESIGN.md")
            self.assertIn("Warm editorial newsletter layout", free_text)
            self.assertIn("## Adaptation Boundary", free_text)
            val_free = run_cli("validate", "--root", str(root_free), "--format", "json")
            self.assertEqual(val_free.returncode, 0, val_free.stdout + val_free.stderr)
            self.assertEqual(json.loads(val_free.stdout)["summary"]["errors"], 0)

    def test_init_with_modules_subset_and_full_five(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root_sub = Path(tmp) / "sub"
            root_sub.mkdir()
            proc = run_cli(
                "init",
                "--mode",
                "scratch",
                "--root",
                str(root_sub),
                "--modules",
                "routes,motion",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            text = assert_clean_utf8_lf(self, root_sub / "DESIGN.md")
            self.assertIn("## Companion Modules", text)
            self.assertIn("@design/routes.md", text)
            self.assertIn("@design/motion.md", text)
            self.assertNotIn("`@design/routes.md`", text)
            self.assertTrue((root_sub / "design" / "routes.md").is_file())
            self.assertTrue((root_sub / "design" / "motion.md").is_file())
            self.assertFalse((root_sub / "design" / "icons.md").exists())
            assert_clean_utf8_lf(self, root_sub / "design" / "routes.md")
            assert_clean_utf8_lf(self, root_sub / "design" / "motion.md")

            val_sub = run_cli("validate", "--root", str(root_sub), "--format", "json")
            self.assertEqual(val_sub.returncode, 0, val_sub.stdout + val_sub.stderr)
            self.assertEqual(json.loads(val_sub.stdout)["summary"]["errors"], 0)

            # Full 5 modules
            root_all = Path(tmp) / "all"
            root_all.mkdir()
            proc_all = run_cli(
                "init",
                "--mode",
                "adapt",
                "--root",
                str(root_all),
                "--source",
                "style:airy-glass",
                "--modules",
                "routes,components,icons,motion,interaction",
            )
            self.assertEqual(proc_all.returncode, 0, proc_all.stderr)
            all_text = assert_clean_utf8_lf(self, root_all / "DESIGN.md")
            for mod in LEGACY:
                self.assertIn(f"@design/{mod}.md", all_text)
                stub_path = root_all / "design" / f"{mod}.md"
                self.assertTrue(stub_path.is_file())
                assert_clean_utf8_lf(self, stub_path)

            val_all = run_cli("validate", "--root", str(root_all), "--format", "json")
            self.assertEqual(val_all.returncode, 0, val_all.stdout + val_all.stderr)
            payload_all = json.loads(val_all.stdout)
            self.assertEqual(payload_all["summary"]["errors"], 0)
            warn_rules = {d["rule"] for d in payload_all["warnings"]}
            self.assertTrue(warn_rules.issubset({"lifecycle-status", "omitted-items"}))

    def test_three_modes_render_ordered_distinct_visual_examples(self) -> None:
        # ADR-0015 supersedes only 1.0.0's rejection of standalone scenes and shaders.
        fields = {
            "effects": {"purpose", "target", "trigger", "stop", "input"},
            "shaders": {"backend", "parameters", "textures", "output"},
            "scenes": {"space", "camera", "chapters", "resources", "budget"},
        }
        for mode in ("scratch", "adapt", "capture"):
            for names in (("effects",), ("shaders",), ("scenes",), VISUAL, VISUAL + LEGACY):
                with self.subTest(mode=mode, names=names), tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    result = run_cli("init", "--mode", mode, "--root", tmp, "--modules",
                                     ",".join((*names, names[0].upper())))
                    self.assertEqual(result.returncode, 0, result.stderr)
                    text = assert_clean_utf8_lf(self, root / "DESIGN.md")
                    mounts = re.findall(r"^- @design/(\w+)\.md — (.+)$", text, re.M)
                    self.assertEqual([name for name, _ in mounts], list(names))
                    self.assertEqual(len({summary for _, summary in mounts}), len(names))
                    self.assertEqual({p.stem for p in (root / "design").iterdir()}, set(names))
                    ids, refs = set(), []
                    for name in names:
                        body = assert_clean_utf8_lf(self, root / "design" / f"{name}.md")
                        if name in LEGACY:
                            self.assertNotIn("## Visual contract", body)
                            continue
                        self.assertNotIn("## Keyboard & Focus Discipline", body)
                        self.assertEqual(body.count("## Visual contract"), 1)
                        for owner in ("icons", "motion", "interaction"):
                            self.assertIn(f"{owner}.md", body)
                        data = json.loads(body.split("## Visual contract\n\n```json\n")[1].split("\n```")[0])
                        self.assertEqual((data["version"], data["module"]), (1, name))
                        item, = data["items"]
                        ids.add((name, item["id"]))
                        self.assertTrue(all(item[k] for k in fields[name] | {"id", "fallback"}))
                        refs.extend((r["module"], r["id"]) for r in item["refs"])
                    self.assertEqual(set(refs), ids if len(names) > 1 else set())
                    self.assertEqual(run_cli("validate", "--root", tmp).returncode, 0)

    def test_init_capture_roundtrip_zero_drift_then_detects_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            css_path = write_utf8(
                root / "src" / "theme.css",
                ":root {\n"
                "  --brand-primary: #1d4ed8;\n"
                "  --color-canvas: #ffffff;\n"
                "  --color-surface: #f8fafc;\n"
                "  --color-ink: #0f172a;\n"
                "  --color-muted: #475569;\n"
                "  --color-primary: var(--brand-primary);\n"
                "  --color-on-primary: #ffffff;\n"
                "  --color-accent: oklch(0.55 0.18 255);\n"
                "  --color-overlay: rgba(15, 23, 42, 0.45);\n"
                '  --font-display: "Space Grotesk", sans-serif;\n'
                "  --font-body: Inter, sans-serif;\n"
                "  --radius-sm: 4px;\n"
                "  --rounded-md: 8px;\n"
                "  --space-sm: 8px;\n"
                "  --spacing-md: 16px;\n"
                "}\n"
                ".dark {\n"
                "  --color-canvas: #0f172a;\n"
                "  --color-surface: #1e293b;\n"
                "  --color-ink: #f8fafc;\n"
                "  --color-muted: #cbd5e1;\n"
                "  --color-primary: #60a5fa;\n"
                "  --color-on-primary: #0f172a;\n"
                "}\n",
            )
            proc = run_cli(
                "init",
                "--mode",
                "capture",
                "--root",
                str(root),
                "--modules",
                "routes,components",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            text = assert_clean_utf8_lf(self, root / "DESIGN.md")
            self.assertIn("mode: capture", text)
            self.assertIn("status: draft", text)
            self.assertIn("<!-- captured from existing UI: src/theme.css -->", text)
            self._assert_common_sections(text)

            val = run_cli("validate", "--root", str(root), "--check-drift", "--format", "json")
            self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
            payload = json.loads(val.stdout)
            self.assertEqual(payload["summary"]["errors"], 0)
            drift_warns = [d for d in payload["diagnostics"] if d["rule"] == "token-drift"]
            self.assertEqual(drift_warns, [], f"unexpected token drift right after capture: {drift_warns}")

            # Mutate one CSS token -> drift WARN (exit 0) and --strict ERROR (exit 1)
            mutated = css_path.read_text(encoding="utf-8").replace("#1d4ed8", "#dc2626")
            write_utf8(css_path, mutated)

            val_drift = run_cli("validate", "--root", str(root), "--check-drift", "--format", "json")
            self.assertEqual(val_drift.returncode, 0, val_drift.stdout + val_drift.stderr)
            drift_payload = json.loads(val_drift.stdout)
            drift_hits = [d for d in drift_payload["warnings"] if d["rule"] == "token-drift"]
            self.assertTrue(drift_hits, "expected token-drift WARN after mutating CSS token")

            val_strict = run_cli(
                "validate", "--root", str(root), "--check-drift", "--strict", "--format", "json"
            )
            self.assertEqual(val_strict.returncode, 1)
            strict_payload = json.loads(val_strict.stdout)
            strict_drift = [d for d in strict_payload["errors"] if d["rule"] == "token-drift"]
            self.assertTrue(strict_drift, "expected token-drift ERROR under --strict")

    def test_init_capture_empty_project_no_css(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proc = run_cli("init", "--mode", "capture", "--root", str(root))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            text = assert_clean_utf8_lf(self, root / "DESIGN.md")
            self.assertIn("<!-- captured from existing UI: none found -->", text)
            val = run_cli("validate", "--root", str(root), "--check-drift", "--format", "json")
            self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
            payload = json.loads(val.stdout)
            self.assertEqual(payload["summary"]["errors"], 0)
            warn_rules = {d["rule"] for d in payload["warnings"]}
            self.assertTrue(warn_rules.issubset({"lifecycle-status", "omitted-items"}))

    def test_init_capture_alias_and_oversized_css_passes_drift_and_no_raw_dump(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lines = [
                "  --paper: #faf9f5;",
                "  --accent: #1d4ed8;",
                "  --accent-ink: #ffffff;",
                "  --ink: #141413;",
            ]
            for i in range(45):
                lines.append(f"  --color-swatch-{i:02d}: #{(i * 4) % 256:02x}44{(i * 6) % 256:02x};")
            write_utf8(root / "app.css", ":root {\n" + "\n".join(lines) + "\n}\n")

            proc = run_cli("init", "--mode", "capture", "--root", str(root), "--name", 'Acme: "Pro" UI')
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertIn("note: capped-colors:", proc.stdout)
            assert_clean_utf8_lf(self, root / "DESIGN.md")

            val = run_cli("validate", "--root", str(root), "--check-drift", "--format", "json")
            self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
            payload = json.loads(val.stdout)
            self.assertEqual(payload["summary"]["errors"], 0)
            bad_rules = {
                d["rule"]
                for d in payload["diagnostics"]
                if d["rule"] in ("token-drift", "raw-style-dump", "dangling-token-ref")
            }
            self.assertEqual(bad_rules, set(), f"unexpected diagnostics: {payload['diagnostics']}")

    def test_init_capture_dimension_font_vars_fallback_without_crash_or_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_utf8(
                root / "src" / "tokens.css",
                ":root {\n"
                "  --color-canvas: #ffffff;\n"
                "  --color-surface: #f8fafc;\n"
                "  --color-ink: #0f172a;\n"
                "  --color-primary: #1d4ed8;\n"
                "  --color-on-primary: #ffffff;\n"
                "  --font-display: 24px;\n"
                "  --font-body: 16px;\n"
                "  --font-mono: 14px;\n"
                "}\n",
            )
            proc = run_cli("init", "--mode", "capture", "--root", str(root))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            assert_clean_utf8_lf(self, root / "DESIGN.md")

            val = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
            self.assertEqual(json.loads(val.stdout)["summary"]["errors"], 0)

            val_drift = run_cli("validate", "--root", str(root), "--check-drift", "--format", "json")
            self.assertEqual(val_drift.returncode, 0, val_drift.stdout + val_drift.stderr)
            drift_payload = json.loads(val_drift.stdout)
            self.assertEqual(drift_payload["summary"]["errors"], 0)
            drift_warns = [d for d in drift_payload["diagnostics"] if d["rule"] == "token-drift"]
            self.assertEqual(drift_warns, [], f"unexpected drift on dimension --font-* vars: {drift_warns}")

            # Empty table guard on _pick_token_ref must never raise StopIteration
            self.assertEqual(dd._pick_token_ref({}, ("display", "body"), "typography"), "`typography.display`")

    def test_init_adapt_without_source_and_direct_render_rejections(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proc = run_cli("init", "--mode", "adapt", "--root", str(root))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            text = assert_clean_utf8_lf(self, root / "DESIGN.md")
            self.assertIn("<!-- design-atlas: init=adapt; source=unspecified -->", text)
            self.assertIn("## Adaptation Boundary", text)

            val = run_cli("validate", "--root", str(root), "--format", "json")
            self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
            self.assertEqual(json.loads(val.stdout)["summary"]["errors"], 0)

            with self.assertRaises(ValueError) as ctx_repro:
                dd.render_init_contract(mode="reproduce", name="Demo", root=root)
            self.assertIn("image-to-ui-skill", str(ctx_repro.exception))

            with self.assertRaises(ValueError):
                dd.render_init_contract(mode="unknown", name="Demo", root=root)

            with self.assertRaises(ValueError):
                dd.render_init_contract(mode="scratch", name="Demo", root=root, modules=("3d",))

    def test_init_scratch_and_adapt_emit_7_step_4px_scale_and_gestalt_hierarchy(self) -> None:
        expected_spacing = {
            "2xs": "4px",
            "xs": "8px",
            "sm": "12px",
            "md": "16px",
            "lg": "24px",
            "xl": "32px",
            "2xl": "48px",
        }
        cases = (
            ("scratch", ("init", "--mode", "scratch", "--name", "Grid Scratch")),
            ("adapt", ("init", "--mode", "adapt", "--name", "Grid Adapt", "--source", "brand:linear")),
        )
        with tempfile.TemporaryDirectory() as tmp:
            for label, base_args in cases:
                with self.subTest(mode=label):
                    root = Path(tmp) / label
                    root.mkdir()
                    proc = run_cli(*base_args, "--root", str(root))
                    self.assertEqual(proc.returncode, 0, proc.stderr)
                    text = assert_clean_utf8_lf(self, root / "DESIGN.md")

                    fm_text, _body, _line = dd.split_frontmatter(text)
                    self.assertIsNotNone(fm_text)
                    fm, _ = dd.parse_yaml_frontmatter(fm_text or "", start_line=2)
                    assert isinstance(fm, dict)
                    spacing = fm.get("spacing")
                    self.assertEqual(spacing, expected_spacing)
                    assert isinstance(spacing, dict)
                    self.assertEqual(spacing["md"], "16px")
                    self.assertLessEqual(len(spacing), dd.CAPTURE_MAX_SPACING)

                    layout_blob = "\n".join(extract_section_lines(text, "## Layout"))
                    self.assertIn("Gestalt Spacing Hierarchy", layout_blob)
                    for role in ("tight", "related", "inset", "group", "section"):
                        self.assertIn(role, layout_blob)
                    self.assertIn("`intra-group < sibling-group < section`", layout_blob)
                    self.assertIn("`inner-gap <= container-padding < outer-gap`", layout_blob)

                    val = run_cli("validate", "--root", str(root), "--format", "json")
                    self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
                    payload = json.loads(val.stdout)
                    self.assertEqual(payload["summary"]["errors"], 0, payload["errors"])
                    forbidden = {
                        "spacing-off-grid",
                        "spacing-hierarchy-inversion",
                        "dangling-token-ref",
                        "unresolved-placeholder",
                    }
                    found = {d["rule"] for d in payload["diagnostics"]} & forbidden
                    self.assertEqual(found, set(), f"unexpected diagnostics: {payload['diagnostics']}")

    def test_init_capture_preserves_non_4px_css_verbatim_and_records_spacing_grid_note(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            # 1. Project with non-4px spacing CSS vars
            root_off = Path(tmp) / "off-grid"
            root_off.mkdir()
            css_content = (
                ":root {\n"
                "  --color-canvas: #ffffff;\n"
                "  --color-surface: #f8fafc;\n"
                "  --color-ink: #0f172a;\n"
                "  --color-primary: #1d4ed8;\n"
                "  --color-on-primary: #ffffff;\n"
                "  --font-body: Inter, sans-serif;\n"
                "  --radius-md: 8px;\n"
                "  --space-sm: 10px;\n"
                "  --space-md: 16px;\n"
                "  --space-card: 18px;\n"
                "}\n"
            )
            css_path = write_utf8(root_off / "src" / "tokens.css", css_content)
            before_bytes = css_path.read_bytes()

            captured = dd.capture_tokens_from_project(root_off)
            self.assertEqual(captured["spacing"], {"sm": "10px", "md": "16px", "card": "18px"})
            self.assertTrue(
                any("spacing-grid:" in n for n in captured["notes"]),
                f"expected spacing-grid: in notes, got: {captured['notes']}",
            )
            self.assertTrue(
                any("spacing-grid:" in o for o in captured["omitted"]),
                f"expected spacing-grid: in omitted, got: {captured['omitted']}",
            )

            proc = run_cli("init", "--mode", "capture", "--root", str(root_off))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(css_path.read_bytes(), before_bytes)
            self.assertIn("spacing-grid:", proc.stdout)
            text = assert_clean_utf8_lf(self, root_off / "DESIGN.md")
            self.assertIn("spacing-grid:", text)

            val = run_cli("validate", "--root", str(root_off), "--check-drift", "--format", "json")
            self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
            payload = json.loads(val.stdout)
            self.assertEqual(payload["summary"]["errors"], 0, payload["errors"])
            self.assertEqual(
                [d for d in payload["diagnostics"] if d["rule"] == "token-drift"],
                [],
            )
            self.assertEqual(
                [d for d in payload["diagnostics"] if d["rule"] == "dangling-token-ref"],
                [],
            )
            off_tokens = {
                w["token"] for w in payload["warnings"] if w["rule"] == "spacing-off-grid"
            }
            self.assertEqual(off_tokens, {"spacing.sm", "spacing.card"})

            # 2. Project with clean 4px spacing CSS vars must not emit spacing-grid noise
            root_clean = Path(tmp) / "clean-grid"
            root_clean.mkdir()
            write_utf8(
                root_clean / "src" / "tokens.css",
                ":root {\n"
                "  --color-canvas: #ffffff;\n"
                "  --color-ink: #0f172a;\n"
                "  --space-sm: 8px;\n"
                "  --space-md: 16px;\n"
                "  --space-lg: 24px;\n"
                "}\n",
            )
            clean_captured = dd.capture_tokens_from_project(root_clean)
            self.assertFalse(any("spacing-grid" in n for n in clean_captured["notes"]))
            self.assertFalse(any("spacing-grid" in o for o in clean_captured["omitted"]))
            proc_clean = run_cli("init", "--mode", "capture", "--root", str(root_clean))
            self.assertEqual(proc_clean.returncode, 0, proc_clean.stderr)
            self.assertNotIn("spacing-grid", proc_clean.stdout)
            clean_text = assert_clean_utf8_lf(self, root_clean / "DESIGN.md")
            self.assertNotIn("spacing-grid", clean_text)

    def test_init_scratch_components_and_motion_stubs_upgrade_and_validate_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proc = run_cli_subprocess(
                "init",
                "--mode",
                "scratch",
                "--modules",
                "components,motion",
                "--root",
                str(root),
                "--name",
                "Glass Studio",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)

            design_text = assert_clean_utf8_lf(self, root / "DESIGN.md")
            fm_text, _body, _line = dd.split_frontmatter(design_text)
            self.assertIsNotNone(fm_text)
            fm, _ = dd.parse_yaml_frontmatter(fm_text or "", start_line=2)
            assert isinstance(fm, dict)
            # Root DESIGN.md frontmatter remains lightweight with zero new heavy required keys
            self.assertEqual(
                set(fm.keys()),
                {"version", "name", "mode", "status", "omitted", "colors", "typography", "rounded", "spacing"},
            )
            self.assertIn("@design/components.md", design_text)
            self.assertIn("@design/motion.md", design_text)

            # design/components.md preserves existing headings + adds ## UI Layer Boundary
            comp_path = root / "design" / "components.md"
            self.assertTrue(comp_path.is_file())
            comp_text = assert_clean_utf8_lf(self, comp_path)
            for heading in (
                "# Component Contract — Glass Studio",
                "## Core Primitives & Token Bindings",
                "## Required State Matrix",
                "## UI Layer Boundary",
            ):
                self.assertIn(heading, comp_text)
            boundary_blob = "\n".join(extract_section_lines(comp_text, "## UI Layer Boundary"))
            for expected in ("src/ui/", "variant", "size", "nsh/base", "gpui-base"):
                self.assertIn(expected, boundary_blob)
            self.assertIn("feature", boundary_blob.lower())

            # design/motion.md preserves existing headings + adds ## Motion Inventory pre-coding table
            motion_path = root / "design" / "motion.md"
            self.assertTrue(motion_path.is_file())
            motion_text = assert_clean_utf8_lf(self, motion_path)
            for heading in (
                "# Motion Contract — Glass Studio",
                "## Duration & Easing Scale",
                "## Motion Inventory",
                "## Performance & Reduced Motion",
            ):
                self.assertIn(heading, motion_text)
            inv_lines = extract_section_lines(motion_text, "## Motion Inventory")
            inv_blob = "\n".join(inv_lines)
            table_rows = [line for line in inv_lines if line.lstrip().startswith("|")]
            self.assertGreaterEqual(len(table_rows), 4, f"expected header + separator + rows, got: {table_rows}")
            header_low = table_rows[0].lower()
            for col_token in ("control", "trigger", "transition", "duration", "spring", "api", "prefers-reduced-motion"):
                self.assertIn(col_token, header_low, f"missing column hint {col_token!r} in {table_rows[0]!r}")
            self.assertIn("prefers-reduced-motion", inv_blob)

            # validate roundtrip: 0 errors, no unexpected warnings
            val = run_cli_subprocess("validate", "--root", str(root), "--format", "json")
            self.assertEqual(val.returncode, 0, val.stdout + val.stderr)
            payload = json.loads(val.stdout)
            self.assertTrue(payload["ok"])
            self.assertEqual(payload["summary"]["errors"], 0, payload["errors"])
            warn_rules = {w["rule"] for w in payload["warnings"]}
            self.assertTrue(
                warn_rules.issubset({"lifecycle-status", "omitted-items"}),
                f"unexpected warnings: {payload['warnings']}",
            )


def snapshot(root: Path) -> dict[str, bytes | None]:
    return {p.relative_to(root).as_posix(): p.read_bytes() if p.is_file() else None
            for p in root.rglob("*")}


class IncrementalInitTests(unittest.TestCase):
    def test_help_and_backup_allow_manual_restoration_after_success(self) -> None:
        help_text = run_cli("init", "--help")
        self.assertEqual(help_text.returncode, 0)
        for token in (*LEGACY, *VISUAL, "--mode", "--add-modules", "--force", "--modules"):
            self.assertIn(token, help_text.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "app"
            main = write_utf8(root / "DESIGN.md", "# Chapter reader\n@design/icons.md\n")
            write_utf8(root / "design/icons.md", "Keep icons")
            before = snapshot(root)
            proc = run_cli_subprocess("init", "--root", str(root), "--add-modules", ",".join(VISUAL))
            self.assertEqual(proc.returncode, 0, proc.stderr)
            lines = proc.stdout.splitlines()
            backup, = [Path(line.removeprefix("backup: ")) for line in lines if line.startswith("backup: ")]
            created = {Path(line.removeprefix("wrote: ")) for line in lines if line.startswith("wrote: ")}
            self.assertEqual(created, {main, *(root / f"design/{name}.md" for name in VISUAL)})
            self.assertEqual(run_cli("validate", "--root", str(root), "--strict").returncode, 0)
            # Retain the added files outside the project while checking the restored tree.
            for path in created:
                path.rename(Path(tmp) / path.name)
            backup.rename(main)
            self.assertEqual(snapshot(root), before)
            self.assertEqual(run_cli("validate", "--root", str(root), "--strict").returncode, 0)

    def test_version_one_examples_match_incremental_cli_output(self) -> None:
        fixtures = SKILL_ROOT / "tests/fixtures/visual-effects/modules"
        for label in (*VISUAL, "linked"):
            with self.subTest(label=label), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp) / label
                write_utf8(root / "DESIGN.md", "---\nstatus: verified\n---\n# Chapter reader\n")
                names = ",".join(VISUAL) if label == "linked" else label
                proc = run_cli("init", "--root", str(root), "--add-modules", names)
                self.assertEqual(proc.returncode, 0, proc.stderr)
                expected = {p.relative_to(fixtures / label): p.read_text(encoding="utf-8")
                            for p in (fixtures / label).rglob("*.md")}
                self.assertEqual({p.relative_to(root): p.read_text(encoding="utf-8")
                                  for p in root.rglob("*.md")}, expected)
                self.assertEqual(run_cli("validate", "--root", str(root), "--strict").returncode, 0)

    def test_preserve_old_bytes_and_files_and_skip_repeated_add(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            main = root / "DESIGN.md"
            main.write_bytes((
                "\ufeff---\r\nstatus: verified\r\n---\r\n# 手写设计\r\n"
                "Keep @notes/custom.md and @design/icons.md\r\n"
                "`@design/effects.md` <!-- @design/shaders.md -->\r\n"
                "```md\r\n@design/scenes.md\r\n```\r\nFinal  "
            ).encode())
            write_utf8(root / "notes/custom.md", "Custom module")
            write_utf8(root / "design/icons.md", "Do not substitute the icon set")
            write_utf8(root / "design/shaders.md", "Preserve the hand-authored shader")
            before = snapshot(root)
            args = ("init", "--root", tmp, "--add-modules", "scenes,effects,scenes,shaders")
            proc = run_cli_subprocess(*args)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            after = snapshot(root)
            backup, = root.glob("DESIGN.md.bak-*")
            self.assertEqual(backup.read_bytes(), before["DESIGN.md"])
            self.assertEqual(after.keys() - before.keys(),
                             {backup.name, "design/effects.md", "design/scenes.md"})
            for path in before.keys() - {"DESIGN.md"}:
                self.assertEqual(after[path], before[path])
            self.assertTrue(main.read_bytes().startswith(before["DESIGN.md"]))
            appended = main.read_bytes()[len(before["DESIGN.md"]):].decode()
            self.assertEqual(re.findall(r"@design/(\w+)\.md", appended), ["scenes", "effects", "shaders"])
            self.assertNotIn("\n", appended.replace("\r\n", ""))
            self.assertIn('"refs": []', after["design/effects.md"].decode())
            self.assertEqual(run_cli("validate", "--root", tmp, "--strict").returncode, 0)
            repeat = run_cli(*args)
            self.assertEqual(repeat.returncode, 0, repeat.stderr)
            self.assertNotIn("backup:", repeat.stdout)
            self.assertEqual(snapshot(root), after)

    def test_additions_require_valid_main_and_only_canonical_visual_names(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            args = ("init", "--root", tmp, "--add-modules")
            self.assertEqual(run_cli(*args, "effects").returncode, 2)
            self.assertEqual(snapshot(root), {})
            for text in ("", "---\nstatus: unknown\n---", "# A\n@missing.md", "---\n# No end",
                         "# A\n```text\n", "# A\n<!--", "# A\n@../escape.md"):
                with self.subTest(text=text):
                    write_utf8(root / "DESIGN.md", text)
                    before = snapshot(root)
                    self.assertEqual(run_cli(*args, "effects").returncode, 2)
                    self.assertEqual(snapshot(root), before)
            write_utf8(root / "DESIGN.md", "# Existing")
            before = snapshot(root)
            for extra in (("",), ("effects,",), ("motion",), ("scenes,3d",), ("@scenes/hero",),
                          ("./design/scenes.md",), ("../effects",), ("scenes", "--mode", "capture"),
                          ("shaders", "--source", ""), ("shaders", "--name", "x"),
                          ("scenes", "--modules", "scenes"), ("effects", "--force")):
                with self.subTest(extra=extra):
                    self.assertEqual(run_cli(*args, *extra).returncode, 2)
                    self.assertEqual(snapshot(root), before)

    def test_conflicting_mount_alias_or_incremental_backup_is_not_overwritten(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch("design_catalog.datetime") as clock:
            clock.now.return_value = datetime(2026, 12, 28, 10, 0, 0, 123456)
            root = Path(tmp)
            write_utf8(root / "design/scenes.md", "My scene")
            for mount in ("@./design/scenes.md", "@design/Scenes.md", "@design/scenes.MD",
                          "@design/scenes.md @design/scenes.md", ""):
                with self.subTest(mount=mount):
                    if not mount:
                        write_utf8(root / "DESIGN.md.bak-20261228-100000-123456", "Keep me")
                    write_utf8(root / "DESIGN.md", "# Existing\n" + mount)
                    before = snapshot(root)
                    self.assertEqual(run_cli("init", "--root", tmp, "--add-modules",
                                             "effects,scenes").returncode, 2)
                    self.assertEqual(snapshot(root), before)


class InitWithoutHardLinksTests(unittest.TestCase):
    def test_creation_modes_publish_complete_files_without_hard_links(self) -> None:
        for mode, modules, error in (
            ("scratch", (), OSError(errno.ENOTSUP, "hard links unavailable")),
            ("adapt", LEGACY, OSError(errno.ENOTSUP, "hard links unavailable", None, 1)),
            ("capture", LEGACY + VISUAL, OSError(errno.ENOTSUP, "hard links unavailable", None, 50)),
        ):
            with self.subTest(mode=mode), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                args = ["init", "--root", tmp, "--mode", mode]
                if mode == "adapt":
                    args.extend(("--source", "Existing product"))
                if modules:
                    args.extend(("--modules", ",".join(modules)))
                with patch.object(os, "link", side_effect=error):
                    result = run_cli(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                expected = {"DESIGN.md"}
                if modules:
                    expected.add("design")
                    expected.update(f"design/{name}.md" for name in modules)
                self.assertEqual(set(snapshot(root)), expected)
                check = run_cli("validate", "--root", tmp, "--check-visual-modules")
                self.assertEqual(check.returncode, 0, check.stdout + check.stderr)

    def test_force_then_add_keeps_backups_and_case_without_hard_links(self) -> None:
        unavailable = OSError(errno.EOPNOTSUPP, "hard links unavailable")
        with tempfile.TemporaryDirectory() as tmp, patch.object(os, "link", side_effect=unavailable):
            root = Path(tmp)
            write_utf8(root / "design.md", "# Previous\n")
            write_utf8(root / "design/Routes.md", "handwritten")
            before = snapshot(root)
            create = ("init", "--root", tmp, "--mode", "scratch", "--modules", "routes")
            self.assertEqual(run_cli(*create).returncode, 3)
            self.assertEqual(snapshot(root), before)
            result = run_cli(*create, "--force")
            self.assertEqual(result.returncode, 0, result.stderr)
            files = snapshot(root)
            self.assertIn("DESIGN.md", files)
            self.assertIn("design/routes.md", files)
            for name in ("design.md", "design/Routes.md"):
                backup, = [key for key in files if key.startswith(name + ".bak-")]
                self.assertRegex(backup, r"\.bak-\d{8}-\d{6}$")
                self.assertEqual(files[backup], before[name])
            main = root / "design.md"
            (root / "DESIGN.md").rename(main)
            args = ("init", "--root", tmp, "--add-modules", "effects,shaders,scenes")
            result = run_cli(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            after = snapshot(root)
            self.assertTrue(after["design.md"].startswith(files["DESIGN.md"]))
            saved, = [key for key in after.keys() - files.keys() if ".bak-" in key]
            self.assertRegex(saved, r"^design\.md\.bak-\d{8}-\d{6}-\d{6}$")
            self.assertEqual(after[saved], files["DESIGN.md"])
            self.assertEqual(run_cli(*args).returncode, 0)
            self.assertEqual(snapshot(root), after)
            self.assertFalse(list(root.rglob("*.tmp")))

    def test_failed_force_restores_spelling_or_retains_the_displaced_backup(self) -> None:
        for conflict in ("none", "module", "main", "backup"):
            with self.subTest(conflict=conflict), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                write_utf8(root / "design.md", "# Original\n")
                write_utf8(root / "design/Routes.md", "Original routes")
                expected = snapshot(root)

                def unsupported(src, dst, **kwargs):
                    if conflict == "backup" and dst.name.startswith("Routes.md.bak-"):
                        dst.write_bytes(b"prior backup")
                    if dst.name == "motion.md":
                        if conflict == "main":
                            write_utf8(root / "editor.md", "my design").replace(root / "DESIGN.md")
                        if conflict != "module":
                            raise OSError(errno.EIO, "storage error")
                        dst.write_bytes(b"my motion")
                    raise OSError(errno.ENOTSUP, "no hard links")

                with patch.object(os, "link", unsupported):
                    result = run_cli("init", "--root", tmp, "--mode", "scratch", "--force",
                                     "--modules", "routes,motion")
                self.assertEqual(result.returncode, 2)
                if conflict == "main":
                    backup, = root.glob("*.bak-*")
                    expected[backup.name] = expected.pop("design.md")
                    expected["DESIGN.md"] = b"my design"
                elif conflict == "backup":
                    backup, = (root / "design").glob("Routes.md.bak-*")
                    expected[f"design/{backup.name}"] = b"prior backup"
                elif conflict == "module":
                    expected["design/motion.md"] = b"my motion"
                else:
                    self.assertIn("storage error", result.stderr)
                self.assertEqual(snapshot(root), expected)

    def test_changed_backup_does_not_leave_the_main_path_empty_on_rollback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            main = write_utf8(root / "DESIGN.md", "# Original\n")

            def unsupported(src, dst, **kwargs):
                if dst.name == "motion.md":
                    backup, = root.glob("*.bak-*")
                    backup.write_bytes(b"edited backup")
                    raise OSError(errno.EIO, "storage error")
                raise OSError(errno.ENOTSUP, "no hard links")

            with patch.object(os, "link", unsupported):
                result = run_cli("init", "--root", tmp, "--mode", "scratch", "--force",
                                 "--modules", "motion")
            self.assertEqual(result.returncode, 2)
            backup, = root.glob("*.bak-*")
            self.assertEqual(backup.read_bytes(), b"edited backup")
            self.assertEqual(set(root.iterdir()), {main, backup})
            self.assertIn(b"mode: scratch", main.read_bytes())

    def test_late_main_after_backup_is_neither_replaced_nor_rolled_back(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            main = write_utf8(root / "design.md", "# Original\n")
            read_bytes = Path.read_bytes

            def read(path):
                data = read_bytes(path)
                if ".bak-" in path.name and not main.exists():
                    main.write_bytes(b"another writer")
                return data

            with patch.object(os, "link", side_effect=OSError(errno.ENOSYS, "no links")), \
                    patch.object(Path, "read_bytes", read):
                result = run_cli("init", "--root", tmp, "--add-modules", "scenes")
            self.assertEqual(result.returncode, 2)
            backup, = root.glob("*.bak-*")
            self.assertEqual(snapshot(root), {"design.md": b"another writer", backup.name: b"# Original\n"})

    def test_replacement_during_rollback_backup_check_survives(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            main = write_utf8(root / "DESIGN.md", "# Original\n")
            read_bytes = Path.read_bytes

            def unsupported(src, dst, **kwargs):
                if dst.name == "motion.md":
                    write_utf8(root / "editor.md", "another writer")
                    raise OSError(errno.EIO, "storage error")
                raise OSError(errno.ENOTSUP, "no hard links")

            def read(path):
                data = read_bytes(path)
                editor = root / "editor.md"
                if ".bak-" in path.name and editor.exists():
                    editor.replace(main)
                return data

            with patch.object(os, "link", unsupported), patch.object(Path, "read_bytes", read):
                result = run_cli("init", "--root", tmp, "--mode", "scratch", "--force",
                                 "--modules", "motion")
            self.assertEqual(result.returncode, 2)
            backup, = root.glob("*.bak-*")
            self.assertEqual(snapshot(root), {"DESIGN.md": b"another writer", backup.name: b"# Original\n"})


class InitRejectionsAndOverwriteTests(unittest.TestCase):
    def test_unique_legacy_main_keeps_its_spelling(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            main = root / "design.md"
            write_utf8(main, "# Notes\n")
            args = ("init", "--root", tmp, "--add-modules", "effects")
            result = run_cli(*args)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("@design/effects.md", main.read_text(encoding="utf-8"))
            backup, = root.glob("*.bak-*")
            self.assertTrue(backup.name.startswith("design.md.bak-"))
            self.assertEqual(backup.read_bytes(), b"# Notes\n")
            before = snapshot(root)
            self.assertIn("design.md", [p.name for p in root.iterdir()])
            self.assertEqual(run_cli(*args).returncode, 0)
            self.assertEqual(snapshot(root), before)
            if not (root / "DESIGN.md").exists():
                write_utf8(root / "DESIGN.md", "# Second\n")
                before = snapshot(root)
                self.assertEqual(run_cli(*args).returncode, 2)
                self.assertEqual(snapshot(root), before)

    def test_repeated_module_options_cannot_hide_the_first_list(self) -> None:
        for option in ("--modules", "--add-modules"):
            with self.subTest(option=option), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                mode = ("--mode", "scratch") if option == "--modules" else ()
                if not mode:
                    write_utf8(root / "DESIGN.md", "# Notes\n")
                before = snapshot(root)
                for first in ("3d", "shaders"):
                    result = run_cli("init", "--root", tmp, *mode, option, first, option, "effects")
                    self.assertEqual(result.returncode, 2, result.stdout)
                    self.assertEqual(snapshot(root), before)

    def test_changed_contract_is_not_replaced_by_a_stale_plan(self) -> None:
        for replace in (False, True):
            with self.subTest(replace=replace), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                main = root / "DESIGN.md"
                write_utf8(main, "# Existing\n")
                render = dd.append_visual_mounts

                def concurrent_edit(original, modules):
                    planned = render(original, modules)
                    if replace:
                        other = root / "editor.md"
                        other.write_bytes(original)
                        other.replace(main)
                    else:
                        main.write_bytes(b"# Edited elsewhere\n")
                    return planned

                with patch.object(dd, "append_visual_mounts", concurrent_edit):
                    result = run_cli("init", "--root", tmp, "--add-modules", "effects")
                self.assertEqual(result.returncode, 2, result.stdout)
                self.assertEqual(main.read_bytes(), b"# Existing\n" if replace else b"# Edited elsewhere\n")
                self.assertEqual(list(root.iterdir()), [main])

    def test_swapped_staging_file_is_neither_published_nor_cleaned_up(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            main = write_utf8(root / "DESIGN.md", "# Original\n")
            link = os.link

            def exchange(src, dst, **kwargs):
                link(src, dst, **kwargs)
                if src == main:
                    stage, = root.glob(".*.tmp")
                    other = write_utf8(root / "editor.md", "# Concurrent work\n")
                    other.replace(stage)

            with patch.object(os, "link", exchange):
                result = run_cli("init", "--root", tmp, "--add-modules", "scenes")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(main.read_bytes(), b"# Original\n")
            foreign, = root.glob(".*.tmp")
            self.assertEqual(foreign.read_bytes(), b"# Concurrent work\n")
            self.assertEqual(set(root.iterdir()), {main, foreign})

    def test_exclusive_publish_preserves_a_late_module_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            main = write_utf8(root / "DESIGN.md", "# Original\n")
            conflict = root / "design/scenes.md"
            link = os.link

            def publish(src, dst, **kwargs):
                if dst == conflict:
                    conflict.write_bytes(b"my scene")
                link(src, dst, **kwargs)

            with patch.object(os, "link", publish):
                result = run_cli("init", "--root", tmp, "--add-modules", "effects,scenes")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(main.read_bytes(), b"# Original\n")
            self.assertEqual(conflict.read_bytes(), b"my scene")
            self.assertEqual(list(conflict.parent.iterdir()), [conflict])

    def test_rollback_keeps_another_writers_replacement(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            main = root / "DESIGN.md"
            write_utf8(main, "# Existing\n")
            real_open = Path.open

            def late_failure(path, mode="r", *args, **kwargs):
                if "x" in mode and "shaders.md" in path.name:
                    other = root / "editor.md"
                    other.write_bytes(b"# Concurrent work\n")
                    other.replace(main)
                    raise OSError("storage full")
                return real_open(path, mode, *args, **kwargs)

            with patch.object(Path, "open", late_failure):
                result = run_cli("init", "--root", tmp, "--mode", "scratch", "--force",
                                 "--modules", "effects,shaders")
            self.assertEqual(result.returncode, 2)
            self.assertEqual(main.read_bytes(), b"# Concurrent work\n")
            backup, = root.glob("*.bak-*")
            self.assertEqual(backup.read_bytes(), b"# Existing\n")
            self.assertEqual(set(root.iterdir()), {main, backup})

    def test_write_failure_restores_entire_tree(self) -> None:
        for args in (("--add-modules",), ("--mode", "scratch", "--force", "--modules"),
                     ("--mode", "scratch", "--modules")):
            with self.subTest(args=args), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                if args[0] == "--add-modules" or "--force" in args:
                    write_utf8(root / "DESIGN.md", "# Original\n")
                if "--force" in args:
                    write_utf8(root / "design/effects.md", "Restore this too")
                before = snapshot(root)
                real_open = Path.open

                def interrupted_open(path, mode="r", *params, **kwargs):
                    stream = real_open(path, mode, *params, **kwargs)
                    if path.parent == root / "design" and "shaders.md" in path.name and "x" in mode:
                        def interrupted_write(data):
                            self.assertTrue((root / "design/effects.md").is_file())
                            with stream:
                                stream.write(data[:10])
                            raise OSError("storage full")
                        return contextlib.nullcontext(SimpleNamespace(
                            write=interrupted_write, fileno=stream.fileno))
                    return stream

                with patch.object(Path, "open", interrupted_open):
                    proc = run_cli("init", "--root", tmp, *args, "effects,shaders")
                self.assertEqual(proc.returncode, 2, proc.stdout)
                self.assertIn("storage full", proc.stderr)
                self.assertEqual(snapshot(root), before)

    def test_conflicts_are_detected_before_backups_or_missing_module_writes(self) -> None:
        for conflict in ("design/Effects.md", "Design/scenes.md", "design/effects.md/", "design/"):
            with self.subTest(conflict=conflict), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                write_utf8(root / "DESIGN.md", "# Prior contract")
                if conflict == "design/":
                    write_utf8(root / "design", "not a directory")
                elif conflict.endswith("/"):
                    (root / conflict).mkdir(parents=True)
                else:
                    write_utf8(root / conflict, "Case conflict")
                before = snapshot(root)
                for args in (("--add-modules",), ("--mode", "scratch", "--force", "--modules")):
                    proc = run_cli("init", "--root", tmp, *args, "scenes,effects")
                    self.assertEqual(proc.returncode, 2, proc.stdout)
                    self.assertEqual(snapshot(root), before)

    def test_linked_targets_and_outside_directory_are_never_written(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            outside = write_utf8(Path(tmp) / "private", "outside")
            write_utf8(root / "DESIGN.md", "# Keep")
            (root / "design").mkdir()
            (root / "design/effects.md").hardlink_to(outside)
            other = Path(tmp) / "linked"
            write_utf8(other / "DESIGN.md", "# Keep")
            if os.name == "nt":
                # Junctions do not require Developer Mode on Windows.
                subprocess.run(["cmd", "/c", "mklink", "/J", str(other / "design"), str(root)],
                               capture_output=True, check=True)
            else:
                (other / "design").symlink_to(root, target_is_directory=True)
            for project in (root, other, other / "design"):
                for args in (("--add-modules",), ("--mode", "scratch", "--force", "--modules")):
                    with self.subTest(project=project, args=args):
                        before = snapshot(Path(tmp))
                        proc = run_cli("init", "--root", str(project), *args, "scenes,effects")
                        self.assertEqual(proc.returncode, 2)
                        self.assertEqual(snapshot(Path(tmp)), before)

    def test_force_backup_collision_refuses_every_write(self) -> None:
        with tempfile.TemporaryDirectory() as tmp, patch("design_catalog.datetime") as clock:
            clock.now.return_value = datetime(2026, 12, 28, 10, 0, 0)
            root = Path(tmp)
            write_utf8(root / "DESIGN.md", "# Prior")
            write_utf8(root / "design/scenes.md", "Old scene")
            write_utf8(root / "design/Scenes.md.bak-20261228-100000", "Older scene")
            before = snapshot(root)
            proc = run_cli("init", "--root", tmp, "--mode", "scratch", "--modules", "effects,scenes", "--force")
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertEqual(snapshot(root), before)

    def test_rejections_exit_2_with_zero_disk_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            proc_repro = run_cli_subprocess("init", "--mode", "reproduce", "--root", str(root))
            self.assertEqual(proc_repro.returncode, 2)
            self.assertIn("image-to-ui-skill", proc_repro.stderr)
            self.assertEqual(list(root.iterdir()), [])

            for argv in (
                ("init", "--mode", "bogus", "--root", str(root)),
                ("init", "--mode", "scratch", "--root", str(root), "--modules", "3d"),
                ("init", "--mode", "scratch", "--root", str(root), "--modules", "3d,scenes"),
                ("init", "--mode", "scratch", "--root", str(root), "--modules", "@scenes/hero"),
                ("init", "--mode", "scratch", "--root", str(root), "--modules", "design/scenes.md"),
                ("init", "--mode", "scratch", "--root", str(root), "--modules", "routes,shader"),
                ("init", "--mode", "scratch", "--root", str(root), "--modules", "unknown"),
                ("init", "--mode", "scratch", "--root", str(root), "--modules", ""),
                ("init", "--mode", "scratch", "--root", str(root / "does-not-exist")),
            ):
                with self.subTest(argv=argv):
                    proc = run_cli(*argv)
                    self.assertEqual(proc.returncode, 2)
                    self.assertEqual(list(root.iterdir()), [])

    def test_overwrite_protection_case_insensitive_and_partial_module_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            # Case 1: existing lowercase design.md without --force -> exit 3, untouched
            root1 = Path(tmp) / "case1"
            root1.mkdir()
            existing_design = write_utf8(root1 / "design.md", "# existing custom design\n")
            proc1 = run_cli("init", "--mode", "scratch", "--root", str(root1))
            self.assertEqual(proc1.returncode, 3)
            self.assertIn("--force", proc1.stderr)
            self.assertEqual(existing_design.read_text(encoding="utf-8"), "# existing custom design\n")

            # Case 2: existing design/routes.md without --force -> exit 3 AND DESIGN.md NOT created
            root2 = Path(tmp) / "case2"
            root2.mkdir()
            existing_route = write_utf8(root2 / "design" / "routes.md", "# hand-edited routes\n")
            proc2 = run_cli("init", "--mode", "scratch", "--root", str(root2), "--modules", "routes,motion")
            self.assertEqual(proc2.returncode, 3)
            self.assertIn("--force", proc2.stderr)
            self.assertEqual(existing_route.read_text(encoding="utf-8"), "# hand-edited routes\n")
            self.assertFalse((root2 / "DESIGN.md").exists())
            self.assertFalse((root2 / "design" / "motion.md").exists())

            # Case 3: both existing design.md and design/routes.md WITH --force -> both backed up & replaced
            root3 = Path(tmp) / "case3"
            root3.mkdir()
            write_utf8(root3 / "design.md", "# old design\n")
            write_utf8(root3 / "design" / "routes.md", "# old routes\n")
            proc3 = run_cli(
                "init",
                "--mode",
                "scratch",
                "--root",
                str(root3),
                "--modules",
                "routes,motion",
                "--force",
            )
            self.assertEqual(proc3.returncode, 0, proc3.stderr)
            design_backups = [p for p in root3.iterdir() if re.fullmatch(r"design\.md\.bak-\d{8}-\d{6}", p.name, re.I)]
            route_backups = [
                p for p in (root3 / "design").iterdir()
                if re.fullmatch(r"routes\.md\.bak-\d{8}-\d{6}", p.name, re.I)
            ]
            self.assertEqual(len(design_backups), 1)
            self.assertEqual(len(route_backups), 1)
            self.assertEqual(design_backups[0].read_text(encoding="utf-8"), "# old design\n")
            self.assertEqual(route_backups[0].read_text(encoding="utf-8"), "# old routes\n")
            self.assertIn("mode: scratch", (root3 / "DESIGN.md").read_text(encoding="utf-8"))
            self.assertIn("routes", (root3 / "design" / "routes.md").read_text(encoding="utf-8").lower())
            self.assertTrue((root3 / "design" / "motion.md").is_file())


if __name__ == "__main__":
    unittest.main()
