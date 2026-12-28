"""Platform decisions from ticket #208, via the offline design_catalog CLI."""

from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import design_catalog  # noqa: E402


class PlatformReferenceTests(unittest.TestCase):
    def records(self, *args, code=0):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            actual = design_catalog.main(["systems", *args, "--format", "json"])
        self.assertEqual(actual, code, (args, err.getvalue()))
        if code:
            self.assertEqual(out.getvalue(), "")
            self.assertTrue(err.getvalue())
            return
        return json.loads(out.getvalue())

    def check_reference(self, key, owner, name, official, aliases, url, link, maintenance):
        row, = self.records("show", f"{owner} · {name}")
        self.assertEqual((row["id"], row["owner"], row["name"], row["official"]),
                         (key, owner, name, official))
        self.assertEqual((row["category"], row["catalog"]), ("平台", link))
        self.assertEqual((row["access"], row["checked"]), ("public", "2026-12-28"))
        self.assertIn(maintenance, row["maintenance"])
        self.assertEqual(row["sources"][0]["url"], url)
        self.assertEqual(set(row["aliases"]), set(aliases))
        for term in dict.fromkeys([owner, name, official, *aliases]):
            with self.subTest(term=term):
                self.assertEqual([item["id"] for item in self.records("search", term)], [key])
        return row

    def check_scenarios(self, key, *scenarios):
        for prompt in scenarios:
            with self.subTest(scenario=prompt):
                rows = self.records("search", "--scenario", prompt)
                self.assertIn(key, {row["id"] for row in rows})

    def test_mac_commands_refer_to_hig_and_preserve_the_website_boundary(self):
        key = "system:apple-hig"
        row = self.check_reference(
            key, "Apple", "Human Interface Guidelines", "Human Interface Guidelines",
            ["HIG", "人机界面指南", "苹果人机界面指南", "人机交互指南"],
            "https://developer.apple.com/design/human-interface-guidelines/designing-for-macos",
            "brand:apple", "2026-10-28",
        )
        self.check_scenarios(key, "给 Mac 窗口补键盘命令", "Mac 菜单命令", "Mac keyboard shortcuts")
        self.assertIn("macOS", row["platforms"])
        self.assertIn("菜单栏", row["sources"][0]["fact"])
        self.assertIn("官网", row["counterexample"])
        self.assertIn("缩小", row["retest"])
        self.assertIn("键盘", row["retest"])
        for term in ("Apple 官网", "brand:apple", "highlights"):
            self.records("search", term, code=1)

    def test_m3_typography_is_versioned_and_platform_dependent(self):
        key = "system:google-material-design-3"
        row = self.check_reference(
            key, "Google", "Material Design 3", "Material Design 3",
            ["M3", "Material 3", "材料设计 3", "谷歌材料设计 3", "质感设计 3"],
            "https://m3.material.io/styles/typography/overview",
            "style:material", "2026-08",
        )
        self.check_scenarios(key, "映射标题、正文与标签", "排版令牌与字阶", "type scale")
        self.assertIn("Web", row["platforms"])
        self.assertIn("Web Expressive", row["limits"])
        self.assertIn("通用 Material", row["counterexample"])
        self.assertIn("缩放", row["retest"])
        for term in ("Material", "style:material", "M30", "Material Design 2"):
            self.records("search", term, code=1)

    def test_fluent_tree_navigation_does_not_choose_a_windows_backdrop(self):
        key = "system:microsoft-fluent-2"
        row = self.check_reference(
            key, "Microsoft", "Fluent 2", "Fluent 2 Design System",
            ["Fluent 2 设计系统", "微软流畅设计 2", "Fluent2"],
            "https://fluent2.microsoft.design/components/web/react/",
            None, "React v9",
        )
        self.check_scenarios(key, "树形导航和普通列表怎么选", "tree navigation")
        self.assertIn("Web", row["platforms"])
        self.assertIn("原生", row["limits"])
        self.assertIn("Mica", row["avoid"])
        self.assertIn("不透明", row["keep"])
        self.assertIn("键盘", row["retest"])
        for term in ("Mica", "Fluent 1", "Microsoft · HIG"):
            self.records("search", term, code=1)

    def test_foldable_editing_checks_input_focus_and_continuity(self):
        key = "system:samsung-one-ui"
        row = self.check_reference(
            key, "Samsung", "One UI", "One UI",
            ["三星 One UI", "三星用户界面", "OneUI"],
            "https://developer.samsung.com/one-ui/largescreen-and-foldable/designing_for_foldable.html",
            None, "未列出更新日期",
        )
        self.check_scenarios(key, "折叠屏展开后保留编辑位置", "折叠屏展开后延续编辑状态",
                             "foldable app continuity")
        self.assertIn("Flex mode", row["sources"][0]["fact"])
        self.assertIn("放大", row["counterexample"])
        for phrase in ("输入", "焦点", "光标"):
            self.assertIn(phrase, row["retest"])
        self.records("search", "Someone UI", code=1)

    def test_compare_mac_commands_and_firefox_toolbar_in_the_installed_cli(self):
        run = subprocess.run(
            [sys.executable, str(SCRIPTS / "design_catalog.py"),
             "systems", "compare", "HIG", "Firefox Acorn"],
            capture_output=True, encoding="utf-8", timeout=15, stdin=subprocess.DEVNULL,
        )
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn("system:apple-hig ↔ system:mozilla-acorn", run.stdout)
        for phrase in ("菜单栏", "工具栏", "过时", "键盘", "焦点", "DESIGN.md"):
            self.assertIn(phrase, run.stdout)
        hig, acorn = self.records("compare", "HIG", "Firefox Acorn")
        for row in (hig, acorn):
            for field in ("use", "limits", "maintenance", "counterexample", "retest"):
                self.assertIn(row[field], run.stdout)

    def test_firefox_toolbar_excludes_web_content_and_flags_stale_guidance(self):
        key = "system:mozilla-acorn"
        row = self.check_reference(
            key, "Mozilla", "Acorn Design System", "Acorn Design System",
            ["Acorn", "Firefox Acorn", "橡果设计系统", "火狐设计系统"],
            "https://acorn.firefox.com/latest/desktop/desktop-overview-Bk9yD5aM",
            None, "Nova",
        )
        self.check_scenarios(key, "Firefox 桌面工具栏", "浏览器工具栏紧凑布局",
                             "Firefox desktop toolbar")
        self.assertIn("过时", row["maintenance"])
        self.assertIn("浏览器结构页", row["maintenance"])
        self.assertIn("网页正文", row["avoid"])
        self.assertIn("键盘", row["retest"])
        self.assertIn("焦点", row["retest"])
        self.records("search", "acorns", code=1)


if __name__ == "__main__":
    unittest.main()
