"""Exercise installed ticket skill entry points against temporary tickets and a simulated tracker."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_tickets_review import SKILL_DIR, VALID_EN_REPORT
import revise_ticket
import ticket_precheck


class InstalledPanelTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.pkg = self.root / "standalone-install"
        for name in ("scripts", "references"):
            shutil.copytree(SKILL_DIR / name, self.pkg / name, ignore=shutil.ignore_patterns("__pycache__"))
        self.repo = self.root / "repo"
        self.issues = self.repo / ".scratch" / "test" / "issues"
        self.issues.mkdir(parents=True)
        self.ticket = self.issues / "01.md"
        self.ticket.write_text("# 测试\nAC1: --bad\n", encoding="utf-8")
        (self.repo / "tool.py").write_text("FLAGS = ['--good']\n", encoding="utf-8")

    def cli(self, script, *args, stdin=None, code=0):
        proc = subprocess.run([sys.executable, str(self.pkg / "scripts" / script), *map(str, args)],
                              cwd=self.repo, input=stdin, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        return json.loads(proc.stdout) if proc.stdout else proc.stderr

    def prepare(self, *args):
        result = self.cli("ticket_precheck.py", "--prepare", "--tracker", "local",
                          "--issues-dir", ".scratch/test/issues", "--evidence", "tool.py", *args)
        self.pack = Path(result["run"]["pack"])
        self.addCleanup(shutil.rmtree, self.pack.parent)
        return result["run"]

    def panel(self, action, *args, **kwargs):
        return self.cli("ticket_panel.py", action, self.pack, *args, **kwargs)

    def answer(self, slot=1, batch=1):
        packet = self.panel("packet", "--slot", slot, "--batch", batch)
        return {"assignment": packet["evidence"]["assignment"], "covered": packet["evidence"]["covered"],
                "findings": [], "limits": []}

    def submit(self, slot, batch, answer, *args, code=0):
        return self.panel("submit", "--slot", slot, "--batch", batch, *args,
                          stdin=json.dumps(answer), code=code)

    def report(self, decisions):
        draft = self.root / "report.md"
        precheck = json.loads(self.pack.read_bytes())["precheck"]
        header = "\n".join(f"{k}: {precheck[k]}" for k in
                           ("tracker", "target", "scope_mode", "scope_slug", "ticket_count"))
        body = VALID_EN_REPORT.split("\n---\n", 1)[1].replace(
            "## Findings\n\nNone", "## Findings\n\n### TKR-01 · typo\n\n01.md AC1: tool.py:1 uses --good.")
        draft.write_text(f"---\nskill: tickets-review\n{header}\n---\n{body}", encoding="utf-8")
        path = self.root / "decisions.json"
        path.write_text(json.dumps(decisions), encoding="utf-8")
        return self.cli("write_ticket_review_report.py", "--scope-slug", "local-test", "--pack",
                        self.pack, "--decisions", path, "--input", draft)

    def test_default_is_standalone_and_revision_requires_explicit_mode(self):
        run = self.prepare()
        self.assertEqual([r["backend"] for r in run["roster"]], ["internal"])
        answer = self.answer()
        self.submit(1, 1, answer)
        self.report({})
        reason = self.cli("revise_ticket.py", self.pack, "--ticket", "01.md", "--finding", "TKR-01",
                          "--body-file", self.ticket, code=1)
        self.assertIn("requires a revision run", reason)
        self.assertIn("--bad", self.ticket.read_text(encoding="utf-8"))

    def test_batch_binding_fallback_readback_and_retry_after_partial_success(self):
        second = self.issues / "02.md"
        second.write_bytes(self.ticket.read_bytes())
        self.prepare("--revise", "--batch-size", "1", "--reviewer", "native:reader,effort=high",
                     "--reviewer", "codex,model=demo,effort=xhigh")
        decisions = {}
        for batch in (1, 2):
            native = self.answer(1, batch)
            external = self.answer(2, batch)
            if batch == 1:
                rejected = self.submit(1, 1, external, "--effort", "high", code=2)
                self.assertIn("wrong assignment", rejected["reason"])
            self.submit(1, batch, native, "--effort", "high")
            failure = self.panel("run", "--slot", 2, "--batch", batch, code=2)
            self.assertEqual(failure["status"], "failed")
            self.assertFalse(self.panel("status", code=2)["complete"])
            external["findings"] = [dict(ticket=external["covered"][0], location="AC1", claim="--bad",
                                         evidence="tool.py:1", impact="command fails", route="use --good")]
            fallback = self.submit(2, batch, external, "--fallback")
            self.assertEqual(fallback["by"], "internal")
            decisions[f"R2.B{batch}"] = "bridge unavailable"
            decisions[f"R2.B{batch}.F1"] = dict(decision="TKR-01", reason="tool.py:1 lists --good")
        self.assertTrue(self.panel("status")["complete"])
        result = self.report(decisions)
        self.assertIn("R2.B2.F1 → TKR-01", (self.repo / result["rel_path"]).read_text(encoding="utf-8"))
        desired = self.root / "body.md"
        desired.write_text("# 测试\nAC1: --good\n", encoding="utf-8")
        def revise(name, code=0):
            return self.cli("revise_ticket.py", self.pack, "--ticket", name, "--finding", "TKR-01",
                            "--body-file", desired, code=code)
        original = second.read_bytes()
        self.assertEqual(revise("01.md")["status"], "verified")
        second.write_text("concurrent edit", encoding="utf-8")
        self.assertIn("changed since review", revise("02.md", code=1))
        self.assertEqual(second.read_text(), "concurrent edit")
        self.assertEqual(revise("01.md")["status"], "already-applied")
        second.write_bytes(original)
        self.assertEqual(revise("02.md")["status"], "verified")
        self.assertEqual(second.read_bytes(), desired.read_bytes())
        self.assertEqual(self.ticket.read_bytes(), desired.read_bytes())

    def test_blocked_scope_and_tampered_pack(self):
        self.prepare()
        self.pack.write_bytes(self.pack.read_bytes() + b" ")
        self.assertIn("changed", self.panel("packet", code=2))
        self.ticket.unlink()
        result = self.cli("ticket_precheck.py", "--prepare", "--tracker", "local",
                          "--issues-dir", ".scratch/test/issues", code=1)
        self.assertNotIn("run", result)


class GithubRevisionTests(unittest.TestCase):
    def test_issue_body_file_pin_and_readback_even_after_lost_response(self):
        state = {"body": "old", "state": "open", "title": "项", "labels": [{"name": "bug"}]}
        calls = []
        def gh(argv, **kwargs):
            calls.append(argv)
            if argv[:3] == ["gh", "issue", "edit"]:
                self.assertEqual(argv[3:7], ["8", "--repo", "owner/repo", "--body-file"])
                state["body"] = Path(argv[-1]).read_bytes().decode("utf-8")
                return subprocess.CompletedProcess(argv, 1, b"", b"lost response")
            value = state if argv[-1].endswith("/issues/8") else []
            return subprocess.CompletedProcess(argv, 0, json.dumps(value), "")
        with patch("subprocess.run", side_effect=gh):
            repo = Path.cwd()
            ticket = ticket_precheck.fetch_github_issue(repo, "owner/repo", 8)
            scope = {"target": "owner/repo"}
            self.assertEqual(revise_ticket.remote_body(repo, scope, ticket, "修正\n"), "verified")
            self.assertEqual(revise_ticket.remote_body(repo, scope, ticket, "修正\n"), "already-applied")
            state["body"] = "another edit"
            with self.assertRaisesRegex(ValueError, "changed since review"):
                revise_ticket.remote_body(repo, scope, ticket, "修正\n")
            self.assertEqual(sum(a[1:3] == ["issue", "edit"] for a in calls), 1)

    def test_unavailable_native_relation_is_unknown(self):
        def gh(argv, cwd):
            if argv[-1].endswith("/blocked_by"):
                return subprocess.CompletedProcess(argv, 1, "", "offline")
            value = {"title": "one"} if argv[-1].endswith("/issues/8") else []
            return subprocess.CompletedProcess(argv, 0, json.dumps(value), "")
        with patch.object(ticket_precheck, "run_readonly", side_effect=gh):
            ticket = ticket_precheck.fetch_github_issue(Path.cwd(), "owner/repo", 8)
        self.assertEqual(ticket["unavailable_relations"], ["blocked_by"])
