"""Opt-in #227 replay of committed packages using their own project installers."""

import argparse
from contextlib import contextmanager
from io import BytesIO
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from browser_replay import ReplayFailed, browser_replay, log
import replay_installed_217 as previous


BASELINE = "dff24715eec8a6aaf8f675addaf8c39f07547da8"
PACKAGE = "skills/development-workflows/design-atlas"
ALIAS = Path(".agents/skills/app-ui-interactions-not-slides/design-atlas")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=previous.SKILL.parents[2], timeout=60)


@contextmanager
def installed(root, commit):
    tree = git("rev-parse", f"{commit}:{PACKAGE}").decode().strip()
    source = root / "source"
    project = root / "project"
    project.mkdir(parents=True)
    subprocess.run(["git", "init", "-q"], cwd=project, check=True, timeout=20)
    archive = git("archive", "--format=zip", commit, "--", PACKAGE,
                  "scripts/_common.py", "scripts/install_projects.py")
    with ZipFile(BytesIO(archive)) as package:
        package.extractall(source)
    before = previous.snapshot(source)
    skill = project / ALIAS
    for status in ("created", "reused"):
        output = subprocess.check_output([
            sys.executable, "-X", "utf8", "-B", "scripts/install_projects.py",
            "--skill", "design-atlas", "--project", project,
        ], cwd=source, encoding="utf-8", timeout=30)
        assert output.splitlines() == [f"{status}: {skill} -> {source / PACKAGE}"], status
        assert skill.resolve() == source / PACKAGE
        # Path.rglob skips directory symlinks on POSIX. Count logical entries, not targets.
        entries = [Path(path) for path, _, files in os.walk(project, followlinks=True)
                   if "SKILL.md" in files]
        assert entries == [skill], entries
        for filename in ("SKILL.md", "agents/interface.yaml", "references/routing.md"):
            content = (skill / filename).read_bytes()
            assert content and content == before[Path(PACKAGE) / filename], filename
        assert before == previous.snapshot(source), status
    log(root.name, commit, "skill tree", tree, "created, reused and read", ALIAS.as_posix())
    try:
        yield skill
    finally:
        assert before == previous.snapshot(source), root.name


def linked_scanner(skill):
    """Exercise the same literal path the host gives a model, before resolving links."""
    for case, expected in (("eyebrow-pass", 0), ("slopped", 1), ("does-not-exist", 2)):
        target = skill / "tests/fixtures/slop" / case
        result = subprocess.run(
            ["node", skill / "scripts/slop_check.mjs", target, "--json"],
            capture_output=True, encoding="utf-8", timeout=30,
        )
        assert result.returncode == expected, (case, result.stderr)
        if expected == 2:
            assert result.stderr and not result.stdout, case
        else:
            assert json.loads(result.stdout)["summary"]["files"] > 0, case
    log("Installed scanner link returned JSON for 0/1 and a diagnostic for 2")


def browser_tasks(root, skill):
    project = root / "tasks"
    project.mkdir()
    for script, demo in [
        ("replay_bindery_220.py", "bindery-220"),
        ("replay_workbench_221.py", "workbench-221"),
        ("replay_audit_222.py", "audit-222"),
        ("replay_polish_223.py", "polish-223"),
        ("replay_queue_224.py", "queue-224"),
        ("replay_desktop_225.py", "desktop-commands"),
        ("replay_review_226.py", "review-226"),
    ]:
        result = subprocess.run([
            sys.executable, "-X", "utf8", "-B", skill / "tests" / script,
        ], cwd=project, stdout=subprocess.PIPE, encoding="utf-8", timeout=120)
        if result.returncode:
            raise ReplayFailed(result.returncode, demo)
        summary = json.loads(result.stdout.splitlines()[-1])
        assert summary == {"ok": True, "demo": demo, "exit": 0}, demo
        assert previous.snapshot(project) == {}, demo
        log(demo, "passed")


def run(mode, candidate, options=None):
    commit = git("rev-parse", "--verify", "--end-of-options", candidate + "^{commit}").decode().strip()
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory).resolve()
        with installed(root / "baseline", BASELINE) as baseline, \
                installed(root / "candidate", commit) as skill:
            if mode == "cli":
                # Preserve literal paths in the #217 stdout, stderr and file comparison.
                work = root / "work"
                work.mkdir()
                legacy = previous.legacy(work, baseline)
                work.rename(root / "first")
                work.mkdir()
                previous.compare(legacy, previous.legacy(work, skill))
                linked_scanner(skill)
                previous.systems(work, skill)
                previous.ambiguity(root / "conflict", commit)
            elif mode == "browser":
                previous.browser(root, skill, options)
                browser_tasks(root, skill)
            else:
                previous.boundary(skill)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["cli", "browser", "boundary"])
    parser.add_argument("--candidate", default="HEAD")
    args = parser.parse_args()
    if args.mode == "browser":
        with browser_replay("installed-227") as options:
            run(args.mode, args.candidate, options)
    else:
        if not __debug__:
            raise SystemExit("Assertions required. Run without -O.")
        run(args.mode, args.candidate)


if __name__ == "__main__":
    main()
