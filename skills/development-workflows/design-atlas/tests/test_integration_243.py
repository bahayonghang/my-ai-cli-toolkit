"""#243. Public CLI, host and original bytes. Real rendering is an optional replay."""
import hashlib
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

    def read_replay_evidence(self, out):
        paths = ["evidence.json", "tauri/Cargo.toml", "gpui/Cargo.toml", "nsh/Cargo.toml"]
        paths.extend(f"mounted/design/{name}.md" for name in ("effects", "shaders", "scenes"))
        for path in paths:
            with self.subTest(output=path):
                self.assertEqual((out / path).read_bytes().decode("utf-8").count("\r"), 0)
        return json.loads((out / "evidence.json").read_text("utf-8"))

    def assert_shell_restyle(self, original, shell, info):
        self.assertEqual(set(shell), set(original))
        self.assertEqual({p for p in shell if shell[p] != original[p]}, {"DESIGN.md", "paper.css"})
        before_css = info["original"].copy()
        before_css["DESIGN.md"] = hashlib.sha256(shell["DESIGN.md"]).hexdigest()
        self.assertEqual(info["before_css"], before_css)
        self.assertEqual(info["shell"], {
            **before_css, "paper.css": hashlib.sha256(shell["paper.css"]).hexdigest(),
        })
        rules = shell["DESIGN.md"].splitlines()
        visit_rule, = (line for line in rules if b"#visit" in line)
        self.assertIn(b"1px solid border", visit_rule)
        self.assertIn(b"12px inline padding", visit_rule)
        rules.remove(visit_rule)
        self.assertEqual(rules, original["DESIGN.md"].splitlines())
        old = original["paper.css"].splitlines()
        new = shell["paper.css"].splitlines()
        old.remove(b"#visit { padding-inline: 8px; border: none }")
        new.remove(b"#visit { padding-inline: 12px; border: 1px solid }")
        self.assertEqual(new, old)

    def test_authorization_and_undo_without_external_packages(self):
        """让顶栏的参观单更像按钮，限改主契约和样式。另试调釉色、接入并撤销。"""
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
            info = self.read_replay_evidence(out)
            self.assert_shell_restyle(original, files("shell"), info)
            mounted = files("mounted")
            for path in original.keys() - {"index.html", "DESIGN.md"}:
                self.assertEqual(mounted[path], original[path], path)
            self.assertIn(b"mount.js", mounted["index.html"])
            self.assertIn(b"@design/scenes.md", mounted["DESIGN.md"])
            self.assertNotIn(b"#visit", mounted["DESIGN.md"])
            self.assertEqual(info["broken"]["field"], "items[0].refs[0].module")
            self.assertIn("shaders/vesper", info["broken"]["message"])
            self.assertEqual(info["repair"]["records"], 3)
            self.assertEqual(info["repair"]["diagnostics"], [])
            self.assertEqual(info["glaze"], [70, 96, 70])
            path = "works/watch/manifest.json"
            edited = json.loads(original[path])
            edited["parameters"]["chapters"]["tide"]["glaze"] = 96
            payload = json.dumps(edited, ensure_ascii=False, indent=2).encode("utf-8")
            self.assertEqual(info["glaze_edit"], {
                **info["original"], path: hashlib.sha256(payload).hexdigest(),
            })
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
