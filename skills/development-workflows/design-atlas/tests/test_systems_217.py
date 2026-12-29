"""#217. Independently verify the public CLI and the documented ticket files."""

from collections import Counter
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1]
# The six issue checklists own names, URLs, links and assignment. The dated
# source reviews supply scope and maintenance. Never export this from systems.
CHECKLIST = SKILL / "tests/fixtures/systems-217.csv"
with CHECKLIST.open(encoding="utf-8", newline="") as stream:
    EXPECTED = list(csv.DictReader(stream))


def verify(rows, skill):
    """Check both user-visible rows and responsibility for each single record."""
    by_id = {row["id"]: row for row in rows}
    expected_ids = sorted(r["id"] for r in EXPECTED)
    if len(rows) != 30 or len(by_id) != 30 or list(by_id) != expected_ids:
        raise AssertionError("Missing, extra, repeated or unordered system ID")
    owners = Counter(
        (path.stem, item["id"])
        for path in (skill / "assets/systems").glob("*.json")
        for item in json.loads(path.read_text(encoding="utf-8"))
    )
    if owners != Counter((r["ticket"], r["id"]) for r in EXPECTED):
        raise AssertionError("Record assigned to a missing, extra or incorrect ticket")
    for expected in EXPECTED:
        key = expected["id"]
        actual = by_id[key]
        fields = {name: expected[name] for name in ("owner", "name", "category", "access")}
        fields.update(catalog=expected["catalog"] or None, checked="2026-12-28")
        for name, value in fields.items():
            if actual[name] != value:
                raise AssertionError(f"{key} {name}: got {actual[name]!r}, expected {value!r}")
        if actual["sources"][0]["url"] != expected["url"]:
            raise AssertionError(f"{key} primary source")
        if expected["maintenance"] not in actual["maintenance"]:
            raise AssertionError(f"{key} maintenance: {actual['maintenance']}")


def listed(skill):
    with tempfile.TemporaryDirectory() as project:
        output = subprocess.check_output([
            sys.executable, "-B", "-X", "utf8", str(skill / "scripts/design_catalog.py"),
            "systems", "list", "--format", "json",
        ], cwd=project, stdin=subprocess.DEVNULL, timeout=20)
    return json.loads(output)


class SystemsAcceptance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = listed(SKILL)

    def test_six_issue_checklists_cover_all_five_groups(self):
        self.assertEqual(Counter(row["category"] for row in self.rows), {
            "平台": 5, "开发与云": 7, "大型产品": 8, "产品体验": 6, "品牌与公共服务": 4,
        })
        links = Counter((r["catalog"] or "null").split(":")[0] for r in self.rows)
        self.assertEqual(links, {"brand": 10, "style": 1, "null": 19})
        verify(self.rows, SKILL)

    def test_swaps_with_unchanged_totals_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            copy = Path(directory)
            shutil.copytree(SKILL / "scripts", copy / "scripts",
                            ignore=shutil.ignore_patterns("__pycache__"))
            (copy / "assets/catalog").mkdir(parents=True)
            shutil.copyfile(SKILL / "assets/catalog/index.json", copy / "assets/catalog/index.json")
            groups = copy / "assets/systems"
            shutil.copytree(SKILL / "assets/systems", groups)
            for field in ("catalog", "category", "ticket"):
                with self.subTest(field=field):
                    self.check_swap(copy, groups, field)

    def check_swap(self, copy, groups, field):
        # Read the original for each trial. Only write to the disposable install.
        files = ["207.json", "208.json"]
        source = SKILL / "assets/systems"
        ibm, apple = [json.loads((source / f).read_text(encoding="utf-8")) for f in files]
        i = next(n for n, row in enumerate(ibm) if row["owner"] == "IBM")
        j = next(n for n, row in enumerate(apple) if row["owner"] == "Apple")
        if field == "ticket":
            ibm[i], apple[j] = apple[j], ibm[i]
        else:
            ibm[i][field], apple[j][field] = apple[j][field], ibm[i][field]
        for name, data in zip(files, [ibm, apple]):
            (groups / name).write_text(json.dumps(data), encoding="utf-8")
        changed = listed(copy)
        for key in ("id", "category", "catalog"):
            self.assertEqual(Counter(r[key] for r in changed), Counter(r[key] for r in self.rows))
        with self.assertRaisesRegex(AssertionError, field):
            verify(changed, copy)
