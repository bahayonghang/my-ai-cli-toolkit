"""Task inputs and project snapshots shared by offline tests and browser replays."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def cases_for(ticket):
    rows = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
    prefix = f"[#{ticket}:"
    return {row["expected_output"][len(prefix):].partition("]")[0]: row
            for row in rows if row["expected_output"].startswith(prefix)}


def stage(project, case):
    for name in case["files"]:
        source = ROOT / name
        (project / source.name).write_bytes(source.read_bytes())


def snapshot(project):
    """Read-only checks must fail if a non-directory entry cannot be read."""
    return {p.relative_to(project): None if p.is_dir() else p.read_bytes()
            for p in project.rglob("*")}


def snapshot_regular_files(project):
    """Keep every path but capture bytes only for regular files."""
    return {p.relative_to(project): p.read_bytes() if p.is_file() else None
            for p in project.rglob("*")}
