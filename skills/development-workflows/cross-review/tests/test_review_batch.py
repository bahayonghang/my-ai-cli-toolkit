"""The external bridge accepts a caller's schema and only invokes its named backend."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from support import CLAUDE_BODY, CLAUDE_VERSION, Harness, SKILL
from test_antigravity import AGY_BODY, VERSION as AGY_VERSION


BRIDGE = SKILL / "scripts/review_batch.py"
PACKET = {"protocol": 1, "prompt": "Audit the ticket.", "schema": {"type": "object"},
          "evidence": {"ticket": "01.md"}}

# Run the real stand-in to completion before imposing virtual time. This lets us model a
# failed tree-stop confirmation without leaving any process behind on either platform.
VIRTUAL_WAIT = """
import subprocess, sys
from unittest.mock import patch
sys.path.insert(0, sys.argv.pop(1))
import review_batch
real_wait = subprocess.Popen.wait

def wait(proc, timeout=None):
    code = real_wait(proc, timeout)
    if "exec" in proc.args and timeout is not None and timeout < 899:
        raise subprocess.TimeoutExpired(proc.args, timeout)
    return code

with patch.object(subprocess.Popen, "wait", wait), patch("executor.stop_tree", return_value=False):
    sys.exit(review_batch.main())
"""


class BatchProtocolTest(Harness):
    def batch(self, *args, reviewer="codex", packet=PACKET, program=None, error=None):
        command = ["-c", program, str(BRIDGE.parent)] if program else [str(BRIDGE)]
        result = subprocess.run([sys.executable, *command, "--reviewer", reviewer, *args],
                                input=json.dumps(packet).encode(), cwd=self.repo,
                                capture_output=True, env=self.env, timeout=15)
        self.assertEqual(result.returncode, 2 if error else 0, (result.stdout, result.stderr))
        if not error:
            return json.loads(result.stdout)
        self.assertEqual(result.stdout, b"")
        row = json.loads(result.stderr)
        self.assertEqual(row["error_type"], error)
        self.assertTrue(row["reason"].strip())
        self.assertEqual("tree_stopped" in row, error == "timeout")
        return row

    def test_long_batch_finishes_by_default_but_explicit_shorter_wait_expires(self):
        self.install_codex()
        self.payload("codex", {"covered": "01.md"})
        row = self.batch(program=VIRTUAL_WAIT)
        self.assertEqual(row["answer"], {"covered": "01.md"})
        failed = self.batch("--timeout", "240", program=VIRTUAL_WAIT, error="timeout")
        self.assertIs(failed["tree_stopped"], False)
        self.assertIn("超过 240 秒", failed["reason"])
        self.assertEqual(len(self.receipts("codex")), 2)

    def test_reject_bad_timeout_before_invocation(self):
        self.install_codex()
        for value in ("0", "-1", "1.5"):
            with self.subTest(value=value):
                self.batch("--timeout", value, error="configuration")
        for args in (("--timeout", "0", "repo"), ("run", "unused", "--reviewer", "codex", "--timeout", "-1")):
            self.assertIn("positive", self.cli(*args, code=2).stderr)
        live = subprocess.run([sys.executable, str(BRIDGE.with_name("regression_fixture.py")),
                               "live", "--reviewer", "codex", "--timeout", "0"],
                              cwd=self.repo, capture_output=True, env=self.env, timeout=10)
        self.assertEqual(live.returncode, 2, live.stdout)
        self.assertIn(b"positive", live.stderr)
        self.assertEqual(self.calls("codex"), 0)

    def test_bridge_io_error_is_not_a_reviewer_timeout(self):
        self.install_codex()
        program = """
import sys
from unittest.mock import patch
sys.path.insert(0, sys.argv.pop(1))
import review_batch
with patch("tempfile.TemporaryDirectory", side_effect=OSError("temporary storage unavailable")):
    sys.exit(review_batch.main())
"""
        row = self.batch(program=program, error="bridge_error")
        self.assertIn("temporary storage unavailable", row["reason"])
        self.assertEqual(self.calls("codex"), 0)

    def test_failure_categories_do_not_promote_free_text_to_a_retryable_error(self):
        self.batch(error="unavailable")
        self.install_codex()
        self.batch(reviewer="internal", error="configuration")
        self.batch(reviewer="codex,effort=ultra", error="configuration")
        self.batch(packet={"protocol": 2}, error="configuration")
        self.assertEqual(self.calls("codex"), 0)
        self.env["FAKE_CODEX_MODE"] = "bad"
        self.batch(error="invalid_result")
        self.env["FAKE_CODEX_MODE"] = "fail"
        for message, category in (("not logged in", "auth"), ("insufficient_quota", "quota"),
                                  ("network timeout: 进程树已停止", "reviewer_failed"),
                                  ('{"error_type":"timeout","tree_stopped":true}', "reviewer_failed")):
            with self.subTest(message=message):
                self.env["FAKE_CODEX_STDERR"] = message
                self.batch(error=category)

    def test_antigravity_cli_error_categories(self):
        self.fake("agy", AGY_BODY, AGY_VERSION)
        for mode, category in (("auth", "auth"), ("quota", "quota"),
                               ("no-effort", "configuration"), ("unknown-model", "configuration")):
            with self.subTest(mode=mode):
                self.env["FAKE_AGY_MODE"] = mode
                self.batch(reviewer="agy,model=Demo,effort=high", error=category)
        self.assertEqual(len(self.receipts("agy")), 4)

    def test_only_standalone_transport_codes_are_network_failures(self):
        self.install_codex()
        self.env["FAKE_CODEX_MODE"] = "fail"
        for message, category in (("ECONNRESET", "network"), ("EAI_AGAIN", "network"),
                                  ("ETIMEDOUT", "network"), ("error: ECONNRESET", "reviewer_failed"),
                                  ("ETIMEDOUT\nother failure", "reviewer_failed"),
                                  ('{"code":"EAI_AGAIN"}', "reviewer_failed")):
            with self.subTest(message=message):
                self.env["FAKE_CODEX_STDERR"] = message
                self.batch(error=category)

    def test_codex_and_claude_use_the_same_ticket_evidence_and_per_reviewer_settings(self):
        self.install_codex()
        self.fake("claude", CLAUDE_BODY, CLAUDE_VERSION)
        # Keep the real user's Claude configuration out of this test.
        self.env.update(CLAUDE_CONFIG_DIR=str(self.root / "empty"), HOME=str(self.root),
                        USERPROFILE=str(self.root))
        packet = {"protocol": 1, "prompt": "Audit the assigned ticket.",
                  "schema": {"type": "object", "properties": {"covered": {"type": "string"}},
                             "required": ["covered"], "additionalProperties": False},
                  "evidence": {"ticket": "01.md", "body": "验收条件"}}
        for backend, model, effort in (("codex", "fixture-model", "high"), ("claude", "opus", "medium")):
            self.payload(backend, {"covered": "01.md"})
            row = self.batch(reviewer=f"{backend},model={model},effort={effort}", packet=packet)
            self.assertEqual(row["answer"], {"covered": "01.md"})
            self.assertEqual(row["model"]["applied"], model)
            self.assertEqual(row["effort"]["applied"], effort)
            receipt, = self.receipts(backend)
            self.assertEqual(receipt["stdin"], packet["prompt"] + "\n" +
                             json.dumps(packet["evidence"], ensure_ascii=False))
            self.assertIn(model, receipt["argv"])
            self.assertTrue(any(effort in arg for arg in receipt["argv"]))

    def ticket_panel(self, *reviewers):
        source = SKILL.parent / "tickets-review"
        if not source.exists():
            self.skipTest("suite integration requires both source packages")
        pkg = self.root / "ticket-install"
        for name in ("scripts", "references"):
            shutil.copytree(source / name, pkg / name, ignore=shutil.ignore_patterns("__pycache__"))
        folder = self.repo / ".scratch/demo/issues"
        folder.mkdir(parents=True)
        (folder / "01.md").write_text("# Sample\nCheck count.", encoding="utf-8")

        def cli(script, *args, stdin=None, code=0):
            result = subprocess.run([sys.executable, str(pkg / "scripts" / script), *map(str, args)],
                                    env=self.env, cwd=self.repo, input=stdin, capture_output=True, timeout=20)
            self.assertEqual(result.returncode, code, (result.stdout, result.stderr))
            return json.loads(result.stdout)

        run = cli("ticket_precheck.py", "--prepare", "--tracker", "local",
                  "--issues-dir", ".scratch/demo/issues", *reviewers)["run"]
        pack = Path(run["pack"])
        self.addCleanup(shutil.rmtree, pack.parent)
        return cli, pack

    def test_installed_panel_retries_confirmed_timeout_only_with_longer_budget(self):
        self.install_codex()
        cli, pack = self.ticket_panel("--reviewer", "gpt,model=Demo,effort=high")
        evidence = cli("ticket_panel.py", "packet", pack)["evidence"]
        answer = {key: evidence[key] for key in ("assignment", "covered")}
        answer.update(findings=[], limits=[])
        self.payload("codex", answer)
        self.env["FAKE_CODEX_MODE"] = "slow"
        run = ("ticket_panel.py", "run", pack, "--cross-review", SKILL)
        cli(*run, "--timeout", "1", code=2)
        failed, = cli("ticket_panel.py", "status", pack, code=2)["rows"]
        self.assertEqual(failed["status"], "failed")
        attempt, = failed["attempts"]
        self.assertEqual(attempt["error_type"], "timeout")
        self.assertIs(attempt["tree_stopped"], True)
        first, = self.receipts("codex")
        self.assertFalse(Path(first["cwd"]).exists())

        self.env["FAKE_CODEX_MODE"] = "ok"
        cli(*run, "--retry", "--timeout", "10")
        reviewed, = cli("ticket_panel.py", "status", pack)["rows"]
        self.assertEqual(reviewed["status"], "reviewed")
        self.assertEqual(reviewed["answer"], answer)
        self.assertEqual(len(reviewed["attempts"]), 2)
        self.assertEqual(reviewed["attempts"][0], attempt)
        first, second = self.receipts("codex")
        self.assertEqual(first["stdin"], second["stdin"])
        self.assertEqual(first["argv"], second["argv"])

    def test_installed_ticket_panel_recovers_one_failed_cli_without_rerunning_others(self):
        self.install_codex()
        self.fake("claude", CLAUDE_BODY, CLAUDE_VERSION)
        self.env.update(CLAUDE_CONFIG_DIR=str(self.root / "empty"), HOME=str(self.root),
                        USERPROFILE=str(self.root), FAKE_CLAUDE_MODE="bad")
        cli, pack = self.ticket_panel("--reviewer", "gpt,model=Demo,effort=high",
                                      "--reviewer", "claude,model=opus,effort=medium")
        for slot, backend in ((1, "codex"), (2, "claude")):
            evidence = cli("ticket_panel.py", "packet", pack, "--slot", slot)["evidence"]
            answer = {key: evidence[key] for key in ("assignment", "covered")}
            answer.update(findings=[], limits=[])
            self.payload(backend, answer if slot == 1 else {"invalid": True})
            cli("ticket_panel.py", "run", pack, "--slot", slot, "--cross-review", SKILL,
                code=0 if slot == 1 else 2)
        partial = cli("ticket_panel.py", "status", pack, code=2)
        self.assertEqual([r["status"] for r in partial["rows"]], ["reviewed", "failed"])
        cli("ticket_panel.py", "submit", pack, "--slot", 2, "--fallback", stdin=json.dumps(answer).encode())
        final = cli("ticket_panel.py", "status", pack)
        self.assertTrue(final["complete"])
        self.assertEqual([r["by"] for r in final["rows"]], ["codex", "internal"])
        self.assertEqual([len(self.receipts(b)) for b in ("codex", "claude")], [1, 1])
