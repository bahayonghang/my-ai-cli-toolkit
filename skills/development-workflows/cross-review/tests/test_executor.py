"""Executor-level checks for the stdout answer channel (#78).

Codex answers through a file, so no backend exercises the stdout channel yet; this is the one
place the executor is tested directly. Later stdout backends are accepted at the CLI seam.
"""
import os
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from executor import ExecTimeout, Invocation, execute  # noqa: E402

CHILD = r"""
import sys
from pathlib import Path
prompt = sys.stdin.read() or Path("prompt.txt").read_text(encoding="utf-8")
sys.stderr.write("diagnostic-noise\n" * 50)
sys.stdout.write("PAYLOAD[" + prompt + "]")
"""


class ExecutorTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.cwd = Path(self.temp.name)

    def test_stdout_channel_returns_payload_without_diagnostics(self):
        outcome = execute(Invocation([sys.executable, "-c", CHILD], "证据 é", channel="stdout"),
                          self.cwd, 30, "Fixture")
        self.assertEqual(outcome.returncode, 0)
        self.assertEqual(outcome.payload, "PAYLOAD[证据 é]")
        self.assertNotIn("diagnostic-noise", outcome.payload)
        self.assertIn("diagnostic-noise", outcome.diagnostics)

    def test_prompt_file_keeps_text_out_of_argv_and_stdin(self):
        inv = Invocation([sys.executable, "-c", CHILD], "file prompt", prompt_via="file",
                         prompt_file="prompt.txt", channel="stdout")
        outcome = execute(inv, self.cwd, 30, "Fixture")
        self.assertEqual(outcome.payload, "PAYLOAD[file prompt]")
        self.assertNotIn("file prompt", " ".join(inv.argv))

    def test_file_channel_reports_missing_answer_as_none(self):
        inv = Invocation([sys.executable, "-c", "import sys; sys.exit(3)"], "", output_file="answer.json")
        outcome = execute(inv, self.cwd, 30, "Fixture")
        self.assertEqual(outcome.returncode, 3)
        self.assertIsNone(outcome.payload)

    def test_timeout_stops_the_process_tree(self):
        code = "import subprocess, sys, time; subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(60)']); time.sleep(60)"
        with self.assertRaises(ExecTimeout) as caught:
            execute(Invocation([sys.executable, "-c", code], "", channel="stdout"), self.cwd, 2, "Fixture")
        self.assertIn("超过 2 秒", str(caught.exception))
        if os.name == "nt":
            self.assertIn("进程树已停止", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
