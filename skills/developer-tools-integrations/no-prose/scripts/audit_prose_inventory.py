#!/usr/bin/env python3
"""Deterministic agent-prose inventory and blinded-ablation leak checker."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence

SKIP_DIRS = frozenset(
    {
        ".git",
        "node_modules",
        "__pycache__",
        ".venv",
        "venv",
        "dist",
        "build",
        ".vitepress",
        "ref",
    }
)

ROOT_PROSE_NAMES = frozenset(
    {
        "AGENTS.md",
        "CLAUDE.md",
        "GEMINI.md",
        "COPILOT-INSTRUCTIONS.md",
        "copilot-instructions.md",
    }
)

HARNESS_SUBTREE_PREFIXES: tuple[tuple[str, ...], ...] = (
    (".cursor", "rules"),
    (".cursor", "skills"),
    (".claude", "rules"),
    (".claude", "skills"),
    (".agents", "skills"),
    (".codex", "skills"),
    ("rules",),
)

PROSE_EXTENSIONS = frozenset({".md", ".mdc", ".txt"})

MANAGED_FENCE_PAIRS: tuple[tuple[str, re.Pattern[str], re.Pattern[str]], ...] = (
    (
        "mini-trellis",
        re.compile(r"<!--\s*TRELLIS:START\s*-->"),
        re.compile(r"<!--\s*TRELLIS:END\s*-->"),
    ),
    (
        "antigravity-agent-rules",
        re.compile(r"<!--\s*antigravity-agent-rules:begin\s*-->"),
        re.compile(r"<!--\s*antigravity-agent-rules:end\s*-->"),
    ),
    (
        "generic-managed-block",
        re.compile(r"<!--\s*BEGIN\s+MANAGED\b[^>]*-->", re.IGNORECASE),
        re.compile(r"<!--\s*END\s+MANAGED\b[^>]*-->", re.IGNORECASE),
    ),
)

RULE_SIGNAL_RE = re.compile(
    r"(?:\bmust\s+not\b|\bnever\b|\balways\s+use\b|\bdo\s+not\b|\bforbid\w*\b|"
    r"\bavoid\b|\binstead\s+of\b|禁止|严禁|绝不|必须|不要使用|一律)",
    re.IGNORECASE,
)

BLINDING_FORBIDDEN_RE = re.compile(
    r"\b(?:eval|evals|test|tests|judge|judging|experiment|experiments|"
    r"rubric|rubrics|score|scores|scoring|compare|comparison|"
    r"benchmark|benchmarks|candidate|candidates|arena)\b",
    re.IGNORECASE,
)

CHAIN_ELICITING_RE = re.compile(
    r"(?:list\s+which\s+(?:skills?|rules?|principles?|files?)\b|"
    r"which\s+(?:skills?|rules?|instructions?)\s+did\s+you\s+(?:apply|use|follow)\b|"
    r"列出你(?:使用|读取|遵循)了哪些\s*(?:skill|规则|原则|文件))",
    re.IGNORECASE,
)

GIT_OR_ARM_LEAK_RE = re.compile(
    r"(?:^commit\s+[0-9a-f]{40}\b|\bHEAD\s*->\s*[^\s,]+|"
    r"\b(?:condition|arm)\s+[ABC]\b|\bbranch\s*:\s*[A-Za-z0-9._/-]+)",
    re.IGNORECASE | re.MULTILINE,
)


@dataclass(frozen=True)
class BlindingLeak:
    code: str
    path: str
    detail: str


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", newline="\n")


def is_in_harness_subtree(rel_parts: tuple[str, ...]) -> bool:
    for prefix in HARNESS_SUBTREE_PREFIXES:
        if len(rel_parts) >= len(prefix) and rel_parts[: len(prefix)] == prefix:
            return True
    return False


def discover_prose_files(targets: Sequence[str], *, include_docs: bool = False) -> list[tuple[Path, str]]:
    found: dict[Path, str] = {}
    for raw in targets:
        target = Path(raw)
        if not target.exists():
            continue
        if target.is_file():
            found[target.resolve()] = target.as_posix()
            continue
        root = target.resolve()
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            current = Path(dirpath)
            rel_dir = current.relative_to(root)
            rel_parts = rel_dir.parts

            pruned: list[str] = []
            for dname in sorted(dirnames):
                if dname in SKIP_DIRS:
                    continue
                if dname.startswith(".") and dname not in {".cursor", ".claude", ".agents", ".codex", ".github"}:
                    continue
                pruned.append(dname)
            dirnames[:] = pruned

            for fname in sorted(filenames):
                fpath = current / fname
                rel_file = fpath.relative_to(root)
                fparts = rel_file.parts
                include = False
                if fname in ROOT_PROSE_NAMES:
                    include = True
                elif is_in_harness_subtree(fparts) and fpath.suffix.lower() in PROSE_EXTENSIONS:
                    include = True
                elif include_docs and fparts and fparts[0] == "docs" and fpath.suffix.lower() in PROSE_EXTENSIONS:
                    include = True
                if include:
                    found[fpath.resolve()] = rel_file.as_posix()
    return sorted(found.items(), key=lambda pair: pair[1])


def analyze_managed_fences(text: str) -> tuple[list[str], int]:
    labels: list[str] = []
    managed_bytes = 0
    for label, start_re, end_re in MANAGED_FENCE_PAIRS:
        start_match = start_re.search(text)
        if not start_match:
            continue
        end_match = end_re.search(text, start_match.end())
        if end_match:
            labels.append(label)
            segment = text[start_match.start() : end_match.end()]
            managed_bytes += len(segment.encode("utf-8"))
    return labels, managed_bytes


def build_inventory(targets: Sequence[str], *, include_docs: bool = False) -> dict[str, object]:
    entries: list[dict[str, object]] = []
    total_bytes = 0
    total_lines = 0
    total_managed_bytes = 0

    for abs_path, rel_display in discover_prose_files(targets, include_docs=include_docs):
        raw_bytes = abs_path.read_bytes()
        text = raw_bytes.decode("utf-8-sig", errors="replace")
        byte_len = len(raw_bytes)
        line_count = len(text.splitlines())
        fences, managed_bytes = analyze_managed_fences(text)
        rule_signal_lines = sum(1 for line in text.splitlines() if RULE_SIGNAL_RE.search(line))

        total_bytes += byte_len
        total_lines += line_count
        total_managed_bytes += managed_bytes

        entries.append(
            {
                "path": rel_display,
                "bytes": byte_len,
                "lines": line_count,
                "managed_fences": fences,
                "managed_bytes": managed_bytes,
                "rule_signal_lines_heuristic": rule_signal_lines,
            }
        )

    return {
        "ok": True,
        "scope": list(targets),
        "total_files": len(entries),
        "total_bytes": total_bytes,
        "total_lines": total_lines,
        "total_managed_bytes": total_managed_bytes,
        "files": entries,
    }


def compare_inventories(current: dict[str, object], baseline: dict[str, object]) -> dict[str, object]:
    cur_map = {item["path"]: item["bytes"] for item in current.get("files", [])}  # type: ignore[index]
    base_map = {item["path"]: item["bytes"] for item in baseline.get("files", [])}  # type: ignore[index]

    base_total = int(baseline.get("total_bytes", 0))  # type: ignore[arg-type]
    cur_total = int(current.get("total_bytes", 0))  # type: ignore[arg-type]
    delta_bytes = cur_total - base_total
    delta_pct = round((delta_bytes / base_total) * 100, 2) if base_total else 0.0

    removed = sorted(set(base_map) - set(cur_map))
    added = sorted(set(cur_map) - set(base_map))
    changed = []
    for path in sorted(set(base_map) & set(cur_map)):
        if base_map[path] != cur_map[path]:
            changed.append(
                {
                    "path": path,
                    "before_bytes": base_map[path],
                    "after_bytes": cur_map[path],
                    "delta_bytes": cur_map[path] - base_map[path],
                }
            )

    return {
        "before_total_bytes": base_total,
        "after_total_bytes": cur_total,
        "delta_bytes": delta_bytes,
        "delta_percent": delta_pct,
        "removed_files": removed,
        "added_files": added,
        "changed_files": changed,
    }


def check_blinding(targets: Sequence[str]) -> dict[str, object]:
    leaks: list[BlindingLeak] = []

    def scan_text(display: str, text: str) -> None:
        for line_no, line in enumerate(text.splitlines(), start=1):
            for match in BLINDING_FORBIDDEN_RE.finditer(line):
                leaks.append(
                    BlindingLeak(
                        code="blinding_forbidden_token",
                        path=f"{display}:{line_no}",
                        detail=f"Forbidden blinding meta-word '{match.group(0)}' found in content.",
                    )
                )
            if CHAIN_ELICITING_RE.search(line):
                leaks.append(
                    BlindingLeak(
                        code="chain_eliciting_cue",
                        path=f"{display}:{line_no}",
                        detail="Prompt asks candidate to self-report skills/rules/files applied.",
                    )
                )
        for match in GIT_OR_ARM_LEAK_RE.finditer(text):
            leaks.append(
                BlindingLeak(
                    code="git_identity_leak",
                    path=display,
                    detail=f"Blinded artifact contains git/arm identity leak '{match.group(0).strip()}'.",
                )
            )

    for raw in targets:
        target = Path(raw)
        if not target.exists():
            leaks.append(
                BlindingLeak(
                    code="target_not_found",
                    path=raw,
                    detail="Target path does not exist.",
                )
            )
            continue
        if target.is_file():
            if BLINDING_FORBIDDEN_RE.search(target.name):
                leaks.append(
                    BlindingLeak(
                        code="blinding_forbidden_token",
                        path=target.as_posix(),
                        detail=f"Filename '{target.name}' contains a forbidden blinding meta-word.",
                    )
                )
            scan_text(target.as_posix(), target.read_text(encoding="utf-8-sig", errors="replace"))
            continue

        root = target.resolve()
        if BLINDING_FORBIDDEN_RE.search(root.name):
            leaks.append(
                BlindingLeak(
                    code="blinding_forbidden_token",
                    path=root.name,
                    detail=f"Root directory name '{root.name}' contains a forbidden blinding meta-word.",
                )
            )

        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            current = Path(dirpath)
            dirnames[:] = [d for d in sorted(dirnames) if d not in SKIP_DIRS]
            for dname in dirnames:
                rel = (current / dname).relative_to(root).as_posix()
                if BLINDING_FORBIDDEN_RE.search(dname):
                    leaks.append(
                        BlindingLeak(
                            code="blinding_forbidden_token",
                            path=rel,
                            detail=f"Directory name '{dname}' contains a forbidden blinding meta-word.",
                        )
                    )
            for fname in sorted(filenames):
                fpath = current / fname
                rel = fpath.relative_to(root).as_posix()
                if BLINDING_FORBIDDEN_RE.search(fname):
                    leaks.append(
                        BlindingLeak(
                            code="blinding_forbidden_token",
                            path=rel,
                            detail=f"Filename '{fname}' contains a forbidden blinding meta-word.",
                        )
                    )
                if fpath.suffix.lower() in {".md", ".txt", ".diff", ".patch", ".json", ".yaml", ".yml"}:
                    scan_text(rel, fpath.read_text(encoding="utf-8-sig", errors="replace"))

    return {
        "ok": len(leaks) == 0,
        "targets": list(targets),
        "leak_count": len(leaks),
        "leaks": [asdict(item) for item in leaks],
    }


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Inventory agent-facing prose files and audit blinded ablation hygiene."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    inv = sub.add_parser("inventory", help="Inventory agent-facing prose files and byte counts.")
    inv.add_argument("paths", nargs="+", help="Directories or files in scope.")
    inv.add_argument("--include-docs", action="store_true", help="Also scan docs/**/*.md files.")
    inv.add_argument("--baseline-out", help="Write inventory JSON snapshot to this file.")
    inv.add_argument("--compare-baseline", help="Compare current inventory against a prior baseline JSON.")
    inv.add_argument("--json", action="store_true", help="Emit JSON output.")

    blind = sub.add_parser("check-blinding", help="Scan candidate dirs, prompts, or diffs for blinding leaks.")
    blind.add_argument("paths", nargs="+", help="Candidate directories, prompt files, or diff files to check.")
    blind.add_argument("--json", action="store_true", help="Emit JSON output.")

    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    configure_stdio()
    args = parse_args(argv)

    if args.command == "inventory":
        report = build_inventory(args.paths, include_docs=args.include_docs)
        if args.baseline_out:
            out_path = Path(args.baseline_out)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if args.compare_baseline:
            baseline = json.loads(Path(args.compare_baseline).read_text(encoding="utf-8-sig"))
            report["comparison"] = compare_inventories(report, baseline)
        if args.json:
            print(json.dumps(report, ensure_ascii=False, indent=2))
        else:
            print(
                f"Inventory: {report['total_files']} files, {report['total_bytes']} bytes "
                f"({report['total_lines']} lines, {report['total_managed_bytes']} managed bytes)"
            )
            for entry in report["files"]:  # type: ignore[index]
                fences = f" [managed: {', '.join(entry['managed_fences'])}]" if entry["managed_fences"] else ""
                print(f"  - {entry['path']}: {entry['bytes']} B ({entry['lines']} lines){fences}")
            if "comparison" in report:
                cmp_data = report["comparison"]
                print(
                    f"Delta: {cmp_data['before_total_bytes']} B -> {cmp_data['after_total_bytes']} B "
                    f"({cmp_data['delta_bytes']:+d} B, {cmp_data['delta_percent']:+.2f}%)"
                )
        return 0

    report = check_blinding(args.paths)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if report["ok"] else "FAIL"
        print(f"[{status}] check-blinding: {report['leak_count']} leak(s)")
        for item in report["leaks"]:  # type: ignore[index]
            print(f"  - {item['code']} ({item['path']}): {item['detail']}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
