"""Observable Markdown and offline HTML outputs from the review CLI."""
import json
import shutil
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

from support import Harness


class Page(HTMLParser):
    def __init__(self, markdown):
        super().__init__()
        self.ids = []
        self.links = []
        self.tags = set()
        self.chunks = []
        self.feed(markdown.with_suffix(".html").read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.add(tag)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if "href" in attrs:
            self.links.append(attrs["href"])

    def handle_data(self, data):
        self.chunks.append(data)


class OfflineReportTest(Harness):
    def test_empty_review_creates_a_discoverable_pair_and_excludes_both_files(self):
        self.write("app.py", "pass\n")
        self.commit()
        md = Path(self.cli("--reviewer", "codex", "worktree", code=0).stdout.strip())
        html = md.with_suffix(".html")
        self.assertIn(f"]({html.name})", md.read_text(encoding="utf-8"))
        self.assertIn("范围内没有可送审的改动", html.read_text(encoding="utf-8"))
        self.git("add", "--", str(md), str(html))
        info = self.prepare("--reviewer", "internal", "worktree")
        self.assertEqual(info["batches"], "0")

    def test_panel_links_to_actual_reviewers_and_ordered_findings_and_preserves_plain_text(self):
        name = "中文文件.py"
        self.write(name, "value = 2\n")
        info = self.prepare("--reviewer", "internal:a", "--reviewer", "internal:b",
                            "--focus", "a < b\n## 复核记录", "worktree")
        problem = '## 评审者 `pretend`\r\n### false-001 [P0] `a:1`\n<sample title="汉字"> & `copy`'
        for key, priority in (("internal:a", "P2"), ("internal:b", "P0")):
            finding = {"path": name, "layer": "untracked", "line": 1,
                       "priority": priority, "problem": problem, "verify": "读取 <input>"}
            self.cli("submit", info["run-id"], "--reviewer", key, "--batch", "1", "--host", "fixture",
                     stdin=json.dumps({"findings": [finding], "limits": ["上线耗时未测"]}), code=0)
        md = Path(self.cli("finalize", info["run-id"], code=0).stdout.strip())
        page = Page(md)
        for anchor in ("reviewer-internal-a", "internal-a-001", "reviewer-internal-b",
                       "internal-b-001", "cross-reference", "coverage", "review-notes"):
            self.assertEqual(page.ids.count(anchor), 1, anchor)
            self.assertIn("#" + anchor, page.links)
        self.assertLess(page.ids.index("internal-a-001"), page.ids.index("internal-b-001"))
        self.assertNotIn("reviewer-pretend", page.ids)
        self.assertNotIn("false-001", page.ids)
        self.assertNotIn("sample", page.tags)
        self.assertNotIn("input", page.tags)
        self.assertTrue(all(link.startswith("#") for link in page.links))
        text = "".join(page.chunks)
        for phrase in ("[P2]", "[P0]", name + ":1", "未测", "读取 <input>", 'a < b\n## 复核记录',
                       problem.replace("\r\n", "\n"), "2 名评审者"):
            self.assertIn(phrase, text)

    def test_refresh_reads_appended_notes_from_the_copied_report_alone(self):
        self.write("app.py", "pass\n")
        self.install_codex()
        self.payload("codex", {"findings": [{"path": "app.py", "layer": "untracked", "line": 1,
                     "priority": "P1", "problem": "结果为零", "verify": "比较两次运行"}], "limits": []})
        original = Path(self.cli("--reviewer", "codex", "worktree", code=0).stdout.strip())
        md = self.root / original.name
        shutil.copyfile(original, md)
        note = 'codex-001 已确认 <sample title="验证"> & 记录\n## 另一段备注'
        with md.open("a", encoding="utf-8") as handle:
            handle.write("\n" + note + "\n")
        path = Path(self.cli("refresh-html", str(md), code=0).stdout.strip())
        self.assertEqual(path, md.with_suffix(".html"))
        page = Page(md)
        self.assertIn(note, "".join(page.chunks))
        self.assertGreaterEqual(page.links.count("#codex-001"), 2)
        self.assertNotIn("sample", page.tags)
        self.assertNotIn("已确认 <sample", "".join(Page(original).chunks))
        first = path.read_bytes()
        path.write_bytes(first.replace(b"\n", b"\r\n"))
        self.cli("refresh-html", str(md), code=0)
        self.assertEqual(path.read_bytes(), first)
        self.assertEqual(self.calls("codex"), 2)

        path.write_text("another document", encoding="utf-8")
        self.cli("refresh-html", str(md), code=2)
        self.assertEqual(path.read_text(encoding="utf-8"), "another document")

    def test_collection_failure_from_prepare_and_one_step_preserves_stdout_and_exit_code(self):
        self.write("app.py", "pass\n")
        self.commit()
        self.install_codex()
        for args in (("prepare", "--reviewer", "internal"), ("--reviewer", "codex")):
            with self.subTest(args=args):
                output = self.cli(*args, "commit", "missing-ref", code=2).stdout.strip()
                if args[0] == "prepare":
                    self.assertTrue(output.startswith("report: "))
                    output = output.removeprefix("report: ")
                md = Path(output)
                self.assertEqual(md.parent, self.repo / "reports" / "cross-review")
                page_text = "".join(Page(md).chunks)
                for value in ("取证失败，未调用任何评审者", "运行状态：failed", "运行错误", "missing-ref"):
                    self.assertIn(value, md.read_text(encoding="utf-8"))
                    self.assertIn(value, page_text)
        self.assertEqual(self.calls("codex"), 0)

    def test_concurrent_finalize_keeps_failed_and_partial_editions_and_skips_occupied_stems(self):
        self.write("app.py", "pass\n")
        self.write(".env", "fixture\n")
        run_id = self.prepare("--reviewer", "internal:a", "--reviewer", "internal:b", "worktree")["run-id"]
        failed = Path(self.cli("finalize", run_id, code=2).stdout.strip())
        self.assertIn("运行状态：failed", "".join(Page(failed).chunks))
        original_pair = {p: p.read_bytes() for p in (failed, failed.with_suffix(".html"))}
        occupied = failed.with_name(f"{run_id}.2.html")
        occupied.write_text("unrelated", encoding="utf-8")
        self.cli("submit", run_id, "--reviewer", "internal:a", "--batch", "1",
                 stdin=json.dumps({"findings": [], "limits": ["缺少样本"]}), code=0)
        with ThreadPoolExecutor(2) as pool:
            futures = [pool.submit(self.cli, "finalize", run_id, code=2) for _ in range(2)]
            paths = [Path(job.result().stdout.strip()) for job in futures]
        self.assertEqual({p.name for p in paths}, {f"{run_id}.3.md", f"{run_id}.4.md"})
        for path in paths:
            text = "".join(Page(path).chunks)
            for value in ("运行状态：partial", "缺少样本", "未提交", "凭据类文件名"):
                self.assertIn(value, text)
            self.assertIn(f"]({path.with_suffix('.html').name})", path.read_text(encoding="utf-8"))
        self.assertEqual(occupied.read_text(encoding="utf-8"), "unrelated")
        for path, data in original_pair.items():
            self.assertEqual(path.read_bytes(), data)
