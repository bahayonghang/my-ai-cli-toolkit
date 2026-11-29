"""cross-review command line: freeze evidence, run reviewers, render one Markdown report.

Subcommands:
  prepare --reviewer SPEC [--reviewer SPEC ...] [--focus TEXT] SCOPE [TARGET]
  run RUN_ID --reviewer BACKEND[:LABEL] [--timeout SECONDS]
  finalize RUN_ID
  backends [--json]
One step (external reviewers only): --reviewer SPEC [--reviewer SPEC ...] SCOPE [TARGET]
Legacy: SCOPE [TARGET] alone reviews with Codex, exactly like ``--reviewer codex``.
SPEC is BACKEND[:LABEL][,model=ID][,effort=LEVEL]; SCOPE is repo, worktree, commit, base or pr.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import backends as registry
from evidence import ReviewError, git
from external import probe_version, run_external
from pack import Pack, PackError, new_run_id, parse_roster, prepare, relative_pack
from report import render, render_failed, save

MODES = ("repo", "worktree", "commit", "base", "pr")
TARGETED = ("commit", "base", "pr")


def add_scope(sub):
    for mode in MODES:
        command = sub.add_parser(mode)
        if mode in TARGETED:
            command.add_argument("target")


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="Git working directory")
    parser.add_argument("--focus", default="", help="Additional review question")
    parser.add_argument("--timeout", type=int, default=900, help="Seconds per batch (default: 900)")
    parser.add_argument("--reviewer", action="append", default=[], dest="specs",
                        help="Reviewer spec for the one-step form; repeatable")
    sub = parser.add_subparsers(dest="command", required=True)
    add_scope(sub)
    prep = sub.add_parser("prepare", help="Freeze an evidence pack and its reviewer roster")
    prep.add_argument("--reviewer", action="append", default=[], dest="prepare_specs")
    prep.add_argument("--focus", default=None, dest="prepare_focus")
    add_scope(prep.add_subparsers(dest="scope_mode", required=True))
    run = sub.add_parser("run", help="Review every frozen batch with one external reviewer")
    run.add_argument("run_id")
    run.add_argument("--reviewer", required=True, dest="run_reviewer")
    run.add_argument("--timeout", type=int, default=None, dest="run_timeout")
    final = sub.add_parser("finalize", help="Render the run's report")
    final.add_argument("run_id")
    listing = sub.add_parser("backends", help="List registered reviewer backends")
    listing.add_argument("--json", action="store_true")
    return parser


def repo_root(path):
    return Path(os.fsdecode(git(path, "rev-parse", "--show-toplevel")).rstrip("\r\n")).resolve()


def finalize(pack, adapters):
    files = pack.require_intact("渲染报告")
    rendered = render(pack, adapters, files)
    report = save(pack.repo, pack.run_id, rendered.text)
    return report, rendered.status


def exit_code(status):
    return 2 if status in ("partial", "failed") else 0


def failed_report(repo, mode, target, focus, roster, error):
    run_id = new_run_id(mode)
    return save(repo, run_id, render_failed(mode, target, focus, roster, error, run_id))


def one_step(repo, mode, target, focus, specs, timeout, adapters, names):
    roster = parse_roster(specs, names)
    if any(entry["backend"] == registry.INTERNAL for entry in roster):
        raise PackError("内部评审始终走两阶段：prepare → 逐批 submit → finalize。")
    try:
        pack = prepare(repo, mode, target, focus, roster)
    except PackError:
        raise
    except (ReviewError, OSError, ValueError, KeyError) as exc:
        error = str(exc) if isinstance(exc, ReviewError) else f"{type(exc).__name__}：请检查依赖与输入。"
        print(failed_report(repo, mode, target, focus, roster, error))
        return 2
    for warning in pack.data["warnings"]:
        print(f"warning: {warning}", file=sys.stderr)
    for entry in roster:
        run_external(pack, entry["key"], timeout, adapters, names)
    report, status = finalize(pack, adapters)
    print(report)
    return exit_code(status)


def cmd_prepare(repo, args, adapters, names):
    mode = args.scope_mode
    target = getattr(args, "target", None)
    focus = args.prepare_focus if args.prepare_focus is not None else args.focus
    roster = parse_roster(args.specs + args.prepare_specs, names)
    try:
        pack = prepare(repo, mode, target, focus, roster)
    except PackError:
        raise
    except (ReviewError, OSError, ValueError, KeyError) as exc:
        error = str(exc) if isinstance(exc, ReviewError) else f"{type(exc).__name__}：请检查依赖与输入。"
        print(f"取证失败：{error}", file=sys.stderr)
        print(f"report: {failed_report(repo, mode, target, focus, roster, error)}")
        return 2
    data = pack.data
    print(f"run-id: {pack.run_id}")
    print(f"pack: {pack.root}")
    print(f"batches: {data['batches']}")
    print(f"candidates: {data['candidates']}")
    print(f"skipped: {len(data['skipped'])}")
    print("reviewers: " + ", ".join(entry["key"] for entry in data["roster"]))
    for warning in data["warnings"]:
        print(f"warning: {warning}")
    print(f"pack-relative: {relative_pack(pack)}")
    return 0


def cmd_run(repo, args, adapters, names):
    pack = Pack(repo, args.run_id)
    timeout = args.run_timeout if args.run_timeout is not None else args.timeout
    meta = run_external(pack, args.run_reviewer, timeout, adapters, names)
    _, outcomes = pack.load_results(meta["reviewer"])
    valid = sum(1 for outcome in outcomes.values() if outcome.get("status") == "valid")
    unlocated = sum(len(o.get("unlocated", [])) for o in outcomes.values() if o.get("status") == "valid")
    print(f"{meta['reviewer']}: {valid}/{pack.total} batches valid, {unlocated} unlocated")
    if meta.get("error"):
        print(f"error: {meta['error']}", file=sys.stderr)
    ok = pack.total == 0 or (valid == pack.total and not unlocated)
    return 0 if ok else 2


def availability(adapter):
    record = adapter.record
    exe = shutil.which(record["executable"])
    if not exe:
        return {"availability": "not-installed", "reason": f"PATH 中找不到 {record['executable']}",
                "cli_version": None}
    with tempfile.TemporaryDirectory(prefix="cross-review-probe-") as directory:
        version = probe_version(adapter, exe, Path(directory))
    if record.get("unsupported"):
        return {"availability": "unsupported", "reason": record["unsupported"], "cli_version": version}
    return {"availability": "installed", "reason": None, "cli_version": version}


def cmd_backends(args, adapters):
    rows = []
    for name, adapter in adapters.items():
        record = adapter.record
        rows.append({"name": name, **availability(adapter),
                     "structured_output": record["structured_output"],
                     "channel": record["channel"], "isolation": record["isolation"],
                     "effort": record["effort"], "defaults": record["defaults"],
                     "evidence": record["evidence"], "aliases": record.get("aliases", [])})
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    print("internal: 当前 agent，始终可用，不调用外部 CLI（prepare → submit → finalize）")
    for row in rows:
        defaults = row["defaults"]
        evidence = row["evidence"]
        level = evidence["level"]
        if level == "live":
            level += f"（{evidence['date']}，{evidence['cli_version']}，夹具 {evidence['fixture']}）"
        elif evidence.get("reason"):
            level += f"（{evidence['reason']}）"
        status = row["availability"] + (f"（{row['reason']}）" if row["reason"] else "")
        print(f"\n{row['name']}:")
        print(f"  availability: {status}")
        print(f"  cli-version: {row['cli_version'] or '-'}")
        print(f"  structured-output: {row['structured_output']}（回包：{row['channel']}）")
        print(f"  effort: {'、'.join(row['effort']['supported']) or '-'}；{row['effort']['mapping']}")
        print(f"  default-model: {defaults.get('model') or 'CLI 默认'}；default-effort: "
              f"{defaults.get('effort') or '不施加'}（检索 {defaults.get('retrieved')}）")
        for source in defaults.get("sources", []):
            print(f"    source: {source['url']}")
        print(f"  isolation-gaps: {'；'.join(row['isolation']['gaps']) or '无'}")
        print(f"  evidence: {level}")
    return 0


def configure_stdio():
    """Write UTF-8 regardless of the console code page, matching the repository scripts."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")


def main(argv=None):
    configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)
    timeouts = [args.timeout] + ([args.run_timeout] if getattr(args, "run_timeout", None) is not None else [])
    if any(value <= 0 for value in timeouts):
        parser.error("--timeout must be positive")
    adapters, names = registry.load(), registry.names()
    if args.command == "backends":
        return cmd_backends(args, adapters)
    try:
        repo = repo_root(args.repo)
    except (ReviewError, OSError) as exc:
        print(f"无法建立审查报告：{exc}", file=sys.stderr)
        return 2
    try:
        if args.command in MODES:
            return one_step(repo, args.command, getattr(args, "target", None), args.focus,
                            args.specs or ["codex"], args.timeout, adapters, names)
        if args.command == "prepare":
            return cmd_prepare(repo, args, adapters, names)
        if args.command == "run":
            return cmd_run(repo, args, adapters, names)
        if args.command == "finalize":
            report, status = finalize(Pack(repo, args.run_id), adapters)
            print(report)
            return exit_code(status)
    except ReviewError as exc:
        print(f"cross-review：{exc}", file=sys.stderr)
        return 2
    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
