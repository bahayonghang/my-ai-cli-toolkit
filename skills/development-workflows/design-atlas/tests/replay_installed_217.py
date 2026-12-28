"""Opt-in installed acceptance. Run from the repository, see reports/217.md."""

import argparse
from io import BytesIO
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
from zipfile import ZipFile

from browser_replay import ReplayFailed, UnsupportedReplay, browser_replay, log
from test_systems import OFFLINE
from test_systems_217 import EXPECTED, SKILL, verify


BASELINE = "911ecd163cdaf6a1ff1bf5f3c2cc8af074e025ef"
CANDIDATE = "c20c99729d0b8cb8e54951599eb3dafd3b1228be"
CATALOG = "87dd5aa844e1cdb85ae48c7d198d03980bb7ea34"
HITS = {"Geist": 7, "Carbon": 2, "Spectrum": 1, "Base": 15, "Garden": 1, "Evo": 11}
JSON = ("--format", "json")


def install(root, ref, *, report=print):
    """Install only the tracked package, never repository docs or local links."""
    def git(*args):
        return subprocess.check_output(["git", *args], cwd=SKILL.parents[2])

    commit = git("rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()
    package = f"{commit}:skills/development-workflows/design-atlas"
    assert git("rev-parse", package + "/assets/catalog").decode().strip() == CATALOG
    skill = root / ".agents/skills/design-atlas"
    with ZipFile(BytesIO(git("archive", "--format=zip", package))) as archive:
        archive.extractall(skill)
    assert list(root.rglob("SKILL.md")) == [skill / "SKILL.md"]
    report("Installed", commit, "catalog", CATALOG)
    return skill


def snapshot(project):
    return {p.relative_to(project): p.read_bytes() if p.is_file() else None
            for p in project.rglob("*")}


def cli(skill, project, *args, code=0, write=False):
    before = snapshot(project)
    result = subprocess.run([
        sys.executable, "-I", "-X", "utf8", "-B", "-c", OFFLINE,
        str(skill / "scripts/design_catalog.py"), *args,
    ], cwd=project, stdin=subprocess.DEVNULL, capture_output=True, timeout=20)
    assert result.returncode == code, (args, result.returncode, result.stderr)
    after = snapshot(project)
    if write:
        assert not before and set(after) == {Path("DESIGN.md")} and after[Path("DESIGN.md")]
    else:
        assert before == after, args
    return result.returncode, result.stdout, result.stderr, after


def legacy(root, skill):
    records = {}
    project = root / "legacy"
    project.mkdir()

    def run(*args, code=0, write=False):
        result = cli(skill, project, *args, code=code, write=write)
        records[project.name, args, code] = result
        return result[1]

    assert len(json.loads(run("list", *JSON))) == 206
    assert len(json.loads(run("list", "--all", *JSON))) == 207
    for item in EXPECTED:
        name = item["name"]
        hits = HITS.get(name, 0)
        output = run("search", name, *JSON, code=0 if hits else 1)
        assert (len(json.loads(output)) if output else 0) == hits, name
    run("show", "theme:garden")
    run("show", "brand:apple")
    for prompt in ("BI dashboard", "经营分析 BI 看板"):
        run("route", "--prompt", prompt, *JSON)
    run("signals", "--root", ".")
    run("palette", "--seed", "#0D9488", *JSON)
    for action in [("apply", "theme:garden"), ("init", "--mode", "scratch", "--name", "Support")]:
        project = root / action[0]
        project.mkdir()
        run(*action, write=True)
        run(*action, code=3)
        run("validate", "--root", ".")
    return records


def compare(previous, current):
    assert previous.keys() == current.keys()
    for key in previous:
        for field, a, b in zip(("exit", "stdout", "stderr", "files"), previous[key], current[key]):
            assert a == b, (key, field)
    print("Legacy", len(current), "matched exit, stdout, stderr, files", HITS, flush=True)


def existing_project(root):
    project = root / "inbox"
    project.mkdir()
    (project / "DESIGN.md").write_bytes(b"# Keep fonts, controls and copy.\r\n")
    (project / "index.html").write_text(
        '<p lang="zh">消息 12:05 <code>gyp</code></p><button>复制</button>', encoding="utf-8",
    )
    (project / "app.css").write_bytes(b"body { font: 400 16px/1.6 system-ui; }")
    return project


def systems(root, skill):
    empty = root / "empty"
    empty.mkdir()
    rows = json.loads(cli(skill, empty, "systems", "list", *JSON)[1])
    verify(rows, skill)
    listed = {row["id"]: row for row in rows}
    project = existing_project(root)

    def query(*args):
        return json.loads(cli(skill, project, "systems", *args, *JSON)[1])

    for item in EXPECTED:
        row = listed[item["id"]]
        qualified = f"{item['owner']} · {item['name']}"
        assert query("search", item["name"]) == [row], qualified
        assert query("show", qualified) == [row], qualified
        assert row in query("search", "--scenario", item["scenario"]), item["scenario"]
        print(item["ticket"], qualified, row["id"], item["scenario"], "OK", flush=True)

    for term in ("HIG", "Apple", "人机界面指南"):
        assert query("show", term) == [listed["system:apple-hig"]]
    assert query("search", "--scenario", "resource table") == [listed["system:amazon-cloudscape"]]
    assert "Via" in query("show", "MongoDB")[0]["maintenance"]
    for a, b, terms in [
        ("Carbon", "Cloudscape", ("图例", "无匹配", "超时", "草稿")),
        ("Garden", "Carbon", ("保存失败", "草稿", "报表")),
        ("HIG", "Primer", ("键盘", "代码评审")),
        ("Gestalt", "Wise Design", ("partial", "登录", "无法确认", "/404")),
    ]:
        pair = query("compare", a, b)
        assert [r["name"] for r in pair] == ["Human Interface Guidelines" if a == "HIG" else a, b]
        text = cli(skill, project, "systems", "compare", a, b)[1].decode("utf-8")
        assert text.index(pair[0]["id"]) < text.index(pair[1]["id"])
        for row in pair:
            for key in ("limits", "borrow", "keep", "retest", "maintenance"):
                assert row[key] in text
        for term in terms:
            assert term in text, (a, b, term)
    failures = [
        *((1, "systems", "search", name) for name in (
            "database", "evolution", "Linear", "theme:garden", "Via", "格式塔",
        )),
        (1, "systems", "compare", "IBM", "missing"),
        (2, "systems", "compare", "IBM", "Carbon"),
        (2, "systems", "search", "Garden", "--scenario", "报表"),
        (2, "systems", "list", "--format", "csv"),
        (2, "apply", "system:zendesk-garden", "--force"),
    ]
    for code, *args in failures:
        _, out, err, _ = cli(skill, project, *args, code=code)
        assert not out and err.strip() and b"Traceback" not in err, args
    print("Read-only comparisons, alias resolution and", len(failures), "negative cases passed")


def ambiguity(root, candidate):
    # Only this disposable copy gets a synthetic conflict. Production data stay untouched.
    skill = install(root, candidate)
    project = existing_project(root)
    row, = json.loads(cli(skill, project, "systems", "show", "Garden", *JSON)[1])
    row.update(owner="Example", id="system:example", name="Sample", official="Sample",
               aliases=["Garden", "样本"])
    (skill / "assets/systems/999.json").write_text(json.dumps([row]), encoding="utf-8")
    _, out, err, _ = cli(skill, project, "systems", "show", "Garden", code=2)
    assert not out and b"system:example" in err and b"system:zendesk-garden" in err
    result = cli(skill, project, "systems", "show", "Zendesk/Garden", *JSON)
    assert [r["id"] for r in json.loads(result[1])] == ["system:zendesk-garden"]
    print("Ambiguity rejected with both IDs, owner-qualified result restored")


def legacy_error(stderr):
    # The pinned package predates JSON summaries and reports Python exceptions.
    detail = next((line for line in reversed(stderr.splitlines())
                   if not line.startswith(" ") and "Error" in line), "Historical replay failed")
    if detail.startswith("AssertionError"):
        return AssertionError(detail)
    if detail.startswith(("ImportError", "ModuleNotFoundError", "FileNotFoundError")):
        return ImportError(detail)
    return RuntimeError(detail)


def browser(root, skill, options):
    legacy = not (skill / "tests/browser_replay.py").is_file()
    if legacy and options:
        raise UnsupportedReplay("Historical replays lack CHROME_PATH support. Use --candidate HEAD.")
    project = existing_project(root)
    before = snapshot(project)
    _, output, _, _ = cli(skill, project, "systems", "show", "LINE", *JSON)
    line, = json.loads(output)
    assert line["id"] == "system:line-design-system"
    assert "字重" in line["limits"] and "字体回退" in line["retest"] and "原文" in line["keep"]
    log(line["id"], line["limits"], line["keep"], line["retest"])
    index = (skill / "references/problem-index.md").read_text(encoding="utf-8")
    guide = (skill / "references/typography-system.md").read_text(encoding="utf-8")
    cases = [
        ("inline-code-size-and-baseline", "inline-size", "replay_inline_size.py"),
        ("mixed-script-line-breaks", "mixed-script", "fixtures/replay_mixed_script.py"),
        ("dense-workbench-hierarchy", "dense-hierarchy", "fixtures/replay_dense_hierarchy.py"),
        ("font-swaps-and-transfer", "font-loading", "replay_font_loading.py"),
    ]
    sections = {}
    for block in guide.split("\n### ")[1:]:
        title, _, body = block.partition("\n")
        sections[title.lower().replace(" ", "-")] = body
    for anchor, demo, script in cases:
        assert f"(typography-system.md#{anchor})" in index
        assert f"(../assets/reference/{demo}/index.html)" in sections[anchor]
        log(demo)
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(skill / "tests" / script)],
            cwd=project, capture_output=True, encoding="utf-8", timeout=120,
        )
        if result.returncode:
            if legacy:
                raise legacy_error(result.stderr)
            detail = result.stderr.strip().splitlines()
            raise ReplayFailed(result.returncode, detail[-1] if detail else demo)
        if result.stderr:
            log(result.stderr.rstrip())
        lines = result.stdout.splitlines()
        if not legacy:
            summary = json.loads(lines.pop())
            assert summary == {"ok": True, "demo": demo, "exit": 0}, demo
        assert before == snapshot(project), demo
        if demo == "font-loading":
            check_transfers(lines)
        elif legacy:
            log(result.stdout)
    log("Project unchanged after LINE and four browser replays")


def check_transfers(lines):
    # Independently sum each navigation from #216 A’s browser log.
    rows = [json.loads(s) for s in lines if s.startswith("{")]
    assert [r["variant"] for r in rows] == [
        "en", "en-han", "en-system", "zh", "en-reserve", "en-failed", "en-retry",
    ]
    for row in rows:
        total = sum(r["bytes"] for r in row["requests"])
        assert 0 < total <= 204800 and row["budget"] == [total, "pass"], row
        print(json.dumps(row))
        log("A", row["variant"], total, "B pass")


def boundary(skill):
    subprocess.run([
        sys.executable, "-B", "-X", "utf8", str(skill / "tests/test_font_transfer.py"), "-v",
    ], check=True, timeout=20)
    initial_transfer = runpy.run_path(str(skill / "scripts/font_transfer.py"))["initial_transfer"]

    for value, expected in [(204800, "pass"), (204801, "over")]:
        actual = initial_transfer([("network", value)])
        print("B deterministic", value, actual)
        assert actual == (value, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["cli", "browser", "boundary"])
    parser.add_argument("--candidate", default=CANDIDATE)
    args = parser.parse_args()
    if args.mode == "browser":
        with browser_replay("installed") as options:
            run(args, options)
    else:
        if not __debug__:
            raise SystemExit("Assertions required. Run without -O.")
        run(args)


def run(args, options=None):
    with tempfile.TemporaryDirectory() as directory:
        parent = Path(directory).resolve()
        root = parent / "live"
        if args.mode == "cli":
            baseline = install(root, BASELINE)
            before = snapshot(baseline)
            previous = legacy(root, baseline)
            assert before == snapshot(baseline)
            # Exact paths can appear in output. Reuse the same absolute path.
            assert root.resolve() == parent / "live"
            root.rename(parent / "previous")
        skill = install(root, args.candidate, report=log if options is not None else print)
        before = snapshot(skill)
        if args.mode == "cli":
            compare(previous, legacy(root, skill))
            systems(root, skill)
            ambiguity(parent / "conflict", args.candidate)
        elif args.mode == "browser":
            browser(root, skill, options)
        else:
            boundary(skill)
        assert before == snapshot(skill)


if __name__ == "__main__":
    main()
