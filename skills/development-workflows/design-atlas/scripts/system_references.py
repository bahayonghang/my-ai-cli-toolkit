"""Read-only, offline design system references for design_catalog.py."""

from datetime import date
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import urlsplit


GROUPS = Path(__file__).resolve().parents[1] / "assets" / "systems"
CATEGORIES = ("平台", "开发与云", "大型产品", "产品体验", "品牌与公共服务")
TEXT = ("owner", "name", "official", "maintenance", "limits", "use", "avoid",
        "borrow", "keep", "counterexample", "retest")


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def nonempty(value):
    return isinstance(value, str) and bool(value.strip()) and value.isprintable()


def valid_source_url(url):
    # urlsplit accepts raw markup and unexpanded URL templates.
    if not nonempty(url) or re.search(r"[^a-zA-Z0-9._~:/?#@!$&'()*+,;=%-]|%(?![0-9a-fA-F]{2})", url):
        return False
    try:
        parsed = urlsplit(url)
        host = parsed.hostname or ""
        port = parsed.port
    except ValueError:
        return False
    label = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
    return (parsed.scheme == "https" and parsed.username is None
            and not parsed.netloc.endswith(":") and port != 0
            and len(host) <= 253 and bool(re.fullmatch(rf"(?:{label}\.)+[a-z]{{2,63}}", host)))


def validate(row, catalog):
    if not isinstance(row, dict):
        raise ValueError("expected a record")
    for key in (*TEXT, "id", "checked"):
        if not nonempty(row.get(key)):
            raise ValueError(f"missing or invalid {key}")
    if not re.fullmatch(r"system:[a-z0-9]+(?:-[a-z0-9]+)*", row["id"]):
        raise ValueError("invalid system id")
    if row.get("category") not in CATEGORIES:
        raise ValueError("unknown category")
    if row.get("access") not in ("public", "partial", "unavailable"):
        raise ValueError("invalid access")
    try:
        if date.fromisoformat(row["checked"]).isoformat() != row["checked"]:
            raise ValueError
    except ValueError:
        raise ValueError("invalid checked date") from None
    for key in ("aliases", "platforms", "tasks"):
        values = row.get(key)
        if not isinstance(values, list) or not values or not all(map(nonempty, values)):
            raise ValueError(f"invalid {key}")
    link = row.get("catalog", "")
    if link is not None and (not nonempty(link) or link not in catalog):
        raise ValueError("missing catalog or unknown catalog ID")
    if not isinstance(row.get("sources"), list) or not row["sources"]:
        raise ValueError("missing sources")
    for source in row["sources"]:
        if not isinstance(source, dict) or not valid_source_url(source.get("url")):
            raise ValueError("invalid source url")
        if not nonempty(source.get("fact")):
            raise ValueError("missing source fact")


def names(row):
    return (row["name"], row["official"], *row["aliases"])


def identity_key(value):
    return re.sub(r"\s*([·:/])\s*", r"\1", normalize(value))


def qualified_names(row):
    for name in names(row):
        for separator in (" ", " · ", "/", ":"):
            yield row["owner"] + separator + name


def load_records(catalog):
    records = {}
    qualified = {}
    for path in sorted(GROUPS.glob("*.json")):
        try:
            group = json.loads(path.read_text(encoding="utf-8"))
            if not isinstance(group, list) or not group:
                raise ValueError("expected a non-empty array")
            for row in group:
                validate(row, catalog)
                key = row["id"]
                if key in records:
                    raise ValueError(f"duplicate id {key}")
                for name in qualified_names(row):
                    if qualified.setdefault(identity_key(name), key) != key:
                        raise ValueError(f"ambiguous qualified name {name}")
                records[key] = row
        except (OSError, ValueError) as exc:
            raise ValueError(f"{path.name}: {exc}") from None
    if not records:
        raise ValueError("missing system reference groups")
    return [records[key] for key in sorted(records)]


def matches(records, name):
    key = identity_key(name)
    exact = [row for row in records if key == row["id"]]
    if exact:
        return exact
    qualified = [row for row in records if key in map(identity_key, qualified_names(row))]
    return qualified or [row for row in records if key in map(identity_key, (row["owner"], *names(row)))]


def scenario_match(task, prompt):
    term = normalize(task)
    # A Chinese phrase can sit beside another character. Latin words need edges.
    pattern = re.escape(term)
    if term[0].isascii() and term[0].isalnum():
        pattern = r"(?<![a-z0-9_])" + pattern
    if term[-1].isascii() and term[-1].isalnum():
        pattern += r"(?![a-z0-9_])"
    return bool(re.search(pattern, prompt))


def print_text(records, action):
    if action == "compare":
        print(" ↔ ".join(row["id"] for row in records))
    for row in records:
        print(f"{row['id']}  {row['owner']} · {row['name']} ({row['official']})")
        print(f"  {row['category']} | {', '.join(row['platforms'])} | catalog {row['catalog'] or 'null'}")
        print(f"  {row['checked']} | {row['access']} | {row['maintenance']}")
        for source in row["sources"]:
            print(f"  依据  {source['fact']} {source['url']}")
        print(f"  限制  {row['limits']}")
        if action in ("show", "compare"):
            print(f"  别名  {', '.join(row['aliases'])}")
            print(f"  任务  {', '.join(row['tasks'])}")
    if action in ("show", "compare"):
        for field, label in (("use", "适用"), ("avoid", "避用"), ("borrow", "Atlas 建议"),
                             ("keep", "保留"), ("counterexample", "反例"), ("retest", "复测")):
            print(label)
            for row in records:
                print(f"  {row['id']}  {row[field]}")


def select(records, args):
    if args.action == "list":
        return records
    if args.action == "search" and args.scenario is not None:
        if len(args.scenario) != 1:
            raise ValueError("provide --scenario only once")
        prompt = normalize(args.scenario[0])
        if not prompt:
            raise ValueError("provide a non-empty scenario")
        found = [row for row in records if any(scenario_match(t, prompt) for t in row["tasks"])]
        if not found:
            raise LookupError(f"no systems match scenario {args.scenario[0]!r}")
        return found

    names = args.names if args.action == "compare" else [args.name]
    if any(not normalize(name) for name in names):
        raise ValueError("provide a non-empty system name")
    selected = []
    for name in names:
        found = matches(records, name)
        if not found:
            raise LookupError(f"no systems match {name!r}")
        if args.action == "search":
            return found
        if len(found) > 1:
            choices = ", ".join(row["id"] for row in found)
            raise ValueError(f"ambiguous system {name!r}, specify owner or ID: {choices}")
        if found[0] in selected:
            raise ValueError("compare requires two different systems")
        selected.append(found[0])
    return selected


def run(args, catalog):
    try:
        records = select(load_records(catalog), args)
    except LookupError as exc:
        print(f"systems: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"systems: {exc}", file=sys.stderr)
        return 2
    if args.format == "json":
        print(json.dumps(records, ensure_ascii=False, indent=2))
    else:
        print_text(records, args.action)
    return 0
