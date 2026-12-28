"""Check the public icon contract and script-free artwork in new directories."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

CLI = Path(__file__).resolve().parents[1] / "scripts/design_catalog.py"


class IconDelivery(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def catalog(self, *args):
        result = subprocess.run(
            [sys.executable, "-I", str(CLI), *args], cwd=self.root,
            capture_output=True, encoding="utf-8",
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_new_icon_module_explains_when_to_keep_the_established_set(self):
        self.catalog("init", "--mode", "scratch", "--root", ".", "--modules", "icons")
        contract = (self.root / "design/icons.md").read_text(encoding="utf-8")
        for term in ("Kubai Icons", "specified", "established", "offline", "original SVG",
                     "## Geometry & Scale", "## Accessibility & Hygiene", "44px"):
            self.assertIn(term, contract)
        self.assertEqual(list(self.root.glob("design/*")), [self.root / "design/icons.md"])
        self.assertFalse((self.root / "package.json").exists())

    def test_each_entry_exports_a_self_contained_editable_set(self):
        for entry in ("kubai-icons", "icon-set-generator"):
            with self.subTest(entry=entry):
                info = json.loads(self.catalog("effects", "show", entry, "--format", "json"))
                self.assertTrue(info["items"][0]["starter_available"])
                path = self.root / f"港湾 {entry}"
                self.catalog("effects", "scaffold", entry, "--out", path.name)
                manifest = json.loads((path / "manifest.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["id"], entry)
                self.assertEqual(manifest["libraries"], [])
                html = (path / manifest["preview"]).read_text(encoding="utf-8")
                self.assertNotIn("<script", html)
                self.assertTrue((path / manifest["fallback"]).is_file())
                icons = sorted(path.glob("*.svg"))
                self.assertEqual(len(icons), 4)
                self.assertEqual(len({p.read_bytes() for p in icons}), 4)
                for icon in icons:
                    self.assertIn(f'href="{icon.name}"', html)
                    svg = ET.parse(icon).getroot()
                    self.assertEqual(svg.get("viewBox"), "0 0 24 24")
                    self.assertEqual(svg.get("stroke"), "currentColor")
                    self.assertEqual(svg.get("stroke-width"), "1.5")
                    self.assertEqual(svg.get("stroke-linecap"), "round")
                    self.assertEqual(svg.get("stroke-linejoin"), "round")
                    for node in svg.iter():
                        self.assertIn(node.tag.split("}")[-1], {"svg", "path", "circle"})
                        for key, value in node.attrib.items():
                            self.assertFalse(key.startswith("on") or "href" in key or "url(" in value)
