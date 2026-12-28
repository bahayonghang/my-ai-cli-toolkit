"""Public services and brand guidance through the offline systems CLI (#212)."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import design_catalog  # noqa: E402


GOV = "system:gov-uk-design-system"
DROPBOX = "system:dropbox-brand"
DISCORD = "system:discord-branding"
PORSCHE = "system:porsche-design-system"


class PublicAndBrandTests(unittest.TestCase):
    def records(self, *args, codes=(0,)):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = design_catalog.main(["systems", *args, "--format", "json"])
        self.assertIn(status, codes, (args, err.getvalue()))
        if status:
            self.assertEqual(out.getvalue(), "")
            self.assertTrue(err.getvalue().strip())
            return []
        self.assertEqual(err.getvalue(), "")
        return json.loads(out.getvalue())

    def test_public_forms_separate_error_navigation_from_font_conditions(self):
        row, = self.records("show", "GOV.UK Design System")
        self.assertEqual(row["id"], GOV)
        self.assertEqual([item["url"] for item in row["sources"]], [
            "https://design-system.service.gov.uk/styles/typeface/",
            "https://frontend.design-system.service.gov.uk/using-govuk-frontend-without-govuk-branding/",
            "https://design-system.service.gov.uk/components/error-summary/",
        ])
        domain, fallback, errors = [source["fact"] for source in row["sources"]]
        for term in ("service.gov.uk", "GDS Transport", "公开", "替代"):
            self.assertIn(term, domain)
        self.assertIn("Helvetica Neue", fallback)
        self.assertIn("键盘焦点", errors)
        self.assertIn("链接", errors)
        self.assertIn("官方", row["counterexample"])
        self.assertIn("字段", row["retest"])

    def test_comparing_a_public_form_and_a_brand_landing_page_preserves_the_project(self):
        args = ("compare", "GOV.UK", "Dropbox Brand")
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)
            contract = project / "DESIGN.md"
            contract.write_bytes(b"Keep our own typeface and form components.")
            result = subprocess.run(
                [sys.executable, "-X", "utf8", str(SCRIPTS / "design_catalog.py"), "systems", *args],
                cwd=project, capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=15,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(list(project.iterdir()), [contract])
            self.assertEqual(contract.read_bytes(), b"Keep our own typeface and form components.")
        form, landing = self.records(*args)
        self.assertEqual((form["id"], landing["id"]), (GOV, DROPBOX))
        self.assertIn("公共表单", form["use"])
        self.assertIn("品牌落地页", landing["use"])
        self.assertIn("表单", landing["limits"])
        self.assertIn("专用字库", landing["counterexample"])
        self.assertIn("项目", landing["borrow"])
        self.assertIn("明暗", landing["retest"])
        for row in (form, landing):
            for field in ("use", "limits", "borrow", "keep", "counterexample", "retest"):
                self.assertIn(row[field], result.stdout)

    def test_logo_guidance_does_not_recommend_chat_or_error_behaviour(self):
        row, = self.records("show", "Discord Branding")
        self.assertEqual(row["id"], DISCORD)
        for unsupported in ("聊天输入", "未读状态", "读屏提示", "错误处理"):
            self.assertIn(unsupported, row["limits"])
            matches = self.records("search", "--scenario", unsupported, codes=(0, 1))
            self.assertNotIn(DISCORD, {item["id"] for item in matches})
        self.assertIn("吉祥物", row["counterexample"])
        self.assertIn("自有", row["borrow"])
        self.assertIn("标识", row["borrow"])

    def test_asset_requests_retrieve_boundaries_and_project_alternatives(self):
        for query, key, alternative in (
            ("想复用标识", DISCORD, "项目自有标识"),
            ("能搬用吉祥物吗", DISCORD, "原创插图"),
            ("标题能直接用专用字库吗", DROPBOX, "项目现有字体"),
        ):
            with self.subTest(query=query):
                rows = self.records("search", "--scenario", query)
                by_id = {item["id"]: item for item in rows}
                self.assertIn(key, by_id)
                self.assertIn(alternative, by_id[key]["borrow"])
        for query in ("公共表单", "错误定位", "表单校验"):
            rows = self.records("search", "--scenario", query, codes=(0, 1))
            self.assertTrue({DROPBOX, DISCORD}.isdisjoint(item["id"] for item in rows))

    def test_porsche_component_adaptation_checks_the_version_and_avoids_brand_assets(self):
        row, = self.records("show", "Porsche Design System")
        self.assertEqual(row["id"], PORSCHE)
        self.assertIn("Web Components", row["sources"][0]["fact"])
        self.assertIn("v4", row["maintenance"])
        self.assertIn("商标", row["avoid"])
        self.assertIn("窄屏", row["retest"])
        self.assertIn("键盘", row["retest"])

    def test_ticket_identities_sources_and_scenarios_have_no_catalog_links(self):
        # Expected identities from #212, and page titles checked at the public sources.
        expected = [
            (GOV, "GOV.UK", "GOV.UK Design System", "GOV.UK Design System",
             "https://design-system.service.gov.uk/styles/typeface/",
             ("英国政府设计系统", "英国政府设计规范", "GOVUK", "GOV UK Design System"),
             "公共表单的错误定位", "public forms"),
            (DROPBOX, "Dropbox", "Dropbox Brand", "Dropbox Brand Guidelines",
             "https://brand.dropbox.com/typography",
             ("Dropbox 品牌排版", "Dropbox 品牌指南", "Dropbox 品牌规范"),
             "品牌落地页的标题字重", "brand typography"),
            (DISCORD, "Discord", "Discord Branding", "Discord's Brand Guidelines",
             "https://discord.com/branding",
             ("Discord 品牌指南", "Discord 品牌标识", "Discord 品牌规范", "Discord Brand Guidelines"),
             "社区活动页的品牌标识", "logo usage"),
            (PORSCHE, "Porsche", "Porsche Design System", "Porsche Design System",
             "https://designsystem.porsche.com/v4/",
             ("保时捷设计系统", "保时捷", "保时捷设计规范", "Porsche Design System v4", "PDS"),
             "窄屏组件适配", "web components"),
        ]
        group = {row["id"] for row in self.records("list") if row["category"] == "品牌与公共服务"}
        self.assertEqual(group, {case[0] for case in expected})
        for key, owner, name, official, url, aliases, zh, en in expected:
            with self.subTest(name=name):
                row, = self.records("search", name)
                self.assertEqual((row["id"], row["owner"], row["name"], row["official"]),
                                 (key, owner, name, official))
                self.assertEqual(row["sources"][0]["url"], url)
                self.assertIsNone(row["catalog"])
                self.assertEqual(row["access"], "public")
                self.assertEqual(row["checked"], "2026-12-28")
                self.assertTrue(row["maintenance"])
                self.assertIn("DESIGN.md", row["keep"])
                self.assertCountEqual(row["aliases"], aliases)
                for query in (owner, official, *aliases, f"{owner} · {name}", f"{owner}/{aliases[0]}"):
                    self.assertEqual(self.records("show", query), [row])
                for scenario in (zh, en):
                    results = self.records("search", "--scenario", scenario)
                    self.assertIn(key, {item["id"] for item in results})

    def test_similar_names_and_mismatched_owners_do_not_resolve(self):
        for term in ("GOV.UK Design", "Porsche Design", "Dropbox Branding",
                     "Discord · Dropbox Brand", "brand:discord", "保时捷设计师"):
            with self.subTest(term=term):
                self.records("search", term, codes=(1,))
