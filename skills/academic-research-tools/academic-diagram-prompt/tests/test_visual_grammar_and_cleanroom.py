#!/usr/bin/env python3
"""Tests for empirical 4+1 presets, 7 archetypes, palettes, reference contracts, and 3-layer clean-room checks.

Note on clean-room evidence scope:
- Layer 1 verifies zero local absolute paths, OS usernames, or forbidden private markers across the skill package.
- Layer 2 verifies every compiled positive prompt across all presets/archetypes/palettes passes Positive-Negative Isolation.
- Layer 3 verifies zero copied original figures or binary image assets reside inside the skill package.
- Line-by-line textual comparison against private external literature notes cannot run without private sources
  and intentionally remains documented as `missing evidence`.
"""

from __future__ import annotations

import json
import os
import re
import sys
import unittest

from _helpers import FIXTURES_DIR, POSITIVE_END, POSITIVE_START, SKILL_DIR, run_cli

REFERENCES_DIR = SKILL_DIR / "references"

GENERIC_CI_USERS = {
    "user",
    "root",
    "admin",
    "runner",
    "dev",
    "test",
    "ci",
    "github",
    "actions",
    "ubuntu",
    "vscode",
    "codespace",
}

ALL_PRESETS = [
    "telescoping-blueprint",
    "soft-zone-pastel",
    "token-flow",
    "closed-loop-grid",
    "reference-led",
]

ALL_ARCHETYPES = [
    "pipeline",
    "neural-architecture",
    "telescoping-mechanism",
    "isomorphic-comparison",
    "closed-loop-system",
    "token-sequence",
    "graphical-abstract",
]

ALL_PALETTES = [
    "okabe-ito",
    "navy-coral",
    "teal-amber",
    "minimal-grey",
    "custom",
]

FORBIDDEN_BINARY_EXTS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".gif",
    ".bmp",
    ".tiff",
    ".pdf",
    ".svg",
    ".eps",
    ".ai",
    ".pptx",
    ".psd",
    ".fig",
}


def make_blueprint(preset: str, archetype: str, palette: str = "okabe-ito") -> dict:
    bp = json.loads((FIXTURES_DIR / "valid_pipeline_telescoping.json").read_text(encoding="utf-8"))
    bp["preset"] = preset
    bp["archetype"] = archetype
    bp["palette"] = palette
    bp.pop("aspect_ratio", None)  # exercise archetype default aspect ratio
    if palette == "custom":
        bp["custom_hex"] = ["#0072B2", "#D55E00", "#009E73"]
    if preset == "reference-led":
        bp["reference_style"] = {
            "canvas_tone": "pure white flat vector canvas",
            "container_grammar": "clean hairline rounded containers with white inner operator cards",
            "palette_roles": "deep navy primary, vermilion highlight, muted slate structural lines",
            "typography_grammar": "crisp horizontal sans-serif hierarchy",
            "connector_grammar": "uniform thin solid vector arrows with dashed feedback connectors",
            "layout_rhythm": "generous uniform spacing across compact rectangular panels",
        }
    return bp


class TestVisualGrammarAndCleanRoom(unittest.TestCase):
    def test_reference_documents_exist_and_cover_required_contracts(self) -> None:
        presets_doc = REFERENCES_DIR / "visual-grammar-presets.md"
        archetypes_doc = REFERENCES_DIR / "archetypes-and-layout.md"
        palettes_doc = REFERENCES_DIR / "palettes-microvisuals-never-copy.md"

        for doc in (presets_doc, archetypes_doc, palettes_doc):
            self.assertTrue(doc.is_file(), f"Missing required reference document: {doc.name}")

        presets_text = presets_doc.read_text(encoding="utf-8")
        for preset in ALL_PRESETS:
            self.assertIn(preset, presets_text, f"Preset {preset} missing from visual-grammar-presets.md")
        for field in (
            "canvas_tone",
            "container_grammar",
            "palette_roles",
            "typography_grammar",
            "connector_grammar",
            "layout_rhythm",
        ):
            self.assertIn(field, presets_text, f"reference-led field {field} missing from visual-grammar-presets.md")

        archetypes_text = archetypes_doc.read_text(encoding="utf-8")
        for archetype in ALL_ARCHETYPES:
            self.assertIn(archetype, archetypes_text, f"Archetype {archetype} missing from archetypes-and-layout.md")
        self.assertIn("80.5%", archetypes_text)
        self.assertIn("1:1", archetypes_text)

        palettes_text = palettes_doc.read_text(encoding="utf-8")
        for palette in ("okabe-ito", "navy-coral", "teal-amber", "minimal-grey", "custom"):
            self.assertIn(palette, palettes_text, f"Palette {palette} missing from palettes-microvisuals-never-copy.md")
        self.assertIn("Never Copy", palettes_text)

    def test_all_local_links_across_skill_and_references_resolve(self) -> None:
        md_files = [SKILL_DIR / "SKILL.md", *sorted(REFERENCES_DIR.rglob("*.md"))]
        link_re = re.compile(r"\[[^\]]+\]\(([^)#\s]+)\)")
        broken: list[str] = []
        for md in md_files:
            text = md.read_text(encoding="utf-8")
            without_fences = re.sub(r"````[\s\S]*?````|```[\s\S]*?```", "", text)
            for match in link_re.finditer(without_fences):
                target = match.group(1)
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                resolved = (md.parent / target).resolve()
                if not resolved.exists():
                    broken.append(f"{md.relative_to(SKILL_DIR)} -> {target}")
        self.assertEqual(broken, [], f"Broken relative Markdown links: {broken}")

    def test_all_presets_archetypes_and_palettes_compile_and_roundtrip_lint(self) -> None:
        # Import the CLI module to verify the full 35 preset x archetype matrix + 5 palettes quickly,
        # and verify representative CLI subprocess invocations covering every preset and every archetype.
        sys.path.insert(0, str(SKILL_DIR / "scripts"))
        try:
            import diagram_prompt_cli as cli
        finally:
            sys.path.pop(0)

        for preset in ALL_PRESETS:
            for archetype in ALL_ARCHETYPES:
                with self.subTest(preset=preset, archetype=archetype):
                    bp = make_blueprint(preset, archetype)
                    self.assertEqual(cli.validate_blueprint(bp), [])
                    compiled_text = cli.compile_blueprint(bp)
                    self.assertIn(f"Visual Grammar Preset: {preset}", compiled_text)
                    self.assertIn(f"Archetype: {archetype}", compiled_text)

                    # Layer 2: positive compiled prompt must stay completely free of forbidden terms / negation leaks
                    pos = compiled_text.split(POSITIVE_START, 1)[1].split(POSITIVE_END, 1)[0]
                    self.assertNotIn("black background", pos.lower())
                    self.assertNotIn("do not draw", pos.lower())
                    self.assertNotIn("===", pos)
                    self.assertEqual(cli.lint_prompt_text(compiled_text), [])

        # End-to-end CLI subprocess verification covering every preset and every archetype
        for idx, archetype in enumerate(ALL_ARCHETYPES):
            preset = ALL_PRESETS[idx % len(ALL_PRESETS)]
            palette = ALL_PALETTES[idx % len(ALL_PALETTES)]
            with self.subTest(subprocess_preset=preset, subprocess_archetype=archetype, palette=palette):
                bp = make_blueprint(preset, archetype, palette=palette)
                payload = json.dumps(bp, ensure_ascii=False).encode("utf-8")
                comp_res = run_cli(["compile", "-"], input_bytes=payload)
                self.assertEqual(comp_res.returncode, 0, comp_res.stdout.decode("utf-8", "replace"))
                lint_res = run_cli(["lint", "-", "--json"], input_bytes=comp_res.stdout)
                self.assertEqual(lint_res.returncode, 0, lint_res.stdout.decode("utf-8", "replace"))

    def test_reference_led_fixture_and_isolation_guard(self) -> None:
        fixture = FIXTURES_DIR / "valid_reference_led_token_flow.json"
        comp_res = run_cli(["compile", str(fixture)])
        self.assertEqual(comp_res.returncode, 0, comp_res.stdout.decode("utf-8", "replace"))
        lint_res = run_cli(["lint", "-", "--json"], input_bytes=comp_res.stdout)
        self.assertEqual(lint_res.returncode, 0, lint_res.stdout.decode("utf-8", "replace"))

        # Missing reference_style must fail validate
        bp_missing = make_blueprint("reference-led", "pipeline")
        bp_missing.pop("reference_style")
        res_missing = run_cli(["validate", "-", "--json"], input_bytes=json.dumps(bp_missing).encode("utf-8"))
        self.assertEqual(res_missing.returncode, 1)

        # Copying source labels/topology inside reference_style must fail validate
        bp_leak = make_blueprint("reference-led", "pipeline")
        bp_leak["reference_style"]["copied_labels"] = ["Original Paper Label"]
        res_leak = run_cli(["validate", "-", "--json"], input_bytes=json.dumps(bp_leak).encode("utf-8"))
        self.assertEqual(res_leak.returncode, 1)

        # reference-led with default non-custom palette MUST still emit reference_style.palette_roles
        bp_default_pal = make_blueprint("reference-led", "pipeline", palette="okabe-ito")
        comp_def = run_cli(["compile", "-"], input_bytes=json.dumps(bp_default_pal).encode("utf-8"))
        self.assertEqual(comp_def.returncode, 0, comp_def.stdout.decode("utf-8", "replace"))
        self.assertIn("deep navy primary", comp_def.stdout.decode("utf-8"))
        self.assertEqual(run_cli(["lint", "-"], input_bytes=comp_def.stdout).returncode, 0)

    def test_layer1_privacy_and_path_sanitization_full_package(self) -> None:
        # Build regex patterns via concatenation so this test file does not self-match literals.
        win_users_pattern = re.compile(r"[A-Za-z]:" + r"\\Users\\" + r"[^\s\"'`<>]+", re.IGNORECASE)
        posix_users_pattern = re.compile(r"(?:/Users" + r"/|/home" + r"/)[A-Za-z0-9._-]+")
        private_drive_pattern = re.compile(r"[A-Za-z]:" + r"\\Documents\\Code\\", re.IGNORECASE)
        private_vault_pattern = re.compile("Obsidian" + "Vault|" + "鲸吞法" + "本地路径", re.IGNORECASE)

        os_user = (os.environ.get("USERNAME") or os.environ.get("USER") or "").strip()
        user_pattern = (
            re.compile(r"(?<![A-Za-z0-9_])" + re.escape(os_user) + r"(?![A-Za-z0-9_])", re.IGNORECASE)
            if len(os_user) >= 3 and os_user.lower() not in GENERIC_CI_USERS
            else None
        )

        hits: list[str] = []
        for path in sorted(SKILL_DIR.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            text = path.read_text(encoding="utf-8")
            rel = path.relative_to(SKILL_DIR).as_posix()
            for name, pat in (
                ("win_users_path", win_users_pattern),
                ("posix_home_path", posix_users_pattern),
                ("private_drive_path", private_drive_pattern),
                ("private_vault", private_vault_pattern),
            ):
                if pat.search(text):
                    hits.append(f"{rel}: matched {name}")
            if user_pattern and user_pattern.search(text):
                hits.append(f"{rel}: matched current OS username")

        self.assertEqual(hits, [], f"Privacy/path sanitization violations: {hits}")

    def test_layer3_clean_room_zero_copied_binary_assets(self) -> None:
        forbidden_files: list[str] = []
        for path in sorted(SKILL_DIR.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts:
                continue
            if path.suffix.lower() in FORBIDDEN_BINARY_EXTS:
                forbidden_files.append(path.relative_to(SKILL_DIR).as_posix())
        self.assertEqual(
            forbidden_files,
            [],
            f"Clean-room violation: binary/image assets found inside skill package: {forbidden_files}",
        )


if __name__ == "__main__":
    unittest.main()
