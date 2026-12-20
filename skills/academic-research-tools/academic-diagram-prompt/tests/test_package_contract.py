#!/usr/bin/env python3
"""Package contract tests for academic-diagram-prompt (Seam B)."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

import yaml

SKILL_DIR = Path(__file__).resolve().parents[1]
SKILL_MD = SKILL_DIR / "SKILL.md"
INTERFACE_YAML = SKILL_DIR / "agents" / "interface.yaml"

REQUIRED_FRONTMATTER_KEYS = {"name", "description", "category", "tags", "version"}


def parse_frontmatter(text: str) -> tuple[dict, str]:
    assert text.startswith("---\n"), "SKILL.md must start with YAML frontmatter"
    lines = text.splitlines()
    end_idx = lines[1:].index("---") + 1
    fm = yaml.safe_load("\n".join(lines[1:end_idx]))
    body = "\n".join(lines[end_idx + 1 :])
    return fm, body


class TestPackageContract(unittest.TestCase):
    def test_skill_frontmatter_five_top_level_fields_and_no_redundant_manifests(self) -> None:
        self.assertTrue(SKILL_MD.is_file(), "SKILL.md missing")
        fm, _ = parse_frontmatter(SKILL_MD.read_text(encoding="utf-8"))
        self.assertIsInstance(fm, dict)
        self.assertEqual(
            set(fm.keys()),
            REQUIRED_FRONTMATTER_KEYS,
            f"Expected exact 5 top-level frontmatter keys, got {sorted(fm.keys())}",
        )
        self.assertEqual(fm["name"], "academic-diagram-prompt")
        self.assertEqual(fm["category"], "academic-research-tools")
        self.assertEqual(str(fm["version"]), "1.0.0")
        self.assertIsInstance(fm["tags"], list)
        self.assertTrue(len(fm["tags"]) >= 5)
        self.assertTrue(all(isinstance(t, str) and t.strip() for t in fm["tags"]))

        desc = str(fm["description"]).strip()
        self.assertTrue(desc)
        self.assertLessEqual(len(desc), 1024, f"description length {len(desc)} exceeds 1024")
        self.assertNotIn("<", desc)
        self.assertNotIn(">", desc)
        # Bilingual triggers
        self.assertTrue(re.search(r"[\u4e00-\u9fff]", desc), "description must include Chinese triggers")
        self.assertTrue(re.search(r"[A-Za-z]{4,}", desc), "description must include English triggers")

        # Single version source of truth: no manifest.json or package.json
        self.assertFalse((SKILL_DIR / "manifest.json").exists(), "manifest.json must not exist")
        self.assertFalse((SKILL_DIR / "package.json").exists(), "package.json must not exist")

    def test_skill_body_modes_dual_axis_and_script_path_conventions(self) -> None:
        _, body = parse_frontmatter(SKILL_MD.read_text(encoding="utf-8"))
        for mode in ("construct", "diagnose", "revise", "from-reference"):
            self.assertIn(mode, body, f"SKILL.md must declare mode {mode}")

        self.assertIn("<skill-dir>/scripts/diagram_prompt_cli.py", body)
        self.assertNotIn("$SKILL_DIR", body)
        self.assertIn("PYTHONUTF8", body)
        self.assertIn("manual checklist only", body)

        # Reject bare relative `python scripts/...` command invocations
        self.assertIsNone(
            re.search(r"(?:python|python3)\s+[\"']?scripts/", body),
            "SKILL.md must not invoke bare relative scripts/ paths",
        )

        # All backtick-referenced local paths must resolve
        without_fences = re.sub(r"````[\s\S]*?````|```[\s\S]*?```", "", body)
        pattern = re.compile(
            r"(?:^|[\s\"'(])(?:<skill-dir>/)?((?:references|scripts|assets|evals|agents|reports)/[^\s\"'`),]+)"
        )
        missing: list[str] = []
        checked = 0
        for span in re.finditer(r"`([^`\n]+)`", without_fences):
            for match in pattern.finditer(span.group(1)):
                rel = match.group(1).rstrip(".,;:")
                if "*" in rel or "<" in rel:
                    continue
                checked += 1
                if not (SKILL_DIR / rel).exists():
                    missing.append(rel)
        self.assertGreaterEqual(checked, 3, "Expected at least 3 skill-relative path references")
        self.assertEqual(missing, [], f"Broken local paths in SKILL.md: {missing}")

    def test_agent_interface_aligns_with_category_contract(self) -> None:
        self.assertTrue(INTERFACE_YAML.is_file(), "agents/interface.yaml missing")
        data = yaml.safe_load(INTERFACE_YAML.read_text(encoding="utf-8"))
        self.assertIsInstance(data, dict)

        for section in ("interface", "compatibility"):
            self.assertIn(section, data, f"Missing top-level section {section}")

        iface = data["interface"]
        for key in ("display_name", "short_description", "default_prompt"):
            self.assertTrue(isinstance(iface.get(key), str) and iface[key].strip(), f"Missing interface.{key}")

        compat = data["compatibility"]
        for sub in ("canonical_format", "adapter_targets", "activation", "execution", "trust", "permissions", "degradation"):
            self.assertIn(sub, compat, f"Missing compatibility.{sub}")

        self.assertEqual(compat["canonical_format"], "agent-skills")
        self.assertEqual(compat["trust"]["remote_inline_execution"], "forbid")
        self.assertEqual(compat["permissions"]["credentials"], "forbid")
        self.assertEqual(compat["permissions"]["network"], "none")

        degradation = compat["degradation"]
        self.assertIn("no_native_image_gen", degradation)
        self.assertIn("no_python_exec", degradation)
        self.assertIn("manual checklist only", degradation["no_python_exec"])


if __name__ == "__main__":
    unittest.main()
