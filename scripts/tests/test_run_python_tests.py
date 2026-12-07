#!/usr/bin/env python3
"""Unit tests for scripts/run_python_tests.py."""

from __future__ import annotations

import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_python_tests  # noqa: E402


def write_test_file(directory: Path, filename: str = "test_sample.py") -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / filename).write_text(
        "import unittest\n\nclass Sample(unittest.TestCase):\n    def test_ok(self):\n        self.assertTrue(True)\n",
        encoding="utf-8",
    )


class RunPythonTestsDiscoveryTests(unittest.TestCase):
    def test_discovers_hooks_sorted_skills_and_scripts_tests(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            hooks_tests = root / "platforms" / "claude" / "hooks" / "tests"
            skill_b = root / "skills" / "cat-b" / "skill-b" / "tests"
            skill_a = root / "skills" / "cat-a" / "skill-a" / "tests"
            scripts_tests = root / "scripts" / "tests"
            for directory in (hooks_tests, skill_b, skill_a, scripts_tests):
                write_test_file(directory)

            # Should be ignored: no test_*.py, hidden dir, and SKIP_PARTS
            empty_tests = root / "skills" / "cat-a" / "empty" / "tests"
            empty_tests.mkdir(parents=True)
            (empty_tests / "helper.py").write_text("x = 1\n", encoding="utf-8")
            write_test_file(root / "skills" / ".hidden" / "demo" / "tests")
            write_test_file(root / "skills" / "cat-a" / "scaffolds" / "demo" / "tests")
            write_test_file(root / "skills" / "cat-a" / "node_modules" / "demo" / "tests")

            found = [
                path.relative_to(root).as_posix()
                for path in run_python_tests.python_test_dirs(root)
            ]

        self.assertEqual(
            found,
            [
                "platforms/claude/hooks/tests",
                "skills/cat-a/skill-a/tests",
                "skills/cat-b/skill-b/tests",
                "scripts/tests",
            ],
        )

    def test_help_and_dynamic_flag_accepted(self) -> None:
        script = SCRIPTS_DIR / "run_python_tests.py"
        completed = subprocess.run(
            [sys.executable, str(script), "--help"],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("--dynamic-unittest-discover", completed.stdout)

    def test_main_returns_nonzero_when_no_test_dirs_found(self) -> None:
        with TemporaryDirectory() as tmp:
            empty_root = Path(tmp)
            err = io.StringIO()
            with (
                patch.object(run_python_tests, "REPO_ROOT", empty_root),
                redirect_stdout(io.StringIO()),
                redirect_stderr(err),
            ):
                code = run_python_tests.main([])
        self.assertEqual(code, 1)
        self.assertIn("no unittest directories", err.getvalue())

    def test_main_fails_fast_on_first_nonzero_suite(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            write_test_file(root / "platforms" / "claude" / "hooks" / "tests")
            write_test_file(root / "scripts" / "tests")

            err = io.StringIO()
            with (
                patch.object(run_python_tests, "REPO_ROOT", root),
                patch.object(
                    run_python_tests.subprocess,
                    "run",
                    return_value=subprocess.CompletedProcess([], 2),
                ) as mock_run,
                redirect_stdout(io.StringIO()),
                redirect_stderr(err),
            ):
                code = run_python_tests.main(["--dynamic-unittest-discover"])
        self.assertEqual(code, 2)
        self.assertEqual(mock_run.call_count, 1)
        self.assertIn("unittest discover -s platforms/claude/hooks/tests", err.getvalue())


def write_failing_test_file(directory: Path, filename: str) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    (directory / filename).write_text(
        "import unittest\n\nclass Sample(unittest.TestCase):\n    def test_bad(self):\n        self.fail('boom-marker')\n",
        encoding="utf-8",
    )


class RunPythonTestsParallelTests(unittest.TestCase):
    def run_main(self, root: Path, *argv: str) -> tuple[int, str]:
        err = io.StringIO()
        with (
            patch.object(run_python_tests, "REPO_ROOT", root),
            redirect_stdout(io.StringIO()),
            redirect_stderr(err),
        ):
            code = run_python_tests.main(list(argv))
        return code, err.getvalue()

    def test_marked_directory_runs_each_module_as_its_own_process(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            tests = root / "skills" / "cat-a" / "skill-a" / "tests"
            write_test_file(tests, "test_one.py")
            write_test_file(tests, "test_two.py")
            (tests / run_python_tests.PARALLEL_MARKER).write_text("parallel\n", encoding="utf-8")
            code, err = self.run_main(root, "--jobs", "2")
        self.assertEqual(code, 0, err)
        self.assertIn("unittest discover -s skills/cat-a/skill-a/tests (2 modules, 2 jobs)", err)
        self.assertIn("skills/cat-a/skill-a/tests/test_one.py: Ran 1 test, OK", err)
        self.assertIn("skills/cat-a/skill-a/tests/test_two.py: Ran 1 test, OK", err)

    def test_failing_module_fails_the_run_after_every_module_finished(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            tests = root / "skills" / "cat-a" / "skill-a" / "tests"
            write_failing_test_file(tests, "test_bad.py")
            write_test_file(tests, "test_good.py")
            (tests / run_python_tests.PARALLEL_MARKER).write_text("parallel\n", encoding="utf-8")
            write_test_file(root / "scripts" / "tests")
            code, err = self.run_main(root, "--jobs", "4")
        self.assertNotEqual(code, 0)
        self.assertIn("test_bad.py: FAILED", err)
        self.assertIn("boom-marker", err)
        self.assertIn("test_good.py: Ran 1 test, OK", err)
        self.assertNotIn("unittest discover -s scripts/tests", err)

    def test_unmarked_directory_and_jobs_one_stay_serial(self) -> None:
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            plain = root / "skills" / "cat-a" / "plain" / "tests"
            marked = root / "skills" / "cat-b" / "marked" / "tests"
            for directory in (plain, marked):
                write_test_file(directory, "test_one.py")
                write_test_file(directory, "test_two.py")
            (marked / run_python_tests.PARALLEL_MARKER).write_text("parallel\n", encoding="utf-8")
            with patch.object(
                run_python_tests.subprocess, "run", return_value=subprocess.CompletedProcess([], 0)
            ) as mock_run:
                code, err = self.run_main(root, "--jobs", "1")
        self.assertEqual(code, 0, err)
        self.assertEqual(mock_run.call_count, 2)
        for call in mock_run.call_args_list:
            self.assertEqual(call.args[0][-1], "test_*.py")


if __name__ == "__main__":
    unittest.main()
