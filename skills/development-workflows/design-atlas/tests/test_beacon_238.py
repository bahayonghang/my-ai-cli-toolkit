"""Run both public entry points without a project, browser, or installed runtime."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


CLI = Path(__file__).resolve().parents[1] / "scripts/design_catalog.py"


class Beacon(unittest.TestCase):
    def test_independent_starters_use_one_editable_scene_and_no_installer(self):
        with tempfile.TemporaryDirectory() as cwd:
            def effects(*args):
                return subprocess.check_output(
                    [sys.executable, "-I", CLI, "effects", *args], cwd=cwd, encoding="utf-8"
                )

            self.assertEqual(
                [row["id"] for row in json.loads(effects("search", "偏色", "--format", "json"))["items"]],
                ["threejs-shaders", "threejs-postprocessing"],
            )
            scenes = []
            for kind in ("threejs-shaders", "threejs-postprocessing"):
                row = json.loads(effects("show", kind, "--format", "json"))["items"][0]
                self.assertTrue(row["starter_available"], kind)
                receipt = effects("scaffold", kind, "--out", kind)
                self.assertIn("0.177.0", receipt)
                root = Path(cwd) / kind
                data = json.loads((root / "manifest.json").read_text("utf-8"))
                self.assertEqual(data["id"], kind)
                self.assertIn(row["source"], data["source"])
                self.assertIn("MIT", data["license"])
                self.assertIn("WebGL2", data["runtime"])
                self.assertEqual(data["parameters"]["post"], kind == "threejs-postprocessing")
                self.assertEqual(data["parameters"]["material"], kind == "threejs-shaders")
                self.assertEqual({p.name for p in root.iterdir()},
                                 {"manifest.json", "index.html", "beacon.js", "lamp.js",
                                  "still.svg", "page.js", "page.css", "README.md"})
                preview = (root / data["preview"]).read_text("utf-8")
                self.assertIn(data["fallback"], preview)
                self.assertIn("0.177.0", preview)
                self.assertNotIn("https:", preview)
                static = ET.parse(root / data["fallback"]).getroot()
                self.assertTrue(static.findtext("{http://www.w3.org/2000/svg}title"))
                scenes.append([(root / file).read_bytes() for file in (data["entry"], "lamp.js")])
            self.assertEqual(scenes[0], scenes[1])
