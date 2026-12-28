"""Offline logo commission, through the installed public interface only."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


CLI = Path(__file__).resolve().parents[1] / "scripts/design_catalog.py"


class WebMark(unittest.TestCase):
    def test_review_then_create_a_standalone_editable_mark(self):
        with tempfile.TemporaryDirectory() as cwd:
            def effects(*args):
                return subprocess.check_output(
                    [sys.executable, "-I", CLI, "effects", *args], cwd=cwd, encoding="utf-8"
                )

            host = Path(cwd) / "logo.svg"
            host.write_bytes(b'<svg xmlns="http://www.w3.org/2000/svg"/>')
            before = {p: p.read_bytes() for p in Path(cwd).iterdir()}
            review = json.loads(effects("show", "网页动标", "--format", "json"))["items"][0]
            self.assertEqual(review["id"], "pixel2motion")
            self.assertIn("标志", review["fallback"])
            self.assertEqual({p: p.read_bytes() for p in Path(cwd).iterdir()}, before)
            self.assertTrue(review["starter_available"])

            out = Path(cwd) / "四翼 01"
            receipt = effects("scaffold", "pixel2motion", "--out", out.name)
            self.assertEqual(set(Path(cwd).iterdir()), {host, out})
            self.assertEqual(host.read_bytes(), before[host])
            data = json.loads((out / "manifest.json").read_text("utf-8"))
            self.assertEqual(data["id"], review["id"])
            self.assertIn(review["source"], data["source"])
            self.assertIn("MIT", data["license"])
            self.assertEqual(data["libraries"], [])
            for key in ("entry", "preview", "fallback"):
                self.assertIn(data[key], receipt)
                self.assertTrue((out / data[key]).read_bytes())
            self.assertEqual({p.suffix for p in out.iterdir()}, {".svg", ".html", ".js", ".md", ".json"})
            page = (out / data["preview"]).read_text("utf-8")
            self.assertIn(data["fallback"], page)
            self.assertIn(data["entry"], page)
            self.assertNotRegex(page, r"https?:|<video|<audio")
            svg = ET.parse(out / data["fallback"]).getroot()
            self.assertTrue(svg.findtext("{*}title"))
            self.assertEqual(svg.attrib["viewBox"], "0 0 320 320")
            self.assertIsNone(svg.find(".//{*}script"))
            for node in svg.iter():
                self.assertTrue(node.get("href", "#").startswith("#"))
