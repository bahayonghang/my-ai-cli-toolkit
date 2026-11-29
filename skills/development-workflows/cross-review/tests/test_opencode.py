"""OpenCode adapter (#86): `run` with a server private to this run, prompt-constrained JSON."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import unittest

from support import SKILL, Harness, load_samples

FIXTURE_SCRIPT = SKILL / "scripts" / "regression_fixture.py"
MARKER = "Return the requested JSON structure.\n"
# OpenCode reads provider credentials and server settings from many variables; none may reach a test.
KEY_SUFFIXES = ("_API_KEY", "_AUTH_TOKEN", "_OAUTH_TOKEN", "_BEARER_TOKEN_BEDROCK")
PROVIDER_PREFIXES = ("OPENCODE_", "AWS_", "AZURE_", "CLOUDFLARE_", "GOOGLE_", "GEMINI_", "XAI_",
                     "OPENROUTER_", "GITHUB_TOKEN", "GH_TOKEN")
ISOLATION = ("run", "--standalone", "--format", "json", "--agent", "plan", "--archived", "--title",
             "cross-review")
VALUE_FLAGS = ("--format", "--agent", "--title", "-m")
NEVER = ("--auto", "--server", "--continue", "-c", "--session", "-s", "--fork", "--worktree", "-w",
         "--file", "-f", "--thinking", "--prompt", "--model", "--dangerously-skip-permissions",
         "--print-logs", "--wizard")

# Stand-in for `opencode run --standalone --format json`: the JSON Lines events of OpenCode 2.4.2.
OPENCODE_BODY = r'''
import subprocess

HEARTBEAT = "import sys, time\nfrom pathlib import Path\nbeat = Path(sys.argv[1])\nwhile True:\n    beat.write_text(str(time.time()), encoding='utf-8')\n    time.sleep(0.2)\n"
config = Path(".opencode", "opencode.json")
with open(os.path.join(os.environ["RECEIPTS"], "opencode.extra.jsonl"), "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"config": config.read_text(encoding="utf-8") if config.is_file() else None,
                             "pwd": os.environ.get("PWD")}) + "\n")
if MODE == "hang":
    beat = os.environ["FAKE_OPENCODE_BEAT"]
    server = subprocess.Popen([sys.executable, "-c", HEARTBEAT, beat])
    Path(beat + ".pid").write_text(str(server.pid), encoding="utf-8")
    time.sleep(30)

SESSION = "ses_fixture"
EOL = "\r\n" if os.name == "nt" else "\n"
TOKENS = {"input": 10, "output": 5, "reasoning": 0, "cache": {"read": 0, "write": 0}}
text = payload()
if MODE == "bad-first" and len(Path(os.environ["RECEIPTS"], "opencode.jsonl").read_text(encoding="utf-8").splitlines()) == 1:
    text = "先说明结论：\n" + text
lines = []


def emit(kind, **data):
    lines.append(json.dumps({"type": kind, "timestamp": 1764374400000 + len(lines), "sessionID": SESSION, **data},
                            ensure_ascii=False))


def step(kind, message, **rest):
    emit("step_start" if kind == "step-start" else "step_finish",
         part={"id": f"prt_{message}_{kind}", "sessionID": SESSION, "messageID": message, "type": kind, **rest})


def say(message, value, ordinal=0, part_id=None):
    emit("text", part={"id": part_id or f"prt_{message}_text-{ordinal}", "sessionID": SESSION,
                       "messageID": message, "type": "text", "text": value, "time": {"start": 1, "end": 2}})


def finish(out, code=0):
    sys.stdout.flush()
    sys.stdout.buffer.write(out.encode("utf-8"))
    sys.stdout.flush()
    sys.exit(code)


if MODE in ("error", "error-exit0"):
    step("step-start", "msg_1", snapshot="s0")
    say("msg_1", "quota 429 unauthorized rate limit")
    lines.append(json.dumps({"type": "error", "timestamp": 1, "sessionID": SESSION,
                             "error": {"type": "unknown",
                                       "message": os.environ.get("FAKE_OPENCODE_ERROR", "fixture error")}}))
    finish(EOL.join(lines) + "\n", 0 if MODE == "error-exit0" else 1)
if MODE == "permission":
    sys.stderr.write("! permission requested: shell (git status); auto-rejecting\n")
step("step-start", "msg_1", snapshot="s0")
say("msg_1", '先读取文件确认上下文：{"findings": [], "limits": []}')
emit("tool_use", part={"partID": "prt_tool", "sessionID": SESSION, "messageID": "msg_1", "type": "tool",
                       "id": "call_1", "tool": "read",
                       "state": {"status": "error", "input": {"path": "app.py"},
                                 "error": "Blocked by configuration policy", "metadata": {},
                                 "time": {"start": 1, "end": 2}}})
step("step-finish", "msg_1", reason="tool-calls", snapshot="s1", cost=0, tokens=TOKENS)
if MODE == "retry":
    emit("retry", messageID="msg_2", attempt=1, nextRetryAt=2, error={"type": "provider", "message": "overloaded"})
if MODE != "no-final":
    step("step-start", "msg_2", snapshot="s1")
    if MODE == "split-text":
        say("msg_2", text[:10], part_id="prt_live")
        say("msg_2", text[10:])
    elif MODE == "two-texts":
        say("msg_2", text, 0)
        say("msg_2", text, 1)
    elif MODE != "no-text":
        say("msg_2", text)
    reason = {"length": "length", "tool-calls-final": "tool-calls", "content-filter": "content-filter"}.get(MODE, "stop")
    if MODE != "no-finish":
        step("step-finish", "msg_2", reason=reason, snapshot="s2", cost=0.001, tokens=TOKENS)
out = EOL.join(lines) + EOL
if MODE == "truncated-stream":
    out = EOL.join(lines[:-2]) + EOL + lines[-2][:len(lines[-2]) // 2]
if MODE == "plain":
    out = text + "\n"
sys.stderr.write("opencode fixture diagnostics\n")
finish(out)
'''


def answer(path="app.py", layer="unstaged", line=2, problem="加 2 不是翻倍"):
    return {"findings": [{"priority": "P1", "path": path, "layer": layer, "line": line,
                          "problem": problem, "verify": "断言 double(3) == 6"}], "limits": []}


def section(report, key="opencode"):
    return report.split(f"## 评审者 `{key}`", 1)[1].split("## 覆盖与限制", 1)[0]


def item(part, label):
    return part.split(f"- {label}：", 1)[1].split("\n", 1)[0]


def alive(path, wait=1.0):
    """True while the heartbeat file keeps changing."""
    before = path.read_text(encoding="utf-8") if path.exists() else None
    time.sleep(wait)
    return path.exists() and path.read_text(encoding="utf-8") != before


def kill(pid):
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, timeout=10)
        else:
            os.kill(pid, 9)
    except (OSError, subprocess.SubprocessError):
        pass


class OpenCodeTest(Harness):
    def setUp(self):
        super().setUp()
        for key in list(self.env):
            if key.endswith(KEY_SUFFIXES) or key.startswith(PROVIDER_PREFIXES):
                del self.env[key]
        self.fake("opencode", OPENCODE_BODY, "opencode v2.4.2")

    def change(self):
        self.write("app.py", "def double(n):\n    return n * 2\n")
        self.commit()
        self.write("app.py", "def double(n):\n    return n + 2\n")

    def remove_opencode(self):
        for suffix in (".cmd", ".py", ""):
            (self.bin / f"opencode{suffix}").unlink(missing_ok=True)

    def extras(self):
        path = self.receipts_dir / "opencode.extra.jsonl"
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()] if path.exists() else []

    def sample_run(self):
        samples = load_samples()
        for name, text in samples["repository"].items():
            self.write(name, text)
        return samples, self.prepare("--reviewer", "opencode", *samples["scope"])["run-id"]

    # -- success, prompt and report ------------------------------------------------------
    def test_two_phase_success_takes_the_final_message_and_reports_controls(self):
        self.change()
        run_id = self.prepare("--reviewer", "opencode", "--focus", "关注边界值", "worktree")["run-id"]
        self.assertEqual(self.calls("opencode"), 0)
        self.payload("opencode", answer())
        self.cli("run", run_id, "--reviewer", "opencode", code=0)
        report = self.finalize(run_id)
        part = section(report)
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("- 后端：opencode（OpenCode CLI）", part)
        self.assertIn("- CLI 版本：opencode v2.4.2", part)
        self.assertIn("### opencode-001 [P1] `app.py:2`", part)
        self.assertIn("- 结构化输出：提示约束 JSON", part)
        applied = item(part, "已施加的隔离控制")
        for control in ("`--standalone`", "`--agent plan`", "`.opencode/opencode.json`", "`--archived`",
                        "`PWD`", "`tool.use`", "`mcp.use`", "`skill.use`"):
            self.assertIn(control, applied)
        gaps = item(part, "隔离缺口")
        for gap in ("只读", "用户级配置", "会话", "plugin.use"):
            self.assertIn(gap, gaps)
        self.assertIn("未施加（沿用 CLI 自身默认）（来源：CLI 默认）；请求 未指定", item(part, "model"))
        self.assertIn("未施加（沿用 CLI 自身默认）（来源：CLI 默认）；请求 未指定", item(part, "effort"))
        self.assertIn("- 服务商：unknown（来源：无法核实", part)
        receipt = self.receipts("opencode")[0]
        self.assertNotEqual(receipt["cwd"], str(self.repo))
        self.assertEqual(sorted(receipt["files"]), ["schema.json"])
        extra = self.extras()[0]
        self.assertEqual(Path(extra["pwd"]).resolve(), Path(receipt["cwd"]).resolve())
        config = json.loads(extra["config"])
        deny_all = {"action": "*", "resource": "*", "effect": "deny"}
        self.assertEqual(config["permissions"], [deny_all])
        self.assertEqual(config["agents"]["plan"]["permissions"], [deny_all])
        policies = {(entry["action"], entry["resource"], entry["effect"]) for entry in config["policies"]}
        for action in ("tool.use", "mcp.use", "skill.use", "websearch.use"):
            self.assertIn((action, "*", "deny"), policies)
        self.assertFalse(any(entry["effect"] == "allow" for entry in config["policies"]))
        self.assertIs(config["snapshots"], False)
        prompt = receipt["stdin"]
        batch = json.loads(prompt.split(MARKER, 1)[1].split("\n", 1)[0])
        self.assertEqual(batch["focus"], "关注边界值")
        self.assertEqual(batch["evidence"][0]["path"], "app.py")
        contract = prompt.split(MARKER, 1)[1].split("\n", 1)[1]
        self.assertIn("exactly one JSON object", contract)
        self.assertIn('"additionalProperties": false', contract)

    def test_argv_applies_isolation_and_carries_no_user_text(self):
        self.write("app.py", "secret-evidence-marker = 1\n")
        self.one_step("--focus", "focus-marker-text", "--reviewer", "opencode", "repo")
        receipt = self.receipts("opencode")[0]
        argv = receipt["argv"]
        self.assert_clean_argv(receipt, "secret-evidence-marker", "focus-marker-text")
        self.assertEqual(argv[0], "run")
        for flag in ISOLATION:
            self.assertIn(flag, argv)
        for flag in NEVER:
            self.assertNotIn(flag, argv)
        self.assertEqual(argv[argv.index("--format") + 1], "json")
        self.assertEqual(argv[argv.index("--agent") + 1], "plan")
        values = {argv.index(name) + 1 for name in VALUE_FLAGS if name in argv}
        positional = [arg for index, arg in enumerate(argv[1:], 1)
                      if index not in values and not arg.startswith("-")]
        self.assertEqual(positional, [], "the prompt must not travel as a message argument")
        self.assertIn("secret-evidence-marker", receipt["stdin"])
        self.assertIn("focus-marker-text", receipt["stdin"])

    def test_unattended_permission_rejection_and_retries_do_not_block_the_answer(self):
        self.change()
        for mode in ("permission", "retry", "split-text", "no-finish"):
            with self.subTest(mode):
                self.env["FAKE_OPENCODE_MODE"] = mode
                self.payload("opencode", answer())
                report = self.one_step("--reviewer", "opencode", "worktree")
                self.assertIn("- 运行状态：complete", report)
                self.assertIn("### opencode-001 [P1] `app.py:2`", report)

    # -- model, effort and provider ------------------------------------------------------
    def test_model_and_effort_map_to_model_variant(self):
        self.change()
        report = self.one_step("--reviewer", "opencode,model=openai/gpt-test,effort=xhigh", "worktree")
        argv = self.receipts("opencode")[0]["argv"]
        self.assertEqual(argv[argv.index("-m") + 1], "openai/gpt-test#xhigh")
        part = section(report)
        self.assertIn("实际施加 `openai/gpt-test`（来源：用户指定）；请求 `openai/gpt-test`", part)
        self.assertIn("实际施加 `xhigh`（来源：用户指定）；请求 `xhigh`", part)
        self.assertIn("`-m openai/gpt-test#xhigh`", item(part, "effort"))
        self.one_step("--reviewer", "opencode:plain,model=anthropic/claude-x", "worktree")
        argv = self.receipts("opencode")[1]["argv"]
        self.assertEqual(argv[argv.index("-m") + 1], "anthropic/claude-x")
        self.one_step("--reviewer", "opencode:bare", "worktree")
        self.assertNotIn("-m", self.receipts("opencode")[2]["argv"])

    def test_effort_without_model_is_not_applied(self):
        self.change()
        report = self.one_step("--reviewer", "opencode,effort=high", "worktree")
        argv = self.receipts("opencode")[0]["argv"]
        self.assertNotIn("-m", argv)
        self.assertFalse(any("#" in arg for arg in argv))
        effort = item(section(report), "effort")
        self.assertIn("实际施加 未施加（沿用 CLI 自身默认）", effort)
        self.assertIn("请求 `high`", effort)
        self.assertIn("未施加（需指定模型）", effort)
        self.assertIn("- 运行状态：complete", report)

    def test_unusable_model_or_effort_fails_before_any_call(self):
        self.change()
        cases = {
            "opencode,model=gpt-test": "`provider/model`",
            "opencode,model=openai/gpt-test#high,effort=low": "已带 `#variant`",
        }
        for spec, reason in cases.items():
            with self.subTest(spec):
                report = self.one_step("--reviewer", spec, "worktree", code=2)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn(reason, section(report))
                self.assertIn("未调用 CLI", section(report))
        for effort in ("off", "minimal", "ultra"):
            with self.subTest(effort):
                result = self.cli("prepare", "--reviewer", f"opencode,effort={effort}", "worktree", code=2)
                self.assertIn("不是规范级别；可选：low、medium、high、xhigh、max", result.stderr)
        self.assertEqual(self.calls("opencode"), 0)
        report = self.one_step("--reviewer", "opencode,model=openai/gpt-test#high", "worktree")
        argv = self.receipts("opencode")[0]["argv"]
        self.assertEqual(argv[argv.index("-m") + 1], "openai/gpt-test#high")
        self.assertIn("- 运行状态：complete", report)

    def test_provider_is_disclosed_from_model_prefix_or_unknown(self):
        self.change()
        cases = (
            ("opencode,model=openai/gpt-a", "- 服务商：openai（来源：显式指定"),
            ("opencode,model=openrouter/anthropic/claude-b,effort=high", "- 服务商：openrouter（来源：显式指定"),
            ("opencode", "- 服务商：unknown（来源：无法核实"),
        )
        for spec, expected in cases:
            with self.subTest(spec):
                report = self.one_step("--reviewer", spec, "worktree")
                self.assertIn(expected, section(report))
        self.assertIn("不报告实际模型", section(report))

    # -- strict extraction and shared validation ----------------------------------------
    def test_shared_validation_samples_through_prompt_constrained_json(self):
        samples, run_id = self.sample_run()
        for sample in samples["samples"]:
            with self.subTest(sample["id"]):
                self.payload("opencode", sample.get("raw") or json.dumps(sample["answer"]))
                self.cli("run", run_id, "--reviewer", "opencode")
                report = self.finalize(run_id, code=None if sample["expect"] != "valid" else 0)
                located = report.count("### opencode-0")
                if sample["expect"] == "invalid":
                    self.assertIn("- 运行状态：failed", report)
                    self.assertIn("批次 1 失败：OpenCode 答复不符合结果 schema", report)
                    self.assertEqual(located, 0)
                elif sample["expect"] == "unlocated":
                    self.assertIn("- 运行状态：partial", report)
                    self.assertIn("待定位（", report)
                    self.assertEqual(located, sample["located"])
                else:
                    self.assertIn("- 运行状态：complete", report)
                    self.assertNotIn("待定位（", report)
                    self.assertEqual(located, sample["located"])

    def test_extraction_is_strict_and_never_repairs(self):
        _, run_id = self.sample_run()
        valid = json.dumps(answer(layer="file"), ensure_ascii=False)
        cases = {
            "prose-before": ("ok", "以下是评审结果：\n" + valid, "JSON 之前有多余文本"),
            "prose-after": ("ok", valid + "\n以上。", "JSON 之后有多余文本"),
            "fenced": ("ok", "```json\n" + valid + "\n```", "Markdown 代码围栏"),
            "truncated-json": ("ok", valid[:-7], "JSON 不完整"),
            "blank": ("ok", "   ", "最终答复为空"),
            "two-text-parts": ("two-texts", valid, "多个 JSON 值"),
            "length-stop": ("length", valid, "答复被截断"),
            "content-filter": ("content-filter", valid, "reason=content-filter"),
            "tool-calls-last": ("tool-calls-final", valid, "reason=tool-calls"),
            "no-final-message": ("no-final", valid, "reason=tool-calls"),
            "no-text": ("no-text", valid, "最终助手消息没有文本"),
            "truncated-stream": ("truncated-stream", valid, "不是完整的 JSON 记录"),
            "plain-stdout": ("plain", valid, "不是 OpenCode 事件"),
        }
        for name, (mode, text, reason) in cases.items():
            with self.subTest(name):
                self.env["FAKE_OPENCODE_MODE"] = mode
                self.payload("opencode", text)
                self.cli("run", run_id, "--reviewer", "opencode", code=2)
                report = self.finalize(run_id, code=2)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn("批次 1 失败：OpenCode 答复不符合结果 schema，丢弃该批：", report)
                self.assertIn(reason, report)
                self.assertEqual(report.count("### opencode-0"), 0)
        self.env["FAKE_OPENCODE_MODE"] = "ok"
        self.payload("opencode", valid)
        self.cli("run", run_id, "--reviewer", "opencode", code=0)
        self.assertIn("### opencode-001 [P1] `app.py:2`", self.finalize(run_id, code=0))

    def test_bad_answer_fails_only_its_batch(self):
        self.write("a.py", "x = 1\n" * 7000)
        self.write("b.py", "y = 2\n" * 7000)
        self.payload("opencode", {"findings": [], "limits": []})
        self.env["FAKE_OPENCODE_MODE"] = "bad-first"
        report = self.one_step("--reviewer", "opencode", "repo", code=2)
        self.assertEqual(len(self.receipts("opencode")), 2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("- 完成批次：1 / 2", report)
        self.assertIn("批次 1 失败：OpenCode 答复不符合结果 schema，丢弃该批：提示约束提取失败：JSON 之前有多余文本",
                      report)

    # -- failures and hints --------------------------------------------------------------
    def test_error_event_fails_reviewer_with_hint(self):
        # Decoy words sit in the evidence and in the model's own text; only the error event counts.
        self.write("app.py", "# quota 429 unauthorized rate limit\n")
        cases = {
            "Model unavailable: openai/nope": ("模型被拒", "opencode models"),
            "Variant unavailable for openai/gpt-test: xhigh": ("模型被拒", "#variant"),
            "No model is available for session ses_fixture": ("OpenCode 没有可用模型", "opencode auth login"),
            "401 Unauthorized: invalid x-api-key": ("登录失效或未登录", "opencode auth list"),
            "insufficient_quota: You exceeded your current quota": ("额度用尽", "额度"),
            # Observed verbatim in the 2026-11-29 live run with OpenCode's free tier.
            "Free usage limit reached. Connect a provider or subscribe to OpenCode Go to keep going, or switch models.":
                ("额度用尽：OpenCode 免费额度已用完", "model=<provider>/<model>"),
            "boom": ("检查 opencode auth list 和 opencode run --help", "boom"),
        }
        for mode, prefix in (("error", "OpenCode 退出码 1，"), ("error-exit0", "OpenCode 输出报告错误，")):
            self.env["FAKE_OPENCODE_MODE"] = mode
            for message, (hint, detail) in cases.items():
                with self.subTest(mode=mode, message=message):
                    self.env["FAKE_OPENCODE_ERROR"] = message
                    before = len(self.receipts("opencode"))
                    report = self.one_step("--reviewer", "opencode,model=openai/gpt-test", "repo", code=2)
                    part = section(report)
                    self.assertIn("- 运行状态：failed", report)
                    self.assertIn(f"运行错误：{prefix}{hint}", part)
                    self.assertIn(detail, part)
                    self.assertIn("实际施加 `openai/gpt-test`（来源：用户指定）", part)
                    self.assertEqual(len(self.receipts("opencode")), before + 1)

    def test_nonzero_exit_on_stderr_gives_actionable_hints(self):
        self.change()
        self.env.update(FAKE_OPENCODE_MODE="fail", FAKE_OPENCODE_EXIT="1")
        cases = {
            "Error: Model unavailable: openai/nope\n": "OpenCode 退出码 1，模型被拒",
            "Error: 429 Too Many Requests\n": "OpenCode 退出码 1，达到用量限制",
            "Error: something else\n": "OpenCode 退出码 1，检查 opencode auth list 和 opencode run --help",
        }
        for stderr, expected in cases.items():
            with self.subTest(stderr.strip()):
                self.env["FAKE_OPENCODE_STDERR"] = stderr
                report = self.one_step("--reviewer", "opencode", "worktree", code=2)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn(expected, section(report))

    def test_missing_cli_gives_actionable_hint(self):
        self.remove_opencode()
        self.change()
        report = self.one_step("--reviewer", "opencode", "worktree", code=2)
        self.assertIn("PATH 中找不到本地 opencode", report)
        self.assertIn("opencode auth list", report)

    def test_timeout_stops_this_run_and_leaves_other_services_alone(self):
        self.change()
        service_beat = self.root / "service.beat"
        service = subprocess.Popen([sys.executable, "-c",
                                    "import sys, time\nfrom pathlib import Path\nwhile True:\n"
                                    "    Path(sys.argv[1]).write_text(str(time.time()), encoding='utf-8')\n"
                                    "    time.sleep(0.2)\n", str(service_beat)])
        self.addCleanup(service.wait)
        self.addCleanup(service.kill)
        beat = self.root / "private-server.beat"
        self.env.update(FAKE_OPENCODE_MODE="hang", FAKE_OPENCODE_BEAT=str(beat))
        report = self.one_step("--timeout", "3", "--reviewer", "opencode", "worktree", code=2)
        pid = Path(str(beat) + ".pid")
        if pid.exists():
            self.addCleanup(kill, int(pid.read_text(encoding="utf-8")))
        part = section(report)
        self.assertIn("运行错误：OpenCode 单批超过 3 秒", part)
        self.assertIn("进程树已停止", part)
        self.assertTrue(pid.exists(), "the stand-in never started its private server")
        self.assertFalse(alive(beat), "the run's private server outlived the timeout")
        self.assertIsNone(service.poll())
        self.assertTrue(alive(service_beat), "a service the run did not start was stopped")
        argv = self.receipts("opencode")[0]["argv"]
        self.assertIn("--standalone", argv)
        self.assertNotIn("--server", argv)

    # -- backends listing and the shared fixture -----------------------------------------
    def test_backends_lists_opencode_as_prompt_constrained(self):
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        row = rows["opencode"]
        self.assertEqual(row["availability"], "installed")
        self.assertEqual(row["cli_version"], "opencode v2.4.2")
        self.assertEqual(row["structured_output"], "prompt-constrained")
        self.assertEqual(row["channel"], "stdout")
        self.assertIsNone(row["defaults"]["model"])
        self.assertIsNone(row["defaults"]["effort"])
        self.assertEqual(row["defaults"]["retrieved"], "2026-11-29")
        self.assertTrue(row["defaults"]["note"])
        self.assertTrue(all(source["url"].startswith("https://opencode.ai/docs/")
                            for source in row["defaults"]["sources"]))
        self.assertEqual(row["effort"]["supported"], ["low", "medium", "high", "xhigh", "max"])
        self.assertTrue(row["isolation"]["gaps"])
        self.assertIn(row["evidence"]["level"], ("live", "help-only"))
        if row["evidence"]["level"] == "live":
            for key in ("date", "cli_version", "fixture", "hit_target"):
                self.assertIn(key, row["evidence"])
        else:
            self.assertTrue(row["evidence"]["reason"])
        text = self.cli("backends", code=0).stdout.split("\nopencode:\n", 1)[1].split("\n\n", 1)[0]
        self.assertIn("structured-output: prompt-constrained（回包：stdout）", text)
        self.assertIn("default-model: CLI 默认；default-effort: 不施加（检索 2026-11-29）", text)
        before = json.dumps(row["evidence"], sort_keys=True)
        self.remove_opencode()
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        self.assertEqual(rows["opencode"]["availability"], "not-installed")
        self.assertEqual(json.dumps(rows["opencode"]["evidence"], sort_keys=True), before)

    def test_regression_fixture_through_opencode(self):
        fixture = self.root / "fixture"
        result = subprocess.run([sys.executable, str(FIXTURE_SCRIPT), "build", str(fixture)],
                                env=self.env, capture_output=True, encoding="utf-8", check=True)
        self.assertEqual(json.loads(result.stdout)["target"], "mathutil.py:3")
        self.repo = fixture
        self.payload("opencode", answer(path="mathutil.py", layer="commit", line=3, problem="n + 2"))
        report = self.one_step("--reviewer", "opencode", "commit", "HEAD")
        self.assertIn("### opencode-001 [P1] `mathutil.py:3`", report)
        batch = json.loads(self.receipts("opencode")[0]["stdin"].split(MARKER, 1)[1].split("\n", 1)[0])
        self.assertIn("+    return n + 2", batch["evidence"][0]["content"])


if __name__ == "__main__":
    unittest.main()
