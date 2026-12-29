"""Check the installed replay at the CLI boundary without optional browser packages."""

import json
import os
from pathlib import Path
import subprocess
import sys
import unittest


COMMAND = Path(__file__).with_name("replay_installed_227.py")


class InstalledReplay(unittest.TestCase):
    def test_missing_browser_is_unverified_before_any_git_or_installer_work(self):
        result = subprocess.run(
            [sys.executable, "-X", "utf8", "-B", "-S", COMMAND, "browser", "--candidate", "absent"],
            env={**os.environ, "CHROME_PATH": str(COMMAND.with_name("missing"))},
            capture_output=True, encoding="utf-8", timeout=10,
        )
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("CHROME_PATH", result.stderr)
        self.assertEqual(json.loads(result.stdout), {"demo": "installed-227", "ok": False, "exit": 2})
