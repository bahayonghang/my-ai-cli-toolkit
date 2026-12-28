"""Public offline entry for the chaptered 3D page, also usable without scripts."""
from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CLI = Path(__file__).resolve().parents[1] / "scripts/design_catalog.py"
KIND = "build-threejs-scroll-worlds"


class ReadingOrder(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links, self.chapters, self.details, self.headings = [], [], [], []
        self.chapter = None
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag in ("section", "footer"):
            self.chapter = dict(attrs)["id"]
            self.chapters.append(self.chapter)
        elif tag == "a":
            self.links.append((self.chapter, dict(attrs)["href"]))
        elif tag == "summary":
            self.details.append(self.chapter)
        elif tag in ("h1", "h2"):
            self.headings.append(self.chapter)


class ScrollWorld(unittest.TestCase):
    def test_independent_web_story_starts_with_the_same_local_lamp(self):
        with tempfile.TemporaryDirectory() as cwd:
            def effects(*args):
                return subprocess.check_output(
                    [sys.executable, "-I", CLI, "effects", *args], cwd=cwd, encoding="utf-8"
                )

            row, = json.loads(effects("search", "滚动叙事", "--format", "json"))["items"]
            self.assertEqual(row["id"], KIND)
            self.assertTrue(row["starter_available"])
            self.assertFalse(list(Path(cwd).iterdir()))
            receipt = effects("scaffold", KIND, "--out", "chapters")
            self.assertIn("0.177.0", receipt)
            story = Path(cwd) / "chapters"
            effects("scaffold", "threejs-shaders", "--out", "source")
            for file in ("lamp.js", "beacon.js", "still.svg"):
                self.assertEqual((story / file).read_bytes(), (Path(cwd) / "source" / file).read_bytes())
            data = json.loads((story / "manifest.json").read_text("utf-8"))
            self.assertIn(row["source"], data["source"])
            self.assertIn("MIT", data["license"])
            self.assertIn("WebGL2", data["runtime"])
            self.assertTrue((story / data["entry"]).read_bytes())
            html = (story / data["preview"]).read_text("utf-8")
            self.assertIn(data["fallback"], html)
            self.assertNotIn("https:", html)
            story_order = ReadingOrder(html)
            stops = ["dusk", "tide", "wick", "dawn"]
            self.assertEqual(story_order.chapters, [*stops, "log"])
            self.assertEqual(story_order.headings, stops)
            self.assertEqual(story_order.details, stops)
            self.assertCountEqual(data["parameters"]["chapters"], stops)
            for chapter, next_id in zip(stops, [*stops[1:], "log"]):
                self.assertIn((None, "#" + chapter), story_order.links)
                self.assertIn((chapter, "#" + next_id), story_order.links)
            self.assertIn(("log", "#dusk"), story_order.links)
            self.assertIn(("log", data["fallback"]), story_order.links)
            self.assertEqual(set(path.name for path in story.iterdir()),
                             {"index.html", "watch.js", "watch.css", "lamp.js", "beacon.js",
                              "still.svg", "manifest.json", "README.md"})
