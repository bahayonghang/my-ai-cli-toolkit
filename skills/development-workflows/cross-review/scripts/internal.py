"""Accept one batch of internal findings: the current agent, or a subagent it handed the batch to.

The internal reviewer never calls an external CLI. Each ``submit`` reads the answer JSON from
stdin and runs it through the same shared validation as external reviewers, against a pack
whose integrity manifest is checked right before the answer is accepted. Submitting a batch
again replaces that batch's earlier result.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone

from backends import INTERNAL
from pack import LEVELS, MODEL, PackError
from validation import InvalidResult, parse, validate

HOST = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
ROLES = ("host", "subagent")


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def target(pack, key, number, names, host=None, model=None, effort=None):
    """Return the roster entry, or refuse before anything is read or saved."""
    entry = pack.entry(key, names)
    if entry["backend"] != INTERNAL:
        raise PackError(f"submit 只接受内部评审者；{entry['key']} 是外部评审者，请用 run。")
    if host is not None and not HOST.fullmatch(host):
        raise PackError(f"宿主名 {host!r} 只能用字母、数字、.、- 与 _（最长 64 位）。")
    if model is not None and not MODEL.fullmatch(model):
        raise PackError(f"--model={model!r} 含不允许的字符。")
    if effort is not None and effort.lower() not in LEVELS:
        raise PackError(f"--effort={effort!r} 不是规范级别；可选：{'、'.join(LEVELS)}。")
    if pack.total == 0:
        raise PackError(f"运行 {pack.run_id} 为零批次，无需提交；直接 finalize。")
    if not 1 <= number <= pack.total:
        raise PackError(f"批次 {number} 不存在；运行 {pack.run_id} 共 {pack.total} 批（1–{pack.total}）。")
    return entry


def submit(pack, entry, number, raw, host=None, by="host", model=None, effort=None):
    """Validate ``raw`` (stdin bytes) for one batch, save it and return the saved outcome."""
    pack.require_intact("采信")
    evidence = json.loads(pack.checked_batch_text(number))["evidence"]
    try:
        result = validate(parse(raw.decode("utf-8-sig")), evidence)
        result["status"] = "valid"
    except UnicodeDecodeError:
        result = {"status": "invalid", "error": "内部提交不符合结果 schema，丢弃该批：stdin 不是 UTF-8 文本"}
    except InvalidResult as exc:
        result = {"status": "invalid", "error": f"内部提交不符合结果 schema，丢弃该批：{exc}"}
    result["submitted"] = {"by": by, "host": host, "model": model,
                           "effort": effort.lower() if effort else None, "at": now()}
    key = entry["key"]
    if not (pack.results_dir(key) / "meta.json").is_file():
        pack.save_meta(key, {"reviewer": key, "backend": INTERNAL, "label": entry["label"],
                             "kind": "internal", "structured_output": "internal-submit",
                             "started": now()})
    pack.save_batch(key, number, result)
    return result
