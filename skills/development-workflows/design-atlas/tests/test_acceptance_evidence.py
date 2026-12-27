"""Offline traceability from Spec #191 cases to the shipped guide and replay."""

import hashlib
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
REFERENCES = ROOT / "references"


class CaseCoverageTests(unittest.TestCase):
    def test_cases_have_one_owner_and_a_reachable_retest(self):
        # The eight primary lists in #191. #194 checks layers on two existing cases.
        owners = {
            193: [10],
            195: [2, 9, 25, 26, 32],
            196: [1, 16, 20],
            197: [12, 17, 22, 24, 30, 31],
            198: [5, 11, 14, 15, 19, 27, 35],
            199: [7, 28, 29, 33],
            200: [8, 23, 36],
            201: [3, 4, 6, 13, 18, 21, 34],
        }
        matrix = (REPORTS / "205-cases.md").read_text(encoding="utf-8")
        observed = []
        for line in matrix.splitlines():
            if not line.startswith("| ["):
                continue
            with self.subTest(row=line):
                case, owner, guide, exception, replay = map(str.strip, line.strip("|").split("|"))
                source = re.fullmatch(r"\[(\d{3})\]\((https://vibedesign\.tips/zh/\1-[a-z0-9-]+/)\)", case)
                self.assertIsNotNone(source)
                number = int(source[1])
                receipt = re.fullmatch(r"\[#(\d+)\]\(\1\.md\)", owner)
                self.assertIsNotNone(receipt)
                ticket = int(receipt[1])
                self.assertIn(source[2], (REPORTS / f"{ticket}.md").read_text(encoding="utf-8"))
                observed.append((ticket, number))
                self.assertTrue(guide and exception)
                action, result = replay.split("→")
                self.assertTrue(action.strip() and result.strip())
        self.assertCountEqual(observed, [(t, n) for t, cases in owners.items() for n in cases])

    def test_guides_belong_to_their_category_and_cross_checks_have_sources(self):
        matrix = (REPORTS / "205-cases.md").read_text(encoding="utf-8")
        index = (REFERENCES / "problem-index.md").read_text(encoding="utf-8")
        sections = {}
        for section in re.split(r"(?m)^## ", index)[1:]:
            title, body = section.split("\n", 1)
            sections[title.lower().replace(" ", "-")] = body
        seen = []
        for section in re.split(r"(?m)^## ", matrix)[1:]:
            heading, body = section.split("\n", 1)
            family = re.search(r"problem-index\.md#([a-z-]+)\)", heading)[1]
            seen.append(family)
            guides = re.findall(r"\(\.\./references/([a-z-]+\.md#[a-z0-9-]+)\)", body)
            self.assertEqual(len(guides), body.count("| [#"))
            for guide in guides:
                self.assertIn(f"({guide})", sections[family])
                page, anchor = guide.split("#")
                text = (REFERENCES / page).read_text(encoding="utf-8")
                headings = re.findall(r"^#+ (.+)$", text, re.M)
                self.assertIn(anchor, [h.lower().replace(" ", "-") for h in headings])
        self.assertCountEqual(seen, sections.keys())
        self.assertIn("[#194](194.md)", matrix)
        cross = (REPORTS / "194.md").read_text(encoding="utf-8")
        self.assertCountEqual(re.findall(r"vibedesign\.tips/zh/(\d{3})-", cross), ["010", "034"])


class WindowsReplayTests(unittest.TestCase):
    def test_published_lock_digest_and_sources_can_be_replayed_offline(self):
        fixture = ROOT / "tests/fixtures/windows-workbench"
        report = (REPORTS / "205-windows.md").read_text(encoding="utf-8")
        for path in ("Cargo.toml", "rust-toolchain.toml", "src/main.rs", "hidden_probe.py"):
            self.assertTrue((fixture / path).is_file(), path)
        lock = (fixture / "Cargo.lock").read_text(encoding="utf-8").encode()
        self.assertIn(hashlib.sha256(lock).hexdigest(), report)
