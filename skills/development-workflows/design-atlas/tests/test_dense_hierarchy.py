"""Public route to the offline comparison. Browser replay lives in fixtures."""
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEMO = "../assets/reference/dense-hierarchy/index.html"


class DenseHierarchyTests(unittest.TestCase):
    def test_find_workbench_from_both_guides_and_open_without_a_server(self):
        for name in ("problem-index.md", "typography-system.md"):
            with self.subTest(name=name):
                guide = ROOT / "references" / name
                self.assertIn(DEMO, re.findall(r"\]\(([^)]+)\)", guide.read_text(encoding="utf-8")))
        page = ROOT / "references" / DEMO
        sources = re.findall(r'(?:src|href)="([^"]+)"', page.read_text(encoding="utf-8"))
        self.assertTrue(sources)
        for source in sources:
            asset = (page.parent / source).resolve()
            self.assertTrue(asset.is_relative_to(page.parent.resolve()) and asset.is_file(), source)
