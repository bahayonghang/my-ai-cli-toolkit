"""Public, isolated artwork handoff for the two pointer requests."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import xml.etree.ElementTree as ET

from _effect_cli import effects


class PointerArtwork(unittest.TestCase):
    def test_linked_print_survives_independent_handoffs(self):
        with TemporaryDirectory() as tmp:
            parent = Path(tmp).resolve()

            for prompt, effect in (("鼠标拖尾", "add-shader-cursor-trail"),
                                   ("图片变形", "shaders-cursor-ripples")):
                with self.subTest(prompt=prompt):
                    rows = json.loads(effects(parent, "search", prompt, "--format", "json"))["items"]
                    self.assertEqual([r["id"] for r in rows], [effect])
                    self.assertTrue(rows[0]["starter_available"])
                    out = parent / (prompt + " 独立作品")
                    receipt = effects(parent, "scaffold", effect, "--out", out.name)
                    meta = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
                    self.assertEqual(meta["id"], effect)
                    self.assertIn(rows[0]["source"], meta["source"])
                    self.assertEqual(meta["libraries"], [])
                    for key in ("entry", "preview", "fallback"):
                        self.assertIn(meta[key], receipt)
                        self.assertTrue((out / meta[key]).is_file())
                    page = (out / meta["preview"]).read_text(encoding="utf-8")
                    self.assertIn(f'src="{meta["fallback"]}"', page)
                    self.assertIn('href="#notes"', page)
                    svg = ET.parse(out / meta["fallback"]).getroot()
                    self.assertEqual(svg.get("viewBox"), "0 0 1600 800")
                    self.assertFalse(svg.findall(".//{*}script"))
            self.assertEqual(len(list(parent.iterdir())), 2)
