"""Task cards, licence limits and links of references/motion-patterns.md."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REFERENCES = ROOT / "references"
GUIDE = (REFERENCES / "motion-patterns.md").read_text(encoding="utf-8")
LIBRARIES = (REFERENCES / "motion-libraries.md").read_text(encoding="utf-8")
RECORD = (ROOT / "reports/motion-patterns.md").read_text(encoding="utf-8")
PAGE = (ROOT / "tests/fixtures/motion-patterns/index.html").read_text(encoding="utf-8")
CARDS = ("Continuous value", "Segments and switches", "Confirm in place",
         "Press and hold", "Compare and inspect", "Status container")
FIELDS = ("Use when.", "State and value.", "Input and cancel.", "Smallest motion.",
          "Fallback.", "Counterexample.", "Retest.")
PIN = "9c8e931787a60596e11a808d68cb1f3bc689f6de"
FREE_ITEMS = """
apple-glass-calendar-lens apple-glass-flight-island apple-glass-heart-odometer
apple-glass-imessage-react apple-glass-iso-explode apple-glass-kanban-migrate
apple-glass-liquid-stepper apple-glass-photo-deck apple-glass-photo-split-prism
apple-glass-voice-note motion-damped-dial motion-dual-droplet motion-dynamic-island
motion-fluid-toggle motion-gyro-resonator motion-harmonic-wave motion-liquid-dock
motion-liquid-magnifier motion-liquid-pill motion-segmented-capsule motion-specular-command
motion-vernier-scrubber web-atelier-k
""".split()


def section(text, heading):
    return text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]


def anchors(path):
    headings = re.findall(r"^#+ (.+)$", path.read_text(encoding="utf-8"), re.M)
    return {re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-") for heading in headings}


class MotionPatternTests(unittest.TestCase):
    def test_every_card_answers_the_same_questions_once(self):
        for card in CARDS:
            with self.subTest(card=card):
                labels = re.findall(r"^- \*\*([^*]+)\*\* \S", section(GUIDE, card), re.M)
                self.assertCountEqual(labels, FIELDS)

    def test_every_free_item_has_one_owner(self):
        self.assertEqual(len(FREE_ITEMS), 23)
        rows = [line for line in section(RECORD, "23 项归类").splitlines() if line.startswith("|")]
        found = re.findall(r"`((?:motion|apple-glass|web)-[a-z0-9-]+)`", "\n".join(rows))
        self.assertCountEqual(found, FREE_ITEMS)
        for card in CARDS:
            self.assertEqual(sum(f"({card})" in row for row in rows), 1, card)

    def test_paid_content_is_never_offered(self):
        for text in (GUIDE, LIBRARIES):
            self.assertIn(f"https://github.com/VaneAi888/dinggao-ui/tree/{PIN}", text)
        paid = [line for line in GUIDE.splitlines() if line.startswith("| 544 Pro")]
        self.assertEqual(len(paid), 1)
        self.assertIn("Never fetch", paid[0])
        rows = re.findall(r"^\| \*\*Tier (\d)[^|]*\| \*\*(Dinggao \w+)\*\*", LIBRARIES, re.M)
        self.assertEqual(rows, [("1", "Dinggao UI"), ("3", "Dinggao Pro")])

    def test_sample_curves_do_not_overshoot(self):
        for text in (GUIDE, PAGE):
            curves = re.findall(r"cubic-bezier\(([^)]+)\)", text)
            self.assertTrue(curves)
            for curve in curves:
                points = [float(value) for value in curve.split(",")]
                self.assertTrue(all(0 <= value <= 1 for value in points), curve)

    def test_the_sample_page_is_self_contained_and_original(self):
        self.assertNotRegex(PAGE, r"""(?:src|href)\s*=|url\(|@import|\bfetch\(|https?://""")
        self.assertNotRegex(PAGE, r"(?i)dinggao|dg-|requestAnimationFrame")
        self.assertIn("prefers-reduced-motion: reduce", PAGE)

    def test_four_symptoms_reach_their_cards(self):
        index = section((REFERENCES / "problem-index.md").read_text(encoding="utf-8"), "Motion")
        reached = re.findall(r"\]\(motion-patterns\.md#([\w-]+)\)", index)
        self.assertCountEqual(reached, [card.lower().replace(" ", "-") for card in CARDS[:4]])

    def test_local_links_and_anchors_resolve(self):
        for path in (REFERENCES / "motion-patterns.md", ROOT / "reports/motion-patterns.md"):
            for url in re.findall(r"\]\(([^)\s]+)\)", path.read_text(encoding="utf-8")):
                if "://" in url:
                    continue
                with self.subTest(source=path.name, url=url):
                    target, _, anchor = url.partition("#")
                    doc = (path.parent / target).resolve() if target else path
                    self.assertTrue(doc.is_relative_to(ROOT) and doc.is_file())
                    if anchor:
                        self.assertIn(anchor, anchors(doc))


if __name__ == "__main__":
    unittest.main()
