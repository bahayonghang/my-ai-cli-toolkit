"""Opt-in replay command contracts. No installed browser or network required."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


TESTS = Path(__file__).resolve().parent
COMMANDS = [
    ("replay_inline_size.py",),
    ("fixtures/replay_mixed_script.py",),
    ("fixtures/replay_dense_hierarchy.py",),
    ("replay_font_loading.py",),
    ("replay_installed_217.py", "browser"),
]


class ReplayTests(unittest.TestCase):
    def check_command(self, args, expected, diagnostic, **env):
        clean = os.environ.copy()
        for key in ("PYTHONOPTIMIZE", "CHROME_PATH", "PYTHONPATH"):
            clean.pop(key, None)
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", "-S", *args],
            cwd=TESTS, env={**clean, **env},
            capture_output=True, encoding="utf-8", timeout=10,
        )
        self.assertEqual(result.returncode, expected, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn(diagnostic, result.stderr)
        summary = json.loads(result.stdout.splitlines()[-1])
        self.assertEqual(summary["exit"], expected)
        self.assertIs(summary["ok"], expected == 0)

    def test_explicit_browser_path_cannot_fall_back_to_discovery(self):
        for command in COMMANDS:
            with self.subTest(command=command):
                self.check_command(command, 2, "CHROME_PATH", CHROME_PATH=str(TESTS / "missing"))

    def test_unavailable_browser_assertion_and_runtime_failures_stay_distinct(self):
        command = ("fixtures/replay_mixed_script.py",)
        self.check_command(command, 2, "playwright")
        with tempfile.TemporaryDirectory() as root:
            module = Path(root) / "playwright"
            module.mkdir()
            for error, message, code in [
                ("AssertionError", "wrong width", 1),
                ("RuntimeError", "Executable doesn't exist", 2),
                ("RuntimeError", "Chromium distribution 'chrome' is not found", 2),
                ("RuntimeError", "Protocol error (DOM.enable): method not found", 3),
                ("TimeoutError", "browser timed out", 4),
            ]:
                with self.subTest(error=error, message=message):
                    (module / "sync_api.py").write_text(
                        f"expect = None\ndef sync_playwright(): raise {error}({message!r})",
                        encoding="utf-8",
                    )
                    self.check_command(command, code, error, PYTHONPATH=root)

    def test_assertions_cannot_be_silently_disabled(self):
        for command in COMMANDS:
            with self.subTest(command=command):
                self.check_command(["-O", *command], 3, "without -O")
