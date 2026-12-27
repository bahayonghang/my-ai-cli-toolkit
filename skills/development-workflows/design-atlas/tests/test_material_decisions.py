"""Desktop glass, from catalog suggestion through contract and host constraints (#193)."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

import design_catalog as catalog  # noqa: E402
import materials  # noqa: E402

MATRIX = Path(__file__).with_name("fixtures") / "material-decisions.json"


def cli(*args):
    return json.loads(subprocess.check_output(
        [sys.executable, str(SCRIPTS / "design_catalog.py"), *args],
    ))


class MaterialDecisions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads(MATRIX.read_text(encoding="utf-8"))

    def test_offline_resolver_teaches_the_preference_input(self):
        command = [sys.executable, "-B", str(SCRIPTS / "materials.py")]
        help_text = subprocess.check_output([*command, "--help"], text=True)
        example = '{"request":{"selection":"auto"}}'
        self.assertIn(example, help_text)
        self.assertIn("stdin", help_text)
        for malformed in ("", "{}", '{"request":"frosted glass"}'):
            with self.subTest(malformed=malformed):
                result = subprocess.run(command, text=True, input=malformed, capture_output=True)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn(example, result.stderr)
        preference = subprocess.check_output(command, input=example, text=True)
        self.assertEqual(json.loads(preference), {"preference": "system"})

    def test_material_adapters_share_decision_and_final_opacity(self):
        refs = SCRIPTS.parent / "references"
        owner = (refs / "desktop-materials.md").read_text(encoding="utf-8")
        self.assertIn("scripts/materials.py", owner)
        self.assertIn("010-liquid-glass", owner)
        for name in ("gpui-windows", "implementation-gpui", "implementation-tauri",
                     "implementation-nsh", "implementation-macos", "desktop-shell-settings",
                     "sidebar-architecture", "routing"):
            with self.subTest(adapter=name):
                guide = (refs / f"{name}.md").read_text(encoding="utf-8")
                self.assertIn("(desktop-materials.md#material-decision)", guide)
        sidebar = (refs / "sidebar-architecture.md").read_text(encoding="utf-8")
        self.assertNotIn("opaque `sheet-solid` (`0.96`)", sidebar)
        self.assertIn("alpha == 1.0", sidebar)

    def test_row_candidates_and_preferences(self):
        self.assertEqual(len(self.rows), len({row["id"] for row in self.rows}))
        items = catalog.enrich(catalog.load_index())
        overlay = catalog.load_overlay()
        for row in self.rows:
            with self.subTest(row=row["id"]):
                request = row["request"]
                suggestion = catalog.route(items, overlay, prompt=request["prompt"])
                self.assertEqual(suggestion["picks"][0]["id"], row["candidate"])
                preference = materials.material_preference(request, row["contract"])
                self.assertEqual(preference, row["expected"]["preference"])

    def test_actual_material_and_recovery(self):
        for row in self.rows:
            with self.subTest(row=row["id"]):
                preference = row["expected"]["preference"]
                state = materials.resolve_material(preference, row["host"], row["settings"])
                self.assertEqual(state, row["expected"])
                # Release accessibility restrictions, keeping motion independent.
                settings = dict(row["settings"], high_contrast=False, app_reduce=False,
                                system_reduce=False, oled=False)
                host = {**row["host"], **row["restore"]["host"]}
                after = materials.resolve_material(state["preference"], host, settings)
                recovery = {k: v for k, v in row["restore"].items() if k != "host"}
                self.assertEqual(after, {"preference": preference, **recovery})


class GlassRoutingTests(unittest.TestCase):
    def test_existing_contract_precedes_ordinary_material_suggestion(self):
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.check_call(
                [sys.executable, str(SCRIPTS / "design_catalog.py"), "apply", "style:airy-glass",
                 "--root", tmp, "--palette", "sky"], stdout=subprocess.DEVNULL,
            )
            design = Path(tmp) / "DESIGN.md"
            original = design.read_bytes()
            prompt = "GPUI 毛玻璃工作台"
            suggestion = cli("route", "--root", tmp, "--prompt", prompt, "--format", "json")
            self.assertEqual(suggestion["picks"][0]["id"], "style:native-glass")
            result = subprocess.run(
                [sys.executable, str(SCRIPTS / "materials.py"), "--design", str(design)],
                input=json.dumps({"request": {"prompt": prompt, "selection": "auto"}}),
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), {"preference": "synthetic"})
            self.assertEqual(design.read_bytes(), original)

    def test_prompt_disambiguation_is_independent_of_project_blurb(self):
        items = catalog.enrich(catalog.load_index())
        overlay = catalog.load_overlay()
        cases = {
            "GPUI 轻盈毛玻璃": "style:airy-glass",
            "GPUI airy glass desktop": "style:airy-glass",
            "Tauri synthesized glass": "style:airy-glass",
            "GPUI 合成玻璃工作台": "style:airy-glass",
            "GPUI 合成毛玻璃工作台": "style:airy-glass",
            "GPUI 轻盈毛玻璃设置页": "style:airy-glass",
            "Tauri frosted workbench": "style:native-glass",
            "GPUI 玻璃工作台": "style:native-glass",
            "GPUI 磨砂工作台": "style:native-glass",
            "Windows 桌面应用想用原生毛玻璃，弹窗和右键菜单也要稳": "style:native-glass",
            "Windows 11 Mica 工作台": "style:native-glass",
            "No HyperGlass, use Mica on Windows 11": "style:native-glass",
            "不要 HyperGlass，GPUI 普通毛玻璃即可": "style:native-glass",
            "GPUI 毛玻璃，但不要合成玻璃": "style:native-glass",
            "GPUI glassmorphism": "style:native-glass",
            "GPUI毛玻璃工作台": "style:native-glass",
            "桌面工作台用磨砂玻璃": "style:native-glass",
            "GPUI BI 毛玻璃工作台": "scene:bi",
            "经营分析 BI 看板": "scene:bi",
            "Web frosted glass workbench": "style:airy-glass",
            "Web iOS CSS glassmorphism backdrop filter messaging app": "style:glassmorphism",
            "毛玻璃工作台": "style:airy-glass",
            "GPUI 工作台": "theme:carnival",  # Existing hash tie for the fixed workbench root.
        }
        for text in ("", "A desktop Windows 11 Mica Acrylic macOS native desktop workbench"):
            signals = {"root": "workbench", "project": {"description": text}}
            for prompt, expected in cases.items():
                with self.subTest(prompt=prompt, description=text):
                    result = catalog.route(items, overlay, prompt=prompt, signals=signals)
                    self.assertEqual(result["picks"][0]["id"], expected)
            for prompt in ("GPUI 工作台不要毛玻璃", "不要 GPUI 毛玻璃工作台", "GPUI拒绝毛玻璃",
                           "GPUI 启动设置页面 不要玻璃", "GPUI 不要用任何毛玻璃",
                           "No frosted glass in GPUI", "GPUI without glass"):
                with self.subTest(negative=prompt):
                    result = catalog.route(items, overlay, prompt=prompt, signals=signals)
                    self.assertTrue(all("glass" not in p["cluster"] for p in result["picks"]))
        for prompt in ("纯Web毛玻璃工作台", "Web frosted glass workbench"):
            for desktop in ("gpui", "tauri", "nsh", "swift-appkit"):
                with self.subTest(web=prompt, desktop=desktop):
                    data = catalog.route(items, overlay, prompt=prompt, signals={"frameworks": [desktop]})
                    self.assertNotEqual(data["picks"][0]["id"], "style:native-glass")
                    data = catalog.route(items, overlay, prompt="毛玻璃工作台", signals={"frameworks": [desktop]})
                    self.assertEqual(data["picks"][0]["id"], "style:native-glass")

    def test_gpui_requests_in_empty_and_minimal_projects(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "workbench"
            root.mkdir()
            for framework in ([], ["gpui"]):
                if framework:
                    (root / "Cargo.toml").write_text('[dependencies]\ngpui = "0.3.0"\n')
                signals = cli("signals", "--root", root)
                self.assertEqual(signals["frameworks"], framework)
                self.assertEqual(set(signals), {
                    "root", "project", "dependency_hints", "frameworks", "palette",
                    "fonts", "tailwind", "design_md", "notes",
                })
                expanded = cli("signals", "--root", root, "--prompt", "GPUI 毛玻璃工作台")
                self.assertEqual(set(expanded.pop("prompt")), {"text", "genre", "genre_hits"})
                self.assertEqual(expanded, signals)
                for prompt in ("GPUI 毛玻璃工作台", "GPUI frosted glass workbench"):
                    with self.subTest(framework=framework, prompt=prompt):
                        data = cli("route", "--root", root, "--prompt", prompt, "--format", "json")
                        self.assertEqual(data["picks"][0]["id"], "style:native-glass")
                        self.assertEqual(data["confidence"], "high")
