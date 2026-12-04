"""The external bridge accepts a caller's schema and only invokes its named backend."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

from support import CLAUDE_BODY, CLAUDE_VERSION, Harness, SKILL


class BatchProtocolTest(Harness):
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
            result = subprocess.run([sys.executable, str(SKILL / "scripts/review_batch.py"),
                                     "--reviewer", f"{backend},model={model},effort={effort}"],
                                    input=json.dumps(packet).encode(), cwd=self.repo,
                                    capture_output=True, env=self.env)
            self.assertEqual(result.returncode, 0, result.stderr)
            row = json.loads(result.stdout)
            self.assertEqual(row["answer"], {"covered": "01.md"})
            self.assertEqual(row["model"]["applied"], model)
            self.assertEqual(row["effort"]["applied"], effort)
            receipt, = self.receipts(backend)
            self.assertEqual(receipt["stdin"], packet["prompt"] + "\n" +
                             json.dumps(packet["evidence"], ensure_ascii=False))
            self.assertIn(model, receipt["argv"])
            self.assertTrue(any(effort in arg for arg in receipt["argv"]))

    def test_installed_ticket_panel_recovers_one_failed_cli_without_rerunning_others(self):
        source = SKILL.parent / "tickets-review"
        if not source.exists():
            self.skipTest("suite integration requires both source packages")
        pkg = self.root / "ticket-install"
        for name in ("scripts", "references"):
            shutil.copytree(source / name, pkg / name, ignore=shutil.ignore_patterns("__pycache__"))
        self.install_codex()
        self.fake("claude", CLAUDE_BODY, CLAUDE_VERSION)
        self.env.update(CLAUDE_CONFIG_DIR=str(self.root / "empty"), HOME=str(self.root),
                        USERPROFILE=str(self.root), FAKE_CLAUDE_MODE="bad")
        folder = self.repo / ".scratch/demo/issues"
        folder.mkdir(parents=True)
        (folder / "01.md").write_text("# Sample\nCheck count.", encoding="utf-8")

        def cli(script, *args, stdin=None, code=0):
            result = subprocess.run([sys.executable, str(pkg / "scripts" / script), *map(str, args)],
                                    env=self.env, cwd=self.repo, input=stdin, capture_output=True)
            self.assertEqual(result.returncode, code, (result.stdout, result.stderr))
            return json.loads(result.stdout)

        run = cli("ticket_precheck.py", "--prepare", "--tracker", "local",
                  "--issues-dir", ".scratch/demo/issues", "--reviewer", "gpt,model=Demo,effort=high",
                  "--reviewer", "claude,model=opus,effort=medium")["run"]
        pack = Path(run["pack"])
        self.addCleanup(shutil.rmtree, pack.parent)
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
