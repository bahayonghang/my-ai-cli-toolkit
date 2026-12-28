"""#246: query, start and reopen every declared output from a consumer project."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from test_systems import OFFLINE


SKILL = Path(__file__).resolve().parents[1]
# Publication order, search term, editor, static alternative and owning ticket.
# A missing folder must fail this check even if the index agrees it is unavailable.
WORKS = {
    "algorithmic-art": ("随机种子", "tide.js", "still.svg", 230),
    "kubai-icons": ("toolbar", "lighthouse.svg", "lighthouse.svg", 233),
    "anatomy": ("标注重叠", "section.svg", "parts.txt", 234),
    "canvas-design": ("poster", "index.html", "index.html", 235),
    "shader-dev": ("黑屏", "work.js", "still.svg", 237),
    "add-shader-cursor-trail": ("blocked links", "paint.js", "inlet.svg", 240),
    "threejs-shaders": ("材质", "beacon.js", "still.svg", 238),
    "build-threejs-scroll-worlds": ("scroll stuck", "watch.js", "still.svg", 239),
    "threejs-postprocessing": ("泛光", "beacon.js", "still.svg", 238),
    "shaders-cursor-ripples": ("cursor ripples", "paint.js", "inlet.svg", 240),
    "pixel2motion": ("循环跳帧", "motion.js", "mark.svg", 236),
    "holo": ("glare", "layer.js", "plate.svg", 241),
    "ambient-section-particles": ("粒子背景", "layer.js", "plate.svg", 241),
    "liquid-metal": ("metal text", "work.js", "still.svg", 237),
    "icon-set-generator": ("粗细不一", "lighthouse.svg", "lighthouse.svg", 233),
    "ai-lights": ("stale progress", "tide.js", "guide.html", 242),
}


def snapshot(root):
    return {p.relative_to(root): p.read_bytes() if p.is_file() else None
            for p in root.rglob("*")}


class Delivery(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = Path(temp.name).resolve()
        self.host = self.home / "现有 UI"
        self.host.mkdir()
        (self.host / "DESIGN.md").write_bytes(b"# Keep\r\n")
        (self.host / "empty").mkdir()

    def cli(self, *args, code=0):
        run = subprocess.run(
            [sys.executable, "-I", "-B", "-X", "utf8", "-c", OFFLINE,
             SKILL / "scripts/design_catalog.py", *args],
            cwd=self.host, capture_output=True, encoding="utf-8", timeout=20,
        )
        self.assertEqual(run.returncode, code, (args, run.stderr))
        self.assertNotIn("Traceback", run.stderr)
        if code == 0:
            self.assertEqual(run.stderr, "")
        return run.stdout

    def test_all_sixteen_can_be_found_and_started_outside_the_host(self):
        before = snapshot(self.home)
        listed = json.loads(self.cli("effects", "list", "--format", "json"))["items"]
        self.assertEqual([item["id"] for item in listed], list(WORKS))
        self.assertEqual([item["id"] for item in listed if item["starter_available"]], list(WORKS))
        for item in listed:
            key = item["id"]
            with self.subTest(effect=key):
                term, editor, fallback, _ = WORKS[key]
                hits = json.loads(self.cli("effects", "search", term, "--format", "json"))
                self.assertIn(item, hits["items"])
                shown = json.loads(self.cli("effects", "show", key, "--format", "json"))
                self.assertEqual(shown["items"], [item])
                self.assertEqual(snapshot(self.home), before)

                target = self.home / key
                args = ("effects", "scaffold", key, "--out", target)
                receipt = self.cli(*args)
                self.assertIn(str(target), receipt)
                manifest = json.loads((target / "manifest.json").read_text(encoding="utf-8"))
                self.assertEqual(manifest["id"], key)
                for label, path in (("entry", editor), ("preview", "index.html"), ("fallback", fallback)):
                    self.assertEqual(manifest[label], path)
                    self.assertIn(path, receipt)
                    self.assertTrue((target / path).read_bytes())
                for field in ("parameters", "source", "license", "runtime", "export"):
                    self.assertTrue(manifest[field], field)
                # Kubai references the runtime licence separately from the research snapshot.
                source = item["source"]
                if key == "kubai-icons":
                    source = ("https://github.com/kubai087/kubai-icons/blob/"
                              "36e20347985596e43e062bcfbe90c250aa62b98b/LICENSING.md")
                self.assertIn(source, manifest["source"])
                self.assertIn(manifest["runtime"], receipt)
                self.assertIn(manifest["export"], receipt)
                self.assertIn(", ".join(manifest["libraries"]) or "none", receipt)
                delivered = {*manifest["files"], *manifest.get("shared", {}), "manifest.json"}
                self.assertEqual({path.name for path in target.iterdir()}, delivered)
                for path in target.iterdir():
                    self.assertFalse(path.is_symlink())
                    self.assertTrue(path.read_bytes())
                after = snapshot(self.home)
                self.assertEqual({p: v for p, v in after.items() if p.parts[0] != key}, before)
                before = after
                self.assertEqual(self.cli(*args, code=3), "")
                self.assertEqual(snapshot(self.home), before)

    def test_effects_do_not_authorize_catalog_or_contract_writes(self):
        before = snapshot(self.home)
        for command in (("show", "ai-lights"), ("apply", "ai-lights", "--force"),
                        ("palette", "ai-lights"),
                        ("init", "--mode", "scratch", "--modules", "ai-lights", "--force")):
            with self.subTest(command=command):
                self.assertEqual(self.cli(*command, code=2), "")
                self.assertEqual(snapshot(self.home), before)
        self.assertEqual(self.cli("systems", "show", "ai-lights", code=1), "")
        self.assertEqual(snapshot(self.home), before)
        for foreign in ("scene:bi", "theme:garden", "system:zendesk-garden"):
            with self.subTest(foreign=foreign):
                result = self.cli("effects", "show", foreign, "--format", "json", code=1)
                self.assertEqual(json.loads(result)["items"], [])
                self.assertEqual(self.cli("effects", "scaffold", foreign, "--out", "art", code=1), "")
                self.assertEqual(snapshot(self.home), before)


class EvidenceIndex(unittest.TestCase):
    def test_each_published_work_links_to_its_manifest_and_owning_report(self):
        index = SKILL / "reports/246.md"
        self.assertTrue(index.is_file(), "Missing the cross-ticket delivery index")
        lines = index.read_text(encoding="utf-8").splitlines()
        for key, (_, _, _, number) in WORKS.items():
            with self.subTest(effect=key):
                manifest = f"../assets/effects/starters/{key}/manifest.json"
                report = f"{number}.md"
                self.assertTrue(any(f"]({manifest})" in line and f"]({report})" in line
                                    for line in lines), key)
                self.assertEqual(json.loads((index.parent / manifest).read_text(encoding="utf-8"))["id"],
                                 key)
                self.assertIn(key, (index.parent / report).read_text(encoding="utf-8"))
