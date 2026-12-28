"""Large product references through the public systems CLI (#210)."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import design_catalog  # noqa: E402


class LargeProductTests(unittest.TestCase):
    def test_compare_attention_and_recovery_in_a_resource_console(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "design_catalog.py"), "systems", "compare",
             "Adobe Spectrum", "AWS Cloudscape"],
            stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("system:adobe-spectrum ↔ system:amazon-cloudscape", result.stdout)
        for phrase in ("高强调", "主操作", "无匹配", "请求失败", "保存失败", "筛选", "草稿"):
            self.assertIn(phrase, result.stdout)

    def records(self, *args, code=0):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            actual = design_catalog.main(["systems", *args, "--format", "json"])
        self.assertEqual(actual, code, (args, err.getvalue()))
        if code:
            self.assertEqual(out.getvalue(), "")
            self.assertIn("no systems match", err.getvalue())
            return []
        return json.loads(out.getvalue())

    def test_compare_semantic_roles_and_version_specific_hook_support(self):
        collaboration, trade = self.records("compare", "Atlassian", "eBay Evo")
        self.assertIn("语义", collaboration["borrow"])
        self.assertIn("主题", collaboration["retest"])
        for role in ("前景", "背景", "边框"):
            self.assertIn(role, trade["borrow"])
        self.assertIn("对比", trade["retest"])
        trade_again, crm = self.records("compare", "Evo", "Salesforce/SLDS 2")
        self.assertEqual(trade_again["id"], trade["id"])
        self.assertIn("版本", crm["borrow"])
        self.assertIn("作用域", crm["borrow"])
        self.assertIn("组件级", crm["limits"])
        self.assertIn("主题", crm["retest"])
        self.assertIn("https://developer.salesforce.com/docs/platform/lwc/guide/"
                      "create-components-css-custom-properties.html",
                      [source["url"] for source in crm["sources"]])

    def test_base_is_only_a_brand_link_with_incomplete_design_principles(self):
        base, = self.records("show", "Uber Base")
        self.assertEqual(base["catalog"], "brand:uber")
        self.assertEqual(base["access"], "partial")
        self.assertIn("待补", base["sources"][0]["fact"])
        self.assertIn("令牌", base["limits"])
        self.assertIn("内容", base["borrow"])

    def test_line_messenger_languages_and_weights_are_not_a_web_scale(self):
        line, = self.records("show", "LINE")
        self.assertEqual(line["official"], "LINE Design System for Messenger")
        self.assertCountEqual(line["platforms"], ["iOS", "Android"])
        fact = line["sources"][0]["fact"]
        for term in ("建议", "PingFang", "Hiragino Sans", "Noto Sans CJK TC"):
            self.assertIn(term, fact)
        for term in ("点数", "中文网页", "像素"):
            self.assertIn(term, line["avoid"])
        for term in ("字重", "回退", "基线"):
            self.assertIn(term, line["retest"])

    def test_substrings_and_catalog_ids_do_not_identify_systems(self):
        for term in ("database", "databases", "数据库", "Supabase", "brand:uber",
                     "Linear", "brand:linear", "theme:refract", "evolution", "Revolut"):
            with self.subTest(term=term):
                self.records("search", term, code=1)

    def test_seven_official_identities_sources_scope_and_catalog_links(self):
        # Expected from #210 and the public pages checked on 2026-12-28.
        for slug, owner, name, official, url, access, link in [
            ("adobe-spectrum", "Adobe", "Spectrum", "Spectrum",
             "https://spectrum.adobe.com/foundations/attention-hierarchy", "public", None),
            ("atlassian-design-system", "Atlassian", "Atlassian Design System", "Atlassian Design System",
             "https://atlassian.design/foundations/tokens", "public", None),
            ("uber-base", "Uber", "Base", "Base design system",
             "https://base.uber.com/6d2425e9f/p/47a65e-system-principles", "partial", "brand:uber"),
            ("amazon-cloudscape", "Amazon", "Cloudscape", "Cloudscape Design System",
             "https://cloudscape.design/patterns/", "public", None),
            ("salesforce-lightning-2", "Salesforce", "Lightning 2", "Lightning Design System 2",
             "https://www.lightningdesignsystem.com/2e1ef8501/p/8184ad-transition-to-slds-2", "public", None),
            ("ebay-evo", "eBay", "Evo", "eBay Evo",
             "https://playbook.ebay.com/design-system/tokens", "public", None),
            ("line-design-system", "LINE", "LINE Design System", "LINE Design System for Messenger",
             "https://designsystem.line.me/LDSM/foundation/typography-ex-en", "public", None),
        ]:
            with self.subTest(owner=owner):
                key = f"system:{slug}"
                row, = self.records("show", f"{owner} · {name}")
                self.assertEqual((row["id"], row["owner"], row["name"], row["official"]),
                                 (key, owner, name, official))
                self.assertEqual((row["category"], row["catalog"]), ("大型产品", link))
                self.assertEqual(row["sources"][0]["url"], url)
                self.assertEqual(row["access"], access)
                self.assertEqual(row["checked"], "2026-12-28")
                self.assertTrue(row["maintenance"])
                self.assertIn("DESIGN.md", row["keep"])
                for term in sorted({name, owner, official}):
                    self.assertEqual([item["id"] for item in self.records("search", term)], [key], term)

    def test_aliases_and_realistic_tasks_find_each_product(self):
        for owner, aliases, zh, en in [
            ("Adobe", ("光谱设计系统", "Spectrum 2"), "多工具界面如何突出主操作", "primary action"),
            ("Atlassian", ("Atlassian 设计系统", "ADS"), "协作状态如何映射到语义角色", "theme switching"),
            ("Uber", ("优步设计系统", "Uber Base"), "出行提示的内容层级", "content hierarchy"),
            ("Amazon", ("亚马逊云设计系统", "AWS", "AWS · Cloudscape", "AWS/Cloudscape"), "资源表格筛选和错误恢复", "resource table"),
            ("Salesforce", ("闪电设计系统 2", "SLDS 2"), "CRM 的样式钩子和局部覆盖", "styling hooks"),
            ("eBay", ("易贝设计系统", "Evo Design System"), "检查交易状态的文字对比", "transaction status"),
            ("LINE", ("LINE 设计系统", "LDSM"), "聊天消息的中文回退与字重", "font fallback"),
        ]:
            for alias in aliases:
                with self.subTest(alias=alias):
                    self.assertEqual([r["owner"] for r in self.records("show", alias)], [owner])
            for task in (zh, en):
                with self.subTest(task=task):
                    rows = self.records("search", "--scenario", task)
                    self.assertIn(owner, {r["owner"] for r in rows})
