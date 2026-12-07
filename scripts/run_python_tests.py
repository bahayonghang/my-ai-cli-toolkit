#!/usr/bin/env python3
"""Discover and run stdlib unittest suites. Fail on the first non-zero discover.

A tests directory that contains a ``.unittest-parallel`` marker file declares that its test
modules are independent of each other. Its modules run as separate processes in parallel, and the
directory fails once every module has finished if any of them failed.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

_SCRIPTS_DIR = str(Path(__file__).resolve().parent)
if _SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _SCRIPTS_DIR)

from _common import REPO_ROOT, SKIP_PARTS, configure_stdio, skip_dir  # noqa: E402

PARALLEL_MARKER = ".unittest-parallel"


def has_test_module(directory: Path) -> bool:
    return any(path.is_file() for path in directory.glob("test_*.py"))


def test_modules(directory: Path) -> list[Path]:
    return sorted(path for path in directory.glob("test_*.py") if path.is_file())


def discover_command(relative: str, pattern: str = "test_*.py") -> list[str]:
    return [sys.executable, "-m", "unittest", "discover", "-s", relative, "-p", pattern]


def run_serial(root: Path, relative: str) -> int:
    print(f"unittest discover -s {relative}", file=sys.stderr, flush=True)
    completed = subprocess.run(discover_command(relative), cwd=root)
    return completed.returncode if completed.returncode is not None else 1


def summary(code: int, output: str) -> str:
    """One line from unittest's tail, e.g. ``Ran 16 tests, OK (skipped=1)``."""
    lines = [line.strip() for line in output.splitlines() if line.strip()]
    ran = next((line for line in reversed(lines) if line.startswith("Ran ")), None)
    tail = lines[-1] if lines else ""
    text = ", ".join(part.split(" in ")[0] if part is ran else part for part in (ran, tail) if part)
    return text if code == 0 else f"FAILED (exit {code}) {text}".rstrip()


def run_parallel(root: Path, relative: str, modules: list[Path], jobs: int) -> int:
    """Run each module of one directory as its own process; return the first failure in name order."""
    print(f"unittest discover -s {relative} ({len(modules)} modules, {jobs} jobs)", file=sys.stderr, flush=True)

    def run_one(module: Path) -> tuple[int, float, str]:
        started = time.perf_counter()
        completed = subprocess.run(
            discover_command(relative, module.name),
            cwd=root,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            errors="replace",
        )
        code = completed.returncode if completed.returncode is not None else 1
        return code, time.perf_counter() - started, completed.stdout or ""

    codes: dict[str, int] = {}
    # Larger modules first, so the slowest ones do not start last.
    ordered = sorted(modules, key=lambda path: path.stat().st_size, reverse=True)
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {pool.submit(run_one, module): module for module in ordered}
        for future in as_completed(futures):
            module = futures[future]
            code, seconds, output = future.result()
            codes[module.name] = code
            print(f"  {relative}/{module.name}: {summary(code, output)} in {seconds:.1f}s",
                  file=sys.stderr, flush=True)
            if code != 0:
                sys.stderr.write(output if output.endswith("\n") else output + "\n")
                sys.stderr.flush()
    for module in modules:
        if codes[module.name] != 0:
            return codes[module.name]
    return 0


def python_test_dirs(root: Path) -> list[Path]:
    found: list[Path] = []

    def add(directory: Path) -> None:
        if directory in found or not directory.is_dir() or skip_dir(directory):
            return
        relative_parts = directory.relative_to(root).parts
        if any(part in SKIP_PARTS or part.startswith(".") for part in relative_parts):
            return
        if not has_test_module(directory):
            return
        found.append(directory)

    add(root / "platforms" / "claude" / "hooks" / "tests")

    skills = root / "skills"
    skill_dirs: list[Path] = []
    if skills.is_dir() and not skip_dir(skills):
        for dirpath, dirnames, filenames in os.walk(skills, followlinks=False):
            current = Path(dirpath)
            dirnames[:] = [name for name in dirnames if not skip_dir(current / name)]
            if current.name != "tests":
                continue
            if not any(name.startswith("test_") and name.endswith(".py") for name in filenames):
                continue
            relative_parts = current.relative_to(root).parts
            if any(part in SKIP_PARTS or part.startswith(".") for part in relative_parts):
                continue
            skill_dirs.append(current)
    skill_dirs.sort(key=lambda path: path.relative_to(root).as_posix())
    for directory in skill_dirs:
        if directory not in found:
            found.append(directory)

    add(root / "scripts" / "tests")
    return found


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Run unittest discover for hook tests, skill tests, and scripts/tests."
    )
    parser.add_argument(
        "--dynamic-unittest-discover",
        action="store_true",
        help="Compatibility flag kept for external recipe audits; does not alter discovery.",
    )
    parser.add_argument(
        "--jobs",
        type=int,
        default=os.cpu_count() or 1,
        help=f"Parallel module processes for directories marked with {PARALLEL_MARKER} "
        "(default: CPU count; 1 runs every directory serially).",
    )
    args = parser.parse_args(sys.argv[1:] if argv is None else argv)
    jobs = max(1, args.jobs)
    root = REPO_ROOT
    directories = python_test_dirs(root)
    if not directories:
        print("no unittest directories", file=sys.stderr)
        return 1
    for directory in directories:
        relative = directory.relative_to(root).as_posix()
        modules = test_modules(directory)
        if jobs > 1 and len(modules) > 1 and (directory / PARALLEL_MARKER).is_file():
            code = run_parallel(root, relative, modules, min(jobs, len(modules)))
        else:
            code = run_serial(root, relative)
        if code != 0:
            return code
    return 0


if __name__ == "__main__":
    sys.exit(main())
