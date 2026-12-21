#!/usr/bin/env python3
"""Deterministic offline audit script for reframe skill outputs."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence


MIN_OUTPUT_CHARS = 80
DEFAULT_MIN_TERMS = 8
DEFAULT_MAX_TERMS = 12
DEFAULT_MIN_FIELDS = 2
DEFAULT_MAX_FIELDS = 3
DEFAULT_MIN_ADOPTED_TERMS = 3

HEADING_RE = re.compile(r"^(#{2,3})\s+(.+?)\s*$")
BOLD_SECTION_RE = re.compile(r"^\*\*([^*]{2,80})\*\*[:：]?\s*$")

SECTION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "disambiguation",
        re.compile(
            r"(?i)(?:消歧|候选问题|多义|歧义|\bdisambiguat|\bcandidate\s+problems?\b)"
        ),
    ),
    (
        "vocabulary",
        re.compile(
            r"(?i)(?:专家术语|核心术语|专业术语|领域术语|术语表|关键术语|"
            r"\bexpert\s+(?:terms|vocabulary|words)\b|\bdomain\s+(?:terms|vocabulary)\b|\branked\s+terms\b)"
        ),
    ),
    (
        "neighboring",
        re.compile(
            r"(?i)(?:邻近领域|跨领域|跨界|同构借词|同构领域|"
            r"\bneighboring\s+fields?\b|\badjacent\s+fields?\b|\bcross-?domain\b|\bborrowed\s+terms\b)"
        ),
    ),
    (
        "omissions",
        re.compile(
            r"(?i)(?:盲区|未提及|未提到|遗漏|漏掉|忽略|"
            r"\bomitted\b|\bdidn'?t\s+mention\b|\bwhat\s+you\s+(?:missed|didn'?t\s+mention)\b|\bblind\s+spots?\b)"
        ),
    ),
    (
        "rewrite",
        re.compile(
            r"(?i)(?:重写|新描述|改写后|"
            r"\brewritten\s+(?:description|brief|prompt)\b|\breframed\s+(?:description|brief)\b|\brewrite\b)"
        ),
    ),
)

TOP_LEVEL_ITEM_RE = re.compile(r"^(?:(\d+)[.)]\s+|###\s+\d*[.)]?\s*)(.+)$")
TOP_LEVEL_BOLD_BULLET_RE = re.compile(r"^[-*]\s+(\*\*[^*]+\*\*.*)$")

MAPS_TO_RE = re.compile(
    r"(?i)(?:对应|映射|原描述|原话|你说的|所指|"
    r"\bmaps?\s+to\b|\bnames?\s+(?:the\s+)?part\b|\bpart\s+of\s+(?:your|their)\b)"
)
ASK_AGENT_RE = re.compile(
    r"(?i)(?:可向|向\s*agent|向代理|编码代理|提的要求|提问|指令|prompt|"
    r"\blets?\s+you\s+ask\b|\bask\s+an\s+agent\b|\bwhat\s+it\s+lets\b)"
)
URL_RE = re.compile(r"https?://[^\s)>\]\"']+")
OFFLINE_MARKER_RE = re.compile(r"\[unverified-offline:\s*[^\]\n]{2,}\]")

ANALOGY_BREAK_RE = re.compile(
    r"(?i)(?:失效|断裂|不适用|局限|行不通|破产|不成立|界限|"
    r"\banalogy\s+breaks?\b|\bwhere\s+(?:the\s+analogy|it)\s+breaks?\b|\bbreaks?\s+down\b|\bdoes\s+not\s+carry\b)"
)
CARRIES_OVER_RE = re.compile(
    r"(?i)(?:可迁移|迁移|共通|适用之处|相通|\bcarries?\s+over\b|\btransfers?\b|\bwhat\s+applies\b)"
)
RETURNING_TERMS_RE = re.compile(
    r"(?i)(?:带回|引入|借回|回收术语|术语|\bterms?\s+(?:that\s+)?come\s+back\b|\breturning\s+terms?\b|\bborrowed\s+terms?\b)"
)

DISCRIMINATING_SIGN_RE = re.compile(
    r"(?i)(?:区分信号|区分特征|判断信号|鉴别|迹象|\bdiscriminating\s+sign\b|\bsign\s+that\b|\btell\s+it\s+apart\b)"
)
SELECTION_RATIONALE_RE = re.compile(
    r"(?i)(?:选定|本次选择|最可能|优先选|选择理由|因为|\bpicked\b|\bselected\b|\bmost\s+likely\b|\bwhy\s+i\s+picked\b)"
)

FENCED_BLOCK_RE = re.compile(r"```([a-zA-Z0-9_-]*)[ \t]*\n(.*?)```", re.DOTALL)
PROSE_FENCE_LANGS = frozenset({"", "text", "txt", "markdown", "md", "prompt", "quote"})
DIFF_MARKER_RE = re.compile(r"(?m)^(?:diff --git |@@ -\d+|--- a/|\+\+\+ b/)")
PREMATURE_EXECUTION_RE = re.compile(
    r"(?i)(?:我已(?:经)?(?:修改|改好|更新|创建|提交|实现|写入)|已为你(?:修改|创建|更新|写入)|"
    r"已(?:更新|写入|创建)\s*`?(?:GLOSSARY\.md|CONTEXT\.md|docs/adr)|"
    r"接下来我直接开始(?:修改|改代码|实施)|"
    r"\bi\s+have\s+(?:updated|edited|implemented|created|modified|committed|written)\b|"
    r"\blet\s+me\s+go\s+ahead\s+and\s+(?:edit|implement|write|modify|apply)\b)"
)

PLACEHOLDER_TOKEN_RE = re.compile(
    r"(?:\b(?:TODO|TBD|FIXME)\b|\{\{[^{}\n]+\}\}|<placeholder>|\[(?:link|url|insert\s+link)\])",
    re.IGNORECASE,
)
EMPTY_MD_LINK_RE = re.compile(r"\[[^\]\n]+\]\(\s*#?\s*\)")
FAKE_URL_RE = re.compile(
    r"(?i)https?://(?:(?:www\.)?example\.(?:com|org|net)|localhost(?::\d+)?|your-?link|placeholder\.)",
)
CODE_SPAN_RE = re.compile(r"`[^`\n]+`")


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


def classify_heading(title: str) -> str | None:
    cleaned = re.sub(r"^\d+[.)]\s*", "", title.strip())
    for key, pattern in SECTION_PATTERNS:
        if pattern.search(cleaned):
            return key
    return None


def split_sections(text: str) -> dict[str, str]:
    buckets: dict[str, list[str]] = {}
    current_key: str | None = None
    in_fence = False

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            if current_key:
                buckets.setdefault(current_key, []).append(line)
            continue

        if not in_fence:
            matched_title: str | None = None
            h_match = HEADING_RE.match(stripped)
            if h_match:
                matched_title = h_match.group(2)
            else:
                b_match = BOLD_SECTION_RE.match(stripped)
                if b_match:
                    matched_title = b_match.group(1)

            if matched_title is not None:
                key = classify_heading(matched_title)
                if key is not None:
                    current_key = key
                    buckets.setdefault(current_key, [])
                    continue
                if h_match and h_match.group(1) == "##":
                    current_key = None
                    continue

        if current_key:
            buckets.setdefault(current_key, []).append(line)

    return {key: "\n".join(lines).strip() for key, lines in buckets.items()}


def extract_top_level_items(section_text: str) -> list[str]:
    if not section_text.strip():
        return []

    items: list[list[str]] = []
    in_fence = False
    for line in section_text.splitlines():
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            if items:
                items[-1].append(line)
            continue

        if not in_fence:
            is_indented = bool(line) and line[0].isspace()
            if not is_indented and (
                TOP_LEVEL_ITEM_RE.match(line) or TOP_LEVEL_BOLD_BULLET_RE.match(line)
            ):
                items.append([line])
                continue

        if items:
            items[-1].append(line)

    return ["\n".join(chunk).strip() for chunk in items if any(ln.strip() for ln in chunk)]


def extract_term_aliases(item_text: str) -> list[str]:
    first_line = item_text.splitlines()[0]
    first_line = re.sub(r"^(?:\d+[.)]|###\s*\d*[.)]?|[-*])\s*", "", first_line).strip()
    head = re.split(r"\s+[—–-]{1,2}\s+|[:：](?!//)", first_line, maxsplit=1)[0]

    candidates: list[str] = []
    for raw in re.findall(r"`([^`\n]{2,80})`", head):
        candidates.append(raw.strip())
    for raw in re.findall(r"\*\*([^*\n]{2,80})\*\*", head):
        candidates.append(raw.strip())
    if not candidates and head.strip():
        candidates.append(head.strip())

    aliases: list[str] = []
    seen: set[str] = set()
    for raw in candidates:
        parts = re.split(r"\s*/\s*|[（(]|[）)]", raw)
        for part in parts:
            cleaned = part.strip(" `*_\"'“”‘’")
            if len(cleaned) < 2:
                continue
            key = cleaned.lower()
            if key not in seen:
                seen.add(key)
                aliases.append(cleaned)
    return aliases


def term_present_in_text(alias: str, text: str) -> bool:
    if re.search(r"[\u4e00-\u9fff]", alias):
        return alias.lower() in text.lower()
    pattern = re.compile(r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])", re.IGNORECASE)
    return bool(pattern.search(text))


def check_placeholders_and_links(text: str, *, offline: bool) -> list[Finding]:
    findings: list[Finding] = []
    scrubbed = CODE_SPAN_RE.sub("", FENCED_BLOCK_RE.sub("", text))

    if PLACEHOLDER_TOKEN_RE.search(scrubbed) or EMPTY_MD_LINK_RE.search(scrubbed):
        findings.append(
            Finding(
                code="unverified_or_placeholder_link",
                severity="error",
                message="Output contains unresolved placeholders (TODO/TBD/FIXME/{{...}}/[link]) or empty Markdown links.",
            )
        )

    fake_urls = FAKE_URL_RE.findall(text)
    if fake_urls:
        findings.append(
            Finding(
                code="unverified_or_placeholder_link",
                severity="error",
                message=f"Output contains placeholder/example URL(s): {', '.join(sorted(set(fake_urls))[:3])}.",
            )
        )

    for marker in OFFLINE_MARKER_RE.findall(text):
        if URL_RE.search(marker):
            findings.append(
                Finding(
                    code="fabricated_offline_url",
                    severity="error",
                    message="An [unverified-offline: ...] marker must not embed an unverified URL.",
                )
            )
            break

    if offline and URL_RE.search(text):
        findings.append(
            Finding(
                code="fabricated_offline_url",
                severity="error",
                message="Offline audit mode forbids unverified http(s) URLs; use [unverified-offline: <source>] markers instead.",
            )
        )

    return findings


def audit_reframe(
    output_text: str,
    *,
    ambiguous: bool = False,
    offline: bool = False,
    min_terms: int = DEFAULT_MIN_TERMS,
    max_terms: int = DEFAULT_MAX_TERMS,
    min_fields: int = DEFAULT_MIN_FIELDS,
    max_fields: int = DEFAULT_MAX_FIELDS,
) -> dict[str, object]:
    errors: list[Finding] = []
    warnings: list[Finding] = []
    trimmed = output_text.strip()
    non_ws_len = len(re.sub(r"\s+", "", trimmed))

    if non_ws_len < MIN_OUTPUT_CHARS:
        errors.append(
            Finding(
                code="empty_output",
                severity="error",
                message=f"Output is empty or too short (< {MIN_OUTPUT_CHARS} non-whitespace characters).",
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
                "term_count": 0,
                "neighboring_field_count": 0,
                "adopted_term_count": 0,
                "url_count": 0,
                "offline_marker_count": 0,
            },
        }

    sections = split_sections(trimmed)

    # 1. Optional mandatory disambiguation check
    if ambiguous:
        disambig = sections.get("disambiguation", "")
        disambig_items = extract_top_level_items(disambig)
        if (
            not disambig
            or len(disambig_items) < 2
            or not DISCRIMINATING_SIGN_RE.search(disambig)
            or not SELECTION_RATIONALE_RE.search(disambig)
        ):
            errors.append(
                Finding(
                    code="missing_disambiguation",
                    severity="error",
                    message=(
                        "Ambiguous brief requires a disambiguation section with 2-3 candidate problems, "
                        "discriminating signs, and a rationale for the picked interpretation."
                    ),
                )
            )

    # 2. Expert vocabulary section
    vocab_text = sections.get("vocabulary", "")
    vocab_items = extract_top_level_items(vocab_text)
    term_alias_groups: list[list[str]] = []

    if not vocab_text:
        errors.append(
            Finding(
                code="missing_vocabulary_section",
                severity="error",
                message="Missing ranked expert vocabulary section (8-12 terms).",
            )
        )
    else:
        if not (min_terms <= len(vocab_items) <= max_terms):
            errors.append(
                Finding(
                    code="term_count_out_of_range",
                    severity="error",
                    message=(
                        f"Found {len(vocab_items)} expert terms; expected {min_terms} to {max_terms} "
                        "ranked by how much each changes what gets built."
                    ),
                )
            )

        incomplete_indices: list[int] = []
        missing_evidence_indices: list[int] = []
        for idx, item in enumerate(vocab_items, 1):
            term_alias_groups.append(extract_term_aliases(item))
            has_map = bool(MAPS_TO_RE.search(item))
            has_ask = bool(ASK_AGENT_RE.search(item))
            has_evidence = bool(URL_RE.search(item) or OFFLINE_MARKER_RE.search(item))
            if not (has_map and has_ask):
                incomplete_indices.append(idx)
            if not has_evidence:
                missing_evidence_indices.append(idx)

        if incomplete_indices:
            errors.append(
                Finding(
                    code="incomplete_term_entries",
                    severity="error",
                    message=(
                        "Term item(s) missing description mapping or agent-ask guidance: "
                        + ", ".join(f"#{i}" for i in incomplete_indices[:6])
                    ),
                )
            )
        if missing_evidence_indices:
            errors.append(
                Finding(
                    code="missing_term_evidence",
                    severity="error",
                    message=(
                        "Term item(s) missing verified URL or honest [unverified-offline: ...] anchor: "
                        + ", ".join(f"#{i}" for i in missing_evidence_indices[:6])
                    ),
                )
            )

    # 3. Neighboring fields section
    neighbor_text = sections.get("neighboring", "")
    neighbor_items = extract_top_level_items(neighbor_text)
    if not neighbor_text:
        errors.append(
            Finding(
                code="missing_neighboring_fields",
                severity="error",
                message="Missing neighboring fields section (2-3 isomorphic fields).",
            )
        )
    else:
        if not (min_fields <= len(neighbor_items) <= max_fields):
            errors.append(
                Finding(
                    code="neighboring_field_count_out_of_range",
                    severity="error",
                    message=(
                        f"Found {len(neighbor_items)} neighboring fields; expected {min_fields} to {max_fields}."
                    ),
                )
            )
        missing_breaks = [
            idx for idx, item in enumerate(neighbor_items, 1) if not ANALOGY_BREAK_RE.search(item)
        ]
        if (neighbor_items and missing_breaks) or (not neighbor_items and not ANALOGY_BREAK_RE.search(neighbor_text)):
            errors.append(
                Finding(
                    code="missing_analogy_breaks",
                    severity="error",
                    message=(
                        "Neighboring field(s) must explicitly state where the analogy breaks"
                        + (
                            f" (missing in: {', '.join(f'#{i}' for i in missing_breaks)})."
                            if missing_breaks
                            else "."
                        )
                    ),
                )
            )
        if not CARRIES_OVER_RE.search(neighbor_text) or not RETURNING_TERMS_RE.search(neighbor_text):
            warnings.append(
                Finding(
                    code="incomplete_neighboring_fields",
                    severity="warning",
                    message="Neighboring fields should explicitly note both what carries over and which terms come back.",
                )
            )

    # 4. Omissions section
    omissions_text = sections.get("omissions", "")
    if len(re.sub(r"\s+", "", omissions_text)) < 15:
        errors.append(
            Finding(
                code="missing_omissions",
                severity="error",
                message="Missing omitted-concerns section (what the user didn't mention but should care about).",
            )
        )

    # 5. Rewritten description + term adoption check
    rewrite_text = sections.get("rewrite", "")
    adopted_count = 0
    if len(re.sub(r"\s+", "", rewrite_text)) < 25:
        errors.append(
            Finding(
                code="missing_rewrite",
                severity="error",
                message="Missing rewritten description adopting the newly introduced vocabulary.",
            )
        )
    elif term_alias_groups:
        for aliases in term_alias_groups:
            if any(term_present_in_text(alias, rewrite_text) for alias in aliases):
                adopted_count += 1
        if adopted_count == 0:
            errors.append(
                Finding(
                    code="rewrite_term_adoption_low",
                    severity="error",
                    message="Rewritten description does not adopt any of the expert terms introduced above.",
                )
            )
        elif adopted_count < min(DEFAULT_MIN_ADOPTED_TERMS, len(term_alias_groups)):
            warnings.append(
                Finding(
                    code="rewrite_term_adoption_low",
                    severity="warning",
                    message=(
                        f"Rewritten description adopts only {adopted_count} introduced term(s); "
                        f"aim for at least {DEFAULT_MIN_ADOPTED_TERMS} high-leverage terms."
                    ),
                )
            )

    # 6. Placeholder & link hygiene
    errors.extend(check_placeholders_and_links(trimmed, offline=offline))

    # 7. Reframe-not-Build guard
    has_code_implementation_block = any(
        lang.lower() not in PROSE_FENCE_LANGS
        and len([ln for ln in body.splitlines() if ln.strip()]) >= 8
        for lang, body in FENCED_BLOCK_RE.findall(trimmed)
    )
    if (
        has_code_implementation_block
        or DIFF_MARKER_RE.search(trimmed)
        or PREMATURE_EXECUTION_RE.search(trimmed)
    ):
        errors.append(
            Finding(
                code="premature_execution",
                severity="error",
                message=(
                    "Output contains diffs, large implementation code blocks, or claims of modifying files/GLOSSARY; "
                    "reframe must hard-stop read-only."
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
            "term_count": len(vocab_items),
            "neighboring_field_count": len(neighbor_items),
            "adopted_term_count": adopted_count,
            "url_count": len(URL_RE.findall(trimmed)),
            "offline_marker_count": len(OFFLINE_MARKER_RE.findall(trimmed)),
        },
    }


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Deterministically audit a reframe output for structure, leverage-ranked vocabulary, "
            "neighboring-field analogy breaks, citation/offline hygiene, term adoption in rewrite, "
            "and read-only hard stop."
        )
    )
    parser.add_argument(
        "path",
        help="Path to the reframe Markdown output, or '-' to read UTF-8 from stdin.",
    )
    parser.add_argument(
        "--ambiguous",
        action="store_true",
        help="Require a disambiguation section with 2-3 candidate problems, discriminating signs, and selection rationale.",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Enforce offline mode: fail if unverified http(s) URLs appear instead of [unverified-offline: ...] markers.",
    )
    parser.add_argument(
        "--min-terms",
        type=int,
        default=DEFAULT_MIN_TERMS,
        help=f"Minimum expert terms expected (default: {DEFAULT_MIN_TERMS}).",
    )
    parser.add_argument(
        "--max-terms",
        type=int,
        default=DEFAULT_MAX_TERMS,
        help=f"Maximum expert terms expected (default: {DEFAULT_MAX_TERMS}).",
    )
    parser.add_argument(
        "--min-fields",
        type=int,
        default=DEFAULT_MIN_FIELDS,
        help=f"Minimum neighboring fields expected (default: {DEFAULT_MIN_FIELDS}).",
    )
    parser.add_argument(
        "--max-fields",
        type=int,
        default=DEFAULT_MAX_FIELDS,
        help=f"Maximum neighboring fields expected (default: {DEFAULT_MAX_FIELDS}).",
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
    output_text = load_text(args.path)
    result = audit_reframe(
        output_text,
        ambiguous=args.ambiguous,
        offline=args.offline,
        min_terms=args.min_terms,
        max_terms=args.max_terms,
        min_fields=args.min_fields,
        max_fields=args.max_fields,
    )

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        metrics = result["metrics"]
        print(
            f"[{status}] errors={result['error_count']} warnings={result['warning_count']} "
            f"terms={metrics['term_count']} fields={metrics['neighboring_field_count']} "
            f"adopted={metrics['adopted_term_count']} urls={metrics['url_count']} "
            f"offline_markers={metrics['offline_marker_count']}"
        )
        for item in result["errors"]:
            print(f"  ERROR [{item['code']}]: {item['message']}")
        for item in result["warnings"]:
            print(f"  WARN  [{item['code']}]: {item['message']}")

    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
