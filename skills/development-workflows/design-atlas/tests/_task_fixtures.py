"""Task inputs and project snapshots shared by offline tests and browser replays."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def cases_for(ticket):
    rows = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
    prefix = f"[#{ticket}:"
    result = {}
    for row in rows:
        expected = row["expected_output"]
        if not expected.startswith(prefix):
            continue
        scenario, separator, _ = expected[len(prefix):].partition("] ")
        if not scenario or not separator or scenario in result:
            raise ValueError(f"Invalid or repeated scenario #{ticket}: {scenario!r}")
        result[scenario] = row
    return result


def check_initial_view(page):
    """Check the configured viewport before an action can scroll a control into view."""
    page.evaluate("document.fonts.ready")
    view = page.viewport_size
    actual = page.evaluate("[innerWidth, innerHeight, scrollX, scrollY]")
    assert actual == [view["width"], view["height"], 0, 0], actual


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
