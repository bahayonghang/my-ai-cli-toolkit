"""Frozen evidence pack, roster, shared validation and the Codex adapter (#78)."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

from support import SKILL, Harness, load_samples

FIXTURE_SCRIPT = SKILL / "scripts" / "regression_fixture.py"


class PackAndCodexTest(Harness):
    def setUp(self):
        super().setUp()
        self.install_codex()

    def change(self):
        self.write("app.py", "def double(n):\n    return n * 2\n")
        self.commit()
        self.write("app.py", "def double(n):\n    return n + 2\n")

    def test_frozen_criteria_reach_internal_and_named_reviewer(self):
        shelves = (SKILL / "tests/fixtures/shelves.py").read_text(encoding="utf-8")
        self.write("shelves.py", shelves.replace("48", "24"))
        self.commit()
        self.write("shelves.py", shelves)
        for focus in ("", "  检查入口\n保留空格  "):
            with self.subTest(focus=focus):
                options = ("--focus", focus) if focus else ()
                info = self.prepare("--reviewer", "internal", "--reviewer", "codex", *options, "worktree")
                prompt = Path(info["prompt"]).read_text(encoding="utf-8")
                self.assertIn("## Maintainability", prompt)
                batch = Path(info["batch"]).read_text(encoding="utf-8")
                self.assertEqual(json.loads(batch)["focus"], focus)
                run_id = info["run-id"]
                self.cli("run", run_id, "--reviewer", "codex", code=0)
                self.assertEqual(self.receipts("codex")[-1]["stdin"], prompt + batch)
                self.cli("submit", run_id, "--reviewer", "internal", "--batch", "1",
                         stdin=json.dumps({"findings": [], "limits": []}), code=0)
                report = self.finalize(run_id)
                self.assertIn("- 运行状态：complete", report)
                self.assertIn("- 重点：" + (focus or "未指定"), report)

    def test_prepare_run_finalize_two_phase(self):
        self.change()
        info = self.prepare("--reviewer", "codex", "--focus", "关注边界值", "worktree")
        run_id = info["run-id"]
        self.assertEqual(info["batches"], "1")
        self.assertEqual(Path(info["pack"]), self.pack_dir(run_id))
        for name in ("pack.json", "prompt.md", "result.schema.json", "integrity.json",
                     "batches/batch-001.json"):
            self.assertTrue((self.pack_dir(run_id) / name).is_file(), name)
        self.assertEqual(self.calls("codex"), 0)
        self.payload("codex", {"findings": [{"priority": "P1", "path": "app.py", "layer": "unstaged",
                                             "line": 2, "problem": "加 2 不是翻倍", "verify": "断言 double(3) == 6"}],
                               "limits": []})
        self.cli("run", run_id, "--reviewer", "codex", code=0)
        report = self.finalize(run_id)
        self.assertIn(f"- 运行 ID：`{run_id}`", report)
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("关注边界值", report)
        self.assertIn("- 完整性校验：通过", report)
        self.assertIn("- 证据 SHA-256：`", report)
        self.assertIn("## 评审者 `codex`", report)
        self.assertIn("- CLI 版本：codex-cli 0.172.0", report)
        self.assertIn("### codex-001 [P1] `app.py:2`", report)
        self.assertIn("实际施加 `gpt-6.2-sol`（来源：技能默认", report)
        self.assertIn("实际施加 `high`（来源：技能默认", report)
        self.assertIn("- 服务商：OpenAI（来源：适配器固定", report)
        self.assertIn("只读沙箱", report)
        self.assertIn("原生 JSON Schema", report)
        self.assertIn("## 覆盖与限制", report)
        self.assertIn("### 输入清单", report)
        self.assertIn("## 复核记录", report)
        receipt = self.receipts("codex")[0]
        self.assertIn("--ignore-user-config", receipt["argv"])
        self.assertNotEqual(Path(receipt["cwd"]).resolve(), self.repo)
        self.assertEqual(sorted(receipt["files"]), ["schema.json"])

    def test_roster_model_and_effort_reach_argv_and_report(self):
        self.change()
        report = self.one_step("--reviewer", "codex,model=gpt-test-model,effort=xhigh", "worktree")
        argv = self.receipts("codex")[0]["argv"]
        self.assertEqual(argv[argv.index("-m") + 1], "gpt-test-model")
        self.assertIn("model_reasoning_effort=xhigh", argv)
        self.assertIn("实际施加 `gpt-test-model`（来源：用户指定）；请求 `gpt-test-model`", report)
        self.assertIn("实际施加 `xhigh`（来源：用户指定）", report)
        self.assertIn("model=`gpt-test-model`", report)
        self.assertIn("`codex`（model=gpt-test-model，effort=xhigh）", report)

    def test_run_rejects_reviewer_outside_roster(self):
        self.change()
        run_id = self.prepare("--reviewer", "codex", "worktree")["run-id"]
        result = self.cli("run", run_id, "--reviewer", "codex:second", code=2)
        self.assertIn("不在运行", result.stderr)
        self.assertEqual(self.calls("codex"), 0)

    def test_tampered_frozen_file_blocks_run_and_finalize(self):
        self.change()
        run_id = self.prepare("--reviewer", "codex", "worktree")["run-id"]
        batch = self.pack_dir(run_id) / "batches" / "batch-001.json"
        batch.write_text(batch.read_text(encoding="utf-8").replace("n + 2", "n * 2"), encoding="utf-8")
        result = self.cli("run", run_id, "--reviewer", "codex", code=2)
        self.assertIn("batches/batch-001.json 已被改动", result.stderr)
        self.assertEqual(self.calls("codex"), 0)
        result = self.cli("finalize", run_id, code=2)
        self.assertIn("batches/batch-001.json 已被改动", result.stderr)
        self.assertEqual(list((self.repo / "reports" / "cross-review").glob("*.md")), [])

    def test_tampered_focus_blocks_run(self):
        self.change()
        run_id = self.prepare("--reviewer", "codex", "--focus", "原始关注点", "worktree")["run-id"]
        pack = self.pack_dir(run_id) / "pack.json"
        data = json.loads(pack.read_text(encoding="utf-8"))
        data["focus"] = "被替换的关注点"
        pack.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        result = self.cli("run", run_id, "--reviewer", "codex", code=2)
        self.assertIn("关注点与清单记录不一致", result.stderr)
        self.assertEqual(self.calls("codex"), 0)

    def test_rerun_sends_frozen_input_after_workspace_and_criteria_change(self):
        self.change()
        installation = self.root / "installed" / "cross-review"
        shutil.copytree(SKILL, installation, ignore=shutil.ignore_patterns("__pycache__"))
        self.script = installation / "scripts" / "review.py"
        run_id = self.prepare("--reviewer", "codex", "--focus", "原样传递", "worktree")["run-id"]
        self.cli("run", run_id, "--reviewer", "codex", code=0)
        self.write("app.py", "def double(n):\n    return n - 9\n")
        self.write("later.py", "added after prepare\n")
        updated = "Review with updated criteria.\n"
        (installation / "references/review-criteria.md").write_text(updated, encoding="utf-8")
        self.cli("run", run_id, "--reviewer", "codex", code=0)
        first, second = self.receipts("codex")
        self.assertEqual(first["stdin"], second["stdin"])
        self.assertIn("n + 2", first["stdin"])
        self.assertIn("原样传递", first["stdin"])
        self.assertNotIn("later.py", second["stdin"])
        self.assertNotIn("n - 9", second["stdin"])
        fresh = self.prepare("--reviewer", "internal", "worktree")
        self.assertEqual(Path(fresh["prompt"]).read_text(encoding="utf-8"), updated)

    def test_rerun_replaces_only_that_reviewers_results(self):
        self.change()
        run_id = self.prepare("--reviewer", "codex", "--reviewer", "codex:second", "worktree")["run-id"]
        self.payload("codex", {"findings": [{"priority": "P2", "path": "app.py", "layer": "unstaged",
                                             "line": 2, "problem": "first answer", "verify": "check"}],
                               "limits": []})
        self.cli("run", run_id, "--reviewer", "codex", code=0)
        self.cli("run", run_id, "--reviewer", "codex:second", code=0)
        self.env["FAKE_CODEX_MODE"] = "fail"
        self.cli("run", run_id, "--reviewer", "codex", code=2)
        report = self.finalize(run_id, code=2)
        self.assertIn("### codex-second-001 [P2] `app.py:2`", report)
        self.assertNotIn("### codex-001", report)
        self.assertIn("运行错误：Codex 退出码 8", report)
        self.assertIn("- 运行状态：partial", report)

    def test_zero_batches_never_call_reviewers(self):
        self.write("app.py", "stable\n")
        self.commit()
        report = self.one_step("--reviewer", "codex", "worktree", code=0)
        self.assertIn("- 运行状态：empty", report)
        run_id = self.prepare("--reviewer", "codex", "worktree")["run-id"]
        self.cli("run", run_id, "--reviewer", "codex", code=0)
        report = self.finalize(run_id, code=0)
        self.assertIn("- 运行状态：empty", report)
        self.assertIn("未调用（零批次）", report)
        self.write(".env", "TOKEN=synthetic-fixture-value\n")
        report = self.one_step("--reviewer", "codex", "worktree", code=2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("跳过 `.env`（untracked）：凭据类文件名", report)
        run_id = self.prepare("--reviewer", "codex", "worktree")["run-id"]
        self.cli("run", run_id, "--reviewer", "codex", code=0)
        report = self.finalize(run_id, code=2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("全部候选均被跳过，未调用任何评审者", report)
        self.assertEqual(self.calls("codex"), 0)

    def test_unignored_pack_warns_and_gitignore_is_untouched(self):
        self.change()
        info = self.prepare("--reviewer", "codex", "worktree")
        self.assertIn("未被目标仓库的忽略规则覆盖", info["warning"])
        self.cli("run", info["run-id"], "--reviewer", "codex", code=0)
        self.assertIn("未被目标仓库的忽略规则覆盖", self.finalize(info["run-id"], code=0))
        self.assertFalse((self.repo / ".gitignore").exists())
        self.write(".gitignore", "reports/cross-review/\n")
        self.commit("ignore reports")
        self.write("app.py", "def double(n):\n    return n + 3\n")
        info = self.prepare("--reviewer", "codex", "worktree")
        self.assertNotIn("warning", info)
        self.assertEqual((self.repo / ".gitignore").read_text(encoding="utf-8"), "reports/cross-review/\n")

    def test_shared_validation_samples_through_native_schema(self):
        samples = load_samples()
        for name, text in samples["repository"].items():
            self.write(name, text)
        run_id = self.prepare("--reviewer", "codex", *samples["scope"])["run-id"]
        for sample in samples["samples"]:
            with self.subTest(sample["id"]):
                self.payload("codex", sample.get("raw") or json.dumps(sample["answer"]))
                self.cli("run", run_id, "--reviewer", "codex")
                report = self.finalize(run_id, code=None if sample["expect"] != "valid" else 0)
                located = report.count("### codex-0")
                if sample["expect"] == "invalid":
                    self.assertIn("- 运行状态：failed", report)
                    self.assertIn("批次 1 失败：Codex 答复不符合结果 schema", report)
                    self.assertEqual(located, 0)
                elif sample["expect"] == "unlocated":
                    self.assertIn("- 运行状态：partial", report)
                    self.assertIn("待定位（", report)
                    self.assertEqual(located, sample["located"])
                else:
                    self.assertIn("- 运行状态：complete", report)
                    self.assertNotIn("待定位（", report)
                    self.assertEqual(located, sample["located"])

    def test_argv_carries_no_evidence_focus_or_auto_approval(self):
        self.write("app.py", "secret-evidence-marker = 1\n")
        self.one_step("--focus", "focus-marker-text", "--reviewer", "codex", "repo")
        receipt = self.receipts("codex")[0]
        self.assert_clean_argv(receipt, "secret-evidence-marker", "focus-marker-text")
        self.assertIn("secret-evidence-marker", receipt["stdin"])
        self.assertIn("focus-marker-text", receipt["stdin"])
        for flag in ("--sandbox", "read-only", "--ephemeral", "--ignore-user-config", "shell_tool"):
            self.assertIn(flag, receipt["argv"])

    def test_prepare_rejects_bad_specs(self):
        self.change()
        cases = {"codex,effort=ultra": "不是规范级别", "nosuch": "未知评审者后端",
                 "codex:Bad Label": "评审者标签", "codex,model=a&b": "不允许的字符",
                 "codex,temperature=1": "只接受 model"}
        for spec, message in cases.items():
            with self.subTest(spec):
                result = self.cli("prepare", "--reviewer", spec, "worktree", code=2)
                self.assertIn(message, result.stderr)
        result = self.cli("prepare", "--reviewer", "codex", "--reviewer", "gpt", "worktree", code=2)
        self.assertIn("重复", result.stderr)
        self.assertFalse((self.repo / "reports" / "cross-review" / ".runs").exists())

    def test_rejected_model_fails_batch_with_hint(self):
        self.change()
        self.env["FAKE_CODEX_MODE"] = "fail"
        self.env["FAKE_CODEX_STDERR"] = "error: model_not_found: The model `nope` does not exist\n"
        report = self.one_step("--reviewer", "codex,model=nope", "worktree", code=2)
        self.assertIn("- 运行状态：failed", report)
        self.assertIn("模型被拒", report)
        self.assertIn("实际施加 `nope`（来源：用户指定）", report)
        self.assertNotIn("gpt-6.2-sol", report.split("## 覆盖与限制")[0].split("## 评审者")[1])
        self.assertEqual(len(self.receipts("codex")), 1)

    def test_missing_cli_gives_actionable_hint(self):
        for suffix in (".cmd", ".py", ""):
            (self.bin / f"codex{suffix}").unlink(missing_ok=True)
        self.change()
        report = self.one_step("--reviewer", "codex", "worktree", code=2)
        self.assertIn("PATH 中找不到本地 codex", report)
        self.assertIn("codex login status", report)

    def test_custom_base_url_makes_provider_unknown(self):
        self.change()
        base = dict(self.env)
        cases = [
            ("https://api.openai.com/v1", "- 服务商：OpenAI（来源：适配器固定"),
            ("https://gateway.example.test/v1", "- 服务商：unknown（来源：环境变量"),
            # Only the parsed hostname counts: lookalike prefixes are a gateway, not OpenAI.
            ("https://api.openai.com.gateway.example.test/v1", "- 服务商：unknown（来源：环境变量"),
            ("https://api.openai.com@gateway.example.test/v1", "- 服务商：unknown（来源：环境变量"),
        ]
        for url, expected in cases:
            with self.subTest(url):
                self.env = {**base, "OPENAI_BASE_URL": url}
                report = self.one_step("--reviewer", "codex", "worktree")
                self.assertIn(expected, report)

    def test_backends_lists_availability_and_evidence_separately(self):
        result = self.cli("backends", "--json", code=0)
        rows = {row["name"]: row for row in json.loads(result.stdout)}
        codex = rows["codex"]
        self.assertEqual(codex["availability"], "installed")
        self.assertEqual(codex["cli_version"], "codex-cli 0.172.0")
        self.assertEqual(codex["structured_output"], "native-schema")
        self.assertEqual(codex["defaults"]["model"], "gpt-6.2-sol")
        self.assertEqual(codex["defaults"]["retrieved"], "2026-11-29")
        self.assertIn(codex["evidence"]["level"], ("live", "help-only", "none"))
        before = json.dumps(codex["evidence"], sort_keys=True)
        for suffix in (".cmd", ".py", ""):
            (self.bin / f"codex{suffix}").unlink(missing_ok=True)
        rows = {row["name"]: row for row in json.loads(self.cli("backends", "--json", code=0).stdout)}
        self.assertEqual(rows["codex"]["availability"], "not-installed")
        self.assertEqual(json.dumps(rows["codex"]["evidence"], sort_keys=True), before)
        text = self.cli("backends", code=0).stdout
        self.assertIn("internal:", text)
        self.assertIn("availability: not-installed", text)

    def test_collection_failure_reports_failed_without_reviewer(self):
        self.change()
        self.commit()
        result = self.cli("prepare", "--reviewer", "codex", "commit", "no-such-ref", code=2)
        self.assertIn("取证失败", result.stderr)
        report = Path(result.stdout.split("report: ", 1)[1].strip()).read_text(encoding="utf-8")
        self.assertIn("- 运行状态：failed", report)
        self.assertEqual(self.calls("codex"), 0)

    def test_regression_fixture_targets_double(self):
        fixture = self.root / "fixture"
        result = subprocess.run([sys.executable, str(FIXTURE_SCRIPT), "build", str(fixture)],
                                env=self.env, capture_output=True, encoding="utf-8", check=True)
        info = json.loads(result.stdout)
        self.assertEqual(info["fixture"], "double-plus-two-v1")
        self.assertEqual(info["target"], "mathutil.py:3")
        self.repo = fixture
        self.payload("codex", {"findings": [{"priority": "P1", "path": "mathutil.py", "layer": "commit",
                                             "line": 3, "problem": "n + 2", "verify": "double(3) == 6"}],
                               "limits": []})
        report = self.one_step("--reviewer", "codex", "commit", "HEAD")
        self.assertIn("### codex-001 [P1] `mathutil.py:3`", report)
        evidence = json.loads(self.receipts("codex")[0]["stdin"].split("JSON structure.\n", 1)[1])["evidence"]
        self.assertIn("+    return n + 2", evidence[0]["content"])
        self.assertIn("-    return n * 2", evidence[0]["content"])


if __name__ == "__main__":
    unittest.main()
