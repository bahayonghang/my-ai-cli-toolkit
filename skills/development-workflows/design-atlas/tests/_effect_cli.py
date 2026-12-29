"""Capture UTF-8 CLI output and run isolated effects commands for tests and replays."""
from pathlib import Path
import subprocess
import sys


CLI = Path(__file__).resolve().parents[1] / "scripts/design_catalog.py"


def capture_text(argv, *, cwd=None, timeout=None):
    result = subprocess.run(
        argv, cwd=cwd, timeout=timeout, capture_output=True,
        text=True, encoding="utf-8", errors="replace",
    )
    result.stdout = result.stdout or ""
    result.stderr = result.stderr or ""
    return result


def effects(cwd, *args):
    result = capture_text([sys.executable, "-I", CLI, "effects", *args], cwd=cwd)
    if result.returncode:
        raise AssertionError(f"effects exited {result.returncode}: {result.stderr or result.stdout}")
    return result.stdout
