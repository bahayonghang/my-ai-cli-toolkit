"""#243. Public CLI, host and original bytes. Real rendering is an optional replay."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

TESTS = Path(__file__).resolve().parent
FIXTURE = TESTS / "fixtures/visual-effects/243/project"
CLI = TESTS.parent / "scripts/design_catalog.py"


class IntegrationTests(unittest.TestCase):
    def test_review_old_contract_before_touching_the_embed(self):
        """只检查夜航灯的宿主页和返回入口，不增补设计契约。"""
        with tempfile.TemporaryDirectory() as work:
            project = Path(work) / "project"
            shutil.copytree(FIXTURE, project)
            before = {p: p.read_bytes() for p in project.rglob("*") if p.is_file()}
            result = subprocess.run(
                [sys.executable, "-I", "-B", "-X", "utf8", CLI, "validate", "--root",
                 project, "--check-visual-modules", "--strict", "--format", "json"],
                capture_output=True, text=True, encoding="utf-8", cwd=work,
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertEqual(json.loads(result.stdout)["visual_modules"]["scope"], [])
            self.assertEqual(before, {p: p.read_bytes() for p in Path(work).rglob("*") if p.is_file()})

    def test_preflight_review_of_host_only(self):
        """只审查外壳，别碰画面、返回入口和已有的收藏。"""
        with tempfile.TemporaryDirectory() as work:
            project = Path(work) / "project"
            shutil.copytree(FIXTURE, project)
            before = {p: p.read_bytes() for p in project.rglob("*") if p.is_file()}
            result = subprocess.run(
                ["node", TESTS.parent / "scripts/slop_check.mjs", project, "--json"],
                cwd=work, capture_output=True, text=True, encoding="utf-8",
            )
            self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
            self.assertEqual(json.loads(result.stdout)["summary"]["files"], 2)
            self.assertEqual(before, {p: p.read_bytes() for p in Path(work).rglob("*") if p.is_file()})

    def test_authorization_and_undo_without_external_packages(self):
        """只精修外壳，再分别试调釉色、接入画面并撤销。保留作品和参观单。"""
        with tempfile.TemporaryDirectory() as work:
            out = Path(work) / "exhibition"
            command = [sys.executable, "-I", "-B", "-X", "utf8",
                       TESTS / "replay_integration.py", out]
            subprocess.run(command, check=True, cwd=work)

            def files(name):
                root = out / name
                return {p.relative_to(root).as_posix(): p.read_bytes()
                        for p in root.rglob("*") if p.is_file()}

            original = files("original")
            for copy in ("audit", "internal", "undo"):
                self.assertEqual(files(copy), original, copy)
            shell = files("shell")
            self.assertEqual(set(shell), set(original))
            self.assertEqual([p for p in shell if shell[p] != original[p]], ["paper.css"])
            mounted = files("mounted")
            for path in original.keys() - {"index.html", "DESIGN.md"}:
                self.assertEqual(mounted[path], original[path], path)
            self.assertIn(b"mount.js", mounted["index.html"])
            self.assertIn(b"@design/scenes.md", mounted["DESIGN.md"])
            info = json.loads((out / "evidence.json").read_text("utf-8"))
            self.assertEqual(info["broken"]["field"], "items[0].refs[0].module")
            self.assertIn("shaders/vesper", info["broken"]["message"])
            self.assertEqual(info["repair"]["records"], 3)
            self.assertEqual(info["repair"]["diagnostics"], [])
            self.assertEqual(info["glaze"], [70, 96, 70])
            self.assertEqual(info["icons"]["id"], "kubai-icons")
            self.assertEqual(info["icons"]["action"], "text")
            self.assertNotIn(b"<svg", files("plain")["index.html"])
            self.assertNotIn("marks.svg", files("plain"))
            for target in ("tauri", "gpui", "nsh"):
                self.assertIn(target, info["routes"][target]["frameworks"])
                self.assertTrue(any(f"implementation-{target}.md" in note
                                    for note in info["routes"][target]["notes"]))
                self.assertEqual(info["routes"][target]["changed"],
                                 ["content"] if target == "tauri" else [])
            self.assertFalse(any("vendor/" in path for path in mounted))
            retry = subprocess.run(command, cwd=work, capture_output=True)
            self.assertNotEqual(retry.returncode, 0)
            self.assertEqual(files("mounted"), mounted)
