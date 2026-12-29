"""Both shader starters must leave the project intact and work in isolation."""

import json
from pathlib import Path
import tempfile
import unittest

from _effect_cli import effects


class ShaderStudios(unittest.TestCase):
    def test_offline_handoff(self):
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder).resolve()
            (project / "DESIGN.md").write_bytes(b"keep")
            for effect in ("shader-dev", "liquid-metal"):
                with self.subTest(effect=effect):
                    result = effects(project, "show", effect, "--format", "json")
                    self.assertTrue(json.loads(result)["items"][0]["starter_available"])
                    out = project / (effect + " 独立")
                    receipt = effects(project, "scaffold", effect, "--out", out.name)
                    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
                    self.assertEqual(manifest["id"], effect)
                    self.assertEqual(manifest["libraries"], [])
                    for key in ("entry", "preview", "fallback"):
                        self.assertIn(manifest[key], receipt)
                        self.assertGreater((out / manifest[key]).stat().st_size, 0)
                    self.assertEqual({file.name for file in out.iterdir()}, {
                        "manifest.json", "README.md", "index.html", "study.css",
                        "studio.js", "work.js", "still.svg",
                    })
                    self.assertNotIn("<script", (out / "still.svg").read_text(encoding="utf-8"))
                    self.assertEqual((project / "DESIGN.md").read_bytes(), b"keep")
            self.assertEqual(len(list(project.iterdir())), 3)
