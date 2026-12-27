"""Read the Design Atlas component baseline offline. Never consult project locks or the network."""

from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "assets/upstream-versions.json"
VERSION = r"(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}"
DOCUMENTS = {"aceternity": "ui.aceternity.com/changelog", "shadcn-theming": "ui.shadcn.com/docs/theming"}


def _require(condition: object, message: str) -> None:
    if not condition:
        raise ValueError(message)


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _query(row: dict) -> dict:
    """Reconstruct the permitted public endpoint from the declared identity."""
    key, repo, kind = row["id"], row["repository"], row["query"]["kind"]
    if kind == "document":
        location = DOCUMENTS[key]
        _require(row["ecosystem"] == "web" and f'{repo}/{row["path"]}' == location, key)
        return {"kind": kind, "url": "https://" + location}
    _require(re.fullmatch(r"[\w-]+/[\w.-]+", repo, re.ASCII), key)
    if kind in ("tag", "commit"):
        _require(row["ecosystem"] == "github", key)
        base = f"https://api.github.com/repos/{repo}"
        if kind == "tag":
            return {"kind": kind, "url": base + "/releases?per_page=100", "prefix": "v"}
        return {"kind": kind, "url": base + "/commits?per_page=1"}

    name = row["package"]
    _require(kind == row["ecosystem"] and re.fullmatch(r"(?:@[\w-]+/)?[\w.-]+", name, re.ASCII), key)
    if kind == "cargo":
        _require(key == name.replace("_", "-") and len(name) >= 4, key)
        url = f"https://index.crates.io/{name[:2]}/{name[2:4]}/{name}"
        return {"kind": kind, "url": url}
    _require(kind == "npm", key)
    query = {"kind": kind, "url": "https://registry.npmjs.org/" + name.replace("/", "%2f")}
    if name == "tailwindcss":
        _require(key in ("tailwind-v3", "tailwind-v4"), key)
        query["major"] = int(key[-1])
    else:
        aliases = {"@tauri-apps/api": "tauri-js-api", "@tauri-apps/cli": "tauri-js-cli",
                   "@base-ui/react": "base-ui-react"}
        _require(key == aliases.get(name, name), key)
    return query


def _validate_row(row: dict, checked_on: date, rows: dict, runs: dict) -> None:
    key = row["id"]
    _require(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key), "invalid component ID")
    _require(row["query"] == _query(row), f"{key}: query does not match identity")
    _require(_text(row["decision"]) and _text(row["license"]), f"{key}: missing decision or license")
    _require(_text(row["path"]) or (row["path"] is None and _text(row["path_reason"])), key)
    _require(row["evidence"] == "source" and isinstance(row["runs"], list), key)
    _require(all(run in runs for run in row["runs"]), f"{key}: unknown historical run")

    kind, reference, upstream = row["query"]["kind"], row["reference"], row["upstream"]
    pattern = {"commit": r"[0-9a-f]{40}", "document": r"[0-9a-f]{64}"}.get(kind, VERSION)
    _require(re.fullmatch(pattern, reference) and re.fullmatch(pattern, upstream), f"{key}: invalid value")
    expected = {"review"} if pattern != VERSION else {"^" + reference, "=" + reference}
    _require(row["compatibility"] in expected, f"{key}: invalid constraint")
    _require(reference == upstream or _text(row.get("deferred_reason")), f"{key}: stale reference")
    if "major" in row["query"]:
        _require(reference.startswith(str(row["query"]["major"]) + "."), f"{key}: wrong major")
    verified = datetime.strptime(row["verified_at"], "%Y-%m-%dT%H:%M:%SZ").date()
    _require(verified <= checked_on, f"{key}: future timestamp")
    _require(verified == checked_on or _text(row.get("pending_reason")), f"{key}: stale verification")

    source, repo = row["source"], row["repository"]
    if kind in ("npm", "cargo"):
        if row["path"] is None:
            _require(row["identity"] == f'https://crates.io/crates/{row["package"]}/{reference}', key)
        else:
            folder = "" if row["path"] == "." else row["path"] + "/"
            filename = "Cargo.toml" if kind == "cargo" else "package.json"
            prefix = re.escape(f"https://github.com/{repo}/blob/")
            manifest = re.escape("/" + folder + filename)
            _require(re.fullmatch(prefix + r"[\w.-]+" + manifest, row["identity"]), f"{key}: wrong manifest")
    if kind == "npm":
        _require(source == row["query"]["url"] + "/" + reference, f"{key}: wrong publication")
        if "source_id" in row:
            owner = rows[row["source_id"]]
            _require(owner["repository"] == repo and row["path"] == owner["path"] + "/" + row["package"], key)
            _require(re.fullmatch(VERSION, row["source_version"]), key)
    elif kind == "document":
        _require(source == row["query"]["url"], key)
    else:
        # The Kit workspace owns the exact macro alias and optional Fast constraints.
        if key in ("gpui-pre-macros", "gpui-fast", "gpui-fast-platform", "gpui-fast-web"):
            repo = rows["gpui-kit"]["repository"]
        _require(source.startswith(f"https://github.com/{repo}/"), f"{key}: wrong source")

    _require(isinstance(row["references"], list) and row["references"], f"{key}: no references")
    for ref in row["references"]:
        _require(re.fullmatch(r"references/[a-z0-9-]+\.md", ref["file"]), f"{key}: invalid reference path")
        path = ROOT / ref["file"]
        _require(path.is_file() and path.resolve().is_relative_to(ROOT), f"{key}: missing guide")
        anchor = ref["anchor"].replace("{reference}", reference)
        _require(_text(anchor) and anchor in path.read_text(encoding="utf-8"), f"{key}: missing anchor")


def load_manifest(path: Path = MANIFEST) -> dict:
    """Return validated schema 1 data or raise ValueError before a consumer can query anything."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    try:
        _require(type(data["schema_version"]) is int and data["schema_version"] == 1, "unknown schema")
        checked_on = date.fromisoformat(data["checked_on"])
        components = data["components"]
        _require(isinstance(components, list) and components, "missing components")
        rows = {row["id"]: row for row in components}
        _require(len(rows) == len(components), "duplicate component ID")
        for run in data["runs"].values():
            _require(run["reference"] == "references/implementation-gpui.md", "unknown run ledger")
            _require(_text(run["environment"]) and _text(run["revision"]), "missing run provenance")
            history = (ROOT / run["reference"]).read_text(encoding="utf-8")
            _require(run["date"] in history and all(v in history for v in run["versions"].values()),
                     "missing historical evidence")
        for row in components:
            _validate_row(row, checked_on, rows, data["runs"])
        _require(isinstance(data["signals"], list) and data["signals"], "missing signal groups")
        for group in data["signals"]:
            _require(group["query"] is False and group["names"] and _text(group["reason"]), "invalid signal")
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError(f"invalid manifest field: {exc}") from exc
    return data
