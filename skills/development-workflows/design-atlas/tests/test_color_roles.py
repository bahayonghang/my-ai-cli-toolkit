"""Read-only Design Contract colour checks via design_catalog.py."""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CLI = Path(__file__).resolve().parents[1] / "scripts" / "design_catalog.py"


class ColorRoleTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.design = self.root / "DESIGN.md"

    def cli(self, *args, code=0):
        p = subprocess.run([sys.executable, "-X", "utf8", str(CLI), *args],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.returncode, code, p.stderr or p.stdout)
        if code != 2:
            self.assertEqual(p.stderr, "")
        return p.stdout

    def contract(self, colors):
        lines = ["---", "name: Example", "colors:"]
        lines.extend(f"  {key}: {json.dumps(value)}" for key, value in colors.items())
        self.design.write_text("\n".join([*lines, "---", "# Example", ""]), encoding="utf-8")

    def check(self, *args, code=0):
        return json.loads(self.cli("validate", "--design", str(self.design), "--check-color-roles",
                                   "--format", "json", *args, code=code))

    def seed(self, color="#0D9488"):
        return json.loads(self.cli("palette", "--seed", color, "--format", "json"))

    @staticmethod
    def flatten(seed):
        return {**seed["colors"], **{k + "-dark": v for k, v in seed["dark"]["colors"].items()}}

    def test_roundtrip_every_seed_pair_and_isolate_dark_warning(self):
        def by_identity(rows):
            index = {(r["mode"], r["state"], r["fg_role"], r["bg_role"]): r for r in rows}
            self.assertEqual(len(index), len(rows), "duplicate colour pair identity")
            return index

        for color in ("#0D9488", "#FFDA00"):
            seed = self.seed(color)
            colors = self.flatten(seed)
            self.contract(colors)
            result = self.check("--strict")
            self.assertEqual(result["diagnostics"], [])
            report = result["color_roles"]
            self.assertEqual(report["summary"]["tested"], 78)
            self.assertEqual(report["summary"]["report_only"], 6)
            expected = seed["contrast"] + seed["dark"]["contrast"]
            actual = [{k: row[k] for k in expected[0]} for row in report["pairs"]]
            self.assertEqual(by_identity(actual), by_identity(expected))

        colors["warning-text-dark"] = colors["warning-wash-dark"]
        self.contract(colors)
        result = self.check()
        failed = [r for r in result["color_roles"]["pairs"] if r["status"] == "fail"]
        self.assertTrue(all(r["mode"] == "dark" and r["fg_role"] == "warning-text" for r in failed))
        row, = [r for r in failed if r["bg_role"] == "warning-wash"]
        self.assertEqual(row["ratio"], 1)
        self.assertEqual(row["fg_line"], 4 + list(colors).index("warning-text-dark"))
        self.assertTrue(row["fix"])
        self.assertEqual(result["color_roles"]["summary"]["fail"], len(failed))
        self.assertEqual(len(result["warnings"]), len(failed))
        self.assertEqual(len(self.check("--strict", code=1)["errors"]), len(failed))

    def test_no_display_rounding_or_canvas_shortcut_and_no_duplicate_legacy_findings(self):
        self.contract({"ink": "#797677", "canvas": "#ffffff", "muted": "#767676",
                       "surface-raised": "#F5F5F5", "primary": "#0D9488", "on-primary": "#fff",
                       "accent": "#0D9488", "on-accent": "#fff"})
        result = self.check()
        report = result["color_roles"]
        self.assertEqual(report["summary"]["tested"], 6)
        self.assertEqual(report["summary"]["pass"], 1)
        self.assertEqual(report["summary"]["fail"], 5)
        self.assertEqual(report["summary"]["unverified"], 0)
        warnings = [(d["rule"], d["line"]) for d in result["warnings"]]
        self.assertEqual(warnings.count(("contrast-below-aa", 9)), 1)
        self.assertEqual(warnings.count(("contrast-below-aa", 11)), 1)
        self.assertEqual(len(warnings), 5)
        ratios = {(r["fg_role"], r["bg_role"]): r["ratio"] for r in report["pairs"]}
        self.assertAlmostEqual(ratios["ink", "canvas"], 4.4961, places=4)
        self.assertAlmostEqual(ratios["muted", "canvas"], 4.5422, places=4)
        self.assertAlmostEqual(ratios["muted", "surface-raised"], 4.1663, places=4)
        text = self.cli("validate", "--root", str(self.root), "--check-color-roles")
        self.assertIn("light default ink/canvas", text)
        self.assertIn("4.4961:1", text)
        self.assertIn("min 4.5:1", text)
        self.assertIn("fail=5", text)
        self.assertIn("unverified=0", text)

    def test_missing_evidence_only_for_applicable_roles_in_the_same_mode(self):
        self.contract({"ink": "#000", "canvas": "#fff", "surface": "#fff",
                       "on-dark": "#fff", "surface-dark": "#000"})
        report = self.check("--strict")["color_roles"]
        self.assertEqual(report["summary"]["tested"], 3)
        self.assertCountEqual([r["mode"] for r in report["pairs"]], ["light", "light", "dark"])
        self.contract({"ink-dark": "#fff", "canvas-dark": "#000"})
        report = self.check("--strict")["color_roles"]
        self.assertEqual(report["summary"]["tested"], 1)

        self.contract({"ink": "#000", "canvas": "#fff", "canvas-dark": "#000"})
        result = self.check()
        missing, = [r for r in result["color_roles"]["pairs"] if r["status"] == "unverified"]
        self.assertEqual((missing["mode"], missing["fg_role"], missing["bg_role"]), ("dark", "ink", "canvas"))
        self.assertIsNone(missing["fg"])
        self.assertIn("ink-dark", missing["reason"])
        self.assertEqual(missing["bg_line"], 6)

        for colors, reason in (({"ink": "#111"}, "background"),
                               ({"warning-wash-dark": "#000"}, "warning-text-dark"),
                               ({"on-primary": "#fff"}, "primary"),
                               ({"accent-pressed": "#fff"}, "on-accent")):
            with self.subTest(colors=colors):
                self.contract(colors)
                result = self.check()
                warning, = result["warnings"]
                self.assertEqual(warning["rule"], "color-role-unverified")
                report = result["color_roles"]
                self.assertTrue(report["summary"]["zero_coverage"])
                self.assertEqual(report["summary"]["unverified"], 1)
                self.assertIn(reason, report["pairs"][0]["reason"])

    def test_missing_shared_label_reports_each_state_but_one_cause(self):
        colors = self.flatten(self.seed())
        del colors["on-accent-dark"]
        self.contract(colors)
        result = self.check()
        self.assertEqual(len(result["warnings"]), 1)
        report = result["color_roles"]
        self.assertEqual(report["summary"]["tested"], 75)
        self.assertEqual(report["summary"]["unverified"], 3)
        missing = [r for r in report["pairs"] if r["status"] == "unverified"]
        self.assertEqual({r["state"] for r in missing}, {"default", "hover", "pressed"})
        self.assertTrue(all(r["mode"] == "dark" and r["fg_role"] == "on-accent" for r in missing))
        text = self.cli("validate", "--root", str(self.root), "--check-color-roles", "--strict", code=1)
        self.assertIn("dark pressed on-accent/accent-pressed", text)
        self.assertIn("on-accent-dark", text)
        self.assertIn("unverified=3", text)

    def test_missing_evidence_cycle_invalid_and_dangling_references(self):
        self.contract({"ink": "{colors.x}", "x": "{colors.ink}", "canvas": "#fff"})
        result = self.check()
        self.assertEqual(len(result["warnings"]), 1)
        row, = result["color_roles"]["pairs"]
        self.assertIn("cycle", row["reason"])
        self.assertTrue(row["fix"])
        self.assertEqual(row["fg_line"], 4)
        self.assertIsNone(row["ratio"])

        self.contract({"ink": "{colors.x}", "x": "{colors.absent}", "canvas": "#fff"})
        result = self.check(code=1)
        self.assertEqual([d["rule"] for d in result["diagnostics"]], ["dangling-token-ref"])
        row, = result["color_roles"]["pairs"]
        self.assertEqual(row["status"], "unverified")
        self.assertIn("colors.absent", row["reason"])

        self.contract({"on-danger": "{colors.danger-fill}"})
        result = self.check(code=1)
        self.assertEqual([d["rule"] for d in result["diagnostics"]], ["dangling-token-ref"])
        self.assertEqual(result["color_roles"]["summary"]["unverified"], 1)

        self.contract({"ink": "var(--missing)", "canvas": "#fff", "surface": "#fff"})
        result = self.check("--strict", code=1)
        self.assertEqual(len(result["errors"]), 1)
        self.assertEqual(result["color_roles"]["summary"]["unverified"], 2)
        row = result["color_roles"]["pairs"][0]
        self.assertIn("unparseable", row["reason"])
        self.assertEqual(row["fg"], "var(--missing)")
        self.assertEqual(row["bg"], "#fff")

        self.contract({"ink": "{colors.x}", "x": "{colors.y}", "y": "#000", "canvas": "#fff"})
        row, = self.check("--strict")["color_roles"]["pairs"]
        self.assertEqual((row["fg"], row["ratio"]), ("#000", 21))

    def test_each_reference_cycle_has_one_diagnostic_across_entry_points(self):
        self.contract({"ink": "{colors.muted}", "muted": "{colors.ink}", "canvas": "#fff",
                       "focus": "{colors.ink}", "control-edge": "{colors.control-edge}"})
        for args, code, field in [((), 0, "warnings"), (("--strict",), 1, "errors")]:
            with self.subTest(strict=bool(args)):
                result = self.check(*args, code=code)
                self.assertEqual(len(result[field]), 2)
                self.assertTrue(all("cycle" in d["message"] for d in result[field]))
                self.assertEqual(result["color_roles"]["summary"]["unverified"], 4)
                for row in result["color_roles"]["pairs"]:
                    self.assertIn("cycle", row["reason"])
                    self.assertIsNone(row["ratio"])

    def test_invalid_function_channels_are_not_measured_as_opaque_colors(self):
        self.contract({"canvas": "#fff", "ink": "rgba(0,0,0,0,0)", "control-edge": "rgb(0 0 0 0 / 1)",
                       "muted": "hsla(0,0%,0%,1,1)", "focus": "oklch(0 0 0 1)",
                       "body": "rgb(0 0 0 / 100%)", "text-primary": "rgba(0,0,0,1)"})
        report = self.check("--strict", code=1)["color_roles"]
        self.assertEqual(report["summary"]["tested"], 2)
        self.assertEqual(report["summary"]["pass"], 2)
        invalid = [r for r in report["pairs"] if r["status"] == "unverified"]
        self.assertCountEqual([r["fg_role"] for r in invalid], ["ink", "control-edge", "muted", "focus"])
        for row in invalid:
            self.assertIsNone(row["ratio"])
            self.assertIn("unparseable", row["reason"])
        legacy = json.loads(self.cli("validate", "--design", str(self.design), "--strict", "--format", "json"))
        self.assertEqual(legacy["diagnostics"], [])
        self.assertNotIn("color_roles", legacy)

    def test_invalid_reference_diagnostics_follow_the_terminal_token(self):
        self.contract({"canvas": "#fff", "ink": "{colors.shared}", "muted": "{colors.alias}",
                       "alias": "{colors.shared}", "shared": "var(--missing)",
                       "focus": "{colors.distinct}", "distinct": "var(--missing)"})
        for args, code, field in [((), 0, "warnings"), (("--strict",), 1, "errors")]:
            with self.subTest(strict=bool(args)):
                result = self.check(*args, code=code)
                self.assertEqual(len(result[field]), 2)
                report = result["color_roles"]
                self.assertEqual(report["summary"]["unverified"], 3)
                self.assertTrue(report["summary"]["zero_coverage"])
                for row in report["pairs"]:
                    token = "colors.distinct" if row["fg_role"] == "focus" else "colors.shared"
                    self.assertIn(token, row["reason"])
                    self.assertEqual(row["fg"], "var(--missing)")
                    self.assertIsNone(row["ratio"])

    def test_complete_role_literals_are_required_before_measuring(self):
        for value in ("hsl(0,0%,0%oops)", "hsla(0 0% 0%% / 1)", "hsl(0,0,0%)",
                      "rgb(0%,0,0)", "rgb(0,0,0 / 1)", "rgb(0 0 0 /)", "rgb(0,,0,0)",
                      "rgba(0,0,0,100 %)", "rgb(0 0 nan)", "rgb(1e999 0 0)",
                      "oklch(0 0 inf)", "oklch(0 0 0%)", "oklch(0 0 0 / 1junk)",
                      "#12345", "#1234567"):
            with self.subTest(value=value):
                self.contract({"control-edge": value, "canvas": "#fff"})
                report = self.check()["color_roles"]
                row, = report["pairs"]
                self.assertEqual(row["status"], "unverified")
                self.assertIsNone(row["ratio"])
                self.assertIn("unparseable", row["reason"])
                self.assertTrue(report["summary"]["zero_coverage"])

        self.contract({"ink": "hsl(0,0%,0%)", "muted": "hsla(0deg 0% 0% / 1)",
                       "body": "rgb(0%,0%,0%)", "text-primary": "oklch(0% 0 0deg)",
                       "control-edge": "rgb(0 0% 0 / 100%)", "canvas": "#fff"})
        report = self.check("--strict")["color_roles"]
        self.assertEqual(report["summary"]["pass"], 5)
        self.assertTrue(all(row["ratio"] == 21 for row in report["pairs"]))

    def test_role_measurement_requires_supported_channel_ranges(self):
        for value in ("oklch(101% 0 0)", "oklch(110% 0 0)", "oklch(1.1 0 0)",
                      "oklch(-0.1 0 0)", "oklch(-1% 0 0)", "oklch(0.5 -0.1 0)",
                      "oklch(0.5 -1% 0)", "oklch(0.5 101% 0)", "oklch(0.5 0.41 0)",
                      "rgb(256 0 0)", "rgb(-1 0 0)",
                      "rgb(0 0 101%)", "hsl(0 110% 10%)", "hsl(0 0% 101%)",
                      "rgb(0 0 0 / -0.1)", "oklch(0 0 0 / 101%)"):
            with self.subTest(value=value):
                self.contract({"control-edge": value, "canvas": "#fff"})
                report = self.check("--strict", code=1)["color_roles"]
                row, = report["pairs"]
                self.assertEqual(row["status"], "unverified")
                self.assertIsNone(row["ratio"])
                self.assertTrue(row["reason"])
                self.assertTrue(report["summary"]["zero_coverage"])

        self.contract({"canvas": "#fff", "ink": "oklch(100% 0% 720deg)",
                       "muted": "oklch(1 0 -60)", "body": "oklch(0% 0 0)",
                       "text-primary": "oklch(0 0 0)", "control-edge": "rgb(255 255 255)",
                       "focus": "hsl(360 0% 100% / 100%)"})
        rows = self.check()["color_roles"]["pairs"]
        self.assertEqual({r["fg_role"]: (r["status"], r["ratio"]) for r in rows}, {
            "ink": ("fail", 1), "muted": ("fail", 1), "body": ("pass", 21),
            "text-primary": ("pass", 21), "control-edge": ("fail", 1), "focus": ("fail", 1),
        })

    def test_translucent_edge_and_text_have_distinct_safe_suffixes(self):
        self.contract({"surface": "rgba(255,255,255,0.80)", "ink": "#888888",
                       "control-edge": "#888888", "border-subtle": "#888888"})
        result = self.check()
        report = result["color_roles"]
        self.assertEqual(report["summary"]["tested"], 2)
        self.assertEqual(report["summary"]["fail"], 2)
        self.assertEqual(report["summary"]["report_only"], 1)
        for rows, key in ((result["warnings"], "fg"), (report["pairs"], "fg_role")):
            by_fg = {row[key]: row for row in rows}
            edge, ink = by_fg["control-edge"], by_fg["ink"]
            self.assertEqual(edge["min"], 3)
            self.assertEqual(edge["min_safe_alpha"], 0.93)
            self.assertIsNone(ink["min_safe_alpha"])
            self.assertLess(edge["ratio_on_black"], 3)
            self.assertGreater(edge["ratio_on_white"], 3)
            self.assertEqual(edge["worst_backdrop"], "#000000")
        self.assertEqual([(d["rule"], d["line"]) for d in result["warnings"]],
                         [("translucent-contrast-below-aa", 4)] * 2)

        self.contract({"ink": "rgba(255,255,255,0.459)", "canvas": "rgba(0,0,51,0.90)"})
        row, = self.check()["color_roles"]["pairs"]
        self.assertIsNone(row["min_safe_alpha"])
        self.assertEqual(row["feasible_alpha_bands"], [[0.92, 0.97]])
        self.assertIn("adjust foreground", row["fix"])

    def test_translucent_exemption_requires_original_pair_and_provenance(self):
        self.cli("apply", "style:air-bloom", "--palette", "glacier-mist", "--root", str(self.root))
        original = self.design.read_text(encoding="utf-8")
        for before, after, expected in (("", "", "exempt"),
                                         ('muted: "#4A5666"', 'muted: "#64748B"', "fail"),
                                         ("255,255,255,0.78", "255,255,255,0.776", "fail"),
                                         ("255,255,255,0.78", "255,255,255,0.7800001", "fail"),
                                         ("source=first-party", "source=unknown", "fail")):
            with self.subTest(before=before):
                self.design.write_text(original.replace(before, after, 1), encoding="utf-8")
                result = self.check()
                row, = [r for r in result["color_roles"]["pairs"]
                        if (r["mode"], r["fg_role"], r["bg_role"]) == ("light", "muted", "surface")]
                self.assertEqual(row["status"], expected)
                matches = [d for d in result["warnings"] if (d.get("fg"), d.get("bg")) == ("muted", "surface")]
                self.assertEqual(len(matches), int(expected == "fail"))

    def test_ink_paper_only_shares_labels_with_catalog_provenance(self):
        self.cli("apply", "style:ink-paper", "--palette", "flexoki", "--root", str(self.root))
        original = self.design.read_text(encoding="utf-8")
        report = self.check()["color_roles"]
        self.assertEqual(report["summary"]["unverified"], 0)
        shared = [r for r in report["pairs"] if r.get("source") == "style:ink-paper (semantic-ink)"]
        self.assertEqual(len(shared), 8)
        self.assertTrue(all(r["fg_role"] == "on-accent" for r in shared))
        self.assertIn("style:ink-paper (semantic-ink)",
                      self.cli("validate", "--check-color-roles", "--root", str(self.root)))

        dedicated = original.replace("colors:\n", 'colors:\n  on-danger-dark: "{colors.danger-fill-dark}"\n', 1)
        self.design.write_text(dedicated, encoding="utf-8")
        row, = [r for r in self.check()["color_roles"]["pairs"]
                if (r["mode"], r["bg_role"]) == ("dark", "danger-fill")]
        self.assertEqual((row["fg_role"], row["status"]), ("on-danger", "fail"))

        for forged in (original.replace("source=first-party", "source=other"),
                       original.replace("palette: flexoki;", "palette: unknown;")):
            self.design.write_text(forged, encoding="utf-8")
            self.assertEqual(self.check()["color_roles"]["summary"]["unverified"], 8)

        colors = self.flatten(self.seed())
        del colors["on-danger-dark"]
        self.contract(colors)
        missing, = [r for r in self.check()["color_roles"]["pairs"] if r["status"] == "unverified"]
        self.assertEqual((missing["mode"], missing["fg_role"]), ("dark", "on-danger"))

    def test_ink_paper_mirrors_shared_fills_and_prefers_local_dedicated_labels(self):
        self.cli("apply", "style:ink-paper", "--palette", "flexoki", "--root", str(self.root))
        original = self.design.read_text(encoding="utf-8")
        broken = "".join(line for line in original.splitlines(keepends=True)
                         if not line.startswith("  danger-fill-dark:"))
        for label, contract in (("on-accent", broken),
                                ("on-danger", broken.replace("colors:\n", 'colors:\n  on-danger-dark: "#fff"\n', 1))):
            with self.subTest(label=label):
                self.design.write_text(contract, encoding="utf-8")
                result = self.check("--strict", code=1)
                row, = [r for r in result["color_roles"]["pairs"] if r["status"] == "unverified"]
                self.assertEqual((row["mode"], row["fg_role"], row["bg_role"]), ("dark", label, "danger-fill"))
                self.assertIn("missing colors.danger-fill-dark", row["reason"])
                self.assertIsNone(row["bg"])
                self.assertIsNone(row["ratio"])
                if label == "on-accent":
                    self.assertEqual(row["source"], "style:ink-paper (semantic-ink)")

    def test_mirrored_state_is_missing_but_other_surfaces_are_optional(self):
        self.contract({"canvas": "#fff", "surface": "#fff", "canvas-dark": "#000",
                       "ink": "#000", "ink-dark": "#fff", "accent-pressed": "#fff",
                       "on-accent": "#000", "on-accent-dark": "#fff"})
        report = self.check()["color_roles"]
        self.assertEqual(report["summary"]["tested"], 4)
        row, = [r for r in report["pairs"] if r["status"] == "unverified"]
        self.assertEqual((row["mode"], row["state"]), ("dark", "pressed"))
        self.assertIn("accent-pressed-dark", row["reason"])
        self.assertIsNone(row["bg"])

    def test_decorative_pairs_are_not_coverage(self):
        self.contract({"border-subtle": "#fff", "surface": "#fff"})
        result = self.check()
        warning, = result["warnings"]
        self.assertEqual(warning["rule"], "color-roles-zero-coverage")
        counts = result["color_roles"]["summary"]
        self.assertEqual((counts["tested"], counts["report_only"]), (0, 1))

    def test_css_drift_is_not_contract_contrast_and_all_checks_are_read_only(self):
        self.contract({"canvas": "#fff", "ink": "#000", "canvas-dark": "#000", "ink-dark": "#fff"})
        css = self.root / "tokens.css"
        css.write_text(":root { --color-ink: #000; } .dark { --color-ink: #fff; }", encoding="utf-8")

        def snapshot():
            return {p.name: p.read_bytes() for p in self.root.iterdir()}

        before = snapshot()
        report = self.check("--check-drift", "--strict")["color_roles"]
        self.assertEqual(report["summary"]["pass"], 2)
        self.assertEqual(report["source"], "DESIGN.md")
        self.assertEqual(snapshot(), before)
        css.write_text(":root { --color-ink: #000; } .dark { --color-ink: #000; }", encoding="utf-8")
        before = snapshot()
        self.assertEqual(self.check("--strict")["diagnostics"], [])
        result = self.check("--check-drift", "--strict", code=1)
        self.assertEqual(result["color_roles"], report)
        drift, = result["diagnostics"]
        self.assertEqual((drift["rule"], drift["token"]), ("token-drift", "colors.ink-dark"))
        self.assertEqual((drift["css_var"], drift["css_value"]), ("--color-ink", "#000"))
        self.assertEqual(snapshot(), before)

    def test_missing_contract_and_brand_only_are_not_successful_checks(self):
        root = ("validate", "--root", str(self.root))
        self.assertEqual(self.cli(*root, "--check-color-roles", code=2), "")
        self.assertFalse(self.design.exists())
        self.contract({"brand": "#0D9488"})
        for strict in (False, True):
            args = ("--strict",) if strict else ()
            legacy = json.loads(self.cli(*root, "--format", "json", *args))
            self.assertNotIn("color_roles", legacy)
            self.assertEqual(legacy["diagnostics"], [])
            result = self.check(*args, code=int(strict))
            summary = result["color_roles"]["summary"]
            self.assertTrue(summary["zero_coverage"])
            self.assertEqual(summary["tested"], 0)
            finding, = result["diagnostics"]
            self.assertEqual(finding["rule"], "color-roles-zero-coverage")
            self.assertEqual(finding["severity"], "ERROR" if strict else "WARN")
        text = self.cli(*root, "--check-color-roles")
        self.assertIn("zero coverage", text)
        self.assertNotIn("PASS", text)
