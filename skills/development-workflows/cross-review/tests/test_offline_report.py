"""Observable Markdown and offline HTML outputs from the review CLI."""
import json
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

from support import Harness


def markdown_headings(markdown):
    """Read ATX headings outside CommonMark fenced code in these generated reports."""
    headings = []
    fence = ""
    for line in markdown.splitlines():
        marker = re.fullmatch(r" {0,3}(`{3,}|~{3,})[ \t]*", line)
        if fence:
            if marker and marker[1].startswith(fence):
                fence = ""
        elif marker:
            fence = marker[1]
        elif line.startswith(("## ", "### ")):
            headings.append(line)
    return headings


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
    def test_refresh_rejects_invalid_copies_without_writing_in_their_directory(self):
        folder = self.root / "copied report"
        folder.mkdir()
        md = folder / "audit.md"
        self.cli("refresh-html", str(md), code=2)
        self.assertEqual(list(folder.iterdir()), [])
        md.write_text("an ordinary document", encoding="utf-8")
        self.cli("refresh-html", str(md), code=2)
        self.assertEqual(list(folder.iterdir()), [md])

    def stop_before_publish(self, target, *command):
        # Stop the real CLI at the filesystem boundary, bypassing Python cleanup handlers.
        program = """
import os, runpy, sys
from pathlib import Path
target, script, *sys.argv = sys.argv[1:]
def stop(event, args):
    if event == 'os.rename' and Path(args[1]) == Path(target):
        os._exit(73)
sys.addaudithook(stop)
sys.path.insert(0, str(Path(script).parent))
runpy.run_path(script, run_name='__main__')
"""
        result = subprocess.run([sys.executable, "-c", program, str(target), str(self.script),
                                 str(self.script), "--repo", str(self.repo), *command],
                                env=self.env, capture_output=True)
        self.assertEqual(result.returncode, 73, result.stderr)

    def test_finalize_retry_finishes_edition_interrupted_between_html_and_markdown(self):
        self.write("app.py", "pass\n")
        run_id = self.prepare("--reviewer", "internal", "worktree")["run-id"]
        md = self.repo / "reports" / "cross-review" / f"{run_id}.md"
        self.stop_before_publish(md, "finalize", run_id)
        html = md.with_suffix(".html").read_bytes()
        self.assertFalse(md.exists())
        retry = Path(self.cli("finalize", run_id, code=2).stdout.strip())
        self.assertIn("运行状态：failed", md.read_text(encoding="utf-8"))
        self.assertEqual(md.with_suffix(".html").read_bytes(), html)
        self.assertTrue(retry.is_file())

    def test_refresh_recovers_after_process_exit_during_publication(self):
        self.write("app.py", "pass\n")
        run_id = self.prepare("--reviewer", "internal", "worktree")["run-id"]
        md = Path(self.cli("finalize", run_id, code=2).stdout.strip())
        self.stop_before_publish(md.with_suffix(".html"), "refresh-html", str(md))
        self.cli("refresh-html", str(md), code=0)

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
        problem = ('代码片段\n```\n  ```` \n~~~\n~~~~\n## 评审者 `pretend`\r\n'
                   '### false-001 [P0] `a:1`\n<sample title="汉字"> & `copy`')
        for key, priority in (("internal:a", "P2"), ("internal:b", "P0")):
            finding = {"path": name, "layer": "untracked", "line": 1,
                       "priority": priority, "problem": problem, "verify": "读取 <input>"}
            self.cli("submit", info["run-id"], "--reviewer", key, "--batch", "1", "--host", "fixture",
                     stdin=json.dumps({"findings": [finding], "limits": ["上线耗时未测"]}), code=0)
        md = Path(self.cli("finalize", info["run-id"], code=0).stdout.strip())
        markdown = md.read_text(encoding="utf-8")
        self.assertIn("a < b\n## 复核记录", markdown)
        self.assertIn(problem.replace("\r\n", "\n"), markdown)
        headings = markdown_headings(markdown)
        self.assertEqual(headings.count("## 复核记录"), 1)
        self.assertNotIn("## 评审者 `pretend`", headings)
        self.assertNotIn("### false-001 [P0] `a:1`", headings)
        self.assertIn("## 覆盖与限制", headings)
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

    def test_refresh_reads_multiline_fields_from_a_previous_report(self):
        md = self.root / "20261203T114805Z-worktree-62b35ffb.md"
        md.write_text(f"# Cross Review 代码审查 · worktree\n\n[离线 HTML]({md.stem}.html)\n\n"
                      "<!-- cross-review lines: 2 -->\n- 重点：a < b\n## 复核记录\n\n"
                      "## 复核记录\n\n旧版追加的备注\n", encoding="utf-8")
        self.cli("refresh-html", str(md), code=0)
        page = Page(md)
        self.assertIn("重点：a < b\n## 复核记录", "".join(page.chunks))
        self.assertIn("旧版追加的备注", "".join(page.chunks))
        self.assertEqual(page.ids.count("review-notes"), 1)

    def test_multiline_git_path_preserves_the_finding_heading_and_exact_location(self):
        # Git trees can store this filename even on hosts that cannot check it out.
        name = "source\n## 复核记录.py"
        self.write("source.py", "pass\n")
        blob = self.git("hash-object", "-w", "source.py")
        tree = subprocess.run(["git", "mktree", "-z"], cwd=self.repo, env=self.env,
                              input=f"100644 blob {blob}\t{name}\0".encode(),
                              capture_output=True, check=True).stdout.decode().strip()
        commit = self.git("commit-tree", tree, "-m", "fixture")
        run_id = self.prepare("--reviewer", "internal", "commit", commit)["run-id"]
        finding = {"path": name, "layer": "commit", "line": 1, "priority": "P2",
                   "problem": "problem", "verify": "check"}
        self.cli("submit", run_id, "--reviewer", "internal", "--batch", "1",
                 stdin=json.dumps({"findings": [finding], "limits": []}), code=0)
        md = Path(self.cli("finalize", run_id, code=0).stdout.strip())
        markdown = md.read_text(encoding="utf-8")
        page = Page(md)
        self.assertTrue(any(h.startswith("### internal-001 [P2]") for h in markdown_headings(markdown)))
        self.assertIn(name + ":1", markdown)
        self.assertIn(name + ":1", "".join(page.chunks))
        self.assertIn("#internal-001", page.links)

    def test_refresh_of_renamed_copy_beside_original_preserves_original_pair(self):
        self.write("app.py", "pass\n")
        run_id = self.prepare("--reviewer", "internal", "worktree")["run-id"]
        original = Path(self.cli("finalize", run_id, code=2).stdout.strip())
        html = original.with_suffix(".html")
        original_pair = (original.read_bytes(), html.read_bytes())
        copy = original.with_name("audit.md")
        copy.write_bytes(original_pair[0] + "\n副本独有的复核记录\n".encode())
        result = self.cli("refresh-html", str(copy), code=2)
        self.assertIn("单独目录", result.stderr)
        self.assertEqual((original.read_bytes(), html.read_bytes()), original_pair)

    def test_refresh_reads_appended_notes_from_the_copied_report_alone(self):
        self.write("app.py", "pass\n")
        self.install_codex()
        self.payload("codex", {"findings": [{"path": "app.py", "layer": "untracked", "line": 1,
                     "priority": "P1", "problem": "结果为零", "verify": "比较两次运行"}], "limits": []})
        original = Path(self.cli("--reviewer", "codex", "worktree", code=0).stdout.strip())
        md = self.root / "audit.md"
        shutil.copyfile(original, md)
        other_html = md.with_suffix(".html")
        other_html.write_text("separate audit", encoding="utf-8")
        note = 'codex-001 已确认 <sample title="验证"> & 记录\n## 另一段备注'
        with md.open("a", encoding="utf-8") as handle:
            handle.write("\n" + note + "\n")
        path = Path(self.cli("refresh-html", str(md), code=0).stdout.strip())
        self.assertEqual(path, md.parent / original.with_suffix(".html").name)
        self.assertIn(f"]({path.name})", md.read_text(encoding="utf-8"))
        self.assertEqual(other_html.read_text(encoding="utf-8"), "separate audit")
        page = Page(path)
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
