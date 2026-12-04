"""Read project paths from stdin and label them using a local JSON catalog."""
import gzip
import json
import shutil
import sys


def read_catalog(filename):
    with open(filename, encoding="utf-8") as stream:
        return json.load(stream)


def main(command, filename):
    if command == "archive":
        with gzip.open(filename, "wb", compresslevel=6) as output:
            shutil.copyfileobj(sys.stdin.buffer, output)
    elif command == "labels":
        for line in sys.stdin:
            print(read_catalog(filename).get(line.rstrip("\n"), "unlisted"))
    elif command == "missing":
        known = read_catalog(filename)
        for line in sys.stdin:
            path = line.rstrip("\n")
            if path not in known:
                print(path)
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main(*sys.argv[1:])
