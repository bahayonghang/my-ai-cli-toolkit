"""Droid adapter (#87): `droid exec` read-only, prompt file, `-o json` result, prompt-constrained JSON."""
import json
import subprocess
import sys
import unittest

from support import SKILL, Harness, load_samples

FIXTURE_SCRIPT = SKILL / "scripts" / "regression_fixture.py"
MARKER = "Return the requested JSON structure.\n"
VERSION = "0.101.0"
# Factory credentials and endpoints, plus provider keys a BYOK custom model could read.
KEY_SUFFIXES = ("_API_KEY", "_AUTH_TOKEN")
PROVIDER_PREFIXES = ("FACTORY_", "DROID_", "GROQ_", "OPENROUTER_", "GEMINI_", "GOOGLE_", "XAI_")
DISABLED = ("Read", "LS", "Grep", "Glob", "Execute", "WebSearch", "FetchUrl", "Skill", "TodoWrite",
            "GenerateDroid", "Edit", "Create", "ApplyPatch")
# Flags that raise autonomy, reuse sessions, leave the temp dir or carry user text.
NEVER = ("--auto", "--skip-permissions-unsafe", "--mission", "--use-spec", "--spec-model", "-s",
         "--session-id", "--fork", "--cwd", "-w", "--worktree", "--worktree-dir", "--enabled-tools",
         "--append-system-prompt", "--append-system-prompt-file", "--tag", "--input-format",
         "--list-tools", "--disable-builtin-skills", "--only-tools", "--add-tools", "--remove-tools")
SHIM_UNSAFE = set('"%^&|<> \t\r\n')

# Stand-in for `droid --settings <file> exec -f <file> -o json ...`: the 0.101.0 `-o json` result
# object on stdout (type, subtype, is_error, duration_ms, num_turns, result, session_id, usage).
DROID_BODY = r'''
assert argv[0] == "--settings" and argv[2] == "exec", argv
settings = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
rest = argv[3:]


def flag(name, default=None):
    return rest[rest.index(name) + 1] if name in rest else default


prompt = Path(flag("-f")).read_text(encoding="utf-8")
assert flag("-o") == "json", rest
text = payload()
if MODE == "bad-first" and len(Path(os.environ["RECEIPTS"], "droid.jsonl").read_text(encoding="utf-8").splitlines()) == 1:
    text = "先说明结论：\n" + text
if os.environ.get("FAKE_DROID_WARN"):
    sys.stderr.write(os.environ["FAKE_DROID_WARN"] + "\n")
result = {"type": "result", "subtype": "success", "is_error": False, "duration_ms": 12, "num_turns": 1,
          "result": text, "session_id": "fixture-session",
          "usage": {"input_tokens": 4, "output_tokens": 18, "factory_credits": 10}}
if MODE in ("is-error", "is-error-exit"):
    result.update(subtype="failure", is_error=True, num_turns=0,
                  result=os.environ.get("FAKE_DROID_ERROR", "fixture error"))
if MODE == "text":
    print(text)
elif MODE == "two-objects":
    print(json.dumps(result))
    print(json.dumps(result))
elif MODE == "not-result":
    print(json.dumps({"type": "system", "subtype": "init", "session_id": "fixture-session"}))
elif MODE == "non-string":
    result["result"] = {"findings": [], "limits": []}
    print(json.dumps(result))
else:
    print(json.dumps(result, ensure_ascii=False))
if MODE == "is-error-exit":
    sys.exit(1)
'''


def answer(path="app.py", layer="unstaged", line=2, problem="加 2 不是翻倍"):
    return {"findings": [{"priority": "P1", "path": path, "layer": layer, "line": line,
                          "problem": problem, "verify": "断言 double(3) == 6"}], "limits": []}


def section(report, key="droid"):
    return report.split(f"## 评审者 `{key}`", 1)[1].split("## 覆盖与限制", 1)[0]


def line_of(part, prefix):
    return next(item for item in part.splitlines() if item.startswith(prefix))


def flag_value(argv, name):
    return argv[argv.index(name) + 1]


class DroidTest(Harness):
    def setUp(self):
        super().setUp()
        for key in list(self.env):
            if key.endswith(KEY_SUFFIXES) or key.startswith(PROVIDER_PREFIXES):
                del self.env[key]
        self.fake("droid", DROID_BODY, VERSION)

    def change(self):
        self.write("app.py", "def double(n):\n    return n * 2\n")
        self.commit()
        self.write("app.py", "def double(n):\n    return n + 2\n")

    def remove_droid(self):
        for suffix in (".cmd", ".py", ""):
            (self.bin / f"droid{suffix}").unlink(missing_ok=True)

    def rows(self):
        return {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}

    def sample_run(self):
        samples = load_samples()
        for name, text in samples["repository"].items():
            self.write(name, text)
        return samples, self.prepare("--reviewer", "droid", *samples["scope"])["run-id"]

    # -- success, prompt file and report -------------------------------------------------
    def test_two_phase_success_reports_prompt_constrained_json_and_isolation(self):
        self.change()
        run_id = self.prepare("--reviewer", "droid", "--focus", "关注边界值", "worktree")["run-id"]
        self.assertEqual(self.calls("droid"), 0)
        self.payload("droid", answer())
        self.cli("run", run_id, "--reviewer", "droid", code=0)
        report = self.finalize(run_id)
        part = section(report)
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("- 后端：droid（Droid CLI）", part)
        self.assertIn(f"- CLI 版本：{VERSION}", part)
        self.assertIn("### droid-001 [P1] `app.py:2`", part)
        self.assertIn("- 结构化输出：提示约束 JSON", part)
        self.assertNotIn("原生 JSON Schema", part)
        applied = line_of(part, "- 已施加的隔离控制：")
        for control in ("`exec -f prompt.md`", "默认只读自治级别", "`--disabled-tools", "`hooksDisabled`",
                        "`cloudSessionSync: false`"):
            self.assertIn(control, applied)
        gaps = line_of(part, "- 隔离缺口：")
        for gap in ("`--disable-builtin-skills`", "`--only-tools`", "Task", "MCP", "~/.factory/sessions",
                    "沙箱"):
            self.assertIn(gap, gaps)
        receipt = self.receipts("droid")[0]
        self.assertNotEqual(receipt["cwd"], str(self.repo))
        self.assertEqual(sorted(receipt["files"]), ["droid-settings.json", "prompt.md", "schema.json"])
        self.assertEqual(receipt["stdin"], "")
        self.assertEqual(json.loads(receipt["files"]["droid-settings.json"]),
                         {"hooks": {"hooksDisabled": True}, "cloudSessionSync": False})
        prompt = receipt["files"]["prompt.md"]
        batch = json.loads(prompt.split(MARKER, 1)[1].split("\n", 1)[0])
        self.assertEqual(batch["focus"], "关注边界值")
        self.assertEqual(batch["evidence"][0]["path"], "app.py")
        contract = prompt.split(MARKER, 1)[1].split("\n", 1)[1]
        self.assertIn("exactly one JSON object", contract)
        self.assertIn('"additionalProperties": false', contract)

    def test_argv_keeps_read_only_default_and_carries_no_user_text(self):
        self.write("app.py", "secret-evidence-marker = 1\n")
        self.one_step("--focus", "focus-marker-text", "--reviewer", "droid", "repo")
        receipt = self.receipts("droid")[0]
        argv = receipt["argv"]
        self.assert_clean_argv(receipt, "secret-evidence-marker", "focus-marker-text")
        self.assertEqual(argv[:6], ["--settings", "droid-settings.json", "exec", "-f", "prompt.md", "-o"])
        self.assertEqual(flag_value(argv, "-o"), "json")
        self.assertEqual(flag_value(argv, "--disabled-tools").split(","), list(DISABLED))
        for name in NEVER:
            self.assertNotIn(name, argv)
        self.assertFalse(any(value.startswith("--auto") for value in argv))
        for value in argv:
            self.assertFalse(set(value) & SHIM_UNSAFE, value)
        values = {argv.index(name) + 1 for name in ("--settings", "-f", "-o", "--disabled-tools", "-m", "-r")
                  if name in argv}
        positional = [arg for index, arg in enumerate(argv) if index not in values and not arg.startswith("-")]
        self.assertEqual(positional, ["exec"], "the prompt must not travel as a positional argument")
        self.assertIn("secret-evidence-marker", receipt["files"]["prompt.md"])
        self.assertIn("focus-marker-text", receipt["files"]["prompt.md"])

    # -- model, effort and provider ------------------------------------------------------
    def test_default_model_and_effort_come_from_the_record(self):
        self.change()
        report = self.one_step("--reviewer", "droid", "worktree")
        argv = self.receipts("droid")[0]["argv"]
        part = section(report)
        # The documented alias openai-latest-balanced was rejected live, so the model stays the CLI default.
        self.assertIsNone(self.rows()["droid"]["defaults"]["model"])
        self.assertNotIn("-m", argv)
        self.assertIn("未施加（沿用 CLI 自身默认）（来源：CLI 默认）", part)
        self.assertEqual(flag_value(argv, "-r"), "medium")
        self.assertIn("实际施加 `medium`（来源：技能默认，检索 2026-11-29", part)

    def test_roster_model_and_effort_map_to_m_and_r(self):
        self.change()
        report = self.one_step("--reviewer", "droid,model=gpt-5.4,effort=xhigh", "worktree")
        argv = self.receipts("droid")[0]["argv"]
        self.assertEqual(flag_value(argv, "-m"), "gpt-5.4")
        self.assertEqual(flag_value(argv, "-r"), "xhigh")
        part = section(report)
        self.assertIn("实际施加 `gpt-5.4`（来源：用户指定）；请求 `gpt-5.4`", part)
        self.assertIn("实际施加 `xhigh`（来源：用户指定）；请求 `xhigh`", part)
        report = self.one_step("--reviewer", "droid,effort=max", "worktree")
        self.assertEqual(flag_value(self.receipts("droid")[1]["argv"], "-r"), "max")

    def test_noncanonical_effort_fails_before_any_call(self):
        self.change()
        for effort in ("off", "none", "minimal", "dynamic"):
            with self.subTest(effort):
                result = self.cli("prepare", "--reviewer", f"droid,effort={effort}", "worktree", code=2)
                self.assertIn("不是规范级别；可选：low、medium、high、xhigh、max", result.stderr)
                result = self.cli("--reviewer", f"droid,effort={effort}", "worktree", code=2)
                self.assertIn("不是规范级别", result.stderr)
        self.assertEqual(self.calls("droid"), 0)
        self.assertEqual(self.rows()["droid"]["effort"]["supported"], ["low", "medium", "high", "xhigh", "max"])

    def test_provider_is_factory_for_hosted_models_and_unknown_for_byok(self):
        self.change()
        cases = (
            ("droid,model=gpt-5.4", "- 服务商：Factory（模型：gpt-5.4）（来源：适配器固定"),
            ("droid,model=claude-opus-4-6", "- 服务商：Factory（模型：claude-opus-4-6）（来源：适配器固定"),
            ("droid,model=custom:Kimi-K2-0", "- 服务商：unknown（来源：显式指定；BYOK 自定义模型"),
        )
        for spec, expected in cases:
            with self.subTest(spec):
                self.assertIn(expected, section(self.one_step("--reviewer", spec, "worktree")))
        line = line_of(section(self.one_step("--reviewer", "droid", "worktree")), "- 服务商：")
        self.assertTrue(line.startswith("- 服务商：unknown（来源：无法核实；未指定 model"), line)
        self.env["FACTORY_API_BASE_URL"] = "https://gateway.example.test/api"
        line = line_of(section(self.one_step("--reviewer", "droid,model=gpt-5.4", "worktree")), "- 服务商：")
        self.assertTrue(line.startswith("- 服务商：unknown（来源：环境变量；FACTORY_API_BASE_URL"), line)
        self.env["FACTORY_API_BASE_URL"] = "https://api.factory.ai"
        line = line_of(section(self.one_step("--reviewer", "droid,model=gpt-5.4", "worktree")), "- 服务商：")
        self.assertTrue(line.startswith("- 服务商：Factory（模型：gpt-5.4）"), line)

    def test_model_fallback_warning_fails_without_switching(self):
        self.change()
        self.env["FAKE_DROID_WARN"] = 'Custom model "custom:nope-0" not found, falling back to default model'
        report = self.one_step("--reviewer", "droid,model=custom:nope-0", "worktree", code=2)
        part = section(report)
        self.assertIn("- 运行状态：failed", report)
        self.assertIn("模型被拒", part)
        self.assertIn("不会自动换用其他模型", part)
        self.assertEqual(report.count("### droid-0"), 0)

    # -- strict extraction and shared validation ----------------------------------------
    def test_shared_validation_samples_through_the_json_result(self):
        samples, run_id = self.sample_run()
        for sample in samples["samples"]:
            with self.subTest(sample["id"]):
                self.payload("droid", sample.get("raw") or json.dumps(sample["answer"]))
                self.cli("run", run_id, "--reviewer", "droid")
                report = self.finalize(run_id, code=None if sample["expect"] != "valid" else 0)
                located = report.count("### droid-0")
                if sample["expect"] == "invalid":
                    self.assertIn("- 运行状态：failed", report)
                    self.assertIn("批次 1 失败：Droid 答复不符合结果 schema", report)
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
            "blank": ("ok", "  ", "最终答复为空"),
            "text-output": ("text", valid, "不是 droid `-o json` 结果对象"),
            "two-objects": ("two-objects", valid, "不是 droid `-o json` 结果对象"),
            "not-result": ("not-result", valid, "type=system"),
            "non-string": ("non-string", valid, "result 不是字符串"),
        }
        for name, (mode, text, reason) in cases.items():
            with self.subTest(name):
                self.env["FAKE_DROID_MODE"] = mode
                self.payload("droid", text)
                self.cli("run", run_id, "--reviewer", "droid", code=2)
                report = self.finalize(run_id, code=2)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn("批次 1 失败：Droid 答复不符合结果 schema，丢弃该批：", report)
                self.assertIn(reason, report)
                self.assertEqual(report.count("### droid-0"), 0)
        self.env["FAKE_DROID_MODE"] = "ok"
        self.payload("droid", valid)
        self.cli("run", run_id, "--reviewer", "droid", code=0)
        self.assertIn("### droid-001 [P1] `app.py:2`", self.finalize(run_id, code=0))

    def test_bad_answer_fails_only_its_batch(self):
        self.write("a.py", "x = 1\n" * 7000)
        self.write("b.py", "y = 2\n" * 7000)
        self.payload("droid", {"findings": [], "limits": []})
        self.env["FAKE_DROID_MODE"] = "bad-first"
        report = self.one_step("--reviewer", "droid", "repo", code=2)
        self.assertEqual(len(self.receipts("droid")), 2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("- 完成批次：1 / 2", report)
        self.assertIn("批次 1 失败：Droid 答复不符合结果 schema，丢弃该批：提示约束提取失败：JSON 之前有多余文本", report)

    # -- failures and hints --------------------------------------------------------------
    def test_error_result_fails_reviewer_with_hint(self):
        # Decoy words in the evidence must not steer the hint.
        self.write("app.py", "# quota 429 unauthorized invalid model\n")
        cases = {
            "Authentication failed. Please log in using /login or set a valid FACTORY_API_KEY environment variable.":
                "未登录或登录失效",
            "Insufficient credits: your organization is out of credits": "额度用尽",
            "429 Too Many Requests": "达到用量限制",
            "Unsupported reasoning effort provided": "不支持所请求的 effort",
        }
        for mode in ("is-error", "is-error-exit"):
            self.env["FAKE_DROID_MODE"] = mode
            for message, hint in cases.items():
                with self.subTest(mode=mode, message=message):
                    self.env["FAKE_DROID_ERROR"] = message
                    before = len(self.receipts("droid"))
                    report = self.one_step("--reviewer", "droid", "repo", code=2)
                    part = section(report)
                    self.assertIn("- 运行状态：failed", report)
                    self.assertIn(hint, part)
                    self.assertEqual(len(self.receipts("droid")), before + 1)
                    if mode == "is-error":
                        self.assertIn("运行错误：Droid 退出码 0 但报告错误", part)
                    else:
                        self.assertIn("运行错误：Droid 退出码 1", part)

    def test_nonzero_exit_gives_actionable_hints(self):
        self.change()
        self.env.update(FAKE_DROID_MODE="fail", FAKE_DROID_EXIT="1")
        cases = {
            "Invalid model: nope\n": ("droid,model=nope", "Droid 退出码 1，模型被拒", "droid exec --help"),
            "Authentication failed. Please log in using /login or set a valid FACTORY_API_KEY environment variable.\n":
                ("droid", "Droid 退出码 1，未登录或登录失效", "FACTORY_API_KEY"),
            "Error: Unknown tool identifier(s)\n": ("droid", "Droid 退出码 1，该 droid 版本不认识", "--disabled-tools"),
            "error: unknown option '--settings'\n": ("droid", "Droid 退出码 1，CLI 不支持所需参数", "droid exec --help"),
            "boom\n": ("droid", "Droid 退出码 1，检查", "droid exec --help"),
        }
        for stderr, (spec, first, second) in cases.items():
            with self.subTest(stderr.splitlines()[0]):
                self.env["FAKE_DROID_STDERR"] = stderr
                report = self.one_step("--reviewer", spec, "worktree", code=2)
                part = section(report)
                self.assertIn("- 运行状态：failed", report)
                self.assertIn(first, part)
                self.assertIn(second, part)
        self.assertIn("实际施加 `nope`（来源：用户指定）", self.one_step(
            "--reviewer", "droid,model=nope", "worktree", code=2))

    def test_missing_cli_gives_actionable_hint_and_backends_follows_this_path(self):
        before = self.rows()["droid"]
        self.assertEqual(before["availability"], "installed")
        self.assertEqual(before["cli_version"], VERSION)
        probes = self.calls("droid")
        self.remove_droid()
        self.change()
        report = self.one_step("--reviewer", "droid", "worktree", code=2)
        part = section(report)
        self.assertIn("PATH 中找不到本地 droid", part)
        self.assertIn("当前调用环境", part)
        self.assertEqual(self.calls("droid"), probes)
        self.assertEqual(self.receipts("droid"), [])
        after = self.rows()["droid"]
        self.assertEqual(after["availability"], "not-installed")
        self.assertIsNone(after["cli_version"])
        self.assertEqual(json.dumps(after["evidence"], sort_keys=True), json.dumps(before["evidence"], sort_keys=True))

    # -- backends listing and the shared fixture -----------------------------------------
    def test_backends_lists_droid_record(self):
        droid = self.rows()["droid"]
        self.assertEqual(droid["structured_output"], "prompt-constrained")
        self.assertEqual(droid["channel"], "stdout")
        self.assertEqual(droid["defaults"]["effort"], "medium")
        self.assertEqual(droid["defaults"]["retrieved"], "2026-11-29")
        self.assertTrue(droid["defaults"]["sources"])
        self.assertTrue(all(source["url"].startswith("https://") for source in droid["defaults"]["sources"]))
        self.assertIsNone(droid["defaults"]["model"])
        self.assertIn("openai-latest-balanced", droid["defaults"]["note"])
        self.assertIn("openai-latest-balanced", droid["defaults"]["sources"][0]["claim"])
        self.assertTrue(droid["isolation"]["gaps"])
        self.assertIn(droid["evidence"]["level"], ("live", "help-only"))
        if droid["evidence"]["level"] == "live":
            for key in ("date", "cli_version", "fixture", "model", "effort", "hit_target"):
                self.assertIn(key, droid["evidence"])
            self.assertEqual(droid["evidence"]["fixture"], "double-plus-two-v1")
        else:
            self.assertTrue(droid["evidence"]["reason"])
        text = self.cli("backends", code=0).stdout.split("\ndroid:\n", 1)[1].split("\n\n", 1)[0]
        self.assertIn("availability: installed", text)
        self.assertIn(f"cli-version: {VERSION}", text)
        self.assertIn("structured-output: prompt-constrained（回包：stdout）", text)
        self.assertIn("default-model: CLI 默认；default-effort: medium（检索 2026-11-29）", text)

    def test_regression_fixture_through_droid(self):
        fixture = self.root / "fixture"
        result = subprocess.run([sys.executable, str(FIXTURE_SCRIPT), "build", str(fixture)],
                                env=self.env, capture_output=True, encoding="utf-8", check=True)
        self.assertEqual(json.loads(result.stdout)["target"], "mathutil.py:3")
        self.repo = fixture
        self.payload("droid", answer(path="mathutil.py", layer="commit", line=3, problem="n + 2"))
        report = self.one_step("--reviewer", "droid", "commit", "HEAD")
        self.assertIn("### droid-001 [P1] `mathutil.py:3`", report)
        prompt = self.receipts("droid")[0]["files"]["prompt.md"]
        batch = json.loads(prompt.split(MARKER, 1)[1].split("\n", 1)[0])
        self.assertIn("+    return n + 2", batch["evidence"][0]["content"])


if __name__ == "__main__":
    unittest.main()
