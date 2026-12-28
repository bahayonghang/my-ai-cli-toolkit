"""Ask for a standalone ink filter cutaway beside an existing project."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from xml.etree import ElementTree


SKILL = Path(__file__).resolve().parents[1]
CLI = SKILL / "scripts/design_catalog.py"
SVG = "{http://www.w3.org/2000/svg}"


class Anatomy(unittest.TestCase):
    def test_editable_section_with_independent_reading_order(self):
        with tempfile.TemporaryDirectory() as home:
            host = Path(home).resolve() / "现有项目"
            host.mkdir()
            (host / "DESIGN.md").write_bytes(b"# Keep\r\n")
            work = host.parent / "剖面 01"

            def effects(*args):
                result = subprocess.run(
                    [sys.executable, "-I", str(CLI), "effects", *args], cwd=host,
                    capture_output=True, encoding="utf-8",
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                return result.stdout

            row, = json.loads(effects("search", "技术剖面", "--format", "json"))["items"]
            self.assertEqual(row["id"], "anatomy")
            self.assertTrue(row["starter_available"])
            effects("scaffold", "anatomy", "--out", str(work))
            self.assertEqual(list(host.rglob("*")), [host / "DESIGN.md"])
            self.assertEqual((host / "DESIGN.md").read_bytes(), b"# Keep\r\n")

            manifest = json.loads((work / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["libraries"], [])
            section = ElementTree.parse(work / manifest["entry"]).getroot()
            preview = (work / manifest["preview"]).read_text(encoding="utf-8")
            source = (work / manifest["fallback"]).read_text(encoding="utf-8")
            self.assertIn('src="section.svg"', preview)
            self.assertIn("<ol>", preview)
            self.assertIn("示意", section.findtext(SVG + "desc"))
            self.assertIn("示意", source)
            self.assertFalse({node.tag for node in section.iter()} &
                             {SVG + tag for tag in ("script", "animate", "image")})
            names = ("入口", "上腔", "滤片", "下腔", "出口")
            for text in (source, preview.split("<ol>")[1], section.findtext(SVG + "desc")):
                offsets = [text.index(name) for name in names]
                self.assertEqual(offsets, sorted(offsets))

            # F-08 is a teaching model. Each dimension given in mm uses 3 drawing units per mm.
            by_id = {node.get("id"): node for node in section.iter() if "id" in node.attrib}
            rows = [line.split() for line in source.splitlines() if line.startswith(tuple(k + " " for k in "ABCDE"))]
            self.assertEqual([row[0] for row in rows], list("ABCDE"))
            self.assertEqual([row[2] for row in rows], list("BCDE—"))
            self.assertEqual([int(row[4]) for row in rows], [12, 48, 8, 48, 12])
            for key, name, next_part, metric, value in rows:
                part = by_id[key]
                labels = ["".join(text.itertext()) for text in by_id["label-" + key].findall(SVG + "text")]
                self.assertEqual(labels, [key + " " + name, f"{metric} {value} mm"])
                self.assertEqual(int(part.get({"内径": "width", "厚度": "height"}[metric])), 3 * int(value))
                self.assertEqual(2 * int(part.get("x")) + int(part.get("width")), 296)
                if next_part != "—":
                    self.assertEqual(int(part.get("y")) + int(part.get("height")),
                                     int(by_id[next_part].get("y")))
            self.assertEqual(by_id["C"].get("width"), by_id["B"].get("width"))
            self.assertEqual(by_id["C"].get("width"), by_id["D"].get("width"))
