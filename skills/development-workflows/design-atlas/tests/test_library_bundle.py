"""Check that the installable Library reports describe this skill without host tooling."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class LibraryBundle(unittest.TestCase):
    def test_discovery_and_trigger_inputs_match_export(self):
        ir = load("reports/skill-ir.json")
        entry = (ROOT / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
        fields = dict(line.split(": ", 1) for line in entry.splitlines() if ": " in line)
        self.assertEqual(ir["package"]["name"], fields["name"])
        self.assertEqual(ir["intent"]["description"], json.loads(fields["description"]))
        # Without a package manifest this exporter has no version source.
        if ir["package"]["version"] is not None:
            self.assertEqual(ir["package"]["version"], fields["version"])
        inputs = load("evals/trigger_cases.json")
        report = load("reports/trigger-eval.json")
        self.assertTrue(report["ok"])
        for bucket in ("should_trigger", "should_not_trigger", "near_neighbor"):
            prompts = [row["text"] for row in inputs[bucket]]
            self.assertEqual(ir["triggers"][bucket], prompts)
            self.assertEqual([row["prompt"] for row in report["results"][bucket]], prompts)

    def test_installed_resource_inventory_has_no_stale_paths(self):
        resources = load("reports/skill-ir.json")["resources"]
        for folder, extensions in {
            "references": (".md", ".json", ".yaml", ".yml"),
            "scripts": (".py",),
            "evals": None,
            "reports": None,
        }.items():
            with self.subTest(folder=folder):
                expected = {p.relative_to(ROOT).as_posix() for p in (ROOT / folder).rglob("*")
                            if p.is_file() and (not extensions or p.suffix in extensions)}
                listed = [path.replace("\\", "/") for path in resources[folder]]
                self.assertCountEqual(listed, expected)
