"""Delivery contract (#88): one set of availability / evidence definitions across the backend
records, ``backends``, the README and the delivery record; routing coverage in the description,
evals and trigger cases; dependencies in the manifest and interface."""
from __future__ import annotations

import json
import re
import sys
import unittest

from support import SKILL, Harness

sys.path.insert(0, str(SKILL / "scripts"))
import backends  # noqa: E402
from regression_fixture import FIXTURE  # noqa: E402

RECORDS = backends.records()
HANDOFF = (SKILL / "reports" / "creation-handoff.md").read_text(encoding="utf-8")
README = (SKILL / "README.md").read_text(encoding="utf-8")
SKILL_TEXT = (SKILL / "SKILL.md").read_text(encoding="utf-8")
LIVE_FIELDS = ("date", "cli_version", "fixture", "model", "effort", "hit_target")
SUITE_RULES = (SKILL.parent / "AGENTS.md").read_text(encoding="utf-8")
# Each neighbour-boundary row of the suite AGENTS.md and the description phrase that excludes it.
NEIGHBOURS = {
    "Ticket and spec audits": "tickets-review",
    "Trellis planning artifacts": "trellis-plan-review",
    "Fresh-session implementation prompts": "implementation prompts",
    "PR creation, merge, release, PR comments": "creating a PR",
    "Commits": "commits",
    "PR descriptions, applying fixes": "PR descriptions",
    "Standards + Spec conformance review against the originating issue": "Standards + Spec",
}


def description():
    head = SKILL_TEXT.split("---", 2)[1]
    return re.search(r'^description: "(.*)"$', head, re.M).group(1)


class RecordDefinitionsTest(unittest.TestCase):
    def test_every_record_uses_the_shared_definitions(self):
        self.assertEqual(set(backends.AVAILABILITY), {"not-installed", "installed", "unsupported"})
        self.assertEqual(set(backends.EVIDENCE), {"live", "help-only", "none"})
        for record in RECORDS:
            name = record["name"]
            self.assertIn(record["structured_output"], backends.STRUCTURED_OUTPUT, name)
            evidence = record["evidence"]
            self.assertIn(evidence["level"], backends.EVIDENCE, name)
            if evidence["level"] == "live":
                for key in LIVE_FIELDS:
                    self.assertIn(key, evidence, f"{name}.{key}")
                self.assertEqual(evidence["fixture"], FIXTURE["id"], name)
                self.assertIsInstance(evidence["hit_target"], bool, name)
            else:
                self.assertTrue(evidence.get("reason"), f"{name} needs a not-measured reason")
            if evidence["level"] == "help-only":
                self.assertTrue(evidence.get("date"), f"{name}: help-only needs its date")
            if evidence["level"] != "live" and evidence.get("fixture"):
                self.assertEqual(evidence["fixture"], FIXTURE["id"], name)
                self.assertTrue(evidence.get("cli_version"), f"{name}: an attempted fixture run names its CLI")
            defaults = record["defaults"]
            self.assertTrue(defaults.get("retrieved"), name)
            self.assertTrue(defaults.get("sources"), name)
            for source in defaults["sources"]:
                self.assertTrue(source["url"].startswith("https://"), name)
                self.assertTrue(source["claim"], name)
            if not defaults.get("model") or not defaults.get("effort"):
                self.assertTrue(defaults.get("note"), f"{name} must say why a default is the CLI's")

    def test_definitions_cover_every_group_in_both_languages(self):
        for group, entries in backends.definitions().items():
            for key, text in entries.items():
                self.assertTrue(text["zh"] and text["en"], f"{group}.{key}")


class BackendsListingTest(Harness):
    def test_availability_values_come_from_the_shared_definitions(self):
        rows = json.loads(self.cli("backends", "--json", code=0).stdout)
        self.assertEqual([row["name"] for row in rows], [record["name"] for record in RECORDS])
        for row, record in zip(rows, RECORDS):
            self.assertIn(row["availability"], backends.AVAILABILITY)
            self.assertEqual(row["evidence"], record["evidence"])
            self.assertEqual(row["executable"], record["executable"])
            self.assertEqual(row["unsupported"], record.get("unsupported"))
        text = self.cli("backends", code=0).stdout
        for table in (backends.AVAILABILITY, backends.EVIDENCE):
            for key, value in table.items():
                self.assertIn(f"{key} = {value['zh']}", text)


class DeliveryRecordTest(unittest.TestCase):
    def section(self, title):
        match = re.search(rf"^## {re.escape(title)}.*?(?=^## )", HANDOFF, re.S | re.M)
        self.assertIsNotNone(match, title)
        return match.group(0)

    def test_three_parts_in_order(self):
        titles = ("## 一、历史基线：codex-review 0.1.0", "## 二、本版实测：共享回归夹具", "## 三、未能实测的后端及原因")
        positions = [HANDOFF.index(title) for title in titles]
        self.assertEqual(positions, sorted(positions))

    def test_definitions_are_the_shared_text(self):
        for table in (backends.AVAILABILITY, backends.EVIDENCE):
            for key, value in table.items():
                self.assertIn(f"| `{key}` | {value['zh']} |", HANDOFF)

    def test_live_runs_match_the_records(self):
        part = self.section("二、本版实测")
        for record in RECORDS:
            evidence = record["evidence"]
            if evidence["level"] != "live":
                self.assertNotIn(f"| `{record['name']}` |", part)
                continue
            model = f"`{evidence['model']}`" if evidence.get("model") else "CLI 默认（未观测）"
            hit = "是" if evidence["hit_target"] else "否"
            row = (f"| `{record['name']}` | `{evidence['fixture']}` | `{evidence['cli_version']}` | {model} | "
                   f"`{evidence['effort']}` | {evidence['date']} | {hit} |")
            self.assertIn(row, part)
            self.assertIn(evidence["note"], part)

    def test_unmeasured_backends_keep_their_reasons(self):
        part = self.section("三、未能实测的后端及原因")
        for record in RECORDS:
            evidence = record["evidence"]
            if evidence["level"] != "live":
                self.assertIn(f"| `{record['name']}` | `{evidence['level']}` | {evidence['reason']} |", part)

    def test_trigger_samples_are_kept_apart_from_natural_routing(self):
        report = json.loads((SKILL / "reports" / "trigger-eval.json").read_text(encoding="utf-8"))
        self.assertTrue(report["ok"])
        summary = report["summary"]
        self.assertIn(f"{summary['passed']}/{summary['total']} 通过", HANDOFF)
        self.assertIn("真实宿主的自然路由命中率：无证据", HANDOFF)

    def test_unevidenced_scope_is_listed(self):
        part = self.section("仍无证据的范围")
        for phrase in ("Linux / macOS 原生运行", "私有及 Enterprise PR", "宿主自然路由命中率", "评审质量盲评"):
            self.assertIn(phrase, part)


class ReadmeTest(unittest.TestCase):
    def test_links_to_the_generated_table_instead_of_copying_it(self):
        self.assertIn("../../../docs/skills/development-workflows/cross-review.md#后端能力表", README)
        self.assertIn("../../../docs/en/skills/development-workflows/cross-review.md#backend-capability-table", README)
        for record in RECORDS:
            for gap in record["isolation"]["gaps"]:
                self.assertNotIn(gap, README)

    def test_states_provider_and_default_rules_with_the_shared_text(self):
        for group in ("provider", "defaults"):
            for value in backends.definitions()[group].values():
                self.assertIn(value["zh"], README)


class RoutingTest(unittest.TestCase):
    def test_description_covers_routes_and_exclusions(self):
        text = description()
        self.assertLessEqual(len(text), 1024)
        self.assertNotRegex(text, "[<>]")
        for phrase in ("internal reviewer", "GPT or Codex", "Claude Code", "claude-code", "Grok Build",
                       "Antigravity", "agy", "Pi", "OMP", "OpenCode", "Droid", "Model and effort",
                       "brand name", "交叉评审", "installed backends", "tickets-review",
                       "trellis-plan-review", "Standards + Spec", "PR description", "applying fixes",
                       "posting PR comments", "merging or releasing"):
            self.assertIn(phrase, text)

    def test_description_stays_in_step_with_the_suite_neighbour_table(self):
        table = SUITE_RULES.split("Neighbour boundaries:", 1)[1].split("\n\n", 2)[1]
        rows = [line.split("|")[1].strip() for line in table.splitlines()
                if line.startswith("| ") and not line.startswith("| Request") and not line.startswith("| ---")]
        self.assertEqual(sorted(rows), sorted(NEIGHBOURS))
        text = description()
        for row, phrase in NEIGHBOURS.items():
            self.assertIn(phrase, text, row)

    def test_skill_states_ambiguity_roster_and_precedence(self):
        rules = re.search(r"^## Router Rules.*?(?=^## )", SKILL_TEXT, re.S | re.M).group(0)
        self.assertIn("品牌名可能对应多个 CLI 或含义不清时先询问用户", rules)
        roster = re.search(r"^## 名单与 model / effort.*?(?=^## )", SKILL_TEXT, re.S | re.M).group(0)
        for record in RECORDS:
            self.assertIn(f"| `{record['name']}` |", roster)
            for alias in record.get("aliases", []):
                self.assertIn(f"`{alias}`", roster)
        for phrase in ("`<backend>[:<label>][,model=<id>][,effort=<level>]`", "名单中用户指定的值 > 后端记录",
                       "> CLI 自身默认", "来源链接复核", "只披露、不拦截", "unknown 不阻止发送"):
            self.assertIn(phrase, roster)

    def test_evals_cover_four_positive_classes_and_negatives(self):
        evals = json.loads((SKILL / "evals" / "evals.json").read_text(encoding="utf-8"))["evals"]
        classes = {"Internal review": 0, "Backend named": 0, "Panel": 0, "Explicit": 0,
                   "Near-neighbor negative": 0}
        for item in evals:
            for prefix in classes:
                if item["expected_output"].startswith(prefix):
                    classes[prefix] += 1
        for prefix, count in classes.items():
            self.assertGreaterEqual(count, 2 if prefix in ("Internal review", "Near-neighbor negative") else 1,
                                    prefix)
        prompts = " ".join(item["prompt"] for item in evals).lower()
        for name in ("gpt", "codex", "claude code", "grok", "agy", "pi", "omp", "opencode", "droid"):
            self.assertIn(name, prompts)

    def test_trigger_cases_cover_every_route(self):
        cases = json.loads((SKILL / "evals" / "trigger_cases.json").read_text(encoding="utf-8"))
        families = {item["family"] for item in cases["should_trigger"]}
        for record in RECORDS:
            self.assertIn(f"backend-{record['name']}", families)
        self.assertTrue({"internal", "panel", "model-effort"} <= families)
        self.assertGreaterEqual(len(cases["near_neighbor"]), 2)


class PackageMetadataTest(unittest.TestCase):
    def test_manifest_and_interface_list_dependencies(self):
        manifest = json.loads((SKILL / "manifest.json").read_text(encoding="utf-8"))
        self.assertNotIn("Codex", manifest["intent"]["job_to_be_done"])
        self.assertEqual(manifest["dependencies"]["required"], ["Python 3.9+", "Git"])
        optional = manifest["dependencies"]["optional"]
        for record in RECORDS:
            self.assertIn(record["executable"], optional)
        self.assertIn("gh", optional)
        interface = (SKILL / "agents" / "interface.yaml").read_text(encoding="utf-8")
        self.assertIn("    dependencies: [Python, Git]\n", interface)
        optional_line = re.search(r"^    optional_dependencies: \[(.*)\]$", interface, re.M).group(1)
        self.assertEqual(len(optional_line.split(",")), len(RECORDS))
        for key in ("    filesystem: ", "    network: ", "    shell: ", "  degradation: Every external CLI is optional"):
            self.assertIn(key, interface)


if __name__ == "__main__":
    unittest.main()
