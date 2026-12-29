"""Read only the structured records in mounted Visual contract v1 modules."""
from __future__ import annotations

import json
import re
import stat
from decimal import Decimal, InvalidOperation
from pathlib import Path

MODULES = ("effects", "shaders", "scenes")
MOUNTS = {f"design/{name}.md": name for name in MODULES}
VERSION = 1
IDENTIFIER = re.compile(r"[a-z][a-z0-9-]*")
HIDDEN = r"(?is:<!--.*?(?:-->|\Z)|<(?P<tag>pre|code|script|style)\b[^>]*>.*?(?:</(?P=tag)\s*>|\Z))"
TEXT_FIELDS = {
    "effects": ("purpose", "target", "trigger", "stop", "input"),
    "shaders": ("backend", "output"),
    "scenes": ("space", "camera"),
}
RANGES = {
    "unitless": (-10**9, 10**9), "ratio": (0, 1), "deg": (-360, 360),
    "px": (0, 65536), "ms": (0, 60000), "count": (0, 10**9), "bytes": (0, 2**40),
}


def _text(value):
    return isinstance(value, str) and bool(value.strip())


_QUOTE = re.compile(r" {0,3}> ?")
_ITEM = re.compile(r" {0,3}(?:[-+*]|[0-9]{1,9}[.)])( +|$)")
_THEMATIC_BREAK = re.compile(r" {0,3}([-*_])(?: *\1){2,} *")
_SETEXT = re.compile(r" {0,3}(?:-+|=+) *")
_RAW = re.compile(r"<!--|<(pre|code|script|style)\b[^>]*>", re.I)


def _continue_containers(line: str, levels: list[int | None]) -> int:
    """Match each enclosing quote (None) or item's relative indentation in order."""
    start = 0
    for index, width in enumerate(levels):
        if width is None:
            quote = _QUOTE.match(line, start)
            if quote:
                start = quote.end()
                continue
        elif line.startswith(" " * width, start):
            start += width
            continue
        elif not line[start:].strip():  # A blank line may stay in a list item.
            continue
        del levels[index:]
        break
    return start


def _block_content(line: str, start: int, levels: list[int | None], *, paragraph: bool) -> str | None:
    """Open nested containers outside fences. Return None for indented code."""
    while not line.startswith("    ", start):
        if _THEMATIC_BREAK.fullmatch(line, start) or (paragraph and _SETEXT.fullmatch(line, start)):
            return ""
        paragraph = False  # A new quote or list item starts its own block.
        quote = _QUOTE.match(line, start)
        if quote:
            levels.append(None)
            start = quote.end()
            continue
        item = _ITEM.match(line, start)
        if not item:
            return line[start:].lstrip(" ")
        padding = len(item[1])
        end = item.start(1) + (padding if 1 <= padding <= 4 else 1)
        levels.append(end - start)
        start = end
    # Indented code cannot interrupt a paragraph. Keep the indentation so
    # a continuation beginning with backticks cannot open a fence either.
    return line[start:] if paragraph else None


def _hide_raw(line, closing):
    """Mask raw HTML in reading order. Markers inside it cannot start other blocks."""
    start = 0
    while start < len(line):
        if closing is None:
            tag = _RAW.search(line, start)
            if not tag:
                break
            start = tag.start()
            closing = re.compile(rf"</{tag[1]}\s*>", re.I) if tag[1] else re.compile("-->")
        end = closing.search(line, start)
        stop = end.end() if end else len(line)
        line = line[:start] + " " * (stop - start) + line[stop:]
        if not end:
            break
        closing = None
        start = stop
    return line, closing


def visible_text(source: str, mask_inline, *, require_closed=False) -> str:
    """Keep mount offsets stable across lists, quoted fences, raw HTML and examples."""
    levels = []
    closing = fence = None
    paragraph = False
    lines = []
    for line in source.split("\n"):
        if closing is None:
            expanded = line.rstrip("\r").expandtabs(4)
            depth = len(levels)
            start = _continue_containers(expanded, levels)
            if fence and len(levels) == depth:
                if fence.fullmatch(expanded, start):
                    fence = None
                lines.append(" " * len(line))
                continue
            fence = None  # The containing quote or list ended.
            block = _block_content(expanded, start, levels, paragraph=paragraph and len(levels) == depth)
            paragraph = False
            if block is None:
                lines.append(" " * len(line))
                continue
            opener = re.match(r"(~{3,}|`{3,})(.*)", block)
            if opener and not (opener[1][0] == "`" and "`" in opener[2]):
                fence = re.compile(rf" {{0,3}}{opener[1][0]}{{{len(opener[1])},}} *")
                lines.append(" " * len(line))
                continue
            raw = _RAW.match(block)
            if not raw or (raw[1] or "").lower() == "code":  # Inline HTML can start a paragraph.
                paragraph = bool(block.strip()) and not re.match(r"#{1,6}(?: |$)", block)
        if closing is None and "`" in line:
            line = mask_inline(line)
        line, closing = _hide_raw(line, closing)
        lines.append(line)
    if require_closed and closing:
        raise ValueError("close the HTML comment or code block in DESIGN.md before adding mounts")
    return "\n".join(lines)


class _Invalid(ValueError):
    def __init__(self, field, message, *, line=None):
        super().__init__(message)
        self.field = field
        self.line = line


class _Object(dict):
    """Retain duplicate names until we know their full field path."""
    def __init__(self, pairs):
        super().__init__()
        self.duplicate = None
        for key, value in pairs:
            if key in self:
                self.duplicate = key
            self[key] = value


def _unique_keys(value, path=""):
    if isinstance(value, _Object):
        if value.duplicate is not None:
            key = ascii(value.duplicate)
            field = f"{path}[{key}]" if path else f"$[{key}]"
            raise _Invalid(field, "remove the duplicate JSON key")
        for key, child in value.items():
            segment = key if IDENTIFIER.fullmatch(key) else ascii(key)
            _unique_keys(child, f"{path}.{segment}" if path else segment)
    elif isinstance(value, list):
        for i, child in enumerate(value):
            _unique_keys(child, f"{path}[{i}]")


def _reject_constant(token):
    raise ValueError(f"{token} is not a finite JSON number")


def _contract_block(text: str) -> tuple[str, int]:
    """Skip examples and comments as units. Never strip anything from JSON."""
    marker = re.compile(HIDDEN + r"|^ {0,3}(?P<line>#{1,2}[ \t]+.*|(?:`{3,}|~{3,}).*)$", re.M)
    start = 0
    found = active = False
    blocks = []
    while match := marker.search(text, start):
        start = match.end()
        if match["line"] is None:
            continue
        line = match["line"].rstrip()
        if line.startswith("#"):
            active = line == "## Visual contract"
            if active and found:
                raise ValueError("keep only one ## Visual contract section")
            found |= active
            continue
        fence = re.match(r"`+|~+", line)[0]
        close = re.compile(rf"^ {{0,3}}{fence[0]}{{{len(fence)},}}[ \t]*$", re.M).search(text, start)
        if close is None:
            raise ValueError("close the Markdown code fence")
        if active and line[len(fence):].strip() == "json":
            blocks.append((text[start:close.start()], start))
        start = close.end()
    if len(blocks) != 1:
        raise ValueError("provide one ## Visual contract section with one fenced json block")
    block, position = blocks[0]
    return block, text.count("\n", 0, position)


def valid_path_component(part: str) -> bool:
    """Use the same portable file names for project resources and starter paths."""
    if not part or part.endswith((" ", ".")) or re.search(r'[<>:"/\\|?*\x00-\x1f]', part):
        return False
    stem = part.partition(".")[0].rstrip()
    return not re.fullmatch(r"CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(?:LPT|COM)[0-9¹²³]", stem, re.I)


def _local_file(root: Path, relative: str, *, asset=False) -> Path:
    """Inspect metadata one component at a time without following links."""
    parts = relative.replace("\\", "/").removeprefix("./").split("/")
    for part in parts:
        if not valid_path_component(part):
            raise ValueError("use a project-relative file path without traversal or device names")
    path = root
    for part in parts:
        path /= part
        try:
            info = path.lstat()
        except FileNotFoundError:
            if asset:
                # Asset existence and contents are outside declaration coverage.
                return root.joinpath(*parts)
            raise
        if (stat.S_ISLNK(info.st_mode)
                or getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT):
            raise ValueError("replace linked paths with regular local files")
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ValueError("expected a regular file without hard links")
    return path


def _read_module(root: Path, name: str) -> dict:
    path = _local_file(root, f"design/{name}.md")
    text = path.read_text(encoding="utf-8-sig")
    block, offset = _contract_block(text)
    try:
        data = json.loads(block, object_pairs_hook=_Object,
                          parse_constant=_reject_constant, parse_float=Decimal)
    except json.JSONDecodeError as exc:
        raise _Invalid("$", f"invalid JSON at column {exc.colno}: {exc.msg}",
                       line=offset + exc.lineno) from exc
    _unique_keys(data)
    if not isinstance(data, dict):
        raise ValueError("expected a contract object")
    if type(data.get("version")) is not int or data["version"] != VERSION:
        raise _Invalid("version", f"expected supported integer version {VERSION}")
    if data.get("module") != name:
        raise _Invalid("module", f"set module to '{name}' to match the filename")
    if not isinstance(data.get("items"), list):
        raise _Invalid("items", "provide an array of records")
    return data


class _Module:
    def __init__(self, root: Path, name: str):
        self.root = root
        self.name = name
        self.ids = set()
        self.refs = []
        self.diagnostics = []

    def issue(self, field, message, *, rule="visual-contract", severity="ERROR", **location):
        self.diagnostics.append({
            "module": self.name, "field": field, "severity": severity,
            "rule": rule, "message": message, **location,
        })

    def identifier(self, value, field, seen=None):
        if not isinstance(value, str) or not IDENTIFIER.fullmatch(value):
            self.issue(field, "use a stable identifier matching [a-z][a-z0-9-]*")
            return False
        if seen is not None:
            if value in seen:
                self.issue(field, f"duplicate '{value}', choose a unique identifier")
                return False
            seen.add(value)
        return True

    def objects(self, values, field, *, required=False):
        if not isinstance(values, list) or (required and not values):
            self.issue(field, "provide a nonempty array" if required else "provide an array")
            return
        for index, value in enumerate(values):
            path = f"{field}[{index}]"
            if isinstance(value, dict):
                yield path, value
            else:
                self.issue(path, "expected an object")

    def collect(self, items):
        if not items:
            self.issue("items", "empty draft, add a record before sign-off",
                       rule="visual-draft", severity="WARN")
        for field, item in self.objects(items, "items"):
            self.identifier(item.get("id"), f"{field}.id", self.ids)
            for key in TEXT_FIELDS[self.name]:
                if not _text(item.get(key)):
                    self.issue(f"{field}.{key}", "provide nonempty text")
            fallback = item.get("fallback")
            if not _text(fallback) or fallback.strip().casefold() in ("none", "tbd", "todo", "n/a", "无", "待定"):
                self.issue(f"{field}.fallback", "describe an accessible alternative when the effect is unavailable")
            if self.name == "shaders":
                self.parameters(item.get("parameters"), f"{field}.parameters")
                self.resources(item.get("textures"), f"{field}.textures")
            elif self.name == "scenes":
                self.chapters(item.get("chapters"), f"{field}.chapters")
                self.resources(item.get("resources"), f"{field}.resources")
                self.parameters(item.get("budget"), f"{field}.budget", budget=True)
            for path, ref in self.objects(item.get("refs"), f"{field}.refs"):
                target = ref.get("module")
                if target not in MODULES:
                    self.issue(f"{path}.module", "choose effects, shaders or scenes")
                elif self.identifier(ref.get("id"), f"{path}.id"):
                    self.refs.append((path, target, ref["id"]))

    def chapters(self, chapters, field):
        if not isinstance(chapters, list) or not chapters:
            self.issue(field, "list chapter names in reading order")
            return
        seen = set()
        for index, chapter in enumerate(chapters):
            if not _text(chapter) or chapter.strip() in seen:
                self.issue(f"{field}[{index}]", "provide a distinct, nonempty chapter name")
            else:
                seen.add(chapter.strip())

    def resources(self, resources, field):
        for path, resource in self.objects(resources, field):
            source = resource.get("source")
            if not _text(source):
                self.issue(f"{path}.source", "declare an asset source or use generated")
            if source == "generated":
                if "path" in resource:
                    self.issue(f"{path}.path", "remove the path from this generated resource")
                self.parameters(resource.get("parameters"), f"{path}.parameters", generated=True)
            else:
                if "parameters" in resource:
                    self.issue(f"{path}.parameters", "only generated resources take parameters")
                if not _text(resource.get("path")):
                    self.issue(f"{path}.path", "provide a project-relative asset path")
                    continue
                try:
                    _local_file(self.root, resource["path"], asset=True)
                except (OSError, ValueError):
                    self.issue(f"{path}.path", "use a safe relative file path without links or traversal")

    def parameters(self, values, field, *, budget=False, generated=False):
        seen = set()
        for path, param in self.objects(values, field, required=budget or generated):
            self.identifier(param.get("name"), f"{path}.name", seen)
            kind, value, unit = param.get("type"), param.get("value"), param.get("unit")
            if kind not in ("integer", "number"):
                self.issue(f"{path}.type", "use integer or number")
            elif unit in ("count", "bytes") and kind != "integer":
                self.issue(f"{path}.type", f"{unit} requires type integer")
            limits = RANGES.get(unit) if isinstance(unit, str) else None
            if not limits:
                self.issue(f"{path}.unit", "choose one of " + ", ".join(RANGES))
            if type(value) not in (int, Decimal) or (kind == "integer" and type(value) is not int):
                self.issue(f"{path}.value", "provide a finite JSON number matching the declared type")
            elif budget and value <= 0:
                self.issue(f"{path}.value", "provide a positive resource budget")
            elif limits and not limits[0] <= value <= limits[1]:
                self.issue(f"{path}.value", f"use {limits[0]} to {limits[1]} {unit} inclusive")

    def resolve(self, modules):
        for path, target, identifier in self.refs:
            key = f"{target}/{identifier}"
            if target not in modules:
                self.issue(f"{path}.module", f"mount @design/{target}.md before referencing {key}",
                           rule="visual-reference")
            elif identifier not in modules[target].ids:
                matches = [f"{name}/{identifier}" for name, m in modules.items() if identifier in m.ids]
                if matches:
                    self.issue(f"{path}.module", f"no {key}, check target type against {', '.join(matches)}",
                               rule="visual-reference")
                else:
                    self.issue(f"{path}.id", f"missing {key}, reference an existing ID",
                               rule="visual-reference")


def check(root: Path, mounts: dict[str, list[int]]) -> dict:
    modules = {name: _Module(root, name) for name in mounts}
    checked = total = 0
    for name, module in modules.items():
        for line in mounts[name][1:]:
            module.issue("$", f"remove duplicate mount @design/{name}.md",
                         line=line, rule="invalid-module-mount")
        try:
            data = _read_module(root, name)
        except OSError:
            module.issue("$", f"provide a readable local file at @design/{name}.md",
                         line=mounts[name][0], rule="invalid-module-mount")
            continue
        except _Invalid as exc:
            module.issue(exc.field, str(exc), line=exc.line)
            continue
        except (RecursionError, InvalidOperation):
            module.issue("$", "reduce JSON nesting or numeric magnitude")
            continue
        except ValueError as exc:
            module.issue("$", str(exc))
            continue
        checked += 1
        total += len(data["items"])
        module.collect(data["items"])
    # Index first. A valid cycle needs no traversal or expansion.
    for module in modules.values():
        module.resolve(modules)
    return {
        "scope": list(mounts),
        "checked_modules": checked,
        "records": total,
        "zero_coverage": total == 0,
        "diagnostics": [d for module in modules.values() for d in module.diagnostics],
        "limits": "Declarations only. GPU support, rendered readability and asset rights are unverified.",
    }
