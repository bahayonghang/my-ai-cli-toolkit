#!/usr/bin/env python3
"""Deterministic linter for trellis-plan-review handoff prompts and final replies."""

from __future__ import annotations

import argparse
import json
import locale
import re
import sys
from pathlib import Path
from typing import Any

FENCE_RE = re.compile(r"( {0,3})(`{3,}|~{3,})(.*)")
PLACEHOLDER_RE = re.compile(r"\{\{[A-Za-z0-9_.-]+\}\}")
BACKREF_RE = re.compile(
    r"(?:见上一条消息|见上方报告|如前所述|见上面的审查|see the previous message|see the report above|see above)",
    re.IGNORECASE,
)
REPORT_PREFIX_RE = re.compile(r"\.trellis/reviews/[A-Za-z0-9][A-Za-z0-9._-]*\.md")
READ_REPORT_RE = re.compile(
    r"(?:打开审阅报告全文|通读审阅报告|the\s+full\s+review\s+report|read\s+.+review\s+report)",
    re.IGNORECASE,
)
VERIFY_FINDING_GATE_RE = re.compile(
    r"(?:审查结果独立分析与验证|仅通过项允许修改|只有(?:经上述分析与验证)?判定为「核验通过」|仅对核验通过|"
    r"review-the-review\s+gate|verify\s+before\s+any\s+edit|only\s+findings\s+judged\s+confirmed|only\s+verified-pass\s+findings)",
    re.IGNORECASE,
)
REJECT_INACCURATE_RE = re.compile(
    r"(?:核验不通过[・·]驳回|严禁修改对应规划产物|驳回.*?(?:严禁|不得)修改|"
    r"rejected\s*\(false\s+positive|hard\s+stop\s+on\s+editing\s+planning\s+artifacts|rejected,\s*stale,\s*and\s*unverified\s+findings\s+must\s+not\s+modify\s+planning\s+artifacts)",
    re.IGNORECASE,
)
CONFIRM_GATE_RE = re.compile(
    r"(?:结构化问题工具|结构化提问工具|确认门|AskUserQuestion|ask_question|request_user_input|confirmation gate|structured question tool)",
    re.IGNORECASE,
)
NO_DUMP_WAIT_RE = re.compile(
    r"(?:禁止把确认清单只写进聊天|不要只写进聊天|do not dump a confirmation list and wait|dump-and-wait)",
    re.IGNORECASE,
)
NO_CODE_EDIT_RE = re.compile(
    r"(?:禁止：产品代码|不要开始实现|forbidden:\s*product code|do not start implementation)",
    re.IGNORECASE,
)
NO_START_RE = re.compile(
    r"(?:不要运行\s+task\.py\s+start|禁止运行\s+task\.py\s+start|do\s+not\s+run\s+task\.py\s+start)",
    re.IGNORECASE,
)


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")


def read_prompt(input_path: str | None) -> str:
    if input_path and input_path != "-":
        path = Path(input_path).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f"prompt file not found: {input_path}")
        return path.read_text(encoding="utf-8-sig")
    raw = sys.stdin.buffer.read()
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        fallback = sys.stdin.encoding or locale.getpreferredencoding(False)
        return raw.decode(fallback, errors="replace")


def lint_handoff(text: str, report_rel: str | None = None) -> dict[str, Any]:
    errors: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []

    def err(code: str, message: str) -> None:
        errors.append({"code": code, "message": message})

    def warn(code: str, message: str) -> None:
        warnings.append({"code": code, "message": message})

    stripped = text.strip()
    if not stripped:
        err("empty_prompt", "handoff prompt is empty")
        return {"ok": False, "errors": errors, "warnings": warnings}

    placeholders = sorted(set(PLACEHOLDER_RE.findall(stripped)))
    if placeholders:
        err("unresolved_placeholder", f"unresolved template placeholder(s): {placeholders}")

    backrefs = sorted(set(BACKREF_RE.findall(stripped)))
    if backrefs:
        err("chat_backreference", f"prompt must be self-contained; found backreference(s): {backrefs}")

    if not REPORT_PREFIX_RE.search(stripped):
        err("missing_report_pointer", "prompt must reference .trellis/reviews/<root-task-name>.md")
    elif report_rel and report_rel not in stripped:
        err("mismatched_report_pointer", f"prompt does not reference expected report path {report_rel}")

    if not READ_REPORT_RE.search(stripped):
        err("missing_read_report_order", "prompt must instruct the reviser to read the full review report first")

    if not VERIFY_FINDING_GATE_RE.search(stripped):
        err(
            "missing_finding_verification_gate",
            "prompt must require independently analyzing and verifying review findings before editing, allowing edits only for verified-pass findings",
        )

    if not REJECT_INACCURATE_RE.search(stripped):
        err(
            "missing_false_positive_rejection",
            "prompt must explicitly reject inaccurate/stale/unverified findings and forbid editing planning artifacts for them",
        )

    if not CONFIRM_GATE_RE.search(stripped):
        err("missing_confirmation_gate", "prompt must include a structured confirmation gate for class-3 decisions")

    if not NO_DUMP_WAIT_RE.search(stripped):
        warn("missing_no_dump_wait", "consider explicitly forbidding dump-and-wait confirmation lists")

    if not NO_CODE_EDIT_RE.search(stripped):
        err("missing_no_code_boundary", "prompt must forbid editing product code and starting implementation")

    if not NO_START_RE.search(stripped):
        err("missing_no_start_boundary", "prompt must forbid running task.py start")

    return {"ok": len(errors) == 0, "errors": errors, "warnings": warnings}


def lint_final_response(text: str, report_rel: str | None = None) -> dict[str, Any]:
    """Validate a full chat reply containing exactly one top-level text handoff fence.

    Unlike tickets-review, trellis-plan-review explicitly allows an optional gitignore note
    or user-requested full report after the closing fence.
    """

    def fail(code: str, message: str) -> dict[str, Any]:
        return {"ok": False, "errors": [{"code": code, "message": message}], "warnings": []}

    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    fence = ""
    handoff_start: int | None = None
    handoff_end: int | None = None
    for index, line in enumerate(lines):
        match = FENCE_RE.fullmatch(line)
        if not match:
            continue
        indent, marker, info = match.groups()
        info = info.strip(" \t")
        if fence:
            if marker.startswith(fence) and not info:
                fence = ""
                if handoff_start is not None and handoff_end is None:
                    handoff_end = index
        elif not indent and (marker.startswith("~") or "`" not in info):
            fence = marker
            if info == "text":
                if handoff_start is not None:
                    return fail("multiple_handoff_blocks", "final reply has more than one top-level text code block")
                handoff_start = index + 1

    if handoff_start is None:
        return fail("missing_handoff_block", "final reply must include one top-level text code block")
    if handoff_end is None:
        return fail("unclosed_handoff_block", "final reply must close the handoff code block")
    return lint_handoff("\n".join(lines[handoff_start:handoff_end]), report_rel=report_rel)


def main(argv: list[str] | None = None) -> int:
    configure_stdio()
    parser = argparse.ArgumentParser(
        description="Lint a trellis-plan-review handoff prompt or final chat reply before emitting it."
    )
    parser.add_argument(
        "--report-rel",
        help="Expected repo-relative report path (e.g. .trellis/reviews/08-26-root.md).",
    )
    parser.add_argument(
        "--input",
        help="UTF-8 file containing the handoff prompt or full reply. Pass '-' or omit to read stdin.",
    )
    parser.add_argument(
        "--final-response",
        action="store_true",
        help="Check a full reply containing exactly one top-level text code block, then lint its body.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit machine-readable JSON output.",
    )
    args = parser.parse_args(argv)

    try:
        prompt_text = read_prompt(args.input)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    lint = lint_final_response if args.final_response else lint_handoff
    result = lint(prompt_text, report_rel=args.report_rel)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(f"[{status}] errors={len(result['errors'])} warnings={len(result['warnings'])}")
        for item in result["errors"]:
            print(f"  ERROR [{item['code']}]: {item['message']}")
        for item in result["warnings"]:
            print(f"  WARN  [{item['code']}]: {item['message']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
