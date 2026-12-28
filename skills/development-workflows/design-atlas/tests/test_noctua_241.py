"""Offline exhibition works can each travel without the other output or a runtime."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


CLI = Path(__file__).resolve().parents[1] / "scripts/design_catalog.py"


class Exhibition(unittest.TestCase):
    def test_exhibition_pass(self):
        self.start("镭射卡", "holo", "年度会员证")

    def test_summer_programme(self):
        params = self.start("粒子背景", "ambient-section-particles", "夏季特展")
        self.assertEqual(params["seed"], 241)
        self.assertEqual(params["limit"], 64)
        self.assertEqual(params["areaPerLight"], 5200)
        self.assertAlmostEqual(params["stepMs"], 1000 / 30)

    def start(self, search, kind, label):
        with tempfile.TemporaryDirectory() as cwd:
            def run(*args):
                return subprocess.check_output([sys.executable, "-I", CLI, "effects", *args],
                                               cwd=cwd, encoding="utf-8")

            row, = json.loads(run("search", search, "--format", "json"))["items"]
            self.assertEqual(row["id"], kind)
            self.assertTrue(row["starter_available"])
            self.assertIn("index.html", run("scaffold", kind, "--out", "展览 01"))
            folder = Path(cwd) / "展览 01"
            manifest = json.loads((folder / "manifest.json").read_text("utf-8"))
            self.assertEqual(manifest["libraries"], [])
            self.assertIn(row["source"], manifest["source"])
            self.assertIn("MIT", manifest["license"])
            self.assertEqual({p.name for p in folder.iterdir()}, {
                "manifest.json", "index.html", "plate.svg", "paper.css",
                "exhibit.js", "layer.js", "README.md",
            })
            html = (folder / manifest["preview"]).read_text("utf-8")
            self.assertIn(label, html)
            self.assertIn("同行人数", html)
            self.assertNotIn("https:", html)
            for name in ("paper.css", "exhibit.js", "layer.js", manifest["fallback"]):
                self.assertIn(name, html)
            self.assertTrue(ET.parse(folder / manifest["fallback"]).getroot().findtext(
                "{http://www.w3.org/2000/svg}title"))
            return manifest["parameters"]
