"""Validate a bundled artwork and publish only a complete, new directory."""

import ctypes
import json
import os
from pathlib import Path
import re
import secrets
import stat
import sys
import tempfile
import unicodedata

from visual_modules import valid_path_component


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets/effects"
EXTENSIONS = {
    ".html", ".css", ".js", ".mjs", ".svg", ".png", ".jpg", ".jpeg", ".webp",
    ".md", ".txt", ".pdf", ".json", ".glsl", ".vert", ".frag", ".wgsl",
}


def key(name):
    return unicodedata.normalize("NFC", name).casefold()


def validate_name(name):
    if not valid_path_component(name):
        raise ValueError(f"invalid path component: {name!r}")


def relative(name):
    if not isinstance(name, str):
        raise ValueError("expected a relative file path")
    for part in name.split("/"):
        validate_name(part)
        if part.startswith(".") or key(part) == "node_modules":
            raise ValueError(f"hidden or dependency path: {name}")
    file = Path(name)
    if (file.suffix.lower() not in EXTENSIONS or key(file.name) in {"package.json", "package-lock.json"}
            or re.match(r"(?i)^(?:pre|post)?(?:install|setup)(?:[.-]|$)", file.name)):
        raise ValueError(f"unsupported starter file: {name}")
    return file


def inspect_path(path):
    info = path.lstat()
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
        raise ValueError(f"link or reparse point: {path.name}")
    return info


def read_asset(path):
    """Reject redirection even in an intermediate asset directory."""
    current = ROOT
    for part in path.relative_to(ROOT).parts:
        current /= part
        info = inspect_path(current)
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError(f"expected a regular, unlinked file: {path.name}")
    with path.open("rb") as stream:
        if not os.path.samestat(info, os.fstat(stream.fileno())):
            raise ValueError(f"asset changed: {path.name}")
        content = stream.read()
    if not content:
        raise ValueError(f"empty file: {path.name}")
    return content


def unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate JSON key")
    return result


def valid_id(identifier):
    return (isinstance(identifier, str) and valid_path_component(identifier)
            and bool(re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", identifier)))


def load(identifier):
    """Read once before staging. Queries and writes use exactly the same checks."""
    if not valid_id(identifier):
        raise ValueError("invalid ID")
    folder = ASSETS / "starters" / identifier
    raw = read_asset(folder / "manifest.json")
    try:
        data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_object)
        # Reject NaN, infinities (including overflow) and unpaired UTF-16 surrogates.
        json.dumps(data, allow_nan=False, ensure_ascii=False).encode("utf-8")
    except RecursionError as exc:
        raise ValueError("manifest nesting too deep") from exc
    labels = {"id", "entry", "preview", "fallback", "source", "license", "runtime", "export"}
    fields = labels | {"version", "parameters", "files", "libraries"}
    if not isinstance(data, dict) or set(data) - {"shared"} != fields:
        raise ValueError("missing or unsupported manifest fields")
    if type(data["version"]) is not int or data["version"] != 1 or data["id"] != identifier:
        raise ValueError("unsupported manifest version or mismatched ID")
    if not all(isinstance(data[k], str) and data[k].strip() for k in labels):
        raise ValueError("empty or invalid manifest description")
    shared = data.get("shared", {})
    if (not isinstance(data["parameters"], dict) or not data["parameters"]
            or not isinstance(data["libraries"], list)
            or not all(isinstance(lib, str) and lib.strip() for lib in data["libraries"])
            or not isinstance(data["files"], list) or not isinstance(shared, dict)):
        raise ValueError("invalid parameters, libraries or file list")

    sources = [(name, folder, name) for name in data["files"]]
    sources.extend((name, ASSETS / "shared", path) for name, path in shared.items())
    files = {"manifest.json": raw}
    directories = {}
    taken = {"manifest.json"}
    for name, base, source in sources:
        dest = relative(name)
        for parent in dest.parents:
            if parent == Path("."):
                continue
            prefix = parent.as_posix()
            if key(prefix) in taken or directories.setdefault(key(prefix), prefix) != prefix:
                raise ValueError(f"directory conflict: {prefix}")
        if key(name) in taken or key(name) in directories:
            raise ValueError(f"file conflict: {name}")
        taken.add(key(name))
        files[name] = read_asset(base / relative(source))
    for field in ("entry", "preview", "fallback"):
        if data[field] not in files or data[field] == "manifest.json":
            raise ValueError(f"{field} must designate a listed file")
    return data, files


def available(identifier):
    try:
        load(identifier)
    except (OSError, ValueError):
        return False
    return True


def target(output):
    path = Path(output)
    if (not path.name or path.anchor.startswith("\\\\") or (path.anchor and not path.is_absolute())
            or ".." in path.parts):
        raise ValueError("use a new local directory without parent traversal")
    for part in (path.parts[1:] if path.anchor else path.parts):
        validate_name(part)
    path = path.absolute()
    for parent in reversed(path.parents):
        if (sys.platform == "darwin" and parent in (Path("/var"), Path("/tmp"))
                and parent.resolve() == Path("/private") / parent.name):
            continue  # Standard macOS temporary-directory aliases.
        if not stat.S_ISDIR(inspect_path(parent).st_mode):
            raise ValueError(f"parent is not a directory: {parent}")
    if any(key(item.name) == key(path.name) for item in path.parent.iterdir()):
        raise FileExistsError(path)
    return path


def publish(stage, out):
    """An ordinary POSIX rename can replace an existing empty directory."""
    if os.name == "nt":
        stage.rename(out)  # MoveFileExW without MOVEFILE_REPLACE_EXISTING
        return
    libc = ctypes.CDLL(None, use_errno=True)
    src, dst = os.fsencode(stage), os.fsencode(out)
    if sys.platform.startswith("linux") and hasattr(libc, "renameat2"):
        result = libc.renameat2(-100, src, -100, dst, 1)  # AT_FDCWD, RENAME_NOREPLACE
    elif sys.platform == "darwin" and hasattr(libc, "renamex_np"):
        result = libc.renamex_np(src, dst, 4)  # RENAME_EXCL
    else:
        raise OSError("exclusive directory rename unavailable on this platform")
    if result:
        error = ctypes.get_errno()
        raise OSError(error, os.strerror(error), out)


def create_stage(parent):
    if os.name != "nt":
        return Path(tempfile.mkdtemp(prefix=".atlas-", dir=parent))
    # Renaming preserves the ACL. On Windows Python 3.13+ mkdtemp's 0700
    # can lock the project owner out of work produced by a sandbox account.
    # Use an exclusive sibling directory with normal parent inheritance.
    stage = parent / (".atlas-" + secrets.token_hex(16))
    stage.mkdir()
    return stage


def write_new(out, files):
    """Never recurse into an unowned tree, even on a failed or raced write."""
    stage = create_stage(out.parent)
    created = {stage: inspect_path(stage)}

    def verify(path):
        if not os.path.samestat(created[path], inspect_path(path)):
            raise OSError(f"staging path changed: {path.name}")

    try:
        for name, content in files.items():
            path = stage / name
            directory = stage
            verify(directory)
            for part in Path(name).parts[:-1]:
                directory /= part
                if directory not in created:
                    directory.mkdir()
                    created[directory] = inspect_path(directory)
                verify(directory)
            with path.open("xb") as stream:
                created[path] = os.fstat(stream.fileno())
                if stream.write(content) != len(content):
                    raise OSError(f"incomplete write: {name}")
        target(out)
        for path in created:
            verify(path)
        publish(stage, out)
    except BaseException:
        for path, info in reversed(created.items()):
            try:
                verify(path)
                if stat.S_ISDIR(info.st_mode):
                    path.rmdir()
                else:
                    path.unlink()
            except (OSError, ValueError):
                continue  # Never remove a replacement or another writer's files.
        raise


def scaffold(identifier, output):
    try:
        data, files = load(identifier)
    except (OSError, ValueError) as exc:
        print(f"effects: starter unavailable for {identifier}: {exc}", file=sys.stderr)
        return 1
    try:
        out = target(output)
        write_new(out, files)
    except FileExistsError:
        print("effects: target exists. Choose a new directory.", file=sys.stderr)
        return 3
    except (OSError, ValueError) as exc:
        print(f"effects: cannot create starter: {exc}", file=sys.stderr)
        return 2
    print(f"Starter files ready: {out}\nEdit: {data['entry']}\nPreview: {data['preview']}")
    print(f"Runtime (unchecked): {data['runtime']}\nLibraries: {', '.join(data['libraries']) or 'none'}")
    print(f"Static: {data['fallback']}\nNext: {data['export']}")
    return 0
