"""Offline Visual Effect References. Only scaffold can write files."""

import json
import sys
from pathlib import Path

import effect_starters


INDEX = Path(__file__).resolve().parents[1] / "assets/effects/index.json"
EVIDENCE = "来源仅作方法参考。素材许可另核。起步文件可用性不证明运行、实屏或 GPU 通过。"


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


def run(args) -> int:
    try:
        records = json.loads(effect_starters.read_asset(INDEX))
        if args.action == "scaffold":
            if not any(row["id"] == args.id for row in records):
                print("effects: unknown ID. Try effects list.", file=sys.stderr)
                return 1
            return effect_starters.scaffold(args.id, args.out[0])
        records, message = lookup(records, args.action, getattr(args, "query", ""))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"effects: assets/effects/index.json: {exc}", file=sys.stderr)
        return 2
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
