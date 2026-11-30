"""OMP (Oh My Pi) adapter, tested at the CLI seam with a stand-in for `omp -p --mode json`."""
import json
import subprocess
import sys
import unittest

from support import SKILL, Harness, load_samples

FIXTURE_SCRIPT = SKILL / "scripts" / "regression_fixture.py"
MARKER = "Return the requested JSON structure.\n"
# OMP reads provider credentials and its profile from many variables; none may reach a test run.
KEY_SUFFIXES = ("_API_KEY", "_AUTH_TOKEN", "_OAUTH_TOKEN", "_ACCESS_TOKEN", "_SECRET_KEY",
                "_GITHUB_TOKEN", "_COOKIES", "_BEARER_TOKEN_BEDROCK")
PROVIDER_PREFIXES = ("OMP_", "PI_", "AWS_", "AZURE_OPENAI_", "GOOGLE_", "GEMINI_", "XAI_", "FOUNDRY_",
                     "HINDSIGHT_", "OTARI_")
ISOLATION = ("-p", "--no-session", "--no-tools", "--no-extensions", "--no-skills", "--no-rules",
             "--no-context-files", "--no-lsp", "--no-title", "--offline")
NEVER = ("--auto-approve", "--yolo", "--approval-mode", "--plan-yolo", "--api-key", "--profile",
         "--alias", "--tools", "--extension", "-e", "--hook", "--plugin-dir", "--continue", "-c",
         "--resume", "-r", "--restore", "--session-dir", "--allow-home", "--config", "--add-dir",
         "--cwd", "--wait-async", "--advisor", "--external-thinking", "--goal", "--skills",
         "--provider", "--system-prompt", "--append-system-prompt", "--print-thoughts")

# Stand-in for `omp -p --mode json`: the session header, then the session events of one run.
# OMP's assistant message carries provider and model but no thinking level, and a turn-fatal
# error exits 1 in JSON mode as well.
OMP_BODY = r'''
def flag(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


model = flag("--model")
provider, model_id = "", model or "fixture-default"
if model and "/" in model:
    provider, model_id = model.split("/", 1)
provider = os.environ.get("FAKE_OMP_PROVIDER", provider)
text = payload()
if MODE == "bad-first" and len(Path(os.environ["RECEIPTS"], "omp.jsonl").read_text(encoding="utf-8").splitlines()) == 1:
    text = "先说明结论：\n" + text
content = [{"type": "thinking", "thinking": 'draft {"findings": [], "limits": []}', "summary": True},
           {"type": "text", "text": text}]
if MODE == "narration":
    content = [{"type": "thinking", "thinking": "private reasoning"},
               {"type": "thinking", "thinking": text, "narration": True}]
assistant = {"role": "assistant", "content": content, "api": "fixture-api", "model": model_id,
             "usage": {"input": 1, "output": 1, "totalTokens": 2}, "stopReason": "stop", "timestamp": 2}
if provider:
    assistant["provider"] = provider
if MODE == "fallback":
    assistant.update(model="fallback-model", provider="otherhost")
if MODE == "two-texts":
    assistant["content"].append({"type": "text", "text": text})
if MODE == "length":
    assistant["stopReason"] = "length"
if MODE in ("error", "error-zero"):
    assistant.update(content=[], stopReason="error",
                     errorMessage=os.environ.get("FAKE_OMP_ERROR", "fixture error"))
user = {"role": "user", "content": [{"type": "text", "text": STDIN}], "timestamp": 1}
events = [{"type": "session", "version": 3, "id": "fixture-session",
           "timestamp": "2026-11-29T00:00:00.000Z", "cwd": os.getcwd()},
          {"type": "agent_start"}, {"type": "turn_start"},
          {"type": "message_start", "message": user}, {"type": "message_end", "message": user},
          {"type": "notice", "level": "info", "message": "fixture notice", "source": "fixture"}]
if MODE == "fallback":
    events.append({"type": "retry_fallback_applied", "from": model or "fixture-default",
                   "to": "otherhost/fallback-model", "role": "default", "reason": "fixture outage"})
if MODE != "no-assistant":
    events += [{"type": "message_start", "message": {"role": "assistant", "content": [], "stopReason": "stop"}},
               {"type": "message_update",
                "assistantMessageEvent": {"type": "text_delta", "contentIndex": 1, "delta": text[:12]}},
               {"type": "message_end", "message": assistant},
               {"type": "turn_end", "message": assistant, "toolResults": []}]
if MODE == "cost-cap":
    events.append({"type": "notice", "level": "error", "source": "cost-gate",
                   "message": "Session spend reached the 0.01 USD cap"})
events.append({"type": "agent_end", "messages": [] if MODE == "no-assistant" else [user, assistant],
               "isTerminal": True, "yielded": True})
lines = [json.dumps(event, ensure_ascii=False) for event in events]
if MODE == "truncated-stream":
    end = next(index for index, event in enumerate(events)
               if event["type"] == "message_end" and event["message"]["role"] == "assistant")
    lines = lines[:end] + [lines[end][:len(lines[end]) // 2]]
sys.stderr.write("omp fixture diagnostics\n")
sys.stdout.write(text + "\n" if MODE == "plain" else "\n".join(lines) + "\n")
sys.stdout.flush()
if MODE == "error":
    sys.exit(1)
if MODE == "cost-cap":
    sys.exit(3)
'''


def answer(path="app.py", layer="unstaged", line=2, problem="加 2 不是翻倍"):
    return {"findings": [{"priority": "P1", "path": path, "layer": layer, "line": line,
                          "problem": problem, "verify": "断言 double(3) == 6"}], "limits": []}


def section(report, key="omp"):
    return report.split(f"## 评审者 `{key}`", 1)[1].split("## 覆盖与限制", 1)[0]


def field(part, label):
    return part.split(f"- {label}：", 1)[1].split("\n", 1)[0]


class OmpTest(Harness):
    def setUp(self):
        super().setUp()
        for key in list(self.env):
            if key.endswith(KEY_SUFFIXES) or key.startswith(PROVIDER_PREFIXES):
                del self.env[key]
        self.fake("omp", OMP_BODY, "omp/19.0.1")

    def change(self):
        self.write("app.py", "def double(n):\n    return n * 2\n")
        self.commit()
        self.write("app.py", "def double(n):\n    return n + 2\n")

    def remove_omp(self):
        for suffix in (".cmd", ".py", ""):
            (self.bin / f"omp{suffix}").unlink(missing_ok=True)

    def sample_run(self):
        samples = load_samples()
        for name, text in samples["repository"].items():
            self.write(name, text)
        return samples, self.prepare("--reviewer", "omp", *samples["scope"])["run-id"]

    # -- success, prompt and report ------------------------------------------------------
    def test_two_phase_success_reports_isolation_profile_and_prompt_constrained_output(self):
        self.change()
        run_id = self.prepare("--reviewer", "omp", "--focus", "关注边界值", "worktree")["run-id"]
        self.assertEqual(self.calls("omp"), 0)
        self.payload("omp", answer())
        self.cli("run", run_id, "--reviewer", "omp", code=0)
        report = self.finalize(run_id)
        part = section(report)
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("- 后端：omp（OMP CLI）", part)
        self.assertIn("- CLI 版本：omp/19.0.1", part)
        self.assertIn("### omp-001 [P1] `app.py:2`", part)
        self.assertIn("- 结构化输出：提示约束 JSON", part)
        applied = field(part, "已施加的隔离控制")
        for control in ("`--no-tools`", "`--no-extensions`", "`--no-skills`", "`--no-session`",
                        "`--no-context-files`", "`--no-rules`", "`--offline`"):
            self.assertIn(control, applied)
        self.assertIn("不是网络防火墙", applied)
        gaps = field(part, "隔离缺口")
        self.assertIn("未使用 profile", gaps)
        self.assertIn("断开现有登录", gaps)
        self.assertIn("MCP", gaps)
        self.assertIn("只读沙箱", gaps)
        self.assertIn("未施加（沿用 CLI 自身默认）（来源：CLI 默认）", part)
        self.assertIn("实际施加 `high`（来源：技能默认，检索 2026-11-29", part)
        self.assertIn("model=`fixture-default`", part)
        receipt = self.receipts("omp")[0]
        self.assertNotEqual(receipt["cwd"], str(self.repo))
        self.assertEqual(sorted(receipt["files"]), ["schema.json"])
        prompt = receipt["stdin"]
        batch = json.loads(prompt.split(MARKER, 1)[1].split("\n", 1)[0])
        self.assertEqual(batch["focus"], "关注边界值")
        self.assertEqual(batch["evidence"][0]["path"], "app.py")
        contract = prompt.split(MARKER, 1)[1].split("\n", 1)[1]
        self.assertIn("exactly one JSON object", contract)
        self.assertIn('"additionalProperties": false', contract)

    def test_profile_from_environment_is_disclosed_in_gaps(self):
        self.change()
        self.env["OMP_PROFILE"] = "work"
        part = section(self.one_step("--reviewer", "omp", "worktree"))
        gaps = field(part, "隔离缺口")
        self.assertIn("OMP_PROFILE", gaps)
        self.assertIn("`work`", gaps)
        self.assertIn("认证", gaps)
        self.assertNotIn("--profile", self.receipts("omp")[0]["argv"])
        self.env["OMP_PROFILE"] = "bad name&x"
        gaps = field(section(self.one_step("--reviewer", "omp", "worktree")), "隔离缺口")
        self.assertIn("OMP_PROFILE", gaps)
        self.assertNotIn("bad name&x", gaps)

    def test_argv_applies_isolation_and_carries_no_user_text(self):
        self.write("app.py", "secret-evidence-marker = 1\n")
        self.one_step("--focus", "focus-marker-text", "--reviewer", "omp", "repo")
        receipt = self.receipts("omp")[0]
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
    def test_model_and_effort_map_to_omp_flags(self):
        self.change()
        report = self.one_step("--reviewer", "omp,model=openai/gpt-test,effort=xhigh", "worktree")
        argv = self.receipts("omp")[0]["argv"]
        self.assertEqual(argv[argv.index("--model") + 1], "openai/gpt-test")
        self.assertEqual(argv[argv.index("--thinking") + 1], "xhigh")
        self.assertIn("`omp`（model=openai/gpt-test，effort=xhigh）", report)
        self.assertIn("实际施加 `openai/gpt-test`（来源：用户指定）；请求 `openai/gpt-test`", report)
        self.assertIn("实际施加 `xhigh`（来源：用户指定）；请求 `xhigh`", report)
        self.assertIn("model=`gpt-test`，provider=`openai`", report)
        self.one_step("--reviewer", "omp:plain,effort=low", "worktree")
        argv = self.receipts("omp")[1]["argv"]
        self.assertNotIn("--model", argv)
        self.assertEqual(argv[argv.index("--thinking") + 1], "low")
        self.one_step("--reviewer", "omp:defaults", "worktree")
        argv = self.receipts("omp")[2]["argv"]
        self.assertEqual(argv[argv.index("--thinking") + 1], "high")

    def test_noncanonical_effort_fails_before_any_call(self):
        self.change()
        for effort in ("off", "minimal", "auto", "ultra"):
            with self.subTest(effort):
                result = self.cli("prepare", "--reviewer", f"omp,effort={effort}", "worktree", code=2)
                self.assertIn("不是规范级别；可选：low、medium、high、xhigh、max", result.stderr)
                result = self.cli("--reviewer", f"omp,effort={effort}", "worktree", code=2)
                self.assertIn("不是规范级别", result.stderr)
        self.assertEqual(self.calls("omp"), 0)
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        self.assertEqual(rows["omp"]["effort"]["supported"], ["low", "medium", "high", "xhigh", "max"])

    def test_provider_is_disclosed_from_model_prefix_output_or_unknown(self):
        self.change()
        cases = (
            ("omp,model=openai/gpt-a", None, "- 服务商：openai（来源：显式指定"),
            ("omp,model=anthropic/claude-b", None, "- 服务商：anthropic（来源：显式指定"),
            ("omp", "google", "- 服务商：google（来源：CLI 输出"),
            ("omp,model=sonnet", "anthropic", "- 服务商：anthropic（来源：CLI 输出"),
            ("omp", None, "- 服务商：unknown（来源：无法核实"),
        )
        for spec, reported, expected in cases:
            with self.subTest(spec=spec, reported=reported):
                self.env.pop("FAKE_OMP_PROVIDER", None)
                if reported:
                    self.env["FAKE_OMP_PROVIDER"] = reported
                self.assertIn(expected, section(self.one_step("--reviewer", spec, "worktree")))

    def test_model_fallback_by_omp_settings_fails_the_reviewer_instead_of_switching(self):
        self.change()
        self.env["FAKE_OMP_MODE"] = "fallback"
        report = self.one_step("--reviewer", "omp,model=openai/gpt-a", "worktree", code=2)
        part = section(report)
        self.assertIn("- 运行状态：failed", report)
        self.assertNotIn("### omp-0", report)
        self.assertIn("模型被拒：OMP 没有使用请求的模型 `openai/gpt-a`（CLI 输出报告 `fallback-model`）", part)
        self.assertIn("不会自动换用其他模型", part)
        line = next(item for item in part.splitlines() if item.startswith("- 服务商："))
        self.assertTrue(line.startswith("- 服务商：openai（来源：显式指定"), line)
        self.assertIn("`otherhost`", line)
        self.assertIn("retry.fallbackChains", field(part, "隔离缺口"))

    def test_reported_model_is_only_checked_when_a_model_was_requested(self):
        self.change()
        self.env["FAKE_OMP_MODE"] = "fallback"
        report = self.one_step("--reviewer", "omp", "worktree")
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("model=`fallback-model`", section(report))
        del self.env["FAKE_OMP_MODE"]
        report = self.one_step("--reviewer", "omp,model=sonnet", "worktree")
        self.assertIn("- 运行状态：complete", report)

    # -- strict extraction and shared validation ----------------------------------------
    def test_shared_validation_samples_through_prompt_constrained_json(self):
        samples, run_id = self.sample_run()
        for sample in samples["samples"]:
            with self.subTest(sample["id"]):
                self.payload("omp", sample.get("raw") or json.dumps(sample["answer"]))
                self.cli("run", run_id, "--reviewer", "omp")
                report = self.finalize(run_id, code=None if sample["expect"] != "valid" else 0)
                located = report.count("### omp-0")
                if sample["expect"] == "invalid":
                    self.assertIn("- 运行状态：failed", report)
                    self.assertIn("批次 1 失败：OMP 答复不符合结果 schema", report)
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
            "plain-stdout": ("plain", valid, "不是 OMP 事件"),
        }
        for name, (mode, text, reason) in cases.items():
            with self.subTest(name):
                self.env["FAKE_OMP_MODE"] = mode
                self.payload("omp", text)
                self.cli("run", run_id, "--reviewer", "omp", code=2)
                report = self.finalize(run_id, code=2)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn("批次 1 失败：OMP 答复不符合结果 schema，丢弃该批：", report)
                self.assertIn(reason, report)
                self.assertEqual(report.count("### omp-0"), 0)
        for mode in ("ok", "narration"):
            with self.subTest(mode):
                self.env["FAKE_OMP_MODE"] = mode
                self.payload("omp", valid)
                self.cli("run", run_id, "--reviewer", "omp", code=0)
                self.assertIn("### omp-001 [P1] `app.py:2`", self.finalize(run_id, code=0))

    def test_bad_answer_fails_only_its_batch(self):
        self.write("a.py", "x = 1\n" * 7000)
        self.write("b.py", "y = 2\n" * 7000)
        self.payload("omp", {"findings": [], "limits": []})
        self.env["FAKE_OMP_MODE"] = "bad-first"
        report = self.one_step("--reviewer", "omp", "repo", code=2)
        self.assertEqual(len(self.receipts("omp")), 2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("- 完成批次：1 / 2", report)
        self.assertIn("批次 1 失败：OMP 答复不符合结果 schema，丢弃该批：提示约束提取失败：JSON 之前有多余文本", report)

    # -- failures and hints --------------------------------------------------------------
    def test_turn_error_exits_nonzero_and_hint_comes_from_the_reported_error(self):
        # Decoy words in the evidence must not steer the hint: OMP echoes the prompt in its stream.
        self.write("app.py", "# quota 429 unauthorized rate limit No API key found\n")
        cases = {
            "401 Unauthorized: invalid x-api-key": "登录失效或未登录",
            'No API key found for "openai"': "omp login <provider>",
            "429 Too Many Requests": "达到用量限制",
            "insufficient_quota: You exceeded your current quota": "额度用尽",
            "404 model_not_found: The model `nope` does not exist": "模型被拒",
        }
        for mode in ("error", "error-zero"):
            self.env["FAKE_OMP_MODE"] = mode
            for message, hint in cases.items():
                with self.subTest(mode=mode, message=message):
                    self.env["FAKE_OMP_ERROR"] = message
                    before = len(self.receipts("omp"))
                    report = self.one_step("--reviewer", "omp,model=openai/nope", "repo", code=2)
                    part = section(report)
                    self.assertIn("- 运行状态：failed", report)
                    if mode == "error":
                        self.assertIn("运行错误：OMP 退出码 1，", part)
                    else:
                        self.assertIn("运行错误：OMP 答复报错（stopReason=error），", part)
                    self.assertIn(hint, part)
                    self.assertNotIn(message, report)
                    self.assertIn("实际施加 `openai/nope`（来源：用户指定）", part)
                    self.assertEqual(len(self.receipts("omp")), before + 1)

    def test_nonzero_exit_gives_actionable_hints(self):
        self.change()
        self.env.update(FAKE_OMP_MODE="fail", FAKE_OMP_EXIT="1")
        cases = {
            'Error: Model "nope" not found. Run "omp models" to see available models.\n':
                ("omp,model=nope", "OMP 退出码 1，模型被拒", "omp models"),
            "No API key found for openai.\n\nUse /login, set an API key environment variable\n":
                ("omp", "OMP 退出码 1，未登录或缺少 API key", "omp login <provider>"),
            "No models available. Use --model to select a model\n":
                ("omp", "OMP 退出码 1，OMP 没有可用模型", "model=<provider>/<id>"),
            "boom\n": ("omp", "OMP 退出码 1，检查 omp models 和 omp --help", "omp --help"),
        }
        for stderr, (spec, first, second) in cases.items():
            with self.subTest(stderr.splitlines()[0]):
                self.env["FAKE_OMP_STDERR"] = stderr
                part = section(self.one_step("--reviewer", spec, "worktree", code=2))
                self.assertIn(first, part)
                self.assertIn(second, part)
        self.env["FAKE_OMP_MODE"] = "cost-cap"
        part = section(self.one_step("--reviewer", "omp", "worktree", code=2))
        self.assertIn("OMP 退出码 3，达到 OMP 的花费上限", part)

    def test_missing_cli_gives_actionable_hint(self):
        self.remove_omp()
        self.change()
        report = self.one_step("--reviewer", "omp", "worktree", code=2)
        self.assertIn("PATH 中找不到本地 omp", report)
        self.assertIn("omp models", report)

    # -- backends listing and the shared fixture -----------------------------------------
    def test_backends_lists_omp_record(self):
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        omp = rows["omp"]
        self.assertEqual(omp["availability"], "installed")
        self.assertEqual(omp["cli_version"], "omp/19.0.1")
        self.assertEqual(omp["structured_output"], "prompt-constrained")
        self.assertEqual(omp["channel"], "stdout")
        self.assertIsNone(omp["defaults"]["model"])
        self.assertEqual(omp["defaults"]["effort"], "high")
        self.assertEqual(omp["defaults"]["retrieved"], "2026-11-29")
        self.assertTrue(all(source["url"].startswith("https://") for source in omp["defaults"]["sources"]))
        self.assertTrue(omp["isolation"]["gaps"])
        self.assertIn(omp["evidence"]["level"], ("live", "help-only"))
        if omp["evidence"]["level"] == "live":
            self.assertEqual(omp["evidence"]["fixture"], "double-plus-two-v1")
        else:
            self.assertTrue(omp["evidence"]["reason"])
        text = self.cli("backends", code=0).stdout.split("\nomp:\n", 1)[1].split("\n\n", 1)[0]
        self.assertIn("structured-output: prompt-constrained（回包：stdout）", text)
        self.assertIn("default-model: CLI 默认；default-effort: high（检索 2026-11-29）", text)
        before = json.dumps(omp["evidence"], sort_keys=True)
        self.remove_omp()
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        self.assertEqual(rows["omp"]["availability"], "not-installed")
        self.assertEqual(json.dumps(rows["omp"]["evidence"], sort_keys=True), before)

    def test_regression_fixture_through_omp(self):
        fixture = self.root / "fixture"
        result = subprocess.run([sys.executable, str(FIXTURE_SCRIPT), "build", str(fixture)],
                                env=self.env, capture_output=True, encoding="utf-8", check=True)
        self.assertEqual(json.loads(result.stdout)["target"], "mathutil.py:3")
        self.repo = fixture
        self.payload("omp", answer(path="mathutil.py", layer="commit", line=3, problem="n + 2"))
        report = self.one_step("--reviewer", "omp", "commit", "HEAD")
        self.assertIn("### omp-001 [P1] `mathutil.py:3`", report)
        batch = json.loads(self.receipts("omp")[0]["stdin"].split(MARKER, 1)[1].split("\n", 1)[0])
        self.assertIn("+    return n + 2", batch["evidence"][0]["content"])


if __name__ == "__main__":
    unittest.main()
