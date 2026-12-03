"""Index one source ID per invocation. A single worker retries unfinished IDs."""
import argparse
import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def replace(path, rows):
    pending = path.with_suffix(".pending")
    pending.write_text(json.dumps(rows), encoding="utf-8")
    pending.replace(path)


def index(folder, collection, source_id):
    """Both indexes hold one row per source ID. The checkpoint records finished work."""
    rows_file = folder / f"{collection}.json"
    checkpoint = folder / f"{collection}-done.json"
    done = read(checkpoint)
    if source_id in done:
        return
    rows = read(rows_file)
    if collection == "notes" or source_id not in rows:
        rows.append(source_id)
        replace(rows_file, rows)
    replace(checkpoint, done + [source_id])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="existing index directory")
    parser.add_argument("collection", choices=("notes", "tags"))
    parser.add_argument("source_id")
    args = parser.parse_args()
    index(args.folder, args.collection, args.source_id)
