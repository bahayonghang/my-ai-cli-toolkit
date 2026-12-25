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
SLOP_CHECK = SKILL_ROOT / "scripts" / "slop_check.mjs"
REFERENCE_PAGE = SKILL_ROOT / "assets" / "reference" / "ink-paper" / "index.html"
REFERENCES = SKILL_ROOT / "references"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import design_catalog as dc  # noqa: E402
import palette  # noqa: E402

ENTRY = "style:ink-paper"
EXPECTED_PRESETS = ("flexoki", "stone-brass", "rose-pine", "everforest", "kanagawa", "nord-slate")
EXPECTED_UPSTREAM_LICENSES = {
    "flexoki": ("kepano/flexoki", "8d723bac4a9ac46adfdf99d42155286977aac72a", "LICENSES/flexoki.LICENSE"),
    "rose-pine": ("rose-pine/rose-pine-theme", "781bb844aae0bcec2763b23a4c7d3cc6aede780c", "LICENSES/rose-pine.LICENSE"),
    "everforest": ("sainnhe/everforest", "85a86eb62409e3ec88713bff3d1b9d7374e112e4", "LICENSES/everforest.LICENSE"),
    "kanagawa": ("rebelot/kanagawa.nvim", "bb85e4bfc8d89b0e62c8fa53ccdd13d12e2f77b3", "LICENSES/kanagawa.LICENSE"),
    "nord-slate": ("nordtheme/nord", "1cef71605416a222e57225b544540ce0fcec18d4", "LICENSES/nord.LICENSE"),
}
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
        self.assertGreaterEqual(checked, len(EXPECTED_PRESETS))

    def test_all_six_presets_have_provenance_licenses_and_pass_all_146_aa_gates(self) -> None:
        spec = self.palettes[ENTRY]
        self.assertEqual(tuple(spec["presets"]), EXPECTED_PRESETS)
        # Verify all 5 upstream MIT license files and pinned commits
        for name, (repo, commit, lic_rel) in EXPECTED_UPSTREAM_LICENSES.items():
            src = spec["presets"][name]["source"]
            self.assertEqual(src["kind"], "upstream", name)
            self.assertEqual(src["repo"], repo, name)
            self.assertEqual(src["commit"], commit, name)
            self.assertEqual(src["license"], "MIT", name)
            self.assertEqual(src["license_file"], lic_rel, name)
            self.assertTrue((CATALOG / lic_rel).is_file(), name)
            self.assertIn("adoption", src, name)
            self.assertIsInstance(src.get("adapted_roles"), list, name)
        # First-party stone-brass provenance
        sb_src = spec["presets"]["stone-brass"]["source"]
        self.assertEqual(sb_src["kind"], "first-party")
        self.assertEqual(sb_src["license"], "MIT")
        self.assertEqual(sb_src["license_file"], "LICENSE")
        self.assertEqual(sb_src["adoption"], "first-party")
        # nord-slate explicitly clarifies Radix Slate is methodology only (no Radix license)
        ns_notes = spec["presets"]["nord-slate"]["source"].get("notes", "")
        self.assertIn("Radix Slate", ns_notes)
        self.assertFalse((CATALOG / "LICENSES" / "radix.LICENSE").exists())

        # All 6 presets pass all 146 WCAG 2.2 AA gates
        for name, preset in spec["presets"].items():
            for mode in ("light", "dark"):
                for role in palette.SEMANTIC_INK_ROLES:
                    self.assertRegex(preset[mode][role], HEX_RE, f"{name}.{mode}.{role}")
            failed = palette.failed_gates(preset["light"], preset["dark"], model="semantic-ink")
            self.assertEqual(failed, [], f"{name}: {failed}")

    def test_six_presets_have_disjoint_domain_keywords_and_well_spaced_anchors(self) -> None:
        spec = self.palettes[ENTRY]
        generic = {
            "community", "creator", "family", "security", "enterprise", "cloud",
            "analytics", "course", "recipe", "legal", "governance", "health",
            "contributing", "license", "support", "documentation",
            "社区", "创作者", "企业", "安全", "云服务", "云平台", "数据分析", "健康",
        }
        seen: dict[str, str] = {}
        anchors = []
        for name, preset in spec["presets"].items():
            anchors.append((preset["anchor"], name))
            self.assertGreaterEqual(len(preset["keywords_en"]), 4, name)
            self.assertGreaterEqual(len(preset["keywords_zh"]), 4, name)
            for w in preset["keywords_en"]:
                self.assertEqual(w, w.lower(), f"{name}:{w}")
                self.assertRegex(w, r"^[a-z0-9][a-z0-9 -]*$", f"{name}:{w}")
            for w in preset["keywords_zh"]:
                self.assertGreaterEqual(len(re.findall(r"[\u4e00-\u9fff]", w)), 2, f"{name}:{w}")
            listed = {*preset["keywords_en"], *preset["keywords_zh"]}
            self.assertEqual(listed & generic, set(), name)
            for w in listed:
                self.assertNotIn(w, seen, f"duplicate keyword {w!r} in {seen.get(w)} and {name}")
                seen[w] = name
        anchors.sort()
        for (a, na), (b, nb) in zip(anchors, anchors[1:] + [(anchors[0][0] + 360, anchors[0][1])]):
            self.assertGreater(b - a, spec["match_degrees"], f"{na}({a}) vs {nb}({b})")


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

    def test_all_six_presets_cli_apply_json_css_split_cleanly_without_cross_contamination(self) -> None:
        spec = palette.load_palettes()[ENTRY]
        for name in EXPECTED_PRESETS:
            with self.subTest(preset=name):
                sub = self.root / name
                sub.mkdir()
                # JSON check
                res_json = run("palette", ENTRY, "--root", str(sub), "--palette", name, "--format", "json")
                self.assertEqual(res_json.returncode, 0, res_json.stderr)
                data = json.loads(res_json.stdout)
                self.assertEqual(data["palette"], name)
                gated = [r for r in (*data["contrast"], *data["dark"]["contrast"]) if r["min"] is not None]
                self.assertEqual(len(gated), 146)
                self.assertTrue(all(r["pass"] is True for r in gated))
                self.assertEqual([r["from"] for r in data["replacements"]], EXPECTED_SLOP_DEFAULTS)

                # CSS check
                res_css = run("palette", ENTRY, "--root", str(sub), "--palette", name, "--format", "css")
                self.assertEqual(res_css.returncode, 0, res_css.stderr)
                self.assertEqual(res_css.stderr, "")
                root_m = re.search(r"(?<![\[a-zA-Z0-9_-]):root\s*\{([^}]*)\}", res_css.stdout)
                dark_m = re.search(r':root\[data-theme="dark"\]\s*\{([^}]*)\}', res_css.stdout)
                assert root_m and dark_m
                light_css = dict(re.findall(r"(--color-[a-z0-9-]+)\s*:\s*(#[0-9A-F]{6});", root_m.group(1)))
                dark_css = dict(re.findall(r"(--color-[a-z0-9-]+)\s*:\s*(#[0-9A-F]{6});", dark_m.group(1)))
                preset = spec["presets"][name]
                for role in palette.SEMANTIC_INK_ROLES:
                    self.assertEqual(light_css[f"--color-{role}"], preset["light"][role], f"{name}.{role}")
                    self.assertEqual(dark_css[f"--color-{role}"], preset["dark"][role], f"{name}.dark.{role}")

                # Apply check: parsed YAML frontmatter matches every (mode, role) verbatim
                res_apply = run("apply", ENTRY, "--root", str(sub), "--palette", name)
                self.assertEqual(res_apply.returncode, 0, res_apply.stderr)
                design = (sub / "DESIGN.md").read_text(encoding="utf-8")
                fm = parse_frontmatter_colors(design)
                for role in palette.SEMANTIC_INK_ROLES:
                    self.assertEqual(fm[role], preset["light"][role], f"{name} yaml {role}")
                    self.assertEqual(fm[f"{role}-dark"], preset["dark"][role], f"{name} yaml {role}-dark")
                # Independent check of 10-item AI-slop source column
                for slop_hex in EXPECTED_SLOP_DEFAULTS:
                    self.assertIn(f"| `{slop_hex}` |", design)

        # Explicit anti-cross-contamination check on stone-brass:
        # Flexoki shares #100F0F for light.ink & dark.canvas; stone-brass splits them cleanly.
        sb_fm = parse_frontmatter_colors((self.root / "stone-brass" / "DESIGN.md").read_text(encoding="utf-8"))
        self.assertEqual(sb_fm["ink"], "#1A1918")
        self.assertEqual(sb_fm["canvas-dark"], "#121110")
        self.assertEqual(sb_fm["canvas"], "#F7F5F0")
        self.assertEqual(sb_fm["surface"], "#EEEAE2")
        self.assertEqual(sb_fm["accent-fill"], "#A63A2B")
        self.assertEqual(sb_fm["accent-fill-dark"], "#C2A676")

    def test_deterministic_auto_selection_by_prompt_and_project_brand_hue(self) -> None:
        # Prompt keywords pick each complementary preset deterministically
        prompt_cases = (
            ("静奢建筑事务所官网", "stone-brass"),
            ("松烟玫瑰美学杂志", "rose-pine"),
            ("森系苔绿植物图鉴", "everforest"),
            ("浮世绘和纸茶道目录", "kanagawa"),
            ("瑞士极地工程运维台", "nord-slate"),
        )
        for prompt, expected in prompt_cases:
            with self.subTest(prompt=prompt):
                res = run("palette", ENTRY, "--root", str(self.root), "--prompt", prompt, "--format", "json")
                self.assertEqual(res.returncode, 0, res.stderr)
                self.assertEqual(json.loads(res.stdout)["palette"], expected)

        # Project brand CSS hue picks matching preset within match_degrees
        moss = self.root / "moss-app"
        moss.mkdir()
        (moss / "tokens.css").write_text(":root { --primary: #4E7A27; }\n", encoding="utf-8")
        res_moss = run("palette", ENTRY, "--root", str(moss), "--format", "json")
        self.assertEqual(res_moss.returncode, 0, res_moss.stderr)
        self.assertEqual(json.loads(res_moss.stdout)["palette"], "everforest")

        # Far hue (e.g. ~180 deg teal, outside 20 deg of all 6 anchors) falls through to default flexoki
        far = self.root / "far-app"
        far.mkdir()
        (far / "tokens.css").write_text(":root { --primary: #0D9488; }\n", encoding="utf-8")
        res_far = run("palette", ENTRY, "--root", str(far), "--format", "json")
        self.assertEqual(res_far.returncode, 0, res_far.stderr)
        data_far = json.loads(res_far.stdout)
        self.assertEqual(data_far["palette"], "flexoki")
        self.assertTrue(any("outside" in note for note in data_far["notes"]))


class InkPaperReferenceAndDocsTests(unittest.TestCase):
    @staticmethod
    def _extract_css_block(css: str, selector_pattern: str) -> dict[str, str]:
        m = re.search(selector_pattern + r"\s*\{([^}]*)\}", css, re.S)
        assert m is not None, f"missing CSS block for {selector_pattern}"
        return {
            k: v.strip()
            for k, v in re.findall(r"(--color-[a-z0-9-]+)\s*:\s*(#[0-9A-F]{6});", m.group(1))
        }

    def test_reference_page_is_offline_and_locks_all_6x2_tokens_verbatim(self) -> None:
        self.assertTrue(REFERENCE_PAGE.is_file(), f"missing {REFERENCE_PAGE}")
        raw = REFERENCE_PAGE.read_bytes()
        self.assertNotIn(b"\r", raw)
        html = raw.decode("utf-8")

        # Zero external requests
        self.assertEqual(re.findall(r"https?://", html, re.I), [])
        self.assertNotIn("<link", html.lower())

        # Contains interactive controls for all 6 presets and theme modes, plus required states
        for preset in EXPECTED_PRESETS:
            self.assertIn(f'data-select-preset="{preset}"', html)
        for theme in ("light", "dark"):
            self.assertIn(f'data-select-theme="{theme}"', html)
        self.assertIn("占位", html)
        self.assertIn('aria-disabled="true"', html)
        self.assertIn("disabled", html)
        self.assertIn("var(--color-muted)", html)
        self.assertIn("var(--color-subtle)", html)
        self.assertIn("var(--color-surface-raised)", html)
        self.assertIn("var(--color-control-edge)", html)
        for slop_hex in EXPECTED_SLOP_DEFAULTS:
            self.assertIn(slop_hex, html)

        style_m = re.search(r"<style>(.*?)</style>", html, re.S)
        assert style_m is not None
        css = style_m.group(1)
        media_m = re.search(r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{(.*?)\n\}", css, re.S)
        assert media_m is not None, "missing @media (prefers-color-scheme: dark) block"
        media_css = media_m.group(1)

        spec = palette.load_palettes()[ENTRY]
        for name in EXPECTED_PRESETS:
            preset = spec["presets"][name]
            if name == "flexoki":
                light_sel = r"(?<![\[a-zA-Z0-9_-]):root"
                dark_attr_sel = r':root\[data-theme="dark"\]'
                dark_media_sel = r':root:not\(\[data-theme="light"\]\)'
            else:
                light_sel = rf':root\[data-color-preset="{re.escape(name)}"\]'
                dark_attr_sel = rf':root\[data-color-preset="{re.escape(name)}"\]\[data-theme="dark"\]'
                dark_media_sel = rf':root\[data-color-preset="{re.escape(name)}"\]:not\(\[data-theme="light"\]\)'

            light_vars = self._extract_css_block(css, light_sel)
            dark_attr_vars = self._extract_css_block(css, dark_attr_sel)
            dark_media_vars = self._extract_css_block(media_css, dark_media_sel)
            self.assertEqual(dark_media_vars, dark_attr_vars, f"{name} media vs data-theme dark")
            for role in palette.SEMANTIC_INK_ROLES:
                self.assertEqual(
                    light_vars.get(f"--color-{role}"), preset["light"][role], f"{name} light {role}"
                )
                self.assertEqual(
                    dark_attr_vars.get(f"--color-{role}"), preset["dark"][role], f"{name} dark {role}"
                )
        self.assertIn('class="swatch-grid"', html)
        for token in ("--color-canvas", "--color-surface", "--color-surface-raised", "--color-accent-fill", "--color-series-text"):
            self.assertIn(f"var({token})", html)

    def test_slop_check_passes_on_reference_page_next_to_apply_output(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            applied = run("apply", ENTRY, "--root", str(root))
            self.assertEqual(applied.returncode, 0, applied.stderr)
            (root / "index.html").write_bytes(REFERENCE_PAGE.read_bytes())
            checked = subprocess.run(
                ["node", str(SLOP_CHECK), str(root), "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(checked.returncode, 0, f"stdout:\n{checked.stdout}\nstderr:\n{checked.stderr}")
            report = json.loads(checked.stdout)
            findings = report.get("findings", [])
            blocking = [
                f for f in findings
                if f.get("grade") in ("FAIL", "REFLEX") and not f.get("waived")
            ]
            self.assertEqual(blocking, [], json.dumps(blocking, ensure_ascii=False, indent=2))

    def test_reference_docs_synced_for_ink_paper_and_stitch_count_144(self) -> None:
        fmt_doc = (REFERENCES / "design-md-format.md").read_text(encoding="utf-8")
        self.assertIn("| `stitch` | 146 |", fmt_doc)
        self.assertIn("| `theme` | 50 |", fmt_doc)
        self.assertIn("| `legacy` | 11 |", fmt_doc)
        self.assertIn("style:ink-paper", fmt_doc)
        self.assertIn("--format css", fmt_doc)

        restyle_doc = (REFERENCES / "restyle.md").read_text(encoding="utf-8")
        self.assertIn("style:ink-paper", restyle_doc)
        self.assertIn("--format css", restyle_doc)

        routing_doc = (REFERENCES / "routing.md").read_text(encoding="utf-8")
        self.assertIn("style:ink-paper", routing_doc)
        self.assertIn("--format css", routing_doc)
        for preset in EXPECTED_PRESETS:
            self.assertIn(preset, routing_doc)


class InkPaperRelease090ContractTests(unittest.TestCase):
    def test_skill_md_and_readme_upgraded_to_090_with_length_limit(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        version_match = re.search(r"^version:\s*(\d+)\.(\d+)\.(\d+)$", skill_md, re.MULTILINE)
        self.assertIsNotNone(version_match, "SKILL.md frontmatter version missing")
        assert version_match is not None
        version_tuple = tuple(int(part) for part in version_match.groups())
        self.assertGreaterEqual(
            version_tuple,
            (0, 9, 0),
            f"SKILL.md version regressed below 0.9.0: {version_tuple}",
        )
        m = re.search(r'^description:\s*"([^"]+)"', skill_md, re.MULTILINE)
        self.assertIsNotNone(m, "SKILL.md frontmatter description missing")
        desc = m.group(1)
        self.assertLessEqual(len(desc), 1024, f"SKILL.md description is {len(desc)} chars (> 1024)")
        for token in ("206", "71 styles", "纸墨", "Flexoki"):
            self.assertIn(token, desc)
        for token in ("style:ink-paper", "--format css", "stdout"):
            self.assertIn(token, skill_md)
        for preset in EXPECTED_PRESETS:
            self.assertIn(preset, skill_md)

        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        for token in ("206", "71", "207", "style:ink-paper", "--format css", "stdout"):
            self.assertIn(token, readme)
        for preset in EXPECTED_PRESETS:
            self.assertIn(preset, readme)

    def test_agents_interface_yaml_keeps_strictly_three_keys_and_204_count(self) -> None:
        raw = (SKILL_ROOT / "agents" / "interface.yaml").read_text(encoding="utf-8")
        keys: list[str] = []
        for line in raw.splitlines():
            if line.startswith("  ") and not line.startswith("    ") and ":" in line:
                keys.append(line.strip().split(":", 1)[0])
        self.assertEqual(keys, ["display_name", "short_description", "default_prompt"])
        self.assertIn("206", raw)
        self.assertNotIn("205", raw)
        self.assertNotIn("204", raw)
        self.assertNotIn("203", raw)
        self.assertIn("style:ink-paper", raw)
        self.assertIn("Flexoki", raw)

    def test_evals_json_adds_three_ink_paper_scenarios_preserving_existing_ids(self) -> None:
        manifest = json.loads((SKILL_ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")
        for existing_id in range(1, 55):
            self.assertIn(existing_id, by_id)
        for new_id in (55, 56, 57):
            self.assertIn(new_id, by_id)
            case = by_id[new_id]
            self.assertTrue(case["prompt"].strip())
            self.assertTrue(case["expected_output"].strip())
            self.assertGreaterEqual(len(case["assertions"]), 4)
        joined_55 = json.dumps(by_id[55], ensure_ascii=False)
        self.assertIn("style:ink-paper", joined_55)
        self.assertIn("Flexoki", joined_55)
        self.assertIn("slop_check", joined_55)

        joined_56 = json.dumps(by_id[56], ensure_ascii=False)
        self.assertIn("style:ink-paper", joined_56)
        self.assertIn("--palette", joined_56)
        self.assertTrue(any(p in joined_56 for p in ("stone-brass", "everforest", "nord-slate")))

        joined_57 = json.dumps(by_id[57], ensure_ascii=False)
        self.assertIn("style:ink-paper", joined_57)
        self.assertIn("--format css", joined_57)
        self.assertIn("Keep", joined_57)

    def test_readme_presets_keywords_and_licenses_match_palettes_json(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        spec = palette.spec_for(ENTRY)
        self.assertIsNotNone(spec)

        # Every example keyword listed in README's 6-preset table must select that preset.
        for preset in EXPECTED_PRESETS:
            row_re = re.compile(rf"^\|\s*`{re.escape(preset)}`[^|]*\|[^|]*\|[^|]*\|([^|]+)\|", re.MULTILINE)
            m = row_re.search(readme)
            self.assertIsNotNone(m, f"README missing preset row for {preset}")
            examples = [kw.strip() for kw in m.group(1).split("、") if kw.strip()]
            self.assertGreaterEqual(len(examples), 4, f"README row for {preset} too sparse")
            for kw in examples:
                choice = palette.choose(spec, signal=None, prompt=kw, project="", override="auto")
                self.assertEqual(
                    choice["palette"],
                    preset,
                    f"README keyword {kw!r} selected {choice['palette']!r} instead of {preset!r}",
                )

        # Upstream copyright attributions in README must match archived LICENSE files verbatim.
        for _preset, (_repo, _commit, rel_lic) in EXPECTED_UPSTREAM_LICENSES.items():
            lic_text = (CATALOG / rel_lic).read_text(encoding="utf-8")
            copy_line = next(line.strip() for line in lic_text.splitlines() if "Copyright" in line)
            short_copy = copy_line.split(" <", 1)[0]
            self.assertIn(short_copy, readme, f"README missing attribution {short_copy!r} from {rel_lic}")


if __name__ == "__main__":
    unittest.main()
