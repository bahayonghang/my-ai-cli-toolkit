"""Exercise the installed CLI and files it creates, from an unrelated project."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _effect_cli import capture_text


ROOT = Path(__file__).resolve().parents[1]
ART = "algorithmic-art"


class Starters(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.project = self.home / "现有 project"
        self.project.mkdir()
        self.host = self.project / "DESIGN.md"
        self.host.write_bytes(b"# keep\r\n")
        self.skill = ROOT

    def cli(self, *args, code=0, inject=""):
        cmd = [sys.executable, "-I"]
        if inject:
            cmd.extend(["-c", "import sys, runpy, os, io\nsys.argv.pop(0)\n" + inject +
                        "\nrunpy.run_path(sys.argv[0], run_name='__main__')"])
        result = capture_text(
            [*cmd, self.skill / "scripts/design_catalog.py", "effects", *args],
            cwd=self.project,
        )
        self.assertEqual(result.returncode, code, result)
        self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(self.host.read_bytes(), b"# keep\r\n")
        if code:
            self.assertTrue(result.stderr)
            self.assertEqual(result.stdout, "")
        else:
            self.assertEqual(result.stderr, "")
        return result.stdout

    def test_seeded_art_starts_in_a_new_directory(self):
        receipt = self.cli("scaffold", ART, "--out", "作品 01")
        out = self.project / "作品 01"
        self.assertEqual(set(self.project.iterdir()), {self.host, out})
        self.assertIn(str(out), receipt)
        self.assertIn("index.html", receipt)
        data = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(data["id"], ART)
        self.assertEqual(data["libraries"], [])
        self.assertIn("seed", data["parameters"])
        for field in ("source", "license", "runtime", "export"):
            self.assertTrue(data[field])
        for field in ("entry", "preview", "fallback"):
            self.assertTrue((out / data[field]).read_bytes())
        self.assertEqual({p.name for p in out.iterdir()}, {*data["files"], "manifest.json"})

    @unittest.skipUnless(os.name == "nt", "Windows directory ACL inheritance")
    def test_delivered_folder_inherits_same_access_as_a_project_folder(self):
        # A different account can own the process that runs the CLI.
        (self.project / "ordinary").mkdir()
        self.cli("scaffold", ART, "--out", "delivery")
        # PowerShell 7 can leave Windows PowerShell unable to load Get-Acl.
        # Read the same DACL through .NET without importing a shell module.
        check = """
$ErrorActionPreference = 'Stop'
$section = [System.Security.AccessControl.AccessControlSections]::Access
$baseline = [System.IO.Directory]::GetAccessControl('ordinary', $section).GetSecurityDescriptorSddlForm($section)
$actual = [System.IO.Directory]::GetAccessControl('delivery', $section).GetSecurityDescriptorSddlForm($section)
if (!$baseline -or !$actual) { exit 2 }
if ($actual -ne $baseline) { exit 3 }
"""
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", check],
            cwd=self.project, capture_output=True, timeout=20,
        )
        self.assertNotEqual(result.returncode, 3, "delivery access differs from a sibling folder")
        self.assertEqual(result.returncode, 0, "could not read directory access controls")

    def install(self):
        self.skill = self.home / "offline"
        shutil.copytree(ROOT / "scripts", self.skill / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        assets = self.skill / "assets/effects"
        folder = assets / "starters" / ART
        shutil.copytree(ROOT / "assets/effects/starters" / ART, folder)
        shutil.copyfile(ROOT / "assets/effects/index.json", assets / "index.json")
        return folder

    def test_scaffold_rejects_a_corrupt_index_even_after_a_valid_match(self):
        self.install()
        index = self.skill / "assets/effects/index.json"
        first, other = json.loads(index.read_bytes())[:2]
        for bad in ({}, {"id": None}, other | {"id": ART}, other | {"id": "../escape"},
                    other | {"id": "con"}, other | {"aliases": [None]}):
            with self.subTest(bad=bad.get("id")):
                index.write_bytes(json.dumps([first, bad]).encode())
                self.cli("scaffold", ART, "--out", "new", code=2)
                self.assertEqual(set(self.project.iterdir()), {self.host})

    def assert_unavailable(self):
        item = json.loads(self.cli("show", ART, "--format", "json"))["items"][0]
        self.assertIs(item["starter_available"], False)
        self.cli("scaffold", ART, "--out", "bad", code=1)
        self.assertEqual(set(self.project.iterdir()), {self.host})

    def test_broken_manifest_cannot_advertise_or_start(self):
        manifest = self.install() / "manifest.json"
        shared = self.skill / "assets/effects/shared"
        shared.mkdir()
        (shared / "shared.js").write_bytes(b"sample")
        (manifest.parent / "install.js").write_bytes(b"forbidden")
        original = json.loads(manifest.read_text(encoding="utf-8"))
        for change in [
            {"version": True}, {"version": 2}, {"id": "holo"}, {"preview": "absent.html"},
            {"parameters": {"x": float("nan")}}, {"shared": {"nested/example.js": "../tide.js"}},
            {"files": ["../tide.js"]}, {"files": ["C:/temp/tide.js"]}, {"files": ["a\\b.js"]},
            {"files": [*original["files"], "tide.js"]}, {"files": [*original["files"], "install.js"]},
            {"shared": {"TIDE.JS": "shared.js"}}, {"shared": {"tide.js/sub.js": "shared.js"}},
        ]:
            with self.subTest(change=change):
                manifest.write_text(json.dumps(original | change), encoding="utf-8")
                self.assert_unavailable()
        manifest.write_text('{"id":"duplicate",' + json.dumps(original)[1:], encoding="utf-8")
        self.assert_unavailable()
        manifest.write_text("[" * 2000 + "]" * 2000, encoding="utf-8")
        self.assert_unavailable()
        manifest.rename(manifest.with_suffix(".missing"))
        self.assert_unavailable()

    def test_independent_starter_can_reuse_only_declared_shared_files(self):
        folder = self.install()
        assets = self.skill / "assets/effects"
        shared = assets / "shared"
        shared.mkdir()
        (shared / "one.js").write_bytes(b"throw Error('must never run')")
        (shared / "two.js").write_bytes(b"excluded")
        manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
        second = assets / "starters/holo"
        second.mkdir()
        data = dict(manifest, id="holo", entry="lib/main.js", files=["still.svg"],
                    preview="still.svg", shared={"lib/main.js": "one.js"})
        (second / "manifest.json").write_text(json.dumps(data), encoding="utf-8")
        self.cli("scaffold", "holo", "--out", "bad", code=1)
        shutil.copyfile(folder / "still.svg", second / "still.svg")
        self.cli("scaffold", "holo", "--out", self.project / "second")
        lib = self.project / "second/lib"
        self.assertEqual(list(lib.iterdir()), [lib / "main.js"])
        self.assertEqual((lib / "main.js").read_bytes(), (shared / "one.js").read_bytes())
        shutil.copytree(second, assets / "starters/not-listed")
        self.cli("scaffold", "not-listed", "--out", "bad", code=1)

    def test_invalid_outputs_and_conflicts(self):
        (self.project / "Empty").mkdir()
        for path, code in [(".", 2), ("", 2), ("../escape", 2), ("missing/work", 2),
                           ("NUL", 2), ("com0", 2), ("LpT0.txt", 2), ("COM¹ .svg", 2),
                           ("foo.", 2), ("DESIGN.md/sub", 2),
                           ("DESIGN.md", 3), ("Empty", 3), ("empty", 3)]:
            with self.subTest(path=path):
                self.cli("scaffold", ART, "--out", path, code=code)
        self.cli("scaffold", ART, code=2)
        self.cli("scaffold", ART, "--out", "missing/first", "--out", "second", code=2)
        self.cli("scaffold", ART, "--out", "new", "--force", code=2)
        self.cli("scaffold", ART, "--out", "new", "--manifest", "x", code=2)
        self.assertEqual(set(self.project.iterdir()), {self.host, self.project / "Empty"})
        self.assertFalse((self.home / "escape").exists())

    def test_redirected_directories_cannot_supply_or_receive_files(self):
        folder = self.install()
        alias = self.project / "redirect"
        external = self.home / "external"
        external.mkdir()
        def link(path, destination):
            if os.name == "nt":
                subprocess.run(["cmd.exe", "/d", "/c", "mklink", "/J", path, destination],
                               check=True, capture_output=True)
            else:
                path.symlink_to(destination, target_is_directory=True)
        link(alias, external)
        self.cli("scaffold", ART, "--out", "redirect/work", code=2)
        self.cli("scaffold", ART, "--out", "redirect", code=3)
        self.assertFalse(list(external.iterdir()))
        if os.name == "nt":
            alias.rmdir()
        else:
            alias.unlink()
        actual = self.home / "actual"
        folder.rename(actual)
        link(folder, actual)
        self.assert_unavailable()

    def test_partial_write_rolls_back(self):
        self.cli("scaffold", ART, "--out", "new", code=2, inject="""
original = io.open
def simulate_short_write(file, mode='r', *args, **kw):
    stream = original(file, mode, *args, **kw)
    if 'x' in mode and os.path.basename(file) == 'index.html':
        write = stream.write
        stream.write = lambda content: write(content[:3])
    return stream
io.open = simulate_short_write
""")
        self.assertEqual(set(self.project.iterdir()), {self.host})

    def test_empty_target_appearing_at_publication_wins(self):
        self.cli("scaffold", ART, "--out", "race", code=3, inject="""
def race(event, args):
    if event == 'os.rename' or (event == 'ctypes.dlsym' and args[1] in ('renameat2', 'renamex_np')):
        os.mkdir('race')
sys.addaudithook(race)
""")
        self.assertEqual(set(self.project.iterdir()), {self.host, self.project / "race"})
        self.assertFalse(list((self.project / "race").iterdir()))
