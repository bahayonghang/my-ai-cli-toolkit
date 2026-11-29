"""Claude Code adapter (#81): headless print mode, JSON envelope on stdout, native JSON schema."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

from support import SKILL, Harness, load_samples

sys.path.insert(0, str(SKILL / "scripts"))

FIXTURE_SCRIPT = SKILL / "scripts" / "regression_fixture.py"
VERSION = "2.1.332 (Claude Code)"
# Characters a Windows npm/scoop ``.cmd`` shim would interpret instead of passing through.
CMD_META = set("%^&|<>!\r\n\t ")

CLAUDE_BODY = r'''
def flag(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


with open(os.path.join(os.environ["RECEIPTS"], NAME + ".env.jsonl"), "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"CLAUDE_CODE_EFFORT_LEVEL": os.environ.get("CLAUDE_CODE_EFFORT_LEVEL")}) + "\n")
calls = len(Path(os.environ["RECEIPTS"], NAME + ".jsonl").read_text(encoding="utf-8").splitlines())
model = flag("--model", "fixture-default")
served = {"opus": "claude-opus-5-5"}.get(model, model)
usage = '"modelUsage":{"' + served + '":{"inputTokens":10,"outputTokens":5}}'
head = '{"type":"result","subtype":"success","num_turns":2,"session_id":"fixture",' + usage
message = os.environ.get("FAKE_CLAUDE_RESULT", "Not logged in · Please run /login")
if MODE == "bad" or (MODE == "bad-first" and calls == 1):
    print("this is not a JSON envelope")
elif MODE == "missing":
    print(head + ',"is_error":false,"result":"I would rather not answer."}')
elif MODE == "retries":
    print('{"type":"result","subtype":"error_max_structured_output_retries","is_error":true,'
          '"errors":["schema validation failed 5 times"],' + usage + '}')
elif MODE in ("envelope-error", "error0"):
    print(head + ',"is_error":true,"result":' + json.dumps(message) + '}')
    sys.exit(0 if MODE == "error0" else int(os.environ.get("FAKE_CLAUDE_EXIT", "1")))
else:
    print(head + ',"is_error":false,"result":"done","structured_output":' + payload() + '}')
'''

FINDING = {"priority": "P1", "path": "app.py", "layer": "unstaged", "line": 2,
           "problem": "加 2 不是翻倍", "verify": "断言 double(3) == 6"}


class ClaudeAdapterTest(Harness):
    def setUp(self):
        super().setUp()
        self.fake("claude", CLAUDE_BODY, VERSION)
        # Keep the host's real Claude Code settings out of every test.
        self.claude_config = self.root / "claude-config"
        self.home = self.root / "home"
        for folder in (self.claude_config, self.home):
            folder.mkdir()
        self.env.pop("CLAUDE_CONFIG_DIR", None)
        self.env.update(CLAUDE_CONFIG_DIR=str(self.claude_config), HOME=str(self.home),
                        USERPROFILE=str(self.home))

    def user_settings(self, value, folder=None):
        path = (folder or self.claude_config) / "settings.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8")
        return path

    def change(self):
        self.write("app.py", "def double(n):\n    return n * 2\n")
        self.commit()
        self.write("app.py", "def double(n):\n    return n + 2\n")

    def two_batches(self):
        for name in ("a.py", "b.py"):
            self.write(name, "value = 1\n" * 4000)

    def section(self, report):
        return report.split("## 评审者 `claude`", 1)[1].split("## 覆盖与限制", 1)[0]

    def envs(self):
        path = self.receipts_dir / "claude.env.jsonl"
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

    def remove_cli(self):
        for suffix in (".cmd", ".py", ""):
            (self.bin / f"claude{suffix}").unlink(missing_ok=True)

    # -- success path, envelope unwrapping and report ----------------------------------
    def test_two_phase_run_unwraps_envelope_and_reports_controls(self):
        self.change()
        run_id = self.prepare("--reviewer", "claude", "--focus", "关注边界值", "worktree")["run-id"]
        self.assertEqual(self.calls("claude"), 0)
        self.payload("claude", {"findings": [FINDING], "limits": []})
        self.cli("run", run_id, "--reviewer", "claude", code=0)
        report = self.finalize(run_id)
        section = self.section(report)
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("- 后端：claude（Claude Code CLI）", section)
        self.assertIn(f"- CLI 版本：{VERSION}", section)
        self.assertIn("### claude-001 [P1] `app.py:2`", section)
        self.assertIn("实际施加 `opus`（来源：技能默认，检索 2026-11-29", section)
        self.assertIn("实际施加 `high`（来源：技能默认，检索 2026-11-29", section)
        self.assertIn("请求值，CLI 可能降级", section)
        self.assertIn("CLI 输出中观测到：model=`claude-opus-5-5`", section)
        self.assertIn("- 服务商：Anthropic（来源：适配器固定", section)
        self.assertIn("原生 JSON Schema", section)
        for control in ("--safe-mode", "--tools \"\"", "--disable-slash-commands",
                        "--strict-mcp-config", "--no-session-persistence"):
            self.assertIn(control, section.split("- 已施加的隔离控制：", 1)[1].split("\n", 1)[0])
        gaps = section.split("- 隔离缺口：", 1)[1].split("\n", 1)[0]
        self.assertIn("管理员托管", gaps)
        self.assertIn("受管插件", gaps)
        receipt = self.receipts("claude")[0]
        self.assertNotEqual(Path(receipt["cwd"]).resolve(), self.repo)
        self.assertEqual(sorted(receipt["files"]), ["schema.json"])
        self.assertIn("n + 2", receipt["stdin"])
        self.assertIn("关注边界值", receipt["stdin"])

    def test_alias_claude_code_selects_the_backend(self):
        self.change()
        report = self.one_step("--reviewer", "claude-code", "worktree")
        self.assertIn("## 评审者 `claude`", report)
        self.assertEqual(len(self.receipts("claude")), 1)

    # -- argv hygiene and isolation ----------------------------------------------------
    def test_argv_isolation_flags_inline_schema_and_no_user_text(self):
        self.write("app.py", "secret-evidence-marker = 1\n")
        self.one_step("--focus", "focus-marker-text", "--reviewer", "claude", "repo")
        receipt = self.receipts("claude")[0]
        argv = receipt["argv"]
        self.assert_clean_argv(receipt, "secret-evidence-marker", "focus-marker-text")
        self.assertIn("secret-evidence-marker", receipt["stdin"])
        self.assertIn("focus-marker-text", receipt["stdin"])
        for flag in ("-p", "--safe-mode", "--disable-slash-commands", "--strict-mcp-config",
                     "--no-session-persistence"):
            self.assertIn(flag, argv)
        self.assertEqual(argv[argv.index("--output-format") + 1], "json")
        self.assertEqual(argv[argv.index("--tools") + 1], "")
        for absent in ("--bare", "--fallback-model", "--mcp-config", "--permission-mode",
                       "--allow-dangerously-skip-permissions", "--add-dir", "--settings"):
            self.assertNotIn(absent, argv)
        schema = argv[argv.index("--json-schema") + 1]
        self.assertEqual(json.loads(schema), json.loads(receipt["files"]["schema.json"]))
        for value in argv:
            self.assertFalse(CMD_META & set(value), value)
            if value != schema:
                self.assertNotIn('"', value)

    # -- model / effort ----------------------------------------------------------------
    def test_roster_model_and_effort_reach_flags_and_override_env(self):
        self.change()
        self.env["CLAUDE_CODE_EFFORT_LEVEL"] = "low"
        report = self.one_step("--reviewer", "claude,model=sonnet,effort=max", "worktree")
        argv = self.receipts("claude")[0]["argv"]
        self.assertEqual(argv[argv.index("--model") + 1], "sonnet")
        self.assertEqual(argv[argv.index("--effort") + 1], "max")
        self.assertEqual(self.envs()[0]["CLAUDE_CODE_EFFORT_LEVEL"], "max")
        section = self.section(report)
        self.assertIn("实际施加 `sonnet`（来源：用户指定）；请求 `sonnet`", section)
        self.assertIn("实际施加 `max`（来源：用户指定）；请求 `max`；请求值，CLI 可能降级", section)
        self.assertIn("`claude`（model=sonnet，effort=max）", report)

    def test_every_canonical_effort_is_mapped(self):
        self.change()
        run_id = self.prepare(*sum((["--reviewer", f"claude:{level},effort={level}"]
                                    for level in ("low", "medium", "high", "xhigh", "max")), []),
                              "worktree")["run-id"]
        for level in ("low", "medium", "high", "xhigh", "max"):
            self.cli("run", run_id, "--reviewer", f"claude:{level}", code=0)
        efforts = [r["argv"][r["argv"].index("--effort") + 1] for r in self.receipts("claude")]
        self.assertEqual(efforts, ["low", "medium", "high", "xhigh", "max"])

    def test_non_canonical_effort_fails_before_any_call(self):
        self.change()
        result = self.cli("prepare", "--reviewer", "claude,effort=ultra", "worktree", code=2)
        self.assertIn("不是规范级别", result.stderr)
        self.assertIn("low、medium、high、xhigh、max", result.stderr)
        self.cli("--reviewer", "claude,effort=ultracode", "worktree", code=2)
        self.assertEqual(self.calls("claude"), 0)

    def test_rejected_model_fails_with_hint_and_never_switches(self):
        self.change()
        self.env["FAKE_CLAUDE_MODE"] = "envelope-error"
        self.env["FAKE_CLAUDE_RESULT"] = ("There's an issue with the selected model (nope). It may not "
                                          "exist or you may not have access to it.")
        report = self.one_step("--reviewer", "claude,model=nope", "worktree", code=2)
        section = self.section(report)
        self.assertIn("- 运行状态：failed", report)
        self.assertIn("模型被拒", section)
        self.assertIn("issue with the selected model", section)
        self.assertIn("实际施加 `nope`（来源：用户指定）", section)
        self.assertNotIn("`opus`", section)
        self.assertEqual(len(self.receipts("claude")), 1)

    # -- failures and hints ------------------------------------------------------------
    def test_not_logged_in_envelope_gives_login_hint(self):
        self.change()
        self.env["FAKE_CLAUDE_MODE"] = "envelope-error"
        report = self.one_step("--reviewer", "claude", "worktree", code=2)
        section = self.section(report)
        self.assertIn("运行错误：Claude Code 退出码 1", section)
        self.assertIn("未登录或登录失效", section)
        self.assertIn("claude auth status --text", section)
        self.assertIn("claude auth login", section)
        self.assertIn("Not logged in", section)
        self.assertNotIn("优先于本机登录", section)

    def test_inherited_bearer_token_is_named_in_login_hint(self):
        self.change()
        self.env["FAKE_CLAUDE_MODE"] = "envelope-error"
        self.env["FAKE_CLAUDE_RESULT"] = "Failed to authenticate. API Error: 401 Invalid bearer token"
        self.env["ANTHROPIC_AUTH_TOKEN"] = "placeholder-token-value"
        section = self.section(self.one_step("--reviewer", "claude", "worktree", code=2))
        self.assertIn("未登录或登录失效", section)
        self.assertIn("ANTHROPIC_AUTH_TOKEN，它优先于本机登录", section)
        self.assertNotIn("placeholder-token-value", section)

    def test_quota_exhausted_gives_quota_hint(self):
        self.change()
        self.env["FAKE_CLAUDE_MODE"] = "envelope-error"
        self.env["FAKE_CLAUDE_RESULT"] = "You've hit your session limit · resets 3:45pm"
        section = self.section(self.one_step("--reviewer", "claude", "worktree", code=2))
        self.assertIn("额度", section)
        self.assertIn("session limit", section)

    def test_generic_failure_exit_points_at_checks(self):
        self.change()
        self.env["FAKE_CLAUDE_MODE"] = "fail"
        self.env["FAKE_CLAUDE_STDERR"] = "boom\n"
        section = self.section(self.one_step("--reviewer", "claude", "worktree", code=2))
        self.assertIn("运行错误：Claude Code 退出码 8", section)
        self.assertIn("claude auth status --text", section)
        self.assertIn("claude --help", section)

    def test_missing_cli_gives_actionable_hint(self):
        self.remove_cli()
        self.change()
        report = self.one_step("--reviewer", "claude", "worktree", code=2)
        self.assertIn("PATH 中找不到本地 claude", report)
        self.assertIn("claude auth status --text", report)

    def test_bad_answer_fails_only_that_batch(self):
        self.two_batches()
        self.env["FAKE_CLAUDE_MODE"] = "bad-first"
        report = self.one_step("--reviewer", "claude", "repo", code=2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("- 完成批次：1 / 2", report)
        self.assertIn("批次 1 失败：Claude Code 答复不符合结果 schema", report)
        self.assertEqual(len(self.receipts("claude")), 2)

    def test_envelope_without_structured_output_is_invalid(self):
        self.change()
        for mode, text in (("missing", "structured_output"),
                           ("retries", "error_max_structured_output_retries")):
            with self.subTest(mode):
                self.env["FAKE_CLAUDE_MODE"] = mode
                report = self.one_step("--reviewer", "claude", "worktree", code=2)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn("批次 1 失败：Claude Code 答复不符合结果 schema", report)
                self.assertIn(text, report)

    def test_error_envelope_with_zero_exit_stops_the_reviewer(self):
        self.two_batches()
        self.env["FAKE_CLAUDE_MODE"] = "error0"
        section = self.section(self.one_step("--reviewer", "claude", "repo", code=2))
        self.assertIn("未登录或登录失效", section)
        self.assertIn("claude auth status --text", section)
        self.assertEqual(len(self.receipts("claude")), 1)

    def test_shared_validation_samples_through_envelope(self):
        samples = load_samples()
        for name, text in samples["repository"].items():
            self.write(name, text)
        run_id = self.prepare("--reviewer", "claude", *samples["scope"])["run-id"]
        for sample in samples["samples"]:
            with self.subTest(sample["id"]):
                self.payload("claude", sample.get("raw") or json.dumps(sample["answer"]))
                self.cli("run", run_id, "--reviewer", "claude")
                report = self.finalize(run_id, code=None)
                located = report.count("### claude-0")
                if sample["expect"] == "invalid":
                    self.assertIn("- 运行状态：failed", report)
                    self.assertIn("批次 1 失败：Claude Code 答复不符合结果 schema", report)
                    self.assertEqual(located, 0)
                elif sample["expect"] == "unlocated":
                    self.assertIn("- 运行状态：partial", report)
                    self.assertIn("待定位（", report)
                    self.assertEqual(located, sample["located"])
                else:
                    self.assertIn("- 运行状态：complete", report)
                    self.assertNotIn("待定位（", report)
                    self.assertEqual(located, sample["located"])

    # -- provider disclosure -----------------------------------------------------------
    def test_provider_is_disclosed_from_environment(self):
        self.change()
        cases = [
            ({}, "Anthropic（来源：适配器固定"),
            ({"ANTHROPIC_BASE_URL": "https://api.anthropic.com"}, "Anthropic（来源：适配器固定"),
            ({"CLAUDE_CODE_USE_BEDROCK": ""}, "Anthropic（来源：适配器固定"),
            ({"CLAUDE_CODE_USE_BEDROCK": "1"}, "Amazon Bedrock（来源：环境变量"),
            ({"CLAUDE_CODE_USE_VERTEX": "true"}, "Google Cloud Agent Platform（Vertex AI）（来源：环境变量"),
            ({"CLAUDE_CODE_USE_FOUNDRY": "1"}, "Microsoft Foundry（来源：环境变量"),
            ({"ANTHROPIC_BASE_URL": "https://gateway.example.test/v1"}, "unknown（来源：环境变量"),
            # Only the parsed hostname counts: lookalike prefixes are a gateway, not Anthropic.
            ({"ANTHROPIC_BASE_URL": "https://api.anthropic.com.gateway.example.test"}, "unknown（来源：环境变量"),
            ({"ANTHROPIC_BASE_URL": "https://api.anthropic.com@gateway.example.test/v1"}, "unknown（来源：环境变量"),
            ({"CLAUDE_CODE_USE_BEDROCK": "1", "ANTHROPIC_BEDROCK_BASE_URL": "https://gateway.example.test"},
             "unknown（来源：环境变量"),
            ({"CLAUDE_CODE_USE_BEDROCK": "1", "CLAUDE_CODE_USE_VERTEX": "1"}, "unknown（来源：环境变量"),
            ({"CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST": "1"}, "unknown（来源：环境变量"),
        ]
        base = dict(self.env)
        for extra, expected in cases:
            with self.subTest(extra):
                self.env = {**base, **extra}
                report = self.one_step("--reviewer", "claude", "worktree")
                self.assertIn(f"- 服务商：{expected}", self.section(report))

    def test_provider_reads_user_settings_env_without_leaking_values(self):
        self.change()
        gateway, token = "gateway-host.example.test", "settings-secret-token"
        cases = [
            (None, {}, "Anthropic（来源：适配器固定"),
            ({"env": {"ANTHROPIC_BASE_URL": f"https://{gateway}/v1", "ANTHROPIC_AUTH_TOKEN": token}}, {},
             "unknown（来源：环境变量；ANTHROPIC_BASE_URL（用户 settings.json 的 env）指向其他地址"),
            ({"env": {"CLAUDE_CODE_USE_BEDROCK": "1"}}, {},
             "Amazon Bedrock（来源：环境变量；CLAUDE_CODE_USE_BEDROCK（用户 settings.json 的 env）已开启"),
            ({"env": {"CLAUDE_CODE_USE_BEDROCK": "1", "ANTHROPIC_BEDROCK_BASE_URL": f"https://{gateway}"}}, {},
             "unknown（来源：环境变量；CLAUDE_CODE_USE_BEDROCK（用户 settings.json 的 env）已开启，"
             "但 ANTHROPIC_BEDROCK_BASE_URL（用户 settings.json 的 env）指向自定义端点"),
            ({"env": {"CLAUDE_CODE_USE_VERTEX": "1"}}, {"CLAUDE_CODE_USE_BEDROCK": "1"},
             "unknown（来源：环境变量；同时设置了 CLAUDE_CODE_USE_BEDROCK、CLAUDE_CODE_USE_VERTEX"),
            ({"env": {"CLAUDE_CODE_USE_BEDROCK": ""}}, {"CLAUDE_CODE_USE_BEDROCK": "1"},
             "unknown（来源：环境变量；进程环境与用户 settings.json 的 env 对 CLAUDE_CODE_USE_BEDROCK 取值不同"),
            ({"env": {"ANTHROPIC_BASE_URL": "https://api.anthropic.com"}}, {}, "Anthropic（来源：适配器固定"),
            ("{not json", {}, "Anthropic（来源：适配器固定"),
            ({"env": ["CLAUDE_CODE_USE_BEDROCK"]}, {}, "Anthropic（来源：适配器固定"),
            ({"env": {"CLAUDE_CODE_USE_BEDROCK": 1}}, {}, "Anthropic（来源：适配器固定"),
        ]
        base = dict(self.env)
        settings = self.claude_config / "settings.json"
        for value, extra, expected in cases:
            with self.subTest(value=value, extra=extra):
                settings.unlink(missing_ok=True)
                if value is not None:
                    self.user_settings(value)
                self.env = {**base, **extra}
                report = self.one_step("--reviewer", "claude", "worktree")
                self.assertIn(f"- 服务商：{expected}", self.section(report))
        for path in (self.repo / "reports" / "cross-review").rglob("*"):
            if path.is_file():
                text = path.read_text(encoding="utf-8", errors="replace")
                self.assertNotIn(gateway, text, path)
                self.assertNotIn(token, text, path)

    def test_provider_falls_back_to_home_settings_without_config_dir(self):
        self.change()
        del self.env["CLAUDE_CONFIG_DIR"]
        self.user_settings({"env": {"CLAUDE_CODE_USE_VERTEX": "1"}}, self.home / ".claude")
        report = self.one_step("--reviewer", "claude", "worktree")
        self.assertIn("- 服务商：Google Cloud Agent Platform（Vertex AI）（来源：环境变量；CLAUDE_CODE_USE_VERTEX"
                      "（用户 settings.json 的 env）已开启", self.section(report))

    # -- backends listing and regression fixture ---------------------------------------
    def test_backends_lists_claude_record(self):
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        claude = rows["claude"]
        self.assertEqual(claude["availability"], "installed")
        self.assertEqual(claude["cli_version"], VERSION)
        self.assertEqual(claude["structured_output"], "native-schema")
        self.assertEqual(claude["channel"], "stdout")
        self.assertEqual(claude["aliases"], ["claude-code"])
        self.assertEqual(claude["effort"]["supported"], ["low", "medium", "high", "xhigh", "max"])
        self.assertEqual(claude["defaults"]["model"], "opus")
        self.assertEqual(claude["defaults"]["effort"], "high")
        self.assertEqual(claude["defaults"]["retrieved"], "2026-11-29")
        self.assertTrue(all(source["url"].startswith("https://code.claude.com/docs/")
                            for source in claude["defaults"]["sources"]))
        self.assertIn(claude["evidence"]["level"], ("live", "help-only"))
        if claude["evidence"]["level"] == "live":
            self.assertEqual(claude["evidence"]["fixture"], "double-plus-two-v1")
        else:
            self.assertTrue(claude["evidence"]["reason"])
        self.assertTrue(claude["isolation"]["gaps"])
        before = json.dumps(claude["evidence"], sort_keys=True)
        self.remove_cli()
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        self.assertEqual(rows["claude"]["availability"], "not-installed")
        self.assertEqual(json.dumps(rows["claude"]["evidence"], sort_keys=True), before)
        text = self.cli("backends", code=0).stdout
        self.assertIn("\nclaude:\n", text)
        block = text.split("\nclaude:\n", 1)[1].split("\n\n", 1)[0]
        applied = next(line for line in block.splitlines() if line.startswith("  isolation-applied: "))
        self.assertIn("`--strict-mcp-config`", applied)
        self.assertIn("  isolation-gaps: ", block)

    def test_regression_fixture_through_stand_in(self):
        fixture = self.root / "fixture"
        result = subprocess.run([sys.executable, str(FIXTURE_SCRIPT), "build", str(fixture)],
                                env=self.env, capture_output=True, encoding="utf-8", check=True)
        self.assertEqual(json.loads(result.stdout)["target"], "mathutil.py:3")
        self.repo = fixture
        self.payload("claude", {"findings": [{"priority": "P1", "path": "mathutil.py", "layer": "commit",
                                              "line": 3, "problem": "n + 2", "verify": "double(3) == 6"}],
                                "limits": []})
        report = self.one_step("--reviewer", "claude", "commit", "HEAD")
        self.assertIn("### claude-001 [P1] `mathutil.py:3`", report)


class InlineSchemaGuardTest(unittest.TestCase):
    def test_schema_with_shell_metacharacters_is_refused(self):
        from backends.base import AdapterError
        from backends.claude import inline_schema
        self.assertEqual(inline_schema('{\n  "type": "object"\n}'), '{"type":"object"}')
        for text in ('{"description": "a & b"}', '{"pattern": "100%"}', '{"x": "a b"}'):
            with self.subTest(text), self.assertRaises(AdapterError):
                inline_schema(text)


if __name__ == "__main__":
    unittest.main()
