"""Shared command boundary for the optional Chromium replays."""

from contextlib import contextmanager
import json
import os
from pathlib import Path
import sys
import traceback


class ReplayFailed(Exception):
    def __init__(self, code, message):
        self.code = code if code in (1, 2, 3, 4) else 4
        super().__init__(message)


class UnsupportedReplay(Exception):
    """The runtime does not expose a required browser feature."""


def failure_code(exc):
    if isinstance(exc, ReplayFailed):
        return exc.code
    if isinstance(exc, AssertionError):
        return 1
    message = str(exc).lower()
    if (isinstance(exc, (ImportError, FileNotFoundError)) or "executable doesn't exist" in message
            or ("distribution" in message and "is not found" in message)):
        return 2
    if isinstance(exc, UnsupportedReplay) or ("protocol error" in message and
            ("method not found" in message or "wasn't found" in message)):
        return 3
    return 4


def launch_options(channel=None):
    if "CHROME_PATH" not in os.environ:
        return {"channel": channel} if channel else {}
    path = Path(os.environ["CHROME_PATH"])
    if (not path.is_absolute() or not path.is_file() or not os.access(path, os.X_OK)
            or (os.name == "nt" and path.suffix.lower() != ".exe")):
        raise FileNotFoundError("CHROME_PATH must be an absolute path to a Chromium executable")
    return {"executable_path": str(path)}


def log(*args):
    print(*args, file=sys.stderr, flush=True)


@contextmanager
def browser_replay(demo, *, channel=None):
    """Check prerequisites before optional imports, then finish with a JSON line."""
    code = 0
    try:
        if not __debug__:
            raise UnsupportedReplay("Assertions required. Run without -O.")
        yield launch_options(channel)
    except Exception as exc:
        frames = traceback.extract_tb(exc.__traceback__)
        step = next((frame for frame in reversed(frames)
                     if Path(frame.filename).name.startswith("replay_")), frames[-1])
        detail = str(exc).strip() or step.line or type(exc).__name__
        message = detail.splitlines()[0][:220]
        code = failure_code(exc)
        log(f"{demo} failed at {step.name}:{step.lineno} ({type(exc).__name__})", message)
    print(json.dumps({"ok": code == 0, "demo": demo, "exit": code}), flush=True)
    if code:
        raise SystemExit(code)
