#!/usr/bin/env python3
"""Pure-stdlib DESIGN.md contract parser and read-only validation engine.

Parses stitch, theme, and legacy DESIGN.md files without third-party YAML
dependencies, masks Markdown code and HTML comments while preserving exact
1-based line numbers, and runs structural, contrast, and CSS token-drift
checks. Never writes project files.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import palette as colourway  # noqa: E402

COMPANION_MODULES = ("routes", "components", "icons", "motion", "interaction")
OUT_OF_SCOPE_3D_MODULES = frozenset(
    {"3d", "scene", "scenes", "shader", "shaders", "lighting", "webgl", "three", "threejs"}
)
VALID_STATUSES = ("seed", "draft", "verified")

DEFAULT_CATALOG = SCRIPTS_DIR.parent / "assets" / "catalog"
MAX_FILE_BYTES = 65536
MAX_FRONTMATTER_COLORS = 80
MAX_UNDECLARED_BODY_COLORS = 30

PROVENANCE_RE = re.compile(
    r"<!--\s*design-atlas:\s*entry=([^;\s]+);\s*source=([^;\s]+);[^>]*-->"
)
TOKEN_REF_RE = re.compile(r"\{([a-zA-Z][a-zA-Z0-9_-]*)\.([a-zA-Z0-9_-]+)\}")
MODULE_MOUNT_RE = re.compile(
    r"""(?:^|(?<=[\s(\[（【]))@([^\s)\]`'"<>，。；：！？）】》]+?\.md)(?=$|[\s)\],.;:!?，。；：！？）】》])""",
    re.MULTILINE,
)

HTML_TAGS = frozenset(
    {
        "br", "hr", "img", "a", "p", "div", "span", "details", "summary",
        "code", "pre", "kbd", "sup", "sub", "strong", "em", "small", "mark",
        "svg", "table", "tr", "td", "th", "ul", "ol", "li",
        "h1", "h2", "h3", "h4", "h5", "h6",
        "input", "button", "label", "form", "section", "header", "footer",
        "nav", "main", "article", "aside", "figure", "figcaption", "video",
        "source", "link", "meta", "style", "script",
    }
)
PLACEHOLDER_RE = re.compile(r"<([^<>\n]{1,80})>")
HTML_TAG_INNER_RE = re.compile(r"^/?([a-zA-Z][a-zA-Z0-9]*)(?:\s[^>]*)?/?$")
AUTOLINK_INNER_RE = re.compile(r"^(?:https?://|mailto:)", re.IGNORECASE)

ADAPT_HEADING_RE = re.compile(
    r"^(#{1,6})\s+.*(?:Adaptation\s+Boundary|迁移边界|适配边界)",
    re.IGNORECASE,
)
ANY_HEADING_RE = re.compile(r"^(#{1,6})\s+")
STRUCTURED_LINE_RE = re.compile(r"^\s*(?:\||(?:[-*+]|\d+\.)\s+)")
PILLAR_KEEP_RE = re.compile(r"(?:\bKeep\b|保留)", re.IGNORECASE)
PILLAR_REPLACE_RE = re.compile(r"(?:\bReplace\b|替换)", re.IGNORECASE)
PILLAR_NEVER_COPY_RE = re.compile(r"(?:\bNever\s+Copy\b|禁止照搬|严禁照搬)", re.IGNORECASE)

SUBJECTIVE_ZH_PHRASES = (
    "高级感",
    "呼吸感",
    "现代极简",
    "精致感",
    "科技感",
    "大气美观",
    "优雅简洁",
    "丝滑流畅",
    "极致体验",
    "时尚大气",
)
SUBJECTIVE_EN_PHRASES = (
    r"\bclean\s+and\s+modern\b",
    r"\bmodern\s+and\s+clean\b",
    r"\bsleek\s+and\s+modern\b",
    r"\bclean\s+aesthetic\b",
    r"\bmodern\s+aesthetic\b",
    r"\bpremium\s+feel\b",
    r"\bvisually\s+appealing\b",
    r"\buser-friendly\b",
    r"\bclean,\s*minimalist\b",
    r"\bairy\s+and\s+spacious\b",
    r"\bpolished\s+and\s+refined\b",
    r"\bsleek,\s*intuitive\b",
    r"\beffortlessly\s+elegant\b",
    r"\bshould\s+(?:feel|look|be)\s+(?:clean|modern|sleek|premium|elegant|nice|beautiful|intuitive|minimal)\b",
)
SUBJECTIVE_RE = re.compile(
    "|".join(
        [re.escape(p) for p in SUBJECTIVE_ZH_PHRASES] + list(SUBJECTIVE_EN_PHRASES)
    ),
    re.IGNORECASE,
)
LIST_OR_HEADING_NUM_PREFIX_RE = re.compile(r"^\s*(?:#{1,6}\s+)?(?:\d+(?:\.\d+)*[.)]?\s+)")
CONCRETE_ANCHOR_RE = re.compile(
    r"(?:"
    r"#[0-9a-fA-F]{3,8}\b"
    r"|\b(?:rgba?|hsla?|oklch)\s*\("
    r"|\{[a-zA-Z][a-zA-Z0-9_-]*\.[a-zA-Z0-9_-]+\}"
    r"|--[a-zA-Z0-9_-]+"
    r"|\d+(?:\.\d+)?"
    r")",
    re.IGNORECASE,
)

PALETTE_MANAGED_BLOCK_RE = re.compile(
    r"<!--\s*palette:begin\b[^>]*-->[\s\S]*?<!--\s*palette:end\b[^>]*-->",
    re.IGNORECASE,
)
RAW_COLOR_LITERAL_RE = re.compile(
    r"(?<![\w&-])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b"
    r"|\b(?:rgba?|hsla?|oklch)\([^)\n]+\)",
    re.IGNORECASE,
)

CONTRAST_BASE_PAIRS: tuple[tuple[str, str], ...] = (
    ("on-primary", "primary"),
    ("on-accent", "accent"),
    ("on-accent", "accent-fill"),
    ("ink", "canvas"),
    ("ink", "surface"),
    ("ink", "background"),
    ("ink", "paper"),
    ("text-primary", "canvas"),
    ("text-primary", "surface"),
    ("text-primary", "background"),
    ("body", "canvas"),
    ("body", "surface"),
    ("muted", "canvas"),
    ("muted", "surface"),
)
CONTRAST_PAIRS: tuple[tuple[str, str], ...] = (
    *CONTRAST_BASE_PAIRS,
    ("on-dark", "surface-dark"),
    *((f"{fg}-dark", f"{bg}-dark") for fg, bg in CONTRAST_BASE_PAIRS),
)

THEME_COLOR_ALIASES: dict[str, tuple[str, ...]] = {
    "canvas": ("--color-paper", "--paper"),
    "surface": ("--color-paper-2", "--paper-2"),
    "surface-strong": ("--color-paper-3", "--paper-3"),
    "primary": ("--color-accent", "--accent"),
    "on-primary": ("--color-accent-ink", "--accent-ink"),
    "ink-muted": ("--color-ink-2", "--ink-2"),
}

_INDEX_CACHE: dict[Path, dict] = {}
_UPSTREAM_DANGLING_CACHE: dict[tuple[Path, str], frozenset[tuple[str, str]]] = {}


class YamlParseError(ValueError):
    """Raised when YAML frontmatter cannot be parsed."""

    def __init__(self, message: str, line: int = 1) -> None:
        super().__init__(message)
        self.line = line


# ---------------------------------------------------------------------------
# Frontmatter splitting and pure-stdlib YAML parser
# ---------------------------------------------------------------------------


def split_frontmatter(text: str) -> tuple[str | None, str, int]:
    """Split optional YAML frontmatter from Markdown body.

    Strips an optional UTF-8 BOM and normalizes CRLF/CR to LF.
    Returns (fm_text_or_None, body, body_start_line_1based).
    Raises YamlParseError(line=1) if an opening '---' has no closing '---'.
    """
    if text.startswith("\ufeff"):
        text = text[1:]
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = normalized.split("\n")
    if lines and re.fullmatch(r"---[ \t]*", lines[0]):
        for idx in range(1, len(lines)):
            if re.fullmatch(r"---[ \t]*", lines[idx]):
                fm_text = "\n".join(lines[1:idx])
                body = "\n".join(lines[idx + 1 :])
                return fm_text, body, idx + 2
        raise YamlParseError("unterminated YAML frontmatter: missing closing '---'", line=1)
    return None, normalized, 1


def _indent_of(line: str, line_no: int) -> int:
    spaces = 0
    for ch in line:
        if ch == " ":
            spaces += 1
        elif ch == "\t":
            raise YamlParseError("tabs are not allowed in YAML indentation", line=line_no)
        else:
            break
    return spaces


def _is_blank_or_comment(line: str, line_no: int) -> bool:
    if line.strip() == "":
        return True
    ind = _indent_of(line, line_no)
    return line[ind:].startswith("#")


def _unescape_double_quoted(raw: str, line_no: int) -> str:
    out: list[str] = []
    i = 0
    n = len(raw)
    escapes = {
        '"': '"',
        "\\": "\\",
        "/": "/",
        "b": "\b",
        "f": "\f",
        "n": "\n",
        "r": "\r",
        "t": "\t",
        "0": "\0",
        " ": " ",
    }
    while i < n:
        ch = raw[i]
        if ch == "\\":
            if i + 1 >= n:
                raise YamlParseError("unterminated escape sequence in double-quoted string", line=line_no)
            nxt = raw[i + 1]
            if nxt in escapes:
                out.append(escapes[nxt])
                i += 2
            elif nxt == "u" and i + 5 < n:
                hex_part = raw[i + 2 : i + 6]
                if not re.fullmatch(r"[0-9a-fA-F]{4}", hex_part):
                    raise YamlParseError(f"invalid unicode escape \\u{hex_part}", line=line_no)
                out.append(chr(int(hex_part, 16)))
                i += 6
            elif nxt == "x" and i + 3 < n:
                hex_part = raw[i + 2 : i + 4]
                if not re.fullmatch(r"[0-9a-fA-F]{2}", hex_part):
                    raise YamlParseError(f"invalid hex escape \\x{hex_part}", line=line_no)
                out.append(chr(int(hex_part, 16)))
                i += 4
            else:
                out.append(nxt)
                i += 2
        else:
            out.append(ch)
            i += 1
    return "".join(out)


def _strip_inline_comment(text: str, line_no: int, *, in_flow: bool = False) -> str:
    """Strip quote-aware YAML inline comment (# preceded by whitespace or at start).

    In YAML, quotes only delimit strings when starting a scalar (or a flow token),
    so apostrophes inside plain scalars like "Anthropic's Claude" stay literal.
    """
    stripped_lead = text.lstrip(" \t")
    if not stripped_lead:
        return ""
    if not in_flow and stripped_lead[0] not in ('"', "'", "[", "{"):
        # Plain scalar: apostrophes and quotes are literal; only whitespace + '#' starts a comment
        for i, ch in enumerate(text):
            if ch == "#" and (i == 0 or text[i - 1] in (" ", "\t")):
                return text[:i].rstrip(" \t")
        return text.rstrip(" \t")

    in_single = False
    in_double = False
    can_open_quote = True
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if in_double:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_double = False
                can_open_quote = False
            i += 1
            continue
        if in_single:
            if ch == "'":
                if i + 1 < n and text[i + 1] == "'":
                    i += 2
                    continue
                in_single = False
                can_open_quote = False
            i += 1
            continue
        if can_open_quote and ch == '"':
            in_double = True
            i += 1
            continue
        if can_open_quote and ch == "'":
            in_single = True
            i += 1
            continue
        if ch == "#" and (i == 0 or text[i - 1] in (" ", "\t")):
            return text[:i].rstrip(" \t")
        can_open_quote = ch in (" ", "\t", "[", "{", ",", ":")
        i += 1
    if in_single or in_double:
        raise YamlParseError("unclosed quoted string", line=line_no)
    return text.rstrip(" \t")


def _parse_plain_scalar(text: str) -> object:
    if text == "" or text in ("null", "Null", "NULL", "~"):
        return None
    if text in ("true", "True", "TRUE"):
        return True
    if text in ("false", "False", "FALSE"):
        return False
    if re.fullmatch(r"[+-]?[0-9]+", text):
        try:
            return int(text)
        except ValueError:
            return text
    if re.fullmatch(r"[+-]?(?:[0-9]+\.[0-9]*|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", text):
        try:
            return float(text)
        except ValueError:
            return text
    return text


def _parse_scalar(text: str, line_no: int) -> object:
    cleaned = _strip_inline_comment(text, line_no).strip()
    if not cleaned:
        return None
    if cleaned[0] == '"':
        i = 1
        n = len(cleaned)
        while i < n:
            if cleaned[i] == "\\" and i + 1 < n:
                i += 2
                continue
            if cleaned[i] == '"':
                trailing = cleaned[i + 1 :].strip()
                if trailing:
                    raise YamlParseError(
                        f"unexpected trailing content after double-quoted string: {trailing!r}",
                        line=line_no,
                    )
                return _unescape_double_quoted(cleaned[1:i], line_no)
            i += 1
        raise YamlParseError("unclosed double-quoted string", line=line_no)
    if cleaned[0] == "'":
        i = 1
        n = len(cleaned)
        chars: list[str] = []
        while i < n:
            if cleaned[i] == "'":
                if i + 1 < n and cleaned[i + 1] == "'":
                    chars.append("'")
                    i += 2
                    continue
                trailing = cleaned[i + 1 :].strip()
                if trailing:
                    raise YamlParseError(
                        f"unexpected trailing content after single-quoted string: {trailing!r}",
                        line=line_no,
                    )
                return "".join(chars)
            chars.append(cleaned[i])
            i += 1
        raise YamlParseError("unclosed single-quoted string", line=line_no)
    return _parse_plain_scalar(cleaned)


def _split_mapping_line(content: str, line_no: int) -> tuple[str, str] | None:
    """Split 'key: value' (supporting quoted keys) or return None if not a mapping line."""
    if not content:
        return None
    if content[0] == '"':
        i = 1
        n = len(content)
        while i < n:
            if content[i] == "\\" and i + 1 < n:
                i += 2
                continue
            if content[i] == '"':
                key = _unescape_double_quoted(content[1:i], line_no)
                rest = content[i + 1 :].lstrip(" ")
                if rest.startswith(":"):
                    after = rest[1:]
                    if after == "" or after[0] in (" ", "\t"):
                        return key, after.lstrip(" \t")
                return None
            i += 1
        raise YamlParseError("unclosed double-quoted mapping key", line=line_no)
    if content[0] == "'":
        i = 1
        n = len(content)
        chars: list[str] = []
        while i < n:
            if content[i] == "'":
                if i + 1 < n and content[i + 1] == "'":
                    chars.append("'")
                    i += 2
                    continue
                key = "".join(chars)
                rest = content[i + 1 :].lstrip(" ")
                if rest.startswith(":"):
                    after = rest[1:]
                    if after == "" or after[0] in (" ", "\t"):
                        return key, after.lstrip(" \t")
                return None
            chars.append(content[i])
            i += 1
        raise YamlParseError("unclosed single-quoted mapping key", line=line_no)
    if content[0] in ("[", "{"):
        return None
    in_single = False
    in_double = False
    i = 0
    n = len(content)
    while i < n:
        ch = content[i]
        if in_double:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_double = False
            i += 1
            continue
        if in_single:
            if ch == "'":
                if i + 1 < n and content[i + 1] == "'":
                    i += 2
                    continue
                in_single = False
            i += 1
            continue
        if ch == '"':
            in_double = True
        elif ch == "'":
            in_single = True
        elif ch == "#" and (i == 0 or content[i - 1] in (" ", "\t")):
            return None
        elif ch == ":" and (i + 1 == n or content[i + 1] in (" ", "\t")):
            key = content[:i].strip()
            if not key:
                raise YamlParseError("empty mapping key before ':'", line=line_no)
            return key, content[i + 1 :].lstrip(" \t")
        i += 1
    return None


class _FlowParser:
    """Recursive parser for YAML flow lists [...] and flow maps {...}."""

    def __init__(self, text: str, line_no: int) -> None:
        self.text = text
        self.line_no = line_no
        self.pos = 0
        self.n = len(text)

    def _skip_ws(self) -> None:
        while self.pos < self.n and self.text[self.pos] in " \t\n":
            self.pos += 1

    def parse(self) -> object:
        self._skip_ws()
        value = self._parse_value(in_map_key=False)
        self._skip_ws()
        if self.pos < self.n:
            raise YamlParseError(
                f"unexpected trailing token in flow syntax: {self.text[self.pos:]!r}",
                line=self.line_no,
            )
        return value

    def _parse_value(self, *, in_map_key: bool) -> object:
        self._skip_ws()
        if self.pos >= self.n:
            raise YamlParseError("unexpected end of flow syntax", line=self.line_no)
        ch = self.text[self.pos]
        if ch == "[":
            return self._parse_list()
        if ch == "{":
            return self._parse_map()
        if ch == '"':
            return self._parse_double_quoted()
        if ch == "'":
            return self._parse_single_quoted()
        if ch in ("]", "}", ","):
            raise YamlParseError(f"unexpected {ch!r} in flow syntax", line=self.line_no)
        return self._parse_plain(in_map_key=in_map_key)

    def _parse_double_quoted(self) -> str:
        self.pos += 1
        start = self.pos
        while self.pos < self.n:
            ch = self.text[self.pos]
            if ch == "\\" and self.pos + 1 < self.n:
                self.pos += 2
                continue
            if ch == '"':
                raw = self.text[start : self.pos]
                self.pos += 1
                return _unescape_double_quoted(raw, self.line_no)
            self.pos += 1
        raise YamlParseError("unclosed double-quoted string in flow syntax", line=self.line_no)

    def _parse_single_quoted(self) -> str:
        self.pos += 1
        chars: list[str] = []
        while self.pos < self.n:
            ch = self.text[self.pos]
            if ch == "'":
                if self.pos + 1 < self.n and self.text[self.pos + 1] == "'":
                    chars.append("'")
                    self.pos += 2
                    continue
                self.pos += 1
                return "".join(chars)
            chars.append(ch)
            self.pos += 1
        raise YamlParseError("unclosed single-quoted string in flow syntax", line=self.line_no)

    def _parse_plain(self, *, in_map_key: bool) -> object:
        start = self.pos
        while self.pos < self.n:
            ch = self.text[self.pos]
            if ch in (",", "]", "}", "[", "{"):
                break
            if in_map_key and ch == ":":
                if self.pos + 1 == self.n or self.text[self.pos + 1] in " \t\n,]}":
                    break
            self.pos += 1
        raw = self.text[start : self.pos].strip()
        if not raw:
            raise YamlParseError("empty token in flow syntax", line=self.line_no)
        return _parse_plain_scalar(raw)

    def _parse_list(self) -> list[object]:
        self.pos += 1  # consume '['
        items: list[object] = []
        self._skip_ws()
        if self.pos < self.n and self.text[self.pos] == "]":
            self.pos += 1
            return items
        while True:
            self._skip_ws()
            if self.pos >= self.n:
                raise YamlParseError("unclosed '[' in flow list", line=self.line_no)
            items.append(self._parse_value(in_map_key=False))
            self._skip_ws()
            if self.pos >= self.n:
                raise YamlParseError("unclosed '[' in flow list", line=self.line_no)
            ch = self.text[self.pos]
            if ch == ",":
                self.pos += 1
                self._skip_ws()
                if self.pos < self.n and self.text[self.pos] == "]":
                    self.pos += 1
                    return items
            elif ch == "]":
                self.pos += 1
                return items
            else:
                raise YamlParseError(
                    f"expected ',' or ']' in flow list, got {ch!r}",
                    line=self.line_no,
                )

    def _parse_map(self) -> dict[object, object]:
        self.pos += 1  # consume '{'
        out: dict[object, object] = {}
        self._skip_ws()
        if self.pos < self.n and self.text[self.pos] == "}":
            self.pos += 1
            return out
        while True:
            self._skip_ws()
            if self.pos >= self.n:
                raise YamlParseError("unclosed '{' in flow map", line=self.line_no)
            key = self._parse_value(in_map_key=True)
            self._skip_ws()
            if self.pos >= self.n or self.text[self.pos] != ":":
                raise YamlParseError("expected ':' in flow map", line=self.line_no)
            self.pos += 1
            self._skip_ws()
            if self.pos < self.n and self.text[self.pos] in (",", "}"):
                val: object = None
            else:
                val = self._parse_value(in_map_key=False)
            out[key] = val
            self._skip_ws()
            if self.pos >= self.n:
                raise YamlParseError("unclosed '{' in flow map", line=self.line_no)
            ch = self.text[self.pos]
            if ch == ",":
                self.pos += 1
                self._skip_ws()
                if self.pos < self.n and self.text[self.pos] == "}":
                    self.pos += 1
                    return out
            elif ch == "}":
                self.pos += 1
                return out
            else:
                raise YamlParseError(
                    f"expected ',' or '}}' in flow map, got {ch!r}",
                    line=self.line_no,
                )


BLOCK_SCALAR_RE = re.compile(r"^([|>])(?:([+-])([1-9])?|([1-9])([+-])?)?$")


def _flow_depth_delta(text: str, line_no: int) -> int:
    """Return net bracket/brace depth change outside quoted strings."""
    depth = 0
    in_single = False
    in_double = False
    can_open_quote = True
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if in_double:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == '"':
                in_double = False
                can_open_quote = False
            i += 1
            continue
        if in_single:
            if ch == "'":
                if i + 1 < n and text[i + 1] == "'":
                    i += 2
                    continue
                in_single = False
                can_open_quote = False
            i += 1
            continue
        if can_open_quote and ch == '"':
            in_double = True
        elif can_open_quote and ch == "'":
            in_single = True
        elif ch in ("[", "{"):
            depth += 1
            can_open_quote = True
        elif ch in ("]", "}"):
            depth -= 1
            can_open_quote = False
        else:
            can_open_quote = ch in (" ", "\t", ",", ":")
        i += 1
    if in_single or in_double:
        raise YamlParseError("unclosed quoted string in flow collection", line=line_no)
    return depth


def _is_seq_line(content: str) -> bool:
    return content == "-" or content.startswith(("- ", "-\t"))


class _YamlParser:
    def __init__(self, fm_text: str, start_line: int) -> None:
        raw_lines = fm_text.split("\n")
        self.lines: list[tuple[int, str]] = [
            (start_line + idx, line) for idx, line in enumerate(raw_lines)
        ]
        self.n = len(self.lines)
        self.pos = 0
        self.line_map: dict[str, int] = {}

    def _skip_ignorable(self) -> None:
        while self.pos < self.n:
            line_no, line = self.lines[self.pos]
            if _is_blank_or_comment(line, line_no):
                self.pos += 1
            else:
                break

    def parse(self) -> tuple[object, dict[str, int]]:
        self._skip_ignorable()
        if self.pos >= self.n:
            return None, self.line_map
        line_no, line = self.lines[self.pos]
        root_indent = _indent_of(line, line_no)
        content = line[root_indent:]
        if _is_seq_line(content):
            result: object = self._parse_sequence(root_indent, "")
        elif content.startswith(("[", "{")):
            self.pos += 1
            result = self._parse_flow_stream(content, line_no)
        elif _split_mapping_line(content, line_no) is not None:
            result = self._parse_mapping(root_indent, "")
        else:
            self.pos += 1
            result = _parse_scalar(content, line_no)
        self._skip_ignorable()
        if self.pos < self.n:
            rem_line_no, _ = self.lines[self.pos]
            raise YamlParseError("unexpected indentation or trailing YAML content", line=rem_line_no)
        return result, self.line_map

    def _parse_flow_stream(self, first_chunk: str, start_line: int) -> object:
        stripped = _strip_inline_comment(first_chunk, start_line, in_flow=True)
        parts = [stripped]
        depth = _flow_depth_delta(stripped, start_line)
        while depth > 0:
            if self.pos >= self.n:
                raise YamlParseError("unclosed flow collection", line=start_line)
            ln, raw = self.lines[self.pos]
            self.pos += 1
            if raw.strip() == "":
                continue
            _indent_of(raw, ln)
            chunk = _strip_inline_comment(raw.strip(), ln, in_flow=True)
            if not chunk:
                continue
            parts.append(chunk)
            depth += _flow_depth_delta(chunk, ln)
        joined = " ".join(parts)
        return _FlowParser(joined, start_line).parse()

    def _parse_block_scalar(self, header: str, parent_indent: int) -> str:
        m = BLOCK_SCALAR_RE.fullmatch(header)
        if not m:
            raise YamlParseError(f"invalid block scalar header {header!r}", line=self.lines[self.pos - 1][0])
        style = m.group(1)
        chomp = m.group(2) or m.group(5) or ""
        indent_str = m.group(3) or m.group(4)
        block_indent: int | None = (
            parent_indent + int(indent_str) if indent_str else None
        )
        raw_collected: list[tuple[int, str, bool]] = []  # (line_no, raw_line, is_blank)
        while self.pos < self.n:
            ln, raw = self.lines[self.pos]
            if raw.strip() == "":
                raw_collected.append((ln, raw, True))
                self.pos += 1
                continue
            # Leading spaces before block_indent cannot contain tabs
            spaces = 0
            for ch in raw:
                if ch == " ":
                    spaces += 1
                elif ch == "\t":
                    if block_indent is None or spaces < block_indent:
                        raise YamlParseError("tabs are not allowed in YAML indentation", line=ln)
                    break
                else:
                    break
            if block_indent is None:
                if spaces <= parent_indent:
                    break
                block_indent = spaces
            elif spaces < block_indent:
                break
            raw_collected.append((ln, raw, False))
            self.pos += 1

        if block_indent is None:
            if chomp == "+":
                return "\n" * len(raw_collected)
            return ""

        # Trim trailing blank lines for chomping calculation
        trailing_blanks = 0
        while raw_collected and raw_collected[-1][2]:
            raw_collected.pop()
            trailing_blanks += 1

        content_lines: list[str] = []
        for _ln, raw, is_blank in raw_collected:
            if is_blank:
                content_lines.append("")
            else:
                content_lines.append(raw[block_indent:])

        if not content_lines:
            if chomp == "+":
                return "\n" * trailing_blanks
            return ""

        if style == "|":
            body = "\n".join(content_lines)
        else:
            # Folded scalar '>'
            folded: list[str] = []
            idx = 0
            total = len(content_lines)
            while idx < total:
                cur = content_lines[idx]
                if cur == "":
                    folded.append("\n")
                    idx += 1
                    continue
                is_more_indented = cur[0] in (" ", "\t")
                folded.append(cur)
                if idx + 1 < total:
                    nxt = content_lines[idx + 1]
                    if nxt == "":
                        # Blank line ends paragraph; collapse one newline unless more-indented
                        if is_more_indented:
                            folded.append("\n")
                    elif is_more_indented or nxt[0] in (" ", "\t"):
                        folded.append("\n")
                    else:
                        folded.append(" ")
                idx += 1
            body = "".join(folded)

        if chomp == "-":
            return body
        if chomp == "+":
            return body + "\n" + ("\n" * trailing_blanks)
        return body + "\n"

    def _parse_value_after_colon(
        self, rest: str, line_no: int, key_indent: int, full_key: str
    ) -> object:
        if rest:
            stripped = _strip_inline_comment(rest, line_no).strip()
            if not stripped:
                return self._parse_nested_or_none(key_indent, full_key)
            if BLOCK_SCALAR_RE.fullmatch(stripped):
                return self._parse_block_scalar(stripped, key_indent)
            if stripped[0] in ("[", "{"):
                return self._parse_flow_stream(rest, line_no)
            return _parse_scalar(rest, line_no)
        return self._parse_nested_or_none(key_indent, full_key)

    def _parse_nested_or_none(self, key_indent: int, full_key: str) -> object:
        self._skip_ignorable()
        if self.pos >= self.n:
            return None
        next_ln, next_raw = self.lines[self.pos]
        next_ind = _indent_of(next_raw, next_ln)
        next_content = next_raw[next_ind:]
        if next_ind > key_indent:
            if _is_seq_line(next_content):
                return self._parse_sequence(next_ind, full_key)
            if next_content.startswith(("[", "{")):
                self.pos += 1
                return self._parse_flow_stream(next_content, next_ln)
            return self._parse_mapping(next_ind, full_key)
        if next_ind == key_indent and _is_seq_line(next_content):
            return self._parse_sequence(next_ind, full_key)
        return None

    def _parse_mapping(self, expected_indent: int, prefix: str) -> dict[str, object]:
        out: dict[str, object] = {}
        while self.pos < self.n:
            self._skip_ignorable()
            if self.pos >= self.n:
                break
            line_no, line = self.lines[self.pos]
            ind = _indent_of(line, line_no)
            if ind < expected_indent:
                break
            if ind > expected_indent:
                raise YamlParseError(
                    f"unexpected indentation (got {ind}, expected {expected_indent})",
                    line=line_no,
                )
            content = line[ind:]
            if _is_seq_line(content):
                break
            pair = _split_mapping_line(content, line_no)
            if pair is None:
                raise YamlParseError("expected 'key: value' mapping entry", line=line_no)
            key, rest = pair
            full_key = f"{prefix}.{key}" if prefix else key
            self.line_map[full_key] = line_no
            self.pos += 1
            out[key] = self._parse_value_after_colon(rest, line_no, expected_indent, full_key)
        return out

    def _parse_sequence(self, expected_indent: int, prefix: str) -> list[object]:
        items: list[object] = []
        while self.pos < self.n:
            self._skip_ignorable()
            if self.pos >= self.n:
                break
            line_no, line = self.lines[self.pos]
            ind = _indent_of(line, line_no)
            if ind < expected_indent:
                break
            if ind > expected_indent:
                raise YamlParseError(
                    f"unexpected indentation in sequence (got {ind}, expected {expected_indent})",
                    line=line_no,
                )
            content = line[ind:]
            if not _is_seq_line(content):
                break
            after_dash = content[1:]
            if after_dash.startswith("\t"):
                raise YamlParseError("tabs are not allowed after '-' in sequence", line=line_no)
            ws_len = len(after_dash) - len(after_dash.lstrip(" "))
            item_indent = ind + 1 + ws_len
            rest = after_dash[ws_len:]
            self.pos += 1
            stripped = _strip_inline_comment(rest, line_no).strip() if rest else ""
            if not stripped:
                self._skip_ignorable()
                if self.pos < self.n:
                    nln, nraw = self.lines[self.pos]
                    nind = _indent_of(nraw, nln)
                    ncontent = nraw[nind:]
                    if nind > expected_indent:
                        if _is_seq_line(ncontent):
                            items.append(self._parse_sequence(nind, prefix))
                        elif ncontent.startswith(("[", "{")):
                            self.pos += 1
                            items.append(self._parse_flow_stream(ncontent, nln))
                        else:
                            items.append(self._parse_mapping(nind, prefix))
                        continue
                items.append(None)
                continue
            if BLOCK_SCALAR_RE.fullmatch(stripped):
                items.append(self._parse_block_scalar(stripped, expected_indent))
                continue
            if stripped[0] in ("[", "{"):
                items.append(self._parse_flow_stream(rest, line_no))
                continue
            pair = _split_mapping_line(rest, line_no)
            if pair is not None:
                key, val_rest = pair
                entry: dict[str, object] = {}
                entry[key] = self._parse_value_after_colon(val_rest, line_no, item_indent, "")
                # Merge any following keys at item_indent into this mapping item
                self._skip_ignorable()
                if self.pos < self.n:
                    nln, nraw = self.lines[self.pos]
                    nind = _indent_of(nraw, nln)
                    if nind == item_indent and not _is_seq_line(nraw[nind:]):
                        entry.update(self._parse_mapping(item_indent, ""))
                items.append(entry)
                continue
            items.append(_parse_scalar(rest, line_no))
        return items


def parse_yaml_frontmatter(fm_text: str, start_line: int = 2) -> tuple[object, dict[str, int]]:
    """Parse YAML frontmatter with pure stdlib and return (data, line_map)."""
    parser = _YamlParser(fm_text, start_line)
    return parser.parse()


# ---------------------------------------------------------------------------
# Line-preserving Markdown code and HTML comment masking
# ---------------------------------------------------------------------------


def _mask_fenced_blocks(text: str) -> str:
    """Replace non-newline characters inside fenced code blocks with spaces."""
    lines = text.split("\n")
    out: list[str] = []
    fence_char: str | None = None
    fence_len = 0
    for line in lines:
        if fence_char is None:
            m = re.match(r"^[ ]*(`{3,}|~{3,})(.*)$", line)
            if m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
                fence_char = m.group(1)[0]
                fence_len = len(m.group(1))
                out.append(" " * len(line))
            else:
                out.append(line)
        else:
            out.append(" " * len(line))
            close_re = re.compile(
                rf"^[ ]*{re.escape(fence_char)}{{{fence_len},}}[ \t]*$"
            )
            if close_re.match(line):
                fence_char = None
                fence_len = 0
    return "\n".join(out)


def _mask_inline_code_segment(segment: str) -> str:
    """Mask inline backtick code spans within one paragraph segment."""
    chars = list(segment)
    n = len(segment)
    i = 0
    while i < n:
        if segment[i] == "`":
            j = i
            while j < n and segment[j] == "`":
                j += 1
            ticks = j - i
            k = j
            close_end = -1
            while k < n:
                if segment[k] == "`":
                    end = k
                    while end < n and segment[end] == "`":
                        end += 1
                    if end - k == ticks:
                        close_end = end
                        break
                    k = end
                else:
                    k += 1
            if close_end != -1:
                for p in range(i, close_end):
                    if chars[p] != "\n":
                        chars[p] = " "
                i = close_end
            else:
                i = j
        else:
            i += 1
    return "".join(chars)


def mask_markdown_code(text: str) -> str:
    """Mask fenced code blocks and inline backtick code spans, preserving line numbers.

    Inline backtick spans are bounded by blank lines (CommonMark paragraph boundaries)
    so an unclosed backtick in one paragraph never corrupts later paragraphs.
    """
    no_fences = _mask_fenced_blocks(text)
    # Split on blank-line separators while preserving exact separators
    parts = re.split(r"(\n[ \t]*\n)", no_fences)
    masked_parts = [
        part if idx % 2 == 1 else _mask_inline_code_segment(part)
        for idx, part in enumerate(parts)
    ]
    return "".join(masked_parts)


def mask_html_comments(text: str) -> str:
    """Replace non-newline characters inside <!-- ... --> comments with spaces."""
    return re.sub(
        r"<!--[\s\S]*?-->",
        lambda m: re.sub(r"[^\n]", " ", m.group(0)),
        text,
    )


# ---------------------------------------------------------------------------
# Color, contrast, and token-drift helpers
# ---------------------------------------------------------------------------


def _dc():
    import design_catalog as dc  # noqa: PLC0415

    return dc


def _parse_alpha_token(raw: str) -> float | None:
    s = raw.strip()
    try:
        if s.endswith("%"):
            val = float(s[:-1].strip()) / 100.0
        else:
            val = float(s)
    except ValueError:
        return None
    if 0.0 <= val <= 1.0:
        return val
    return None


def _parse_color_with_alpha(value: str) -> tuple[str, float] | None:
    """Parse CSS color string into (uppercase #RRGGBB, alpha 0..1) or None."""
    if not isinstance(value, str):
        return None
    v = value.strip()
    if not v:
        return None
    low = v.lower()
    dc = _dc()

    m = re.fullmatch(r"#([0-9a-f]{3}|[0-9a-f]{4}|[0-9a-f]{6}|[0-9a-f]{8})", low)
    if m:
        h = m.group(1)
        if len(h) == 3:
            rgb_hex = "#" + "".join(c * 2 for c in h).upper()
            return rgb_hex, 1.0
        if len(h) == 4:
            rgb_hex = "#" + "".join(c * 2 for c in h[:3]).upper()
            alpha = int(h[3] * 2, 16) / 255.0
            return rgb_hex, alpha
        if len(h) == 6:
            return f"#{h.upper()}", 1.0
        return f"#{h[:6].upper()}", int(h[6:8], 16) / 255.0

    m = re.fullmatch(r"rgba?\(([^)]+)\)", low)
    if m:
        inner = m.group(1).strip()
        alpha = 1.0
        if "/" in inner:
            left, right = inner.split("/", 1)
            parsed_alpha = _parse_alpha_token(right)
            if parsed_alpha is None:
                return None
            alpha = parsed_alpha
            rgb_parts = re.split(r"[\s,]+", left.strip())
        else:
            rgb_parts = [p for p in re.split(r"[\s,]+", inner) if p]
            if len(rgb_parts) == 4:
                parsed_alpha = _parse_alpha_token(rgb_parts[3])
                if parsed_alpha is None:
                    return None
                alpha = parsed_alpha
        detail = dc.color_detail(v)
        if detail is None:
            return None
        return detail["hex"].upper(), alpha

    m = re.fullmatch(r"hsla?\(([^)]+)\)", low)
    if m:
        inner = m.group(1).strip()
        alpha = 1.0
        if "/" in inner:
            _left, right = inner.split("/", 1)
            parsed_alpha = _parse_alpha_token(right)
            if parsed_alpha is None:
                return None
            alpha = parsed_alpha
        else:
            parts = [p for p in re.split(r"[\s,]+", inner) if p]
            if len(parts) == 4:
                parsed_alpha = _parse_alpha_token(parts[3])
                if parsed_alpha is None:
                    return None
                alpha = parsed_alpha
        detail = dc.color_detail(v)
        if detail is None:
            return None
        return detail["hex"].upper(), alpha

    m = re.fullmatch(r"oklch\(([^)]+)\)", low)
    if m:
        inner = m.group(1).strip()
        alpha = 1.0
        if "/" in inner:
            left, right = inner.split("/", 1)
            parsed_alpha = _parse_alpha_token(right)
            if parsed_alpha is None:
                return None
            alpha = parsed_alpha
            base = f"oklch({left.strip()})"
        else:
            base = v
        detail = dc.color_detail(base)
        if detail is None:
            return None
        return detail["hex"].upper(), alpha

    return None


def _normalize_color_key(value: str) -> str:
    parsed = _parse_color_with_alpha(value)
    if parsed is not None:
        rgb_hex, alpha = parsed
        return f"{rgb_hex.lower()}@{round(alpha, 2):.2f}"
    return re.sub(r"\s+", " ", value.strip().lower())


def _colors_equal(a: str, b: str) -> bool:
    pa = _parse_color_with_alpha(a)
    pb = _parse_color_with_alpha(b)
    if pa is not None and pb is not None:
        return pa[0].lower() == pb[0].lower() and abs(pa[1] - pb[1]) <= 0.01
    return re.sub(r"\s+", " ", a.strip().lower()) == re.sub(r"\s+", " ", b.strip().lower())


def _normalize_dimension(value: object) -> str:
    text = re.sub(r"\s+", " ", str(value).strip().lower())
    m = re.fullmatch(r"([+-]?(?:\d+\.?\d*|\.\d+))\s*([a-z%]*)", text)
    if not m:
        return text
    num = float(m.group(1))
    unit = m.group(2)
    if num == 0.0:
        return "0"
    if num.is_integer():
        num_str = str(int(num))
    else:
        num_str = f"{num:.6f}".rstrip("0").rstrip(".")
    return f"{num_str}{unit}"


def _normalize_font_family(value: object) -> str:
    parts = [p.strip() for p in str(value).split(",")]
    cleaned: list[str] = []
    for part in parts:
        if len(part) >= 2 and part[0] == part[-1] and part[0] in ('"', "'"):
            part = part[1:-1]
        part = re.sub(r"\s+", " ", part.strip()).lower()
        if part:
            cleaned.append(part)
    return ", ".join(cleaned)


def _resolve_fm_token_ref(value: object, fm: dict[str, object]) -> str | None:
    """Resolve a frontmatter string or single {group.key} reference to a concrete string."""
    if not isinstance(value, str):
        return None
    cur = value.strip()
    for _ in range(4):
        m = TOKEN_REF_RE.fullmatch(cur)
        if not m:
            break
        group, key = m.group(1), m.group(2)
        norm_group = "components" if group == "component" else group
        table = fm.get(norm_group)
        if not isinstance(table, dict) or key not in table:
            break
        target = table[key]
        if not isinstance(target, str):
            break
        cur = target.strip()
    return cur


# ---------------------------------------------------------------------------
# Upstream catalog dangling-ref baseline (general, non-hardcoded)
# ---------------------------------------------------------------------------


def _load_catalog_index(catalog_dir: Path) -> dict | None:
    resolved = catalog_dir.resolve()
    if resolved in _INDEX_CACHE:
        return _INDEX_CACHE[resolved]
    index_path = resolved / "index.json"
    if not index_path.is_file():
        return None
    try:
        data = json.loads(index_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    _INDEX_CACHE[resolved] = data
    return data


def _token_exists(fm: dict[str, object], group: str, token: str) -> bool:
    norm_group = "components" if group == "component" else group
    table = fm.get(norm_group)
    if isinstance(table, dict) and token in table:
        return True
    if group != norm_group:
        alt = fm.get(group)
        if isinstance(alt, dict) and token in alt:
            return True
    return False


def _upstream_dangling_body_refs(
    raw_text: str, catalog_dir: Path | None
) -> frozenset[tuple[str, str]]:
    """Collect pre-existing dangling (norm_group, token) body refs for an upstream entry."""
    m = PROVENANCE_RE.search(raw_text)
    if not m:
        return frozenset()
    entry_id, source = m.group(1), m.group(2)
    if source == "first-party":
        return frozenset()
    cat = (catalog_dir or DEFAULT_CATALOG).resolve()
    cache_key = (cat, entry_id)
    if cache_key in _UPSTREAM_DANGLING_CACHE:
        return _UPSTREAM_DANGLING_CACHE[cache_key]
    index = _load_catalog_index(cat)
    if not index:
        return frozenset()
    entry = next(
        (e for e in index.get("entries", []) if e.get("id") == entry_id),
        None,
    )
    if entry is None or entry.get("source") == "first-party":
        _UPSTREAM_DANGLING_CACHE[cache_key] = frozenset()
        return frozenset()
    entry_path = cat / entry["path"]
    if not entry_path.is_file():
        _UPSTREAM_DANGLING_CACHE[cache_key] = frozenset()
        return frozenset()
    try:
        upstream_text = entry_path.read_text(encoding="utf-8")
        up_fm_text, up_body, _ = split_frontmatter(upstream_text)
        if up_fm_text is None:
            _UPSTREAM_DANGLING_CACHE[cache_key] = frozenset()
            return frozenset()
        up_fm, _ = parse_yaml_frontmatter(up_fm_text, start_line=2)
    except (OSError, YamlParseError):
        _UPSTREAM_DANGLING_CACHE[cache_key] = frozenset()
        return frozenset()
    if not isinstance(up_fm, dict):
        _UPSTREAM_DANGLING_CACHE[cache_key] = frozenset()
        return frozenset()
    masked = mask_html_comments(mask_markdown_code(up_body))
    dangling: set[tuple[str, str]] = set()
    for ref in TOKEN_REF_RE.finditer(masked):
        group, token = ref.group(1), ref.group(2)
        if not _token_exists(up_fm, group, token):
            norm_group = "components" if group == "component" else group
            dangling.add((norm_group, token))
    frozen = frozenset(dangling)
    _UPSTREAM_DANGLING_CACHE[cache_key] = frozen
    return frozen


# ---------------------------------------------------------------------------
# Validation rule runners
# ---------------------------------------------------------------------------


def _iter_fm_strings(
    node: object, path_parts: tuple[str, ...], line_map: dict[str, int]
) -> list[tuple[str, str, int | None]]:
    """Return list of (dotted_key, string_value, line_no) for every string in fm."""
    found: list[tuple[str, str, int | None]] = []
    if isinstance(node, dict):
        for k, v in node.items():
            found.extend(_iter_fm_strings(v, (*path_parts, str(k)), line_map))
    elif isinstance(node, list):
        for item in node:
            found.extend(_iter_fm_strings(item, path_parts, line_map))
    elif isinstance(node, str):
        dotted = ".".join(path_parts)
        line = None
        for i in range(len(path_parts), 0, -1):
            candidate = ".".join(path_parts[:i])
            if candidate in line_map:
                line = line_map[candidate]
                break
        found.append((dotted, node, line))
    return found


def _is_placeholder_match(inner: str) -> bool:
    if not inner or inner[0].isspace() or inner[-1].isspace():
        return False
    if AUTOLINK_INNER_RE.match(inner):
        return False
    tag_match = HTML_TAG_INNER_RE.fullmatch(inner)
    if tag_match and tag_match.group(1).lower() in HTML_TAGS:
        return False
    # Ignore numeric inequality comparisons like <300ms ... >
    if inner[0].isdigit() or inner[0] in ("=", "!", "<", ">"):
        return False
    return True


def _check_module_mounts(
    masked_body: str, body_start_line: int, root: Path, diagnostics: list[dict]
) -> None:
    root_resolved = root.resolve()
    for offset, line in enumerate(masked_body.split("\n")):
        line_no = body_start_line + offset
        for m in MODULE_MOUNT_RE.finditer(line):
            raw_mount = m.group(1)
            normalized = raw_mount.replace("\\", "/")
            if (
                raw_mount.startswith(("/", "\\"))
                or (len(raw_mount) >= 2 and raw_mount[1] == ":" and raw_mount[0].isalpha())
                or Path(raw_mount).is_absolute()
            ):
                diagnostics.append(
                    {
                        "severity": "ERROR",
                        "rule": "invalid-module-mount",
                        "line": line_no,
                        "mount": f"@{raw_mount}",
                        "message": f"module mount '@{raw_mount}' must be a relative path inside project root",
                    }
                )
                continue
            parts = [p for p in normalized.split("/") if p and p != "."]
            if not parts or any(p == ".." for p in parts):
                diagnostics.append(
                    {
                        "severity": "ERROR",
                        "rule": "invalid-module-mount",
                        "line": line_no,
                        "mount": f"@{raw_mount}",
                        "message": f"module mount '@{raw_mount}' cannot escape project root via '..'",
                    }
                )
                continue
            candidate = root.joinpath(*parts)
            if not candidate.exists() or not candidate.is_file():
                diagnostics.append(
                    {
                        "severity": "ERROR",
                        "rule": "invalid-module-mount",
                        "line": line_no,
                        "mount": f"@{raw_mount}",
                        "message": f"mounted companion module '@{raw_mount}' does not exist",
                    }
                )
                continue
            try:
                resolved = candidate.resolve()
            except OSError as error:
                diagnostics.append(
                    {
                        "severity": "ERROR",
                        "rule": "invalid-module-mount",
                        "line": line_no,
                        "mount": f"@{raw_mount}",
                        "message": f"cannot resolve module mount '@{raw_mount}': {error}",
                    }
                )
                continue
            if not resolved.is_relative_to(root_resolved):
                diagnostics.append(
                    {
                        "severity": "ERROR",
                        "rule": "invalid-module-mount",
                        "line": line_no,
                        "mount": f"@{raw_mount}",
                        "message": f"module mount '@{raw_mount}' resolves outside project root",
                    }
                )


def _check_adaptation_boundary(
    fm: dict[str, object],
    line_map: dict[str, int],
    masked_body: str,
    body_start_line: int,
    diagnostics: list[dict],
) -> None:
    mode = fm.get("mode")
    if not (isinstance(mode, str) and mode.strip().lower() == "adapt"):
        return
    lines = masked_body.split("\n")
    section_start: int | None = None
    section_level = 0
    for idx, line in enumerate(lines):
        m = ADAPT_HEADING_RE.match(line)
        if m:
            section_start = idx
            section_level = len(m.group(1))
            break
    if section_start is None:
        diagnostics.append(
            {
                "severity": "ERROR",
                "rule": "missing-adaptation-boundary",
                "line": line_map.get("mode", 2),
                "message": (
                    "mode 'adapt' requires an Adaptation Boundary section "
                    "(Adaptation Boundary / 迁移边界 / 适配边界) with Keep, Replace, and Never Copy"
                ),
            }
        )
        return
    section_lines: list[str] = []
    for line in lines[section_start + 1 :]:
        hm = ANY_HEADING_RE.match(line)
        if hm and len(hm.group(1)) <= section_level:
            break
        section_lines.append(line)
    structured = [line for line in section_lines if STRUCTURED_LINE_RE.match(line)]
    structured_blob = "\n".join(structured)
    missing: list[str] = []
    if not PILLAR_KEEP_RE.search(structured_blob):
        missing.append("Keep/保留")
    if not PILLAR_REPLACE_RE.search(structured_blob):
        missing.append("Replace/替换")
    if not PILLAR_NEVER_COPY_RE.search(structured_blob):
        missing.append("Never Copy/禁止照搬")
    if not structured or missing:
        detail = (
            f"missing structured coverage for {', '.join(missing)}"
            if missing
            else "section must use a Markdown table or list"
        )
        diagnostics.append(
            {
                "severity": "ERROR",
                "rule": "missing-adaptation-boundary",
                "line": body_start_line + section_start,
                "message": f"Adaptation Boundary incomplete: {detail}",
            }
        )


def _check_subjective_adjectives(
    body: str, masked_body: str, body_start_line: int, diagnostics: list[dict]
) -> None:
    comment_masked_lines = mask_html_comments(body).split("\n")
    masked_lines = masked_body.split("\n")
    for offset, masked_line in enumerate(masked_lines):
        m = SUBJECTIVE_RE.search(masked_line)
        if not m:
            continue
        raw_line = comment_masked_lines[offset] if offset < len(comment_masked_lines) else masked_line
        anchor_target = LIST_OR_HEADING_NUM_PREFIX_RE.sub("", raw_line)
        if CONCRETE_ANCHOR_RE.search(anchor_target):
            continue
        diagnostics.append(
            {
                "severity": "WARN",
                "rule": "unanchored-subjective-adjective",
                "line": body_start_line + offset,
                "phrase": m.group(0),
                "message": (
                    f"unanchored subjective phrase {m.group(0)!r}; "
                    "pair with a numeric value, color literal, {token}, or --css-var on the same line"
                ),
            }
        )


def _check_raw_style_dump(
    raw_bytes_len: int,
    fm: dict[str, object] | None,
    line_map: dict[str, int],
    body: str,
    diagnostics: list[dict],
) -> None:
    if raw_bytes_len > MAX_FILE_BYTES:
        diagnostics.append(
            {
                "severity": "WARN",
                "rule": "raw-style-dump",
                "line": 1,
                "message": (
                    f"file size is {raw_bytes_len} bytes (> {MAX_FILE_BYTES} bytes / 64 KB); "
                    "keep DESIGN.md focused or split companion modules"
                ),
            }
        )
    declared_norm: set[str] = set()
    if isinstance(fm, dict) and isinstance(fm.get("colors"), dict):
        colors = fm["colors"]
        if len(colors) > MAX_FRONTMATTER_COLORS:
            diagnostics.append(
                {
                    "severity": "WARN",
                    "rule": "raw-style-dump",
                    "line": line_map.get("colors", 2),
                    "message": (
                        f"frontmatter colors defines {len(colors)} entries "
                        f"(> {MAX_FRONTMATTER_COLORS}); prune raw style dump"
                    ),
                }
            )
        for val in colors.values():
            if isinstance(val, str):
                declared_norm.add(_normalize_color_key(val))

    body_no_fences = _mask_fenced_blocks(body)
    body_no_managed = PALETTE_MANAGED_BLOCK_RE.sub(
        lambda m: re.sub(r"[^\n]", " ", m.group(0)),
        body_no_fences,
    )
    body_clean = mask_html_comments(body_no_managed)
    undeclared: set[str] = set()
    for m in RAW_COLOR_LITERAL_RE.finditer(body_clean):
        lit = m.group(0)
        norm = _normalize_color_key(lit)
        if norm not in declared_norm:
            undeclared.add(norm)
    if len(undeclared) > MAX_UNDECLARED_BODY_COLORS:
        diagnostics.append(
            {
                "severity": "WARN",
                "rule": "raw-style-dump",
                "line": None,
                "message": (
                    f"body contains {len(undeclared)} unique raw color literals not declared "
                    f"in frontmatter colors (> {MAX_UNDECLARED_BODY_COLORS})"
                ),
            }
        )


def _check_contrast(
    fm: dict[str, object], line_map: dict[str, int], diagnostics: list[dict]
) -> None:
    colors = fm.get("colors")
    if not isinstance(colors, dict):
        return
    for fg_key, bg_key in CONTRAST_PAIRS:
        if fg_key not in colors or bg_key not in colors:
            continue
        fg_raw = _resolve_fm_token_ref(colors[fg_key], fm)
        bg_raw = _resolve_fm_token_ref(colors[bg_key], fm)
        if not fg_raw or not bg_raw:
            continue
        fg_parsed = _parse_color_with_alpha(fg_raw)
        bg_parsed = _parse_color_with_alpha(bg_raw)
        if fg_parsed is None or bg_parsed is None:
            continue
        fg_hex, fg_alpha = fg_parsed
        bg_hex, bg_alpha = bg_parsed
        if bg_alpha < 1.0:
            continue
        effective_fg = (
            colourway.over(fg_hex, bg_hex, fg_alpha) if fg_alpha < 1.0 else fg_hex
        )
        ratio = colourway.contrast(effective_fg, bg_hex)
        if ratio < colourway.TEXT_MIN:
            ratio_text = (
                f"{ratio:.3f}" if round(ratio, 2) >= colourway.TEXT_MIN else f"{ratio:.2f}"
            )
            diagnostics.append(
                {
                    "severity": "WARN",
                    "rule": "contrast-below-aa",
                    "line": line_map.get(f"colors.{fg_key}") or line_map.get("colors"),
                    "fg": fg_key,
                    "bg": bg_key,
                    "fg_value": fg_raw,
                    "bg_value": bg_raw,
                    "ratio": round(ratio, 4),
                    "min": colourway.TEXT_MIN,
                    "message": (
                        f"colors.{fg_key} ({fg_raw}) on colors.{bg_key} ({bg_raw}) "
                        f"contrast is {ratio_text}:1 (< {colourway.TEXT_MIN}:1 WCAG AA)"
                    ),
                }
            )


def _color_css_candidates(key: str) -> list[str]:
    base = key.lower()
    candidates = [f"--color-{base}", f"--{base}"]
    for alias in THEME_COLOR_ALIASES.get(base, ()):
        if alias not in candidates:
            candidates.append(alias)
    return candidates


def _check_token_drift(
    fm: dict[str, object], line_map: dict[str, int], root: Path, diagnostics: list[dict]
) -> None:
    dc = _dc()
    scan = dc.scan_css_tokens(root)
    props: dict[str, str] = scan["props"]
    sources: dict[str, str] = scan["sources"]
    dark_props: dict[str, str] = scan["dark_props"]
    dark_sources: dict[str, str] = scan["dark_sources"]
    if not props and not dark_props:
        return
    dark_resolve_map = {**props, **dark_props}

    # Colors
    colors = fm.get("colors")
    if isinstance(colors, dict):
        for key, raw_val in colors.items():
            design_val = _resolve_fm_token_ref(raw_val, fm)
            if not design_val:
                continue
            matched_var: str | None = None
            css_val: str | None = None
            css_file: str | None = None
            if key.endswith("-dark") and len(key) > 5:
                base_key = key[:-5]
                for cand in _color_css_candidates(base_key):
                    if cand in dark_props:
                        matched_var = cand
                        css_val = dc.resolve_var(dark_props[cand], dark_resolve_map)
                        css_file = dark_sources.get(cand)
                        break
                if matched_var is None:
                    for cand in _color_css_candidates(key):
                        if cand in props:
                            matched_var = cand
                            css_val = dc.resolve_var(props[cand], props)
                            css_file = sources.get(cand)
                            break
            else:
                for cand in _color_css_candidates(key):
                    if cand in props:
                        matched_var = cand
                        css_val = dc.resolve_var(props[cand], props)
                        css_file = sources.get(cand)
                        break
            if matched_var is not None and css_val is not None:
                if not _colors_equal(design_val, css_val):
                    diagnostics.append(
                        {
                            "severity": "WARN",
                            "rule": "token-drift",
                            "line": line_map.get(f"colors.{key}") or line_map.get("colors"),
                            "file": css_file,
                            "token": f"colors.{key}",
                            "css_var": matched_var,
                            "design_value": design_val,
                            "css_value": css_val,
                            "message": (
                                f"{css_file}: colors.{key} ({matched_var}) drifted: "
                                f"DESIGN.md={design_val!r}, CSS={css_val!r}"
                            ),
                        }
                    )

    # Rounded and spacing
    for group, prefixes in (("rounded", ("--radius-", "--rounded-")), ("spacing", ("--space-", "--spacing-"))):
        table = fm.get(group)
        if not isinstance(table, dict):
            continue
        for key, raw_val in table.items():
            if raw_val is None or isinstance(raw_val, (dict, list)):
                continue
            design_val = _resolve_fm_token_ref(raw_val, fm) if isinstance(raw_val, str) else str(raw_val)
            if design_val is None:
                continue
            for prefix in prefixes:
                cand = f"{prefix}{key.lower()}"
                if cand in props:
                    css_val = dc.resolve_var(props[cand], props)
                    if _normalize_dimension(design_val) != _normalize_dimension(css_val):
                        css_file = sources.get(cand)
                        diagnostics.append(
                            {
                                "severity": "WARN",
                                "rule": "token-drift",
                                "line": line_map.get(f"{group}.{key}") or line_map.get(group),
                                "file": css_file,
                                "token": f"{group}.{key}",
                                "css_var": cand,
                                "design_value": design_val,
                                "css_value": css_val,
                                "message": (
                                    f"{css_file}: {group}.{key} ({cand}) drifted: "
                                    f"DESIGN.md={design_val!r}, CSS={css_val!r}"
                                ),
                            }
                        )
                    break

    # Typography
    typography = fm.get("typography")
    if isinstance(typography, dict):
        for key, raw_val in typography.items():
            if isinstance(raw_val, dict):
                font_val = raw_val.get("fontFamily")
            elif isinstance(raw_val, str):
                font_val = raw_val
            else:
                font_val = None
            if not isinstance(font_val, str) or not font_val.strip():
                continue
            cand = f"--font-{key.lower()}"
            if cand in props:
                css_val = dc.resolve_var(props[cand], props)
                if _normalize_font_family(font_val) != _normalize_font_family(css_val):
                    css_file = sources.get(cand)
                    diagnostics.append(
                        {
                            "severity": "WARN",
                            "rule": "token-drift",
                            "line": line_map.get(f"typography.{key}") or line_map.get("typography"),
                            "file": css_file,
                            "token": f"typography.{key}",
                            "css_var": cand,
                            "design_value": font_val,
                            "css_value": css_val,
                            "message": (
                                f"{css_file}: typography.{key} ({cand}) drifted: "
                                f"DESIGN.md={font_val!r}, CSS={css_val!r}"
                            ),
                        }
                    )


# ---------------------------------------------------------------------------
# Public validation entry point and formatter
# ---------------------------------------------------------------------------


def validate_design_file(
    design_path: Path,
    *,
    root: Path,
    check_drift: bool = False,
    strict: bool = False,
    catalog_dir: Path | None = None,
) -> dict:
    """Validate a DESIGN.md file and return a structured result dict."""
    raw_bytes = design_path.read_bytes()
    raw_text = raw_bytes.decode("utf-8", errors="replace")
    diagnostics: list[dict] = []

    fm: dict[str, object] | None = None
    line_map: dict[str, int] = {}
    fmt = "legacy"
    body = raw_text
    body_start_line = 1
    parse_failed = False

    try:
        fm_text, body, body_start_line = split_frontmatter(raw_text)
    except YamlParseError as error:
        fmt = "stitch"
        parse_failed = True
        diagnostics.append(
            {
                "severity": "ERROR",
                "rule": "yaml-syntax",
                "line": error.line,
                "message": str(error),
            }
        )
        fm_text = None

    if not parse_failed and fm_text is not None:
        try:
            parsed_fm, line_map = parse_yaml_frontmatter(fm_text, start_line=2)
        except YamlParseError as error:
            fmt = "stitch"
            parse_failed = True
            diagnostics.append(
                {
                    "severity": "ERROR",
                    "rule": "yaml-syntax",
                    "line": error.line,
                    "message": str(error),
                }
            )
        else:
            if not isinstance(parsed_fm, dict):
                fmt = "stitch"
                diagnostics.append(
                    {
                        "severity": "ERROR",
                        "rule": "yaml-root-type",
                        "line": 2,
                        "message": (
                            f"YAML frontmatter root must be a mapping, got {type(parsed_fm).__name__}"
                        ),
                    }
                )
            else:
                fm = parsed_fm
                fmt = "theme" if "x-theme" in fm else "stitch"

    status_val: str | None = None
    mode_val: str | None = None
    omitted_list: list[str] = []

    if fm is not None:
        # 3. invalid-status & WARN lifecycle-status
        if "status" in fm:
            raw_status = fm["status"]
            if not isinstance(raw_status, str) or raw_status not in VALID_STATUSES:
                diagnostics.append(
                    {
                        "severity": "ERROR",
                        "rule": "invalid-status",
                        "line": line_map.get("status", 2),
                        "message": (
                            f"invalid status {raw_status!r}; expected one of {', '.join(VALID_STATUSES)}"
                        ),
                    }
                )
            else:
                status_val = raw_status
                if status_val in ("seed", "draft"):
                    diagnostics.append(
                        {
                            "severity": "WARN",
                            "rule": "lifecycle-status",
                            "line": line_map.get("status", 2),
                            "message": f"DESIGN.md status is '{status_val}' (not yet 'verified')",
                        }
                    )

        raw_mode = fm.get("mode")
        if isinstance(raw_mode, str) and raw_mode.strip():
            mode_val = raw_mode.strip()

        # 4. invalid-omitted & WARN omitted-items
        if "omitted" in fm:
            raw_omitted = fm["omitted"]
            if not isinstance(raw_omitted, list) or not all(
                isinstance(item, str) and bool(item.strip()) for item in raw_omitted
            ):
                diagnostics.append(
                    {
                        "severity": "ERROR",
                        "rule": "invalid-omitted",
                        "line": line_map.get("omitted", 2),
                        "message": "omitted must be a list of non-empty strings",
                    }
                )
            else:
                omitted_list = list(raw_omitted)
                if omitted_list:
                    diagnostics.append(
                        {
                            "severity": "WARN",
                            "rule": "omitted-items",
                            "line": line_map.get("omitted", 2),
                            "message": (
                                f"omitted lists {len(omitted_list)} unresolved item(s): "
                                f"{', '.join(omitted_list)}"
                            ),
                        }
                    )

        # 5a. dangling-token-ref + WARN unresolved-placeholder in frontmatter strings
        for dotted, val, line_no in _iter_fm_strings(fm, (), line_map):
            for ref in TOKEN_REF_RE.finditer(val):
                group, token = ref.group(1), ref.group(2)
                if not _token_exists(fm, group, token):
                    diagnostics.append(
                        {
                            "severity": "ERROR",
                            "rule": "dangling-token-ref",
                            "line": line_no,
                            "ref": ref.group(0),
                            "message": f"dangling token reference {ref.group(0)} in frontmatter '{dotted}'",
                        }
                    )
            for pm in PLACEHOLDER_RE.finditer(val):
                if _is_placeholder_match(pm.group(1)):
                    diagnostics.append(
                        {
                            "severity": "WARN",
                            "rule": "unresolved-placeholder",
                            "line": line_no,
                            "placeholder": pm.group(0),
                            "message": f"unresolved template placeholder {pm.group(0)} in frontmatter '{dotted}'",
                        }
                    )

    if not parse_failed:
        masked_body = mask_html_comments(mask_markdown_code(body))

        # 5b. dangling-token-ref (and upstream-token-ref downgrade) in body prose
        if fm is not None:
            upstream_dangling = _upstream_dangling_body_refs(raw_text, catalog_dir)
            for offset, line in enumerate(masked_body.split("\n")):
                line_no = body_start_line + offset
                for ref in TOKEN_REF_RE.finditer(line):
                    group, token = ref.group(1), ref.group(2)
                    if not _token_exists(fm, group, token):
                        norm_group = "components" if group == "component" else group
                        if (norm_group, token) in upstream_dangling:
                            diagnostics.append(
                                {
                                    "severity": "WARN",
                                    "rule": "upstream-token-ref",
                                    "line": line_no,
                                    "ref": ref.group(0),
                                    "message": (
                                        f"pre-existing upstream dangling token reference {ref.group(0)}"
                                    ),
                                }
                            )
                        else:
                            diagnostics.append(
                                {
                                    "severity": "ERROR",
                                    "rule": "dangling-token-ref",
                                    "line": line_no,
                                    "ref": ref.group(0),
                                    "message": f"dangling token reference {ref.group(0)} in body",
                                }
                            )

        # 6. invalid-module-mount
        _check_module_mounts(masked_body, body_start_line, root, diagnostics)

        # 7. missing-adaptation-boundary
        if fm is not None:
            _check_adaptation_boundary(fm, line_map, masked_body, body_start_line, diagnostics)

        # WARN: unresolved-placeholder in body prose
        for offset, line in enumerate(masked_body.split("\n")):
            line_no = body_start_line + offset
            for pm in PLACEHOLDER_RE.finditer(line):
                if _is_placeholder_match(pm.group(1)):
                    diagnostics.append(
                        {
                            "severity": "WARN",
                            "rule": "unresolved-placeholder",
                            "line": line_no,
                            "placeholder": pm.group(0),
                            "message": f"unresolved template placeholder {pm.group(0)}",
                        }
                    )

        # WARN: unanchored-subjective-adjective
        _check_subjective_adjectives(body, masked_body, body_start_line, diagnostics)

        # WARN: raw-style-dump
        _check_raw_style_dump(len(raw_bytes), fm, line_map, body, diagnostics)

        # WARN: contrast-below-aa
        if fm is not None:
            _check_contrast(fm, line_map, diagnostics)

        # WARN: token-drift
        if check_drift and fm is not None:
            _check_token_drift(fm, line_map, root, diagnostics)

    if strict:
        for item in diagnostics:
            if item["severity"] == "WARN":
                item["severity"] = "ERROR"

    errors = [d for d in diagnostics if d["severity"] == "ERROR"]
    warnings = [d for d in diagnostics if d["severity"] == "WARN"]

    return {
        "design": str(design_path),
        "root": str(root),
        "format": fmt,
        "status": status_val,
        "mode": mode_val,
        "omitted": omitted_list,
        "strict": strict,
        "check_drift": check_drift,
        "ok": len(errors) == 0,
        "summary": {
            "errors": len(errors),
            "warnings": len(warnings),
        },
        "errors": errors,
        "warnings": warnings,
        "diagnostics": diagnostics,
    }


def format_validate_text(result: dict) -> str:
    """Format a validate_design_file result dict into human-readable lines."""
    meta = [f"format={result['format']}"]
    if result.get("status"):
        meta.append(f"status={result['status']}")
    if result.get("mode"):
        meta.append(f"mode={result['mode']}")
    if result.get("strict"):
        meta.append("strict=on")
    if result.get("check_drift"):
        meta.append("drift=on")
    lines = [f"validate: {result['design']} ({', '.join(meta)})"]
    for diag in result.get("diagnostics", []):
        loc = f"line {diag['line']}: " if diag.get("line") is not None else ""
        lines.append(f"[{diag['severity']}] {diag['rule']}: {loc}{diag['message']}")
    summary = result.get("summary", {})
    err_count = summary.get("errors", 0)
    warn_count = summary.get("warnings", 0)
    verdict = "PASS" if result.get("ok") else "FAIL"
    lines.append(f"summary: {err_count} error(s), {warn_count} warning(s) — {verdict}")
    return "\n".join(lines)
