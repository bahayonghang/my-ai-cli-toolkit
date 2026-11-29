"""Grok Build adapter (#82): headless single turn, prompt file, native JSON schema, stdout envelope."""
import json
import os
from pathlib import Path
import unittest

from support import Harness, load_samples

VERSION = "grok 1.0.94 (49fbe53cca3a)"
# Stand-in for `grok --prompt-file ... --output-format json --json-schema ...`. It prints the
# `--output-format json` object documented for 1.0.94 (text, stopReason, sessionId, requestId,
# cwd, modelUsage) plus the parsed `structured_output`, and diagnostics on stderr.
GROK_BODY = r'''
prompt = Path(argv[argv.index("--prompt-file") + 1]).read_text(encoding="utf-8")
batch = json.loads(prompt.split("Return the requested JSON structure.\n", 1)[1])
json.loads(argv[argv.index("--json-schema") + 1])
model = argv[argv.index("-m") + 1] if "-m" in argv else "grok-fixture-default"
used = os.environ.get("FAKE_GROK_USED_MODEL", model)
if os.environ.get("FAKE_GROK_WARN"):
    sys.stderr.write(os.environ["FAKE_GROK_WARN"] + "\n")
answer = payload()
if MODE == "bad-first" and batch["evidence"][0]["path"] == "a.py":
    MODE = "bad"
envelope = {"text": answer, "stopReason": "end_turn", "sessionId": "fixture-session",
            "requestId": "fixture-request", "cwd": os.getcwd(), "num_turns": 1,
            "modelUsage": {used: {"inputTokens": 10, "outputTokens": 5, "modelCalls": 1}}}
if MODE == "bad":
    print("this is not the json envelope")
elif MODE == "error-object":
    print(json.dumps({"type": "error", "message": "Couldn't start session: fixture"}))
elif MODE == "max-tokens":
    envelope["stopReason"] = "max_tokens"
    print(json.dumps(envelope))
elif MODE == "text-only":
    envelope["text"] = "Review complete.\n\n```json\n" + answer + "\n```\n"
    print(json.dumps(envelope))
elif MODE == "prose":
    envelope["text"] = "I found nothing worth reporting."
    print(json.dumps(envelope))
else:
    head = json.dumps(envelope)
    print(head[:-1] + ', "structured_output": ' + answer + "}")
'''
FINDING = {"priority": "P1", "path": "app.py", "layer": "unstaged", "line": 2,
           "problem": "加 2 不是翻倍", "verify": "断言 double(3) == 6"}
ISOLATION_FLAGS = ("--no-subagents", "--no-memory", "--disable-web-search", "--no-plan")
# Characters an argv value must not carry through a Windows `.cmd` shim.
SHIM_UNSAFE = set('"%^&|<> \t\r\n')


class GrokAdapterTest(Harness):
    def setUp(self):
        super().setUp()
        for key in list(self.env):
            if key.startswith(("XAI_", "GROK_")):
                del self.env[key]
        self.fake("grok", GROK_BODY, VERSION)

    def change(self):
        self.write("app.py", "def double(n):\n    return n * 2\n")
        self.commit()
        self.write("app.py", "def double(n):\n    return n + 2\n")

    def remove_grok(self):
        for suffix in (".cmd", ".py", ""):
            (self.bin / f"grok{suffix}").unlink(missing_ok=True)

    def section(self, report):
        return report.split("## 评审者 `grok`", 1)[1].split("## 覆盖与限制", 1)[0]

    def flag_value(self, argv, flag):
        return argv[argv.index(flag) + 1]

    # -- success path ------------------------------------------------------------------
    def test_success_reports_version_model_effort_provider_and_isolation(self):
        self.change()
        self.payload("grok", {"findings": [FINDING], "limits": []})
        report = self.one_step("--reviewer", "grok", "worktree")
        self.assertIn("- 运行状态：complete", report)
        section = self.section(report)
        self.assertIn(f"- CLI 版本：{VERSION}", section)
        self.assertIn("### grok-001 [P1] `app.py:2`", section)
        self.assertIn("实际施加 `grok-4.7`（来源：技能默认", section)
        self.assertIn("实际施加 `high`（来源：技能默认", section)
        self.assertIn("- CLI 输出中观测到：model=`grok-4.7`", section)
        self.assertIn("- 服务商：xAI（来源：适配器固定", section)
        self.assertIn("原生 JSON Schema（`--json-schema`", section)
        applied = next(line for line in section.splitlines() if line.startswith("- 已施加的隔离控制："))
        for text in ("--prompt-file", "--tools", "--disallowed-tools", "--deny", "dontAsk",
                     "--no-subagents", "--no-memory", "--disable-web-search", "--sandbox strict"):
            self.assertIn(text, applied)
        gaps = next(line for line in section.splitlines() if line.startswith("- 隔离缺口："))
        self.assertIn("MCP", gaps)
        self.assertIn("~/.grok/sessions", gaps)
        self.assertIn("Windows", gaps)
        receipt = self.receipts("grok")[0]
        self.assertNotEqual(Path(receipt["cwd"]).resolve(), self.repo)
        self.assertEqual(sorted(receipt["files"]), ["prompt.md", "schema.json"])
        self.assertEqual(self.flag_value(receipt["argv"], "--prompt-file"), "prompt.md")
        self.assertIn("n + 2", receipt["files"]["prompt.md"])
        self.assertEqual(receipt["stdin"], "")

    def test_argv_carries_isolation_but_no_evidence_focus_or_auto_approval(self):
        self.write("app.py", "secret-evidence-marker = 1\n")
        self.one_step("--focus", "focus-marker-text", "--reviewer", "grok", "repo")
        receipt = self.receipts("grok")[0]
        argv = receipt["argv"]
        self.assert_clean_argv(receipt, "secret-evidence-marker", "focus-marker-text")
        for flag in ("--always-approve", "--yolo", "bypassPermissions", "acceptEdits", "--trust",
                     "-p", "--single", "--prompt-json", "--add-dir", "--worktree", "-w"):
            self.assertNotIn(flag, argv)
        self.assertIn("secret-evidence-marker", receipt["files"]["prompt.md"])
        self.assertIn("focus-marker-text", receipt["files"]["prompt.md"])
        for flag in ISOLATION_FLAGS:
            self.assertIn(flag, argv)
        self.assertEqual(self.flag_value(argv, "--output-format"), "json")
        self.assertEqual(self.flag_value(argv, "--permission-mode"), "dontAsk")
        self.assertEqual(self.flag_value(argv, "--sandbox"), "strict")
        self.assertEqual(self.flag_value(argv, "--tools"), "read_file,grep,list_dir")
        removed = self.flag_value(argv, "--disallowed-tools").split(",")
        for tool in ("run_terminal_cmd", "write", "search_replace", "web_search", "web_fetch",
                     "task", "Agent", "Shell", "StrReplace", "Delete", "CallMcpTool"):
            self.assertIn(tool, removed)
        denied = [argv[i + 1] for i, item in enumerate(argv) if item == "--deny"]
        for rule in ("Bash", "Edit", "Write", "Read", "Grep", "WebFetch", "WebSearch", "MCPTool"):
            self.assertIn(rule, denied)
        # The schema travels as minified JSON text, the only form --json-schema accepts, and it
        # arrives intact through the Windows .cmd shim.
        schema = self.flag_value(argv, "--json-schema")
        self.assertEqual(json.loads(schema), json.loads(receipt["files"]["schema.json"]))
        self.assertFalse(set(schema) & (SHIM_UNSAFE - {'"'}))
        for value in argv:
            if value != schema:
                self.assertFalse(set(value) & SHIM_UNSAFE, value)

    def test_roster_model_and_effort_reach_argv_and_report(self):
        self.change()
        report = self.one_step("--reviewer", "grok,model=grok-4.6,effort=xhigh", "worktree")
        argv = self.receipts("grok")[0]["argv"]
        self.assertEqual(self.flag_value(argv, "-m"), "grok-4.6")
        self.assertEqual(self.flag_value(argv, "--reasoning-effort"), "xhigh")
        section = self.section(report)
        self.assertIn("实际施加 `grok-4.6`（来源：用户指定）；请求 `grok-4.6`", section)
        self.assertIn("实际施加 `xhigh`（来源：用户指定）", section)
        self.assertIn("- 服务商：xAI（来源：适配器固定", section)

    def test_unsupported_effort_fails_before_any_call(self):
        self.change()
        report = self.one_step("--reviewer", "grok,effort=max", "worktree", code=2)
        self.assertEqual(self.calls("grok"), 0)
        self.assertIn("- 运行状态：failed", report)
        self.assertIn("Grok Build 不支持 effort=max；可选级别：low、medium、high、xhigh。未调用 CLI。", report)

    # -- answers -----------------------------------------------------------------------
    def test_json_in_text_is_never_used_when_structured_output_is_absent(self):
        # Without structured_output the native schema was not enforced: no guessing from text.
        self.change()
        self.payload("grok", {"findings": [FINDING], "limits": ["只看到了一处改动"]})
        self.env["FAKE_GROK_MODE"] = "text-only"
        report = self.one_step("--reviewer", "grok", "worktree", code=2)
        self.assertIn("- 运行状态：failed", report)
        self.assertIn("没有 structured_output（原生 JSON Schema 未生效）", report)
        self.assertNotIn("### grok-001", report)

    def test_bad_answer_fails_only_that_batch(self):
        self.write("a.py", "# a\n" + "a = 1\n" * 7000)
        self.write("b.py", "# b\n" + "b = 2\n" * 7000)
        run_id = self.prepare("--reviewer", "grok", "repo")["run-id"]
        self.payload("grok", {"findings": [{"priority": "P2", "path": "b.py", "layer": "file", "line": 2,
                                            "problem": "常量重复", "verify": "检查 b.py:2"}], "limits": []})
        self.env["FAKE_GROK_MODE"] = "bad-first"
        self.cli("run", run_id, "--reviewer", "grok", code=2)
        report = self.finalize(run_id, code=2)
        self.assertEqual(len(self.receipts("grok")), 2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("批次 1 失败：Grok Build 答复不符合结果 schema", report)
        self.assertIn("### grok-001 [P2] `b.py:2`", report)
        self.assertIn("- 完成批次：1 / 2", report)

    def test_unusable_envelopes_fail_the_batch(self):
        cases = {"error-object": "Couldn't start session", "max-tokens": "stopReason=max_tokens",
                 "prose": "没有 structured_output"}
        for mode, message in cases.items():
            with self.subTest(mode):
                self.setUp()
                self.change()
                self.env["FAKE_GROK_MODE"] = mode
                report = self.one_step("--reviewer", "grok", "worktree", code=2)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn("批次 1 失败：Grok Build 答复不符合结果 schema", report)
                self.assertIn(message, report)

    def test_shared_validation_samples_through_the_envelope(self):
        samples = load_samples()
        for name, text in samples["repository"].items():
            self.write(name, text)
        run_id = self.prepare("--reviewer", "grok", *samples["scope"])["run-id"]
        for sample in samples["samples"]:
            with self.subTest(sample["id"]):
                self.payload("grok", sample.get("raw") or json.dumps(sample["answer"]))
                self.cli("run", run_id, "--reviewer", "grok")
                report = self.finalize(run_id, code=None if sample["expect"] != "valid" else 0)
                located = report.count("### grok-0")
                if sample["expect"] == "invalid":
                    self.assertIn("- 运行状态：failed", report)
                    self.assertIn("批次 1 失败：Grok Build 答复不符合结果 schema", report)
                    self.assertEqual(located, 0)
                elif sample["expect"] == "unlocated":
                    self.assertIn("- 运行状态：partial", report)
                    self.assertIn("待定位（", report)
                    self.assertEqual(located, sample["located"])
                else:
                    self.assertIn("- 运行状态：complete", report)
                    self.assertNotIn("待定位（", report)
                    self.assertEqual(located, sample["located"])

    # -- failures and hints ------------------------------------------------------------
    def test_failure_exits_give_actionable_hints(self):
        cases = {
            "Not signed in. Run `grok login` to authenticate.\n": "未登录或登录失效",
            "Error: status 402: You're out of credits or over your spending limit.\n": "额度用尽",
            "Error: Unknown model: grok-nope\n": "模型被拒",
            "Error: something unexpected\n": "检查 grok models 和 grok --help",
        }
        for stderr, hint in cases.items():
            with self.subTest(hint):
                self.setUp()
                self.change()
                self.env["FAKE_GROK_MODE"] = "fail"
                self.env["FAKE_GROK_EXIT"] = "1"
                self.env["FAKE_GROK_STDERR"] = stderr
                report = self.one_step("--reviewer", "grok", "worktree", code=2)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn("运行错误：Grok Build 退出码 1", report)
                self.assertIn(hint, report)
                self.assertEqual(len(self.receipts("grok")), 1)

    def test_quota_hint_is_an_availability_failure_without_model_switch(self):
        self.change()
        self.env.update(FAKE_GROK_MODE="fail", FAKE_GROK_EXIT="1",
                        FAKE_GROK_STDERR="You've hit the credit limit for your plan. (HTTP 402)\n")
        report = self.one_step("--reviewer", "grok", "worktree", code=2)
        self.assertIn("可用性失败", report)
        self.assertIn("不会自动换用更弱的模型", report)
        self.assertIn("grok usage", report)
        argv = self.receipts("grok")[0]["argv"]
        self.assertEqual(self.flag_value(argv, "-m"), "grok-4.7")

    def test_silent_model_fallback_fails_the_reviewer(self):
        cases = {"observed": ("", "grok-4.7"),
                 "warning": ("Requested model not found, falling back to current default model", None)}
        for name, (warning, used) in cases.items():
            with self.subTest(name):
                self.setUp()
                self.change()
                self.payload("grok", {"findings": [FINDING], "limits": []})
                if warning:
                    self.env["FAKE_GROK_WARN"] = warning
                if used:
                    self.env["FAKE_GROK_USED_MODEL"] = used
                report = self.one_step("--reviewer", "grok,model=grok-nope", "worktree", code=2)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn("模型被拒", report)
                self.assertNotIn("### grok-001", report)
                self.assertIn("实际施加 `grok-nope`（来源：用户指定）", report)
                self.assertEqual(len(self.receipts("grok")), 1)

    def test_missing_cli_gives_actionable_hint(self):
        self.remove_grok()
        self.change()
        report = self.one_step("--reviewer", "grok", "worktree", code=2)
        self.assertIn("PATH 中找不到本地 grok", report)
        self.assertIn("grok models", report)

    def test_sandbox_not_enforced_warning_is_observed(self):
        self.change()
        self.env["FAKE_GROK_WARN"] = "warning: sandbox could not be applied: unsupported platform"
        report = self.one_step("--reviewer", "grok", "worktree")
        self.assertIn("sandbox=`not-enforced`", self.section(report))

    # -- provider disclosure -----------------------------------------------------------
    def test_provider_cases(self):
        cases = [
            ({}, "grok", "- 服务商：xAI（来源：适配器固定"),
            ({"GROK_XAI_API_BASE_URL": "https://us.api.x.ai/v1"}, "grok", "- 服务商：xAI（来源：适配器固定"),
            ({"GROK_CLI_CHAT_PROXY_BASE_URL": "https://cli-chat-proxy.grok.com/v1"}, "grok",
             "- 服务商：xAI（来源：适配器固定"),
            ({}, "grok,model=my-local-llama", "- 服务商：unknown（来源：显式指定"),
            ({"GROK_MODELS_BASE_URL": "https://gateway.example.test/v1"}, "grok",
             "- 服务商：unknown（来源：环境变量；GROK_MODELS_BASE_URL"),
            ({"GROK_CLI_CHAT_PROXY_BASE_URL": "https://grok-proxy.example.test/v1"}, "grok",
             "- 服务商：unknown（来源：环境变量；GROK_CLI_CHAT_PROXY_BASE_URL"),
            ({"GROK_CONFIG": '{"endpoints": {"models_base_url": "https://gateway.example.test/v1"}}'},
             "grok", "- 服务商：unknown（来源：环境变量；GROK_CONFIG"),
        ]
        for env, spec, expected in cases:
            with self.subTest(env=env, spec=spec):
                self.setUp()
                self.change()
                self.env.update(env)
                self.env["FAKE_GROK_USED_MODEL"] = spec.partition("model=")[2] or "grok-4.7"
                report = self.one_step("--reviewer", spec, "worktree")
                self.assertIn(expected, self.section(report))

    # -- backends listing --------------------------------------------------------------
    def test_backends_lists_grok_availability_defaults_and_evidence(self):
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        grok = rows["grok"]
        self.assertEqual(grok["availability"], "installed")
        self.assertEqual(grok["cli_version"], VERSION)
        self.assertEqual(grok["structured_output"], "native-schema")
        self.assertEqual(grok["channel"], "stdout")
        self.assertEqual(grok["effort"]["supported"], ["low", "medium", "high", "xhigh"])
        self.assertEqual(grok["defaults"]["model"], "grok-4.7")
        self.assertEqual(grok["defaults"]["effort"], "high")
        self.assertEqual(grok["defaults"]["retrieved"], "2026-11-29")
        self.assertTrue(all(source["url"].startswith("https://docs.x.ai/")
                            for source in grok["defaults"]["sources"]))
        self.assertTrue(grok["isolation"]["gaps"])
        evidence = grok["evidence"]
        self.assertIn(evidence["level"], ("live", "help-only"))
        if evidence["level"] == "live":
            self.assertEqual(evidence["fixture"], "double-plus-two-v1")
        else:
            self.assertTrue(evidence["reason"])
        before = json.dumps(evidence, sort_keys=True)
        self.remove_grok()
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        self.assertEqual(rows["grok"]["availability"], "not-installed")
        self.assertEqual(json.dumps(rows["grok"]["evidence"], sort_keys=True), before)
        text = self.cli("backends", code=0).stdout
        self.assertIn("\ngrok:\n", text)
        self.assertIn("https://docs.x.ai/", text)


if __name__ == "__main__":
    unittest.main()
