"""The offline mixed-script comparison is reachable with the installed guides."""
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "assets/reference/mixed-script/index.html"


class MixedScriptTests(unittest.TestCase):
    def test_problem_and_typography_routes_reach_the_same_offline_comparison(self):
        for guide in ("problem-index.md", "typography-system.md"):
            with self.subTest(guide=guide):
                doc = ROOT / "references" / guide
                self.assertIn("](../assets/reference/mixed-script/index.html)",
                              doc.read_text(encoding="utf-8"))
        self.assertTrue(DEMO.is_file())
