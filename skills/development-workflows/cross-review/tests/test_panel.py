"""Reviewer panels (#80): one frozen pack, one section per reviewer and the 交叉对照 section."""
import json
import re
import unittest

from support import REAL_CLIS, SKILL, Harness
from test_claude import CLAUDE_BODY, VERSION as CLAUDE_VERSION

MARKER = "Return the requested JSON structure.\n"
BEFORE = "def double(n):\n    return n * 2\n\n\ndef triple(n):\n    return n * 3\n"
AFTER = "def double(n):\n    return n + 2\n\n\ndef triple(n):\n    return n + 3\n"


def finding(line, problem, priority="P1", path="app.py", layer="unstaged"):
    return {"priority": priority, "path": path, "layer": layer, "line": line,
            "problem": problem, "verify": "运行对应断言"}


def answer(*findings):
    return {"findings": list(findings), "limits": []}


class PanelTest(Harness):
    def setUp(self):
        super().setUp()
        self.install_codex()
        self.fake("claude", CLAUDE_BODY, CLAUDE_VERSION)
        for name in REAL_CLIS:
            if name not in ("codex", "claude"):
                self.fake(name, "print('{}')\n")
        # Keep the host's real Claude Code settings out of every test.
        config, home = self.root / "claude-config", self.root / "home"
        for folder in (config, home):
            folder.mkdir()
        self.env.update(CLAUDE_CONFIG_DIR=str(config), HOME=str(home), USERPROFILE=str(home))

    def change(self):
        self.write("app.py", BEFORE)
        self.commit()
        self.write("app.py", AFTER)

    def section(self, report, key):
        return report.split(f"## 评审者 `{key}`", 1)[1].split("\n## ", 1)[0]

    def cross(self, report):
        self.assertEqual(report.count("## 交叉对照"), 1)
        return report.split("## 交叉对照", 1)[1].split("\n## ", 1)[0]

    def evidence(self, receipt):
        return receipt["stdin"].split(MARKER, 1)[1].split("\n", 1)[0]

    def assert_unique_ids(self, report, expected):
        ids = re.findall(r"^### (\S+) \[P\d\]", report, re.MULTILINE)
        self.assertEqual(len(ids), len(set(ids)), ids)
        self.assertEqual(sorted(ids), sorted(expected))

    def submit(self, run_id, batch, value, *extra, code=0):
        return self.cli("submit", run_id, "--reviewer", "internal", "--batch", str(batch), *extra,
                        stdin=json.dumps(value, ensure_ascii=False), code=code)

    # -- internal + Codex ------------------------------------------------------------------
    def test_internal_and_codex_panel_shares_one_pack_and_cross_references(self):
        self.change()
        info = self.prepare("--reviewer", "internal", "--reviewer", "codex,effort=medium", "worktree")
        run_id = info["run-id"]
        self.assertEqual(info["reviewers"], "internal, codex")
        self.payload("codex", answer(finding(2, "Codex：加 2 不是翻倍")))
        self.cli("run", run_id, "--reviewer", "codex", code=0)
        self.submit(run_id, 1, answer(finding(6, "内部：加 3 不是三倍", "P2"), finding(2, "内部：double 回归", "P0")),
                    "--host", "claude-code", "--model", "claude-opus-5-5")
        report = self.finalize(run_id, code=0)
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("- 评审者名单：`internal`、`codex`（effort=medium）", report)
        self.assertEqual(report.count("- 证据 SHA-256：`"), 1)
        internal, codex = self.section(report, "internal"), self.section(report, "codex")
        self.assertIn("- 状态：complete", internal)
        self.assertIn("- 状态：complete", codex)
        self.assertIn("全部已提交批次：`claude-opus-5-5`（宿主自身）", internal)
        self.assertIn("实际施加 `medium`（来源：用户指定）", codex)
        self.assertNotIn("medium", internal)
        self.assertIn("### internal-001 [P0] `app.py:2`", internal)
        self.assertIn("### internal-002 [P2] `app.py:6`", internal)
        self.assertIn("### codex-001 [P1] `app.py:2`", codex)
        self.assert_unique_ids(report, ["internal-001", "internal-002", "codex-001"])
        cross = self.cross(report)
        self.assertIn("- `app.py:2`（2 名评审者）：internal-001（P0，unstaged）、codex-001（P1，unstaged）", cross)
        self.assertNotIn("app.py:6", cross)
        # The cross reference comes after every reviewer section and before the coverage notes.
        self.assertLess(report.index("## 评审者 `codex`"), report.index("## 交叉对照"))
        self.assertLess(report.index("## 交叉对照"), report.index("## 覆盖与限制"))
        argv = self.receipts("codex")[0]["argv"]
        self.assertIn("model_reasoning_effort=medium", argv)
        for name in REAL_CLIS:
            self.assertEqual(self.calls(name), 2 if name == "codex" else 0, name)

    # -- Codex + Claude Code, one step -----------------------------------------------------
    def test_codex_and_claude_one_step_keep_identity_model_effort_and_findings_apart(self):
        self.change()
        self.payload("codex", answer(finding(2, "Codex：加 2 不是翻倍")))
        self.payload("claude", answer(finding(2, "Claude：同一行的另一种说法", "P2"),
                                      finding(6, "Claude：triple 也错了", "P0")))
        report = self.one_step("--reviewer", "codex,effort=low", "--reviewer", "claude,model=sonnet,effort=max",
                               "worktree", code=0)
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("- 评审者名单：`codex`（effort=low）、`claude`（model=sonnet，effort=max）", report)
        codex, claude = self.section(report, "codex"), self.section(report, "claude")
        self.assertIn("- CLI 版本：codex-cli 0.172.0", codex)
        self.assertIn(f"- CLI 版本：{CLAUDE_VERSION}", claude)
        self.assertIn("实际施加 `gpt-6.2-sol`（来源：技能默认", codex)
        self.assertIn("实际施加 `low`（来源：用户指定）", codex)
        self.assertIn("实际施加 `sonnet`（来源：用户指定）", claude)
        self.assertIn("实际施加 `max`（来源：用户指定）", claude)
        for text in ("sonnet", "`max`", "Anthropic"):
            self.assertNotIn(text, codex)
        for text in ("gpt-6.2-sol", "`low`", "OpenAI"):
            self.assertNotIn(text, claude)
        self.assertIn("- 服务商：OpenAI（来源：适配器固定", codex)
        self.assertIn("- 服务商：Anthropic（来源：适配器固定", claude)
        # Each reviewer keeps its own findings, priorities and wording.
        self.assertIn("### codex-001 [P1] `app.py:2`", codex)
        self.assertIn("Codex：加 2 不是翻倍", codex)
        self.assertIn("### claude-001 [P0] `app.py:6`", claude)
        self.assertIn("### claude-002 [P2] `app.py:2`", claude)
        self.assertIn("Claude：同一行的另一种说法", claude)
        self.assert_unique_ids(report, ["codex-001", "claude-001", "claude-002"])
        cross = self.cross(report)
        self.assertIn("- `app.py:2`（2 名评审者）：codex-001（P1，unstaged）、claude-002（P2，unstaged）", cross)
        self.assertNotIn("app.py:6", cross)
        # Both reviewers received the same frozen batch; flags follow each roster entry.
        codex_receipt, claude_receipt = self.receipts("codex")[0], self.receipts("claude")[0]
        self.assertEqual(self.evidence(codex_receipt), self.evidence(claude_receipt))
        self.assertIn("n + 2", self.evidence(codex_receipt))
        codex_argv, claude_argv = codex_receipt["argv"], claude_receipt["argv"]
        self.assertEqual(codex_argv[codex_argv.index("-m") + 1], "gpt-6.2-sol")
        self.assertIn("model_reasoning_effort=low", codex_argv)
        self.assertEqual(claude_argv[claude_argv.index("--model") + 1], "sonnet")
        self.assertEqual(claude_argv[claude_argv.index("--effort") + 1], "max")
        for receipt in (codex_receipt, claude_receipt):
            self.assert_clean_argv(receipt, "n + 2")

    def test_one_failing_reviewer_keeps_the_other_findings_and_makes_the_run_partial(self):
        self.change()
        self.env["FAKE_CODEX_MODE"] = "fail"
        self.payload("claude", answer(finding(2, "Claude：主要问题"), finding(2, "Claude：同一行的补充", "P3")))
        report = self.one_step("--reviewer", "codex", "--reviewer", "claude", "worktree", code=2)
        self.assertIn("- 运行状态：partial", report)
        codex, claude = self.section(report, "codex"), self.section(report, "claude")
        self.assertIn("- 状态：failed", codex)
        self.assertIn("运行错误：Codex 退出码 8", codex)
        self.assertIn("该评审者没有可用的审查结论。", codex)
        self.assertIn("- 状态：complete", claude)
        self.assertIn("### claude-001 [P1] `app.py:2`", claude)
        self.assertIn("### claude-002 [P3] `app.py:2`", claude)
        self.assert_unique_ids(report, ["claude-001", "claude-002"])
        cross = self.cross(report)
        # Two findings of one reviewer at the same line are not a cross hit.
        self.assertIn("没有被两名及以上评审者命中的同一位置", cross)
        self.assertNotIn("app.py:2", cross)
        self.assertIn("- 未参与对照（没有有效批次）：`codex`", cross)
        self.assertEqual(len(self.receipts("codex")), 1)
        self.assertEqual(len(self.receipts("claude")), 1)

    def test_declared_member_that_never_ran_is_failed_and_listed(self):
        self.change()
        run_id = self.prepare("--reviewer", "codex,effort=low", "--reviewer", "claude", "worktree")["run-id"]
        self.payload("claude", answer(finding(2, "Claude：加 2 不是翻倍")))
        self.cli("run", run_id, "--reviewer", "claude", code=0)
        report = self.finalize(run_id, code=2)
        self.assertIn("- 运行状态：partial", report)
        codex = self.section(report, "codex")
        self.assertIn("- CLI 版本：未调用", codex)
        self.assertIn("- 状态：failed（失败；原因：从未运行）", codex)
        self.assertIn("- 完成批次：0 / 1", codex)
        self.assertIn("- model：未运行，未施加；请求 未指定", codex)
        self.assertIn("- effort：未运行，未施加；请求 `low`", codex)
        self.assertNotIn("实际施加", codex)
        self.assertIn("名单中已声明，但从未运行。", codex)
        self.assertIn("### claude-001 [P1] `app.py:2`", self.section(report, "claude"))
        self.assertIn("- 未参与对照（没有有效批次）：`codex`", self.cross(report))
        self.assertEqual(self.calls("codex"), 0)

    def test_two_reviewers_of_one_backend_use_labels(self):
        self.change()
        self.payload("codex", answer(finding(2, "同一份答复")))
        report = self.one_step("--reviewer", "codex:a,effort=low", "--reviewer", "codex:b,model=gpt-other,effort=max",
                               "worktree", code=0)
        self.assertIn("- 评审者名单：`codex:a`（effort=low）、`codex:b`（model=gpt-other，effort=max）", report)
        first, second = self.section(report, "codex:a"), self.section(report, "codex:b")
        self.assertIn("- 标签：a", first)
        self.assertIn("- 标签：b", second)
        self.assertIn("实际施加 `gpt-6.2-sol`（来源：技能默认", first)
        self.assertIn("实际施加 `low`（来源：用户指定）", first)
        self.assertIn("实际施加 `gpt-other`（来源：用户指定）", second)
        self.assertIn("实际施加 `max`（来源：用户指定）", second)
        self.assertIn("### codex-a-001 [P1] `app.py:2`", first)
        self.assertIn("### codex-b-001 [P1] `app.py:2`", second)
        self.assert_unique_ids(report, ["codex-a-001", "codex-b-001"])
        self.assertIn("- `app.py:2`（2 名评审者）：codex-a-001（P1，unstaged）、codex-b-001（P1，unstaged）",
                      self.cross(report))
        a, b = self.receipts("codex")
        self.assertEqual(self.evidence(a), self.evidence(b))
        self.assertIn("model_reasoning_effort=low", a["argv"])
        self.assertEqual(a["argv"][a["argv"].index("-m") + 1], "gpt-6.2-sol")
        self.assertIn("model_reasoning_effort=max", b["argv"])
        self.assertEqual(b["argv"][b["argv"].index("-m") + 1], "gpt-other")

    def test_zero_batch_panels_call_no_member(self):
        self.write("app.py", "stable\n")
        self.commit()
        report = self.one_step("--reviewer", "codex", "--reviewer", "claude", "worktree", code=0)
        self.assertIn("- 运行状态：empty", report)
        self.assertIn("零批次，未调用任何评审者，没有可对照的发现", self.cross(report))
        run_id = self.prepare("--reviewer", "internal", "--reviewer", "claude", "worktree")["run-id"]
        self.cli("run", run_id, "--reviewer", "claude", code=0)
        report = self.finalize(run_id, code=0)
        self.assertIn("- 运行状态：empty", report)
        self.assertEqual(report.count("- 状态：未调用（零批次）"), 2)
        self.write(".env", "TOKEN=synthetic-fixture-value\n")
        report = self.one_step("--reviewer", "codex", "--reviewer", "claude", "worktree", code=2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("全部候选均被跳过，未调用任何评审者", report)
        for name in REAL_CLIS:
            self.assertEqual(self.calls(name), 0, name)


class PanelWorkflowDocsTest(unittest.TestCase):
    """SKILL.md must ask before sending evidence to an external reviewer the user did not name."""

    def setUp(self):
        self.text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        match = re.search(r"^## 交叉评审流程.*?(?=^## )", self.text, re.S | re.M)
        self.assertIsNotNone(match, "SKILL.md needs a 交叉评审流程 section")
        self.section = match.group(0)

    def test_router_asks_with_backends_before_any_external_reviewer(self):
        rules = re.search(r"^## Router Rules.*?(?=^## )", self.text, re.S | re.M).group(0)
        rule = next(line for line in rules.splitlines() if "交叉评审" in line)
        for phrase in ("`backends`", "询问", "不调用任何外部 CLI", "不默认把证据发给", "model / effort"):
            self.assertIn(phrase, rule)

    def test_panel_section_covers_roster_labels_status_and_cross_reference(self):
        for phrase in ("同一份冻结证据", "`codex:a`", "`codex:b`", "model / effort", "prepare", "run",
                       "submit", "finalize", "partial", "交叉对照", "path:line", "不合并", "发现 ID"):
            self.assertIn(phrase, self.section)
        commands = [line for line in self.section.splitlines() if "review.py" in line]
        self.assertTrue(any(line.count("--reviewer") >= 2 for line in commands), commands)

    def test_description_routes_cross_review_to_a_panel(self):
        head = self.text.split("---", 2)[1]
        description = re.search(r'^description: "(.*)"$', head, re.M).group(1)
        self.assertLessEqual(len(description), 1024)
        self.assertNotRegex(description, "[<>]")
        for phrase in ("交叉评审", "cross review", "installed backends"):
            self.assertIn(phrase, description)


if __name__ == "__main__":
    unittest.main()
