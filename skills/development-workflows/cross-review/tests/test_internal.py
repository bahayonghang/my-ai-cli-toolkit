"""Internal reviewer: prepare -> per-batch submit -> finalize, with zero external CLI calls (#79)."""
import json
import re
import unittest

from support import REAL_CLIS, SKILL, Harness, load_samples

FILLER = "a line of plain data\n" * 2400  # about 50 KB: one file per batch


def finding(path, line, problem="加 2 不是翻倍", layer="unstaged", priority="P1"):
    return {"priority": priority, "path": path, "layer": layer, "line": line,
            "problem": problem, "verify": "断言 double(3) == 6"}


def answer(*findings, limits=()):
    return {"findings": list(findings), "limits": list(limits)}


class InternalReviewerTest(Harness):
    def setUp(self):
        super().setUp()
        for name in REAL_CLIS:
            if name == "codex":
                self.install_codex()
            else:
                self.fake(name, "print('{}')\n")

    def assert_no_external_calls(self):
        for name in REAL_CLIS:
            self.assertEqual(self.calls(name), 0, name)

    def submit(self, run_id, batch, value, *extra, reviewer="internal", code=None):
        text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)
        return self.cli("submit", run_id, "--reviewer", reviewer, "--batch", str(batch), *extra,
                        stdin=text, code=code)

    def change(self):
        self.write("app.py", "def double(n):\n    return n * 2\n")
        self.commit()
        self.write("app.py", "def double(n):\n    return n + 2\n")

    def three_batches(self):
        for name in ("a.txt", "b.txt", "c.txt"):
            self.write(name, FILLER)
        info = self.prepare("--reviewer", "internal", "repo")
        self.assertEqual(info["batches"], "3")
        return info["run-id"]

    def results(self, run_id, key="internal"):
        return self.pack_dir(run_id) / "results" / key.replace(":", "--")

    # -- the host flow ---------------------------------------------------------------------
    def test_host_flow_never_calls_an_external_cli(self):
        self.change()
        info = self.prepare("--reviewer", "internal", "--focus", "关注边界值", "worktree")
        run_id = info["run-id"]
        self.assertEqual(info["reviewers"], "internal")
        self.assertTrue(info["prompt"].endswith("prompt.md"))
        self.assertTrue(info["schema"].endswith("result.schema.json"))
        self.assertTrue(info["batch"].endswith("batch-001.json"))
        result = self.submit(run_id, 1, answer(finding("app.py", 2)),
                             "--host", "claude-code", "--model", "opus-host", code=0)
        self.assertIn("1/1", result.stdout)
        report = self.finalize(run_id, code=0)
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("## 评审者 `internal`", report)
        self.assertIn("- 宿主：claude-code", report)
        self.assertIn("### internal-001 [P1] `app.py:2`", report)
        self.assertIn("内部提交（stdin JSON，经共享校验）", report)
        self.assertIn("关注边界值", report)
        self.assertNotIn("CLI 版本", report.split("## 评审者 `internal`")[1].split("## 覆盖与限制")[0])
        self.assert_no_external_calls()

    def test_prepare_without_reviewer_never_falls_back_to_codex(self):
        self.change()
        result = self.cli("prepare", "worktree", code=2)
        self.assertIn("名单至少需要一名评审者", result.stderr)
        self.assert_no_external_calls()
        # Contrast: the legacy scope-only form does reach the Codex stand-in.
        self.one_step("worktree", code=0)
        self.assertGreater(self.calls("codex"), 0)

    def test_internal_reviewer_cannot_use_run_or_one_step(self):
        self.change()
        run_id = self.prepare("--reviewer", "internal", "worktree")["run-id"]
        result = self.cli("run", run_id, "--reviewer", "internal", code=2)
        self.assertIn("submit", result.stderr)
        result = self.cli("--reviewer", "internal", "worktree", code=2)
        self.assertIn("两阶段", result.stderr)
        self.assert_no_external_calls()

    # -- shared validation -----------------------------------------------------------------
    def test_shared_validation_samples_through_submit(self):
        samples = load_samples()
        for name, text in samples["repository"].items():
            self.write(name, text)
        run_id = self.prepare("--reviewer", "internal", *samples["scope"])["run-id"]
        for sample in samples["samples"]:
            with self.subTest(sample["id"]):
                result = self.submit(run_id, 1, sample.get("raw") or json.dumps(sample["answer"]))
                report = self.finalize(run_id, code=None if sample["expect"] != "valid" else 0)
                located = report.count("### internal-0")
                if sample["expect"] == "invalid":
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("未通过校验", result.stderr)
                    self.assertIn("- 运行状态：failed", report)
                    self.assertIn("批次 1 失败：内部提交不符合结果 schema", report)
                    self.assertEqual(located, 0)
                elif sample["expect"] == "unlocated":
                    self.assertEqual(result.returncode, 2)
                    self.assertIn("待定位", result.stdout)
                    self.assertIn("- 运行状态：partial", report)
                    self.assertIn("待定位（", report)
                    self.assertEqual(located, sample["located"])
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertIn("- 运行状态：complete", report)
                    self.assertNotIn("待定位（", report)
                    self.assertEqual(located, sample["located"])
        self.assert_no_external_calls()

    def test_out_of_range_line_and_path_from_another_batch_are_unlocated(self):
        run_id = self.three_batches()
        self.submit(run_id, 1, answer(finding("a.txt", 9999, "越界", layer="file"),
                                      finding("b.txt", 3, "批外路径", layer="file"),
                                      finding("a.txt", 3, "可定位", layer="file")), code=2)
        for number in (2, 3):
            self.submit(run_id, number, answer(), code=0)
        report = self.finalize(run_id, code=2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("### internal-001 [P1] `a.txt:3`", report)
        self.assertNotIn("### internal-002", report)
        self.assertIn("待定位（a.txt:9999 超出该批证据）：越界", report)
        self.assertIn("待定位（b.txt:3，file 路径或证据层不属于本批）：批外路径", report)

    def test_bad_json_and_extra_keys_fail_only_that_batch(self):
        run_id = self.three_batches()
        result = self.submit(run_id, 1, "{not json", code=2)
        self.assertIn("不是有效 JSON", result.stderr)
        result = self.submit(run_id, 2, {"findings": [], "limits": [], "summary": "extra"}, code=2)
        self.assertIn("多余键 summary", result.stderr)
        extra = dict(finding("c.txt", 2, layer="file"), confidence="high")
        result = self.submit(run_id, 3, answer(extra), code=2)
        self.assertIn("多余键 confidence", result.stderr)
        report = self.finalize(run_id, code=2)
        self.assertIn("- 运行状态：failed", report)
        self.assertIn("批次 1 失败：内部提交不符合结果 schema，丢弃该批：不是有效 JSON", report)
        self.assertIn("批次 2 失败：内部提交不符合结果 schema，丢弃该批：顶层多余键 summary", report)
        self.assertIn("批次 3 失败：内部提交不符合结果 schema，丢弃该批：第 1 条发现多余键 confidence", report)
        self.submit(run_id, 1, answer(finding("a.txt", 5, layer="file")), code=0)
        report = self.finalize(run_id, code=2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("### internal-001 [P1] `a.txt:5`", report)
        self.assertNotIn("批次 1 失败", report)

    def test_resubmitting_a_batch_replaces_it(self):
        self.change()
        run_id = self.prepare("--reviewer", "internal", "worktree")["run-id"]
        self.submit(run_id, 1, answer(finding("app.py", 2, "第一次提交")), code=0)
        self.submit(run_id, 1, answer(finding("app.py", 2, "第二次提交", priority="P2")), code=0)
        report = self.finalize(run_id, code=0)
        self.assertIn("### internal-001 [P2] `app.py:2`", report)
        self.assertIn("第二次提交", report)
        self.assertNotIn("第一次提交", report)
        self.assertNotIn("### internal-002", report)

    # -- status rules ----------------------------------------------------------------------
    def test_all_missing_and_zero_submissions(self):
        run_id = self.three_batches()
        report = self.finalize(run_id, code=2)
        self.assertIn("- 运行状态：failed", report)
        self.assertIn("- 状态：failed（失败；原因：未提交）", report)
        self.assertIn("- 已提交批次：0 / 3", report)
        self.assertIn("未提交任何批次", report)
        self.submit(run_id, 1, answer(), code=0)
        self.submit(run_id, 3, answer(), code=0)
        report = self.finalize(run_id, code=2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("- 完成批次：2 / 3", report)
        self.assertIn("未提交批次：2", report)
        self.submit(run_id, 2, answer(), code=0)
        report = self.finalize(run_id, code=0)
        self.assertIn("- 运行状态：complete", report)
        self.assertIn("- 完成批次：3 / 3", report)
        self.assertIn("已评审批次中无可定位发现。", report)
        self.assertNotIn("未提交批次", report)
        self.assert_no_external_calls()

    def test_roster_acceptance_with_the_same_codex_answers(self):
        codex_answer = answer(finding("app.py", 2))
        self.change()
        self.payload("codex", codex_answer)
        run_id = self.prepare("--reviewer", "codex", "worktree")["run-id"]
        self.cli("run", run_id, "--reviewer", "codex", code=0)
        report = self.finalize(run_id, code=0)
        self.assertIn("- 运行状态：complete", report)
        run_id = self.prepare("--reviewer", "codex", "--reviewer", "internal", "worktree")["run-id"]
        self.cli("run", run_id, "--reviewer", "codex", code=0)
        report = self.finalize(run_id, code=2)
        self.assertIn("- 运行状态：partial", report)
        self.assertIn("- 评审者名单：`codex`、`internal`", report)
        self.assertIn("## 评审者 `internal`", report)
        self.assertIn("### codex-001 [P1] `app.py:2`", report)
        self.assertIn("- 状态：failed（失败；原因：未提交）", report)

    def test_zero_batch_run_refuses_submit_and_is_empty(self):
        self.write("app.py", "stable\n")
        self.commit()
        run_id = self.prepare("--reviewer", "internal", "worktree")["run-id"]
        result = self.submit(run_id, 1, answer(), code=2)
        self.assertIn("零批次", result.stderr)
        report = self.finalize(run_id, code=0)
        self.assertIn("- 运行状态：empty", report)
        self.assertIn("未调用（零批次）", report)

    # -- refusals --------------------------------------------------------------------------
    def test_submit_refuses_reviewers_outside_roster_external_keys_and_bad_batches(self):
        self.change()
        run_id = self.prepare("--reviewer", "codex", "--reviewer", "internal", "worktree")["run-id"]
        cases = {("internal:other", "1"): "不在运行", ("codex", "1"): "只接受内部评审者",
                 ("gpt", "1"): "只接受内部评审者", ("internal", "0"): "批次",
                 ("internal", "2"): "批次"}
        for (reviewer, batch), message in cases.items():
            with self.subTest(reviewer=reviewer, batch=batch):
                result = self.cli("submit", run_id, "--reviewer", reviewer, "--batch", batch,
                                  stdin=json.dumps(answer()), code=2)
                self.assertIn(message, result.stderr)
        for extra, message in ((("--effort", "ultra"), "规范级别"), (("--model", "a&b"), "不允许的字符"),
                               (("--host", "bad host!"), "宿主"), (("--by", "nobody"), "invalid choice")):
            with self.subTest(extra=extra):
                result = self.submit(run_id, 1, answer(), *extra, code=2)
                self.assertIn(message, result.stderr)
        self.assertFalse((self.pack_dir(run_id) / "results").exists())
        self.assert_no_external_calls()

    def test_submit_against_tampered_pack_is_refused(self):
        self.change()
        run_id = self.prepare("--reviewer", "internal", "worktree")["run-id"]
        batch = self.pack_dir(run_id) / "batches" / "batch-001.json"
        batch.write_text(batch.read_text(encoding="utf-8").replace("n + 2", "n * 2"), encoding="utf-8")
        result = self.submit(run_id, 1, answer(finding("app.py", 2)), code=2)
        self.assertIn("batches/batch-001.json 已被改动", result.stderr)
        self.assertFalse(self.results(run_id).exists())
        result = self.cli("finalize", run_id, code=2)
        self.assertIn("已被改动", result.stderr)

    # -- report section --------------------------------------------------------------------
    def test_report_records_host_label_and_requested_versus_applied_values(self):
        self.write("a.txt", FILLER)
        self.write("b.txt", FILLER)
        info = self.prepare("--reviewer", "internal:deep,model=opus-x,effort=high", "repo")
        run_id = info["run-id"]
        self.assertEqual(info["batches"], "2")
        self.submit(run_id, 1, answer(finding("a.txt", 4, layer="file", priority="P2")),
                    "--host", "claude-code", "--model", "opus-host",
                    "--effort", "high", reviewer="internal:deep", code=0)
        self.submit(run_id, 2, answer(finding("b.txt", 6, layer="file", priority="P0")),
                    "--host", "claude-code", "--by", "subagent", reviewer="internal:deep", code=0)
        report = self.finalize(run_id, code=0)
        section = report.split("## 评审者 `internal:deep`")[1].split("## 覆盖与限制")[0]
        self.assertIn("- 标签：deep", section)
        self.assertIn("- 宿主：claude-code", section)
        model = next(line for line in section.splitlines() if line.startswith("- model："))
        self.assertIn("请求 `opus-x`", model)
        self.assertIn("批次 1：`opus-host`（宿主自身）", model)
        self.assertIn("批次 2：子代理未能指定或未报告（子代理）", model)
        self.assertIn("未按请求施加", model)
        effort = next(line for line in section.splitlines() if line.startswith("- effort："))
        self.assertIn("请求 `high`", effort)
        self.assertIn("批次 1：`high`（宿主自身）", effort)
        self.assertIn("`internal:deep`（model=opus-x，effort=high）", report)
        self.assertIn("- 服务商：unknown（来源：无法核实；", section)
        self.assertIn("### internal-deep-001 [P0] `b.txt:6`", section)
        self.assertIn("### internal-deep-002 [P2] `a.txt:4`", section)
        self.assert_no_external_calls()

    def test_matching_values_are_recorded_once(self):
        self.change()
        run_id = self.prepare("--reviewer", "internal,model=opus-x", "worktree")["run-id"]
        self.submit(run_id, 1, answer(), "--host", "codex", "--model", "opus-x", code=0)
        report = self.finalize(run_id, code=0)
        model = next(line for line in report.splitlines() if line.startswith("- model："))
        self.assertIn("全部已提交批次：`opus-x`（宿主自身）", model)
        self.assertNotIn("未按请求施加", model)
        effort = next(line for line in report.splitlines() if line.startswith("- effort："))
        self.assertIn("请求 未指定", effort)
        self.assertIn("未记录", effort)


class InternalWorkflowDocsTest(unittest.TestCase):
    """SKILL.md must route an unnamed-reviewer request through prepare/submit/finalize only."""

    def setUp(self):
        self.text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        match = re.search(r"^## 内部评审.*?(?=^## )", self.text, re.S | re.M)
        self.assertIsNotNone(match, "SKILL.md needs a 内部评审 section")
        self.section = match.group(0)

    def test_internal_section_uses_only_two_phase_commands(self):
        commands = [line for line in self.section.splitlines() if "review.py" in line]
        self.assertGreaterEqual(len(commands), 3)
        verbs = set()
        for line in commands:
            verb = line.split('review.py"', 1)[1].split()[0]
            self.assertIn(verb, ("prepare", "submit", "finalize"), line)
            verbs.add(verb)
            if verb in ("prepare", "submit"):
                self.assertIn("--reviewer internal", line)
        self.assertEqual(verbs, {"prepare", "submit", "finalize"})

    def test_internal_section_states_anchor_leaf_and_model_rules(self):
        for phrase in ("只读", "锚定", "子代理", "叶子评审者", "不再委托", "model", "effort"):
            self.assertIn(phrase, self.section)

    def test_description_routes_unnamed_review_to_internal(self):
        head = self.text.split("---", 2)[1]
        description = re.search(r'^description: "(.*)"$', head, re.M).group(1)
        self.assertLessEqual(len(description), 1024)
        self.assertNotRegex(description, "[<>]")
        self.assertIn("帮我审查这个 PR", description)
        self.assertIn("internal", description)
        self.assertIn("Codex", description)


if __name__ == "__main__":
    unittest.main()
