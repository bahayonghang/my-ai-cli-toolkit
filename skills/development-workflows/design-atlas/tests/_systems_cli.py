"""Exercise the public systems CLI with each ticket's own expectations."""

from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
import json
from pathlib import Path
import sys
import unittest


SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
import design_catalog  # noqa: E402


class SystemsCliCase(unittest.TestCase):
    def cli(self, *args, codes=(0,)):
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = design_catalog.main(["systems", *args])
        self.assertIn(code, codes, (args, err.getvalue()))
        if code:
            self.assertEqual(out.getvalue(), "")
            self.assertTrue(err.getvalue().strip())
            if code == 1:
                self.assertIn("no systems match", err.getvalue())
        else:
            self.assertTrue(out.getvalue().strip())
            self.assertEqual(err.getvalue(), "")
        return out.getvalue()

    def records(self, *args, codes=(0,)):
        text = self.cli(*args, "--format", "json", codes=codes)
        return json.loads(text) if text else []
