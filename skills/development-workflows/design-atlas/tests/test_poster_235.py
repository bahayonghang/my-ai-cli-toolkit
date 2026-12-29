"""Query and start a poster through the public offline CLI, outside the skill."""

import json
from pathlib import Path
import tempfile
import unittest

from _effect_cli import effects


class Poster(unittest.TestCase):
    def test_start_without_installing_fonts_or_modifying_the_host(self):
        with tempfile.TemporaryDirectory() as directory:
            host = Path(directory)
            contract = host / "DESIGN.md"
            original = b"# Existing project\r\n"
            contract.write_bytes(original)

            item, = json.loads(effects(host, "search", "海报", "--format", "json"))["items"]
            self.assertEqual(item["id"], "canvas-design")
            self.assertTrue(item["starter_available"])
            folder = host / "海报 01"
            effects(host, "scaffold", item["id"], "--out", folder.name)
            self.assertEqual(set(host.iterdir()), {contract, folder})
            self.assertEqual(contract.read_bytes(), original)
            manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["libraries"], [])
            self.assertIn(item["source"], manifest["source"])
            self.assertIn("PNG", manifest["export"])
            self.assertEqual({p.name for p in folder.iterdir()},
                             {"manifest.json", "index.html", "poster.js", "README.md"})
            copy = (folder / manifest["fallback"]).read_text(encoding="utf-8")
            for text in ("过境", "IN PASSAGE", "北岸自然馆", "11 月 16 日", "09:00–17:00"):
                self.assertIn(text, copy)
