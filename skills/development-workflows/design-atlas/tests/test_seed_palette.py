"""CLI acceptance tests for brand seeds. Recompute every ratio from the export."""
from __future__ import annotations

import colorsys
import contextlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "scripts" / "design_catalog.py"
sys.path.insert(0, str(CLI.parent))
import design_catalog  # noqa: E402

SURFACES = ("canvas", "surface", "surface-raised")
FAMILIES = ("accent", "success", "warning", "danger", "info")


def run(*args, cli=CLI):
    return subprocess.run([sys.executable, "-X", "utf8", str(cli), *args],
                          capture_output=True, text=True, encoding="utf-8")


def luminance(color):
    channels = (v / 255 for v in bytes.fromhex(color[1:]))
    r, g, b = (v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg, bg):
    low, high = sorted((luminance(fg), luminance(bg)))
    return (high + 0.05) / (low + 0.05)


def expected_pairs():
    pairs = {("hover", "on-accent", "accent-hover"): 4.5,
             ("pressed", "on-accent", "accent-pressed"): 4.5}
    for bg in SURFACES:
        for fg in ("ink", "muted", *(f"{family}-text" for family in FAMILIES)):
            pairs["default", fg, bg] = 4.5
        pairs["default", "control-edge", bg] = 3
        pairs["focus-visible", "focus", bg] = 3
        pairs["default", "border-subtle", bg] = None
    for family in FAMILIES:
        state = "selected" if family == "accent" else "default"
        pairs[state, f"{family}-text", f"{family}-wash"] = 4.5
        pairs["default", f"on-{family}", f"{family}-fill"] = 4.5
    return pairs


class SeedPaletteTests(unittest.TestCase):
    def palette(self, seed):
        result = run("palette", "--seed", seed, "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")
        return json.loads(result.stdout)

    def test_seed_invocation_is_exclusive_and_independent_of_catalog_or_project(self):
        seed = ("--seed", "#0D9488")
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            project = base / "project"
            project.mkdir()
            (project / "style.css").write_bytes(b":root { --brand: #FF0000; }")
            (project / "DESIGN.md").write_bytes(b"leave this alone\r\n")
            isolated = base / "scripts"
            shutil.copytree(CLI.parent, isolated, ignore=shutil.ignore_patterns("__pycache__"))
            cli = isolated / CLI.name

            def snapshot():
                return {p.relative_to(project): p.read_bytes() for p in project.rglob("*") if p.is_file()}

            before = snapshot()
            for args in (
                ("palette",), ("palette", "--seed"), ("palette", "--seed", "#ABC"),
                ("palette", "--seed", "AABBCC"), ("palette", "--seed", "#GGGGGG"),
                ("palette", "--seed", "#ABCD"), ("palette", "--seed", "#AABBCCDD"),
                ("palette", "--seed", " #AABBCC"), ("palette", "style:airy-glass", *seed),
                ("palette", *seed, "--palette", "auto"), ("palette", *seed, "--prompt", ""),
                ("apply", "style:airy-glass", *seed),
            ):
                with self.subTest(args=args):
                    error = run(*args, "--root", str(project), cli=cli)
                    self.assertEqual((error.returncode, error.stdout), (2, ""), error.stderr)
                    self.assertIn("usage:", error.stderr)
            args = ("palette", *seed, "--format", "json")
            expected = run(*args, "--root", td)
            self.assertEqual(expected.returncode, 0, expected.stderr)
            for _ in range(2):
                actual = run(*args, "--root", str(project), cli=cli)
                self.assertEqual(actual.returncode, 0, actual.stderr)
                self.assertEqual(actual.stdout, expected.stdout)
            self.assertEqual(snapshot(), before)

    def test_brand_adjustments_neutrals_and_risk_cues(self):
        def rgb(value):
            return bytes.fromhex(value[1:])

        for seed in ("#808080", "#808081", "#FF0000", "#FFDA00", "#000000", "#FFFFFF"):
            data = self.palette(seed)
            notes = " ".join(data["notes"])
            self.assertIn("selected", notes)
            self.assertIn("icon", notes)
            self.assertIn("label", notes)
            changed = {}
            for change in data["adjustments"]:
                mode, role = change["mode"], change["role"]
                group = {"light": data, "dark": data["dark"]}[mode]
                self.assertEqual(change["final"], group["colors"][role])
                self.assertRegex(change["original"], r"^#[0-9A-F]{6}$")
                self.assertNotEqual(change["original"], change["final"])
                self.assertTrue(change["reason"])
                self.assertNotIn((mode, role), changed)
                changed[mode, role] = change["original"]
            for mode, group in (("light", data), ("dark", data["dark"])):
                colors = group["colors"]
                if seed in ("#808080", "#808081"):
                    for role in (*SURFACES, "accent-hover", "accent-pressed", "accent-wash"):
                        self.assertEqual(len(set(rgb(colors[role]))), 1)
                    for family in ("success", "warning", "info", "danger"):
                        self.assertGreater(len(set(rgb(colors[f"{family}-fill"]))), 1)
                if seed in ("#FF0000", "#FFDA00"):
                    self.assertGreater(len(set(rgb(colors["surface"]))), 1)
                    self.assertIn("conflict", notes)
                    self.assertIn("danger" if seed == "#FF0000" else "warning", notes)
                    for role in ("danger-fill", "warning-fill"):
                        # A second shade of red/yellow isn't a distinct risk hue.
                        action = colorsys.rgb_to_hsv(*rgb(seed))[0]
                        risk = colorsys.rgb_to_hsv(*rgb(colors[role]))[0]
                        self.assertNotEqual(round(action * 12) % 12, round(risk * 12) % 12)
                if (seed, mode) in (("#FFFFFF", "light"), ("#000000", "dark")):
                    self.assertEqual(changed[mode, "accent-text"], seed)
                    self.assertIn(mode, notes)
                    self.assertIn("control-edge", notes)
                    self.assertIn(seed, [colors[bg] for bg in SURFACES])

    def test_default_text_and_each_css_block_match_json(self):
        seed = "#FFDA00"
        data = self.palette(seed)
        text = run("palette", "--seed", seed)
        self.assertEqual(text.returncode, 0, text.stderr)
        self.assertIn("seed: " + seed, text.stdout)
        for note in data["notes"]:
            self.assertIn(note, text.stdout)
        for change in data["adjustments"]:
            self.assertIn(change["reason"], text.stdout)
        for group in (data, data["dark"]):
            for role, value in group["colors"].items():
                self.assertIn(f"{role}: {value}", text.stdout)
            for row in group["contrast"]:
                self.assertIn(f"{row['mode']} {row['state']} {row['fg_role']}/{row['bg_role']}", text.stdout)
        css = run("palette", "--seed", seed, "--format", "css")
        self.assertEqual(css.returncode, 0, css.stderr)
        blocks = re.fullmatch(
            r'\s*:root\s*\{([^{}]+)\}\s*'
            r'@media\s*\(prefers-color-scheme:\s*dark\)\s*\{\s*'
            r':root:not\(\[data-theme="light"\]\)\s*\{([^{}]+)\}\s*\}\s*'
            r':root\[data-theme="dark"\]\s*\{([^{}]+)\}\s*', css.stdout)
        self.assertIsNotNone(blocks, css.stdout)
        for body, mode in zip(blocks.groups(), ("light", "dark", "dark")):
            colors = data["colors"] if mode == "light" else data["dark"]["colors"]
            self.assertCountEqual([line.strip() for line in body.split(";") if line.strip()],
                                  [f"color-scheme: {mode}", *(f"--color-{r}: {c}" for r, c in colors.items())])

    def test_dark_failure_or_missing_label_blocks_css_only(self):
        # Start with a real export. Cached pass rows must not mask changed colours.
        data = self.palette("#0D9488")
        dark = data["dark"]["colors"]
        dark["warning-fill"] = "#FFFFFF"
        for value, status in (("#797677", "fail"), (None, "unverified"), ("#ABC", "unverified")):
            if value is not None:
                dark["on-warning"] = value
            else:
                del dark["on-warning"]
            for fmt in ("css", "text", "json"):
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = design_catalog.show_seed(data, fmt)
                self.assertEqual(code, 1)
                self.assertIn("dark default on-warning/warning-fill", err.getvalue())
                self.assertIn(status, err.getvalue())
                self.assertNotIn("light ", err.getvalue())
                if fmt == "css":
                    self.assertEqual(out.getvalue(), "")
                elif fmt == "text":
                    self.assertIn("dark default on-warning/warning-fill", out.getvalue())
                    self.assertIn(status, out.getvalue())
                else:
                    report = json.loads(out.getvalue())
                    rows = report["contrast"] + report["dark"]["contrast"]
                    bad, = [r for r in rows if r["status"] not in ("pass", "report_only")]
                    self.assertEqual((bad["mode"], bad["fg_role"], bad["status"]), ("dark", "on-warning", status))
                    if status == "fail":
                        self.assertAlmostEqual(bad["ratio"], 4.4961, places=4)
                        self.assertEqual(f"{bad['ratio']:.2f}", "4.50")
                    else:
                        self.assertIsNone(bad["fg"])
                        self.assertIsNone(bad["ratio"])

    def test_final_srgb_pairs_and_preferred_foreground(self):
        expected = expected_pairs()
        roles = {role for _, fg, bg in expected for role in (fg, bg)}
        for seed in ("#0d9488", "#FFDA00", "#133174", "#FF0000", "#808080", "#808081",
                     "#000000", "#FFFFFF", "#0000FF", "#000080", "#797677"):
            with self.subTest(seed=seed):
                data = self.palette(seed)
                self.assertEqual((data["kind"], data["schema_version"], data["seed"]),
                                 ("seed", 1, seed.upper()))
                for mode, group in (("light", data), ("dark", data["dark"])):
                    colors = group["colors"]
                    self.assertEqual(set(colors), roles)
                    for value in colors.values():
                        self.assertRegex(value, r"^#[0-9A-F]{6}$")
                    self.assertEqual(colors["accent-fill"], seed.upper())
                    best = max(("#000000", "#FFFFFF"), key=lambda c: ratio(c, seed))
                    self.assertEqual(colors["on-accent"], best)
                    self.assertEqual(len({colors[f"accent-{s}"] for s in ("fill", "hover", "pressed")}), 3)
                    layers = [luminance(colors[s]) for s in SURFACES]
                    self.assertEqual(sorted(layers), layers)
                    self.assertLess(layers[0], layers[-1])
                    remaining = expected.copy()
                    for row in group["contrast"]:
                        self.assertEqual(row["mode"], mode)
                        fg, bg = row["fg_role"], row["bg_role"]
                        minimum = remaining.pop((row["state"], fg, bg))
                        self.assertEqual(row["min"], minimum)
                        self.assertEqual((row["fg"], row["bg"]), (colors[fg], colors[bg]))
                        measured = ratio(colors[fg], colors[bg])
                        self.assertAlmostEqual(row["ratio"], measured, places=12)
                        if minimum is None:
                            self.assertEqual(row["status"], "report_only")
                        else:
                            self.assertGreaterEqual(measured, minimum, row)
                            self.assertEqual(row["status"], "pass")
                    self.assertFalse(remaining)
