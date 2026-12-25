#!/usr/bin/env python3
"""Release 0.19.0 contract tests for design-atlas style:air-bloom, evals, ADR-0011, Trellis specs, and clean-room rules."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

from _contract_helpers import (  # noqa: E402
    BASELINE_ALL_ENTRIES_MANIFEST_SHA256,
    BASELINE_FIRST_PARTY_MANIFEST_SHA256,
    LOCKED_0120_DESC_TOKENS,
    LOCKED_0130_DESC_TOKENS,
    LOCKED_0140_DESC_TOKENS,
    LOCKED_0160_DESC_TOKENS,
    LOCKED_0170_DESC_TOKENS,
    REPO_ROOT,
    SKILL_ROOT,
    assert_adr_0011_and_glossary,
    assert_clean_room_and_anti_doxxing,
    manifest_sha256,
    section_body,
    skill_version,
)

CATALOG = SKILL_ROOT / "assets" / "catalog"
EVALS_PATH = SKILL_ROOT / "evals" / "evals.json"
BACKEND_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "backend" / "skill-helper-command-contracts.md"
AUTHORING_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "guides" / "skill-authoring-conventions.md"

BASELINE_EVALS_1_112_SHA256 = "2a852445fcfa03d2db711e9ab9e84d7c21db7b633f092ff6442c6fdcea4f6deb"
BASELINE_0190_INDEX_SHA256 = "3b2d93600a7a297a399eb3340455898e9d3e58dde3640b507c237b388ed90f0a"
BASELINE_0190_ENTRIES_SHA256 = "390655a70ea93af35b51eaec08a16085e4b6e0cf5fa204c90d56cef1e0259ed4"
BASELINE_0190_FP_SHA256 = "ef1f8b45c4bd2703c6d648379acf0cb3e46074ca32763c153a44fe9469097b79"
BASELINE_0190_OVERLAYS_SHA256 = "bfdefab515057c74fa5a91770b63974e3d9ed00d30c1aba3ebd411cc0eb949c4"
BASELINE_0190_ALL_CATALOG_SHA256 = "d3c81b10d0c0ebc9e57227b2dd0d1cbbcde91818af59c9e0840326920962487e"

NEW_0180_DESC_TOKENS = (
    "motion libraries",
    "micro-interactions",
    "动效组件库",
    "微交互",
)

NEW_0190_DESC_TOKENS = (
    "206",
    "71 styles",
    "air-bloom",
    "柔雾渐变",
    "soft-mist gradients",
)

EXPECTED_AIR_BLOOM_PRESETS = (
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

# Clean-room negative tokens (third-party card brand/copy that must NEVER be copied).
FORBIDDEN_CARD_FRAGMENTS = (
    "UI " + "MOMENTS",
    "Warm rose blush and sunlit " + "apricot",
    "Young lime mist and cool " + "jade",
    "Brushed champagne light " + "softening",
)


class Release0190EntrypointContractTests(unittest.TestCase):
    def test_skill_md_0190_frontmatter_and_description_budget(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(skill_version(skill_md), (0, 19, 0))
        m = re.search(r'^description:\s*"([^"]+)"', skill_md, re.MULTILINE)
        self.assertIsNotNone(m, "SKILL.md description missing")
        assert m is not None
        desc = m.group(1)
        self.assertLessEqual(len(desc), 1024, f"description length {len(desc)} > 1024")
        self.assertNotRegex(desc, r"[<>]", "description must not contain angle brackets")

        for token in (
            *LOCKED_0120_DESC_TOKENS,
            *LOCKED_0130_DESC_TOKENS,
            *LOCKED_0140_DESC_TOKENS,
            *LOCKED_0160_DESC_TOKENS,
            *LOCKED_0170_DESC_TOKENS,
            *NEW_0180_DESC_TOKENS,
            *NEW_0190_DESC_TOKENS,
        ):
            with self.subTest(token=token):
                self.assertIn(token, desc)

        for token in (
            "style:air-bloom",
            *EXPECTED_AIR_BLOOM_PRESETS,
            "assets/reference/air-bloom/index.html",
            "206 catalog entries",
        ):
            with self.subTest(skill_token=token):
                self.assertIn(token, skill_md)

    def test_readme_and_interface_yaml_synced_to_0190(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        for token in (
            "0.19.0",
            "206 个可见条目",
            "71 个通用风格",
            "207 项",
            "style:air-bloom",
            *EXPECTED_AIR_BLOOM_PRESETS,
            "assets/reference/air-bloom/index.html",
            "ADR-0011",
            "@guanmo_ai",
            "2135919388473913687",
            "color-stops-only",
            "pbakaus/impeccable@colorize",
            "jakubkrehel/skills@better-colors",
            "mengto/skills@mesh-gradient-dark-blue-clean",
            "dembrandt/dembrandt-skills@algorithmic-color-palette",
            "meodai/skill.color-expert",
            "jezweb/claude-skills@color-palette",
            "rating evidence unavailable",
            "missing evidence",
            "| 质感与空间深度 / Tactile & Depth | 9 |",
        ):
            with self.subTest(readme_token=token):
                self.assertIn(token, readme)

        interface_yaml = (SKILL_ROOT / "agents" / "interface.yaml").read_text(encoding="utf-8")
        keys = [
            line.strip().split(":", 1)[0]
            for line in interface_yaml.splitlines()
            if line.startswith("  ") and not line.startswith("    ") and ":" in line
        ]
        self.assertEqual(keys, ["display_name", "short_description", "default_prompt"])
        for stale in ("203", "204", "205"):
            self.assertNotIn(stale, interface_yaml)
        for token in (
            "206",
            "style:air-bloom",
            "Protective Sheet Floor",
            "Atmospheric Bloom Layer",
            *EXPECTED_AIR_BLOOM_PRESETS,
        ):
            with self.subTest(interface_token=token):
                self.assertIn(token, interface_yaml)


class Release0190CatalogEvalsAdrAndCleanRoomTests(unittest.TestCase):
    def test_catalog_206_visible_207_total_and_prior_206_entries_byte_invariant(self) -> None:
        index = json.loads((CATALOG / "index.json").read_text(encoding="utf-8"))
        entries = index["entries"]
        self.assertEqual(len(entries), 207)
        visible = [e for e in entries if not e.get("superseded_by")]
        self.assertEqual(len(visible), 206)
        self.assertEqual([e["id"] for e in entries if e.get("superseded_by")], ["style:riso"])

        prior_entry_paths = [CATALOG / e["path"] for e in entries if e["id"] != "style:air-bloom"]
        prior_fp_paths = [p for p in (CATALOG / "first-party").glob("*.md") if p.name != "air-bloom.md"]
        self.assertEqual(manifest_sha256(prior_entry_paths, CATALOG), BASELINE_ALL_ENTRIES_MANIFEST_SHA256)
        self.assertEqual(manifest_sha256(prior_fp_paths, CATALOG), BASELINE_FIRST_PARTY_MANIFEST_SHA256)

        self.assertEqual(hashlib.sha256((CATALOG / "index.json").read_bytes()).hexdigest(), BASELINE_0190_INDEX_SHA256)
        self.assertEqual(manifest_sha256([CATALOG / e["path"] for e in entries], CATALOG), BASELINE_0190_ENTRIES_SHA256)
        self.assertEqual(manifest_sha256(list((CATALOG / "first-party").glob("*.md")), CATALOG), BASELINE_0190_FP_SHA256)
        self.assertEqual(manifest_sha256(list((CATALOG / "overlays").glob("*.json")), CATALOG), BASELINE_0190_OVERLAYS_SHA256)
        self.assertEqual(manifest_sha256([p for p in CATALOG.rglob("*") if p.is_file()], CATALOG), BASELINE_0190_ALL_CATALOG_SHA256)

    def test_evals_preserve_1_to_112_canonical_digest_and_lock_113_to_118(self) -> None:
        manifest = json.loads(EVALS_PATH.read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")
        self.assertTrue(set(range(1, 119)).issubset(by_id))

        baseline_1_112 = [by_id[i] for i in range(1, 113)]
        canon = json.dumps(baseline_1_112, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        self.assertEqual(hashlib.sha256(canon).hexdigest(), BASELINE_EVALS_1_112_SHA256)

        expected_new = {
            113: ("style:air-bloom", "sakura-silk", "#FFD8E2", "#FAA6C4", "#E97EA6", "assets/reference/air-bloom/index.html"),
            114: ("palette style:air-bloom", "matcha-dew", "--format css", "--bg-air-bloom"),
            115: ("curated-only", "hue:", "exit code 2", "glacier-mist"),
            116: ("slop_check.mjs", "DECLARED['2a']", "wisteria-air", "rose-quartz", "DA10"),
            117: ("#4E8BFF", "#3B92E8", "Protective Sheet Floor", "accent-fill"),
            118: ("ADR-0011", "206", "207", "@guanmo_ai", "2135919388473913687", "missing evidence"),
        }
        for eval_id, tokens in expected_new.items():
            case = by_id[eval_id]
            dumped = json.dumps(case, ensure_ascii=False)
            self.assertGreaterEqual(len(case["assertions"]), 4)
            for token in tokens:
                with self.subTest(eval_id=eval_id, token=token):
                    self.assertIn(token, dumped)

    def test_adr_0011_glossary_trellis_specs_and_clean_room(self) -> None:
        assert_adr_0011_and_glossary(self)
        backend_spec = BACKEND_SPEC_PATH.read_text(encoding="utf-8")
        for token in ("0.19.0", "air-bloom", "ADR-0011", "test_air_bloom_palette.py", "test_release_0190_contract.py"):
            self.assertIn(token, backend_spec)
        authoring_spec = AUTHORING_SPEC_PATH.read_text(encoding="utf-8")
        for token in ("0.19.0", "style:air-bloom", "ADR-0011", "test_release_0190_contract.py", "missing evidence"):
            self.assertIn(token, authoring_spec)

        assert_clean_room_and_anti_doxxing(self)
        # Ensure zero downloaded jpg/png posters and zero verbatim third-party card copy under air-bloom assets.
        self.assertEqual(list((SKILL_ROOT / "assets" / "reference" / "air-bloom").glob("*.jpg")), [])
        for path in sorted(SKILL_ROOT.rglob("*")):
            if path.is_file() and path.suffix in {".md", ".json", ".html", ".py", ".yaml"} and path.name != "test_release_0190_contract.py":
                txt = path.read_text(encoding="utf-8", errors="replace")
                for bad in FORBIDDEN_CARD_FRAGMENTS:
                    self.assertNotIn(bad, txt, f"Clean-room violation in {path.relative_to(SKILL_ROOT)}")


if __name__ == "__main__":
    unittest.main()
