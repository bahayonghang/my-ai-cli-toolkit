"""Shared test helpers for code-video stdlib unittest suite."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    import yaml  # type: ignore
except Exception:  # pragma: no cover
    yaml = None

SKILL_DIR = Path(__file__).resolve().parents[1]
CLI_PATH = SKILL_DIR / "scripts" / "code_video_cli.py"
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"


def run_cli(
    args: list[str],
    *,
    input_bytes: bytes | None = None,
    cwd: Path | None = None,
) -> subprocess.CompletedProcess[bytes]:
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    return subprocess.run(
        [sys.executable, "-X", "utf8", str(CLI_PATH), *args],
        input=input_bytes,
        capture_output=True,
        cwd=str(cwd) if cwd else None,
        env=env,
        check=False,
    )


def decode_json_stdout(proc: subprocess.CompletedProcess[bytes]) -> dict[str, Any]:
    raw = proc.stdout.decode("utf-8")
    payload = json.loads(raw)
    assert isinstance(payload, dict), f"Expected JSON object on stdout, got: {raw[:200]}"
    return payload


def _fallback_parse_yaml(raw: str) -> dict[str, Any]:
    """Minimal stdlib fallback when PyYAML is absent."""
    result: dict[str, Any] = {}
    lines = raw.splitlines()
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if not line.strip() or line.lstrip().startswith("#"):
            idx += 1
            continue
        if not line.startswith(" ") and ":" in line:
            key, rest = line.split(":", 1)
            key = key.strip()
            rest = rest.strip()
            if rest in (">", "|", ">-", "|-"):
                block: list[str] = []
                idx += 1
                while idx < len(lines) and (lines[idx].startswith(" ") or not lines[idx].strip()):
                    if lines[idx].strip():
                        block.append(lines[idx].strip())
                    idx += 1
                joiner = " " if rest.startswith(">") else "\n"
                result[key] = joiner.join(block)
                continue
            if rest == "":
                items: list[str] = []
                nested: dict[str, Any] = {}
                idx += 1
                while idx < len(lines) and (lines[idx].startswith(" ") or not lines[idx].strip()):
                    stripped = lines[idx].strip()
                    if stripped.startswith("- "):
                        items.append(stripped[2:].strip().strip("'\""))
                    elif ":" in stripped:
                        nk, nv = stripped.split(":", 1)
                        nested[nk.strip()] = nv.strip().strip("'\"")
                    idx += 1
                result[key] = items if items else nested
                continue
            result[key] = rest.strip("'\"")
        idx += 1
    return result


def load_yaml_file(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    if yaml is not None:
        loaded = yaml.safe_load(text)
        assert isinstance(loaded, dict), f"Expected YAML mapping in {path}"
        return loaded
    return _fallback_parse_yaml(text)


def parse_frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    assert text.startswith("---\n"), f"{path} must start with YAML frontmatter"
    lines = text.splitlines()
    end_idx = lines[1:].index("---") + 1
    raw_fm = "\n".join(lines[1:end_idx])
    body = "\n".join(lines[end_idx + 1 :])
    if yaml is not None:
        fm = yaml.safe_load(raw_fm)
        assert isinstance(fm, dict), f"Frontmatter in {path} must be a mapping"
        return fm, body
    return _fallback_parse_yaml(raw_fm), body


def has_bilingual_triggers(description: str) -> bool:
    return bool(re.search(r"[\u4e00-\u9fff]", description)) and bool(re.search(r"[A-Za-z]{4,}", description))


def load_fixture_json(name: str) -> dict[str, Any]:
    return json.loads((FIXTURES_DIR / name).read_text(encoding="utf-8"))
