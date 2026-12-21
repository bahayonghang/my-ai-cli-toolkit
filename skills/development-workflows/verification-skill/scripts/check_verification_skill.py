#!/usr/bin/env python3
"""Offline deterministic auditor for generated project-local verification skills."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence

FRONTMATTER_RE = re.compile(r"^---[ \t]*\n(.*?)\n---[ \t]*(?:\n|$)", re.DOTALL)
HEADING_RE = re.compile(r"^(#{1,6})[ \t]+(.+?)[ \t]*#*[ \t]*$", re.MULTILINE)
MD_LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#?\s]+)(?:#[^)\s]+)?\)")
SCRIPT_REF_RE = re.compile(r"(?:^|[\s`\"'(])(?:\./)?(scripts/[A-Za-z0-9._/-]+\.[A-Za-z0-9]+)")
HEX_SHA_RE = re.compile(r"\b[0-9a-f]{7,40}\b", re.IGNORECASE)

PLACEHOLDER_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("<app>", re.compile(r"<app>", re.IGNORECASE)),
    ("<area>", re.compile(r"<area>", re.IGNORECASE)),
    ("<harness>", re.compile(r"<harness>", re.IGNORECASE)),
    ("<command>", re.compile(r"<command>", re.IGNORECASE)),
    ("<url>", re.compile(r"<url>", re.IGNORECASE)),
    ("<port>", re.compile(r"<port>", re.IGNORECASE)),
    ("<sha>", re.compile(r"<sha>", re.IGNORECASE)),
    ("TODO/TBD/FIXME", re.compile(r"\b(?:TODO|TBD|FIXME)\b")),
    ("example.com", re.compile(r"https?://(?:www\.)?example\.(?:com|org|net)\b", re.IGNORECASE)),
)

UNSAFE_KILL_RE = re.compile(
    r"(?:\bpkill\b|\bkillall\b|\btaskkill\s+/im\b|\bStop-Process\s+-Name\b)",
    re.IGNORECASE,
)
NEGATION_RE = re.compile(
    r"(?:\bnever\b|\bdo\s+not\b|\bdon't\b|\bavoid\b|\bforbid\w*\b|\bprohibit\w*\b|禁止|严禁|绝不|不要|切勿)",
    re.IGNORECASE,
)

BEHAVIORAL_SECTIONS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("launch", re.compile(r"(?:\blaunch\b|启动)", re.IGNORECASE)),
    ("doctor", re.compile(r"(?:\bdoctor\b|健康检查|诊断)", re.IGNORECASE)),
    ("drive", re.compile(r"(?:\bdrive\b|驱动)", re.IGNORECASE)),
    ("evidence", re.compile(r"(?:\bevidence\b|\bproof\b|证据)", re.IGNORECASE)),
    ("cleanup", re.compile(r"(?:\bcleanup\b|\bteardown\b|清理|回收)", re.IGNORECASE)),
    ("helpers", re.compile(r"(?:\bhelpers?\b|\bscripts?\b|辅助脚本)", re.IGNORECASE)),
)

FORMAL_SIGNAL_RE = re.compile(
    r"(?:sync[_ -]?commit|tla\+|\btlc\b|\bkani\b|\bcbmc\b|\blean\s*4\b|\bz3\b|\bdafny\b|"
    r"invariant|formal\s+verification|model\s+check|形式化|不变量|模型检测)",
    re.IGNORECASE,
)
SYNC_COMMIT_LABEL_RE = re.compile(r"(?:sync[_ -]?commit|同步\s*commit|同步提交)", re.IGNORECASE)
SCOPE_BOUNDS_RE = re.compile(
    r"(?:\bbounds?\b|\bassumptions?\b|\bnot\s+cover\w*\b|\bout\s+of\s+scope\b|\bscope\b|界限|假设|未覆盖|边界)",
    re.IGNORECASE,
)
ABLE_TO_FAIL_RE = re.compile(
    r"(?:able\s+to\s+fail|scratch\s+(?:break|change)|broken\s+variant|\bmutation\b|变异|临时破坏|注入破坏|必须能失败)",
    re.IGNORECASE,
)
BUG_VS_MODEL_RE = re.compile(
    r"(?:model(?:ing)?\s+error|real\s+bug|false\s+positive|replay\s+the\s+counterexample|建模误差|模型错误|真实\s*bug|真实缺陷)",
    re.IGNORECASE,
)
COVERAGE_RECORD_RE = re.compile(
    r"(?:covered\s+(?:files?|code|functions?)|coverage\s+record|覆盖文件|覆盖代码|覆盖范围)",
    re.IGNORECASE,
)
CODE_PATH_RE = re.compile(
    r"`[A-Za-z0-9_./-]+\.(?:py|ts|tsx|js|jsx|rs|go|c|cc|cpp|h|hpp|java|kt|rb|cs|tla|lean|sh|ps1|yaml|yml|json|toml)`"
)


@dataclass(frozen=True)
class Finding:
    code: str
    severity: str
    path: str
    message: str


def configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", newline="\n")


def parse_frontmatter_simple(content: str) -> tuple[dict[str, str], str, str | None]:
    normalized = content.replace("\r\n", "\n").replace("\r", "\n")
    if not normalized.startswith("---"):
        return {}, normalized, "Missing YAML frontmatter"
    match = FRONTMATTER_RE.match(normalized)
    if not match:
        return {}, normalized, "Invalid YAML frontmatter delimiters"

    raw = match.group(1)
    body = normalized[match.end() :]
    fields: dict[str, str] = {}
    lines = raw.splitlines()
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if not line.strip() or line.lstrip().startswith("#"):
            idx += 1
            continue
        m = re.match(r"^([A-Za-z0-9_-]+)[ \t]*:[ \t]*(.*)$", line)
        if not m:
            idx += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if val in {"|", ">", "|-", ">-"}:
            block: list[str] = []
            idx += 1
            while idx < len(lines) and (lines[idx].startswith(" ") or lines[idx].startswith("\t") or not lines[idx].strip()):
                block.append(lines[idx].strip())
                idx += 1
            fields[key] = " ".join(part for part in block if part).strip()
            continue
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        fields[key] = val
        idx += 1
    return fields, body, None


def extract_headings(markdown_text: str) -> list[tuple[int, str, int]]:
    headings: list[tuple[int, str, int]] = []
    in_fence = False
    offset = 0
    for line in markdown_text.splitlines(keepends=True):
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
        elif not in_fence:
            m = HEADING_RE.match(line.rstrip("\r\n"))
            if m:
                headings.append((len(m.group(1)), m.group(2).strip(), offset))
        offset += len(line)
    return headings


def scan_placeholders_and_unsafe_kills(rel_path: str, text: str) -> list[Finding]:
    findings: list[Finding] = []
    for line_no, line in enumerate(text.splitlines(), start=1):
        for label, pattern in PLACEHOLDER_PATTERNS:
            if pattern.search(line):
                findings.append(
                    Finding(
                        code="placeholder_found",
                        severity="error",
                        path=f"{rel_path}:{line_no}",
                        message=f"Unreplaced placeholder {label} found; generated skills must use real repo values.",
                    )
                )
        if UNSAFE_KILL_RE.search(line) and not NEGATION_RE.search(line):
            findings.append(
                Finding(
                    code="unsafe_process_name_kill",
                    severity="error",
                    path=f"{rel_path}:{line_no}",
                    message="Unsafe process-name kill command detected; kill only PIDs/instances started by this run.",
                )
            )
    return findings


def detect_track(skill_dir: Path, body: str, headings: list[tuple[int, str, int]]) -> str | None:
    if (skill_dir / "features").is_dir():
        return "behavioral"
    heading_titles = [title for _, title, _ in headings]
    behavioral_hits = sum(
        1 for _, pat in BEHAVIORAL_SECTIONS if any(pat.search(title) for title in heading_titles)
    )
    formal_hits = len(FORMAL_SIGNAL_RE.findall(body))
    if behavioral_hits >= 4 and formal_hits < 3:
        return "behavioral"
    if formal_hits >= 2 and behavioral_hits < 4:
        return "formal"
    if behavioral_hits >= 4:
        return "behavioral"
    return None


def audit_behavioral(skill_dir: Path, body: str, headings: list[tuple[int, str, int]]) -> list[Finding]:
    findings: list[Finding] = []
    heading_titles = [title for level, title, _ in headings if level in (2, 3)]
    for key, pattern in BEHAVIORAL_SECTIONS:
        if not any(pattern.search(title) for title in heading_titles):
            findings.append(
                Finding(
                    code=f"missing_section_{key}",
                    severity="error",
                    path="SKILL.md",
                    message=f"Behavioral verification skill missing required section '{key}'.",
                )
            )

    for ref in sorted(set(SCRIPT_REF_RE.findall(body))):
        target = skill_dir / ref
        if not target.is_file():
            findings.append(
                Finding(
                    code="missing_helper_script",
                    severity="error",
                    path="SKILL.md",
                    message=f"Referenced helper script '{ref}' does not exist inside generated skill directory.",
                )
            )

    features_dir = skill_dir / "features"
    readme_path = features_dir / "README.md"
    if not features_dir.is_dir() or not readme_path.is_file():
        findings.append(
            Finding(
                code="missing_feature_map_readme",
                severity="error",
                path="features/README.md",
                message="Behavioral verification skill must include features/README.md.",
            )
        )
        return findings

    readme_text = readme_path.read_text(encoding="utf-8-sig")
    findings.extend(scan_placeholders_and_unsafe_kills("features/README.md", readme_text))

    actual_features = sorted(
        p.name for p in features_dir.glob("*.md") if p.is_file() and p.name.lower() != "readme.md"
    )
    if not actual_features:
        findings.append(
            Finding(
                code="empty_feature_map",
                severity="error",
                path="features/",
                message="Feature map must seed at least one user-facing feature file alongside features/README.md.",
            )
        )
        return findings

    linked_targets: set[str] = set()
    for raw_link in MD_LINK_RE.findall(readme_text):
        if raw_link.startswith(("http://", "https://", "mailto:")):
            continue
        resolved = (features_dir / raw_link).resolve()
        if not resolved.is_file():
            findings.append(
                Finding(
                    code="broken_feature_link",
                    severity="error",
                    path="features/README.md",
                    message=f"Broken feature map link '{raw_link}'.",
                )
            )
        elif resolved.parent == features_dir.resolve() and resolved.name.lower() != "readme.md":
            linked_targets.add(resolved.name)

    for feature_name in actual_features:
        if feature_name not in linked_targets:
            findings.append(
                Finding(
                    code="orphan_feature_file",
                    severity="error",
                    path=f"features/{feature_name}",
                    message=f"Feature file '{feature_name}' is not indexed in features/README.md.",
                )
            )

    for feature_name in actual_features:
        rel = f"features/{feature_name}"
        text = (features_dir / feature_name).read_text(encoding="utf-8-sig")
        findings.extend(scan_placeholders_and_unsafe_kills(rel, text))
        f_headings = extract_headings(text)
        h1s = [title for level, title, _ in f_headings if level == 1]
        h2s = [(title, pos) for level, title, pos in f_headings if level == 2]
        if not h1s:
            findings.append(
                Finding(
                    code="feature_missing_h1",
                    severity="error",
                    path=rel,
                    message="Feature file must start with an H1 title.",
                )
            )
        if len(h2s) != 4:
            findings.append(
                Finding(
                    code="feature_h2_count_invalid",
                    severity="error",
                    path=rel,
                    message=f"Feature file must have exactly 4 H2 sections (found {len(h2s)}).",
                )
            )
        else:
            expected_checks = [
                (0, "Sub-features", lambda t: t.lower() == "sub-features"),
                (1, "How to get to it (user POV)", lambda t: t.lower().startswith("how to get to it")),
                (2, "Driving it with <harness>", lambda t: t.lower().startswith("driving it with ") and "<" not in t),
                (3, "Gotchas", lambda t: t.lower() == "gotchas"),
            ]
            for idx, expected_label, predicate in expected_checks:
                actual_title = h2s[idx][0]
                if not predicate(actual_title):
                    findings.append(
                        Finding(
                            code="feature_h2_order_mismatch",
                            severity="error",
                            path=rel,
                            message=f"H2 #{idx + 1} expected '{expected_label}', got '{actual_title}'.",
                        )
                    )
            driving_start = h2s[2][1]
            gotchas_start = h2s[3][1]
            driving_slice = text[driving_start:gotchas_start]
            if "preconditions:" not in driving_slice.lower():
                findings.append(
                    Finding(
                        code="feature_missing_preconditions",
                        severity="error",
                        path=rel,
                        message="Driving section must start with explicit 'Preconditions:'.",
                    )
                )

    return findings


def audit_formal(body: str) -> list[Finding]:
    findings: list[Finding] = []
    if not (COVERAGE_RECORD_RE.search(body) and CODE_PATH_RE.search(body)):
        findings.append(
            Finding(
                code="missing_coverage_record",
                severity="error",
                path="SKILL.md",
                message="Formal verification skill must list covered repository files/functions with concrete paths.",
            )
        )

    has_sync_sha = False
    for line in body.splitlines():
        if SYNC_COMMIT_LABEL_RE.search(line) and HEX_SHA_RE.search(line):
            has_sync_sha = True
            break
    if not has_sync_sha:
        findings.append(
            Finding(
                code="missing_sync_commit",
                severity="error",
                path="SKILL.md",
                message="Formal verification skill must record sync_commit with a concrete Git commit SHA.",
            )
        )

    if not SCOPE_BOUNDS_RE.search(body):
        findings.append(
            Finding(
                code="missing_scope_bounds",
                severity="error",
                path="SKILL.md",
                message="Formal verification skill must explicitly state verification bounds, assumptions, and uncovered scope.",
            )
        )

    if not ABLE_TO_FAIL_RE.search(body):
        findings.append(
            Finding(
                code="missing_able_to_fail",
                severity="error",
                path="SKILL.md",
                message="Formal verification skill must document mutation / scratch-break self-proof ('able to fail').",
            )
        )

    if not BUG_VS_MODEL_RE.search(body):
        findings.append(
            Finding(
                code="missing_bug_vs_model_triage",
                severity="error",
                path="SKILL.md",
                message="Formal verification skill must explain how to distinguish a real code bug from a modeling error.",
            )
        )

    if "```" not in body:
        findings.append(
            Finding(
                code="missing_rerun_command",
                severity="error",
                path="SKILL.md",
                message="Formal verification skill must include an explicit fenced rerun command.",
            )
        )

    return findings


def audit_skill_dir(skill_dir: Path, *, track: str = "auto") -> dict[str, object]:
    findings: list[Finding] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        findings.append(
            Finding(
                code="missing_skill_md",
                severity="error",
                path="SKILL.md",
                message="Target directory does not contain SKILL.md.",
            )
        )
        return {
            "ok": False,
            "skill_dir": skill_dir.as_posix(),
            "resolved_track": None,
            "findings": [asdict(f) for f in findings],
        }

    # Root isolation: no second SKILL.md anywhere under skill_dir
    for dirpath, _dirnames, filenames in os.walk(skill_dir, followlinks=False):
        current = Path(dirpath)
        if current.resolve() != skill_dir.resolve() and "SKILL.md" in filenames:
            rel = (current / "SKILL.md").relative_to(skill_dir).as_posix()
            findings.append(
                Finding(
                    code="nested_skill_md",
                    severity="error",
                    path=rel,
                    message="Nested SKILL.md found; only the package root may contain SKILL.md.",
                )
            )

    content = skill_md.read_text(encoding="utf-8-sig")
    fm, body, fm_err = parse_frontmatter_simple(content)
    if fm_err:
        findings.append(
            Finding(code="invalid_frontmatter", severity="error", path="SKILL.md", message=fm_err)
        )
    else:
        name = fm.get("name", "").strip()
        desc = fm.get("description", "").strip()
        if not name:
            findings.append(
                Finding(code="missing_name", severity="error", path="SKILL.md", message="Frontmatter missing 'name'.")
            )
        elif not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            findings.append(
                Finding(
                    code="invalid_name",
                    severity="error",
                    path="SKILL.md",
                    message=f"Frontmatter name '{name}' must be lowercase kebab-case.",
                )
            )
        if not desc:
            findings.append(
                Finding(
                    code="missing_description",
                    severity="error",
                    path="SKILL.md",
                    message="Frontmatter missing 'description'.",
                )
            )
        elif "<" in desc or ">" in desc:
            findings.append(
                Finding(
                    code="description_angle_brackets",
                    severity="error",
                    path="SKILL.md",
                    message="Frontmatter description must not contain angle brackets.",
                )
            )

    findings.extend(scan_placeholders_and_unsafe_kills("SKILL.md", body))
    headings = extract_headings(body)

    resolved_track = track if track in ("behavioral", "formal") else detect_track(skill_dir, body, headings)
    if resolved_track is None:
        findings.append(
            Finding(
                code="ambiguous_track",
                severity="error",
                path="SKILL.md",
                message="Could not auto-detect verification track; pass --track behavioral or --track formal.",
            )
        )
    elif resolved_track == "behavioral":
        findings.extend(audit_behavioral(skill_dir, body, headings))
    elif resolved_track == "formal":
        findings.extend(audit_formal(body))

    errors = [f for f in findings if f.severity == "error"]
    return {
        "ok": len(errors) == 0,
        "skill_dir": skill_dir.as_posix(),
        "resolved_track": resolved_track,
        "error_count": len(errors),
        "findings": [asdict(f) for f in findings],
    }


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deterministically audit a generated project-local verification skill directory."
    )
    parser.add_argument("skill_dir", help="Path to the generated verify-* skill directory.")
    parser.add_argument(
        "--track",
        choices=("auto", "behavioral", "formal"),
        default="auto",
        help="Verification track to audit (default: auto).",
    )
    parser.add_argument("--json", action="store_true", help="Output structured JSON.")
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    configure_stdio()
    args = parse_args(argv)
    report = audit_skill_dir(Path(args.skill_dir), track=args.track)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if report["ok"] else "FAIL"
        print(f"[{status}] {report['skill_dir']} (track={report['resolved_track']})")
        for item in report["findings"]:
            print(f"  - [{item['severity']}] {item['code']} ({item['path']}): {item['message']}")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
