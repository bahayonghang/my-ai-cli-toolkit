"""Exercise installed ticket skill entry points against temporary tickets and a simulated tracker."""
from __future__ import annotations

import argparse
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
import ticket_panel
import ticket_precheck


SIMULATED_BRIDGE = r"""
import argparse
import json
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--reviewer", required=True)
parser.add_argument("--timeout", type=int, required=True)
args = parser.parse_args()
packet = json.load(sys.stdin)
with Path(__file__).with_name("dispatches").open("a", encoding="utf-8") as log:
    print(json.dumps([args.reviewer, args.timeout, packet]), file=log)
if args.timeout < 15:
    print("local diagnostics", file=sys.stderr)
    print(json.dumps({"error_type": "timeout", "reason": "private-diagnostic", "tree_stopped": True}),
          file=sys.stderr)
    sys.exit(2)
answer = {key: packet["evidence"][key] for key in ("assignment", "covered")}
answer.update(findings=[], limits=[])
print(json.dumps({"protocol": 1, "backend": "codex", "answer": answer, "model": {"applied": "demo"},
                  "effort": {"applied": "high"}, "observed": {"model": "demo", "effort": "high"}}))
"""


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

    def report(self, decisions, verdict="Ready", code=0):
        draft = self.root / "report.md"
        precheck = json.loads(self.pack.read_bytes())["precheck"]
        header = "\n".join(f"{k}: {precheck[k]}" for k in
                           ("tracker", "target", "scope_mode", "scope_slug", "ticket_count"))
        body = VALID_EN_REPORT.split("\n---\n", 1)[1].replace(
            "## Findings\n\nNone", "## Findings\n\n### TKR-01 · typo\n\n01.md AC1: tool.py:1 uses --good.")
        draft.write_text(f"---\nskill: tickets-review\n{header}\nverdict: {verdict}\n---\n{body}", encoding="utf-8")
        path = self.root / "decisions.json"
        path.write_text(json.dumps(decisions), encoding="utf-8")
        return self.cli("write_ticket_review_report.py", "--scope-slug", "local-test", "--pack",
                        self.pack, "--decisions", path, "--input", draft, code=code)

    def test_explicit_timeout_retry_preserves_evidence_identity_and_safe_report_history(self):
        spec = "gpt:reader,model=demo,effort=high"
        run = self.prepare("--reviewer", spec, "--timeout", "12")
        self.assertEqual((run["timeout_seconds"], run["outer_timeout_seconds"]), (12, 132))
        bridge = self.pkg / "scripts" / "review_batch.py"
        bridge.write_text(SIMULATED_BRIDGE, encoding="utf-8")
        args = ("--cross-review", self.pkg)
        self.assertIn("recorded", self.panel("run", *args, "--retry", code=2))
        first = self.panel("run", *args, code=2)
        self.assertEqual(first["error_type"], "timeout")
        self.assertIs(first["tree_stopped"], True)
        self.assertIn("--retry", self.panel("run", *args, "--timeout", 20, code=2))
        for extra in ((), ("--timeout", 12), ("--timeout", 11)):
            self.assertIn("larger", self.panel("run", *args, "--retry", *extra, code=2))
        self.assertIn("cannot replace", self.panel("fail", "--reason", "new reason", code=2))
        self.ticket.write_text("edited after preparation", encoding="utf-8")
        second = self.panel("run", *args, "--retry", "--timeout", 20)
        self.assertEqual(self.panel("run", *args), second)
        calls = [json.loads(line) for line in bridge.with_name("dispatches").read_text().splitlines()]
        self.assertEqual([call[:2] for call in calls], [[spec, 12], [spec, 20]])
        self.assertEqual(calls[0][2], calls[1][2])
        attempts = self.panel("status")["rows"][0]["attempts"]
        self.assertEqual(attempts, second["attempts"])
        self.assertEqual([a["status"] for a in attempts], ["failed", "reviewed"])
        self.assertEqual([a["timeout_seconds"] for a in attempts], [12, 20])
        for attempt in attempts:
            self.assertEqual(attempt["by"], "codex:reader")
            self.assertGreaterEqual(attempt["elapsed_seconds"], 0)
            self.assertNotIn("reason", attempt)
        report = (self.repo / self.report({})["rel_path"]).read_text(encoding="utf-8")
        self.assertLess(report.index("R1.B1.A1"), report.index("R1.B1.A2"))
        for detail in ("error_type=timeout", "timeout_seconds=12", "timeout_seconds=20", "elapsed_seconds=",
                       "tree_stopped=true", "model (applied / observed): demo / demo"):
            self.assertIn(detail, report)
        self.assertNotIn("private-diagnostic", report)

    def test_timeout_options_require_positive_seconds_and_correct_action(self):
        run = self.prepare("--reviewer", "codex")
        self.assertEqual((run["timeout_seconds"], run["outer_timeout_seconds"]), (900, 1020))
        self.assertIn("positive", self.cli("ticket_precheck.py", "--prepare", "--timeout", 0, code=2))
        self.assertIn("positive", self.panel("run", "--timeout", -1, code=2))
        self.assertIn("require --prepare", self.cli("ticket_precheck.py", "--no-fallback", code=2))
        self.assertIn("require run", self.panel("fail", "--retry", "--reason", "offline", code=2))
        self.assertEqual(self.panel("run", code=2)["attempts"][0]["timeout_seconds"], 900)

    def test_no_fallback_preserves_incomplete_coverage_and_private_diagnostics(self):
        run = self.prepare("--reviewer", "native:reader", "--no-fallback", "--revise")
        self.assertTrue(run["no_fallback"])
        self.panel("fail", "--reason", "private-diagnostic", code=2)
        answer = self.answer()
        self.assertIn("--no-fallback", self.submit(1, 1, answer, "--fallback", code=2))
        self.assertIn("cannot replace", self.submit(1, 1, answer, code=2))
        self.assertFalse(self.panel("status", code=2)["complete"])
        decisions = {"R1.B1": "native unavailable"}
        self.assertIn("Incomplete", self.report(decisions, code=1))
        self.assertIn("sanitized", self.report({}, verdict="Incomplete", code=1))
        result = self.report(decisions, verdict="Incomplete")
        report = (self.repo / result["rel_path"]).read_text(encoding="utf-8")
        self.assertIn("native unavailable", report)
        self.assertNotIn("private-diagnostic", report)
        self.assertIn("complete reviewed coverage", self.cli(
            "revise_ticket.py", self.pack, "--ticket", "01.md", "--finding", "TKR-01",
            "--body-file", self.ticket, code=1))

    def test_invalid_fallback_keeps_original_failure_and_success_is_terminal(self):
        self.prepare("--reviewer", "codex")
        self.panel("fail", "--reason", "private-diagnostic", code=2)
        wrong = self.submit(1, 1, {}, "--fallback", code=2)
        self.assertEqual(wrong["reason"], "private-diagnostic")
        self.assertIn("schema", wrong["fallback_error"])
        answer = self.answer()
        final = self.submit(1, 1, answer, "--fallback")
        self.assertEqual(final["reason"], "private-diagnostic")
        self.assertEqual(self.panel("run"), final)
        self.assertEqual(self.submit(1, 1, {}, "--fallback"), final)
        self.assertEqual([(a["by"], a["status"]) for a in final["attempts"]],
                         [("codex", "failed"), ("internal", "failed"), ("internal", "fallback")])
        report = (self.repo / self.report({"R1.B1": "CLI unavailable"})["rel_path"]).read_text(encoding="utf-8")
        self.assertNotIn("private-diagnostic", report)
        self.assertIn("R1.B1.A3 · internal · fallback", report)

    def test_only_known_network_failure_may_retry_without_a_larger_budget(self):
        failures = [
            (2, "timeout; network failure; tree stopped", "reviewer_failed"),
            (2, {"error_type": "timeout", "tree_stopped": False}, "timeout"),
            (2, {"error_type": "timeout", "tree_stopped": "true"}, "reviewer_failed"),
            (2, {"error_type": "timeout"}, "reviewer_failed"),
            (2, {"error_type": "network", "tree_stopped": False}, "reviewer_failed"),
            (1, {"error_type": "network"}, "reviewer_failed"),
            (2, {"error_type": "auth"}, "auth"),
            (2, {"error_type": "quota"}, "quota"),
            (2, {"error_type": "configuration"}, "configuration"),
            (2, {"error_type": "network"}, "network"),
        ]
        malformed = [b"{", b"[]", b'{"protocol":true,"backend":"codex"}',
                     b'{"protocol":1,"backend":"codex","observed":[]}', b'{"protocol":1,"backend":"codex"}']
        cases = failures + [(0, raw, "invalid_result") for raw in malformed]
        reviewers = [flag for i in range(len(cases)) for flag in ("--reviewer", f"codex:r{i}")]
        self.prepare(*reviewers)
        (self.pkg / "scripts" / "review_batch.py").write_text(SIMULATED_BRIDGE, encoding="utf-8")
        for slot, (code, detail, expected) in enumerate(cases, 1):
            with self.subTest(detail=detail):
                args = argparse.Namespace(action="run", pack=self.pack, slot=slot, batch=1, retry=False,
                                          fallback=False, timeout=60, cross_review=self.pkg)
                if isinstance(detail, dict):
                    detail = json.dumps({**detail, "reason": "timeout or transient network problem"})
                proc = subprocess.CompletedProcess([], code, b"" if code else detail,
                                                   detail.encode() if code else b"")
                with patch.object(ticket_panel.subprocess, "run", return_value=proc) as dispatch:
                    first = ticket_panel.perform(args)
                    self.assertEqual(first["error_type"], expected)
                    args.retry = True
                    if expected == "network":
                        args.timeout = None
                        ticket_panel.perform(args)
                        args.timeout = 90
                        retried = ticket_panel.perform(args)
                        self.assertEqual([a["timeout_seconds"] for a in retried["attempts"]], [60, 60, 90])
                        commands = [call.args[0] for call in dispatch.call_args_list]
                        self.assertEqual([cmd[cmd.index("--timeout") + 1] for cmd in commands], ["60", "60", "90"])
                    else:
                        args.timeout = 1800
                        with self.assertRaisesRegex(ValueError, "retry"):
                            ticket_panel.perform(args)
                        dispatch.assert_called_once()

    def test_dispatch_excludes_concurrent_writers_and_cleanup(self):
        self.prepare("--reviewer", "codex")
        (self.pkg / "scripts" / "review_batch.py").write_text(SIMULATED_BRIDGE, encoding="utf-8")
        args = argparse.Namespace(action="run", pack=self.pack, slot=1, batch=1, retry=False,
                                  fallback=False, timeout=None, cross_review=self.pkg)

        def while_running(*argv, **kwargs):
            for action in ("run", "fail", "submit", "cleanup"):
                other = argparse.Namespace(**vars(args))
                other.action = action
                other.reason = "competing failure"
                with self.assertRaisesRegex(ValueError, "locked"):
                    ticket_panel.perform(other)
            return subprocess.CompletedProcess(argv, 2, b"", b"legacy failure")

        with patch.object(ticket_panel.subprocess, "run", side_effect=while_running) as dispatch:
            failed = ticket_panel.perform(args)
            dispatch.assert_called_once()
        self.assertEqual(failed["reason"], "legacy failure")
        self.assertEqual(len(failed["attempts"]), 1)
        self.assertEqual(self.submit(1, 1, self.answer(), "--fallback")["status"], "fallback")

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
