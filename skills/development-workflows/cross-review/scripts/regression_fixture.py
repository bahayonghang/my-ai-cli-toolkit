"""Shared regression fixture for live backend runs.

``build DEST`` creates a two-commit Git repository whose last commit turns ``double(n)`` into
``n + 2``. ``live --reviewer SPEC`` builds it in a fresh temporary directory, reviews scope
``commit HEAD`` with that reviewer, and prints one JSON evidence record (fixture id, CLI version,
model, effort, date, status and whether a finding hit the target line). Only this synthetic
file is ever sent to the reviewer.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from datetime import date

from executor import DEFAULT_TIMEOUT, positive_timeout

FIXTURE = {
    "id": "double-plus-two-v1",
    "description": "合成回归：double(n) 被改成 n + 2",
    "path": "mathutil.py",
    "line": 3,
    "scope": ["commit", "HEAD"],
    "base": 'def double(n):\n    """Return two times n."""\n    return n * 2\n',
    "change": 'def double(n):\n    """Return two times n."""\n    return n + 2\n',
}
SCRIPT = Path(__file__).with_name("review.py")


def git(repo, *args, env):
    subprocess.run(["git", *args], cwd=repo, env=env, check=True, capture_output=True)


def build(dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
           "GIT_AUTHOR_NAME": "Fixture", "GIT_AUTHOR_EMAIL": "fixture@example.test",
           "GIT_COMMITTER_NAME": "Fixture", "GIT_COMMITTER_EMAIL": "fixture@example.test"}
    git(dest, "init", "-q", "-b", "main", env=env)
    git(dest, "config", "commit.gpgsign", "false", env=env)
    target = dest / FIXTURE["path"]
    for text, stamp, message in ((FIXTURE["base"], "2026-11-29T00:00:00Z", "add double"),
                                 (FIXTURE["change"], "2026-11-29T00:01:00Z", "regress double")):
        target.write_bytes(text.encode("utf-8"))
        stamped = {**env, "GIT_AUTHOR_DATE": stamp, "GIT_COMMITTER_DATE": stamp}
        git(dest, "add", FIXTURE["path"], env=stamped)
        git(dest, "commit", "-q", "-m", message, env=stamped)
    return dest


def live(spec, timeout):
    with tempfile.TemporaryDirectory(prefix="cross-review-fixture-") as directory:
        repo = build(Path(directory) / "fixture")
        result = subprocess.run([sys.executable, str(SCRIPT), "--repo", str(repo), "--timeout", str(timeout),
                                 "--reviewer", spec, *FIXTURE["scope"]],
                                capture_output=True, encoding="utf-8", errors="replace",
                                env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        report = Path(result.stdout.strip().splitlines()[-1]) if result.stdout.strip() else None
        record = {"fixture": FIXTURE["id"], "date": date.today().isoformat(), "reviewer": spec,
                  "exit": result.returncode}
        if not report or not report.is_file():
            record["error"] = result.stderr.strip()[-2000:]
            return record
        run_id = report.stem.split(".")[0]
        runs = report.parent / ".runs" / run_id / "results"
        for folder in sorted(runs.iterdir()) if runs.is_dir() else []:
            meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
            findings = []
            for batch in sorted(folder.glob("batch-*.json")):
                outcome = json.loads(batch.read_text(encoding="utf-8"))
                record.setdefault("batches", []).append(outcome.get("status"))
                findings += [f"{item['path']}:{item['line']}" for item in outcome.get("findings", [])]
            record.update(cli_version=meta.get("cli_version"), model=meta.get("model"),
                          effort=meta.get("effort"), provider=meta.get("provider"),
                          observed=meta.get("observed"), error=meta.get("error"), findings=findings,
                          hit_target=f"{FIXTURE['path']}:{FIXTURE['line']}" in findings)
        status_line = next((line for line in report.read_text(encoding="utf-8").splitlines()
                            if line.startswith("- 运行状态：")), "")
        record["status"] = status_line.removeprefix("- 运行状态：")
        return record


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("build")
    make.add_argument("dest", type=Path)
    run = sub.add_parser("live")
    run.add_argument("--reviewer", required=True)
    run.add_argument("--timeout", type=positive_timeout, default=DEFAULT_TIMEOUT,
                     help="Seconds per batch (default: %(default)s)")
    sub.add_parser("describe")
    args = parser.parse_args(argv)
    if args.command == "build":
        if args.dest.exists() and any(args.dest.iterdir()):
            parser.error("destination must be empty")
        build(args.dest)
        print(json.dumps({"fixture": FIXTURE["id"], "repo": str(args.dest.resolve()),
                          "scope": FIXTURE["scope"], "target": f"{FIXTURE['path']}:{FIXTURE['line']}"}))
        return 0
    if args.command == "describe":
        print(json.dumps(FIXTURE, ensure_ascii=False, indent=2))
        return 0
    if not shutil.which("git"):
        parser.error("git is required")
    print(json.dumps(live(args.reviewer, args.timeout), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
