"""#242 · Distinguish an offline lookup from an independently usable work."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "scripts/design_catalog.py"


class LocalAgent(unittest.TestCase):
    def test_diagnose_then_build_interruptible_edge_feedback(self):
        with tempfile.TemporaryDirectory() as root:
            def effects(*args):
                return subprocess.check_output(
                    [sys.executable, "-I", CLI, "effects", *args], cwd=root, encoding="utf-8"
                )

            review = json.loads(effects("search", "取消后还亮", "--format", "json"))["items"]
            self.assertEqual([row["id"] for row in review], ["ai-lights"])
            self.assertIn("取消", review[0]["fallback"])
            self.assertEqual(list(Path(root).iterdir()), [])
            receipt = effects("scaffold", review[0]["id"], "--out", "潮位 01")
            self.assertTrue(review[0]["starter_available"])
            work = Path(root) / "潮位 01"
            self.assertEqual(list(Path(root).iterdir()), [work])
            manifest = json.loads((work / "manifest.json").read_text("utf-8"))
            self.assertEqual(manifest["libraries"], [])
            self.assertIn(review[0]["source"], manifest["source"])
            self.assertIn("MIT", manifest["license"])
            for field in ("entry", "preview", "fallback"):
                self.assertIn(manifest[field], receipt)
                self.assertTrue((work / manifest[field]).read_bytes())
            page = (work / manifest["preview"]).read_text("utf-8")
            fallback = (work / manifest["fallback"]).read_text("utf-8")
            self.assertIn(manifest["entry"], page)
            self.assertIn(manifest["fallback"], page)
            self.assertNotRegex(page, r'(?:href|src)="(?:https?:|//)')
            self.assertNotRegex(fallback, r"<script|<button")
            self.assertIn("取消", fallback)
            self.assertIn("重试", fallback)
