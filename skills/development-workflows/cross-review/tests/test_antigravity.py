"""Antigravity (agy) adapter (#83): stream-json print mode, native schema, plan mode and sandbox."""
import json
from pathlib import Path
import unittest

from support import Harness, load_samples

VERSION = "1.5.20"
MARKER = "Return the requested JSON structure.\n"

# Stand-in for agy 1.5.20 print mode with --input-format/--output-format stream-json: the prompt
# arrives as one NDJSON ``user`` event on stdin; stdout carries ``init``, ``step_update`` and a
# final ``result`` event whose ``structured_output`` holds the schema-enforced answer.
AGY_BODY = r'''
def flag(name):
    return argv[argv.index(name) + 1] if name in argv else None


assert flag("--input-format") == "stream-json" and flag("--output-format") == "stream-json", argv
message = json.loads(STDIN.splitlines()[0])
assert message["event"] == "user", message
PROMPT = message["message"]["content"]
model, effort = flag("--model"), flag("--effort")
ERROR_ENVELOPE = '{"event":"result","result":{"conversation_id":"","status":"ERROR","response":"","error":%s,"duration_seconds":0,"num_turns":0}}'


def emit(line):
    sys.stdout.write(line + "\n")


def fail(text, code=1):
    emit(ERROR_ENVELOPE % json.dumps(text))
    sys.stderr.write("error: " + text + "\n")
    sys.exit(code)


if MODE == "unknown-model":
    fail(f'invalid model selection (--model "{model}" --effort "{effort or ""}"): model {model} '
         'is not recognized as a known model or custom model in settings\nAvailable models:\n  Gemini 4 Neon (High)')
if MODE == "no-effort":
    fail(f'invalid model selection (--model "{model}" --effort "{effort}"): {model} has no "{effort}" '
         'effort (available: low, medium, high)')
if MODE == "auth":
    sys.stderr.write("error: authentication required: run agy interactively to sign in\n")
    sys.exit(1)
if MODE == "quota":
    fail("RESOURCE_EXHAUSTED: you have exhausted your model quota for this period")
init = {"cwd": os.getcwd(), "tools": ["ask_permission", "view_file"], "permission_mode": "request-review"}
if model:
    init["model"] = model
emit(json.dumps({"event": "init", "conversation_id": "c-1", "init": init}))
emit(json.dumps({"event": "step_update", "step_update": {"conversation_id": "c-1", "step_index": 0,
                                                         "state": "DONE", "step_type": "user_input"}}))
sys.stderr.write("agy: print mode diagnostics\n")
text = payload()
if MODE == "bad":
    emit(json.dumps({"event": "result", "result": {"conversation_id": "c-1", "status": "SUCCESS",
                                                   "response": "not json", "num_turns": 1}}))
elif MODE == "waiting":
    emit(json.dumps({"event": "result", "result": {"conversation_id": "c-1", "status": "WAITING",
                                                   "response": "", "error": "waiting on artifact review",
                                                   "num_turns": 1}}))
elif MODE != "missing":
    # The raw answer is spliced in as-is so malformed or duplicate-key answers reach the adapter.
    emit('{"event":"result","result":{"conversation_id":"c-1","status":"SUCCESS","response":'
         + json.dumps(text) + ',"structured_output":' + text + ',"num_turns":1}}')
'''

ISOLATION_FLAGS = ("--mode", "plan", "--sandbox", "--disable-slash-commands", "--settings",
                   "settings.json", "--json-schema", "schema.json")
# Flags that would bind a project, reuse a conversation or hand the run to a remote agent.
NEVER = ("--remote-agent", "--remote-control", "--new-project", "--project", "--continue", "-c",
         "--conversation", "-r", "--resume", "--add-dir", "--prompt-interactive", "-i",
         "--dangerously-skip-permissions", "-p", "--print", "--prompt")


class AntigravityTest(Harness):
    def setUp(self):
        super().setUp()
        self.env = {key: value for key, value in self.env.items()
                    if not key.startswith(("GEMINI_", "GOOGLE_", "ANTIGRAVITY_", "AGY_"))}
        self.fake("agy", AGY_BODY, VERSION)

    def change(self):
        self.write("app.py", "def double(n):\n    return n * 2\n")
        self.commit()
        self.write("app.py", "def double(n):\n    return n + 2\n")

    def finding(self, **extra):
        item = {"priority": "P1", "path": "app.py", "layer": "unstaged", "line": 2,
                "problem": "加 2 不是翻倍", "verify": "断言 double(3) == 6"}
        item.update(extra)
        return {"findings": [item], "limits": []}

    def section(self, report):
        return report.split("## 评审者 `antigravity`", 1)[1].split("## 覆盖与限制", 1)[0]

    def test_success_two_phase_reports_isolation_and_defaults(self):
        self.change()
        run_id = self.prepare("--reviewer", "antigravity", "--focus", "关注边界值", "worktree")["run-id"]
        self.payload("agy", self.finding())
        self.cli("run", run_id, "--reviewer", "antigravity", code=0)
        report = self.finalize(run_id)
        section = self.section(report)
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("- 后端：antigravity（Antigravity CLI）", section)
        self.assertIn("- CLI 版本：1.5.20", section)
        self.assertIn("### antigravity-001 [P1] `app.py:2`", section)
        self.assertIn("- model：实际施加 未施加（沿用 CLI 自身默认）（来源：CLI 默认）", section)
        self.assertIn("- effort：实际施加 `high`（来源：技能默认，检索 2026-11-29", section)
        self.assertIn("- 服务商：Google（来源：适配器固定", section)
        self.assertIn("原生 JSON Schema（`--json-schema`", section)
        self.assertIn("plan 模式（`--mode plan`）", section)
        self.assertIn("终端沙箱（`--sandbox`", section)
        self.assertIn("禁用斜杠命令与技能展开", section)
        self.assertIn("- 隔离缺口：", section)
        self.assertIn("hooks", section.split("- 隔离缺口：", 1)[1])
        self.assertIn("permission_mode=`request-review`", section)
        receipt = self.receipts("agy")[0]
        self.assertNotEqual(Path(receipt["cwd"]).resolve(), self.repo)
        self.assertEqual(sorted(receipt["files"]), ["schema.json", "settings.json"])
        settings = json.loads(receipt["files"]["settings.json"])
        self.assertEqual(settings["agentMode"], "plan")
        self.assertEqual(settings["toolPermission"], "strict")
        self.assertIs(settings["enableTerminalSandbox"], True)
        self.assertIs(settings["disableSlashCommands"], True)
        self.assertIs(settings["allowNonWorkspaceAccess"], False)
        for rule in ("read_file(*)", "write_file(*)", "command(*)", "mcp(*)", "read_url(*)",
                     "execute_url(*)"):
            self.assertIn(rule, settings["permissions"]["deny"])
        self.assertEqual(json.loads(receipt["files"]["schema.json"])["type"], "object")

    def test_prompt_travels_as_one_stream_json_message_on_stdin(self):
        self.change()
        self.one_step("--reviewer", "antigravity", "--focus", "原样传递", "worktree")
        receipt = self.receipts("agy")[0]
        lines = receipt["stdin"].splitlines()
        self.assertEqual(len(lines), 1)
        message = json.loads(lines[0])
        self.assertEqual(message["event"], "user")
        content = message["message"]["content"]
        self.assertIn("原样传递", content)
        self.assertIn("n + 2", content)
        evidence = json.loads(content.split(MARKER, 1)[1].strip().split("\n", 1)[0])["evidence"]
        self.assertEqual(evidence[0]["path"], "app.py")

    def test_alias_agy_selects_antigravity(self):
        self.change()
        report = self.one_step("--reviewer", "agy", "worktree")
        self.assertIn("## 评审者 `antigravity`", report)
        self.assertEqual(len(self.receipts("agy")), 1)

    def test_argv_is_fixed_isolated_and_free_of_user_text(self):
        self.write("app.py", "secret-evidence-marker = 1\n")
        self.one_step("--focus", "focus-marker-text", "--reviewer", "antigravity", "repo")
        receipt = self.receipts("agy")[0]
        self.assert_clean_argv(receipt, "secret-evidence-marker", "focus-marker-text")
        self.assertIn("secret-evidence-marker", receipt["stdin"])
        self.assertIn("focus-marker-text", receipt["stdin"])
        argv = receipt["argv"]
        for flag in ISOLATION_FLAGS:
            self.assertIn(flag, argv)
        self.assertEqual(argv[argv.index("--mode") + 1], "plan")
        self.assertEqual(argv[argv.index("--input-format") + 1], "stream-json")
        self.assertEqual(argv[argv.index("--output-format") + 1], "stream-json")
        for flag in NEVER:
            self.assertNotIn(flag, argv)
        for value in argv:
            for char in ' "%^&|<>':
                self.assertNotIn(char, value)

    def test_roster_model_and_effort_map_to_flags(self):
        self.change()
        report = self.one_step("--reviewer", "antigravity,model=gemini-4-neon-high,effort=xhigh", "worktree")
        argv = self.receipts("agy")[0]["argv"]
        self.assertEqual(argv[argv.index("--model") + 1], "gemini-4-neon-high")
        self.assertEqual(argv[argv.index("--effort") + 1], "xhigh")
        section = self.section(report)
        self.assertIn("实际施加 `gemini-4-neon-high`（来源：用户指定）；请求 `gemini-4-neon-high`", section)
        self.assertIn("实际施加 `xhigh`（来源：用户指定）", section)
        self.assertIn("model=`gemini-4-neon-high`", section)

    def test_default_run_passes_effort_but_no_model(self):
        self.change()
        self.one_step("--reviewer", "antigravity", "worktree")
        argv = self.receipts("agy")[0]["argv"]
        self.assertNotIn("--model", argv)
        self.assertEqual(argv[argv.index("--effort") + 1], "high")

    def test_every_canonical_effort_is_accepted_and_others_fail_before_any_call(self):
        self.change()
        result = self.cli("prepare", "--reviewer", "antigravity,effort=ultra", "worktree", code=2)
        self.assertIn("不是规范级别", result.stderr)
        self.assertIn("low、medium、high、xhigh、max", result.stderr)
        self.assertEqual(self.calls("agy"), 0)
        for level in ("low", "medium", "high", "xhigh", "max"):
            with self.subTest(level):
                self.one_step("--reviewer", f"antigravity,effort={level}", "worktree")
                argv = self.receipts("agy")[-1]["argv"]
                self.assertEqual(argv[argv.index("--effort") + 1], level)

    def test_effort_the_model_lacks_fails_with_hint_and_no_downgrade(self):
        self.change()
        self.env["FAKE_AGY_MODE"] = "no-effort"
        report = self.one_step("--reviewer", "antigravity,model=gemini-3.8-flash,effort=max", "worktree", code=2)
        section = self.section(report)
        self.assertIn("- 运行状态：failed", report)
        self.assertIn("所选模型不提供 effort=max", section)
        self.assertIn("不会自动降级", section)
        self.assertNotIn("模型被拒", section)
        self.assertEqual(len(self.receipts("agy")), 1)

    def test_rejected_model_fails_with_hint_and_no_switch(self):
        self.change()
        self.env["FAKE_AGY_MODE"] = "unknown-model"
        report = self.one_step("--reviewer", "antigravity,model=does-not-exist", "worktree", code=2)
        section = self.section(report)
        self.assertIn("- 运行状态：failed", report)
        self.assertIn("模型被拒", section)
        self.assertIn("agy models", section)
        self.assertIn("实际施加 `does-not-exist`（来源：用户指定）", section)
        self.assertEqual(len(self.receipts("agy")), 1)

    def test_authentication_required_asks_for_interactive_login(self):
        self.change()
        self.env["FAKE_AGY_MODE"] = "auth"
        report = self.one_step("--reviewer", "antigravity", "worktree", code=2)
        section = self.section(report)
        self.assertIn("Antigravity 退出码 1", section)
        self.assertIn("未登录", section)
        self.assertIn("先在交互式 `agy` 会话中完成登录", section)

    def test_quota_exhausted_hint(self):
        self.change()
        self.env["FAKE_AGY_MODE"] = "quota"
        report = self.one_step("--reviewer", "antigravity", "worktree", code=2)
        self.assertIn("额度用尽", self.section(report))

    def test_generic_failure_exit_points_at_login_and_help(self):
        self.change()
        self.env["FAKE_AGY_MODE"] = "fail"
        self.env["FAKE_AGY_STDERR"] = "panic: something odd\n"
        report = self.one_step("--reviewer", "antigravity", "worktree", code=2)
        section = self.section(report)
        self.assertIn("运行错误：Antigravity 退出码 8", section)
        self.assertIn("agy --help", section)

    def test_bad_answer_fails_the_batch(self):
        self.change()
        for mode, message in (("bad", "未返回 structured_output"), ("missing", "未找到 result 事件"),
                              ("waiting", "状态 WAITING")):
            with self.subTest(mode):
                self.env["FAKE_AGY_MODE"] = mode
                report = self.one_step("--reviewer", "antigravity", "worktree", code=2)
                section = self.section(report)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn("批次 1 失败：Antigravity 答复不符合结果 schema", section)
                self.assertIn(message, section)

    def test_missing_cli_gives_actionable_hint(self):
        for suffix in (".cmd", ".py", ""):
            (self.bin / f"agy{suffix}").unlink(missing_ok=True)
        self.change()
        report = self.one_step("--reviewer", "antigravity", "worktree", code=2)
        self.assertIn("PATH 中找不到本地 agy", report)
        self.assertIn("交互式 `agy`", report)
        self.assertEqual(self.calls("agy"), 0)

    def test_shared_validation_samples(self):
        samples = load_samples()
        for name, text in samples["repository"].items():
            self.write(name, text)
        run_id = self.prepare("--reviewer", "antigravity", *samples["scope"])["run-id"]
        for sample in samples["samples"]:
            with self.subTest(sample["id"]):
                self.payload("agy", sample.get("raw") or json.dumps(sample["answer"]))
                self.cli("run", run_id, "--reviewer", "antigravity")
                report = self.finalize(run_id, code=None if sample["expect"] != "valid" else 0)
                located = report.count("### antigravity-0")
                if sample["expect"] == "invalid":
                    self.assertIn("- 运行状态：failed", report)
                    self.assertIn("批次 1 失败：Antigravity 答复不符合结果 schema", report)
                    self.assertEqual(located, 0)
                elif sample["expect"] == "unlocated":
                    self.assertIn("- 运行状态：partial", report)
                    self.assertIn("待定位（", report)
                    self.assertEqual(located, sample["located"])
                else:
                    self.assertIn("- 运行状态：complete", report)
                    self.assertNotIn("待定位（", report)
                    self.assertEqual(located, sample["located"])

    def test_provider_disclosure_cases(self):
        self.change()
        cases = (
            ({}, "antigravity", "- 服务商：Google（来源：适配器固定；"),
            ({"GOOGLE_GEMINI_BASE_URL": "https://generativelanguage.googleapis.com"}, "antigravity",
             "- 服务商：Google（来源：适配器固定；"),
            ({"GOOGLE_GEMINI_BASE_URL": "https://gateway.example.test/v1"}, "antigravity",
             "- 服务商：unknown（来源：环境变量；GOOGLE_GEMINI_BASE_URL"),
            ({}, "antigravity,model=claude-opus-5-5", "合作方模型"),
        )
        for extra, spec, expected in cases:
            with self.subTest(spec=spec, env=extra):
                for key in ("GOOGLE_GEMINI_BASE_URL",):
                    self.env.pop(key, None)
                self.env.update(extra)
                section = self.section(self.one_step("--reviewer", spec, "worktree"))
                self.assertIn(expected, section)
        self.assertIn("- 服务商：Google（来源：适配器固定", section)

    def test_backends_lists_availability_and_evidence_separately(self):
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        agy = rows["antigravity"]
        self.assertEqual(agy["availability"], "installed")
        self.assertEqual(agy["cli_version"], VERSION)
        self.assertEqual(agy["structured_output"], "native-schema")
        self.assertEqual(agy["channel"], "stdout")
        self.assertEqual(agy["aliases"], ["agy"])
        self.assertIsNone(agy["defaults"]["model"])
        self.assertEqual(agy["defaults"]["effort"], "high")
        self.assertEqual(agy["defaults"]["retrieved"], "2026-11-29")
        self.assertTrue(agy["defaults"]["sources"])
        self.assertTrue(agy["defaults"]["note"])
        self.assertEqual(agy["effort"]["supported"], ["low", "medium", "high", "xhigh", "max"])
        self.assertTrue(agy["isolation"]["gaps"])
        evidence = agy["evidence"]
        self.assertIn(evidence["level"], ("live", "help-only"))
        if evidence["level"] == "live":
            for key in ("date", "cli_version", "fixture", "hit_target"):
                self.assertIn(key, evidence)
            self.assertEqual(evidence["fixture"], "double-plus-two-v1")
        else:
            self.assertTrue(evidence["reason"])
        before = json.dumps(evidence, sort_keys=True)
        for suffix in (".cmd", ".py", ""):
            (self.bin / f"agy{suffix}").unlink(missing_ok=True)
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        self.assertEqual(rows["antigravity"]["availability"], "not-installed")
        self.assertEqual(json.dumps(rows["antigravity"]["evidence"], sort_keys=True), before)


if __name__ == "__main__":
    unittest.main()
