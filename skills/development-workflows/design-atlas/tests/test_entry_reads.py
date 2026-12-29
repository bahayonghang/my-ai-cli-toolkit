"""Observable reads in recorded CLI output. No model or host setup required."""

import json
import subprocess
import sys
import unittest
from pathlib import Path


class EntryReads(unittest.TestCase):
    def test_distinguish_filtered_reads_from_listing_and_model_claims(self):
        path = ".agents/skills/design-atlas/SKILL.md"
        excerpt = next(line for line in (Path(__file__).parents[1] / "SKILL.md")
                       .read_text(encoding="utf-8").splitlines() if line.startswith("- **Problem"))
        for command, output, expected in [
            ("rg --files", path, "unseen"),
            ("cat another/SKILL.md", "name: another", "unseen"),
            ("cat " + path, "File not found", "attempt"),
            ("rg Problem " + path, "34:" + excerpt, "excerpt"),
            ("cat " + path.replace("/", "\\"), "---\nname: design-atlas\n", "header"),
        ]:
            with self.subTest(command=command):
                events = [
                    {"type": "turn.started"},
                    {"type": "item.completed", "item": {"type": "agent_message", "text": "name: design-atlas"}},
                    {"type": "item.completed", "item": {"type": "command_execution",
                     "command": command, "aggregated_output": output}},
                ]
                result = subprocess.run(
                    [sys.executable, "-B", "-X", "utf8", str(Path(__file__).with_name("entry_reads.py"))],
                    input="\n".join(map(json.dumps, events)), capture_output=True, encoding="utf-8", check=True,
                )
                self.assertEqual(result.stdout.strip(), expected)
