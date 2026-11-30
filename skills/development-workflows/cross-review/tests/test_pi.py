"""Pi adapter and the reusable prompt-constrained JSON mode (#84), tested at the CLI seam."""
import json
import subprocess
import sys
import unittest

from support import SKILL, Harness, load_samples

FIXTURE_SCRIPT = SKILL / "scripts" / "regression_fixture.py"
MARKER = "Return the requested JSON structure.\n"
# Pi reads provider credentials from many variables; none may reach a test run.
KEY_SUFFIXES = ("_API_KEY", "_AUTH_TOKEN", "_OAUTH_TOKEN", "_BEARER_TOKEN_BEDROCK")
PROVIDER_PREFIXES = ("PI_", "AWS_", "AZURE_OPENAI_", "CLOUDFLARE_", "GOOGLE_", "GEMINI_", "XAI_",
                     "QWEN_", "XIAOMI_")
ISOLATION = ("-p", "--no-session", "--no-tools", "--no-extensions", "--no-mcp", "--no-skills",
             "--no-prompt-templates", "--no-context-files", "--no-approve", "--offline")
NEVER = ("--approve", "-a", "--api-key", "--agent-dir", "--tools", "-t", "--no-builtin-tools",
         "--extension", "-e", "--skill", "--continue", "-c", "--resume", "-r", "--session",
         "--session-id", "--fork", "--permission-mode", "--dangerously-skip-permissions")

# Stand-in for `pi -p --mode json`: one session header, then the session events of one run.
PI_BODY = r'''
def flag(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


model = flag("--model")
thinking = flag("--thinking", "medium")
provider, model_id = "", model or "fixture-default"
if model and "/" in model:
    provider, model_id = model.split("/", 1)
provider = os.environ.get("FAKE_PI_PROVIDER", provider)
text = payload()
if MODE == "bad-first" and len(Path(os.environ["RECEIPTS"], "pi.jsonl").read_text(encoding="utf-8").splitlines()) == 1:
    text = "先说明结论：\n" + text
assistant = {"role": "assistant",
             "content": [{"type": "thinking", "thinking": 'draft {"findings": [], "limits": []}'},
                         {"type": "text", "text": text}],
             "api": "fixture-api", "model": model_id, "thinkingLevel": thinking,
             "usage": {"input": 1, "output": 1, "totalTokens": 2}, "stopReason": "stop",
             "timestamp": 2}
if provider:
    assistant["provider"] = provider
if MODE == "fallback":
    assistant.update(model="fallback-model", provider="otherhost")
if MODE == "two-texts":
    assistant["content"].append({"type": "text", "text": text})
if MODE == "length":
    assistant["stopReason"] = "length"
if MODE == "error":
    assistant.update(content=[], stopReason="error",
                     errorMessage=os.environ.get("FAKE_PI_ERROR", "fixture error"))
user = {"role": "user", "content": STDIN, "timestamp": 1}
events = [{"type": "session", "version": 3, "id": "fixture-session",
           "timestamp": "2026-11-29T00:00:00.000Z", "cwd": os.getcwd()},
          {"type": "agent_start"}, {"type": "turn_start"},
          {"type": "message_start", "message": user}, {"type": "message_end", "message": user}]
if MODE != "no-assistant":
    events += [{"type": "message_start", "message": {"role": "assistant", "content": [], "stopReason": "pending"}},
               {"type": "message_update", "usage": {},
                "assistantMessageEvent": {"type": "text_delta", "contentIndex": 1, "delta": text[:12]}},
               {"type": "message_end", "message": assistant},
               {"type": "turn_end", "message": assistant, "toolResults": []}]
events += [{"type": "agent_end", "messages": [] if MODE == "no-assistant" else [assistant], "willRetry": False},
           {"type": "agent_settled", "aborted": False}]
lines = [json.dumps(event, ensure_ascii=False) for event in events]
if MODE == "truncated-stream":
    end = next(index for index, event in enumerate(events)
               if event["type"] == "message_end" and event["message"]["role"] == "assistant")
    lines = lines[:end] + [lines[end][:len(lines[end]) // 2]]
sys.stderr.write("pi fixture diagnostics\n")
sys.stdout.write(text + "\n" if MODE == "plain" else "\n".join(lines) + "\n")
'''


def answer(path="app.py", layer="unstaged", line=2, problem="加 2 不是翻倍"):
    return {"findings": [{"priority": "P1", "path": path, "layer": layer, "line": line,
                          "problem": problem, "verify": "断言 double(3) == 6"}], "limits": []}


def section(report, key="pi"):
    return report.split(f"## 评审者 `{key}`", 1)[1].split("## 覆盖与限制", 1)[0]


class PiTest(Harness):
    def setUp(self):
        super().setUp()
        for key in list(self.env):
            if key.endswith(KEY_SUFFIXES) or key.startswith(PROVIDER_PREFIXES):
                del self.env[key]
        self.fake("pi", PI_BODY, "1.7.0")

    def change(self):
        self.write("app.py", "def double(n):\n    return n * 2\n")
        self.commit()
        self.write("app.py", "def double(n):\n    return n + 2\n")

    def remove_pi(self):
        for suffix in (".cmd", ".py", ""):
            (self.bin / f"pi{suffix}").unlink(missing_ok=True)

    def sample_run(self):
        samples = load_samples()
        for name, text in samples["repository"].items():
            self.write(name, text)
        return samples, self.prepare("--reviewer", "pi", *samples["scope"])["run-id"]

    # -- success, prompt and report ------------------------------------------------------
    def test_two_phase_success_is_labelled_prompt_constrained(self):
        self.change()
        run_id = self.prepare("--reviewer", "pi", "--focus", "关注边界值", "worktree")["run-id"]
        self.assertEqual(self.calls("pi"), 0)
        self.payload("pi", answer())
        self.cli("run", run_id, "--reviewer", "pi", code=0)
        report = self.finalize(run_id)
        part = section(report)
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("- 后端：pi（Pi CLI）", part)
        self.assertIn("- CLI 版本：1.7.0", part)
        self.assertIn("### pi-001 [P1] `app.py:2`", part)
        self.assertIn("- 结构化输出：提示约束 JSON", part)
        self.assertNotIn("原生 JSON Schema", part)
        for control in ("`--no-tools`", "`--no-extensions`", "`--no-skills`", "`--no-session`",
                        "`--no-context-files`"):
            self.assertIn(control, part.split("- 已施加的隔离控制：", 1)[1].split("\n", 1)[0])
        gaps = part.split("- 隔离缺口：", 1)[1].split("\n", 1)[0]
        self.assertIn("只读沙箱", gaps)
        self.assertIn("`--agent-dir`", gaps)
        self.assertIn("未施加（沿用 CLI 自身默认）（来源：CLI 默认）", part)
        self.assertIn("实际施加 `high`（来源：技能默认，检索 2026-11-29", part)
        self.assertIn("effort=`high`", part)
        receipt = self.receipts("pi")[0]
        self.assertNotEqual(receipt["cwd"], str(self.repo))
        self.assertEqual(sorted(receipt["files"]), ["schema.json"])
        prompt = receipt["stdin"]
        batch = json.loads(prompt.split(MARKER, 1)[1].split("\n", 1)[0])
        self.assertEqual(batch["focus"], "关注边界值")
        self.assertEqual(batch["evidence"][0]["path"], "app.py")
        contract = prompt.split(MARKER, 1)[1].split("\n", 1)[1]
        self.assertIn("exactly one JSON object", contract)
        self.assertIn("no Markdown code fences", contract)
        self.assertIn('"additionalProperties": false', contract)
        self.assertIn('"required"', contract)

    def test_argv_applies_isolation_and_carries_no_user_text(self):
        self.write("app.py", "secret-evidence-marker = 1\n")
        self.one_step("--focus", "focus-marker-text", "--reviewer", "pi", "repo")
        receipt = self.receipts("pi")[0]
        argv = receipt["argv"]
        self.assert_clean_argv(receipt, "secret-evidence-marker", "focus-marker-text")
        for flag in ISOLATION:
            self.assertIn(flag, argv)
        for flag in NEVER:
            self.assertNotIn(flag, argv)
        self.assertEqual(argv[argv.index("--mode") + 1], "json")
        values = {argv.index(name) + 1 for name in ("--mode", "--model", "--thinking") if name in argv}
        positional = [arg for index, arg in enumerate(argv) if index not in values and not arg.startswith("-")]
        self.assertEqual(positional, [], "the prompt must not travel as a message or @file argument")
        self.assertIn("secret-evidence-marker", receipt["stdin"])
        self.assertIn("focus-marker-text", receipt["stdin"])

    # -- model, effort and provider ------------------------------------------------------
    def test_model_and_effort_map_to_pi_flags(self):
        self.change()
        report = self.one_step("--reviewer", "pi,model=openai/gpt-test,effort=xhigh", "worktree")
        argv = self.receipts("pi")[0]["argv"]
        self.assertEqual(argv[argv.index("--model") + 1], "openai/gpt-test")
        self.assertEqual(argv[argv.index("--thinking") + 1], "xhigh")
        self.assertIn("`pi`（model=openai/gpt-test，effort=xhigh）", report)
        self.assertIn("实际施加 `openai/gpt-test`（来源：用户指定）；请求 `openai/gpt-test`", report)
        self.assertIn("实际施加 `xhigh`（来源：用户指定）；请求 `xhigh`", report)
        self.assertIn("effort=`xhigh`，model=`gpt-test`，provider=`openai`", report)
        self.one_step("--reviewer", "pi:plain", "worktree")
        argv = self.receipts("pi")[1]["argv"]
        self.assertNotIn("--model", argv)
        self.assertEqual(argv[argv.index("--thinking") + 1], "high")

    def test_noncanonical_effort_fails_before_any_call(self):
        self.change()
        for effort in ("off", "minimal", "ultra"):
            with self.subTest(effort):
                result = self.cli("prepare", "--reviewer", f"pi,effort={effort}", "worktree", code=2)
                self.assertIn("不是规范级别；可选：low、medium、high、xhigh、max", result.stderr)
                result = self.cli("--reviewer", f"pi,effort={effort}", "worktree", code=2)
                self.assertIn("不是规范级别", result.stderr)
        self.assertEqual(self.calls("pi"), 0)
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        self.assertEqual(rows["pi"]["effort"]["supported"], ["low", "medium", "high", "xhigh", "max"])

    def test_reported_model_other_than_the_requested_one_fails_the_reviewer(self):
        self.change()
        self.env["FAKE_PI_MODE"] = "fallback"
        report = self.one_step("--reviewer", "pi,model=openai/gpt-a", "worktree", code=2)
        self.assertIn("- 运行状态：failed", report)
        self.assertNotIn("### pi-0", report)
        self.assertIn("模型被拒：Pi 没有使用请求的模型 `openai/gpt-a`（CLI 输出报告 `fallback-model`）", section(report))
        report = self.one_step("--reviewer", "pi", "worktree")
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("model=`fallback-model`", section(report))

    def test_provider_is_disclosed_from_model_prefix_output_or_unknown(self):
        self.change()
        cases = (
            ("pi,model=openai/gpt-a", None, "- 服务商：openai（来源：显式指定"),
            ("pi,model=anthropic/claude-b", None, "- 服务商：anthropic（来源：显式指定"),
            ("pi", "google", "- 服务商：google（来源：CLI 输出"),
            ("pi,model=sonnet", "anthropic", "- 服务商：anthropic（来源：CLI 输出"),
            ("pi", None, "- 服务商：unknown（来源：无法核实"),
        )
        for spec, reported, expected in cases:
            with self.subTest(spec=spec, reported=reported):
                self.env.pop("FAKE_PI_PROVIDER", None)
                if reported:
                    self.env["FAKE_PI_PROVIDER"] = reported
                report = self.one_step("--reviewer", spec, "worktree")
                self.assertIn(expected, section(report))
        self.env["FAKE_PI_PROVIDER"] = "openrouter"
        report = self.one_step("--reviewer", "pi,model=openai/gpt-a", "worktree")
        line = next(item for item in section(report).splitlines() if item.startswith("- 服务商："))
        self.assertTrue(line.startswith("- 服务商：openai（来源：显式指定"), line)
        self.assertIn("`openrouter`", line)

    # -- strict extraction and shared validation ----------------------------------------
    def test_shared_validation_samples_through_prompt_constrained_json(self):
        samples, run_id = self.sample_run()
        for sample in samples["samples"]:
            with self.subTest(sample["id"]):
                self.payload("pi", sample.get("raw") or json.dumps(sample["answer"]))
                self.cli("run", run_id, "--reviewer", "pi")
                report = self.finalize(run_id, code=None if sample["expect"] != "valid" else 0)
                located = report.count("### pi-0")
                if sample["expect"] == "invalid":
                    self.assertIn("- 运行状态：failed", report)
                    self.assertIn("批次 1 失败：Pi 答复不符合结果 schema", report)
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
            "two-objects": ("ok", valid + "\n" + valid, "多个 JSON 值"),
            "fenced": ("ok", "```json\n" + valid + "\n```", "Markdown 代码围栏"),
            "truncated-json": ("ok", valid[:-7], "JSON 不完整"),
            "blank": ("ok", "   ", "最终答复为空"),
            "two-text-blocks": ("two-texts", valid, "多个 JSON 值"),
            "length-stop": ("length", valid, "答复被截断"),
            "truncated-stream": ("truncated-stream", valid, "不是完整的 JSON 记录"),
            "no-assistant": ("no-assistant", valid, "没有最终助手消息"),
            "plain-stdout": ("plain", valid, "不是 Pi 事件"),
        }
        for name, (mode, text, reason) in cases.items():
            with self.subTest(name):
                self.env["FAKE_PI_MODE"] = mode
                self.payload("pi", text)
                self.cli("run", run_id, "--reviewer", "pi", code=2)
                report = self.finalize(run_id, code=2)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn("批次 1 失败：Pi 答复不符合结果 schema，丢弃该批：", report)
                self.assertIn(reason, report)
                self.assertEqual(report.count("### pi-0"), 0)
        self.env["FAKE_PI_MODE"] = "ok"
        self.payload("pi", valid)
        self.cli("run", run_id, "--reviewer", "pi", code=0)
        report = self.finalize(run_id, code=0)
        self.assertIn("### pi-001 [P1] `app.py:2`", report)

    def test_bad_answer_fails_only_its_batch(self):
        self.write("a.py", "x = 1\n" * 7000)
        self.write("b.py", "y = 2\n" * 7000)
        self.payload("pi", {"findings": [], "limits": []})
        self.env["FAKE_PI_MODE"] = "bad-first"
        report = self.one_step("--reviewer", "pi", "repo", code=2)
        self.assertEqual(len(self.receipts("pi")), 2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("- 完成批次：1 / 2", report)
        self.assertIn("批次 1 失败：Pi 答复不符合结果 schema，丢弃该批：提示约束提取失败：JSON 之前有多余文本", report)

    # -- failures and hints --------------------------------------------------------------
    def test_error_in_event_stream_fails_reviewer_with_hint(self):
        # Decoy words in the evidence must not steer the hint: Pi echoes the prompt in its stream.
        self.write("app.py", "# quota 429 unauthorized rate limit\n")
        cases = {
            "401 Unauthorized: invalid x-api-key": "登录失效或未登录",
            'No API key found for "openai"': "pi auth login <provider>",
            "429 Too Many Requests": "达到用量限制",
            "insufficient_quota: You exceeded your current quota": "额度用尽",
            "404 model_not_found: The model `nope` does not exist": "模型被拒",
        }
        self.env["FAKE_PI_MODE"] = "error"
        for message, hint in cases.items():
            with self.subTest(message):
                self.env["FAKE_PI_ERROR"] = message
                before = len(self.receipts("pi"))
                report = self.one_step("--reviewer", "pi,model=openai/nope", "repo", code=2)
                part = section(report)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn("运行错误：Pi 答复报错（stopReason=error），", part)
                self.assertIn(hint, part)
                self.assertNotIn(message, report)
                self.assertIn("实际施加 `openai/nope`（来源：用户指定）", part)
                self.assertEqual(len(self.receipts("pi")), before + 1)

    def test_nonzero_exit_gives_actionable_hints(self):
        self.change()
        self.env.update(FAKE_PI_MODE="fail", FAKE_PI_EXIT="1")
        cases = {
            'Error: Model "nope" not found. Use --list-models to see available models.\n':
                ("pi,model=nope", "Pi 退出码 1，模型被拒", "pi --list-models"),
            "No API key found for openai.\n\nUse /login or set an API key environment variable.\n":
                ("pi", "Pi 退出码 1，未登录或缺少 API key", "pi auth check --provider <provider>"),
            "No model selected.\n": ("pi", "Pi 退出码 1，Pi 没有可用模型", "model=<provider>/<id>"),
            "boom\n": ("pi", "Pi 退出码 1，检查 pi auth check --provider <provider> 和 pi --help", "pi --help"),
        }
        for stderr, (spec, first, second) in cases.items():
            with self.subTest(stderr.splitlines()[0]):
                self.env["FAKE_PI_STDERR"] = stderr
                report = self.one_step("--reviewer", spec, "worktree", code=2)
                part = section(report)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn(first, part)
                self.assertIn(second, part)
        self.assertIn("实际施加 `nope`（来源：用户指定）", self.one_step(
            "--reviewer", "pi,model=nope", "worktree", code=2))

    def test_missing_cli_gives_actionable_hint(self):
        self.remove_pi()
        self.change()
        report = self.one_step("--reviewer", "pi", "worktree", code=2)
        self.assertIn("PATH 中找不到本地 pi", report)
        self.assertIn("pi auth check --provider <provider>", report)

    # -- backends listing and the shared fixture -----------------------------------------
    def test_backends_lists_pi_as_prompt_constrained(self):
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        pi = rows["pi"]
        self.assertEqual(pi["availability"], "installed")
        self.assertEqual(pi["cli_version"], "1.7.0")
        self.assertEqual(pi["structured_output"], "prompt-constrained")
        self.assertEqual(pi["channel"], "stdout")
        self.assertIsNone(pi["defaults"]["model"])
        self.assertEqual(pi["defaults"]["effort"], "high")
        self.assertEqual(pi["defaults"]["retrieved"], "2026-11-29")
        self.assertTrue(all(source["url"].startswith("https://") for source in pi["defaults"]["sources"]))
        self.assertTrue(pi["isolation"]["gaps"])
        self.assertIn(pi["evidence"]["level"], ("live", "help-only"))
        if pi["evidence"]["level"] != "live":
            self.assertTrue(pi["evidence"]["reason"])
        text = self.cli("backends", code=0).stdout.split("\npi:\n", 1)[1].split("\n\n", 1)[0]
        self.assertIn("structured-output: prompt-constrained（回包：stdout）", text)
        self.assertIn("default-model: CLI 默认；default-effort: high（检索 2026-11-29）", text)
        before = json.dumps(pi["evidence"], sort_keys=True)
        self.remove_pi()
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        self.assertEqual(rows["pi"]["availability"], "not-installed")
        self.assertEqual(json.dumps(rows["pi"]["evidence"], sort_keys=True), before)

    def test_regression_fixture_through_pi(self):
        fixture = self.root / "fixture"
        result = subprocess.run([sys.executable, str(FIXTURE_SCRIPT), "build", str(fixture)],
                                env=self.env, capture_output=True, encoding="utf-8", check=True)
        self.assertEqual(json.loads(result.stdout)["target"], "mathutil.py:3")
        self.repo = fixture
        self.payload("pi", answer(path="mathutil.py", layer="commit", line=3, problem="n + 2"))
        report = self.one_step("--reviewer", "pi", "commit", "HEAD")
        self.assertIn("### pi-001 [P1] `mathutil.py:3`", report)
        batch = json.loads(self.receipts("pi")[0]["stdin"].split(MARKER, 1)[1].split("\n", 1)[0])
        self.assertIn("+    return n + 2", batch["evidence"][0]["content"])


if __name__ == "__main__":
    unittest.main()
