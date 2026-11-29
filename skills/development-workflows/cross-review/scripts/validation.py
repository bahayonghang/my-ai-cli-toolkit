"""Shared result validation for every reviewer.

Native-schema output, prompt-constrained JSON and internal submissions all pass through
``validate``. It separates three outcomes:

* structure invalid (``InvalidResult``): the batch fails and all of its results are dropped;
* location mismatch: the finding is kept aside as "unlocated" (待定位);
* valid: the finding enters the reviewer's list.
"""
from __future__ import annotations

import json

from batching import line_evidence

PRIORITIES = ("P0", "P1", "P2", "P3")
TOP_KEYS = frozenset({"findings", "limits"})
FINDING_KEYS = frozenset({"priority", "path", "layer", "line", "problem", "verify"})
FOREIGN = "路径或证据层不属于本批"
OUT_OF_RANGE = "超出该批证据"


class InvalidResult(Exception):
    """The answer violates the published result schema; the whole batch is discarded."""


def _keys(found, expected, where):
    extra, missing = sorted(set(found) - expected), sorted(expected - set(found))
    if extra or missing:
        parts = []
        if extra:
            parts.append("多余键 " + "、".join(extra))
        if missing:
            parts.append("缺少键 " + "、".join(missing))
        raise InvalidResult(f"{where}{'；'.join(parts)}")


def check_structure(data):
    """Raise ``InvalidResult`` unless ``data`` matches the published schema exactly."""
    if not isinstance(data, dict):
        raise InvalidResult("顶层不是 JSON 对象")
    _keys(data, TOP_KEYS, "顶层")
    if not isinstance(data["findings"], list):
        raise InvalidResult("findings 不是数组")
    if not isinstance(data["limits"], list) or not all(isinstance(n, str) for n in data["limits"]):
        raise InvalidResult("limits 不是字符串数组")
    for index, item in enumerate(data["findings"], 1):
        where = f"第 {index} 条发现"
        if not isinstance(item, dict):
            raise InvalidResult(f"{where}不是对象")
        _keys(item, FINDING_KEYS, where)
        if item["priority"] not in PRIORITIES:
            raise InvalidResult(f"{where}的 priority 不在 P0–P3")
        if not all(isinstance(item[key], str) for key in ("path", "layer")):
            raise InvalidResult(f"{where}的 path 或 layer 不是字符串")
        if type(item["line"]) is not int or item["line"] < 1:
            raise InvalidResult(f"{where}的 line 不是正整数")
        if not all(isinstance(item[key], str) and item[key].strip() for key in ("problem", "verify")):
            raise InvalidResult(f"{where}的 problem 或 verify 为空")


def _no_duplicates(pairs):
    seen = {}
    for key, value in pairs:
        if key in seen:
            raise InvalidResult(f"JSON 含重复键 {key}")
        seen[key] = value
    return seen


def _reject_constant(name):
    raise InvalidResult(f"JSON 含非标准常量 {name}")


def parse(text):
    """Strictly parse one JSON document (no duplicate keys, no NaN/Infinity)."""
    if not isinstance(text, str) or not text.strip():
        raise InvalidResult("答复为空")
    try:
        return json.loads(text, object_pairs_hook=_no_duplicates, parse_constant=_reject_constant)
    except json.JSONDecodeError as exc:
        raise InvalidResult(f"不是有效 JSON（第 {exc.lineno} 行第 {exc.colno} 列）") from None


def validate(data, batch):
    """Return ``{findings, unlocated, limits}`` for a structurally valid answer to ``batch``."""
    check_structure(data)
    sources = {(record["path"], record["layer"]) for record in batch}
    findings, unlocated = [], []
    for item in data["findings"]:
        key = (item["path"], item["layer"])
        if key not in sources:
            unlocated.append({**item, "reason": FOREIGN})
            continue
        located = any(item["line"] in locations
                      for record in batch if (record["path"], record["layer"]) == key
                      for _, _, locations in line_evidence(record))
        if located:
            findings.append(dict(item))
        else:
            unlocated.append({**item, "reason": OUT_OF_RANGE})
    return {"findings": findings, "unlocated": unlocated, "limits": list(data["limits"])}


def unlocated_note(item):
    if item["reason"] == OUT_OF_RANGE:
        return f"待定位（{item['path']}:{item['line']} {OUT_OF_RANGE}）：{item['problem']}"
    return f"待定位（{item['path']}:{item['line']}，{item['layer']} {FOREIGN}）：{item['problem']}"
