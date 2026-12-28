"""Follow the Problem, Audit, Build and Restyle guides to the shared comparisons."""

import re
import unittest

from _task_fixtures import ROOT


class LayoutGuides(unittest.TestCase):
    def test_reach_comparisons_and_evidence_from_the_workflows(self):
        guides = ROOT / "references"
        readings = {
            "spacing-gestalt.md#compare-like-roles": [
                "problem-index.md", "anti-slop.md", "implementation.md", "restyle.md",
            ],
            "implementation.md#rendered-evidence": [
                "anti-slop.md", "review-prompt.md", "restyle.md",
            ],
        }
        for target, origins in readings.items():
            for origin in origins:
                with self.subTest(origin=origin, target=target):
                    text = (guides / origin).read_text(encoding="utf-8")
                    self.assertIn(target, re.findall(r"\]\(([^)]+)\)", text))
            name, anchor = target.split("#")
            text = (guides / name).read_text(encoding="utf-8")
            parts = re.split(r"^###? " + anchor.replace("-", " ") + r"\s*$", text, flags=re.I | re.M)
            self.assertEqual(len(parts), 2, target)
            section = re.split(r"^###? ", parts[1], maxsplit=1, flags=re.M)[0]
            keys = re.findall(r"^\| ([^ |][^|]*?) \|", section, flags=re.M)[2:]
            if anchor == "compare-like-roles":
                self.assertEqual(keys, [str(n) for n in range(1, 13)])
            else:
                self.assertEqual(keys, ["Corners", "Spacing", "Alignment", "Emphasis", "Decoration",
                                        "Density", "Colour", "Responsive layout", "Product identity"])
