"""Check the public offline demos and the inputs shipped to an eval runner."""
import json
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
STUDIO = ROOT / "assets/reference/field-studio"


class Resources(HTMLParser):
    def __init__(self):
        super().__init__()
        self.files = set()

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("src", "href"):
                self.files.add(value)


class StudioTests(unittest.TestCase):
    def test_demos_linked_from_problem_index_bundle_local_assets(self):
        index = (ROOT / "references/problem-index.md").read_text(encoding="utf-8")
        for entry in ("workbench.html", "conversation.html"):
            with self.subTest(page=entry):
                page = STUDIO / entry
                self.assertIn(f"](../{page.relative_to(ROOT).as_posix()})", index)
                resources = Resources()
                resources.feed(page.read_text(encoding="utf-8"))
                for url in resources.files:
                    parsed = urlsplit(url)
                    self.assertFalse(parsed.scheme or parsed.netloc)
                    dependency = (STUDIO / parsed.path).resolve()
                    self.assertTrue(dependency.is_relative_to(STUDIO) and dependency.is_file(), url)

    def test_read_only_replays_supply_both_linked_pages_without_grading_notes(self):
        cases = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        inputs = {case["expected_output"].split()[0]: case["files"] for case in cases}
        bundle = [p.relative_to(ROOT).as_posix() for p in STUDIO.iterdir() if p.is_file()]
        for case in ("workbench", "conversation"):
            with self.subTest(case=case):
                self.assertCountEqual(inputs[f"[#204:{case}]"], bundle)
