"""Read the published review paths as a user would for the Quire brief."""
import re
import unittest

from _task_fixtures import ROOT


class VisualHierarchy(unittest.TestCase):
    def test_review_and_polish_lead_to_the_same_decisions(self):
        """Brief: judge the two pages with and without colour, before any edit."""
        refs = ROOT / "references"
        for guide in ("anti-slop", "restyle"):
            text = (refs / f"{guide}.md").read_text(encoding="utf-8")
            self.assertIn("(information-hierarchy.md#identity-and-state)", text, guide)
        section = (refs / "information-hierarchy.md").read_text(encoding="utf-8").split(
            "## Identity and state\n", 1)[1].split("\n## ", 1)[0]
        pairs = re.findall(r"^\| (\d+) [^|]+\| ([^|]+)\| ([^|]+)\|$", section, re.M)
        self.assertEqual([int(row[0]) for row in pairs], list(range(13, 26)))
        for number, keep, repair in pairs:
            self.assertTrue(keep.strip() and repair.strip(), number)
