#!/usr/bin/env python3
"""Tests for first-party style:ink-paper and its flagship Flexoki colourway (#95)."""

from __future__ import annotations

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
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import design_catalog as dc  # noqa: E402
import palette  # noqa: E402

ENTRY = "style:ink-paper"
HEX_RE = re.compile(r"^#[0-9A-F]{6}$")
SHA40_RE = re.compile(r"^[0-9a-f]{40}$")

# Official Flexoki 15 neutral tones + 8x10 common ink subset from
# kepano/flexoki@8d723bac4a9ac46adfdf99d42155286977aac72a:css/flexoki.css (95 colours total).
FLEXOKI_NEUTRALS = {
    "paper": "#FFFCF0",
    "50": "#F2F0E5",
    "100": "#E6E4D9",
    "150": "#DAD8CE",
    "200": "#CECDC3",
    "300": "#B7B5AC",
    "400": "#9F9D96",
    "500": "#878580",
    "600": "#6F6E69",
    "700": "#575653",
    "800": "#403E3C",
    "850": "#343331",
    "900": "#282726",
    "950": "#1C1B1A",
    "black": "#100F0F",
}

FLEXOKI_INK_STEPS = ("50", "100", "200", "300", "400", "500", "600", "700", "800", "900")
FLEXOKI_INKS = {
    "red": ["#FFE1D5", "#FFCABB", "#F89A8A", "#E8705F", "#D14D41", "#C03E35", "#AF3029", "#942822", "#6C201C", "#3E1715"],
    "orange": ["#FFE7CE", "#FED3AF", "#F9AE77", "#EC8B49", "#DA702C", "#CB6120", "#BC5215", "#9D4310", "#71320D", "#40200D"],
    "yellow": ["#FAEEC6", "#F6E2A0", "#ECCB60", "#DFB431", "#D0A215", "#BE9207", "#AD8301", "#8E6B01", "#664D01", "#3A2D04"],
    "green": ["#EDEECF", "#DDE2B2", "#BEC97E", "#A0AF54", "#879A39", "#768D21", "#66800B", "#536907", "#3D4C07", "#252D09"],
    "cyan": ["#DDF1E4", "#BFE8D9", "#87D3C3", "#5ABDAC", "#3AA99F", "#2F968D", "#24837B", "#1C6C66", "#164F4A", "#122F2C"],
    "blue": ["#E1ECEB", "#C6DDE8", "#92BFDB", "#66A0C8", "#4385BE", "#3171B2", "#205EA6", "#1A4F8C", "#163B66", "#12253B"],
    "purple": ["#F0EAEC", "#E2D9E9", "#C4B9E0", "#A699D0", "#8B7EC8", "#735EB5", "#5E409D", "#4F3685", "#3C2A62", "#261C39"],
    "magenta": ["#FEE4E5", "#FCCFDA", "#F4A4C2", "#E47DA8", "#CE5D97", "#B74583", "#A02F6F", "#87285E", "#641F46", "#39172B"],
}
FLEXOKI_95_SET = {*FLEXOKI_NEUTRALS.values(), *(h for vals in FLEXOKI_INKS.values() for h in vals)}


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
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


class InkPaperCatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = json.loads((CATALOG / "index.json").read_text(encoding="utf-8"))
        cls.palettes = palette.load_palettes()

    def test_first_party_entry_and_template_invariants(self) -> None:
        entry = next(item for item in self.index["entries"] if item["id"] == ENTRY)
        self.assertEqual(entry["kind"], "style")
        self.assertEqual(entry["slug"], "ink-paper")
        self.assertEqual(entry["category"], "style-editorial-print")
        self.assertEqual(entry["format"], "stitch")
        self.assertEqual(entry["path"], "styles/ink-paper.md")
        self.assertEqual(entry["source"], "first-party")
        self.assertEqual(entry["upstream_path"], "assets/catalog/first-party/ink-paper.md")
        self.assertNotIn("first-party", self.index["sources"])
        self.assertIn("纸墨工作台", entry["name"] + " " + entry["description"])
        self.assertIn("Ink & Paper", entry["name"] + " " + entry["description"])
        self.assertIn("Flexoki", entry["name"] + " " + entry["description"])

        config = json.loads((CATALOG / "categories.json").read_text(encoding="utf-8"))
        upstream_slugs = [slug for names in config["style"].values() for slug in names]
        self.assertNotIn("ink-paper", upstream_slugs)

        style_file = CATALOG / "styles" / "ink-paper.md"
        source_file = CATALOG / "first-party" / "ink-paper.md"
        self.assertEqual(style_file.read_bytes(), source_file.read_bytes())
        raw = style_file.read_bytes()
        self.assertNotIn(b"\r", raw)
        text = raw.decode("utf-8")
        for line in text.split("\n"):
            self.assertEqual(line, line.rstrip())
        self.assertIn("## Accessibility", text)
        self.assertIn("### Do", text)
        self.assertNotIn("## Components", text)

        # Prose outside frontmatter and managed blocks must stay colourway-neutral (no hexes, no preset names)
        body = text[text.index("\n---\n", 4) + 5 :]
        unmanaged = palette.BLOCK.sub("", body)
        self.assertEqual(re.findall(r"#[0-9A-Fa-f]{6}", unmanaged), [])
        self.assertNotIn("flexoki", unmanaged.lower())
        # Required semantic boundaries stated in unmanaged prose
        self.assertIn("{colors.muted}", unmanaged)
        self.assertIn("{colors.subtle}", unmanaged)
        self.assertIn("{colors.surface-raised}", unmanaged)
        self.assertIn("{colors.control-edge}", unmanaged)
        self.assertIn("{colors.border-subtle}", unmanaged)
        self.assertIn("disabled", unmanaged.lower())
        self.assertIn("aria-disabled", unmanaged)

    def test_flexoki_preset_data_provenance_scales_and_licenses(self) -> None:
        self.assertIn(ENTRY, self.palettes)
        spec = self.palettes[ENTRY]
        self.assertEqual(palette.model_of(spec), "semantic-ink")
        self.assertEqual(spec["default"], "flexoki")
        self.assertIn("flexoki", spec["presets"])

        flexoki = spec["presets"]["flexoki"]
        src = flexoki["source"]
        self.assertEqual(src["kind"], "upstream")
        self.assertEqual(src["repo"], "kepano/flexoki")
        self.assertEqual(src["commit"], "8d723bac4a9ac46adfdf99d42155286977aac72a")
        self.assertEqual(src["palette_file"], "css/flexoki.css")
        self.assertEqual(src["license"], "MIT")
        self.assertEqual(src["license_file"], "LICENSES/flexoki.LICENSE")
        self.assertEqual(src["adoption"], "exact-subset")
        self.assertTrue((CATALOG / src["license_file"]).is_file())

        # Scales hold all 15 official neutrals + 8x10 common ink subset (95 exact hexes)
        scales = flexoki["scales"]
        self.assertEqual(scales["neutral"], FLEXOKI_NEUTRALS)
        for family, expected_list in FLEXOKI_INKS.items():
            self.assertEqual(
                scales[family],
                dict(zip(FLEXOKI_INK_STEPS, expected_list)),
                family,
            )

        # Every mapped Flexoki light/dark role is drawn strictly from the 95 official hexes (zero invented)
        for mode in ("light", "dark"):
            for role in palette.SEMANTIC_INK_ROLES:
                val = flexoki[mode][role]
                self.assertRegex(val, HEX_RE, f"{mode}.{role}")
                self.assertIn(val, FLEXOKI_95_SET, f"invented hex in flexoki.{mode}.{role}: {val}")

        # Exact WCAG AA gate verification on Flexoki (146 gated, 0 failures)
        self.assertEqual(
            palette.failed_gates(flexoki["light"], flexoki["dark"], model="semantic-ink"), []
        )
        light_rows = {r["id"]: r for r in palette.gates(flexoki["light"], theme="light", model="semantic-ink")}
        dark_rows = {r["id"]: r for r in palette.gates(flexoki["dark"], theme="dark", model="semantic-ink")}
        self.assertEqual(light_rows["control-edge-surface-raised"]["ratio"], 4.01)
        self.assertEqual(light_rows["muted-surface-raised"]["ratio"], 5.75)
        self.assertEqual(light_rows["ink-surface-raised"]["ratio"], 15.00)
        self.assertEqual(dark_rows["control-edge-surface-raised"]["ratio"], 4.04)
        self.assertEqual(dark_rows["muted-surface-raised"]["ratio"], 5.49)
        self.assertEqual(dark_rows["ink-surface-raised"]["ratio"], 9.33)

    def test_every_upstream_preset_in_palettes_json_has_valid_mit_license_file(self) -> None:
        checked = 0
        for entry_id, spec in self.palettes.items():
            for preset_name, preset in spec["presets"].items():
                src = preset.get("source")
                if not src:
                    continue
                checked += 1
                self.assertEqual(src["license"], "MIT", f"{entry_id}:{preset_name}")
                if src["kind"] == "upstream":
                    self.assertTrue(src.get("repo"), f"{entry_id}:{preset_name}")
                    self.assertRegex(src.get("commit", ""), SHA40_RE, f"{entry_id}:{preset_name}")
                    self.assertTrue(src.get("palette_file"), f"{entry_id}:{preset_name}")
                    lic_path = CATALOG / src["license_file"]
                    self.assertTrue(lic_path.is_file(), f"missing license {lic_path}")
                    self.assertIn("MIT", lic_path.read_text(encoding="utf-8"))
                elif src["kind"] == "first-party":
                    self.assertTrue((REPO_ROOT / src["license_file"]).is_file())
        self.assertGreaterEqual(checked, 1)


class InkPaperCliSearchAndApplyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_search_discovers_ink_paper_by_all_canonical_terms(self) -> None:
        for query in ("ink-paper", "纸墨工作台", "Ink & Paper", "Flexoki"):
            with self.subTest(query=query):
                res = run("search", query, "--format", "json")
                self.assertEqual(res.returncode, 0, res.stderr)
                ids = [item["id"] for item in json.loads(res.stdout)]
                self.assertIn(ENTRY, ids)

    def test_palette_text_json_css_and_hue_rejection(self) -> None:
        for fmt in ("text", "json", "css"):
            res = run("palette", ENTRY, "--root", str(self.root), "--format", fmt)
            self.assertEqual(res.returncode, 0, f"{fmt}: {res.stderr}")
            self.assertEqual(res.stderr, "", fmt)
            if fmt == "json":
                data = json.loads(res.stdout)
                self.assertEqual(data["entry"], ENTRY)
                self.assertEqual(data["model"], "semantic-ink")
                self.assertEqual(data["palette"], "flexoki")
                self.assertEqual(len(data["replacements"]), 10)
                gated = [
                    r for r in (*data["contrast"], *data["dark"]["contrast"]) if r["min"] is not None
                ]
                self.assertEqual(len(gated), 146)
                self.assertTrue(all(r["pass"] is True for r in gated))
            elif fmt == "css":
                self.assertIn("entry=style:ink-paper", res.stdout)
                self.assertIn("palette=flexoki", res.stdout)
                self.assertIn("--color-canvas: #FFFCF0;", res.stdout)
                self.assertIn("--color-canvas: #100F0F;", res.stdout)
                self.assertIn("#6366F1", res.stdout)

        bad_hue = run("palette", ENTRY, "--root", str(self.root), "--palette", "hue:210")
        self.assertEqual(bad_hue.returncode, 2)
        self.assertEqual(bad_hue.stdout, "")
        self.assertIn("flexoki", bad_hue.stderr)

    def test_apply_writes_provenance_yaml_and_respects_force_protection(self) -> None:
        res = run("apply", ENTRY, "--root", str(self.root))
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("palette: flexoki", res.stdout)
        design = (self.root / "DESIGN.md").read_text(encoding="utf-8")
        self.assertIn("<!-- design-atlas: entry=style:ink-paper; source=first-party; license=MIT -->", design)
        self.assertIn("<!-- palette: flexoki; reason: ", design)
        fm = parse_frontmatter_colors(design)
        flexoki = palette.load_palettes()[ENTRY]["presets"]["flexoki"]
        for role in palette.SEMANTIC_INK_ROLES:
            self.assertEqual(fm[role], flexoki["light"][role], role)
            self.assertEqual(fm[f"{role}-dark"], flexoki["dark"][role], f"{role}-dark")
        for block in ("colourway", "colourway-dark", "tokens-css", "replacements", "contrast", "contrast-dark"):
            self.assertIn(f"<!-- palette:begin {block} -->", design)

        # Overwrite refused without --force; backed up with --force
        refused = run("apply", ENTRY, "--root", str(self.root))
        self.assertEqual(refused.returncode, 3)
        forced = run("apply", ENTRY, "--root", str(self.root), "--force")
        self.assertEqual(forced.returncode, 0, forced.stderr)
        self.assertEqual(len(list(self.root.glob("DESIGN.md.bak-*"))), 1)


if __name__ == "__main__":
    unittest.main()
