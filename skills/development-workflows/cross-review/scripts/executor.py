"""Common executor for reviewer CLIs.

Every adapter hands over a fixed argv and says how the prompt travels (stdin or a temp file in
the working directory) and where the answer comes back (an output file or stdout). The executor
owns exit codes, the per-batch timeout, stopping the process tree it started, and keeping stderr
diagnostics apart from the answer payload.
"""
from __future__ import annotations

import argparse
import os
import signal
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_TIMEOUT = 900
DIAG_TAIL = 16384
DIAG_HEAD = 4096


def positive_timeout(value):
    seconds = int(value)
    if seconds <= 0:
        raise argparse.ArgumentTypeError("must be positive")
    return seconds


class ExecTimeout(Exception):
    """A batch exceeded its hard deadline. Only confirmed cleanup permits a retry."""

    def __init__(self, label, timeout, tree_stopped):
        self.tree_stopped = tree_stopped
        detail = "进程树已停止" if tree_stopped else "已停止主进程，子进程状态未确认"
        super().__init__(f"{label} 单批超过 {timeout} 秒，{detail}。")


@dataclass
class Invocation:
    argv: list
    prompt: str
    prompt_via: str = "stdin"  # "stdin" or "file"
    prompt_file: str | None = None  # name inside the working directory when prompt_via == "file"
    channel: str = "file"  # "file" or "stdout"
    output_file: str | None = None  # name inside the working directory when channel == "file"
    env: dict = field(default_factory=dict)


@dataclass
class Outcome:
    returncode: int
    payload: str | None
    diagnostics: str
    banner: str


def stop_tree(proc):
    """Stop the process tree this run started. Return False when that cannot be confirmed."""
    stopped = True
    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                           check=True, timeout=5, capture_output=True)
        else:
            os.killpg(proc.pid, signal.SIGKILL)
    except (OSError, subprocess.SubprocessError):
        stopped = False
    proc.kill()
    return stopped


def execute(inv, cwd, timeout, label):
    cwd = Path(cwd)
    if inv.prompt_via not in ("stdin", "file") or inv.channel not in ("stdout", "file"):
        raise ValueError("unknown prompt or answer channel")
    data = inv.prompt.encode("utf-8", "backslashreplace")
    if inv.prompt_via == "file":
        (cwd / inv.prompt_file).write_bytes(data)
    if inv.channel == "file":
        (cwd / inv.output_file).unlink(missing_ok=True)
    env = {**os.environ, **inv.env} if inv.env else None
    # Regular files keep an inherited pipe from holding the parent open after a timeout.
    with tempfile.TemporaryFile() as request, tempfile.TemporaryFile() as out, \
            tempfile.TemporaryFile() as log:
        stdin = subprocess.DEVNULL
        if inv.prompt_via == "stdin":
            request.write(data)
            request.seek(0)
            stdin = request
        stdout = out if inv.channel == "stdout" else subprocess.DEVNULL
        with subprocess.Popen(inv.argv, cwd=cwd, stdin=stdin, stdout=stdout, stderr=log, env=env,
                              start_new_session=os.name != "nt") as proc:
            try:
                proc.wait(timeout)
            except subprocess.TimeoutExpired:
                raise ExecTimeout(label, timeout, stop_tree(proc)) from None
        log.seek(0)
        raw = log.read()
        diagnostics = raw[-DIAG_TAIL:].decode("utf-8", "replace")
        banner = raw[:DIAG_HEAD].decode("utf-8", "replace")
        if inv.channel == "stdout":
            out.seek(0)
            payload = out.read().decode("utf-8", "replace")
        else:
            target = cwd / inv.output_file
            payload = target.read_text(encoding="utf-8", errors="replace") if target.is_file() else None
    return Outcome(proc.returncode, payload, diagnostics, banner)
