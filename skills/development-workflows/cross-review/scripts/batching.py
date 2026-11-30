"""Split collected evidence into reviewer batches and map lines to source coordinates."""
from __future__ import annotations

import io
import json
import re

BATCH_BYTES = 64_000


def line_evidence(item):
    """Yield physical lines, the hunk cursor before each, and source locations it supports."""
    old, new = item.get("old_line"), item.get("new_line")
    source = item["layer"] in {"file", "untracked"}
    for idx, line in enumerate(io.StringIO(item["content"], newline="\n"), item.get("first_line", 1)):
        if source:
            yield line, {}, (idx,)
            continue
        header = re.match(r"^@@ -(\d+)(?:,\d+)? \+(\d+)(?:,\d+)? @@", line)
        if header:
            old, new = map(int, header.groups())
            yield line, {}, ()
            continue
        if old is None:
            yield line, {}, ()
            continue
        removed, added = line.startswith(("-", " ")), line.startswith(("+", " "))
        coords = [new] if added else [old] if removed else []
        yield line, {"old_line": old, "new_line": new}, coords
        old += removed
        new += added


def encoded_size(value):
    return len(json.dumps(value, ensure_ascii=False).encode("utf-8", "backslashreplace"))


def sections(item):
    part, size, first = [], 0, 1
    start = {}
    room = BATCH_BYTES - encoded_size({**item, "content": ""}) - 100
    for line, cursor, _ in line_evidence(item):
        length = encoded_size(line) - 2
        if part and size + length > room:
            yield {**item, "first_line": first, **start, "content": "".join(part)}
            first += len(part)
            part, size = [], 0
            start = cursor
        part.append(line)
        size += length
    yield {**item, "first_line": first, **start, "content": "".join(part)}


def batches(items):
    batch, size = [], 0
    for item in items:
        for record in sections(item):
            cost = encoded_size(record) + 2
            if batch and size + cost > BATCH_BYTES:
                yield batch
                batch, size = [], 0
            batch.append(record)
            size += cost
    if batch:
        yield batch
