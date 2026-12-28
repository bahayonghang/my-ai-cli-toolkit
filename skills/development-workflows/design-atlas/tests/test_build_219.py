"""Build entry and offline selection replays for a single parts list (#219)."""

import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from test_systems import OFFLINE


ROOT = Path(__file__).resolve().parents[1]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


class BuildTests(unittest.TestCase):
    def project(self, scenario):
        cases = json.loads(read("evals/evals.json"))["evals"]
        matches = [c for c in cases if c["expected_output"].startswith(f"[#219:{scenario}] ")]
        self.assertEqual(len(matches), 1, scenario)
        case = matches[0]
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name) / "shop"
        root.mkdir()
        for item in case["files"]:
            shutil.copyfile(ROOT / item, root / Path(item).name)
        return root, case["prompt"]

    @staticmethod
    def snapshot(root):
        return {p.relative_to(root).as_posix(): p.read_bytes() if p.is_file() else None
                for p in root.rglob("*")}

    def catalog(self, root, *args):
        before = self.snapshot(root)
        output = subprocess.check_output(
            [sys.executable, "-I", "-X", "utf8", "-B", "-c", OFFLINE,
             str(ROOT / "scripts/design_catalog.py"), *args],
            cwd=root, stdin=subprocess.DEVNULL, encoding="utf-8", timeout=15,
        )
        if args[0] == "apply":
            self.assertNotIn("DESIGN.md", before)
            before["DESIGN.md"] = (root / "DESIGN.md").read_bytes()
            self.assertIn(f"entry={args[1]}", before["DESIGN.md"].decode("utf-8"))
        self.assertEqual(self.snapshot(root), before, args)
        return output

    def test_first_screen_is_reachable_before_selection_and_at_composition(self):
        build = read("SKILL.md").partition("### Build and contract\n")[2].partition("\n### ")[0]
        before_selection = build.partition("Without a contract")[0]
        self.assertIn("(references/routing.md#first-screen)", before_selection)
        composition = read("references/implementation.md").partition("## 4. Compose pages\n")[2]
        self.assertIn("(routing.md#first-screen)", composition.partition("\n## ")[0])
        self.assertIn("\n## First screen\n", read("references/routing.md"))

    def test_new_page_requires_a_visible_decision_and_a_contract_before_ui_code(self):
        entry = read("SKILL.md").split("### Build and contract")[1].split("### Restyle")[0]
        first = read("references/routing.md").split("## First screen")[1].split("## Commands")[0]
        compose = read("references/implementation.md").split("## 4. Compose pages")[1].split("## 5.")[0]
        self.assertIn("before the first UI edit", entry)
        self.assertIn("tell the user", entry)
        self.assertIn("another order", entry)
        self.assertIn("working contract", entry)
        self.assertIn("already covers", first)
        self.assertIn("existing clause", compose)
        self.assertIn("single component", entry)
        self.assertIn("Advice only", entry)

    def test_selection_distinguishes_preview_from_an_installed_contract(self):
        build = read("SKILL.md").partition("### Build and contract")[2].partition("### Restyle")[0]
        rules = read("references/routing.md").partition("## Decision rules")[2].partition("## Picks")[0]
        self.assertIn("without ranking", build)
        self.assertIn("read back", build)
        self.assertIn("on disk", rules)
        self.assertIn("in-memory", rules)
        self.assertIn("stop before coding", rules)

    def test_same_stock_list_supports_an_existing_contract_named_style_and_weak_pick(self):
        existing, prompt = self.project("contract")
        named, request = self.project("named")
        auto, original = self.project("auto")
        self.assertEqual(prompt, original)
        self.assertEqual(request, prompt + "用 style:basic。")
        shared = self.snapshot(auto)
        self.assertEqual(set(shared), {"parts.csv", "bench.html"})
        self.assertEqual(self.snapshot(named), shared)
        self.assertEqual(self.snapshot(existing), {**shared, "DESIGN.md": (existing / "DESIGN.md").read_bytes()})
        self.catalog(existing, "validate", "--root", ".")

        self.assertIn("name: Basic", self.catalog(named, "show", "style:basic"))
        self.catalog(named, "apply", "style:basic", "--root", ".")
        self.catalog(named, "validate", "--root", ".")

        self.catalog(auto, "signals", "--root", ".")
        result = json.loads(self.catalog(auto, "route", "--root", ".", "--prompt", prompt, "--format", "json"))
        self.assertEqual(result["confidence"], "low")
        picks = [p["id"] for p in result["picks"]]
        self.assertEqual(picks, ["theme:formwork", "theme:specimen", "style:editorial"])
        self.catalog(auto, "apply", picks[0], "--root", ".")
        self.catalog(auto, "validate", "--root", ".")

    def test_read_only_options_protect_existing_files_directories_and_backups(self):
        for scenario, entries in (("advice", ()), ("compare", ("style:basic", "style:modern")),
                                  ("conflict", ("scene:bi", "style:basic"))):
            with self.subTest(scenario=scenario):
                root, _ = self.project(scenario)
                (root / "archive").mkdir()
                (root / "DESIGN.md.bak-20260101-010101").write_bytes(b"original backup\n")
                if entries:
                    for entry in entries:
                        self.assertTrue(self.catalog(root, "show", entry).strip())
                else:
                    self.catalog(root, "validate", "--root", ".")

    def test_bi_scene_is_available_without_a_style(self):
        root, _ = self.project("bi")
        self.assertIn("工作台", self.catalog(root, "show", "scene:bi"))
        self.catalog(root, "apply", "scene:bi", "--root", ".")
        self.catalog(root, "validate", "--root", ".")

    def test_both_measurements_matter_and_the_missing_row_stays_unknown(self):
        def matches(root):
            with (root / "parts.csv").open(encoding="utf-8", newline="") as stream:
                rows = list(csv.DictReader(stream))
            return [(row["夹口宽度_mm"], row["孔距_mm"], row["垫片货号"]) for row in rows]

        full, _ = self.project("contract")
        sparse, _ = self.project("missing")
        self.assertEqual(matches(full), [("60", "36", "Q60-A"), ("60", "42", "Q60-B"),
                                         ("80", "42", "Q80-B")])
        self.assertEqual(matches(sparse), [("60", "36", "Q60-A"), ("60", "", "Q60-B"),
                                           ("80", "42", "Q80-B")])
        self.catalog(sparse, "validate", "--root", ".")

    def test_local_component_uses_the_same_host_without_a_completed_finder(self):
        component, _ = self.project("component")
        shop, _ = self.project("contract")
        self.assertEqual(self.snapshot(component), self.snapshot(shop))
