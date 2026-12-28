"""A diagnosis should reach a selectable, local example without model tooling."""
from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DEMO = ROOT / "assets/reference/inline-size/index.html"


class Sample(HTMLParser):
    def __init__(self):
        super().__init__()
        self.resources = []
        self.code = ""
        self.in_code = False

    def handle_starttag(self, tag, attrs):
        if tag == "code":
            self.in_code = True
        self.resources.extend(value for key, value in attrs if key in {"src", "href"})

    def handle_data(self, data):
        if self.in_code:
            self.code += data

    def handle_endtag(self, tag):
        if tag == "code":
            self.in_code = False


class InlineSize(unittest.TestCase):
    def test_follow_problem_to_offline_copy_sample(self):
        index = (ROOT / "references/problem-index.md").read_text(encoding="utf-8")
        self.assertIn("](typography-system.md#inline-code-size-and-baseline)", index)
        guide = (ROOT / "references/typography-system.md").read_text(encoding="utf-8")
        section = guide.split("### Inline code size and baseline\n")[1].split("\n### ")[0]
        self.assertIn(f"](../{DEMO.relative_to(ROOT).as_posix()})", section)
        sample = Sample()
        sample.feed(DEMO.read_text(encoding="utf-8"))
        self.assertEqual("x_Il1_O0_rn_m_gyp", sample.code)
        for url in sample.resources:
            parts = urlsplit(url)
            self.assertFalse(parts.scheme or parts.netloc, url)
            file = (DEMO.parent / parts.path).resolve()
            self.assertTrue(file.is_relative_to(DEMO.parent) and file.is_file(), url)
