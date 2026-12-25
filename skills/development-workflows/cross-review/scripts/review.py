"""cross-review command line: freeze evidence, run reviewers, save Markdown and offline HTML.

Subcommands:
  prepare --reviewer SPEC [--reviewer SPEC ...] [--focus TEXT] SCOPE [TARGET]
  run RUN_ID --reviewer BACKEND[:LABEL] [--timeout SECONDS]
  submit RUN_ID --reviewer internal[:LABEL] --batch N [--host NAME] [--by host|subagent]
         [--model ID] [--effort LEVEL]   (answer JSON on stdin)
  finalize RUN_ID
  refresh-html REPORT.md
  backends [--json]
Internal reviewers (the current agent) always use prepare -> submit per batch -> finalize.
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
import internal
from evidence import ReviewError, git
from executor import DEFAULT_TIMEOUT
from external import probe_version, run_external
from pack import Pack, PackError, new_run_id, parse_roster, prepare, relative_pack
from report import refresh_html, render, render_failed, save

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
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT,
                        help="Seconds per batch (default: %(default)s)")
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
    submit = sub.add_parser("submit", help="Accept one batch of internal findings from stdin")
    submit.add_argument("run_id")
    submit.add_argument("--reviewer", required=True, dest="submit_reviewer")
    submit.add_argument("--batch", required=True, type=int)
    submit.add_argument("--host", default=None, help="Host agent name, e.g. claude-code")
    submit.add_argument("--by", choices=internal.ROLES, default="host",
                        help="Who reviewed this batch: the host itself or a subagent")
    submit.add_argument("--model", default=None, dest="submit_model", help="Model actually used")
    submit.add_argument("--effort", default=None, dest="submit_effort", help="Effort actually used")
    final = sub.add_parser("finalize", help="Render the run's report")
    final.add_argument("run_id")
    refresh = sub.add_parser("refresh-html", help="Refresh the offline HTML after appending review notes")
    refresh.add_argument("markdown", type=Path)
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


def try_prepare(repo, mode, target, focus, roster):
    """Freeze the pack; a collection failure writes a failed report and returns ``(None, error, path)``.

    A ``PackError`` (bad roster or scope) still propagates: it is a usage error, not a failed run.
    """
    try:
        return prepare(repo, mode, target, focus, roster), None, None
    except PackError:
        raise
    except (ReviewError, OSError, ValueError, KeyError) as exc:
        error = str(exc) if isinstance(exc, ReviewError) else f"{type(exc).__name__}：请检查依赖与输入。"
        return None, error, failed_report(repo, mode, target, focus, roster, error)


def one_step(repo, mode, target, focus, specs, timeout, adapters, names):
    roster = parse_roster(specs, names)
    if any(entry["backend"] == registry.INTERNAL for entry in roster):
        raise PackError("内部评审始终走两阶段：prepare → 逐批 submit → finalize。")
    pack, _, failed = try_prepare(repo, mode, target, focus, roster)
    if pack is None:
        print(failed)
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
    pack, error, failed = try_prepare(repo, mode, target, focus, roster)
    if pack is None:
        print(f"取证失败：{error}", file=sys.stderr)
        print(f"report: {failed}")
        return 2
    data = pack.data
    print(f"run-id: {pack.run_id}")
    print(f"pack: {pack.root}")
    print(f"batches: {data['batches']}")
    print(f"candidates: {data['candidates']}")
    print(f"skipped: {len(data['skipped'])}")
    print("reviewers: " + ", ".join(entry["key"] for entry in data["roster"]))
    if any(entry["backend"] == registry.INTERNAL for entry in data["roster"]):
        print(f"prompt: {pack.root / 'prompt.md'}")
        print(f"schema: {pack.root / 'result.schema.json'}")
        for number in range(1, pack.total + 1):
            print(f"batch: {pack.root / 'batches' / f'batch-{number:03d}.json'}")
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


def cmd_submit(repo, args, names):
    pack = Pack(repo, args.run_id)
    options = {"host": args.host, "model": args.submit_model, "effort": args.submit_effort}
    entry = internal.target(pack, args.submit_reviewer, args.batch, names, **options)
    result = internal.submit(pack, entry, args.batch, sys.stdin.buffer.read(), by=args.by, **options)
    key, total = entry["key"], pack.total
    submitted = len(pack.load_results(key)[1])
    if result["status"] != "valid":
        print(f"{key}: 批次 {args.batch}/{total} 未通过校验，已丢弃：{result['error']}", file=sys.stderr)
        print(f"{key}: 已提交 {submitted}/{total} 批；修正后重新提交该批会覆盖本次结果")
        return 2
    unlocated = len(result["unlocated"])
    print(f"{key}: 批次 {args.batch}/{total} 已采信（{len(result['findings'])} 条发现，"
          f"{unlocated} 条待定位）；已提交 {submitted}/{total} 批")
    if unlocated:
        print(f"{key}: 待定位条目使该评审者为 partial；可修正锚点后重新提交该批", file=sys.stderr)
    return 2 if unlocated else 0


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
        rows.append({"name": name, "display_name": record["display_name"],
                     "executable": record["executable"], **availability(adapter),
                     "unsupported": record.get("unsupported"),
                     "structured_output": record["structured_output"],
                     "channel": record["channel"], "isolation": record["isolation"],
                     "effort": record["effort"], "defaults": record["defaults"],
                     "evidence": record["evidence"], "aliases": record.get("aliases", [])})
    if args.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return 0
    for title, table in (("availability（运行时探测）", registry.AVAILABILITY),
                         ("evidence（后端记录）", registry.EVIDENCE)):
        print(f"{title}：" + "；".join(f"{key} = {text['zh']}" for key, text in table.items()))
    print("\ninternal: 当前 agent，始终可用，不调用外部 CLI（prepare → submit → finalize）")
    for row in rows:
        defaults = row["defaults"]
        evidence = row["evidence"]
        level = evidence["level"]
        facts = [evidence.get("date"), evidence.get("cli_version"),
                 f"夹具 {evidence['fixture']}" if evidence.get("fixture") else None]
        facts = "，".join(filter(None, facts))
        if level == "live":
            level += f"（{facts}）"
        elif evidence.get("reason"):
            level += f"（{facts + '；' if facts else ''}原因：{evidence['reason']}）"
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
        print(f"  isolation-applied: {'；'.join(row['isolation']['applied']) or '无'}")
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
    if args.command == "refresh-html":
        try:
            print(refresh_html(args.markdown))
            return 0
        except (ReviewError, OSError, UnicodeError) as exc:
            print(f"cross-review：{exc}", file=sys.stderr)
            return 2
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
        if args.command == "submit":
            return cmd_submit(repo, args, names)
        if args.command == "finalize":
            report, status = finalize(Pack(repo, args.run_id), adapters)
            print(report)
            return exit_code(status)
    except (ReviewError, OSError) as exc:
        print(f"cross-review：{exc}", file=sys.stderr)
        return 2
    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
