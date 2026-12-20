#!/usr/bin/env python3
"""Package contract tests for code-video (Seam B, Ticket #160)."""

from __future__ import annotations

import re
import unittest

from _helpers import SKILL_DIR, has_bilingual_triggers, load_yaml_file, parse_frontmatter

SKILL_MD = SKILL_DIR / "SKILL.md"
INTERFACE_YAML = SKILL_DIR / "agents" / "interface.yaml"

REQUIRED_FIVE_KEYS = {"name", "description", "category", "tags", "version"}
ALLOWED_KEYS = REQUIRED_FIVE_KEYS | {"allowed-tools"}


class TestPackageContract(unittest.TestCase):
    def test_frontmatter_five_top_level_fields_allowed_tools_and_single_version_source(self) -> None:
        self.assertTrue(SKILL_MD.is_file(), "SKILL.md missing")
        fm, _ = parse_frontmatter(SKILL_MD)
        self.assertIsInstance(fm, dict)
        self.assertTrue(
            REQUIRED_FIVE_KEYS.issubset(fm.keys()),
            f"Missing required frontmatter keys: {sorted(REQUIRED_FIVE_KEYS - set(fm.keys()))}",
        )
        self.assertTrue(
            set(fm.keys()).issubset(ALLOWED_KEYS),
            f"Unexpected frontmatter keys: {sorted(set(fm.keys()) - ALLOWED_KEYS)}",
        )
        self.assertEqual(fm["name"], "code-video")
        self.assertEqual(fm["category"], "docs-writing-publishing")
        self.assertEqual(str(fm["version"]), "1.0.0")

        tags = fm["tags"]
        self.assertIsInstance(tags, list)
        self.assertGreaterEqual(len(tags), 5)
        self.assertTrue(all(isinstance(t, str) and t.strip() for t in tags))

        desc = str(fm["description"]).strip()
        self.assertTrue(desc)
        self.assertLessEqual(len(desc), 1024, f"description length {len(desc)} exceeds 1024")
        self.assertNotIn("<", desc)
        self.assertNotIn(">", desc)
        self.assertTrue(has_bilingual_triggers(desc), "description must include Chinese and English triggers")
        for neighbor in ("touying", "html-artifact", "academic-figure", "academic-diagram-prompt"):
            self.assertIn(neighbor, desc, f"description must declare exclusion for {neighbor}")

        allowed_tools = fm.get("allowed-tools")
        self.assertIsInstance(allowed_tools, str, "allowed-tools must be a comma-separated string, not a list")
        parts = [p.strip() for p in allowed_tools.split(",")]
        self.assertGreaterEqual(len(parts), 2)
        self.assertTrue(all(parts))

        # Single version source of truth: forbid redundant manifest.json / package.json
        self.assertFalse((SKILL_DIR / "manifest.json").exists(), "manifest.json must not exist")
        self.assertFalse((SKILL_DIR / "package.json").exists(), "package.json must not exist")

    def test_skill_body_declares_four_modes_precedence_dual_axis_and_skill_dir_contract(self) -> None:
        _, body = parse_frontmatter(SKILL_MD)
        for mode in ("plan", "build", "prompt", "review"):
            self.assertIn(mode, body, f"SKILL.md must declare mode {mode}")

        # Mode selection precedes capability probing
        mode_idx = body.lower().find("mode selection")
        probe_idx = body.lower().find("capability probing")
        self.assertGreater(mode_idx, -1, "SKILL.md must have a Mode Selection section")
        self.assertGreater(probe_idx, -1, "SKILL.md must have a Capability Probing section")
        self.assertLess(mode_idx, probe_idx, "Mode selection must precede capability probing")

        self.assertIn("<skill-dir>/scripts/code_video_cli.py", body)
        self.assertNotIn("$SKILL_DIR", body)
        self.assertIn("PYTHONUTF8", body)
        self.assertIn("py -3", body)
        self.assertIn("manual checklist only", body)
        self.assertIn("no_python_exec", body)
        self.assertIn("no_local_render_toolchain", body)
        self.assertIn("Video Blueprint", body)
        self.assertIn("Beat Sheet", body)
        self.assertIn("Pure-Code Contract", body)
        self.assertIn("Deterministic Seek Contract", body)
        self.assertIn("Model Execution Profile", body)
        self.assertIn("Contact Sheet Gate", body)

        # Reject bare relative python scripts/... calls
        self.assertIsNone(
            re.search(r"(?:python|python3|py\s+-3)\s+[\"']?scripts/", body),
            "SKILL.md must not invoke bare relative scripts/ paths",
        )

        # All backtick-referenced local paths must resolve inside SKILL_DIR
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

    def test_neutral_agent_interface_declares_zero_credentials_and_two_axis_degradation(self) -> None:
        self.assertTrue(INTERFACE_YAML.is_file(), "agents/interface.yaml missing")
        data = load_yaml_file(INTERFACE_YAML)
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
        self.assertIn("no_python_exec", degradation)
        self.assertIn("manual checklist only", degradation["no_python_exec"])
        self.assertIn("no_local_render_toolchain", degradation)
        self.assertIn("WebGL2", degradation["no_local_render_toolchain"])


if __name__ == "__main__":
    unittest.main()
