"""Check #211's product references through the offline systems CLI."""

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


class ProductReferenceTests(unittest.TestCase):
    def query(self, *args):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = design_catalog.main(["systems", *args, "--format", "json"])
        if code == 1 and args[0] == "search":
            self.assertEqual(out.getvalue(), "")
            self.assertTrue(err.getvalue())
            return []
        self.assertEqual(code, 0, (args, err.getvalue()))
        return json.loads(out.getvalue())

    def reference(self, key, owner, title, *, aliases, scenarios, link, url,
                  official=None, access="public"):
        row, = self.query("show", f"{owner} · {title}")
        self.assertEqual((row["id"], row["owner"], row["name"]), (key, owner, title))
        self.assertEqual((row["category"], row["catalog"]), ("产品体验", link))
        self.assertEqual((row["official"], row["access"]), (official or title, access))
        self.assertEqual(row["sources"][0]["url"], url)
        self.assertRegex(row["checked"], r"^\d{4}-\d\d-\d\d$")
        self.assertTrue(row["maintenance"])
        self.assertIn("DESIGN.md", row["keep"])
        self.assertEqual(set(aliases), set(row["aliases"]))
        for name in sorted({owner, title, official or title, *aliases}):
            with self.subTest(name=name):
                self.assertIn(key, [r["id"] for r in self.query("search", name)])
        for scenario in scenarios:
            with self.subTest(scenario=scenario):
                results = self.query("search", "--scenario", scenario)
                self.assertIn(key, [r["id"] for r in results])
        return row

    def test_merchant_extensions_preserve_input_and_submission(self):
        row = self.reference(
            "system:shopify-polaris", "Shopify", "Polaris", link="brand:shopify",
            aliases=("Polaris Design System", "Polaris Web Components", "北极星设计系统", "Shopify 设计系统"),
            scenarios=("商家后台的扩展怎样做输入校验？", "controlled input"),
            url="https://shopify.dev/docs/api/polaris/using-polaris-web-components#layouts",
        )
        self.assertIn("defaultValue", row["sources"][0]["fact"])
        self.assertIn("受控", row["borrow"])
        self.assertIn("商家", row["keep"])
        self.assertIn("提交", row["retest"])

    def test_board_states_are_distinct_from_alerts_and_merchant_validation(self):
        row = self.reference(
            "system:monday-vibe", "Monday.com", "Vibe", link=None,
            official="Vibe Design System", aliases=("Monday Vibe", "Vibe 设计系统", "Monday.com 设计系统"),
            scenarios=("协作看板如何区分流程状态和告警？", "board status"),
            url="https://vibe.monday.com/?path=/docs/catalog--docs",
        )
        fact = row["sources"][0]["fact"]
        for term in ("AlertBanner", "Label", "Status", "列标题"):
            self.assertIn(term, fact)
        self.assertIn("独立组件", row["limits"])
        self.assertIn("颜色", row["retest"])
        merchant, board = self.query("compare", "Polaris", "Vibe")
        self.assertIn("校验", merchant["borrow"])
        for term in ("状态", "告警"):
            self.assertIn(term, board["borrow"])

    def test_wise_brand_direction_cannot_establish_transfer_behaviour(self):
        row = self.reference(
            "system:wise-design", "Wise", "Wise Design", link="brand:wise",
            aliases=("Wise Design System", "Wise 设计规范", "Wise 设计系统"),
            scenarios=("跨境转账页面要查品牌语气和颜色方向", "tone of voice"),
            url="https://wise.design/direction", access="partial",
        )
        self.assertIn("带锁", row["sources"][0]["fact"])
        for term in ("转账确认", "失败重试", "金额对齐"):
            self.assertIn(term, row["limits"])
            self.assertNotIn(row["id"], [r["id"] for r in self.query("search", "--scenario", term)])

    def test_transaction_text_roles_need_render_checks_and_separate_business_evidence(self):
        cds = self.reference(
            "system:coinbase-cds", "Coinbase", "Coinbase Design System", link="brand:coinbase",
            aliases=("CDS", "Coinbase 设计系统", "Coinbase 设计规范"),
            scenarios=("交易金额、说明和状态的文字层次", "tabular numbers"),
            url="https://cds.coinbase.com/components/typography/Text/",
        )
        self.assertIn("Label", cds["sources"][0]["fact"])
        self.assertIn("Caption", cds["sources"][0]["fact"])
        self.assertIn("等宽数字", cds["limits"])
        self.assertIn("项目字体", cds["retest"])
        args = ["compare", "Wise Design", "CDS"]
        wise, other = self.query(*args)
        self.assertEqual(wise["id"], "system:wise-design")
        self.assertEqual(other, cds)
        result = subprocess.run(
            [sys.executable, str(SCRIPTS / "design_catalog.py"), "systems", *args],
            stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        for row in (wise, cds):
            self.assertIn(row["sources"][0]["fact"], result.stdout)
            self.assertIn("失败重试", row["limits"])
            for field in ("access", "limits", "use", "retest"):
                self.assertIn(row[field], result.stdout)

    def test_pinterest_image_feed_discloses_missing_spacing_without_matching_general_grouping(self):
        row = self.reference(
            "system:pinterest-gestalt", "Pinterest", "Gestalt", link="brand:pinterest",
            aliases=("Gestalt Design System", "Pinterest Design System", "Pinterest 设计系统",
                     "Pinterest 设计规范"),
            scenarios=("Pinterest Gestalt 的图片流间距是多少？", "image feed"),
            url="https://gestalt.pinterest.systems/", access="partial",
        )
        self.assertIn("登录", row["limits"])
        self.assertIn("无法确认", row["limits"])
        self.assertIn("格式塔", row["avoid"])
        for field in ("limits", "borrow", "retest"):
            self.assertNotRegex(row[field], r"\d+\s*(?:px|rem|像素)")
        for term in ("格式塔", "Gestalt principles", "brand:pinterest", "Gestalt 分组"):
            self.assertNotIn(row["id"], [r["id"] for r in self.query("search", term)])
        for question in ("按通用格式塔分组原则排列卡片", "普通卡片间距怎么选？", "Gestalt grouping"):
            candidates = self.query("search", "--scenario", question)
            self.assertNotIn(row["id"], [r["id"] for r in candidates])

    def test_product_names_do_not_match_unrelated_queries(self):
        for term, key in (
            ("Polaris star", "system:shopify-polaris"),
            ("otherwise", "system:wise-design"),
            ("CDS spread", "system:coinbase-cds"),
            ("vibe coding", "system:monday-vibe"),
        ):
            with self.subTest(term=term):
                self.assertNotIn(key, [r["id"] for r in self.query("search", term)])
