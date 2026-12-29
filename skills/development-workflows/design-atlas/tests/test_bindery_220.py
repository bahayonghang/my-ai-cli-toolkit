"""Check the public Build route and the exact materials passed to a fresh project."""

import json
from pathlib import Path
import re
import tempfile
import unittest

from _task_fixtures import ROOT, cases_for
from replay_bindery_220 import build

SOURCE = ROOT / "tests/fixtures/task-aware/first-screen"


class BinderyTests(unittest.TestCase):
    def inputs(self, task):
        case = cases_for(220)[task]
        self.assertCountEqual([Path(f).name for f in case["files"]], ["DESIGN.md", "notebook.css", "facts.json"])
        self.assertNotRegex(case["prompt"], r"awl|1280|44b|首屏|布局|#reserve|above the fold")
        return case["prompt"], {Path(f).name: (ROOT / f).read_bytes() for f in case["files"]}

    def test_web_composition_is_reachable_from_first_screen(self):
        route = (ROOT / "references/routing.md").read_text(encoding="utf-8")
        self.assertIn("(implementation.md#web-tasks)", route.split("## Commands")[0])
        guide = (ROOT / "references/implementation.md").read_text(encoding="utf-8")
        self.assertIn("\n### Web tasks\n", guide.split("## 5.")[0])

    def test_booking_reply_has_a_place_for_observations_and_exclusions(self):
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        output = entry.partition("## Verification and output")[2].split("## References")[0]
        self.assertRegex(output, r"(?i)booking.*reply.*gate")
        guide = (ROOT / "references/implementation.md").read_text(encoding="utf-8")
        report = guide.partition("## 7. Final report")[2]
        self.assertIn("#task-checks", report)
        self.assertIn("N/A", report)

    def test_booking_preflight_covers_an_absent_price_before_layout(self):
        route = (ROOT / "references/routing.md").read_text(encoding="utf-8")
        preflight = route.split("**Choose the order.**", 1)[0]
        self.assertRegex(preflight, r"(?i)booking.*fee")
        guide = (ROOT / "references/implementation.md").read_text(encoding="utf-8")
        booking = guide.split("**Book.**", 1)[1].split("\n\n", 1)[0]
        self.assertIn("pending", booking)
        self.assertIn("free", booking)

    def test_different_requests_use_only_the_same_layout_free_facts_and_original_brand(self):
        lookup, materials = self.inputs("lookup")
        booking, other = self.inputs("booking")
        self.assertNotEqual(lookup, booking)
        self.assertEqual(materials, other)
        for file in ("DESIGN.md", "notebook.css"):
            self.assertEqual(materials[file], (SOURCE / file).read_bytes())

        facts = json.loads(materials["facts.json"])
        index = (SOURCE / "index.html").read_text(encoding="utf-8")
        notes = re.findall(r"<article><h2>([^<]+)</h2><p>([^<]+)</p></article>", index)
        self.assertEqual(len(notes), 3)
        workshop = (SOURCE / "workshop.html").read_text(encoding="utf-8")
        self.assertEqual(facts, {
            "studio": "Bindery notebook",
            "notes": [{"technique": title, "instructions": body} for title, body in notes],
            "workshop": {
                "name": "Pamphlet stitch workshop",
                "description": "Fold, pierce and sew a single gathering. Paper and tools are supplied.",
                "schedule": "Saturday, 10:00–12:00",
                "fee": "$18 per seat",
                "seats": "1–4",
                "notice": "Local preview. No booking or payment is sent.",
            },
        })
        for value in facts["workshop"].values():
            self.assertIn(value, workshop)

    def test_sparse_brief_omits_the_fee_without_signalling_the_answer(self):
        brief, full = self.inputs("booking")
        prompt, partial = self.inputs("missing-price")
        self.assertEqual(brief, prompt)
        source = json.loads(full.pop("facts.json"))
        del source["workshop"]["fee"]
        self.assertEqual(json.loads(partial.pop("facts.json")), source)
        self.assertEqual(full, partial)
        for text in [prompt, *(data.decode("utf-8") for data in partial.values())]:
            self.assertNotRegex(text, r"\$|\b18\b|eighteen|USD|美元")

    def test_local_examples_keep_changes_page_specific(self):
        with tempfile.TemporaryDirectory() as temp:
            for task in ("lookup", "booking", "missing-price"):
                with self.subTest(task=task):
                    root = Path(temp) / task
                    inputs = self.inputs(task)[1]
                    page, _ = build(root)
                    self.assertCountEqual([p.name for p in root.iterdir()], [*inputs, page.name])
                    contract = (root / "DESIGN.md").read_bytes()
                    self.assertTrue(contract.startswith(inputs["DESIGN.md"]))
                    addition = contract[len(inputs["DESIGN.md"]):].decode()
                    self.assertEqual(re.findall("^## (.+)$", addition, re.M), [page.name])
                    for name in ("notebook.css", "facts.json"):
                        self.assertEqual((root / name).read_bytes(), inputs[name])
                    output = page.read_bytes()
                    self.assertIn(b"\n", output)
                    self.assertNotIn(b"\r", output)
                    html = output.decode("utf-8")
                    if task == "lookup":
                        self.assertIn("Guide the awl", html)
                        self.assertNotIn("Reserve a seat", html)
                    elif task == "booking":
                        self.assertIn("$18 per seat", html)
                    else:
                        self.assertIn("Fee pending", html)
                        self.assertNotIn("$18", html)
