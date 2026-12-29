"""Offline Visual Effect References. Only scaffold can write files."""

import json
import re
import sys
from pathlib import Path

import effect_starters


INDEX = Path(__file__).resolve().parents[1] / "assets/effects/index.json"
EVIDENCE = "来源仅作方法参考。素材许可另核。起步文件可用性不证明运行、实屏或 GPU 通过。"
TEXT_FIELDS = ("id", "name", "purpose", "cost", "input", "output", "avoid",
               "fallback", "check", "source", "license")
PINNED_SOURCE = re.compile(
    r"https://github\.com/[a-zA-Z0-9-]+/[\w-][\w.-]*/blob/[0-9a-f]{40}/(?:[\w-]+/)*SKILL\.md",
    re.ASCII,
)


def nonempty(value):
    return isinstance(value, str) and bool(value.strip()) and value.isprintable()


def normalize(text: str) -> str:
    return " ".join(text.casefold().split())


def lookup(records: list[dict], action: str, query: str) -> tuple[list[dict], str]:
    if action == "list":
        return records, ""
    term = normalize(query)
    matches = []
    for row in records:
        names = [row["id"], row["name"], *row["aliases"]]
        if action == "show":
            if term == row["id"]:
                return [row], ""
            if term in map(normalize, names):
                matches.append(row)
        elif any(term in normalize(value) for value in [*names, row["purpose"], row["avoid"]]):
            matches.append(row)
    if not matches:
        return [], "No match / 无匹配。Try effects list."
    if action == "show" and len(matches) > 1:
        return [], "Ambiguous name / 重名，请指定 ID: " + ", ".join(row["id"] for row in matches)
    return matches, ""


def load_index() -> list[dict]:
    raw = effect_starters.read_asset(INDEX)
    try:
        records = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=effect_starters.unique_object)
    except RecursionError as exc:
        raise ValueError("index nesting too deep") from exc
    if not isinstance(records, list) or not records:
        raise ValueError("expected a non-empty list of references")
    seen = set()
    for number, row in enumerate(records, 1):
        if not isinstance(row, dict) or row.keys() - {*TEXT_FIELDS, "aliases"}:
            raise ValueError(f"reference {number}: expected an object with known fields")
        for field in TEXT_FIELDS:
            if not nonempty(row.get(field)):
                raise ValueError(f"reference {number}: invalid {field}")
        if not effect_starters.valid_id(row["id"]) or row["id"] in seen:
            raise ValueError(f"reference {number}: invalid or duplicate id")
        seen.add(row["id"])
        aliases = row.get("aliases")
        if not isinstance(aliases, list) or not aliases or not all(map(nonempty, aliases)):
            raise ValueError(f"reference {number}: invalid aliases")
        if not PINNED_SOURCE.fullmatch(row["source"]):
            raise ValueError(f"reference {number}: expected a pinned GitHub source")
    return records


def run(args) -> int:
    try:
        records = load_index()
    except (OSError, ValueError) as exc:
        print(f"effects: assets/effects/index.json: {exc}", file=sys.stderr)
        return 2
    if args.action == "scaffold":
        if not any(row["id"] == args.id for row in records):
            print("effects: unknown ID. Try effects list.", file=sys.stderr)
            return 1
        return effect_starters.scaffold(args.id, args.out[0])
    records, message = lookup(records, args.action, getattr(args, "query", ""))
    items = [dict(row, evidence=EVIDENCE, starter_available=effect_starters.available(row["id"]))
             for row in records]
    if args.format == "json":
        print(json.dumps({"items": items, "message": message}, ensure_ascii=False, indent=2))
    elif message:
        print(message)
    else:
        for item in items:
            for key, value in item.items():
                if isinstance(value, list):
                    value = ", ".join(value)
                print(f"{key}: {value}")
            print()
    return 0 if items else 1
