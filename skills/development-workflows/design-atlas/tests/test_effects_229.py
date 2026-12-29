"""Public, read-only Visual Effect Reference queries in an isolated installation."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from _effect_cli import capture_text, effects
from _task_fixtures import snapshot_regular_files as snapshot


ROOT = Path(__file__).resolve().parents[1]
# Original publication order, independent of installation and file discovery order.
IDS = (
    "algorithmic-art", "kubai-icons", "anatomy", "canvas-design", "shader-dev",
    "add-shader-cursor-trail", "threejs-shaders", "build-threejs-scroll-worlds",
    "threejs-postprocessing", "shaders-cursor-ripples", "pixel2motion", "holo",
    "ambient-section-particles", "liquid-metal", "icon-set-generator", "ai-lights",
)


class CliCapture(unittest.TestCase):
    def test_isolated_effects_preserves_utf8_output(self):
        output = '{"items":[{"title":"技术剖面 🔍"}]}'
        with tempfile.TemporaryDirectory() as project, mock.patch("subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess([], 0, output, "")
            self.assertEqual(effects(project, "search", "剖面", "--format", "json"), output)
            self.assertIn("-I", run.call_args.args[0])
            options = run.call_args.kwargs
            self.assertEqual(options["cwd"], project)
            self.assertEqual(options.get("encoding"), "utf-8")
            self.assertEqual(options.get("errors"), "replace")

    def test_failed_effects_reports_unicode_stderr(self):
        with tempfile.TemporaryDirectory() as project, mock.patch("subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess([], 2, "", "无法找到该效果")
            with self.assertRaisesRegex(AssertionError, "无法找到该效果"):
                effects(project, "show", "不存在")

    def test_empty_pipes_are_text(self):
        with mock.patch("subprocess.run") as run:
            run.return_value = subprocess.CompletedProcess([], 0, None, None)
            result = capture_text(["node", "--version"])
            self.assertEqual((result.stdout, result.stderr), ("", ""))


class Effects(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.project = self.root / "目标 项目"
        self.project.mkdir()
        (self.project / "DESIGN.md").write_bytes(b"# Preserve\r\n")
        (self.project / "empty").mkdir()

    def query(self, *args, code=0, skill=ROOT, error="usage:"):
        before = snapshot(self.root)
        result = capture_text(
            [sys.executable, "-I", str(skill / "scripts/design_catalog.py"), "effects", *args],
            cwd=self.project,
        )
        self.assertEqual(snapshot(self.root), before)
        self.assertEqual(result.returncode, code, result.stderr)
        if code == 2:
            self.assertEqual(result.stdout, "")
            self.assertIn(error, result.stderr)
            self.assertNotIn("Traceback", result.stderr)
        else:
            self.assertEqual(result.stderr, "")
        return result.stdout

    def install(self):
        skill = self.root / "offline"
        shutil.copytree(ROOT / "scripts", skill / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        assets = skill / "assets/effects"
        assets.mkdir(parents=True)
        shutil.copyfile(ROOT / "assets/effects/index.json", assets / "index.json")
        return skill

    def test_list_rejects_an_incomplete_index(self):
        skill = self.install()
        index = skill / "assets/effects/index.json"
        first = json.loads(index.read_bytes())[0]
        duplicate_key = b'[{"id":"ignored",' + json.dumps(first)[1:].encode() + b']'
        for invalid in (b"[{}]", b'[{"id":null}]', b"{}", b"[]", b"[false]", b"[",
                        b"\xff", duplicate_key, b"[" * 30000 + b"]" * 30000):
            with self.subTest(invalid=invalid[:30]):
                index.write_bytes(invalid)
                self.query("list", "--format", "json", skill=skill, code=2,
                           error="assets/effects/index.json")

    def test_queries_validate_the_whole_index_before_printing_matches(self):
        skill = self.install()
        index = skill / "assets/effects/index.json"
        first, other = json.loads(index.read_bytes())[:2]
        for change, args in [
            ({"name": None}, ("show", first["id"])),
            ({"purpose": {}}, ("search", "偏色")),
            ({"cost": "  "}, ("list",)),
            ({"license": "\ud800"}, ("list", "--format", "json")),
            ({"aliases": "icons"}, ("search", "icons")),
            ({"aliases": [False]}, ("list",)),
            ({"aliases": []}, ("list",)),
            ({"source": "../SKILL.md"}, ("list",)),
            ({"source": other["source"].replace("/kubai087/", "/../")}, ("show", "no-match")),
            ({"extra": [42]}, ("list",)),
        ]:
            with self.subTest(change=change):
                index.write_bytes(json.dumps([first, other | change]).encode())
                self.query(*args, skill=skill, code=2, error="assets/effects/index.json")

    def test_list_without_other_catalogs_or_starters(self):
        skill = self.install()
        assets = skill / "assets/effects"
        result = json.loads(self.query("list", "--format", "json", skill=skill))
        self.assertEqual(tuple(row["id"] for row in result["items"]), IDS)
        for row in result["items"]:
            self.assertIs(row["starter_available"],
                          (assets / "starters" / row["id"] / "manifest.json").is_file())
            self.assertRegex(row["source"], r"^https://github\.com/[^/]+/[^/]+/blob/[0-9a-f]{40}/.*SKILL\.md$")
            for field in ("name", "aliases", "license", "purpose", "cost", "input", "output",
                          "avoid", "fallback", "check", "evidence"):
                self.assertTrue(row[field], (row["id"], field))

    def test_show_search_alias_collision_and_no_match_use_one_order_in_both_formats(self):
        for command, expected in [
            (("list",), IDS),
            (("show", "AI-LIGHTS"), ("ai-lights",)),
            (("show", "网页动标"), ("pixel2motion",)),
            (("search", "取消后还亮"), ("ai-lights",)),
            (("search", "  Cursor   Trail "), ("add-shader-cursor-trail",)),
            (("search", "偏色"), ("threejs-shaders", "threejs-postprocessing")),
            (("search", "图标"), ("kubai-icons", "icon-set-generator")),
            (("search", "scene:bi"), ()),
            (("show", "theme:garden"), ()),
            (("show", "icons"), ()),
        ]:
            with self.subTest(command=command):
                code = 0 if expected else 1
                payload = json.loads(self.query(*command, "--format", "json", code=code))
                self.assertEqual(tuple(row["id"] for row in payload["items"]), expected)
                text = self.query(*command, "--format", "text", code=code)
                if not expected:
                    self.assertTrue(payload["message"])
                    self.assertIn(payload["message"], text)
                    if command[-1] == "icons":
                        self.assertIn("kubai-icons", text)
                        self.assertIn("icon-set-generator", text)
                for row in payload["items"]:
                    for value in row.values():
                        self.assertIn(", ".join(value) if isinstance(value, list) else str(value), text)
                self.assertEqual(tuple(line[4:] for line in text.splitlines() if line.startswith("id: ")),
                                 expected)

    def test_bad_arguments_fail_before_lookup(self):
        for args in [(), ("list", "oops"), ("search",), ("search", " "),
                     ("list", "--for", "json"), ("list", "--format", "css"),
                     ("show", "holo", "holo"), ("show", "holo", "--root", ".")]:
            with self.subTest(args=args):
                self.query(*args, code=2)

    def test_all_exact_ids_agree_with_list_and_report_a_boolean(self):
        rows = json.loads(self.query("list", "--format", "json"))["items"]
        for row in rows:
            with self.subTest(id=row["id"]):
                self.assertIsInstance(row["starter_available"], bool)
                manifest = ROOT / "assets/effects/starters" / row["id"] / "manifest.json"
                self.assertIs(row["starter_available"], manifest.is_file())
                payload = json.loads(self.query("show", row["id"], "--format", "json"))
                self.assertEqual(payload["items"], [row])
