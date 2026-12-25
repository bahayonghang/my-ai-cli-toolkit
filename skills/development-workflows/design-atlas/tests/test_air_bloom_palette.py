#!/usr/bin/env python3
"""Tests for the air-bloom colourway dial engine, style:air-bloom entry, Gate 2a parity, and offline specimen."""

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
REPO_ROOT = SKILL_ROOT.parents[2]
CATALOG = SKILL_ROOT / "assets" / "catalog"
CLI = SKILL_ROOT / "scripts" / "design_catalog.py"
SLOP_CHECK = SKILL_ROOT / "scripts" / "slop_check.mjs"
SPECIMEN = SKILL_ROOT / "assets" / "reference" / "air-bloom" / "index.html"

sys.path.insert(0, str(SKILL_ROOT / "scripts"))
import palette  # noqa: E402

ENTRY = "style:air-bloom"
SPEC = palette.load_palettes()[ENTRY]

EXPECTED_PRESETS = (
    "glacier-mist",
    "peach-cloud",
    "sakura-silk",
    "citrus-sun",
    "wisteria-air",
    "matcha-dew",
    "coral-dawn",
    "honey-champagne",
    "lagoon-breeze",
    "rose-quartz",
)

EXPECTED_LIGHT_STOPS = {
    "glacier-mist": ("#A2EFE8", "#70C4FA", "#4E8BFF"),
    "peach-cloud": ("#FFABAB", "#FE9E8E", "#FB9D6A"),
    "sakura-silk": ("#FFD8E2", "#FAA6C4", "#E97EA6"),
    "citrus-sun": ("#FFE89B", "#FFBA70", "#FA845E"),
    "wisteria-air": ("#F7C2E4", "#C6A8FC", "#87A8FF"),
    "matcha-dew": ("#E3F4A0", "#96E0AA", "#4FC098"),
    "coral-dawn": ("#B2DAFF", "#FFB0BA", "#FC9272"),
    "honey-champagne": ("#F8E6C6", "#EBC194", "#D69470"),
    "lagoon-breeze": ("#C0F4DC", "#68D4DA", "#3B92E8"),
    "rose-quartz": ("#E6CCFA", "#F8AEBA", "#EE7F76"),
}

GENERIC_README_WORDS = {
    "community", "creator", "family", "security", "enterprise", "cloud",
    "analytics", "course", "recipe", "legal", "governance", "health",
    "contributing", "license", "support", "documentation",
    "社区", "创作者", "企业", "安全", "云服务", "云平台", "数据分析", "健康",
}

HEX = re.compile(r"^#[0-9A-F]{6}$")


def run_cli(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class AirBloomEngineTests(unittest.TestCase):
    def test_spec_structure_anchors_keywords_and_exact_light_stops(self) -> None:
        self.assertEqual(palette.model_of(SPEC), palette.MODEL_AIR_BLOOM)
        self.assertEqual(SPEC["default"], "glacier-mist")
        self.assertEqual(tuple(SPEC["presets"]), EXPECTED_PRESETS)
        self.assertEqual(SPEC["match_degrees"], 12)

        anchors = sorted(p["anchor"] for p in SPEC["presets"].values())
        circular_gaps = [b - a for a, b in zip(anchors, anchors[1:])] + [360 - anchors[-1] + anchors[0]]
        self.assertGreater(min(circular_gaps), SPEC["match_degrees"])

        seen_kw: dict[str, str] = {}
        for name, preset in SPEC["presets"].items():
            stops = (preset["bloom-start"], preset["bloom-mid"], preset["bloom-core"])
            self.assertEqual(stops, EXPECTED_LIGHT_STOPS[name], name)
            src = preset["source"]
            self.assertEqual(src["kind"], "first-party", name)
            self.assertEqual(src["license"], "MIT", name)
            self.assertEqual(src["adoption"], "color-stops-only", name)
            self.assertTrue((REPO_ROOT / src["license_file"]).is_file(), name)

            for role in palette.AIR_BLOOM_PRESET_ROLES:
                self.assertRegex(preset[role], HEX, f"{name}.{role}")
                self.assertRegex(preset["dark"][role], HEX, f"{name}.dark.{role}")

            self.assertGreaterEqual(len(preset["keywords_en"]), 4, name)
            self.assertGreaterEqual(len(preset["keywords_zh"]), 4, name)
            listed = {*preset["keywords_en"], *preset["keywords_zh"]}
            self.assertEqual(listed & GENERIC_README_WORDS, set(), name)
            for word in listed:
                self.assertNotIn(word, seen_kw, f"duplicate keyword {word} in {seen_kw.get(word)} and {name}")
                seen_kw[word] = name

    def test_all_ten_presets_pass_all_34_wcag_aa_gates(self) -> None:
        for name in EXPECTED_PRESETS:
            with self.subTest(preset=name):
                choice = palette.choose(SPEC, override=name)
                self.assertEqual(choice["palette"], name)
                light_rows = palette.gates(choice["colors"], theme="light", model=palette.MODEL_AIR_BLOOM)
                dark_rows = palette.gates(choice["dark"], theme="dark", model=palette.MODEL_AIR_BLOOM)
                self.assertEqual(len(light_rows), 19)
                self.assertEqual(len(dark_rows), 19)
                self.assertEqual(sum(r["min"] is not None for r in light_rows), 17)
                self.assertEqual(sum(r["min"] is not None for r in dark_rows), 17)
                self.assertEqual(
                    palette.failed_gates(choice["colors"], choice["dark"], model=palette.MODEL_AIR_BLOOM),
                    [],
                )

    def test_curated_only_hue_override_rejected_and_auto_fallback_works(self) -> None:
        with self.assertRaises(ValueError):
            palette.parse_override("hue:185", SPEC)
        with self.assertRaises(ValueError):
            palette.derive(185, SPEC)

        # Brand hue within 12 deg snaps to matching preset; outside 12 deg falls through to keywords/default.
        snap = palette.choose(SPEC, signal={"accent_var": "--primary", "accent_hue": 244, "accent_C": 0.14, "accent_hex": "#3B7CF6"})
        self.assertEqual(snap["palette"], "glacier-mist")

        outside = palette.choose(
            SPEC,
            signal={"accent_var": "--primary", "accent_hue": 110, "accent_C": 0.14, "accent_hex": "#7EA328"},
            prompt="打造一个抹茶茶室官网",
        )
        self.assertEqual(outside["palette"], "matcha-dew")
        self.assertTrue(any("outside 12°" in note for note in outside["notes"]))

        fallback = palette.choose(SPEC)
        self.assertEqual(fallback["palette"], "glacier-mist")
        self.assertIn("fallback", fallback["reason"])

    def test_fail_closed_css_and_unrounded_gate_failure(self) -> None:
        choice = palette.choose(SPEC, override="glacier-mist")
        broken_dark = {**choice["dark"], "accent-text": "#3A4B63"}
        failed = palette.failed_gates(choice["colors"], broken_dark, model=palette.MODEL_AIR_BLOOM)
        self.assertTrue(any(f.startswith("dark accent-text") for f in failed), failed)

        # CLI hue:185 exits 2 with zero disk writes.
        with tempfile.TemporaryDirectory() as td:
            res = run_cli("apply", ENTRY, "--root", td, "--palette", "hue:185")
            self.assertEqual(res.returncode, 2)
            self.assertEqual(list(Path(td).iterdir()), [])
            res_css = run_cli("palette", ENTRY, "--root", td, "--palette", "hue:185", "--format", "css")
            self.assertEqual(res_css.returncode, 2)
            self.assertEqual(res_css.stdout, "")


class AirBloomCatalogAndSlopCheckTests(unittest.TestCase):
    def test_first_party_and_styles_copies_are_byte_identical_utf8_lf(self) -> None:
        fp = (CATALOG / "first-party" / "air-bloom.md").read_bytes()
        st = (CATALOG / "styles" / "air-bloom.md").read_bytes()
        self.assertEqual(fp, st)
        self.assertNotIn(b"\r", fp)
        self.assertTrue(fp.endswith(b"\n"))

    def test_apply_render_and_strict_validate_all_ten_presets(self) -> None:
        for name in EXPECTED_PRESETS:
            with self.subTest(preset=name), tempfile.TemporaryDirectory() as td:
                res = run_cli("apply", ENTRY, "--root", td, "--palette", name)
                self.assertEqual(res.returncode, 0, res.stderr)
                design_path = Path(td) / "DESIGN.md"
                text = design_path.read_text(encoding="utf-8")
                self.assertIn("<!-- design-atlas: entry=style:air-bloom; source=first-party; license=MIT -->", text)
                self.assertIn(f"<!-- palette: {name};", text)
                for stop in EXPECTED_LIGHT_STOPS[name]:
                    self.assertIn(stop, text)
                val = run_cli("validate", "--root", td, "--strict")
                self.assertEqual(val.returncode, 0, val.stdout + val.stderr)

    def test_slop_check_auto_waives_declared_2a_and_fails_undeclared_purple_blue(self) -> None:
        for preset in ("wisteria-air", "rose-quartz"):
            with self.subTest(preset=preset), tempfile.TemporaryDirectory() as td:
                self.assertEqual(run_cli("apply", ENTRY, "--root", td, "--palette", preset).returncode, 0)
                css_res = run_cli("palette", ENTRY, "--root", td, "--palette", preset, "--format", "css")
                self.assertEqual(css_res.returncode, 0, css_res.stderr)
                self.assertIn("--bg-air-bloom:", css_res.stdout)

                clean_html = Path(td) / "index.html"
                clean_html.write_text(
                    f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Air Bloom Test</title><style>
{css_res.stdout}
:root {{ --font-body: "Plus Jakarta Sans", sans-serif; }}
html, body {{ margin: 0; overflow-x: clip; }}
body {{ background: var(--bg-air-bloom); color: var(--color-ink); font-family: var(--font-body); }}
.sheet {{ background: var(--color-surface); border: 1px solid var(--color-border-subtle); padding: 24px; }}
button {{ background: var(--color-accent-fill); color: var(--color-on-accent); border: none; padding: 10px 16px; }}
button:focus-visible {{ outline: 2px solid var(--color-accent-fill); outline-offset: 2px; }}
button:active {{ transform: translateY(1px); }}
button:disabled {{ opacity: 0.5; }}
@media (prefers-reduced-motion: reduce) {{ * {{ transition-duration: 0.01ms !important; }} }}
</style></head><body><main class="sheet"><h1>Air Bloom</h1><button type="button">Apply</button></main></body></html>
""",
                    encoding="utf-8",
                )
                chk = subprocess.run(
                    ["node", str(SLOP_CHECK), str(clean_html), "--design", str(Path(td) / "DESIGN.md"), "--json"],
                    capture_output=True, text=True, encoding="utf-8",
                )
                self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)
                payload = json.loads(chk.stdout)
                g2a = [f for f in payload["findings"] if f["gate"] == "2a"]
                self.assertTrue(g2a, f"{preset} expected Gate 2a declared waiver")
                for item in g2a:
                    self.assertEqual(item["grade"], "WAIVED")
                    self.assertEqual(item["waiver"], "declared")

                # Undeclared arbitrary purple-blue gradient must STILL FAIL Gate 2a.
                bad_html = Path(td) / "bad.html"
                bad_html.write_text(
                    """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Bad</title><style>
:root { --font-body: "Plus Jakarta Sans", sans-serif; }
html, body { margin: 0; overflow-x: clip; }
body { background: linear-gradient(135deg, #6366f1, #3b82f6); font-family: var(--font-body); }
</style></head><body><main><h1>Slop</h1></main></body></html>
""",
                    encoding="utf-8",
                )
                bad_chk = subprocess.run(
                    ["node", str(SLOP_CHECK), str(bad_html), "--design", str(Path(td) / "DESIGN.md"), "--json"],
                    capture_output=True, text=True, encoding="utf-8",
                )
                self.assertEqual(bad_chk.returncode, 1)
                bad_payload = json.loads(bad_chk.stdout)
                bad_2a = [f for f in bad_payload["findings"] if f["gate"] == "2a" and f["grade"] == "FAIL"]
                self.assertTrue(bad_2a, bad_payload)

    def test_offline_specimen_matches_all_300_tokens_zero_external_requests_and_passes_slop_check(self) -> None:
        html = SPECIMEN.read_text(encoding="utf-8")
        self.assertNotRegex(html, r"https?://")
        for name in EXPECTED_PRESETS:
            c_l = palette._preset(name, SPEC)
            c_d = palette._preset_dark(name, SPEC)
            for role in palette.AIR_BLOOM_ROLES:
                self.assertIn(f"--color-{role}: {c_l[role]};", html, f"light {name}.{role}")
                self.assertIn(f"--color-{role}: {c_d[role]};", html, f"dark {name}.{role}")
        chk = subprocess.run(
            ["node", str(SLOP_CHECK), str(SPECIMEN), "--design", str(CATALOG / "styles" / "air-bloom.md"), "--json"],
            capture_output=True, text=True, encoding="utf-8",
        )
        self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)
        payload = json.loads(chk.stdout)
        self.assertEqual(payload["summary"]["fail"], 0)
        self.assertEqual(payload["summary"]["reflex"], 0)


if __name__ == "__main__":
    unittest.main()
