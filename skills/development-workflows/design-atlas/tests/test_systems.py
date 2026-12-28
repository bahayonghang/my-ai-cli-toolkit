"""Offline design system references, exercised through the installed CLI."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1]
CARBON = "system:ibm-carbon"
GARDEN = "system:zendesk-garden"
OFFLINE = """
import os, runpy, sys
def deny_network(event, args):
    if event.startswith("socket.") or event in {"os.system", "subprocess.Popen"}:
        os._exit(90)
sys.addaudithook(deny_network)
sys.argv.pop(0)
runpy.run_path(sys.argv[0], run_name="__main__")
"""


class SystemsTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.skill = SKILL
        self.flags = []

    def cli(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, *self.flags, str(self.skill / "scripts/design_catalog.py"), *args],
            cwd=self.project, capture_output=True, encoding="utf-8",
            stdin=subprocess.DEVNULL, timeout=15,
        )
        self.assertEqual(result.returncode, code, (args, result.stderr))
        if code:
            self.assertEqual(result.stdout, "")
            self.assertTrue(result.stderr.strip())
            self.assertNotIn("Traceback", result.stderr)
            return result.stderr
        return result.stdout

    def records(self, *args):
        return json.loads(self.cli("systems", *args, "--format", "json"))

    def install_sample(self):
        self.skill = self.project / ".agents/skills/design-atlas"
        shutil.copytree(SKILL / "scripts", self.skill / "scripts",
                        ignore=shutil.ignore_patterns("__pycache__"))
        (self.skill / "assets/catalog").mkdir(parents=True)
        shutil.copyfile(SKILL / "assets/catalog/index.json", self.skill / "assets/catalog/index.json")
        groups = self.skill / "assets/systems"
        groups.mkdir()
        shutil.copyfile(SKILL / "assets/systems/207.json", groups / "207.json")
        return groups

    def test_cross_group_aliases_need_qualification_but_ids_always_win(self):
        groups = self.install_sample()
        sample = self.records("show", "Garden")[0]
        sample.update(id="system:sample", owner="Example", name="Sample", official="Sample System",
                      aliases=["Garden", "花园设计系统", CARBON, "Zendesk Garden",
                               "Zendesk · Garden", "Zendesk/Garden", "Zendesk:Garden"], access="partial",
                      limits="只有公开索引，未核实字号。")
        (groups / "999.json").write_text(json.dumps([sample]), encoding="utf-8")
        rows = self.records("search", "garden")
        self.assertEqual([row["id"] for row in rows], ["system:sample", GARDEN])
        self.assertEqual(self.records("show", "Example/Garden"), [sample])
        self.assertEqual(self.records("show", CARBON)[0]["owner"], "IBM")
        for form in ("Zendesk Garden", "Zendesk · Garden", "Zendesk/Garden", "Zendesk:Garden"):
            with self.subTest(form=form):
                self.assertEqual(self.records("show", form)[0]["id"], GARDEN)
        self.assertEqual(self.records("show", "Zendesk · 花园设计系统")[0]["id"], GARDEN)
        for args in (("show", "Garden"), ("compare", "Garden", "IBM")):
            message = self.cli("systems", *args, "--format", "json", code=2)
            self.assertIn("system:sample", message)
            self.assertIn(GARDEN, message)
        comparison = self.cli("systems", "compare", "Example", "IBM")
        self.assertIn("partial", comparison)
        self.assertIn(sample["limits"], comparison)
        self.assertIn(sample["sources"][0]["fact"], comparison)

    def test_list_contains_the_two_official_references_and_only_their_catalog_links(self):
        items = self.records("list")
        rows = {item["id"]: item for item in items}
        self.assertEqual([item["id"] for item in items], sorted(rows))
        for key, owner, title, category, url, link in [
            (CARBON, "IBM", "Carbon", "大型产品",
             "https://www.carbondesignsystem.com/building-blocks/data-visualization/overview", "brand:ibm"),
            (GARDEN, "Zendesk", "Garden", "产品体验", "https://garden.zendesk.com/patterns", None),
        ]:
            with self.subTest(title=title):
                row = rows[key]
                self.assertEqual((row["owner"], row["name"], row["category"]), (owner, title, category))
                self.assertEqual(row["sources"][0]["url"], url)
                self.assertEqual(row["catalog"], link)
                self.assertEqual(row["access"], "public")
                self.assertTrue(row["maintenance"])
                self.assertRegex(row["checked"], r"^\d{4}-\d\d-\d\d$")

    def test_known_names_and_qualified_aliases_resolve_without_catalog_substrings(self):
        for key, terms in [
            (CARBON, ("Carbon", "IBM", " Carbon  DESIGN system ", "碳设计系统", "IBM · Carbon")),
            (GARDEN, ("Garden", "Zendesk", "Zendesk Garden", "Garden Design System",
                      "花园设计系统", "Zendesk/花园设计系统", "Zendesk:Garden", "Zendesk·Garden")),
        ]:
            for term in terms:
                with self.subTest(name=term):
                    self.assertEqual([row["id"] for row in self.records("show", term)], [key])
            self.assertEqual([row["id"] for row in self.records("search", terms[0])], [key])
        for term in ("gardeners", "Garde", "theme:garden", "Nintendo", "碳", "brand:ibm"):
            self.cli("systems", "search", term, code=1)

    def test_scenarios_match_tasks_in_both_languages_without_loose_name_hits(self):
        for prompt, expected in [
            ("现有客服后台要做保存失败恢复和报表，各参考哪套规范？", {CARBON, GARDEN}),
            ("monthly reports", {CARBON}),
            ("failed save in a support form", {GARDEN}),
        ]:
            with self.subTest(prompt=prompt):
                rows = self.records("search", "--scenario", prompt)
                self.assertTrue(expected.issubset({row["id"] for row in rows}))
        for term in ("uncharted", "misreporting", "databases"):
            self.cli("systems", "search", "--scenario", term, code=1)

    def test_comparison_keeps_order_evidence_limits_and_retest_in_both_formats(self):
        arguments = ("compare", "Zendesk Garden", "Carbon")
        rows = self.records(*arguments)
        self.assertEqual([row["id"] for row in rows], [GARDEN, CARBON])
        text = self.cli("systems", *arguments)
        self.assertLess(text.index(GARDEN), text.index(CARBON))
        self.assertNotIn("theme:garden", text)
        self.assertNotIn("Nintendo", text)
        for row, reason, retest in zip(rows, ["保存失败", "报表"], ["草稿", "图例"]):
            self.assertIn(reason, row["use"])
            self.assertIn(retest, row["retest"])
            self.assertIn("DESIGN.md", row["keep"])
            for field in ("id", "name", "owner", "official", "category", "checked", "access",
                          "maintenance", "limits", "use", "avoid", "borrow", "keep",
                          "counterexample", "retest", "catalog"):
                self.assertIn(row[field] or "null", text)
            for source in row["sources"]:
                self.assertIn(source["url"], text)
                self.assertIn(source["fact"], text)
        self.assertEqual(self.records(*arguments), rows)

    def test_invalid_or_unresolved_comparisons_never_emit_half_an_answer(self):
        for args, code in [
            (("compare", "IBM", "Carbon"), 2),
            (("compare", "IBM", "unknown"), 1),
            (("compare", "unknown", "Garden"), 1),
            (("compare", "", "IBM"), 2),
            (("compare", "Garden"), 2),
            (("show", "unknown"), 1),
            (("show", " "), 2),
            (("search", "--scenario", ""), 2),
            (("search", "--scenario", "", "--scenario", "报表"), 2),
            (("search", "--scenario", "报表", "--scenario", "保存失败"), 2),
            (("search", "garden", "--scenario", "报表"), 2),
            (("search", "--scen", "报表"), 2),
            (("list", "--format", "csv"), 2),
            (("apply", CARBON), 2),
        ]:
            with self.subTest(args=args):
                self.cli("systems", *args, code=code)

    def test_one_invalid_record_blocks_partial_output_even_for_a_good_id(self):
        groups = self.install_sample()
        sample = self.records("show", "Garden")[0]
        sample.update(id="system:sample", owner="Example")
        for change, field in [
            ({"id": GARDEN}, "id"),
            ({"id": "theme:garden"}, "id"),
            ({"owner": " zenDESK "}, "Garden"),
            ({"catalog": "brand:missing"}, "catalog"),
            ({"category": "all"}, "category"),
            ({"maintenance": " "}, "maintenance"),
            ({"checked": "2026-02-30"}, "checked"),
            ({"access": "archived"}, "access"),
            ({"aliases": [""]}, "aliases"),
            ({"tasks": []}, "tasks"),
            ({"limits": None}, "limits"),
            ({"sources": []}, "sources"),
            ({"sources": [{"fact": "Unlinked"}]}, "url"),
            ({"sources": [{"url": "https://example.org"}]}, "fact"),
            *[({"sources": [{"url": url, "fact": "test"}]}, "url") for url in
              ("javascript:alert(1)", "https:///empty", "https://name@example.org",
               "https://bad domain.example", "https://example.org:99999/", "https://example.org/%zz",
               "https://example.org/<invalid>", "https://example.org/?q={id}",
               "https://example.org/#a|b", 'https://example.org/a"b')],
        ]:
            with self.subTest(change=change):
                (groups / "999.json").write_text(json.dumps([{**sample, **change}]), encoding="utf-8")
                message = self.cli("systems", "show", CARBON, "--format", "json", code=2)
                self.assertIn("999.json", message)
                self.assertIn(field, message)
        self.assertEqual(len(json.loads(self.cli("list", "--format", "json"))), 206)

    def test_bad_catalog_index_rejects_the_entire_query_with_a_diagnostic(self):
        self.install_sample()
        index = self.skill / "assets/catalog/index.json"
        index.rename(index.with_suffix(".bak"))
        for data in (None, b"{", b"[]", b"{}", b'{"entries":{}}', b'{"entries":[]}',
                     b'{"entries":[null]}', b'{"entries":[{}]}',
                     b'{"entries":[{"id":"brand:ibm"},{"id":[]}]}',
                     b'{"entries":[{"id":"brand:ibm"},{"id":""}]}',
                     b'{"entries":[{"id":"brand:ibm"},{"id":"not-an-id"}]}',
                     b'{"entries":[{"id":"brand:ibm"},{"id":"brand:ibm"}]}'):
            with self.subTest(index=data):
                if data is not None:
                    index.write_bytes(data)
                self.assertIn("index.json", self.cli("systems", "list", code=2))

    def test_two_owners_cannot_generate_the_same_qualified_name(self):
        groups = self.install_sample()
        sample = self.records("show", "Garden")[0]
        # Both records generate "Zendesk Garden Demo" from different pairs.
        row = dict(sample, id="system:other", owner="Zendesk Garden", aliases=["Demo"])
        sample["aliases"].append("Garden Demo")
        (groups / "207.json").write_text(json.dumps([sample, row]), encoding="utf-8")
        self.assertIn("ambiguous qualified", self.cli("systems", "list", code=2))

    def test_systems_help_has_runnable_examples(self):
        help_text = self.cli("systems", "--help")
        for example in ("systems list", "systems search Garden", "systems search --scenario",
                        "systems show", "systems compare Garden Carbon", "--format json"):
            self.assertIn(example, help_text)

    def test_offline_queries_and_rejected_apply_preserve_empty_and_installed_projects(self):
        self.flags = ["-c", OFFLINE]

        def snapshot():
            return {p.relative_to(self.project): p.read_bytes() if p.is_file() else None
                    for p in self.project.rglob("*")}

        for installed in (False, True):
            if installed:
                self.install_sample()
                (self.project / "DESIGN.md").write_bytes(b"# Existing project\r\nLeave it alone.\r\n")
            before = snapshot()
            for args in (("list",), ("search", "Garden"), ("show", CARBON),
                         ("search", "--scenario", "保存失败"), ("compare", "Garden", "IBM")):
                self.records(*args)
                self.assertEqual(snapshot(), before)
            self.cli("systems", "show", "theme:garden", code=1)
            for key in (CARBON, GARDEN):
                self.cli("apply", key, "--force", code=2)
                self.assertEqual(snapshot(), before)
