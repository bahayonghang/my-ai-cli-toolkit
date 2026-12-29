#!/usr/bin/env python3
"""Tests for design-atlas routing: overlay, signals, scoring, picks, and the CLI."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
CATALOG = SKILL_ROOT / "assets" / "catalog"
CLI = SKILL_ROOT / "scripts" / "design_catalog.py"
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

import design_catalog as dc  # noqa: E402

# (prompt, acceptable top-1 ids). Half Chinese, half English.
FIXTURES: list[tuple[str, set[str]]] = [
    ("经营分析 BI 看板", {"scene:bi"}),
    ("CLI 工具官网", {"theme:terminal", "theme:cobalt", "style:mono"}),
    ("精酿啤酒厂官网", {"theme:hedgerow", "theme:vellum", "theme:solstice"}),
    ("儿童编程夏令营报名", {"theme:werkstatt", "theme:hum", "style:friendly"}),
    ("AI 语音合成 API", {"theme:lumen", "theme:cobalt", "theme:bloom", "theme:midnight"}),
    ("摄影师作品集网站", {"theme:darkroom", "theme:studio", "theme:atelier"}),
    ("家庭用药提醒小程序", {"theme:dose"}),
    ("独立咖啡烘焙店官网", {"theme:vellum", "theme:spore", "style:cafe"}),
    ("本地新闻周报网站", {"theme:newsprint", "theme:editorial"}),
    ("滑雪场门票与雪况查询", {"theme:piste"}),
    ("财务团队的对账与月结工具", {"theme:dusk", "theme:coral"}),
    ("地铁换乘时刻表", {"theme:wayfind"}),
    ("手绘风格的读书笔记分享站", {"style:sketch", "style:doodle"}),
    ("Landing page for a CLI tool", {"theme:terminal", "theme:cobalt", "style:mono"}),
    ("Website for a craft brewery", {"theme:hedgerow", "theme:vellum", "theme:solstice"}),
    (
        "Sign-up page for a kids coding summer camp",
        {
            "theme:werkstatt", "theme:hum", "style:friendly", "style:lingo",
            "style:claymorphism",
        },
    ),
    ("A medication reminder app for families and carers", {"theme:dose"}),
    ("Portfolio for a black and white film photographer", {"theme:darkroom"}),
    ("Developer docs for a database SDK", {"theme:cobalt"}),
    (
        "Gig listings and tickets for a live music venue",
        {"theme:overprint", "theme:pasteup", "theme:carnival", "theme:arcade"},
    ),
    ("Kiln temperature monitor for a ceramics studio", {"theme:kiln"}),
    ("Weekly fruit and veg box delivery", {"theme:squeeze", "theme:garden"}),
    ("Marathon training club with race results", {"theme:sport"}),
    ("Treasury payouts and reconciliation for finance teams", {"theme:dusk"}),
    ("Material samples library for interior architects", {"theme:terrazzo", "theme:blueprint"}),
    ("Business intelligence dashboard for sales KPIs", {"scene:bi"}),
    ("Launch page for a retro pixel arcade game", {"theme:arcade", "style:pacman", "style:sega"}),
]


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class RoutingBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = dc.load_index()
        cls.items = dc.enrich(cls.index)
        cls.overlay = dc.load_overlay()

    def route(self, prompt: str, **kwargs) -> dict:
        return dc.route(self.items, self.overlay, prompt=prompt, **kwargs)


class FixtureRoutingTests(RoutingBase):
    def test_glass_requires_an_affirmative_surface_request(self) -> None:
        for prompt in (
            "GPUI 工作台 不想用玻璃", "GPUI 不要加毛玻璃", "GPUI 不要 Mica 或 Acrylic",
            "GPUI do not add frosted glass", "Do not add glass to this Windows desktop",
            "Windows without Mica or Acrylic", "GPUI 玻璃制品销售表",
            "Desktop inventory of glass bottles", "GPUI stained glass workshop",
            "GPUI 不想要毛玻璃", "GPUI 不启用毛玻璃", "Tauri 不需要任何原生毛玻璃",
            "Windows without Mica, Acrylic or glass", "Desktop without Mica Alt or Acrylic",
            "GPUI no Mica Alt or Acrylic", "No Mica Alt, Acrylic, or frosted glass on Windows",
            "桌面工作台不要使用 Mica Alt、Acrylic 和毛玻璃", "Windows 不要磨砂玻璃或亚克力",
            "Desktop inventory of glass cups", "GPUI catalog of glass vases",
            "GPUI inventory of glass jars", "Desktop sales of glass beads",
            "GPUI 玻璃订单管理", "Windows 毛玻璃杯库存", "桌面玻璃商品卡片",
            "GPUI 不使用毛玻璃订单卡片",
        ):
            with self.subTest(prompt=prompt):
                result = self.route(prompt)
                self.assertFalse(any("glass" in p["cluster"] for p in result["picks"]))

    def test_glass_modifiers_apply_to_the_material(self) -> None:
        for prompt in (
            "GPUI 显式 Mica，轻盈的字体", "GPUI 轻盈的布局，用 Mica",
            "GPUI 不想用合成玻璃，改用 Mica", "GPUI 玻璃制品销售表，窗口使用毛玻璃",
            "Desktop glass bottles inventory with a Mica window",
            "Windows without Mica Alt, use Acrylic", "GPUI 不想要合成玻璃，但保留原生毛玻璃",
            "Desktop inventory of glass cups with a frosted glass sidebar",
            "GPUI glass navigation", "Desktop frosted glass over the sales table",
            "GPUI 使用毛玻璃订单卡片", "Tauri 使用磨砂玻璃库存面板",
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual(self.route(prompt)["picks"][0]["id"], "style:native-glass")
        for prompt in (
            "GPUI 轻盈的毛玻璃", "Desktop airy frosted glass", "GPUI 不要 Mica，用轻盈玻璃",
            "Windows 使用轻盈毛玻璃商品卡片", "GPUI 使用合成玻璃订单面板",
            "GPUI 使用轻盈的玻璃订单卡片", "GPUI 使用合成的 玻璃订单卡片",
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual(self.route(prompt)["picks"][0]["id"], "style:airy-glass")

    def test_material_words_in_project_prose_never_supply_intent(self) -> None:
        def picks(description):
            signals = {"root": "workbench", "project": {"description": description}}
            return self.route("GPUI 工作台", signals=signals)["picks"]

        for blurb in ("Win11 Mica Alt Acrylic", "轻盈毛玻璃", "native glass with HyperGlass"):
            with self.subTest(blurb=blurb):
                self.assertEqual(picks(blurb), picks(""))

    def test_fixture_count_and_language_split(self) -> None:
        self.assertGreaterEqual(len(FIXTURES), 24)
        chinese = sum(bool(dc.HAN.search(prompt)) for prompt, _ in FIXTURES)
        self.assertGreaterEqual(chinese, len(FIXTURES) // 2)

    def test_top_pick_is_acceptable(self) -> None:
        for prompt, accept in FIXTURES:
            with self.subTest(prompt=prompt):
                result = self.route(prompt)
                top = result["picks"][0]["id"]
                self.assertIn(top, accept, json.dumps(result["picks"], ensure_ascii=False))

    def test_scandinavian_requires_a_named_style_in_the_request(self) -> None:
        for prompt in (
            "Use a Scandinavian style", "Give the site a Scandinavian look", "Scandinavian",
            "Nordic", "用北欧风格", "用斯堪的纳维亚风格", "Apply style:scandinavian.",
        ):
            with self.subTest(prompt=prompt):
                self.assertEqual(self.route(prompt)["picks"][0]["id"], "style:scandinavian")

        signals = {"project": {"description": "A Nordic design and Scandinavian furniture collection"}}
        for prompt in ("简洁一点", "去 AI 味，保留品牌", "Browse Nordic ceramics", "zzqx"):
            with self.subTest(prompt=prompt):
                result = self.route(prompt, n=200, signals=signals)
                self.assertNotIn("style:scandinavian", [pick["id"] for pick in result["picks"]])

    def test_scandinavian_subjects_exclusions_and_comparisons_stay_out_of_automatic_picks(self) -> None:
        for prompt in (
            "Create a reading index about Nordic design history",
            "Build a catalog for a Nordic design museum",
            "做一个北欧设计史资料库",
            "不要北欧风格，保留现有品牌",
            "Avoid Scandinavian style. Make the account lookup simple.",
            "Do not use a Scandinavian style.",
            "Please avoid style:scandinavian.",
            "Compare the Nordic style with minimal before I choose.",
        ):
            with self.subTest(prompt=prompt):
                # Request all styles so an entry hidden until a later reroll also fails.
                proc = run("route", "--prompt", prompt, "--kind", "style", "--n", "200", "--format", "json")
                self.assertEqual(proc.returncode, 0, proc.stderr)
                picks = json.loads(proc.stdout)["picks"]
                self.assertFalse(any(pick["id"] == "style:scandinavian" for pick in picks))

    def test_scandinavian_name_does_not_set_genre_for_a_themes_only_route(self) -> None:
        self.assertNotIn("Nordic", self.route("Nordic", kinds=("theme",))["genre_hits"])

    def test_law_firm_routes_to_editorial_or_modern_minimal(self) -> None:
        for prompt in ("律所官网", "Website for a law firm"):
            with self.subTest(prompt=prompt):
                pick = self.route(prompt)["picks"][0]
                record = next(
                    r for r in dc.routable(self.items, self.overlay) if r["id"] == pick["id"]
                )
                self.assertIn(record["genre"], {"editorial", "modern-minimal"})
                self.assertGreater(pick["parts"]["kw"], 0)

    def test_top_three_clusters_are_distinct(self) -> None:
        for prompt, _ in FIXTURES:
            with self.subTest(prompt=prompt):
                picks = self.route(prompt)["picks"]
                self.assertEqual(len(picks), 3)
                clusters = [p["cluster"] for p in picks]
                self.assertEqual(len(set(clusters)), 3, clusters)

    def test_ink_paper_routes_top_for_paper_ink_and_flexoki_queries(self) -> None:
        for prompt in (
            "纸墨工作台 知识库文档站",
            "Flexoki 暖纸印墨阅读工作台",
            "Ink and paper Flexoki knowledge base workbench",
            "Warm paper semantic ink handbook with restrained palette",
        ):
            with self.subTest(prompt=prompt):
                result = self.route(prompt)
                self.assertEqual(
                    result["picks"][0]["id"],
                    "style:ink-paper",
                    json.dumps(result["picks"], ensure_ascii=False),
                )

    def test_native_glass_partitions_cleanly_from_web_glass_and_bi(self) -> None:
        cases = (
            ("Windows 11 Mica Acrylic native desktop glass workbench settings", "style:native-glass"),
            ("HyperGlass desktop workbench with OLED black and system backdrop", "style:native-glass"),
            ("macOS Liquid Glass native desktop workbench settings pane", "style:native-glass"),
            ("桌面毛玻璃设置页 原生桌面工作台 云母 亚克力", "style:native-glass"),
            ("轻盈毛玻璃 渐变底场 径向光斑 审核队列工作台", "style:airy-glass"),
            ("Web frosted synthesized glass tinted blob review queue workbench", "style:airy-glass"),
            ("Web iOS CSS glassmorphism backdrop filter messaging app", "style:glassmorphism"),
            ("经营分析 BI 数据看板", "scene:bi"),
        )
        for prompt, expected_id in cases:
            with self.subTest(prompt=prompt, expected=expected_id):
                result = self.route(prompt)
                picks = result["picks"]
                self.assertEqual(
                    picks[0]["id"],
                    expected_id,
                    json.dumps(picks, ensure_ascii=False),
                )
                clusters = [p["cluster"] for p in picks]
                self.assertEqual(len(set(clusters)), len(picks), clusters)


class DeterminismTests(RoutingBase):
    def test_same_input_same_json(self) -> None:
        for prompt in ("精酿啤酒厂官网", "Developer docs for a database SDK", "随便做个页面"):
            first = run("route", "--prompt", prompt, "--format", "json")
            second = run("route", "--prompt", prompt, "--format", "json")
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(first.stdout, second.stdout)

    def test_reroll_changes_top_pick(self) -> None:
        for prompt, _ in FIXTURES[:6]:
            with self.subTest(prompt=prompt):
                zero = self.route(prompt, reroll=0)["picks"]
                one = self.route(prompt, reroll=1)["picks"]
                self.assertNotEqual(zero[0]["id"], one[0]["id"])
                self.assertFalse({p["id"] for p in zero} & {p["id"] for p in one})

    def test_no_hit_falls_back_by_genre_with_low_confidence(self) -> None:
        proc = run("route", "--prompt", "zzqx", "--format", "json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        result = json.loads(proc.stdout)
        self.assertEqual(result["confidence"], "low")
        self.assertEqual(result["genre"], "editorial")
        self.assertEqual(len(result["picks"]), 3)
        self.assertTrue(all(p["parts"]["kw"] == 0 for p in result["picks"]))

    def test_empty_routable_set_exits_1(self) -> None:
        proc = run("route", "--prompt", "x", "--kind", "scene", "--reroll", "1")
        self.assertEqual(proc.returncode, 1)
        self.assertIn("nothing routable", proc.stderr)

    def test_bad_args_exit_2(self) -> None:
        self.assertEqual(run("route", "--prompt", "x", "--n", "0").returncode, 2)
        self.assertEqual(run("route", "--prompt", "x", "--reroll", "-1").returncode, 2)
        self.assertEqual(run("route", "--prompt", "x", "--kind", "nope").returncode, 2)
        self.assertEqual(run("route").returncode, 2)
        self.assertEqual(
            run("route", "--prompt", "x", "--root", str(SKILL_ROOT / "missing")).returncode, 2
        )
        self.assertEqual(run("signals", "--root", str(SKILL_ROOT / "missing")).returncode, 2)

    def test_brands_only_with_flag(self) -> None:
        plain = self.route("in the style of linear")
        self.assertFalse(any(p["kind"] == "brand" for p in plain["picks"]))
        with_brands = self.route("in the style of linear", include_brands=True)
        self.assertEqual(with_brands["picks"][0]["id"], "brand:linear.app")

    def test_superseded_entries_are_not_routable(self) -> None:
        ids = {r["id"] for r in dc.routable(self.items, self.overlay)}
        self.assertNotIn("style:riso", ids)
        self.assertIn("theme:riso", ids)

    def test_text_output_names_next_apply(self) -> None:
        proc = run("route", "--prompt", "经营分析 BI 看板")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(proc.stdout.startswith("route: confidence high"))
        self.assertIn("1. scene:bi", proc.stdout)
        self.assertIn("next: apply scene:bi --root", proc.stdout)


class TextTests(unittest.TestCase):
    def test_stem_matches_hallmark(self) -> None:
        self.assertEqual(dc.stem("breweries"), "brewerie")
        self.assertEqual(dc.stem("running"), "runn")
        self.assertEqual(dc.stem("glass"), "glass")
        self.assertEqual(dc.stem("tickets"), "ticket")
        self.assertEqual(dc.stem("red"), "red")

    def test_stopwords_and_short_tokens(self) -> None:
        self.assertEqual(dc.tokens("Build a website for my AI app"), ["ai"])

    def test_genre_inference(self) -> None:
        self.assertEqual(dc.infer_genre("AI 语音合成 API", "", [])[0], "atmospheric")
        self.assertEqual(dc.infer_genre("儿童编程夏令营", "", [])[0], "playful")
        self.assertEqual(dc.infer_genre("精酿啤酒厂", "", [])[0], "editorial")
        self.assertEqual(dc.infer_genre("something", "", []), ("editorial", []))
        self.assertEqual(dc.infer_genre("", "", []), (None, []))
        self.assertEqual(dc.infer_genre("", "", ["dashboard"])[0], "modern-minimal")

    def test_parse_color_and_band(self) -> None:
        self.assertEqual(dc.paper_band(dc.parse_color("#0b0d12")[0]), "dark")
        self.assertEqual(dc.paper_band(dc.parse_color("#ffffff")[0]), "light")
        self.assertEqual(dc.paper_band(dc.parse_color("oklch(97% 0.01 86)")[0]), "light")
        self.assertEqual(dc.paper_band(dc.parse_color("oklch(0.24 0.03 158)")[0]), "dark")
        self.assertEqual(dc.paper_band(dc.parse_color("rgb(192, 192, 192)")[0]), "mid")
        self.assertEqual(dc.paper_band(dc.parse_color("0 0% 100%")[0]), "light")
        self.assertIsNone(dc.parse_color("var(--x)"))


def make_project(root: Path, *, css: str | None = None, package: dict | None = None) -> None:
    if package is not None:
        (root / "package.json").write_text(json.dumps(package), encoding="utf-8")
    if css is not None:
        (root / "src").mkdir()
        (root / "src" / "globals.css").write_text(css, encoding="utf-8")


DARK_CSS = """
:root {
  --color-bg: #0b0d12;
  --color-ink: #e8e8e8;
  --color-accent: oklch(0.7 0.15 60);
  --font-display: "Space Grotesk", sans-serif;
}
.dark { --color-bg: #ffffff; }
"""


class SignalTests(RoutingBase):
    def test_signals_reads_project_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(
                root,
                css=DARK_CSS,
                package={
                    "name": "acme-ops",
                    "description": "Operations console",
                    "keywords": ["observability"],
                    "dependencies": {"next": "15", "recharts": "2", "tailwindcss": "4"},
                },
            )
            (root / "README.md").write_text("# Acme\n" + "x" * 9000, encoding="utf-8")
            (root / "pyproject.toml").write_text("not = [valid", encoding="utf-8")
            before = sorted(p.as_posix() for p in root.rglob("*"))
            proc = run("signals", "--root", str(root), "--prompt", "看板")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            self.assertEqual(before, sorted(p.as_posix() for p in root.rglob("*")))
            data = json.loads(proc.stdout)
            self.assertEqual(data["project"]["name"], "acme-ops")
            self.assertEqual(data["dependency_hints"], ["dashboard"])
            self.assertEqual(data["frameworks"], ["next"])
            self.assertTrue(data["tailwind"])
            self.assertEqual(data["palette"]["band"], "dark")
            self.assertEqual(data["palette"]["paper_var"], "--color-bg")
            self.assertEqual(data["palette"]["accent_var"], "--color-accent")
            self.assertEqual(data["palette"]["accent_hue"], 60)
            self.assertEqual(len(data["project"]["readme"]), 4096)
            self.assertIsNone(data["design_md"])
            self.assertTrue(any(n.startswith("pyproject.toml skipped") for n in data["notes"]))
            self.assertEqual(data["prompt"]["genre"], "modern-minimal")

    def test_empty_project_notes_missing_sources(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "design.md").write_text("x", encoding="utf-8")
            data = dc.collect_signals(Path(tmp))
            self.assertIn("package.json not found", data["notes"])
            self.assertIn("no CSS token layer found", data["notes"])
            self.assertIsNone(data["palette"])
            self.assertTrue(data["design_md"].endswith("design.md"))

    def test_js_project_output_is_unchanged_by_cargo_support(self) -> None:
        # Literal captured from the script as it was before it read Cargo dependency tables.
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(
                root,
                package={
                    "name": "shop",
                    "description": "Storefront",
                    "keywords": ["retail"],
                    "dependencies": {"astro": "5", "react": "19"},
                    "devDependencies": {"vite": "6"},
                },
            )
            (root / "README.md").write_text("# Shop\n", encoding="utf-8", newline="\n")
            data = dc.collect_signals(root)
        self.assertEqual(
            data,
            {
                "root": str(root),
                "project": {
                    "name": "shop",
                    "description": "Storefront",
                    "keywords": ["retail"],
                    "readme": "# Shop\n",
                },
                "dependency_hints": [],
                "frameworks": ["vite", "astro", "react"],
                "palette": None,
                "fonts": [],
                "tailwind": False,
                "design_md": None,
                "notes": ["no CSS token layer found"],
            },
        )

    def test_dark_tokens_raise_dark_entries(self) -> None:
        prompt = "observability and monitoring for developers"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root, css=DARK_CSS)
            signals = dc.collect_signals(root)
        plain = dc.route(self.items, self.overlay, prompt=prompt, n=200)
        dark = dc.route(self.items, self.overlay, prompt=prompt, signals=signals, n=200)
        before = {p["id"]: p for p in plain["picks"]}
        after = {p["id"]: p for p in dark["picks"]}
        for entry_id, pick in after.items():
            delta = pick["score"] - before[entry_id]["score"]
            self.assertEqual(delta, 1 if pick["paper"] == "dark" else 0, entry_id)
        self.assertEqual(after["theme:console"]["parts"]["palette"], 1)
        self.assertEqual(dark["picks"][0]["paper"], "dark")
        self.assertIn("palette:dark", dark["signals_used"])

    def test_recharts_with_empty_prompt_routes_to_dashboard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root, package={"name": "x", "dependencies": {"recharts": "2"}})
            proc = run("route", "--prompt", "", "--root", str(root), "--format", "json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        result = json.loads(proc.stdout)
        top = result["picks"][0]
        dashboard_words = set(dc.DEP_HINTS["dashboard"][1])
        record = next(r for r in dc.routable(self.items, self.overlay) if r["id"] == top["id"])
        self.assertTrue(dashboard_words & set(record["keywords_en"]), top["id"])
        self.assertEqual(top["parts"]["deps"], 1)
        self.assertIn("dependency:dashboard", result["signals_used"])


def make_cargo_project(root: Path, manifest: str, *, children: dict[str, str] | None = None) -> None:
    (root / "Cargo.toml").write_text(manifest, encoding="utf-8")
    for name, child in (children or {}).items():
        (root / name).mkdir()
        (root / name / "Cargo.toml").write_text(child, encoding="utf-8")


GPUI_GIT = """
[package]
name = "desk"
version = "0.1.0"

[dependencies]
anyhow = "1"
gpui = { git = "https://github.com/zed-industries/zed", rev = "322cd509" }
"""


GPUI_WORKSPACE_PATH = """
[workspace]
members = ["crates/app"]

[workspace.dependencies]
gpui = { path = "vendor/gpui" }
serde = "1"
"""


GPUI_TARGET = """
[package]
name = "desk"
version = "0.1.0"

[dependencies]
anyhow = "1"

[target.'cfg(windows)'.dependencies]
gpui = "0.2"

[target.'cfg(unix)'.dependencies]
libc = "0.2"
"""


GPUI_RENAMED = """
[package]
name = "desk"
version = "0.1.0"

[dependencies]
ui = { package = "gpui", version = "0.2" }
"""


GPUI_COMPONENT = """
[package]
name = "desk"
version = "0.1.0"

[dependencies]
gpui-component = "0.7"
"""


WORKSPACE_WITHOUT_GPUI = """
[workspace]
members = ["cli", "desktop"]

[workspace.dependencies]
anyhow = "1"
"""


class CargoSignalTests(unittest.TestCase):
    def signals(self, manifest: str, **kwargs) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            make_cargo_project(Path(tmp), manifest, **kwargs)
            return dc.collect_signals(Path(tmp))

    def test_git_dependency_on_gpui_is_reported(self) -> None:
        self.assertEqual(self.signals(GPUI_GIT)["frameworks"], ["gpui"])

    def test_workspace_path_dependency_is_reported(self) -> None:
        self.assertEqual(self.signals(GPUI_WORKSPACE_PATH)["frameworks"], ["gpui"])

    def test_target_specific_dependency_is_reported(self) -> None:
        self.assertEqual(self.signals(GPUI_TARGET)["frameworks"], ["gpui"])

    def test_renamed_dependency_is_reported_by_its_package(self) -> None:
        self.assertEqual(self.signals(GPUI_RENAMED)["frameworks"], ["gpui"])

    def test_gpui_component_reports_gpui_and_gpui_kit(self) -> None:
        self.assertEqual(self.signals(GPUI_COMPONENT)["frameworks"], ["gpui", "gpui-kit"])

    def test_every_published_gpui_package_name_is_recognised(self) -> None:
        # Names as published on crates.io, checked 2026-11-16: gpui-pre is the Zed
        # snapshot gpui-kit 0.7.3 pins, gpui-fast its optional renderer, gpui-ce the
        # community fork (package name in gpui-ce/gpui-ce crates/gpui/Cargo.toml).
        cases = {
            'gpui-kit = "0.7"': ["gpui", "gpui-kit"],
            'gpui-pre = "=0.3.9"': ["gpui"],
            'gpui = { package = "gpui-pre", version = "=0.3.9" }': ["gpui"],
            'gpui-fast = "0.1.7"': ["gpui"],
            'gpui-ce = "0.3"': ["gpui"],
            'gpui = { package = "gpui-ce", version = "0.3" }': ["gpui"],
            'ui = { package = "gpui-ce", version = "0.3" }': ["gpui"],
            'gpui = "0.2"\ngpui-component = "0.7"': ["gpui", "gpui-kit"],
            'gpui-component = "0.7"\ngpui = "0.2"': ["gpui", "gpui-kit"],
        }
        for line, expected in cases.items():
            with self.subTest(dependency=line):
                manifest = f'[package]\nname = "desk"\n\n[dependencies]\n{line}\n'
                self.assertEqual(self.signals(manifest)["frameworks"], expected)

    def test_other_cargo_dependencies_report_no_framework(self) -> None:
        manifest = (
            '[package]\nname = "cli"\n\n[dependencies]\nclap = "4"\n'
            'gpui-not-a-crate = "1"\nstripe = { package = "async-stripe", version = "0.39" }\n'
            '\n[dev-dependencies]\ngpui = "0.2"\n'
        )
        data = self.signals(manifest)
        self.assertEqual(data["frameworks"], [])
        self.assertEqual(data["dependency_hints"], [])
        self.assertIn("no CSS token layer found", data["notes"])

    def test_gpui_project_explains_where_tokens_live(self) -> None:
        for manifest in (GPUI_GIT, GPUI_WORKSPACE_PATH, GPUI_TARGET, GPUI_RENAMED, GPUI_COMPONENT):
            with self.subTest(manifest=manifest):
                notes = self.signals(manifest)["notes"]
                self.assertFalse([n for n in notes if "no CSS token layer found" in n], notes)
                hint = [n for n in notes if "Rust source" in n]
                self.assertEqual(len(hint), 1, notes)
                self.assertIn("--palette", hint[0])
                self.assertIn("--prompt", hint[0])

    def test_gpui_project_is_pointed_at_the_gpui_reference(self) -> None:
        for manifest in (GPUI_GIT, GPUI_WORKSPACE_PATH, GPUI_TARGET, GPUI_RENAMED, GPUI_COMPONENT):
            with self.subTest(manifest=manifest):
                notes = self.signals(manifest)["notes"]
                hint = [n for n in notes if "references/implementation-gpui.md" in n]
                self.assertEqual(len(hint), 1, notes)

    def test_gpui_reference_note_does_not_depend_on_a_missing_css_layer(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_cargo_project(root, GPUI_GIT)
            (root / "tokens.css").write_text(
                ":root { --background: #ffffff; --primary: #0e5caf; }", encoding="utf-8"
            )
            data = dc.collect_signals(root)
        self.assertIsNotNone(data["palette"])
        self.assertFalse([n for n in data["notes"] if "Rust source" in n], data["notes"])
        self.assertEqual(
            len([n for n in data["notes"] if "implementation-gpui.md" in n]), 1, data["notes"]
        )

    def test_child_crate_hint_does_not_name_the_gpui_reference(self) -> None:
        data = self.signals(WORKSPACE_WITHOUT_GPUI, children={"desktop": GPUI_GIT})
        self.assertFalse([n for n in data["notes"] if "implementation-gpui.md" in n], data["notes"])

    def test_gpui_in_a_child_crate_is_a_note_not_a_framework(self) -> None:
        data = self.signals(
            WORKSPACE_WITHOUT_GPUI,
            children={"desktop": GPUI_GIT, "cli": '[package]\nname = "cli"\n\n[dependencies]\nclap = "4"\n'},
        )
        self.assertEqual(data["frameworks"], [])
        hints = [n for n in data["notes"] if "--root" in n]
        self.assertEqual(len(hints), 1, data["notes"])
        self.assertIn("desktop/Cargo.toml", hints[0])
        self.assertNotIn("cli", hints[0])
        self.assertIn("no CSS token layer found", data["notes"])

    def test_child_hint_names_a_root_that_reports_gpui(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_cargo_project(root, WORKSPACE_WITHOUT_GPUI, children={"desktop": GPUI_GIT})
            hint = next(n for n in dc.collect_signals(root)["notes"] if "--root" in n)
            suggested = Path(hint.split("--root ", 1)[1].strip('"'))
            self.assertEqual(suggested, root / "desktop")
            self.assertEqual(dc.collect_signals(suggested)["frameworks"], ["gpui"])

    def test_child_crates_are_not_scanned_when_the_root_reports_gpui(self) -> None:
        data = self.signals(GPUI_WORKSPACE_PATH, children={"desktop": GPUI_GIT})
        self.assertEqual(data["frameworks"], ["gpui"])
        self.assertFalse([n for n in data["notes"] if "--root" in n], data["notes"])

    def test_child_scan_is_one_level_and_skips_tool_directories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_cargo_project(
                root, WORKSPACE_WITHOUT_GPUI, children={"target": GPUI_GIT, "vendor": GPUI_GIT}
            )
            (root / "apps" / "desktop").mkdir(parents=True)
            (root / "apps" / "desktop" / "Cargo.toml").write_text(GPUI_GIT, encoding="utf-8")
            data = dc.collect_signals(root)
        self.assertEqual(data["frameworks"], [])
        self.assertFalse([n for n in data["notes"] if "--root" in n], data["notes"])

    def test_child_crate_is_found_without_a_root_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_project(root, package={"name": "site", "dependencies": {"vite": "6"}})
            (root / "desktop").mkdir()
            (root / "desktop" / "Cargo.toml").write_text(GPUI_COMPONENT, encoding="utf-8")
            data = dc.collect_signals(root)
        self.assertEqual(data["frameworks"], ["vite"])
        self.assertEqual(len([n for n in data["notes"] if "desktop/Cargo.toml" in n and "--root" in n]), 1)

    def test_unreadable_child_manifest_is_a_note(self) -> None:
        data = self.signals(WORKSPACE_WITHOUT_GPUI, children={"broken": "not = [valid", "desktop": GPUI_GIT})
        self.assertTrue(any(n.startswith("broken/Cargo.toml skipped") for n in data["notes"]), data["notes"])
        self.assertEqual(len([n for n in data["notes"] if "--root" in n]), 1)

    def test_malformed_dependency_tables_are_ignored(self) -> None:
        manifest = '[package]\nname = "odd"\ndependencies = "gpui"\ntarget = ["gpui"]\nworkspace = "gpui"\n'
        self.assertEqual(self.signals(manifest)["frameworks"], [])

    def test_cli_keeps_its_keys_and_writes_nothing(self) -> None:
        keys = [
            "root", "project", "dependency_hints", "frameworks", "palette", "fonts",
            "tailwind", "design_md", "notes",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            make_cargo_project(root, WORKSPACE_WITHOUT_GPUI, children={"desktop": GPUI_COMPONENT})
            before = {p.as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
            outer = run("signals", "--root", str(root))
            inner = run("signals", "--root", str(root / "desktop"))
            after = {p.as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}
        self.assertEqual((outer.returncode, inner.returncode), (0, 0), outer.stderr + inner.stderr)
        self.assertEqual(before, after)
        self.assertEqual(list(json.loads(outer.stdout)), keys)
        self.assertEqual(list(json.loads(inner.stdout)), keys)
        self.assertEqual(json.loads(outer.stdout)["frameworks"], [])
        self.assertEqual(json.loads(inner.stdout)["frameworks"], ["gpui", "gpui-kit"])
        self.assertEqual(json.loads(inner.stdout)["project"]["name"], "desk")

    def test_workspace_members_union_with_one_level_scan_and_deterministic_order(self) -> None:
        manifest = (
            '[workspace]\n'
            'members = ["crates/desktop-ui", "packages/*", "desktop"]\n\n'
            '[workspace.dependencies]\n'
            'anyhow = "1"\n'
        )
        gpui_pre = '[package]\nname = "preview"\n\n[dependencies]\ngpui-pre = "=0.3.15"\n'
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Cargo.toml").write_text(manifest, encoding="utf-8")
            files = {
                "crates/desktop-ui/Cargo.toml": GPUI_COMPONENT,
                "packages/shell/Cargo.toml": gpui_pre,
                "packages/core/Cargo.toml": '[package]\nname = "core"\n\n[dependencies]\nanyhow = "1"\n',
                "desktop/Cargo.toml": GPUI_GIT,
                "extra-ui/Cargo.toml": GPUI_GIT,
                "broken/Cargo.toml": "not = [valid",
                "apps/unlisted/Cargo.toml": GPUI_GIT,
            }
            for rel, content in files.items():
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            data = dc.collect_signals(root)
        self.assertEqual(data["frameworks"], [])
        self.assertFalse([n for n in data["notes"] if "implementation-gpui" in n], data["notes"])
        self.assertTrue(any(n.startswith("broken/Cargo.toml skipped") for n in data["notes"]), data["notes"])
        hints = [n for n in data["notes"] if "--root" in n]
        self.assertEqual(
            [h.split("found in ", 1)[1].split(" but ", 1)[0] for h in hints],
            [
                "crates/desktop-ui/Cargo.toml",
                "desktop/Cargo.toml",
                "extra-ui/Cargo.toml",
                "packages/shell/Cargo.toml",
            ],
            hints,
        )
        for rel_dir, hint in zip(
            ("crates/desktop-ui", "desktop", "extra-ui", "packages/shell"),
            hints,
        ):
            suggested = Path(hint.split("--root ", 1)[1].strip('"'))
            self.assertEqual(suggested, root / rel_dir)

    def test_workspace_exclude_skip_dirs_and_escape_patterns_are_not_scanned(self) -> None:
        with tempfile.TemporaryDirectory() as outer_tmp:
            outer = Path(outer_tmp)
            (outer / "outside").mkdir()
            (outer / "outside" / "Cargo.toml").write_text(GPUI_GIT, encoding="utf-8")
            root = outer / "repo"
            root.mkdir()
            manifest = (
                '[workspace]\n'
                'members = ["crates/*", "vendor/*", "target/*", "../outside", "/abs/path", "."]\n'
                'exclude = ["crates/ignored", "crates/exp-*", "legacy"]\n'
            )
            (root / "Cargo.toml").write_text(manifest, encoding="utf-8")
            files = {
                "crates/active/Cargo.toml": GPUI_GIT,
                "crates/ignored/Cargo.toml": GPUI_GIT,
                "crates/exp-demo/Cargo.toml": GPUI_GIT,
                "legacy/Cargo.toml": GPUI_GIT,
                "vendor/gpui-fork/Cargo.toml": GPUI_GIT,
                "target/debug-ui/Cargo.toml": GPUI_GIT,
                "ref/sample/Cargo.toml": GPUI_GIT,
            }
            for rel, content in files.items():
                path = root / rel
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
            data = dc.collect_signals(root)
        self.assertEqual(data["frameworks"], [])
        hints = [n for n in data["notes"] if "--root" in n]
        self.assertEqual(len(hints), 1, data["notes"])
        self.assertIn("crates/active/Cargo.toml", hints[0])

    def test_gpui_kit_emits_single_source_theme_note_without_repeating_gpui_spec_path(self) -> None:
        cases = (
            '[package]\nname = "desk"\n\n[dependencies]\ngpui-kit = "0.12"\n',
            '[package]\nname = "desk"\n\n[dependencies]\ngpui-component = "0.12"\n',
            '[package]\nname = "desk"\n\n[dependencies]\nkit = { package = "gpui-kit", version = "0.12" }\n',
        )
        for manifest in cases:
            with self.subTest(manifest=manifest):
                data = self.signals(manifest)
                self.assertEqual(data["frameworks"], ["gpui", "gpui-kit"])
                notes = data["notes"]
                self.assertEqual(
                    len([n for n in notes if "references/implementation-gpui.md" in n]), 1, notes
                )
                self.assertEqual(
                    len([n for n in notes if "implementation-gpui" in n]), 1, notes
                )
                kit_notes = [n for n in notes if "gpui-kit" in n]
                self.assertEqual(len(kit_notes), 1, notes)
                self.assertIn("single-source", kit_notes[0].lower())
                self.assertIn("theme", kit_notes[0].lower())
                self.assertNotIn("implementation-gpui", kit_notes[0])
                self.assertNotIn("--root", kit_notes[0])

    def test_plain_gpui_and_non_gpui_do_not_emit_gpui_kit_note(self) -> None:
        cases = (
            GPUI_GIT,
            '[package]\nname = "desk"\n\n[dependencies]\ngpui-pre = "=0.3.15"\n',
            '[package]\nname = "desk"\n\n[dependencies]\ngpui-ce = "0.3"\n',
            '[package]\nname = "desk"\n\n[dependencies]\ntauri = "2"\n',
            '[package]\nname = "cli"\n\n[dependencies]\nclap = "4"\n',
        )
        for manifest in cases:
            with self.subTest(manifest=manifest):
                notes = self.signals(manifest)["notes"]
                self.assertFalse([n for n in notes if "gpui-kit" in n], notes)

    def test_root_patch_tables_trigger_vendored_gpui_warning(self) -> None:
        cases = (
            '[package]\nname = "desk"\n\n[dependencies]\ngpui-kit = "0.12"\n\n'
            '[patch.crates-io]\ngpui-pre = { path = "vendor/gpui" }\n',
            '[package]\nname = "desk"\n\n[dependencies]\ngpui-kit = "0.12"\n\n'
            '[patch.crates-io]\ngpui-pre = { git = "https://example.com/fork/gpui", rev = "abc1234" }\n',
            '[package]\nname = "desk"\n\n[dependencies]\ngpui = "0.2"\n\n'
            '[patch.crates-io]\ngpui = "0.2.9"\n',
            '[package]\nname = "desk"\n\n[dependencies]\ngpui-kit = "0.12"\n\n'
            '[patch.crates-io]\nforked = { package = "gpui-pre", path = "vendor/gpui" }\n',
            '[package]\nname = "desk"\n\n[dependencies]\ngpui = { git = "https://github.com/zed-industries/zed" }\n\n'
            '[patch."https://github.com/zed-industries/zed"]\ngpui = { path = "vendor/gpui" }\n',
            '[workspace]\nmembers = ["crates/*"]\n\n'
            '[patch.crates-io]\ngpui-pre = { path = "vendor/gpui" }\n',
        )
        for manifest in cases:
            with self.subTest(manifest=manifest):
                notes = self.signals(manifest)["notes"]
                warnings = [n for n in notes if "cargo metadata" in n]
                self.assertEqual(len(warnings), 1, notes)
                self.assertIn("vendored/patched", warnings[0].lower())
                self.assertNotIn("implementation-gpui", warnings[0])
                self.assertNotIn("--root", warnings[0])
                self.assertNotIn("Rust source", warnings[0])

    def test_root_local_path_dependencies_trigger_vendored_gpui_warning(self) -> None:
        cases = (
            '[package]\nname = "desk"\n\n[dependencies]\ngpui = { path = "vendor/gpui" }\n',
            '[package]\nname = "desk"\n\n[dependencies]\nui = { package = "gpui-pre", path = "vendor/gpui" }\n',
            GPUI_WORKSPACE_PATH,
            '[package]\nname = "desk"\n\n[target.\'cfg(windows)\'.dependencies]\n'
            'gpui = { path = "vendor/gpui" }\n',
            '[package]\nname = "desk"\n\n[dependencies]\ngpui-kit = { path = "vendor/gpui-kit" }\n',
            '[package]\nname = "desk"\n\n[dependencies]\ngpui = { path = "vendor/gpui" }\n\n'
            '[patch.crates-io]\ngpui = { path = "vendor/gpui" }\n',
        )
        for manifest in cases:
            with self.subTest(manifest=manifest):
                data = self.signals(manifest)
                notes = data["notes"]
                warnings = [n for n in notes if "cargo metadata" in n]
                self.assertEqual(len(warnings), 1, notes)
                self.assertEqual(
                    len([n for n in notes if "references/implementation-gpui.md" in n]), 1, notes
                )

    def test_ordinary_registry_git_dev_and_cargo_config_do_not_trigger_vendored_warning(self) -> None:
        cases = (
            GPUI_GIT,
            GPUI_TARGET,
            GPUI_RENAMED,
            GPUI_COMPONENT,
            '[workspace]\nmembers = ["crates/app"]\n\n[workspace.dependencies]\n'
            'gpui = { git = "https://github.com/zed-industries/zed", rev = "322cd509" }\n',
            '[package]\nname = "cli"\n\n[dependencies]\nclap = "4"\n\n'
            '[dev-dependencies]\ngpui = { path = "vendor/gpui" }\n',
            '[package]\nname = "desk"\n\n[dependencies]\ngpui = "0.2"\n\n'
            '[patch.crates-io]\nserde = { path = "vendor/serde" }\n',
            '[package]\nname = "tauri-app"\n\n[dependencies]\ntauri = { path = "vendor/tauri" }\n\n'
            '[patch.crates-io]\ntauri = { path = "vendor/tauri" }\n',
            '[package]\nname = "odd"\npatch = "gpui"\n',
        )
        for manifest in cases:
            with self.subTest(manifest=manifest):
                notes = self.signals(manifest)["notes"]
                self.assertFalse([n for n in notes if "cargo metadata" in n], notes)

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Cargo.toml").write_text(
                '[package]\nname = "desk"\n\n[dependencies]\ngpui = "0.2"\n',
                encoding="utf-8",
            )
            (root / ".cargo").mkdir()
            (root / ".cargo" / "config.toml").write_text(
                '[patch.crates-io]\ngpui = { path = "vendor/gpui" }\n',
                encoding="utf-8",
            )
            notes = dc.collect_signals(root)["notes"]
            self.assertFalse([n for n in notes if "cargo metadata" in n], notes)

    def test_member_root_inherits_enclosing_workspace_patch_and_path_warnings(self) -> None:
        keys = [
            "root", "project", "dependency_hints", "frameworks", "palette", "fonts",
            "tailwind", "design_md", "notes",
        ]
        for patch_line in (
            'gpui-pre = { path = "vendor/gpui" }',
            'gpui-pre = { git = "https://example.com/fork/gpui", rev = "abc1234" }',
        ):
            with self.subTest(patch_line=patch_line), tempfile.TemporaryDirectory() as tmp:
                ws = Path(tmp)
                (ws / "Cargo.toml").write_text(
                    '[workspace]\nmembers = ["crates/*"]\nexclude = ["crates/excluded"]\n\n'
                    f'[patch.crates-io]\n{patch_line}\n',
                    encoding="utf-8",
                )
                files = {
                    "crates/desktop-ui/Cargo.toml": (
                        '[package]\nname = "desktop-ui"\nversion = "0.1.0"\n\n'
                        '[dependencies]\ngpui-kit = "0.12"\n'
                    ),
                    "crates/cli/Cargo.toml": (
                        '[package]\nname = "cli"\nversion = "0.1.0"\n\n[dependencies]\nclap = "4"\n'
                    ),
                    "crates/excluded/Cargo.toml": (
                        '[package]\nname = "excluded"\n\n[dependencies]\ngpui = "0.2"\n'
                    ),
                    "crates/own-ws/Cargo.toml": (
                        '[workspace]\nmembers = []\n\n[package]\nname = "own-ws"\n\n'
                        '[dependencies]\ngpui = "0.2"\n'
                    ),
                    "standalone/app/Cargo.toml": (
                        '[package]\nname = "standalone"\n\n[dependencies]\ngpui = "0.2"\n'
                    ),
                }
                for rel, content in files.items():
                    path = ws / rel
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(content, encoding="utf-8")

                before = {p.as_posix(): p.read_bytes() for p in ws.rglob("*") if p.is_file()}
                ws_proc = run("signals", "--root", str(ws))
                ui_proc = run("signals", "--root", str(ws / "crates" / "desktop-ui"))
                after = {p.as_posix(): p.read_bytes() for p in ws.rglob("*") if p.is_file()}

                self.assertEqual((ws_proc.returncode, ui_proc.returncode), (0, 0), ws_proc.stderr + ui_proc.stderr)
                self.assertEqual(before, after)
                ws_data = json.loads(ws_proc.stdout)
                ui_data = json.loads(ui_proc.stdout)
                self.assertEqual(list(ws_data), keys)
                self.assertEqual(list(ui_data), keys)

                self.assertEqual(ws_data["frameworks"], [])
                self.assertEqual(len([n for n in ws_data["notes"] if "cargo metadata" in n]), 1, ws_data["notes"])
                self.assertTrue(
                    any("crates/desktop-ui/Cargo.toml" in n and "--root" in n for n in ws_data["notes"]),
                    ws_data["notes"],
                )

                self.assertEqual(ui_data["frameworks"], ["gpui", "gpui-kit"])
                self.assertEqual(len([n for n in ui_data["notes"] if "cargo metadata" in n]), 1, ui_data["notes"])
                self.assertEqual(len([n for n in ui_data["notes"] if "gpui-kit" in n]), 1, ui_data["notes"])
                self.assertEqual(
                    len([n for n in ui_data["notes"] if "references/implementation-gpui.md" in n]),
                    1,
                    ui_data["notes"],
                )

                # Sibling non-GPUI member does not receive a spurious GPUI warning.
                cli_data = dc.collect_signals(ws / "crates" / "cli")
                self.assertEqual(cli_data["frameworks"], [])
                self.assertFalse([n for n in cli_data["notes"] if "cargo metadata" in n], cli_data["notes"])
                self.assertFalse([n for n in cli_data["notes"] if "implementation-gpui" in n], cli_data["notes"])

                # Excluded, unlisted, and nested-[workspace] crates do not inherit outer patch.
                for isolated in ("crates/excluded", "crates/own-ws", "standalone/app"):
                    iso_data = dc.collect_signals(ws / isolated)
                    self.assertEqual(iso_data["frameworks"], ["gpui"])
                    self.assertFalse(
                        [n for n in iso_data["notes"] if "cargo metadata" in n],
                        (isolated, iso_data["notes"]),
                    )

        # Workspace [workspace.dependencies] local path is inherited by a GPUI member crate.
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            (ws / "Cargo.toml").write_text(GPUI_WORKSPACE_PATH, encoding="utf-8")
            app = ws / "crates" / "app"
            app.mkdir(parents=True)
            (app / "Cargo.toml").write_text(
                '[package]\nname = "app"\n\n[dependencies]\ngpui = { workspace = true }\n',
                encoding="utf-8",
            )
            app_data = dc.collect_signals(app)
            self.assertEqual(app_data["frameworks"], ["gpui"])
            self.assertEqual(len([n for n in app_data["notes"] if "cargo metadata" in n]), 1, app_data["notes"])

        # .cargo/config.toml at workspace root is never read when running in a member crate.
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            (ws / "Cargo.toml").write_text(
                '[workspace]\nmembers = ["crates/app"]\n',
                encoding="utf-8",
            )
            (ws / ".cargo").mkdir()
            (ws / ".cargo" / "config.toml").write_text(
                '[patch.crates-io]\ngpui-pre = { path = "vendor/gpui" }\n',
                encoding="utf-8",
            )
            app = ws / "crates" / "app"
            app.mkdir(parents=True)
            (app / "Cargo.toml").write_text(
                '[package]\nname = "app"\n\n[dependencies]\ngpui-kit = "0.12"\n',
                encoding="utf-8",
            )
            self.assertFalse([n for n in dc.collect_signals(ws)["notes"] if "cargo metadata" in n])
            self.assertFalse([n for n in dc.collect_signals(app)["notes"] if "cargo metadata" in n])

    def test_gpui_030_and_gpui_kit_100_detection(self) -> None:
        gpui_030 = self.signals('[package]\nname = "desk"\n\n[dependencies]\ngpui = "=0.3.0"\n')
        self.assertEqual(gpui_030["frameworks"], ["gpui"])
        self.assertEqual(
            len([n for n in gpui_030["notes"] if "references/implementation-gpui.md" in n]),
            1,
            gpui_030["notes"],
        )
        self.assertFalse([n for n in gpui_030["notes"] if "gpui-kit" in n], gpui_030["notes"])
        self.assertFalse([n for n in gpui_030["notes"] if "cargo metadata" in n], gpui_030["notes"])

        kit_100 = self.signals('[package]\nname = "desk"\n\n[dependencies]\ngpui-kit = "1.0.0"\n')
        self.assertEqual(kit_100["frameworks"], ["gpui", "gpui-kit"])
        self.assertEqual(
            len([n for n in kit_100["notes"] if "references/implementation-gpui.md" in n]),
            1,
            kit_100["notes"],
        )
        kit_notes = [n for n in kit_100["notes"] if "gpui-kit" in n]
        self.assertEqual(len(kit_notes), 1, kit_100["notes"])
        self.assertIn("single-source", kit_notes[0].lower())
        self.assertIn("theme", kit_notes[0].lower())
        self.assertNotIn("implementation-gpui", kit_notes[0])
        self.assertFalse([n for n in kit_100["notes"] if "cargo metadata" in n], kit_100["notes"])

        with_platform = self.signals(
            '[package]\nname = "desk"\n\n[dependencies]\ngpui = "=0.3.0"\ngpui_platform = "=0.3.0"\n'
        )
        self.assertEqual(with_platform["frameworks"], ["gpui"])
        self.assertFalse(
            [n for n in with_platform["notes"] if "cargo metadata" in n],
            with_platform["notes"],
        )

    def test_split_gpui_crates_patch_and_local_path_trigger_vendored_warning(self) -> None:
        split_crates = (
            "gpui_platform",
            "gpui_platform_windows",
            "gpui_platform_macos",
            "gpui_platform_linux",
            "gpui_platform_apple",
            "gpui_platform_web",
            "gpui_renderer_d3d11",
            "gpui_renderer_metal",
            "gpui_renderer_wgpu",
            "gpui-fast-platform",
            "gpui-fast-web",
            "gpui-pre-macros",
        )
        for crate in split_crates:
            patch_manifest = (
                '[package]\nname = "desk"\n\n[dependencies]\ngpui = "=0.3.0"\n\n'
                f'[patch.crates-io]\n{crate} = {{ path = "vendor/{crate}" }}\n'
            )
            path_manifest = (
                '[package]\nname = "desk"\n\n[dependencies]\ngpui = "=0.3.0"\n'
                f'{crate} = {{ path = "vendor/{crate}" }}\n'
            )
            for label, manifest in (("patch", patch_manifest), ("path", path_manifest)):
                with self.subTest(crate=crate, mode=label):
                    data = self.signals(manifest)
                    self.assertEqual(data["frameworks"], ["gpui"])
                    warnings = [n for n in data["notes"] if "cargo metadata" in n]
                    self.assertEqual(len(warnings), 1, data["notes"])
                    self.assertIn("vendored/patched", warnings[0].lower())
                    self.assertIn("in Cargo.toml:", warnings[0])

        extra_cases = (
            (
                "patch-git",
                '[package]\nname = "desk"\n\n[dependencies]\ngpui = "=0.3.0"\n\n'
                '[patch.crates-io]\ngpui_renderer_d3d11 = { git = "https://example.com/fork/zed", rev = "abc1234" }\n',
                ["gpui"],
            ),
            (
                "patch-version-string",
                '[package]\nname = "desk"\n\n[dependencies]\ngpui = "=0.3.0"\n\n'
                '[patch.crates-io]\ngpui_platform_macos = "0.3.1"\n',
                ["gpui"],
            ),
            (
                "patch-renamed-package",
                '[package]\nname = "desk"\n\n[dependencies]\ngpui = "=0.3.0"\n\n'
                '[patch.crates-io]\nwin-plat = { package = "gpui_platform_windows", path = "vendor/win" }\n',
                ["gpui"],
            ),
            (
                "workspace-dependencies-path",
                '[workspace]\nmembers = ["crates/app"]\n\n[workspace.dependencies]\n'
                'gpui_renderer_metal = { path = "vendor/metal" }\n',
                [],
            ),
            (
                "target-dependencies-path",
                '[package]\nname = "desk"\n\n[dependencies]\ngpui = "=0.3.0"\n\n'
                '[target.\'cfg(windows)\'.dependencies]\n'
                'gpui_platform_windows = { path = "vendor/win" }\n',
                ["gpui"],
            ),
        )
        for label, manifest, expected_frameworks in extra_cases:
            with self.subTest(case=label):
                data = self.signals(manifest)
                self.assertEqual(data["frameworks"], expected_frameworks)
                warnings = [n for n in data["notes"] if "cargo metadata" in n]
                self.assertEqual(len(warnings), 1, data["notes"])
                self.assertIn("vendored/patched", warnings[0].lower())

        non_gpui_only_patch = self.signals(
            '[package]\nname = "helper"\n\n[dependencies]\nclap = "4"\n\n'
            '[patch.crates-io]\ngpui_platform_windows = { path = "vendor/win" }\n'
        )
        self.assertEqual(non_gpui_only_patch["frameworks"], [])
        self.assertFalse(
            [n for n in non_gpui_only_patch["notes"] if "implementation-gpui.md" in n],
            non_gpui_only_patch["notes"],
        )
        self.assertFalse(
            [n for n in non_gpui_only_patch["notes"] if "Rust source" in n],
            non_gpui_only_patch["notes"],
        )
        self.assertEqual(
            len([n for n in non_gpui_only_patch["notes"] if "cargo metadata" in n]),
            1,
            non_gpui_only_patch["notes"],
        )

    def test_member_root_inherits_split_crate_workspace_patch_and_path_warnings(self) -> None:
        ws_cases = (
            (
                "patch-gpui_platform_windows",
                '[workspace]\nmembers = ["crates/*"]\nexclude = ["crates/excluded"]\n\n'
                '[patch.crates-io]\ngpui_platform_windows = { path = "vendor/win" }\n',
            ),
            (
                "patch-gpui_renderer_d3d11",
                '[workspace]\nmembers = ["crates/*"]\nexclude = ["crates/excluded"]\n\n'
                '[patch.crates-io]\ngpui_renderer_d3d11 = { git = "https://example.com/fork/zed", rev = "abc1234" }\n',
            ),
            (
                "workspace-deps-gpui-fast-platform",
                '[workspace]\nmembers = ["crates/*"]\nexclude = ["crates/excluded"]\n\n'
                '[workspace.dependencies]\ngpui-fast-platform = { path = "vendor/gpui-fast-platform" }\n',
            ),
        )
        for label, ws_manifest in ws_cases:
            with self.subTest(case=label), tempfile.TemporaryDirectory() as tmp:
                ws = Path(tmp)
                (ws / "Cargo.toml").write_text(ws_manifest, encoding="utf-8")
                files = {
                    "crates/gpui-app/Cargo.toml": (
                        '[package]\nname = "gpui-app"\n\n[dependencies]\ngpui = "=0.3.0"\n'
                    ),
                    "crates/kit-app/Cargo.toml": (
                        '[package]\nname = "kit-app"\n\n[dependencies]\ngpui-kit = "1.0.0"\n'
                    ),
                    "crates/cli/Cargo.toml": (
                        '[package]\nname = "cli"\n\n[dependencies]\nclap = "4"\n'
                    ),
                    "crates/excluded/Cargo.toml": (
                        '[package]\nname = "excluded"\n\n[dependencies]\ngpui = "=0.3.0"\n'
                    ),
                    "crates/nested-ws/Cargo.toml": (
                        '[workspace]\nmembers = []\n\n[package]\nname = "nested-ws"\n\n'
                        '[dependencies]\ngpui = "=0.3.0"\n'
                    ),
                }
                for rel, content in files.items():
                    path = ws / rel
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(content, encoding="utf-8")

                for member, expected_fw in (
                    ("crates/gpui-app", ["gpui"]),
                    ("crates/kit-app", ["gpui", "gpui-kit"]),
                ):
                    data = dc.collect_signals(ws / member)
                    self.assertEqual(data["frameworks"], expected_fw)
                    warnings = [n for n in data["notes"] if "cargo metadata" in n]
                    self.assertEqual(len(warnings), 1, (member, data["notes"]))
                    self.assertIn("workspace Cargo.toml", warnings[0])

                cli_data = dc.collect_signals(ws / "crates" / "cli")
                self.assertEqual(cli_data["frameworks"], [])
                self.assertFalse(
                    [n for n in cli_data["notes"] if "cargo metadata" in n],
                    cli_data["notes"],
                )

                for isolated in ("crates/excluded", "crates/nested-ws"):
                    iso_data = dc.collect_signals(ws / isolated)
                    self.assertEqual(iso_data["frameworks"], ["gpui"])
                    self.assertFalse(
                        [n for n in iso_data["notes"] if "cargo metadata" in n],
                        (isolated, iso_data["notes"]),
                    )

    def test_split_gpui_crates_negative_cases_do_not_trigger_framework_or_warning(self) -> None:
        cases = (
            '[package]\nname = "helper"\n\n[dependencies]\ngpui_platform_windows = "=0.3.0"\n',
            '[package]\nname = "helper"\n\n[dependencies]\nclap = "4"\n\n'
            '[dev-dependencies]\ngpui_platform_windows = { path = "vendor/win" }\n',
            '[package]\nname = "helper"\n\n[dependencies]\nserde = { path = "vendor/serde" }\n\n'
            '[patch.crates-io]\nserde = { path = "vendor/serde" }\n',
            '[package]\nname = "tauri-app"\n\n[dependencies]\ntauri = { path = "vendor/tauri" }\n\n'
            '[patch.crates-io]\ntauri = { path = "vendor/tauri" }\n',
        )
        for manifest in cases:
            with self.subTest(manifest=manifest):
                data = self.signals(manifest)
                self.assertNotIn("gpui", data["frameworks"])
                self.assertFalse([n for n in data["notes"] if "cargo metadata" in n], data["notes"])


class OverlayTests(RoutingBase):
    def test_overlay_is_valid_and_matches_dedup(self) -> None:
        dedup = json.loads((CATALOG / "overlays" / "dedup.json").read_text(encoding="utf-8"))
        self.assertEqual(dc.validate_overlay(self.index, self.overlay, dedup), [])

    def test_every_routable_entry_has_a_cluster_and_genre(self) -> None:
        for record in dc.routable(self.items, self.overlay):
            self.assertIn(record["genre"], dc.GENRES, record["id"])
            self.assertTrue(record["cluster"], record["id"])
            self.assertTrue(record["keywords_en"], record["id"])

    def test_validator_catches_problems(self) -> None:
        dedup = json.loads((CATALOG / "overlays" / "dedup.json").read_text(encoding="utf-8"))
        broken = json.loads(json.dumps(self.overlay))
        del broken["entries"]["style:ant"]
        broken["entries"]["theme:arcade"]["cluster"] = "elsewhere"
        broken["entries"]["style:cafe"]["keywords_zh"].append("咖")
        broken["entries"]["style:bold"]["keywords_en"] = ["bold"]
        errors = "\n".join(dc.validate_overlay(self.index, broken, dedup))
        self.assertIn("style:ant: no overlay entry", errors)
        self.assertIn("theme:arcade: cluster elsewhere != dedup retro-arcade", errors)
        self.assertIn("needs 2+ Han characters", errors)
        self.assertIn("style:bold: 1 keywords_en", errors)

    def test_overlay_file_is_lf_utf8(self) -> None:
        raw = (CATALOG / "overlays" / "routing.json").read_bytes()
        self.assertNotIn(b"\r\n", raw)
        self.assertTrue(raw.endswith(b"\n"))
        for line in raw.decode("utf-8").splitlines():
            self.assertEqual(line, line.rstrip())


if __name__ == "__main__":
    unittest.main()
