"""Development and cloud references, using the independent checklist from #209."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import design_catalog  # noqa: E402


class DevelopmentCloudTests(unittest.TestCase):
    def cli(self, *args, code=0):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            actual = design_catalog.main(["systems", *args])
        self.assertEqual(actual, code, (args, err.getvalue()))
        if code:
            self.assertEqual(out.getvalue(), "")
            self.assertTrue(err.getvalue().strip())
        return out.getvalue()

    def records(self, *args):
        return json.loads(self.cli(*args, "--format", "json"))

    def test_existing_leafygreen_form_and_new_mongodb_feature_have_different_guidance(self):
        key = "system:mongodb-leafygreen"
        existing = self.records("search", "--scenario", "维护已有 LeafyGreen 表单")
        self.assertIn(key, {row["id"] for row in existing})
        row = next(item for item in existing if item["id"] == key)
        self.assertIn("已有", row["use"])
        self.assertIn("表单", row["use"])
        self.assertIn("不自动迁移", row["keep"])
        result = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "design_catalog.py"),
             "systems", "search", "--scenario", "选择新 MongoDB 功能规范"],
            stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for term in (key, "维护模式", "新 MongoDB", "Via"):
            self.assertIn(term, result.stdout)
        self.assertIn("Via", row["avoid"])
        self.assertIn("复核", row["avoid"])
        self.cli("search", "Via", code=1)
        self.cli("show", "MongoDB · Via", code=1)

    def compare_for_task(self, left, right, task, expectations):
        args = ("compare", left, right)
        rows = self.records(*args)
        self.assertEqual([row["name"] for row in rows], [left, right])
        text = self.cli(*args)
        for row, (keep, observe) in zip(rows, expectations):
            self.assertIn(task, row["use"])
            self.assertIn(keep, row["keep"])
            self.assertIn(observe, row["retest"])
            for field in ("keep", "limits", "retest"):
                self.assertIn(row[field], text)
        return rows

    def test_code_review_compares_the_comment_flow_with_component_states(self):
        primer, pajamas = self.compare_for_task(
            "Primer", "Pajamas", "代码评审", [("草稿", "失败"), ("权限", "禁用")]
        )
        self.assertIn("Product UI", primer["borrow"])
        self.assertIn("Brand UI", primer["avoid"])
        self.assertIn("Figma", pajamas["limits"])
        self.assertIn("组件", pajamas["borrow"])
        self.cli("show", "Primer Brand UI", code=1)
        self.cli("show", "GitLab · Primer", code=1)

    def test_cloud_dashboard_compares_focus_with_repeatable_panel_interactions(self):
        helios, saga = self.compare_for_task(
            "Helios", "Saga", "云面板", [("焦点", "Tab"), ("阈值", "时间范围")]
        )
        self.assertIn("Carbon", helios["sources"][0]["fact"])
        self.assertIn("Carbon", helios["avoid"])
        self.assertIn("插件", saga["sources"][0]["fact"])
        self.assertIn("组件", saga["borrow"])
        self.cli("show", "IBM · Helios", code=1)

    def test_geist_typeface_is_separate_from_the_system_of_type_roles(self):
        geist, = self.records("show", "Vercel · Geist")
        fact = geist["sources"][0]["fact"]
        for dimension in ("字号", "行高", "字距", "字重"):
            self.assertIn(dimension, fact)
        for role in ("按钮", "数据", "标题"):
            self.assertIn(role, geist["borrow"])
        self.assertIn("字体", geist["keep"])
        self.assertIn("字体", geist["counterexample"])
        for name in ("Geist Sans", "Geist Mono", "Geist 字体", "brand:vercel"):
            self.cli("search", name, code=1)

    def test_radix_themes_does_not_certify_the_modal_keyboard_behavior(self):
        themes, = self.records("show", "Radix Themes")
        self.assertIn("Primitives", themes["sources"][0]["fact"])
        self.assertIn("焦点", themes["limits"])
        for interaction in ("Tab", "Esc", "触发"):
            self.assertIn(interaction, themes["retest"])
        for name in ("Radix Primitives", "Radix Colors", "Primitives", "Themes"):
            self.cli("search", name, code=1)

    def test_development_and_cloud_checklist(self):
        listed = {item["id"]: item for item in self.records("list")
                  if item["category"] == "开发与云"}
        # Independent from the shipped data. The checklist owns this entire category.
        cases = [
            ("system:vercel-geist", "Vercel", "Geist", "Geist Design System",
             "Vercel 设计系统", "部署页的排版层级", "type hierarchy", "brand:vercel",
             "https://vercel.com/geist/typography", "排版"),
            ("system:github-primer", "GitHub", "Primer", "Primer",
             "GitHub 设计系统", "代码评审", "review comment", None,
             "https://primer.style/product/", "组件状态"),
            ("system:radix-themes", "Radix", "Radix Themes", "Radix Themes",
             "Radix 主题", "组件选型", "modal dialog", None,
             "https://www.radix-ui.com/themes/docs/overview/getting-started", "发布记录"),
            ("system:gitlab-pajamas", "GitLab", "Pajamas", "Pajamas Design System",
             "GitLab 设计系统", "代码评审", "merge request", None,
             "https://design.gitlab.com/get-started/uik-components/", "UI Kit"),
            ("system:mongodb-leafygreen", "MongoDB", "LeafyGreen", "LeafyGreen Design System",
             "MongoDB 设计系统", "维护已有的 MongoDB 表单", "new MongoDB features", "brand:mongodb",
             "https://www.mongodb.design/component/typography/live-example", "维护模式"),
            ("system:hashicorp-helios", "HashiCorp", "Helios", "Helios Design System",
             "HashiCorp 设计系统", "云面板", "keyboard focus", "brand:hashicorp",
             "https://helios.hashicorp.design/foundations", "版本"),
            ("system:grafana-saga", "Grafana", "Saga", "Saga Design System",
             "Grafana 设计系统", "云面板", "panel plugin", None,
             "https://grafana.com/developers/saga/about/overview/", "React"),
        ]
        self.assertEqual(set(listed), {case[0] for case in cases})
        for key, owner, name, official, alias, zh, en, catalog, url, status in cases:
            with self.subTest(system=key):
                row = listed[key]
                identity = row["owner"], row["name"], row["official"]
                self.assertEqual(identity, (owner, name, official))
                self.assertEqual(row["catalog"], catalog)
                self.assertEqual(row["sources"][0]["url"], url)
                self.assertEqual(row["access"], "public")
                self.assertGreaterEqual(row["checked"], "2026-12-28")
                self.assertIn(status, row["maintenance"])
                self.assertIn(alias, row["aliases"])
                self.assertIn("Web", row["platforms"])
                self.assertIn("DESIGN.md", row["keep"])
                for term in dict.fromkeys((name, official, owner, alias, f"{owner} · {name}")):
                    self.assertEqual(self.records("show", term), [row], term)
                for registered in row["aliases"]:
                    self.assertEqual(self.records("show", f"{owner}/{registered}"), [row])
                for prompt in (zh, en):
                    found = self.records("search", "--scenario", prompt)
                    self.assertIn(key, {item["id"] for item in found}, prompt)

    def test_helios_reports_what_actually_changes_in_the_carbon_theme(self):
        helios, = self.records("show", "HDS")
        self.assertEqual(helios["id"], "system:hashicorp-helios")
        focus = {source["url"]: source["fact"] for source in helios["sources"]}
        self.assertIn("内侧", focus["https://helios.hashicorp.design/foundations/focus-ring"])
        for name in ("Carbon", "Saga", "Grafana Labs Design System"):
            self.cli("search", "HashiCorp · " + name, code=1)
