#!/usr/bin/env python3
"""Deterministic offline audit script for bro plain-language restatements."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence


MIN_RESTATEMENT_CHARS = 15
MAX_ZH_SENTENCE_CHARS = 65
MAX_EN_SENTENCE_WORDS = 45
MAX_HEADINGS_ALLOWED = 2
MIN_SOURCE_CHARS_FOR_BLOAT = 120
DEFAULT_MAX_EXPANSION_RATIO = 1.6

FENCED_BLOCK_RE = re.compile(r"```[^\n]*\n(.*?)```", re.DOTALL)
CODE_SPAN_RE = re.compile(r"`([^`\n]+)`")
URL_RE = re.compile(r"https?://[^\s`\"'<>)\]]+")
PATH_RE = re.compile(
    r"(?<![A-Za-z0-9_./:-])(?:\.{1,2}/)?(?:[A-Za-z0-9_.-]+/)+[A-Za-z0-9_.-]+(?![A-Za-z0-9_./:-])"
)
HIDDEN_DOTFILE_RE = re.compile(r"(?<![A-Za-z0-9_./-])\.[a-z][a-z0-9_.-]{1,24}\b")

APOLOGY_OR_META_PATTERNS = (
    re.compile(
        r"(?:抱歉|不好意思|对不起).{0,24}(?:刚才|前面|上(?:一条|面)|专业|复杂|晦涩|术语|黑话|绕)"
    ),
    re.compile(
        r"(?:当然|好的|没问题)[，,、!！\s]{0,6}(?:我|让我)?(?:用|换).{0,16}(?:通俗|大白话|人话|简单|直白).{0,12}(?:重(?:新)?(?:解释|说|述)|说一遍|讲一遍)"
    ),
    re.compile(
        r"^(?:用|换)(?:更)?(?:通俗|大白话|人话|简单)(?:的(?:语言|话))?(?:重(?:新)?(?:解释|说|述)|来说|来讲)[：:]"
    ),
    re.compile(
        r"(?i)^(?:sorry|apologies)\b.{0,45}\b(?:jargon|dense|technical|complex|wordy|earlier|previous)\b"
    ),
    re.compile(
        r"(?i)^(?:sure|of course|certainly|absolutely)[,!\s]+(?:let me|i(?:'ll| will))\s+(?:restate|simplify|explain|break\s+that\s+down)"
    ),
    re.compile(
        r"(?i)^(?:here(?:'s| is)\s+(?:a|the)\s+(?:simpler|plainer|plain[- ]language)\s+(?:version|explanation|restatement)|in\s+plain(?:er)?\s+(?:english|language|terms)\s*:)"
    ),
)

DIFF_MARKER_RE = re.compile(r"(?m)^(?:diff --git |@@ -\d+|--- a/|\+\+\+ b/)")
PREMATURE_EXECUTION_RE = re.compile(
    r"(?i)(?:我已(?:经)?(?:修改|改好|更新|创建|提交|实现|修复)|已为你(?:修改|创建|更新|写入|修复)|接下来我直接开始(?:修改|改代码|实施)|"
    r"\bi\s+have\s+(?:updated|edited|implemented|created|modified|committed|fixed)\b|"
    r"\blet\s+me\s+go\s+ahead\s+and\s+(?:edit|implement|write|modify|apply|run)\b)"
)

HEADING_RE = re.compile(r"(?m)^\s*#{1,6}\s+\S")
TABLE_SEP_RE = re.compile(
    r"(?m)^\s*\|?\s*:?-{3,}:?\s*(?:\|\s*:?-{3,}:?\s*)+\|?\s*$"
)
PLACEHOLDER_RE = re.compile(
    r"(?:\b(?:TODO|TBD|FIXME)\b|\{\{[^{}\n]+\}\}|<[a-z][a-z0-9_-]{2,}>)"
)

BUREAUCRATIC_SHELL_RE = re.compile(
    r"(?i)(?:综上所述|在此(?:特别)?说明(?:的是)?|针对上述情况|进行[\u4e00-\u9fff]{1,6}处理|加以(?:优化|改进|完善|处理)|"
    r"\b(?:ci is green|lgtm|non-idempotent state drift)\b)"
)

LIST_PREFIX_RE = re.compile(r"(?m)^\s*\d+[.)]\s+")
ORDINAL_RE = re.compile(r"(?i)(?:第\s*\d+\s*[步条点项节段次个]|\bstep\s+\d+\b)")
UNIT_NUMBER_RE = re.compile(
    r"(?i)(?<![A-Za-z0-9_./-])v?\d+(?:\.\d+)*(?:\s*(?:%|ms|s|kb|mb|gb|tb|px|hz))\b|(?<![A-Za-z0-9_./-])\d+(?:\.\d+)?%"
)
KEY_VALUE_RE = re.compile(r"\b[A-Za-z][A-Za-z0-9_.-]{1,40}=[A-Za-z0-9_./:-]{1,40}\b")
VERSION_RE = re.compile(r"(?<![A-Za-z0-9_./-])v?\d+\.\d+(?:\.\d+)?(?![A-Za-z0-9_./-])")
STATUS_CODE_RE = re.compile(r"(?<![A-Za-z0-9_./-])[45]\d{2}(?![A-Za-z0-9_./-])")


@dataclass(frozen=True)
class Finding:
    code: str
    severity: str
    message: str


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", newline="\n")


def load_text(path_arg: str) -> str:
    if path_arg == "-":
        return sys.stdin.read()
    return Path(path_arg).read_text(encoding="utf-8-sig")


def _clean_anchor(raw: str) -> str:
    return raw.strip().rstrip(".,;:!?。，；：！？")


def _is_concrete_code_anchor(span: str) -> bool:
    text = span.strip()
    if not text or len(text) > 80:
        return False
    if any(ch in text for ch in ("/", "\\", "=", "--", " ")):
        return True
    if re.search(r"\d", text):
        return True
    if re.search(r"\.[a-z0-9]{1,5}\b", text, re.IGNORECASE):
        return True
    if "_" in text or text.startswith("."):
        return True
    return False


def extract_fact_anchors(source: str) -> list[str]:
    """Extract high-precision factual anchors that should survive restatement."""
    anchors: list[str] = []
    seen: set[str] = set()

    def add(raw: str) -> None:
        cleaned = _clean_anchor(raw)
        if not cleaned:
            return
        key = cleaned.lower()
        if key not in seen:
            seen.add(key)
            anchors.append(cleaned)

    text_no_fences = FENCED_BLOCK_RE.sub(" ", source)

    for match in URL_RE.finditer(text_no_fences):
        add(match.group(0))

    for match in CODE_SPAN_RE.finditer(text_no_fences):
        span = match.group(1).strip()
        if _is_concrete_code_anchor(span):
            add(span)

    prose = URL_RE.sub(" ", text_no_fences)
    prose = CODE_SPAN_RE.sub(" ", prose)
    prose = LIST_PREFIX_RE.sub("", prose)
    prose = ORDINAL_RE.sub(" ", prose)

    for match in PATH_RE.finditer(prose):
        add(match.group(0))

    for match in HIDDEN_DOTFILE_RE.finditer(prose):
        add(match.group(0))

    for pattern in (KEY_VALUE_RE, UNIT_NUMBER_RE, VERSION_RE, STATUS_CODE_RE):
        for match in pattern.finditer(prose):
            add(match.group(0))

    return anchors


def anchor_present(anchor: str, target_lower: str, target_compact: str) -> bool:
    needle = anchor.lower()
    if needle in target_lower:
        return True
    needle_compact = re.sub(r"\s+", "", needle)
    if needle_compact and needle_compact in target_compact:
        return True
    return False


def check_overlong_sentences(text_no_code: str) -> list[str]:
    scrubbed = URL_RE.sub(" ", text_no_code)
    scrubbed = CODE_SPAN_RE.sub(" code ", scrubbed)
    scrubbed = PATH_RE.sub(" path ", scrubbed)
    scrubbed = re.sub(r"(?m)^\s*[-*+]\s+", "", scrubbed)

    flagged: list[str] = []
    for raw_line in scrubbed.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        segments = re.split(r"[。！？!?]+|(?<!\d)\.(?!\d)", line)
        for seg in segments:
            piece = seg.strip()
            if not piece:
                continue
            cjk_count = len(re.findall(r"[\u4e00-\u9fff]", piece))
            if cjk_count >= 10:
                non_ws = len(re.sub(r"\s+", "", piece))
                if non_ws > MAX_ZH_SENTENCE_CHARS:
                    flagged.append(piece[:40] + "...")
            else:
                words = re.findall(r"[A-Za-z0-9'-]+", piece)
                if len(words) > MAX_EN_SENTENCE_WORDS:
                    flagged.append(" ".join(words[:12]) + "...")
    return flagged


def audit_restatement(
    restatement: str,
    *,
    source: str | None = None,
    allow_table: bool = False,
    max_expansion_ratio: float = DEFAULT_MAX_EXPANSION_RATIO,
) -> dict[str, object]:
    errors: list[Finding] = []
    warnings: list[Finding] = []
    trimmed = restatement.strip()
    non_ws_len = len(re.sub(r"\s+", "", trimmed))

    if non_ws_len < MIN_RESTATEMENT_CHARS:
        errors.append(
            Finding(
                code="empty_restatement",
                severity="error",
                message="Restatement is empty or too short (< 15 non-whitespace characters).",
            )
        )
        return {
            "ok": False,
            "error_count": len(errors),
            "warning_count": len(warnings),
            "errors": [asdict(item) for item in errors],
            "warnings": [asdict(item) for item in warnings],
            "metrics": {
                "char_count": len(trimmed),
                "heading_count": 0,
                "anchor_count": 0,
                "missing_anchors": [],
                "expansion_ratio": None,
            },
        }

    first_chunk = trimmed.splitlines()[0].strip()
    opening_slice = trimmed[:140]
    if any(
        pat.search(first_chunk) or pat.search(opening_slice)
        for pat in APOLOGY_OR_META_PATTERNS
    ):
        errors.append(
            Finding(
                code="apology_or_meta_preamble",
                severity="error",
                message="Restatement opens with an apology or meta-preamble instead of starting straight with the point.",
            )
        )

    has_large_code_block = any(
        len([ln for ln in block.splitlines() if ln.strip()]) >= 8
        for block in FENCED_BLOCK_RE.findall(trimmed)
    )
    if (
        has_large_code_block
        or DIFF_MARKER_RE.search(trimmed)
        or PREMATURE_EXECUTION_RE.search(trimmed)
    ):
        errors.append(
            Finding(
                code="premature_execution",
                severity="error",
                message="Restatement contains diffs, large code blocks, or claims of edits/commands executed.",
            )
        )

    text_no_code = FENCED_BLOCK_RE.sub("", trimmed)
    heading_count = len(HEADING_RE.findall(text_no_code))
    has_table = bool(TABLE_SEP_RE.search(text_no_code))
    if heading_count > MAX_HEADINGS_ALLOWED or (has_table and not allow_table):
        errors.append(
            Finding(
                code="heavy_ceremony_structure",
                severity="error",
                message=(
                    f"Restatement uses heavy document ceremony (headings={heading_count}, "
                    f"table={has_table}); flatten into plain human sentences."
                ),
            )
        )

    scrubbed_placeholders = CODE_SPAN_RE.sub("", text_no_code)
    if PLACEHOLDER_RE.search(scrubbed_placeholders):
        errors.append(
            Finding(
                code="unresolved_placeholder",
                severity="error",
                message="Restatement contains unresolved placeholder tokens (TODO/TBD/FIXME/{{...}}/<...>).",
            )
        )

    anchors: list[str] = []
    missing_anchors: list[str] = []
    expansion_ratio: float | None = None
    if source and source.strip():
        source_trimmed = source.strip()
        anchors = extract_fact_anchors(source_trimmed)
        target_lower = trimmed.lower()
        target_compact = re.sub(r"\s+", "", target_lower)
        missing_anchors = [
            anchor
            for anchor in anchors
            if not anchor_present(anchor, target_lower, target_compact)
        ]
        if missing_anchors:
            errors.append(
                Finding(
                    code="fact_drop",
                    severity="error",
                    message=(
                        "Restatement dropped exact factual anchor(s) from source: "
                        + ", ".join(missing_anchors)
                    ),
                )
            )
        expansion_ratio = round(len(trimmed) / len(source_trimmed), 3)
        if (
            len(source_trimmed) >= MIN_SOURCE_CHARS_FOR_BLOAT
            and expansion_ratio > max_expansion_ratio
        ):
            warnings.append(
                Finding(
                    code="expansion_bloat",
                    severity="warning",
                    message=(
                        f"Restatement is {expansion_ratio:.2f}x the source length "
                        f"(> {max_expansion_ratio:.2f}x); tighten if clarity does not require the extra length."
                    ),
                )
            )

    bureaucratic_match = BUREAUCRATIC_SHELL_RE.search(scrubbed_placeholders)
    if bureaucratic_match:
        warnings.append(
            Finding(
                code="bureaucratic_or_jargon_shell",
                severity="warning",
                message=(
                    f"Restatement still contains bureaucratic or scaffolding wording: "
                    f"'{bureaucratic_match.group(0)}'."
                ),
            )
        )

    long_sentences = check_overlong_sentences(text_no_code)
    if long_sentences:
        warnings.append(
            Finding(
                code="overlong_sentence",
                severity="warning",
                message=(
                    f"Detected {len(long_sentences)} overlong sentence(s) "
                    f"(e.g. '{long_sentences[0]}'); split into shorter one-thought sentences."
                ),
            )
        )

    return {
        "ok": len(errors) == 0,
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": [asdict(item) for item in errors],
        "warnings": [asdict(item) for item in warnings],
        "metrics": {
            "char_count": len(trimmed),
            "heading_count": heading_count,
            "anchor_count": len(anchors),
            "missing_anchors": missing_anchors,
            "expansion_ratio": expansion_ratio,
        },
    }


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Deterministically audit a bro plain-language restatement for zero preamble, "
            "flat structure, zero execution, and factual anchor preservation."
        )
    )
    parser.add_argument(
        "path",
        help="Path to the restatement text file, or '-' to read UTF-8 from stdin.",
    )
    parser.add_argument(
        "--source",
        default=None,
        help="Optional original dense message or pasted text for factual-anchor preservation checks.",
    )
    parser.add_argument(
        "--source-file",
        default=None,
        help="Optional file containing the original dense message or pasted text.",
    )
    parser.add_argument(
        "--allow-table",
        action="store_true",
        help="Allow a Markdown table when the original compared multiple options side by side.",
    )
    parser.add_argument(
        "--max-expansion-ratio",
        type=float,
        default=DEFAULT_MAX_EXPANSION_RATIO,
        help="Warn if restatement exceeds this multiple of source length (for sources >= 120 chars).",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    configure_stdio()
    args = parse_args(argv)
    restatement = load_text(args.path)
    source_text = args.source
    if args.source_file:
        source_text = Path(args.source_file).read_text(encoding="utf-8-sig")

    result = audit_restatement(
        restatement,
        source=source_text,
        allow_table=args.allow_table,
        max_expansion_ratio=args.max_expansion_ratio,
    )

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        metrics = result["metrics"]
        print(
            f"[{status}] errors={result['error_count']} warnings={result['warning_count']} "
            f"chars={metrics['char_count']} headings={metrics['heading_count']} "
            f"anchors={metrics['anchor_count']} missing={len(metrics['missing_anchors'])}"
        )
        for item in result["errors"]:
            print(f"  ERROR [{item['code']}]: {item['message']}")
        for item in result["warnings"]:
            print(f"  WARN  [{item['code']}]: {item['message']}")

    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
