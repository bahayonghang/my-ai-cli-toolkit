"""Apply one reviewed ticket body and verify the tracker read-back."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from ticket_panel import load_pack, repo_file, status
from ticket_precheck import PrecheckError, configure_stdio, fetch_github_issue
from write_ticket_review_report import WriteError, resolve_destination


def fields(ticket):
    return (ticket["title"], ticket["state"], sorted(ticket["labels"]),
            {name: sorted(edge["id"] for edge in ticket[name])
             for name in ("sub_issues", "blocked_by", "blocking")})


def remote_body(repo, scope, ticket, desired):
    target = scope["target"]
    number = ticket["number"]
    current = fetch_github_issue(repo, target, number)
    if (current["is_pr"] or current.get("unavailable_relations") or ticket.get("unavailable_relations")
            or fields(ticket) != fields(current)):
        raise ValueError("issue metadata changed or unavailable; review it again")
    if current["body"] == desired:
        return "already-applied"
    if current["body"] != ticket["body"]:
        raise ValueError("issue body changed since review")
    with tempfile.TemporaryDirectory(prefix="ticket-body-") as tmp:
        body = Path(tmp) / "body.md"
        body.write_text(desired, encoding="utf-8", newline="\n")
        proc = subprocess.run(["gh", "issue", "edit", str(number), "--repo", target,
                               "--body-file", str(body)], cwd=repo, capture_output=True, check=False)
    # A lost response can follow a successful mutation. Always inspect the owner.
    after = fetch_github_issue(repo, target, number)
    if (after["body"] != desired or fields(after) != fields(current)
            or after.get("unavailable_relations") or after["is_pr"]):
        raise ValueError(f"GitHub read-back mismatch (edit exit {proc.returncode}); inspect before retry")
    return "verified"


def local_body(repo, scope, ticket, desired):
    path = repo_file(repo, ticket["path"])
    folder = repo_file(repo, scope["target"])
    if not (path.parent == folder and path.suffix == ".md" or path == folder.parent / "spec.md"):
        raise ValueError("ticket outside reviewed directory")
    before = path.read_bytes()
    raw = desired.encode("utf-8")
    if before.startswith(b"\xef\xbb\xbf"):
        raw = b"\xef\xbb\xbf" + raw
    if b"\r\n" in before and b"\n" not in before.replace(b"\r\n", b""):
        raw = raw.replace(b"\n", b"\r\n")
    if before == raw:
        return "already-applied"
    if hashlib.sha256(before).hexdigest() != ticket["file_sha256"]:
        raise ValueError("local ticket changed since review")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(raw)
    sibling = Path(temp.name)
    try:
        sibling.chmod(path.stat().st_mode)
        if repo_file(repo, ticket["path"]).read_bytes() != before:
            raise ValueError("concurrent ticket edit")
        os.replace(sibling, path)
        if path.read_bytes() != raw:
            raise ValueError("local ticket read-back mismatch")
    finally:
        sibling.unlink(missing_ok=True)
    return "verified"


def revise(pack, ticket_id, finding, body_file):
    data = load_pack(pack)
    if not data["revise"] or not status(pack, data)["complete"]:
        raise ValueError("revision requires a revision run and complete reviewed coverage")
    scope = data["scope"]
    repo = Path(data["repo"])
    target = resolve_destination(repo, data["precheck"]["scope_slug"])
    report = target.read_text(encoding="utf-8")
    if (not re.fullmatch(r"TKR-[0-9]+", finding)
            or not re.search(r"^### " + re.escape(finding) + r"\b", report, re.MULTILINE)
            or f"ticket-pack: {pack.stem}" not in report):
        raise ValueError("persist and verify the finding in this run's report before revision")
    ticket = next((item for item in scope["tickets"] if item["id"] == ticket_id), None)
    if ticket is None:
        raise ValueError("ticket is outside reviewed scope")
    desired = body_file.read_text(encoding="utf-8-sig")
    if not desired.strip():
        raise ValueError("empty ticket replacement")
    apply = local_body if scope["tracker"] == "local" else remote_body
    return {"ticket": ticket_id, "finding": finding, "status": apply(repo, scope, ticket, desired)}


def main():
    configure_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("--ticket", required=True)
    parser.add_argument("--finding", required=True)
    parser.add_argument("--body-file", type=Path, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(revise(args.pack, args.ticket, args.finding, args.body_file)))
    except (ValueError, OSError, WriteError, PrecheckError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
