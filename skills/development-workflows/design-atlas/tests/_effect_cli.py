"""Run public effects commands outside the skill under isolated Python."""
from pathlib import Path
import subprocess
import sys


CLI = Path(__file__).resolve().parents[1] / "scripts/design_catalog.py"


def effects(cwd, *args):
    return subprocess.check_output(
        [sys.executable, "-I", CLI, "effects", *args], cwd=cwd, encoding="utf-8"
    )
