#!/usr/bin/env python3
"""Pure-stdlib DESIGN.md contract parser, validator, and init scaffolding engine.

Parses stitch, theme, and legacy DESIGN.md files without third-party YAML
dependencies, masks Markdown code and HTML comments while preserving exact
1-based line numbers (with `<bdi>` recognized as a valid HTML tag), runs
structural, opaque and translucent worst-case alpha contrast
(`contrast-below-aa`, `translucent-contrast-below-aa`), 4/8-digit hex alpha
format (`ambiguous-hex-alpha`), spacing-grid/hierarchy, non-blocking typography
structure (`typography-fixed-line-height`, `typography-scale-inversion`,
`typography-body-floor`), and CSS token-drift checks, and renders in-memory
init contracts (scratch / adapt / capture) with 1+8 companion module stubs.
Never writes project files directly.
"""

from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path
from typing import NamedTuple

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import palette as colourway  # noqa: E402
import color_roles  # noqa: E402
import visual_modules  # noqa: E402

VISUAL_MODULES = visual_modules.MODULES
COMPANION_MODULES = ("routes", "components", "icons", "motion", "interaction", *VISUAL_MODULES)
OUT_OF_SCOPE_3D_MODULES = frozenset(
    {"3d", "scene", "shader", "lighting", "webgl", "three", "threejs"}
)
VALID_STATUSES = ("seed", "draft", "verified")
INIT_MODES = ("scratch", "adapt", "capture")
CAPTURE_MAX_COLORS = 24
CAPTURE_MAX_DARK_COLORS = 16
CAPTURE_MAX_TYPOGRAPHY = 8
CAPTURE_MAX_ROUNDED = 8
CAPTURE_MAX_SPACING = 10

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
        "br", "hr", "img", "a", "p", "div", "span", "bdi", "details", "summary",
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
ANY_PALETTE_COMMENT_RE = re.compile(
    r"<!--\s*palette:(?!begin\b|end\b)((?:(?!-->).)*?)-->",
    re.IGNORECASE,
)
AMBIGUOUS_HEX_ALPHA_RE = re.compile(r"^#([0-9a-fA-F]{4}|[0-9a-fA-F]{8})$")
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
_PALETTES_CACHE: dict[Path, dict] = {}
_CATALOG_ENTRY_CACHE: dict[tuple[Path, str], tuple[bool, tuple[dict[str, object], str] | None]] = {}
_UPSTREAM_DANGLING_CACHE: dict[tuple[Path, str], frozenset[tuple[str, str]]] = {}
_UPSTREAM_SPACING_CACHE: dict[tuple[Path, str], dict[str, str]] = {}
_CATALOG_TYPOGRAPHY_CACHE: dict[tuple[Path, str], dict[str, dict[str, set[str]]]] = {}
_Color = tuple[str, float]
_TranslucentPairs = dict[tuple[str, str], tuple[_Color, _Color]]
_CATALOG_TRANSLUCENT_CACHE: dict[tuple[Path, str, str | None], _TranslucentPairs] = {}


class _TypographyTierEntry(NamedTuple):
    role_key: str
    field: str
    px: float
    resolved_str: str
    line_no: int | None

_SPACING_DIM_RE = re.compile(
    r"^(\+?(?:\d+\.?\d*|\.\d+))\s*(px|rem)?$",
    re.IGNORECASE,
)
_TYPO_FONT_SIZE_PX_REM_RE = re.compile(
    r"^(\+?(?:\d+\.?\d*|\.\d+))\s*(px|rem)$",
    re.IGNORECASE,
)
_TYPO_FIXED_LINE_HEIGHT_RE = re.compile(
    r"^([+-]?(?:\d+\.?\d*|\.\d+))\s*(px|rem|em|pt|%|ch|ex|cm|mm|in|pc|vw|vh|vmin|vmax)$",
    re.IGNORECASE,
)
TYPOGRAPHY_BODY_MIN_PX = 14.0
TYPOGRAPHY_BODY_ALIASES: frozenset[str] = frozenset(
    {"body", "body-md", "base", "text-base"}
)
TYPOGRAPHY_SCALE_TIERS: tuple[frozenset[str], ...] = (
    frozenset({"display", "hero"}),
    frozenset({"h1"}),
    frozenset({"h2"}),
    frozenset({"h3"}),
    frozenset({"h4"}),
    TYPOGRAPHY_BODY_ALIASES,
)
STRICT_SPACING_LADDERS: tuple[tuple[str, ...], ...] = (
    ("3xs", "2xs", "xs", "sm", "md", "lg", "xl", "2xl", "3xl", "4xl", "5xl", "6xl"),
    ("xxxs", "xxs", "xs", "sm", "md", "lg", "xl", "xxl", "xxxl"),
    ("tight", "related", "inset", "group", "section"),
    ("intra", "group", "section"),
    ("intra-group", "sibling-group", "section"),
    ("intra_group", "sibling_group", "section"),
)
NESTED_SPACING_TRIPLES: tuple[tuple[str, str, str], ...] = (
    ("inner", "pad", "outer"),
    ("inner", "padding", "outer"),
    ("inner-gap", "container-padding", "outer-gap"),
    ("inner_gap", "container_padding", "outer_gap"),
)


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


def _parse_func_color_alpha(
    raw_value: str, inner: str, dc: object
) -> tuple[str, float] | None:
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
    detail = dc.color_detail(raw_value)
    if detail is None:
        return None
    return detail["hex"].upper(), alpha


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

    m = re.fullmatch(r"(?:rgba?|hsla?)\(([^)]+)\)", low)
    if m:
        return _parse_func_color_alpha(v, m.group(1).strip(), dc)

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


def _matches_baseline(expected: tuple[_Color, _Color] | None, fg: _Color, bg: _Color, *, exact: bool) -> bool:
    if expected is None:
        return False
    if exact:
        return expected == (fg, bg)
    # Keep the historical six-place alpha normalization outside the opt-in check.
    return all(a[0] == b[0] and round(a[1], 6) == round(b[1], 6)
               for a, b in zip(expected, (fg, bg)))


def _format_alpha_decimal(alpha: float) -> str:
    rounded = round(alpha, 2)
    if (alpha > 0.0 and rounded == 0.0) or (alpha < 1.0 and rounded == 1.0):
        rounded = round(alpha, 3)
        if alpha < 1.0 and rounded >= 1.0:
            rounded = math.floor(alpha * 1000.0) / 1000.0
        elif alpha > 0.0 and rounded <= 0.0:
            rounded = math.ceil(alpha * 1000.0) / 1000.0
    text = f"{rounded:.3f}".rstrip("0").rstrip(".")
    return text or "0"


def _translucent_worst_contrast(
    fg_hex: str, fg_alpha: float, bg_hex: str, bg_alpha: float
) -> tuple[float, str, float, float]:
    """Composite translucent bg over #FFFFFF and #000000; return worst WCAG 2.1 ratio and backdrop."""
    white_bg = colourway.over(bg_hex, "#FFFFFF", bg_alpha)
    black_bg = colourway.over(bg_hex, "#000000", bg_alpha)
    fg_on_white = colourway.over(fg_hex, white_bg, fg_alpha) if fg_alpha < 1.0 else fg_hex
    fg_on_black = colourway.over(fg_hex, black_bg, fg_alpha) if fg_alpha < 1.0 else fg_hex
    ratio_white = colourway.contrast(fg_on_white, white_bg)
    ratio_black = colourway.contrast(fg_on_black, black_bg)
    if ratio_white <= ratio_black:
        return ratio_white, "#FFFFFF", ratio_white, ratio_black
    return ratio_black, "#000000", ratio_white, ratio_black


def _search_safe_alpha_suffix(
    fg_hex: str, fg_alpha: float, bg_hex: str, bg_alpha: float, minimum: float
) -> tuple[float | None, list[list[float]]]:
    """Evaluate deterministic 0.01 grid [ceil(bg_alpha*100)/100, 1.00] without assuming monotonicity."""
    start_step = max(0, min(100, math.ceil(bg_alpha * 100.0 - 1e-9)))
    passing: list[tuple[int, bool]] = []
    for step in range(start_step, 101):
        worst, _, _, _ = _translucent_worst_contrast(
            fg_hex, fg_alpha, bg_hex, step / 100.0
        )
        passing.append((step, worst >= minimum))

    if passing and passing[-1][1]:
        suffix_start = passing[-1][0]
        for step, ok in reversed(passing):
            if ok:
                suffix_start = step
            else:
                break
        return round(suffix_start / 100.0, 2), []

    bands: list[list[float]] = []
    band_start: int | None = None
    prev_step = start_step - 1
    for step, ok in passing:
        if ok:
            if band_start is None:
                band_start = step
        elif band_start is not None:
            bands.append([round(band_start / 100.0, 2), round(prev_step / 100.0, 2)])
            band_start = None
        prev_step = step
    if band_start is not None:
        bands.append([round(band_start / 100.0, 2), round(prev_step / 100.0, 2)])
    return None, bands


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


def _is_off_4px_grid(px: float) -> bool:
    """Return True when px > 2px and not an integer multiple of 4px."""
    return px > 2.0 and abs(px - round(px / 4.0) * 4.0) > 1e-6


def _parse_spacing_px(value: object, fm: dict[str, object]) -> float | None:
    """Parse a spacing token value into non-negative pixels (1rem = 16px), or None."""
    if value is None or isinstance(value, (bool, dict, list)):
        return None
    if isinstance(value, (int, float)):
        return 0.0 if value == 0 else None
    if not isinstance(value, str):
        return None
    resolved = _resolve_fm_token_ref(value, fm)
    if resolved is None:
        return None
    m = _SPACING_DIM_RE.fullmatch(resolved.strip())
    if not m:
        return None
    num = float(m.group(1))
    unit = (m.group(2) or "").lower()
    if num < 0.0:
        return None
    if unit == "":
        return 0.0 if num == 0.0 else None
    if unit == "px":
        return num
    if unit == "rem":
        return num * 16.0
    return None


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
        if isinstance(target, (int, float)) and not isinstance(target, bool) and target == 0:
            return "0"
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


def _resolve_typography_scalar(value: object, fm: dict[str, object]) -> object:
    """Resolve a typography field scalar or {group.key} reference to a string or number."""
    if value is None or isinstance(value, (bool, dict, list)):
        return None
    if isinstance(value, (int, float)):
        return value
    if not isinstance(value, str):
        return None
    cur: object = value.strip()
    for _ in range(4):
        if not isinstance(cur, str):
            break
        m = TOKEN_REF_RE.fullmatch(cur)
        if not m:
            break
        group, key = m.group(1), m.group(2)
        norm_group = "components" if group == "component" else group
        table = fm.get(norm_group)
        if not isinstance(table, dict) or key not in table:
            break
        target = table[key]
        if target is None or isinstance(target, (bool, dict, list)):
            return None
        if isinstance(target, (int, float)):
            return target
        if not isinstance(target, str):
            return None
        cur = target.strip()
    return cur


def _parse_typography_font_size_px(
    value: object, fm: dict[str, object]
) -> tuple[float, str] | None:
    """Parse a static px/rem fontSize (Web 1rem = 16px); return (px, resolved_str) or None."""
    resolved = _resolve_typography_scalar(value, fm)
    if not isinstance(resolved, str):
        return None
    text = resolved.strip()
    m = _TYPO_FONT_SIZE_PX_REM_RE.fullmatch(text)
    if not m:
        return None
    num = float(m.group(1))
    unit = m.group(2).lower()
    if num < 0.0:
        return None
    px = num * 16.0 if unit == "rem" else num
    return px, text


def _parse_fixed_line_height(
    value: object, fm: dict[str, object]
) -> tuple[str, str] | None:
    """Return (resolved_str, unit) when lineHeight uses a fixed length/percent unit, else None."""
    resolved = _resolve_typography_scalar(value, fm)
    if not isinstance(resolved, str):
        return None
    text = resolved.strip()
    m = _TYPO_FIXED_LINE_HEIGHT_RE.fullmatch(text)
    if not m:
        return None
    return text, m.group(2).lower()


def _iter_role_fields(
    role_obj: dict[str, object], *names: str
) -> list[tuple[str, object]]:
    """Return every present (field_name, value) pair in order so mixed aliases cannot short-circuit."""
    return [(name, role_obj[name]) for name in names if name in role_obj]


def _load_catalog_entry_for_provenance(
    raw_text: str, catalog_dir: Path | None, *, allow_first_party: bool
) -> tuple[tuple[Path, str], tuple[dict[str, object], str] | None] | None:
    """Load and cache parsed (frontmatter, body) for a catalog entry provenance comment."""
    m = PROVENANCE_RE.search(raw_text)
    if not m:
        return None
    entry_id, source = m.group(1), m.group(2)
    if not allow_first_party and source == "first-party":
        return None
    cat = (catalog_dir or DEFAULT_CATALOG).resolve()
    cache_key = (cat, entry_id)
    if cache_key in _CATALOG_ENTRY_CACHE:
        is_first_party, parsed = _CATALOG_ENTRY_CACHE[cache_key]
        if not allow_first_party and is_first_party:
            return cache_key, None
        return cache_key, parsed
    index = _load_catalog_index(cat)
    if not index:
        return cache_key, None
    entry = next(
        (e for e in index.get("entries", []) if e.get("id") == entry_id),
        None,
    )
    if entry is None:
        _CATALOG_ENTRY_CACHE[cache_key] = (False, None)
        return cache_key, None
    is_first_party = entry.get("source") == "first-party"
    entry_path = cat / entry["path"]
    if not entry_path.is_file():
        _CATALOG_ENTRY_CACHE[cache_key] = (is_first_party, None)
        return cache_key, None
    try:
        upstream_text = entry_path.read_text(encoding="utf-8")
        up_fm_text, up_body, _ = split_frontmatter(upstream_text)
        if up_fm_text is None:
            _CATALOG_ENTRY_CACHE[cache_key] = (is_first_party, None)
            return cache_key, None
        up_fm, _ = parse_yaml_frontmatter(up_fm_text, start_line=2)
    except (OSError, YamlParseError):
        _CATALOG_ENTRY_CACHE[cache_key] = (is_first_party, None)
        return cache_key, None
    if not isinstance(up_fm, dict):
        _CATALOG_ENTRY_CACHE[cache_key] = (is_first_party, None)
        return cache_key, None
    parsed = (up_fm, up_body)
    _CATALOG_ENTRY_CACHE[cache_key] = (is_first_party, parsed)
    if not allow_first_party and is_first_party:
        return cache_key, None
    return cache_key, parsed


def _load_upstream_catalog_entry(
    raw_text: str, catalog_dir: Path | None
) -> tuple[tuple[Path, str], tuple[dict[str, object], str] | None] | None:
    """Load and cache parsed (frontmatter, body) for a non-first-party catalog provenance."""
    return _load_catalog_entry_for_provenance(raw_text, catalog_dir, allow_first_party=False)


def _upstream_dangling_body_refs(
    raw_text: str, catalog_dir: Path | None
) -> frozenset[tuple[str, str]]:
    """Collect pre-existing dangling (norm_group, token) body refs for an upstream entry."""
    loaded = _load_upstream_catalog_entry(raw_text, catalog_dir)
    if loaded is None:
        return frozenset()
    cache_key, parsed = loaded
    if cache_key in _UPSTREAM_DANGLING_CACHE:
        return _UPSTREAM_DANGLING_CACHE[cache_key]
    if parsed is None:
        _UPSTREAM_DANGLING_CACHE[cache_key] = frozenset()
        return frozenset()
    up_fm, up_body = parsed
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


def _upstream_catalog_spacing(
    raw_text: str, catalog_dir: Path | None
) -> dict[str, str]:
    """Collect normalized upstream spacing values {key: norm_dim} for non-first-party entries."""
    loaded = _load_upstream_catalog_entry(raw_text, catalog_dir)
    if loaded is None:
        return {}
    cache_key, parsed = loaded
    if cache_key in _UPSTREAM_SPACING_CACHE:
        return _UPSTREAM_SPACING_CACHE[cache_key]
    if parsed is None:
        _UPSTREAM_SPACING_CACHE[cache_key] = {}
        return {}
    up_fm, _up_body = parsed
    if not isinstance(up_fm.get("spacing"), dict):
        _UPSTREAM_SPACING_CACHE[cache_key] = {}
        return {}
    normalized: dict[str, str] = {}
    for key, val in up_fm["spacing"].items():
        if val is None or isinstance(val, (bool, dict, list)):
            continue
        if isinstance(val, str):
            resolved = _resolve_fm_token_ref(val, up_fm)
            if resolved is None:
                continue
        else:
            resolved = str(val)
        normalized[str(key)] = _normalize_dimension(resolved)
    _UPSTREAM_SPACING_CACHE[cache_key] = normalized
    return normalized


def _catalog_baseline_typography(
    raw_text: str, catalog_dir: Path | None
) -> dict[str, dict[str, set[str]]]:
    """Collect normalized baseline typography {role: {fontSize: set, lineHeight: set}} for catalog provenance."""
    loaded = _load_catalog_entry_for_provenance(raw_text, catalog_dir, allow_first_party=True)
    if loaded is None:
        return {}
    cache_key, parsed = loaded
    if cache_key in _CATALOG_TYPOGRAPHY_CACHE:
        return _CATALOG_TYPOGRAPHY_CACHE[cache_key]
    if parsed is None:
        _CATALOG_TYPOGRAPHY_CACHE[cache_key] = {}
        return {}
    up_fm, _up_body = parsed
    up_typo = up_fm.get("typography")
    if not isinstance(up_typo, dict):
        _CATALOG_TYPOGRAPHY_CACHE[cache_key] = {}
        return {}
    baseline: dict[str, dict[str, set[str]]] = {}
    for role_key, role_val in up_typo.items():
        if not isinstance(role_val, dict):
            continue
        role_map: dict[str, set[str]] = {}
        fs_values: set[str] = set()
        for _fs_field, fs_raw in _iter_role_fields(role_val, "fontSize", "font-size"):
            fs_resolved = _resolve_typography_scalar(fs_raw, up_fm)
            if fs_resolved is not None:
                fs_values.add(_normalize_dimension(fs_resolved))
        if fs_values:
            role_map["fontSize"] = fs_values
        lh_values: set[str] = set()
        for _lh_field, lh_raw in _iter_role_fields(role_val, "lineHeight", "line-height"):
            lh_resolved = _resolve_typography_scalar(lh_raw, up_fm)
            if lh_resolved is not None:
                lh_values.add(_normalize_dimension(lh_resolved))
        if lh_values:
            role_map["lineHeight"] = lh_values
        if role_map:
            baseline[str(role_key)] = role_map
    _CATALOG_TYPOGRAPHY_CACHE[cache_key] = baseline
    return baseline


def _load_catalog_palettes(catalog_dir: Path) -> dict:
    resolved = catalog_dir.resolve()
    if resolved in _PALETTES_CACHE:
        return _PALETTES_CACHE[resolved]
    palettes_path = resolved / "overlays" / "palettes.json"
    if not palettes_path.is_file():
        _PALETTES_CACHE[resolved] = {}
        return {}
    try:
        data = colourway.load_palettes(palettes_path)
    except (OSError, ValueError):
        _PALETTES_CACHE[resolved] = {}
        return {}
    result = data if isinstance(data, dict) else {}
    _PALETTES_CACHE[resolved] = result
    return result


def _extract_translucent_pairs(fm: dict[str, object]) -> _TranslucentPairs:
    colors = fm.get("colors")
    if not isinstance(colors, dict):
        return {}
    pairs: _TranslucentPairs = {}
    for fg_key, bg_key in CONTRAST_PAIRS:
        if fg_key not in colors or bg_key not in colors:
            continue
        fg_raw = _resolve_fm_token_ref(colors[fg_key], fm)
        bg_raw = _resolve_fm_token_ref(colors[bg_key], fm)
        if not fg_raw or not bg_raw:
            continue
        bg_parsed = _parse_color_with_alpha(bg_raw)
        if bg_parsed is None or bg_parsed[1] >= 1.0:
            continue
        fg_parsed = _parse_color_with_alpha(fg_raw)
        if fg_parsed is not None:
            pairs[(fg_key, bg_key)] = fg_parsed, bg_parsed
    return pairs


class _CatalogSource(NamedTuple):
    catalog: Path
    entry: dict
    spec: dict | None
    preset: str | None


def _catalog_color_source(
    raw_text: str, catalog_dir: Path | None, *, unique: bool, standalone: bool = False
) -> _CatalogSource | None:
    """Validate entry, source and optional palette against the offline catalog."""
    if "design-atlas:" not in raw_text:
        return None
    try:
        _fm_text, body_text, _ = split_frontmatter(raw_text)
    except YamlParseError:
        return None
    scan_text = mask_markdown_code(body_text)
    m = PROVENANCE_RE.search(scan_text)
    if not m or (unique and PROVENANCE_RE.search(scan_text, m.end())):
        return None
    # Only the unindented, standalone marker emitted by apply can choose a
    # material. A quoted example or indented code must not restyle a project.
    if standalone and m.group(0) not in scan_text.splitlines():
        return None
    entry_id, declared_source = m.groups()
    cat = (catalog_dir or DEFAULT_CATALOG).resolve()
    index = _load_catalog_index(cat)
    if not index:
        return None
    entry = next((e for e in index.get("entries", []) if e.get("id") == entry_id), None)
    if entry is None:
        return None

    entry_source = entry.get("source")
    if entry_source == "first-party":
        if declared_source != "first-party":
            return None
    else:
        src_info = (index.get("sources") or {}).get(entry_source)
        if not isinstance(src_info, dict) or not src_info.get("repo") or not src_info.get("commit"):
            return None
        expected_source = f"{src_info['repo']}@{str(src_info['commit'])[:7]}"
        if declared_source != expected_source:
            return None

    spec = _load_catalog_palettes(cat).get(entry_id)
    palette_matches = list(ANY_PALETTE_COMMENT_RE.finditer(scan_text))
    pal_name = None
    if palette_matches:
        if len(palette_matches) > 1 or spec is None:
            return None
        inner = palette_matches[0].group(1)
        if ";" not in inner:
            return None
        pal_name = inner.split(";", 1)[0].strip()
        if not pal_name or pal_name == "auto":
            return None
        try:
            colourway.parse_override(pal_name, spec)
        except ValueError:
            return None
    return _CatalogSource(cat, entry, spec, pal_name)


def verified_catalog_entry_id(raw_text: str) -> str | None:
    """Return the one verified Atlas entry in the document body, if any."""
    source = _catalog_color_source(raw_text, None, unique=True, standalone=True)
    return source.entry["id"] if source else None


def _catalog_baseline_translucent_pairs(
    raw_text: str, source: _CatalogSource | None
) -> _TranslucentPairs:
    """Collect paired (fg_key, bg_key) -> (norm_fg, norm_bg) baseline for valid catalog provenance."""
    if not source:
        return {}
    cat, entry, spec, pal_name = source
    entry_id = entry["id"]
    cache_key = (cat, entry_id, pal_name)
    if cache_key in _CATALOG_TRANSLUCENT_CACHE:
        return _CATALOG_TRANSLUCENT_CACHE[cache_key]

    up_fm: dict[str, object] | None = None
    if pal_name is None:
        loaded = _load_catalog_entry_for_provenance(raw_text, cat, allow_first_party=True)
        if loaded is not None and loaded[1] is not None:
            up_fm = loaded[1][0]
    else:
        entry_path = cat / entry["path"]
        if entry_path.is_file() and spec is not None:
            try:
                catalog_text = entry_path.read_text(encoding="utf-8")
                choice = colourway.choose(spec, override=pal_name)
                failed = colourway.failed_gates(
                    choice["colors"],
                    choice["dark"],
                    spec.get("fixed"),
                    model=colourway.model_of(spec),
                    oled=choice.get("oled"),
                    opaque=choice.get("opaque"),
                )
                if not failed:
                    rendered = colourway.render(catalog_text, choice, spec)
                    up_fm_text, _up_body, _ = split_frontmatter(rendered)
                    if up_fm_text is not None:
                        parsed_fm, _ = parse_yaml_frontmatter(up_fm_text, start_line=2)
                        if isinstance(parsed_fm, dict):
                            up_fm = parsed_fm
            except (OSError, ValueError, YamlParseError):
                up_fm = None

    if not isinstance(up_fm, dict):
        _CATALOG_TRANSLUCENT_CACHE[cache_key] = {}
        return {}
    pairs = _extract_translucent_pairs(up_fm)
    _CATALOG_TRANSLUCENT_CACHE[cache_key] = pairs
    return pairs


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
    masked_body: str, body_start_line: int, root: Path, diagnostics: list[dict],
    visual_source: str | None = None,
    visual_mounts: dict[str, list[int]] | None = None,
) -> None:
    root_resolved = root.resolve()
    visible = visual_modules.visible_lines(visual_source, masked_body) if visual_source is not None else None
    for offset, line in enumerate(masked_body.split("\n")):
        line_no = body_start_line + offset
        for m in MODULE_MOUNT_RE.finditer(line):
            raw_mount = m.group(1)
            if visible is not None and raw_mount in visual_modules.MOUNTS:
                if visible[offset][m.start():m.end()] != m[0]:
                    continue
                # Only the explicit content check opens the module. Addition
                # preflight keeps the existing presence and containment checks.
                if visual_mounts is not None:
                    visual_mounts.setdefault(visual_modules.MOUNTS[raw_mount], []).append(line_no)
                    continue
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
    subheadings = [
        line
        for line in section_lines
        if (hm := ANY_HEADING_RE.match(line)) and len(hm.group(1)) > section_level
    ]
    pillar_blob = "\n".join(structured + subheadings)
    missing: list[str] = []
    if not PILLAR_KEEP_RE.search(pillar_blob):
        missing.append("Keep/保留")
    if not PILLAR_REPLACE_RE.search(pillar_blob):
        missing.append("Replace/替换")
    if not PILLAR_NEVER_COPY_RE.search(pillar_blob):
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


def _check_ambiguous_hex_alpha(
    fm: dict[str, object], line_map: dict[str, int], diagnostics: list[dict]
) -> None:
    colors = fm.get("colors")
    if not isinstance(colors, dict):
        return
    for raw_key, raw_val in colors.items():
        if not isinstance(raw_val, str):
            continue
        key_str = str(raw_key)
        candidate = raw_val.strip()
        ref_match = TOKEN_REF_RE.fullmatch(candidate)
        if ref_match:
            if ref_match.group(1) == "colors":
                continue
            resolved = _resolve_fm_token_ref(candidate, fm)
            if not resolved:
                continue
            candidate = resolved.strip()
        m = AMBIGUOUS_HEX_ALPHA_RE.fullmatch(candidate)
        if not m:
            continue
        hex_body = m.group(1)
        digits = len(hex_body)
        if digits == 4:
            r = int(hex_body[0] * 2, 16)
            g = int(hex_body[1] * 2, 16)
            b = int(hex_body[2] * 2, 16)
            alpha = int(hex_body[3] * 2, 16) / 255.0
        else:
            r = int(hex_body[0:2], 16)
            g = int(hex_body[2:4], 16)
            b = int(hex_body[4:6], 16)
            alpha = int(hex_body[6:8], 16) / 255.0
        suggested = f"rgba({r}, {g}, {b}, {_format_alpha_decimal(alpha)})"
        diagnostics.append(
            {
                "severity": "WARN",
                "rule": "ambiguous-hex-alpha",
                "line": line_map.get(f"colors.{key_str}") or line_map.get("colors"),
                "token": f"colors.{key_str}",
                "value": candidate,
                "digits": digits,
                "suggested": suggested,
                "message": (
                    f"colors.{key_str} ({candidate}) uses ambiguous {digits}-digit hex alpha; "
                    f"rewrite as {suggested} to avoid CSS (#RRGGBBAA) vs native (#AARRGGBB) channel-order ambiguity"
                ),
            }
        )


class _ContrastCase(NamedTuple):
    fg_key: str
    bg_key: str | None
    mode: str | None = None
    pair: color_roles.ColorPair | None = None
    source: str | None = None

    def evidence(self, line_map: dict[str, int], fg: str | None, bg: str | None, ratio: float | None) -> dict:
        row = self.pair.evidence(self.mode, fg, bg, ratio)
        row["fg_line"] = line_map.get(f"colors.{self.fg_key}")
        row["bg_line"] = line_map.get(f"colors.{self.bg_key}") if self.bg_key else None
        row["line"] = row["fg_line"] or row["bg_line"] or line_map.get("colors")
        if not self.bg_key:
            row["bg_role"] = None
        if self.source:
            row["source"] = self.source
        return row


def _contrast_pairs(colors: dict, extended: bool, semantic_ink: bool):
    if not extended:
        for fg, bg in CONTRAST_PAIRS:
            if fg in colors and bg in colors:
                yield _ContrastCase(fg, bg)
        return

    pairs = dict.fromkeys(color_roles.PAIRS)
    for fg, bg in CONTRAST_BASE_PAIRS:
        pairs[color_roles.ColorPair(fg, bg)] = None
    light = {k for k in colors if not k.endswith("-dark")}
    dark = {k[:-5] for k in colors if k.endswith("-dark") and k != "on-dark"}
    # The historical on-dark/surface-dark pair need not describe a second theme.
    mirror = any(s in light and s in dark for s in colourway.SEMANTIC_SURFACES)
    if "on-dark" in colors and dark == {"surface"}:
        mirror = False

    for mode, suffix, local, other in (("light", "", light, dark), ("dark", "-dark", dark, light)):
        covered = set()
        candidates = {}
        for pair in pairs:
            fg, bg = pair.fg_role, pair.bg_role
            if fg in local:
                candidates.setdefault(fg, []).append(pair)
            # A dedicated label in one mode does not preclude sharing in the other.
            shared = semantic_ink and fg != "on-accent" and bg.endswith("-fill")
            other_label = fg in other or (shared and "on-accent" in other)
            # Surfaces are alternatives, not an obligation to define all layers.
            # Dedicated fills, washes and interaction states require their label.
            surface = bg in colourway.SEMANTIC_SURFACES or bg in ("background", "paper")
            if bg in local:
                if surface and fg not in local and not (mirror and fg in other and pair.minimum):
                    continue
            elif surface or not (mirror and bg in other and other_label):
                continue
            via = None
            if shared and fg not in local:
                fg = "on-accent"
                pair = pair._replace(fg_role=fg)
                via = "style:ink-paper (semantic-ink)"
            covered.add(fg)
            yield _ContrastCase(fg + suffix, bg + suffix, mode, pair, via)

        for fg, choices in candidates.items():
            if fg not in covered and choices[0].minimum is not None:
                # Report one missing background, not one per alternative.
                pair = choices[0]
                bg = pair.bg_role if len(choices) == 1 else None
                yield _ContrastCase(fg + suffix, bg + suffix if bg else None, mode, pair)
    if "on-dark" in colors:
        yield _ContrastCase("on-dark", "surface-dark", "dark", color_roles.ColorPair("on-dark", "surface"))


class _RoleValue(NamedTuple):
    raw: str | None
    parsed: _Color | None
    reason: str | None
    cause: str | None = None


_ROLE_CHANNEL = re.compile(r"([+-]?(?:[0-9]*\.[0-9]+|[0-9]+)(?:e[+-]?[0-9]+)?)(%|deg)?")


def _supported_role_channel(name: str, index: int, part: str) -> bool:
    token = _ROLE_CHANNEL.fullmatch(part)
    if not token:
        return False
    number, unit = float(token[1]), token[2]
    if not math.isfinite(number):
        return False
    if (name.startswith("hsl") and index == 0) or (name == "oklch" and index == 2):
        return unit != "%"  # Hue wraps, including negative angles.
    if unit == "%":
        return 0 <= number <= 100
    if unit or number < 0:
        return False
    if index == 3:
        return number <= 1
    if name.startswith("rgb"):
        return number <= 255
    if name == "oklch":
        # Stay within the converter's 0–100% reference range for L and C.
        # In particular, the legacy scanner interprets unitless L > 1 as percent.
        return number <= (1 if index == 0 else 0.4)
    return False  # HSL saturation and lightness require percentages.


def _parse_role_color(value: str) -> _Color | None:
    # The legacy scanner tolerates partial channels. Validate the entire literal
    # before reusing its colour conversion and alpha handling for role evidence.
    if value.startswith("#"):
        return _parse_color_with_alpha(value)
    function = re.fullmatch(r"(rgba?|hsla?|oklch)\(([^()]*)\)", value.lower())
    if not function:
        return None
    name, args = function.groups()
    if "," in args:
        if name == "oklch" or "/" in args:
            return None
        parts = [part.strip() for part in args.split(",")]
        if len(parts) not in (3, 4):
            return None
        if name.startswith("rgb") and len({p.endswith("%") for p in parts[:3]}) != 1:
            return None  # Only modern space-separated RGB permits mixed units.
    else:
        channels, slash, alpha = args.partition("/")
        parts = channels.split()
        if len(parts) != 3:
            return None
        if slash:
            parts.append(alpha.strip())

    if not all(_supported_role_channel(name, index, part) for index, part in enumerate(parts)):
        return None
    return _parse_color_with_alpha(value)


def _role_value(fm: dict, key: str | None) -> _RoleValue:
    if key is None:
        return _RoleValue(None, None, "missing applicable background")
    if key not in fm["colors"]:
        return _RoleValue(None, None, f"missing colors.{key}", f"{{colors.{key}}}")
    value = fm["colors"][key]
    terminal = f"colors.{key}"
    visited = {}
    while isinstance(value, str):
        value = value.strip()
        ref = TOKEN_REF_RE.fullmatch(value)
        if not ref:
            parsed = _parse_role_color(value)
            if parsed:
                return _RoleValue(value, parsed, None)
            break
        if value in visited:
            # A token has only one outgoing reference. The least member of the
            # loop identifies it uniquely, excluding any path leading into it.
            first = min(member for member, index in visited.items() if index >= visited[value])
            return _RoleValue(value, None, f"reference cycle at {value}", f"cycle:{first}")
        visited[value] = len(visited)
        group, token = ref.groups()
        if group == "component":
            group = "components"
        table = fm.get(group)
        if not isinstance(table, dict) or token not in table:
            return _RoleValue(value, None, f"dangling-token-ref {value}", value)
        terminal = f"{group}.{token}"
        value = table[token]
    return _RoleValue(str(value), None, f"unparseable color for {terminal}", f"invalid:{terminal}")


def _unverified_role(row: dict, fg: _RoleValue, bg: _RoleValue, diagnostics: list[dict],
                     reported: set[str]) -> None:
    reasons = [v.reason for v in (fg, bg) if v.reason]
    row["reason"] = "; ".join(reasons)
    row["fix"] = "Declare or repair the same-mode role and its background with resolvable colors."
    for value, line in ((fg, row["fg_line"]), (bg, row["bg_line"])):
        reason = value.reason
        if not reason:
            continue
        cause = value.cause
        if cause is None:  # No applicable background for this foreground.
            cause = f"background:{row['mode']}:{row['fg_role']}"
            reason += f" for {row['fg_role']} ({row['mode']})"
        if cause in reported:
            continue
        reported.add(cause)
        diagnostics.append({
            "rule": "color-role-unverified", "severity": "WARN",
            "line": line or row["line"],
            "mode": row["mode"], "state": row["state"],
            "message": f"{reason}; {row['fix']}",
        })


def _alpha_remedy(min_safe_alpha: float | None, bands: list[list[float]], minimum: float) -> str:
    if min_safe_alpha is not None:
        return (f"raise bg alpha to >= {min_safe_alpha:.2f} "
                f"for safe suffix [{min_safe_alpha:.2f}, 1.00]")
    if bands:
        bands_str = ", ".join(f"{lo:.2f}..{hi:.2f}" for lo, hi in bands)
        return ("no monotonic safe alpha suffix to 1.00 "
                f"(interior feasible band [{bands_str}] drops below {minimum}:1 again by 1.00); "
                "adjust foreground or base fill color")
    return "no safe bg alpha up to 1.00; adjust foreground or base fill color"


def _check_contrast(
    fm: dict[str, object],
    line_map: dict[str, int],
    diagnostics: list[dict],
    raw_text: str = "",
    catalog_dir: Path | None = None,
    rows: list[dict] | None = None,
) -> None:
    colors = fm.get("colors")
    if not isinstance(colors, dict):
        return
    baseline_translucent = None
    source = _catalog_color_source(raw_text, catalog_dir, unique=True) if rows is not None else None
    semantic_ink = (
        source is not None and source.entry["id"] == "style:ink-paper"
        and source.spec is not None and colourway.model_of(source.spec) == colourway.MODEL_SEMANTIC_INK
    )
    if rows is not None:
        values = {}
        reported = {d["ref"] for d in diagnostics if d["rule"] == "dangling-token-ref"}
    for case in _contrast_pairs(colors, rows is not None, semantic_ink):
        fg_key, bg_key = case.fg_key, case.bg_key
        if rows is None:
            fg_raw = _resolve_fm_token_ref(colors[fg_key], fm)
            bg_raw = _resolve_fm_token_ref(colors[bg_key], fm)
            if not fg_raw or not bg_raw:
                continue
            fg_parsed = _parse_color_with_alpha(fg_raw)
            bg_parsed = _parse_color_with_alpha(bg_raw)
            if fg_parsed is None or bg_parsed is None:
                continue
        else:
            for key in (fg_key, bg_key):
                if key not in values:
                    values[key] = _role_value(fm, key)
            fg, bg = values[fg_key], values[bg_key]
            fg_raw, bg_raw = fg.raw, bg.raw
            fg_parsed, bg_parsed = fg.parsed, bg.parsed
        ratio = None
        if fg_parsed and bg_parsed:
            fg_hex, fg_alpha = fg_parsed
            bg_hex, bg_alpha = bg_parsed
            if bg_alpha < 1.0:
                ratio, worst_backdrop, ratio_white, ratio_black = (
                    _translucent_worst_contrast(fg_hex, fg_alpha, bg_hex, bg_alpha)
                )
            else:
                effective_fg = colourway.over(fg_hex, bg_hex, fg_alpha) if fg_alpha < 1.0 else fg_hex
                ratio = colourway.contrast(effective_fg, bg_hex)

        if rows is not None:
            row = case.evidence(line_map, fg_raw, bg_raw, ratio)
            rows.append(row)
            if ratio is None:
                _unverified_role(row, fg, bg, diagnostics, reported)
                continue
            if bg_alpha < 1.0:
                row.update(bg_alpha=bg_alpha, worst_backdrop=worst_backdrop,
                           ratio_on_white=ratio_white, ratio_on_black=ratio_black)
            if row["status"] != "fail":
                continue
        elif ratio >= colourway.TEXT_MIN:
            continue

        minimum = case.pair.minimum if case.pair else colourway.TEXT_MIN
        ratio_text = f"{ratio:.3f}" if round(ratio, 2) >= minimum else f"{ratio:.2f}"
        line = line_map.get(f"colors.{fg_key}") or line_map.get("colors")
        if bg_alpha < 1.0:
            if baseline_translucent is None:
                if rows is None:
                    source = _catalog_color_source(raw_text, catalog_dir, unique=False)
                baseline_translucent = _catalog_baseline_translucent_pairs(raw_text, source)
            expected = baseline_translucent.get((fg_key, bg_key))
            if _matches_baseline(expected, fg_parsed, bg_parsed, exact=rows is not None):
                if rows is not None:
                    row.update(status="exempt", reason="Unchanged catalog pair with matching provenance.")
                continue
            line = line_map.get(f"colors.{bg_key}") or line
            alpha, bands = _search_safe_alpha_suffix(fg_hex, fg_alpha, bg_hex, bg_alpha, minimum)
            remedy = _alpha_remedy(alpha, bands, minimum)
            rule = "translucent-contrast-below-aa"
            message = (
                f"colors.{fg_key} ({fg_raw}) on translucent colors.{bg_key} ({bg_raw}) "
                f"worst-case contrast is {ratio_text}:1 over {worst_backdrop} "
                f"(< {minimum}:1 WCAG AA; {remedy})"
            )
        else:
            remedy = f"Adjust {fg_key} or its background to reach {minimum:g}:1."
            rule = "contrast-below-aa"
            message = (
                f"colors.{fg_key} ({fg_raw}) on colors.{bg_key} ({bg_raw}) "
                f"contrast is {ratio_text}:1 (< {minimum}:1 WCAG AA)"
            )
        diagnostic = {
            "severity": "WARN", "rule": rule, "line": line,
            "fg": fg_key, "bg": bg_key, "fg_value": fg_raw, "bg_value": bg_raw,
        }
        if bg_alpha < 1.0:
            diagnostic["bg_alpha"] = round(bg_alpha, 4)
        diagnostic.update(ratio=round(ratio, 4), min=minimum)
        if bg_alpha < 1.0:
            diagnostic.update(worst_backdrop=worst_backdrop, ratio_on_white=round(ratio_white, 4),
                              ratio_on_black=round(ratio_black, 4), min_safe_alpha=alpha,
                              feasible_alpha_bands=bands)
        if rows is not None:
            row.update(rule=rule, line=line, fix=remedy, reason="Contrast below minimum.")
            if bg_alpha < 1.0:
                row.update(min_safe_alpha=alpha, feasible_alpha_bands=bands)
            diagnostic.update(mode=row["mode"], state=row["state"])
        diagnostic["message"] = message
        diagnostics.append(diagnostic)


def _format_px_number(px: float) -> int | float:
    return int(px) if px.is_integer() else round(px, 4)


def _check_spacing(
    fm: dict[str, object],
    line_map: dict[str, int],
    raw_text: str,
    catalog_dir: Path | None,
    diagnostics: list[dict],
) -> None:
    spacing = fm.get("spacing")
    if not isinstance(spacing, dict):
        return
    upstream_spacing = _upstream_catalog_spacing(raw_text, catalog_dir)
    parsed_px: dict[str, float] = {}
    lower_to_key: dict[str, str] = {}

    for key, raw_val in spacing.items():
        key_str = str(key)
        px = _parse_spacing_px(raw_val, fm)
        if px is None:
            continue
        parsed_px[key_str] = px
        lower_to_key.setdefault(key_str.lower(), key_str)
        if _is_off_4px_grid(px):
            if isinstance(raw_val, str):
                resolved_str = _resolve_fm_token_ref(raw_val, fm) or raw_val.strip()
            else:
                resolved_str = str(raw_val).strip()
            if upstream_spacing.get(key_str) == _normalize_dimension(resolved_str):
                continue
            px_val = _format_px_number(px)
            diagnostics.append(
                {
                    "severity": "WARN",
                    "rule": "spacing-off-grid",
                    "line": line_map.get(f"spacing.{key_str}") or line_map.get("spacing"),
                    "token": f"spacing.{key_str}",
                    "value": resolved_str,
                    "px": px_val,
                    "message": (
                        f"spacing.{key_str} ({resolved_str} = {px_val}px) is off the 4px spacing grid "
                        "(expected a multiple of 4px; 0px/1px/2px hairlines are exempt)"
                    ),
                }
            )

    reported_pairs: set[tuple[str, str]] = set()

    def _emit_inversion(low_key: str, high_key: str, *, strict_lt: bool) -> None:
        pair = (low_key, high_key)
        if pair in reported_pairs:
            return
        reported_pairs.add(pair)
        low_px = _format_px_number(parsed_px[low_key])
        high_px = _format_px_number(parsed_px[high_key])
        op = "<" if strict_lt else "<="
        diagnostics.append(
            {
                "severity": "WARN",
                "rule": "spacing-hierarchy-inversion",
                "line": line_map.get(f"spacing.{high_key}") or line_map.get("spacing"),
                "low_token": f"spacing.{low_key}",
                "high_token": f"spacing.{high_key}",
                "low_px": low_px,
                "high_px": high_px,
                "message": (
                    f"spacing.{low_key} ({low_px}px) must be {op} spacing.{high_key} ({high_px}px) "
                    "to preserve spacing hierarchy"
                ),
            }
        )

    for ladder in STRICT_SPACING_LADDERS:
        present = [lower_to_key[name] for name in ladder if name in lower_to_key]
        for low_key, high_key in zip(present, present[1:]):
            if parsed_px[low_key] >= parsed_px[high_key]:
                _emit_inversion(low_key, high_key, strict_lt=True)

    for inner_name, pad_name, outer_name in NESTED_SPACING_TRIPLES:
        inner_key = lower_to_key.get(inner_name)
        pad_key = lower_to_key.get(pad_name)
        outer_key = lower_to_key.get(outer_name)
        if inner_key is not None and pad_key is not None:
            if parsed_px[inner_key] > parsed_px[pad_key]:
                _emit_inversion(inner_key, pad_key, strict_lt=False)
        if pad_key is not None and outer_key is not None:
            if parsed_px[pad_key] >= parsed_px[outer_key]:
                _emit_inversion(pad_key, outer_key, strict_lt=True)
        if inner_key is not None and outer_key is not None:
            if parsed_px[inner_key] >= parsed_px[outer_key]:
                _emit_inversion(inner_key, outer_key, strict_lt=True)


def _check_typography(
    fm: dict[str, object],
    line_map: dict[str, int],
    raw_text: str,
    catalog_dir: Path | None,
    diagnostics: list[dict],
) -> None:
    typography = fm.get("typography")
    if not isinstance(typography, dict):
        return
    baseline_typo = _catalog_baseline_typography(raw_text, catalog_dir)
    tier_entries: dict[int, list[_TypographyTierEntry]] = {}

    for raw_role, role_val in typography.items():
        if not isinstance(role_val, dict):
            continue
        role_key = str(raw_role)
        role_lower = role_key.lower()
        role_baseline = baseline_typo.get(role_key, {})

        # 1. typography-fixed-line-height (inspect every alias key; no short-circuit)
        for lh_field, lh_raw in _iter_role_fields(role_val, "lineHeight", "line-height"):
            fixed_lh = _parse_fixed_line_height(lh_raw, fm)
            if fixed_lh is None:
                continue
            lh_str, lh_unit = fixed_lh
            if _normalize_dimension(lh_str) not in role_baseline.get("lineHeight", set()):
                lh_line = (
                    line_map.get(f"typography.{role_key}.{lh_field}")
                    or line_map.get(f"typography.{role_key}")
                    or line_map.get("typography")
                )
                diagnostics.append(
                    {
                        "severity": "WARN",
                        "rule": "typography-fixed-line-height",
                        "line": lh_line,
                        "token": f"typography.{role_key}.{lh_field}",
                        "role": role_key,
                        "value": lh_str,
                        "unit": lh_unit,
                        "message": (
                            f"typography.{role_key}.{lh_field} ({lh_str}) uses a fixed "
                            f"'{lh_unit}' unit; switch to a unitless ratio "
                            "(e.g. 1.4-1.6 for body, 1.1-1.25 for headings) or 'normal'"
                        ),
                    }
                )

        # 2. fontSize static px/rem parse (Web 1rem = 16px) -> body floor & scale tiers
        for fs_field, fs_raw in _iter_role_fields(role_val, "fontSize", "font-size"):
            parsed_fs = _parse_typography_font_size_px(fs_raw, fm)
            if parsed_fs is None:
                continue
            px, fs_str = parsed_fs
            fs_line = (
                line_map.get(f"typography.{role_key}.{fs_field}")
                or line_map.get(f"typography.{role_key}")
                or line_map.get("typography")
            )

            if role_lower in TYPOGRAPHY_BODY_ALIASES and px < TYPOGRAPHY_BODY_MIN_PX - 1e-9:
                if _normalize_dimension(fs_str) not in role_baseline.get("fontSize", set()):
                    px_val = _format_px_number(px)
                    diagnostics.append(
                        {
                            "severity": "WARN",
                            "rule": "typography-body-floor",
                            "line": fs_line,
                            "token": f"typography.{role_key}.{fs_field}",
                            "role": role_key,
                            "value": fs_str,
                            "px": px_val,
                            "min_px": int(TYPOGRAPHY_BODY_MIN_PX),
                            "message": (
                                f"typography.{role_key}.{fs_field} ({fs_str} = {px_val}px) is below "
                                "the 14px (0.875rem) body floor (Web 1rem = 16px static check)"
                            ),
                        }
                    )

            for tier_idx, aliases in enumerate(TYPOGRAPHY_SCALE_TIERS):
                if role_lower in aliases:
                    tier_entries.setdefault(tier_idx, []).append(
                        _TypographyTierEntry(role_key, fs_field, px, fs_str, fs_line)
                    )
                    break

    # 3. typography-scale-inversion across ALL ordered tier pairs (adjacent and non-adjacent, incl. body vs headings)
    reported_pairs: set[tuple[str, str, str, str]] = set()

    def _check_pair(high: _TypographyTierEntry, low: _TypographyTierEntry) -> None:
        if low.px < high.px - 1e-9:
            return
        pair = (low.role_key, low.field, high.role_key, high.field)
        if pair in reported_pairs:
            return
        reported_pairs.add(pair)
        if (
            _normalize_dimension(low.resolved_str)
            in baseline_typo.get(low.role_key, {}).get("fontSize", set())
            and _normalize_dimension(high.resolved_str)
            in baseline_typo.get(high.role_key, {}).get("fontSize", set())
        ):
            return
        low_px_val = _format_px_number(low.px)
        high_px_val = _format_px_number(high.px)
        diagnostics.append(
            {
                "severity": "WARN",
                "rule": "typography-scale-inversion",
                "line": low.line_no or high.line_no or line_map.get("typography"),
                "low_token": f"typography.{low.role_key}.{low.field}",
                "high_token": f"typography.{high.role_key}.{high.field}",
                "low_role": low.role_key,
                "high_role": high.role_key,
                "low_px": low_px_val,
                "high_px": high_px_val,
                "message": (
                    f"typography.{low.role_key}.{low.field} ({low_px_val}px) must be < "
                    f"typography.{high.role_key}.{high.field} ({high_px_val}px) "
                    "to preserve typography scale hierarchy"
                ),
            }
        )

    present_tiers = sorted(tier_entries.keys())
    for idx_high, high_tier in enumerate(present_tiers):
        for low_tier in present_tiers[idx_high + 1 :]:
            for high_entry in tier_entries[high_tier]:
                for low_entry in tier_entries[low_tier]:
                    _check_pair(high_entry, low_entry)


def _color_css_candidates(key: str) -> list[str]:
    base = key.lower()
    candidates = [f"--color-{base}", f"--{base}"]
    for alias in THEME_COLOR_ALIASES.get(base, ()):
        if alias not in candidates:
            candidates.append(alias)
    return candidates


def _resolve_css_color_for_key(
    key: str,
    props: dict[str, str],
    dark_props: dict[str, str],
    dark_resolve_map: dict[str, str],
    sources: dict[str, str],
    dark_sources: dict[str, str],
    dc: object,
) -> tuple[str | None, str | None, str | None]:
    """Resolve a DESIGN.md color key against scanned CSS props using drift-check precedence."""
    if key.endswith("-dark") and len(key) > 5:
        base_key = key[:-5]
        for cand in _color_css_candidates(base_key):
            if cand in dark_props:
                return (
                    cand,
                    dc.resolve_var(dark_props[cand], dark_resolve_map),
                    dark_sources.get(cand),
                )
        for cand in _color_css_candidates(key):
            if cand in props:
                return (
                    cand,
                    dc.resolve_var(props[cand], props),
                    sources.get(cand),
                )
        return None, None, None
    for cand in _color_css_candidates(key):
        if cand in props:
            return (
                cand,
                dc.resolve_var(props[cand], props),
                sources.get(cand),
            )
    return None, None, None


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
            matched_var, css_val, css_file = _resolve_css_color_for_key(
                key, props, dark_props, dark_resolve_map, sources, dark_sources, dc
            )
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
                if not _is_font_family_css_var(key, css_val):
                    continue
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


def _color_role_report(rows: list[dict], diagnostics: list[dict], line: int | None) -> dict:
    counts = dict.fromkeys(("pass", "fail", "unverified", "report_only", "exempt"), 0)
    for row in rows:
        counts[row["status"]] += 1
    tested = counts["pass"] + counts["fail"]
    if not tested and not counts["unverified"]:
        diagnostics.append({
            "severity": "WARN", "rule": "color-roles-zero-coverage", "line": line,
            "message": "No applicable required pair. Declare a foreground and its background in colors.",
        })
    return {
        "source": "DESIGN.md",
        "model": "Contract values only; translucent backgrounds use white and black backdrops, "
                 "not arbitrary images, gradients or the rendered UI.",
        "summary": {"tested": tested, **counts, "zero_coverage": not tested},
        "pairs": rows,
    }


def validate_design_file(
    design_path: Path,
    *,
    root: Path,
    check_drift: bool = False,
    check_color_roles: bool = False,
    check_visual_modules: bool = False,
    adding_visual_modules: bool = False,
    strict: bool = False,
    catalog_dir: Path | None = None,
) -> dict:
    """Validate a DESIGN.md file and return a structured result dict."""
    raw_bytes = design_path.read_bytes()
    raw_text = raw_bytes.decode("utf-8", errors="replace")
    diagnostics: list[dict] = []
    rows = [] if check_color_roles else None
    visual_mounts = {} if check_visual_modules else None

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
        source = body if check_visual_modules or adding_visual_modules else None
        _check_module_mounts(masked_body, body_start_line, root, diagnostics, source, visual_mounts)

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

        # WARN: ambiguous-hex-alpha
        if fm is not None:
            _check_ambiguous_hex_alpha(fm, line_map, diagnostics)

        # WARN: contrast-below-aa & translucent-contrast-below-aa
        if fm is not None:
            _check_contrast(fm, line_map, diagnostics, raw_text, catalog_dir, rows)

        # WARN: spacing-off-grid & spacing-hierarchy-inversion
        if fm is not None:
            _check_spacing(fm, line_map, raw_text, catalog_dir, diagnostics)

        # WARN: typography-fixed-line-height, typography-scale-inversion & typography-body-floor
        if fm is not None:
            _check_typography(fm, line_map, raw_text, catalog_dir, diagnostics)

        # WARN: token-drift
        if check_drift and fm is not None:
            _check_token_drift(fm, line_map, root, diagnostics)

    report = None
    if rows is not None:
        report = _color_role_report(rows, diagnostics, line_map.get("colors"))

    visual_report = None
    if visual_mounts is not None:
        visual_report = visual_modules.check(root, visual_mounts)
        diagnostics.extend(visual_report["diagnostics"])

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
        **({"color_roles": report} if report is not None else {}),
        **({"visual_modules": visual_report} if visual_report is not None else {}),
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
        if "module" in diag and "field" in diag:
            loc = f"{diag['module']} {diag['field']} {loc}"
        lines.append(f"[{diag['severity']}] {diag['rule']}: {loc}{diag['message']}")
    summary = result.get("summary", {})
    err_count = summary.get("errors", 0)
    warn_count = summary.get("warnings", 0)
    verdict = "PASS" if result.get("ok") else "FAIL"
    if report := result.get("color_roles"):
        counts = report["summary"]
        coverage = ", ".join(f"{k}={v}" for k, v in counts.items() if k != "zero_coverage")
        if counts["zero_coverage"]:
            coverage += " (zero coverage)"
        lines.append(f"color roles ({report['source']}): {coverage}")
        lines.append(report["model"])
        from seed_palette import format_row

        for row in report["pairs"]:
            line = f"  {format_row(row)}  lines {row['fg_line']}/{row['bg_line']}"
            if "source" in row:
                line += f"  via {row['source']}"
            if "reason" in row:
                line += f"  {row['reason']}"
            if "fix" in row:
                line += f"  {row['fix']}"
            lines.append(line)
        if result["ok"] and warn_count:
            verdict = "WARN"
    if visual := result.get("visual_modules"):
        scope = ", ".join(visual["scope"]) or "none"
        coverage = f"{visual['checked_modules']} module(s), {visual['records']} record(s)"
        if visual["zero_coverage"]:
            coverage += " (zero coverage)"
            if result["ok"]:
                verdict = "NO VISUAL COVERAGE"
        lines.append(f"visual modules ({scope}): {coverage}")
        lines.append(visual["limits"])
        if result["ok"] and warn_count:
            verdict = "WARN"
    lines.append(f"summary: {err_count} error(s), {warn_count} warning(s) — {verdict}")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# DESIGN.md init scaffolding, CSS token capture, and 1+8 companion module stubs
# ---------------------------------------------------------------------------

_VALID_TOKEN_KEY_RE = re.compile(r"^[a-zA-Z0-9_-]+$")
_PURE_DIMENSION_RE = re.compile(
    r"^[+-]?(?:\d+\.?\d*|\.\d+)(?:px|rem|em|%|ch|vh|vw|pt|ex|ms|s)?$",
    re.IGNORECASE,
)
_NON_FONT_FAMILY_PREFIXES = (
    "size-",
    "weight-",
    "line-height-",
    "leading-",
    "tracking-",
    "letter-spacing-",
)

CAPTURE_LIGHT_COLOR_PRIORITY: tuple[str, ...] = (
    "canvas",
    "surface",
    "surface-strong",
    "background",
    "paper",
    "ink",
    "ink-muted",
    "text-primary",
    "body",
    "muted",
    "primary",
    "on-primary",
    "accent",
    "on-accent",
    "border",
    "border-strong",
    "success",
    "warning",
    "danger",
    "error",
    "info",
)
CAPTURE_DARK_COLOR_PRIORITY: tuple[str, ...] = (
    *(f"{k}-dark" for k in CAPTURE_LIGHT_COLOR_PRIORITY),
    "on-dark",
)
CAPTURE_TYPOGRAPHY_PRIORITY: tuple[str, ...] = (
    "display",
    "heading",
    "sans",
    "body",
    "ui",
    "serif",
    "mono",
    "code",
)
CAPTURE_ROUNDED_PRIORITY: tuple[str, ...] = (
    "none",
    "xs",
    "sm",
    "md",
    "lg",
    "xl",
    "2xl",
    "pill",
    "full",
)
CAPTURE_SPACING_PRIORITY: tuple[str, ...] = (
    "2xs",
    "xs",
    "sm",
    "md",
    "lg",
    "xl",
    "2xl",
    "tight",
    "related",
    "inset",
    "group",
    "section",
    "inner",
    "pad",
    "outer",
    "1",
    "2",
    "3",
    "4",
    "6",
    "8",
    "gutter",
)

DEFAULT_LIGHT_COLORS: dict[str, str] = {
    "canvas": "#ffffff",
    "surface": "#f8fafc",
    "ink": "#0f172a",
    "muted": "#475569",
    "primary": "#1d4ed8",
    "on-primary": "#ffffff",
    "border": "#cbd5e1",
}
DEFAULT_DARK_COLORS: dict[str, str] = {
    "canvas-dark": "#0f172a",
    "surface-dark": "#1e293b",
    "ink-dark": "#f8fafc",
    "muted-dark": "#cbd5e1",
    "primary-dark": "#60a5fa",
    "on-primary-dark": "#0f172a",
    "border-dark": "#334155",
}
DEFAULT_TYPOGRAPHY: dict[str, str] = {
    "display": "Inter, -apple-system, BlinkMacSystemFont, sans-serif",
    "body": "Inter, -apple-system, BlinkMacSystemFont, sans-serif",
    "mono": "ui-monospace, SFMono-Regular, Menlo, monospace",
}
DEFAULT_ROUNDED: dict[str, str] = {
    "sm": "4px",
    "md": "8px",
    "lg": "12px",
    "full": "9999px",
}
DEFAULT_SPACING: dict[str, str] = {
    "2xs": "4px",
    "xs": "8px",
    "sm": "12px",
    "md": "16px",
    "lg": "24px",
    "xl": "32px",
    "2xl": "48px",
}

COMPANION_MODULE_SUMMARIES: dict[str, str] = {
    "routes": "Page routes, shell layouts, responsive breakpoints, and empty/error fallbacks",
    "components": "Core UI primitives, interactive state matrix, and DESIGN.md token bindings",
    "icons": "Icon stroke/size scale, baseline alignment, and accessible label rules",
    "motion": "Duration/easing tokens, GPU-composited properties, and reduced-motion fallbacks",
    "interaction": "Focus rings, keyboard navigation, async feedback thresholds, and error recovery",
    "effects": "Effect purpose, target, input, trigger, stop conditions and accessible fallback",
    "shaders": "Rendering backend, parameters, texture provenance, colour output and failure handling",
    "scenes": "Space, camera, ordered chapters, resources, budget and alternate reading path",
}


def _normalize_md(text: str) -> str:
    """Normalize Markdown text to UTF-8 LF, zero trailing whitespace, single trailing LF."""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip(" \t") for line in normalized.split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines) + "\n"


def _yaml_quote(value: str) -> str:
    """Return a double-quoted YAML scalar safe for parse_yaml_frontmatter."""
    escaped = (
        str(value)
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r", " ")
        .replace("\n", " ")
        .replace("\t", " ")
    )
    return f'"{escaped}"'


def validate_init_mode(mode: str) -> str:
    """Validate init --mode; reject reproduce with explicit routing to image-to-ui-skill."""
    norm = (mode or "").strip().lower()
    if norm == "reproduce":
        raise ValueError(
            "mode 'reproduce' is out of scope for design-atlas: "
            "faithful website or screenshot reproduction must be routed to image-to-ui-skill"
        )
    if norm not in INIT_MODES:
        raise ValueError(
            f"invalid mode {mode!r}; expected one of: {', '.join(INIT_MODES)}"
        )
    return norm


def parse_modules_arg(raw: str | None, *, incremental: bool = False) -> tuple[str, ...]:
    """Parse the eight supported Companion Module names in first-use order."""
    if raw is None:
        return ()
    allowed = VISUAL_MODULES if incremental else COMPANION_MODULES
    option = "--add-modules" if incremental else "--modules"
    allowed_str = ", ".join(allowed)
    result: list[str] = []
    seen: set[str] = set()
    for part in raw.split(","):
        token = part.strip()
        if not token:
            raise ValueError(
                f"empty module name in {option} {raw!r}; "
                f"allowed Companion Modules: {allowed_str}"
            )
        low = token.lower()
        if low in OUT_OF_SCOPE_3D_MODULES or low.startswith(("scenes/", "3d")):
            raise ValueError(
                f"unsupported module {token!r}: 3D scene modeling, lighting, and @scenes/* "
                f"templates are out of scope for design-atlas; "
                f"allowed Companion Modules: {allowed_str}"
            )
        if low not in allowed:
            raise ValueError(
                f"unknown companion module {token!r} for {option}; "
                f"allowed Companion Modules: {allowed_str}"
            )
        if low not in seen:
            seen.add(low)
            result.append(low)
    return tuple(result)


def _companion_mount(mod: str) -> str:
    return f"- @design/{mod}.md — {COMPANION_MODULE_SUMMARIES[mod]}"


def _visible_visual_text(body: str) -> str:
    masked = mask_html_comments(mask_markdown_code(body))
    if "<!--" in masked:
        raise ValueError("close the HTML comment in DESIGN.md before adding mounts")
    return "\n".join(visual_modules.visible_lines(body, masked))


def append_visual_mounts(original: bytes, modules: tuple[str, ...]) -> bytes:
    """Preserve all original bytes, including BOM, line endings and trailing spaces."""
    text = original.decode("utf-8")
    if not text.lstrip("\ufeff").strip() or "\0" in text:
        raise ValueError("expected a nonempty UTF-8 DESIGN.md")
    _, body, _ = split_frontmatter(text)
    visible = _visible_visual_text(body)
    # Reject case and path aliases even on a host where they resolve to the same file.
    wanted = {f"design/{name}.md": name for name in modules}
    mounted = set()
    for match in re.finditer(MODULE_MOUNT_RE.pattern, visible, re.M | re.I):
        raw = match.group(1)
        path = Path(raw.replace("\\", "/")).as_posix().casefold()
        if path in wanted:
            if path != raw or path in mounted:
                raise ValueError(f"ambiguous mount @{raw} in DESIGN.md, expected a single @{path}")
            mounted.add(path)
    missing = [name for path, name in wanted.items() if path not in mounted]
    if not missing:
        return original
    heading = "## Visual modules"
    headings = re.findall(r"^##? .+$", visible, re.M)
    prefix = "" if headings and headings[-1] == heading else f"{heading}\n\n"
    additions = prefix + "\n".join(_companion_mount(name) for name in missing) + "\n"
    newline = re.search(r"\r\n?|\n", text)
    separator = newline.group() if newline else "\n"
    suffix = ("\n" if text.endswith(("\r", "\n")) else "\n\n") + additions
    updated = _visible_visual_text(body + suffix)
    if not updated.endswith(additions):
        raise ValueError("cannot append visible mounts inside an unfinished Markdown block")
    return original + suffix.replace("\n", separator).encode("utf-8")


def _format_captured_color(resolved: str) -> str | None:
    parsed = _parse_color_with_alpha(resolved)
    if parsed is None:
        return None
    rgb_hex, alpha = parsed
    if alpha >= 1.0:
        return rgb_hex.lower()
    return re.sub(r"\s+", " ", resolved.strip())


def _cap_ordered_map(
    items: dict[str, str],
    priority: tuple[str, ...],
    cap: int,
) -> tuple[dict[str, str], int]:
    ordered_keys = [k for k in priority if k in items]
    seen = set(ordered_keys)
    ordered_keys.extend(sorted(k for k in items if k not in seen))
    kept = {k: items[k] for k in ordered_keys[:cap]}
    return kept, max(0, len(ordered_keys) - cap)


def _extract_color_key(css_var: str) -> str | None:
    if css_var.startswith("--color-"):
        key = css_var[len("--color-") :]
    elif css_var.startswith(
        ("--font-", "--radius-", "--rounded-", "--space-", "--spacing-")
    ):
        return None
    elif css_var.startswith("--"):
        key = css_var[2:]
    else:
        return None
    if not key or not _VALID_TOKEN_KEY_RE.fullmatch(key):
        return None
    return key


def _is_font_family_css_var(key: str, resolved_value: str) -> bool:
    """Return True when a --font-<key> CSS var holds a font family rather than a dimension/weight."""
    if not key or key.lower().startswith(_NON_FONT_FAMILY_PREFIXES):
        return False
    cleaned = re.sub(r"\s+", " ", resolved_value.strip())
    if not cleaned or _PURE_DIMENSION_RE.fullmatch(cleaned):
        return False
    return True


def _capture_dimension_vars(
    props: dict[str, str],
    prefixes: tuple[str, ...],
    dc: object,
) -> dict[str, str]:
    captured: dict[str, str] = {}
    for prefix in prefixes:
        for var_name, raw_val in sorted(props.items()):
            if not var_name.startswith(prefix):
                continue
            key = var_name[len(prefix) :]
            if not key or key in captured or not _VALID_TOKEN_KEY_RE.fullmatch(key):
                continue
            resolved = dc.resolve_var(raw_val, props).strip()
            if not resolved:
                continue
            captured[key] = _normalize_dimension(resolved)
    return captured


def _cap_and_record(
    items: dict[str, str],
    priority: tuple[str, ...],
    cap: int,
    *,
    tag: str,
    label: str,
    omitted: list[str],
    notes: list[str],
) -> dict[str, str]:
    kept, excess = _cap_ordered_map(items, priority, cap)
    if excess:
        omitted.append(f"{tag}: omitted {excess} extra {label} variable(s) (cap {cap})")
        notes.append(f"{tag}: omitted {excess} extra {label} variables to avoid raw style dump")
    return kept


def capture_tokens_from_project(root: Path) -> dict:
    """Capture bounded, drift-aligned semantic tokens from project CSS (read-only)."""
    dc = _dc()
    scan = dc.scan_css_tokens(root)
    props: dict[str, str] = scan["props"]
    sources: dict[str, str] = scan["sources"]
    dark_props: dict[str, str] = scan["dark_props"]
    dark_sources: dict[str, str] = scan["dark_sources"]
    files: list[str] = list(scan["files"])
    notes: list[str] = list(scan["notes"])
    omitted: list[str] = []
    dark_resolve_map = {**props, **dark_props}

    # 1. Discover candidate light & dark color keys and resolve via exact drift-check rules
    light_candidates: set[str] = set()
    dark_candidates: set[str] = set()

    for var_name in props:
        key = _extract_color_key(var_name)
        if key is None:
            continue
        if key.endswith("-dark") and len(key) > 5:
            dark_candidates.add(key)
        else:
            light_candidates.add(key)

    for var_name in dark_props:
        base_key = _extract_color_key(var_name)
        if base_key is None:
            continue
        dark_key = base_key if base_key.endswith("-dark") and len(base_key) > 5 else f"{base_key}-dark"
        dark_candidates.add(dark_key)

    raw_light_colors: dict[str, str] = {}
    for key in sorted(light_candidates):
        _matched, css_val, _file = _resolve_css_color_for_key(
            key, props, dark_props, dark_resolve_map, sources, dark_sources, dc
        )
        if css_val is None:
            continue
        formatted = _format_captured_color(css_val)
        if formatted is not None:
            raw_light_colors[key] = formatted

    raw_dark_colors: dict[str, str] = {}
    for key in sorted(dark_candidates):
        _matched, css_val, _file = _resolve_css_color_for_key(
            key, props, dark_props, dark_resolve_map, sources, dark_sources, dc
        )
        if css_val is None:
            continue
        formatted = _format_captured_color(css_val)
        if formatted is not None:
            raw_dark_colors[key] = formatted

    # 2. Typography (--font-<key>)
    raw_typography: dict[str, str] = {}
    for var_name, raw_val in sorted(props.items()):
        if not var_name.startswith("--font-"):
            continue
        key = var_name[len("--font-") :]
        if not key or not _VALID_TOKEN_KEY_RE.fullmatch(key):
            continue
        resolved = re.sub(r"\s+", " ", dc.resolve_var(raw_val, props).strip())
        if not _is_font_family_css_var(key, resolved):
            continue
        raw_typography[key] = resolved

    # 3. Rounded (--radius-<key> takes precedence over --rounded-<key>)
    raw_rounded = _capture_dimension_vars(props, ("--radius-", "--rounded-"), dc)

    # 4. Spacing (--space-<key> takes precedence over --spacing-<key>)
    raw_spacing = _capture_dimension_vars(props, ("--space-", "--spacing-"), dc)

    # 5. Apply anti-raw-dump hard caps deterministically
    light_colors = _cap_and_record(
        raw_light_colors,
        CAPTURE_LIGHT_COLOR_PRIORITY,
        CAPTURE_MAX_COLORS,
        tag="capped-colors",
        label="CSS color",
        omitted=omitted,
        notes=notes,
    )
    dark_colors = _cap_and_record(
        raw_dark_colors,
        CAPTURE_DARK_COLOR_PRIORITY,
        CAPTURE_MAX_DARK_COLORS,
        tag="capped-dark-colors",
        label="dark CSS color",
        omitted=omitted,
        notes=notes,
    )
    typography = _cap_and_record(
        raw_typography,
        CAPTURE_TYPOGRAPHY_PRIORITY,
        CAPTURE_MAX_TYPOGRAPHY,
        tag="capped-typography",
        label="CSS font",
        omitted=omitted,
        notes=notes,
    )
    rounded = _cap_and_record(
        raw_rounded,
        CAPTURE_ROUNDED_PRIORITY,
        CAPTURE_MAX_ROUNDED,
        tag="capped-rounded",
        label="CSS radius",
        omitted=omitted,
        notes=notes,
    )
    spacing = _cap_and_record(
        raw_spacing,
        CAPTURE_SPACING_PRIORITY,
        CAPTURE_MAX_SPACING,
        tag="capped-spacing",
        label="CSS spacing",
        omitted=omitted,
        notes=notes,
    )

    off_grid_spacing: list[str] = []
    for sp_key, sp_val in spacing.items():
        sp_px = _parse_spacing_px(sp_val, {"spacing": spacing})
        if sp_px is not None and _is_off_4px_grid(sp_px):
            off_grid_spacing.append(f"{sp_key}={sp_val}")
    if off_grid_spacing:
        joined_off = ", ".join(off_grid_spacing)
        omitted.append(
            f"spacing-grid: captured non-4px spacing token(s) ({joined_off}); "
            "preserved verbatim for CSS drift parity — align to 4px increments when refactoring"
        )
        notes.append(
            f"spacing-grid: captured non-4px spacing token(s) ({joined_off}); "
            "preserved verbatim so validate --check-drift stays clean"
        )

    captured_counts = {
        "colors": len(light_colors),
        "dark_colors": len(dark_colors),
        "typography": len(typography),
        "rounded": len(rounded),
        "spacing": len(spacing),
    }

    # 6. Supply minimal AA-passing fallbacks ONLY for empty categories without colliding with CSS vars
    if not light_colors:
        omitted.append(
            "colors: no light-mode CSS color variables detected; temporary AA fallback skeleton inserted"
        )
        for k, v in DEFAULT_LIGHT_COLORS.items():
            matched, _, _ = _resolve_css_color_for_key(
                k, props, dark_props, dark_resolve_map, sources, dark_sources, dc
            )
            if matched is None:
                light_colors[k] = v

    if not dark_colors:
        omitted.append("dark-mode: no dark-mode CSS token block detected")
        if captured_counts["colors"] == 0:
            for k, v in DEFAULT_DARK_COLORS.items():
                matched, _, _ = _resolve_css_color_for_key(
                    k, props, dark_props, dark_resolve_map, sources, dark_sources, dc
                )
                if matched is None:
                    dark_colors[k] = v

    if not typography:
        omitted.append("typography: no --font-* CSS font-family variables detected")
        for k, v in DEFAULT_TYPOGRAPHY.items():
            cand = f"--font-{k}"
            if cand in props and _is_font_family_css_var(k, dc.resolve_var(props[cand], props)):
                continue
            typography[k] = v

    if not rounded:
        omitted.append("rounded: no --radius-* or --rounded-* CSS variables detected")
        for k, v in DEFAULT_ROUNDED.items():
            if f"--radius-{k}" not in props and f"--rounded-{k}" not in props:
                rounded[k] = v

    if not spacing:
        omitted.append("spacing: no --space-* or --spacing-* CSS variables detected")
        for k, v in DEFAULT_SPACING.items():
            if f"--space-{k}" not in props and f"--spacing-{k}" not in props:
                spacing[k] = v

    omitted.append(
        "interactive-states: hover, focus-visible, active, disabled, and error states not auto-captured from static CSS"
    )

    combined_colors = {**light_colors, **dark_colors}
    return {
        "files": files,
        "colors": combined_colors,
        "light_colors": light_colors,
        "dark_colors": dark_colors,
        "typography": typography,
        "rounded": rounded,
        "spacing": spacing,
        "omitted": omitted,
        "notes": notes,
        "captured_counts": captured_counts,
    }


def _pick_token_ref(table: dict[str, str], preferred: tuple[str, ...], group: str) -> str:
    for key in preferred:
        if key in table:
            return f"{{{group}.{key}}}"
    first_key = next(iter(table), None)
    if first_key is not None:
        return f"{{{group}.{first_key}}}"
    fallback = preferred[0] if preferred else "default"
    return f"`{group}.{fallback}`"


def _optional_spacing_refs(
    spacing: dict[str, str], keys: tuple[str, ...], target: str
) -> str:
    present = [f"{{spacing.{key}}}" for key in keys if key in spacing]
    if present:
        return f"{' / '.join(present)} (4px target: {target})"
    return f"`{target}` (4px target)"


VISUAL_VERSION = visual_modules.VERSION
VISUAL_EXAMPLES = {
    "effects": {
        "id": "focus",
        "purpose": "Identify the active chapter control without relying on colour",
        "target": "chapter navigator",
        "trigger": "focus-visible",
        "stop": "blur, unmount or document hidden",
        "input": "keyboard",
        "fallback": "Keep the native outline and visible chapter title at all times",
    },
    "shaders": {
        "id": "edge",
        "backend": "WebGL 2",
        "parameters": [{"name": "width", "type": "number", "value": 2, "unit": "px"}],
        "textures": [{"source": "generated", "parameters": [
            {"name": "seed", "type": "integer", "value": 7, "unit": "unitless"}
        ]}],
        "output": "Convert linear RGB to sRGB once at the canvas boundary",
        "fallback": "Skip the edge pass on compile failure or context loss and keep the CSS outline",
    },
    "scenes": {
        "id": "tour",
        "space": "Right-handed, one metre per world unit, Y up",
        "camera": "Perspective, 45 degrees, frame the current chapter",
        "chapters": ["overview", "detail"],
        "resources": [{"source": "generated", "parameters": [
            {"name": "segments", "type": "integer", "value": 12, "unit": "count"}
        ]}],
        "budget": [{"name": "frame", "type": "number", "value": 16.7, "unit": "ms"}],
        "fallback": "Read the overview and detail as HTML sections with previous and next links",
    },
}


def render_visual_stub(mod: str, project_name: str, created: tuple[str, ...]) -> str:
    """Link examples only when all three targets belong to this creation plan."""
    refs = []
    if all(name in created for name in VISUAL_MODULES):
        target = {"effects": "shaders", "shaders": "scenes", "scenes": "effects"}[mod]
        refs.append({"module": target, "id": VISUAL_EXAMPLES[target]["id"]})
    item = {**VISUAL_EXAMPLES[mod], "refs": refs}
    payload = {"version": VISUAL_VERSION, "module": mod, "items": [item]}
    return _normalize_md(
        f"# {mod.title()} — {project_name}\n\n"
        f"{COMPANION_MODULE_SUMMARIES[mod]}. Replace the example with project decisions.\n\n"
        "Use `../DESIGN.md` tokens. Where mounted, follow `icons.md` for glyphs, "
        "`motion.md` for timing and reduced motion, and `interaction.md` for input behaviour.\n\n"
        "## Visual contract\n\n"
        f"```json\n{json.dumps(payload, indent=2, ensure_ascii=False)}\n```\n"
    )


def _render_companion_stub(mod: str, project_name: str, created: tuple[str, ...]) -> str:
    if mod == "routes":
        body = (
            f"# Routes & Layout Shells — {project_name}\n\n"
            "Domain scope: route inventory, shell hierarchy, responsive breakpoints, and fallback routes.\n"
            "Token single source of truth: `../DESIGN.md`.\n\n"
            "## Route Inventory\n\n"
            "| Route | Shell Archetype | Primary Purpose | Empty / Error Fallback |\n"
            "| :--- | :--- | :--- | :--- |\n"
            "| `/` | App Shell (1280px max width) | Primary entry view | Empty CTA + inline retry |\n"
            "| `/settings` | Two-column Form Shell (720px form width) | Preferences and configuration | Inline field validation |\n\n"
            "## Responsive Breakpoints\n\n"
            "- `375px` (Mobile): single-column stack, 16px outer gutter, 44px minimum touch target, 0px horizontal overflow.\n"
            "- `768px` (Tablet): adaptive 2-column grid, 24px outer gutter, collapsible navigation rail.\n"
            "- `1280px` (Desktop): persistent sidebar (240px) plus fluid content pane up to 1280px max width.\n"
        )
    elif mod == "components":
        body = (
            f"# Component Contract — {project_name}\n\n"
            "Domain scope: core UI primitives, interactive states, and strict token binding to `../DESIGN.md`.\n\n"
            "## Core Primitives & Token Bindings\n\n"
            "| Primitive | Geometry Anchor | Surface & Border | Interactive Floor |\n"
            "| :--- | :--- | :--- | :--- |\n"
            "| Button (Primary) | 40px desktop / 44px touch height, 16px horizontal padding | `colors.primary` / `colors.on-primary`, `rounded.md` | 4.5:1 text contrast, 2px focus ring |\n"
            "| Input | 40px height, 12px horizontal padding | `colors.canvas` ground, 1px `colors.border` | 3:1 border contrast, inline error below |\n"
            "| Card | 16px–24px internal padding | `colors.surface` ground, 1px `colors.border`, `rounded.lg` | Zero nested heavy shadows |\n"
            "| Dialog | 480px–640px max width, 24px padding | `colors.surface` elevated pane, 1px `colors.border` | Focus trap + Escape dismissal |\n\n"
            "## Required State Matrix\n\n"
            "- Every interactive primitive must implement 6 states: `default`, `hover`, `focus-visible`, `active`, `disabled` (0.5 opacity floor, non-focusable), and `error`.\n"
            "- Never hardcode raw hex literals inside component stylesheets; consume CSS custom properties mapped from `../DESIGN.md`.\n\n"
            "## UI Layer Boundary\n\n"
            "| Layer | Directory / Package | Allowed Responsibility | Disallowed in Feature Views |\n"
            "| :--- | :--- | :--- | :--- |\n"
            "| Behavioral base | Unstyled primitives (`@radix-ui/*`, `@base-ui-components/*`, `gpui-base`, `nsh/base`) | Focus management, keyboard navigation, ARIA/a11y semantics, overlay positioning | Direct imports from feature directories (`src/features/**`, `src/pages/**`, `src/routes/**`) |\n"
            "| Visual wrapper | App-owned `src/ui/` (or `src/components/ui/`) | Visual styling bound to `../DESIGN.md` tokens, narrow semantic `variant` / `size` / state props, and content slots | Exposing raw base-primitive styling internals or arbitrary one-off style bags |\n"
            "| Feature views | Product screens and domain modules | Composing `src/ui/` components with semantic `variant`, `size`, and state props | Bypassing `src/ui/` to import unstyled bases directly or fabricating clickable containers for standard controls |\n\n"
            "- Narrow semantic props: expose only domain-neutral `variant` (`primary`, `secondary`, `ghost`, `danger`), `size` (`sm`, `md`, `lg`), state flags (`disabled`, `loading`, `error`), and slots; do not leak raw style props into feature code.\n"
            "- Banned direct base imports in feature directories: keep every installed unstyled primitive package restricted to `src/ui/` (or `src/components/ui/`) and forbid direct imports from feature routes or screens.\n"
        )
    elif mod == "icons":
        body = (
            f"# Iconography Contract — {project_name}\n\n"
            "Domain scope: vector icon geometry, stroke weight, sizing scale, and accessibility semantics.\n"
            "Token single source of truth: `../DESIGN.md`.\n\n"
            "## Library choice\n\n"
            "Keep the specified or established family. For a new library, prefer Kubai Icons "
            "if meaning, style, size and platform match. Record the locked version and notices. "
            "For an offline gap, missing symbol, incompatible host or request for original work, "
            "explain the constraint and use a matching original SVG or text. "
            "Do not install, replace or mix families without approval.\n\n"
            "## Geometry & Scale\n\n"
            "Adapt these defaults to the chosen family. Compare the same action in menu and toolbar.\n\n"
            "- Grid and stroke: 24px optical viewBox with uniform `1.5px` stroke width, round caps, and round joins.\n"
            "- Approved sizes: `16px` (inline controls and badges), `20px` (navigation and buttons), `24px` (empty states and section headers).\n"
            "- Color inheritance: use `currentColor` so icon contrast tracks `colors.ink`, `colors.muted`, and `colors.on-primary` (at least 3:1 for UI graphics).\n\n"
            "## Accessibility & Hygiene\n\n"
            "- Decorative icons next to visible text must carry `aria-hidden=\"true\"`.\n"
            "- Icon-only buttons must provide an explicit `aria-label` and a minimum `44px x 44px` hit target.\n"
            "- Never use raw Unicode emoji as UI chrome or navigation icons.\n"
        )
    elif mod == "motion":
        body = (
            f"# Motion Contract — {project_name}\n\n"
            "Domain scope: transition timings, easing curves, composited properties, and reduced-motion rules.\n"
            "Token single source of truth: `../DESIGN.md`.\n\n"
            "## Duration & Easing Scale\n\n"
            "| Tier | Duration | Easing | Usage |\n"
            "| :--- | :--- | :--- | :--- |\n"
            "| Micro | `120ms` | `cubic-bezier(0.2, 0, 0, 1)` | Hover tint, press scale, checkbox toggle |\n"
            "| Standard | `200ms` | `cubic-bezier(0.2, 0, 0, 1)` | Popover, dropdown, tab indicator |\n"
            "| Structural | `320ms` | `cubic-bezier(0.2, 0, 0, 1)` | Drawer, modal enter/exit, layout panel |\n\n"
            "## Motion Inventory\n\n"
            "Author this pre-coding ledger before writing animation code so every transition stays bounded by frequency and reduced-motion discipline.\n\n"
            "| Control / View | Trigger State | Geometric / Optical Transition | Duration / Spring Token | Native Engine API | `prefers-reduced-motion` Fallback |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
            "| Button / List row | `hover` / `active` | Background tint and `scale(0.98)` press feedback | `120ms` (`Micro`) | CSS `transition` / native opacity & transform | `0ms` state swap (no scale travel) |\n"
            "| Popover / Dropdown | Open / close | `opacity` `0 -> 1` and `translateY(4px -> 0)` | `200ms` (`Standard`) | CSS `transition` / Web Animations API / native spring | Instant reveal or `<= 100ms` opacity fade |\n"
            "| Dialog / Drawer | Mount / dismiss | Backdrop `opacity` fade and panel slide | `320ms` (`Structural`) | CSS `@keyframes` / native modal sheet transition | Instant mount/dismiss (`0ms` travel) |\n\n"
            "## Performance & Reduced Motion\n\n"
            "- Animate only GPU-composited properties (`transform`, `opacity`); never animate `width`, `height`, `top`, or `left`.\n"
            "- Honor `@media (prefers-reduced-motion: reduce)` by reducing motion durations to `0ms` or instant opacity cross-fades under `100ms`.\n"
        )
    elif mod == "interaction":
        body = (
            f"# Interaction & Accessibility Contract — {project_name}\n\n"
            "Domain scope: keyboard navigation, focus visibility, async feedback thresholds, and error recovery.\n"
            "Token single source of truth: `../DESIGN.md`.\n\n"
            "## Keyboard & Focus Discipline\n\n"
            "- Every focusable control displays a visible `:focus-visible` outline of `2px solid` with `2px` offset at 3:1 minimum contrast.\n"
            "- Tab order follows visual reading order; modals trap focus and restore focus to the trigger on `Escape` or close.\n"
            "- Pointer and touch hit targets remain at least `44px x 44px` (minimum `32px` for dense desktop toolbars with `8px` spacing).\n\n"
            "## Async Feedback & Error Recovery\n\n"
            "- Show immediate pressed feedback under `100ms`; display loading skeletons or spinners only when work exceeds `300ms`.\n"
            "- Keep form errors inline beside the invalid field with concrete recovery copy; never rely on color alone without text or icon.\n"
            "- Preserve user input on recoverable failures and provide a single-click retry control.\n"
        )
    else:
        return render_visual_stub(mod, project_name, created)
    return _normalize_md(body)


def render_init_contract(
    *,
    mode: str,
    name: str,
    root: Path,
    source: str | None = None,
    source_entry: dict | None = None,
    modules: tuple[str, ...] = (),
) -> tuple[str, dict[str, str], list[str]]:
    """Render DESIGN.md and requested companion module stubs entirely in memory."""
    norm_mode = validate_init_mode(mode)
    norm_modules = parse_modules_arg(",".join(modules)) if modules else ()
    clean_name = (
        re.sub(r"[\r\n]+", " ", (name or "").strip())
        or root.resolve().name
        or "Untitled Design System"
    )
    notes: list[str] = []

    source_label: str | None = None
    is_brand_source = False

    if norm_mode == "scratch":
        status = "seed"
        colors = {**DEFAULT_LIGHT_COLORS, **DEFAULT_DARK_COLORS}
        typography = dict(DEFAULT_TYPOGRAPHY)
        rounded = dict(DEFAULT_ROUNDED)
        spacing = dict(DEFAULT_SPACING)
        omitted = [
            "brand-palette: replace seed primary and neutral tokens with product-specific colors",
            "typography-loading: confirm self-hosted or CDN font assets and CJK fallback stack",
            "interactive-states: confirm hover, focus-visible, active, disabled, and error state tokens",
        ]
        provenance_comment = "<!-- design-atlas: init=scratch -->"
    elif norm_mode == "adapt":
        status = "seed"
        colors = {**DEFAULT_LIGHT_COLORS, **DEFAULT_DARK_COLORS}
        typography = dict(DEFAULT_TYPOGRAPHY)
        rounded = dict(DEFAULT_ROUNDED)
        spacing = dict(DEFAULT_SPACING)
        if source_entry is not None:
            source_label = str(source_entry["id"])
            is_brand_source = (
                source_entry.get("kind") == "brand" or source_label.startswith("brand:")
            )
        elif source and source.strip():
            source_label = re.sub(r"[\r\n]+", " ", source.strip())
            is_brand_source = source_label.lower().startswith("brand:")
        else:
            source_label = "unspecified"
        safe_comment_src = source_label.replace("-->", "-- >")
        if is_brand_source:
            provenance_comment = (
                f"<!-- design-atlas: init=adapt; source={safe_comment_src}; "
                "boundary=references/brand-boundary.md -->"
            )
            notes.append(
                f"brand reference {source_label}: follow Keep / Replace / Never Copy rules in references/brand-boundary.md"
            )
        else:
            provenance_comment = f"<!-- design-atlas: init=adapt; source={safe_comment_src} -->"
        omitted = [
            "adaptation-audit: confirm Keep / Replace / Never Copy decisions before promoting status to verified",
            "brand-assets: supply original product wordmark, copy, and domain imagery",
            "interactive-states: confirm hover, focus-visible, active, disabled, and error state tokens",
        ]
    else:  # capture
        status = "draft"
        captured = capture_tokens_from_project(root)
        colors = captured["colors"]
        typography = captured["typography"]
        rounded = captured["rounded"]
        spacing = captured["spacing"]
        omitted = captured["omitted"]
        notes.extend(captured["notes"])
        css_summary = ", ".join(captured["files"]) if captured["files"] else "none found"
        provenance_comment = f"<!-- captured from existing UI: {css_summary} -->"

    # Build YAML frontmatter
    fm_lines: list[str] = [
        "---",
        "version: alpha",
        f"name: {_yaml_quote(clean_name)}",
        f"mode: {norm_mode}",
        f"status: {status}",
    ]
    if norm_mode == "adapt" and source_label is not None:
        fm_lines.append(f"source: {_yaml_quote(source_label)}")
    fm_lines.append("omitted:")
    for item in omitted:
        fm_lines.append(f"  - {_yaml_quote(item)}")
    fm_lines.append("colors:")
    for k, v in colors.items():
        fm_lines.append(f"  {k}: {_yaml_quote(v)}")
    fm_lines.append("typography:")
    for k, v in typography.items():
        fm_lines.append(f"  {k}: {_yaml_quote(v)}")
    fm_lines.append("rounded:")
    for k, v in rounded.items():
        fm_lines.append(f"  {k}: {_yaml_quote(v)}")
    fm_lines.append("spacing:")
    for k, v in spacing.items():
        fm_lines.append(f"  {k}: {_yaml_quote(v)}")
    fm_lines.append("---")

    # Pick concrete token refs that are guaranteed to exist in frontmatter
    ground_ref = _pick_token_ref(colors, ("canvas", "background", "paper", "surface"), "colors")
    surface_ref = _pick_token_ref(colors, ("surface", "canvas", "background", "paper"), "colors")
    ink_ref = _pick_token_ref(colors, ("ink", "text-primary", "body", "muted"), "colors")
    accent_ref = _pick_token_ref(colors, ("primary", "accent", "ink"), "colors")
    on_accent_ref = _pick_token_ref(colors, ("on-primary", "on-accent", "canvas"), "colors")
    type_display_ref = _pick_token_ref(typography, ("display", "heading", "sans", "body"), "typography")
    type_body_ref = _pick_token_ref(typography, ("body", "sans", "ui", "display"), "typography")
    type_mono_ref = _pick_token_ref(typography, ("mono", "code", "body"), "typography")
    radius_ref = _pick_token_ref(rounded, ("md", "sm", "lg"), "rounded")
    space_ref = _pick_token_ref(spacing, ("md", "sm", "4", "lg"), "spacing")

    light_color_keys = [k for k in colors if not (k.endswith("-dark") and len(k) > 5)]
    dark_color_keys = [k for k in colors if k.endswith("-dark") and len(k) > 5]

    body_lines: list[str] = [
        provenance_comment,
        "",
        f"# {clean_name}",
        "",
        "## Overview",
        "",
        (
            f"Visual tone anchor (画面定调): grounded light surface {ground_ref} paired with "
            f"elevated {surface_ref}, high-legibility {ink_ref} ink, and focused {accent_ref} "
            "actions under a 4.5:1 WCAG 2.2 AA contrast floor."
        ),
    ]
    if norm_mode == "adapt" and source_label is not None:
        boundary_hint = (
            " Follow `references/brand-boundary.md` strictly for trademark and brand-asset isolation."
            if is_brand_source
            else ""
        )
        body_lines.append(
            f"Reference seed: adapted from `{source_label}` with explicit Keep / Replace / Never Copy boundaries.{boundary_hint}"
        )
    elif norm_mode == "capture":
        body_lines.append(
            "Baseline note: captured from existing CSS custom properties as a `draft` contract; "
            "audit omitted gaps before promoting `status` to `verified`."
        )

    body_lines.extend(
        [
            "",
            "Unified 5-level conflict priority order (统一 5 级冲突取舍顺序):",
            "",
            "1. 信息准确与操作可达 (Information accuracy & actionable reach): keep primary controls reachable at 44px minimum target size.",
            "2. 无障碍可读性 (Accessibility & WCAG 2.2 AA readability): maintain >= 4.5:1 body text contrast and >= 3:1 UI component contrast.",
            "3. 空间层级与零溢出 (Spatial hierarchy & zero overflow): preserve clear visual grouping with 0px horizontal overflow across 375px–1280px viewports.",
            "4. 品牌视觉特征 (Brand visual character): express identity through {0} accents, {1} typography, and {2} geometry.".format(
                accent_ref, type_display_ref, radius_ref
            ),
            "5. 局部微动效 (Local micro-motion): constrain transitions to 120ms–320ms GPU-composited transforms with reduced-motion fallback.",
        ]
    )

    if norm_mode == "adapt":
        body_lines.extend(
            [
                "",
                "## Adaptation Boundary",
                "",
                "| Pillar | Scope | Action Rules |",
                "| :--- | :--- | :--- |",
                (
                    f"| Keep / 保留 | Visual mechanics and hierarchy | Retain spacing cadence ({space_ref}), "
                    f"surface contrast hierarchy ({ground_ref} vs {surface_ref}), typographic scale, and 4.5:1 AA readability discipline. |"
                ),
                (
                    f"| Replace / 替换 | Brand expression and product semantics | Replace brand hue ({accent_ref}), "
                    f"product copy, navigation taxonomy, domain data models, and {type_display_ref} licensing with project-owned assets. |"
                ),
                (
                    "| Never Copy / 禁止照搬 | Protected identity and literal clones | Never copy logos, trademarks, "
                    "proprietary illustrations, brand taglines, or pixel-exact layouts (`references/brand-boundary.md`). |"
                ),
                "",
                "Scope boundary: faithful website or screenshot reproduction is out of scope for `design-atlas` and must be routed to `image-to-ui-skill`.",
            ]
        )

    body_lines.extend(
        [
            "",
            "## Colors",
            "",
            "- Light tokens: "
            + ", ".join(f"`{k}` ({{colors.{k}}})" for k in light_color_keys)
            + ".",
        ]
    )
    if dark_color_keys:
        body_lines.append(
            "- Dark tokens: "
            + ", ".join(f"`{k}` ({{colors.{k}}})" for k in dark_color_keys)
            + "."
        )
    body_lines.append(
        f"- Contrast floor: body text {ink_ref} on {ground_ref}/{surface_ref} and CTA text "
        f"{on_accent_ref} on {accent_ref} must stay at >= 4.5:1 (WCAG 2.2 AA)."
    )

    body_lines.extend(
        [
            "",
            "## Typography",
            "",
            "- Font tokens: "
            + ", ".join(f"`{k}` ({{typography.{k}}})" for k in typography)
            + ".",
            f"- Scale & measure: 16px base body in {type_body_ref} at 1.5 line-height, "
            f"headings in {type_display_ref} at 1.2 line-height, numeric/code cells in {type_mono_ref}, 60ch–72ch max reading measure.",
        ]
    )

    body_lines.extend(
        [
            "",
            "## Layout",
            "",
            "- Spacing tokens: "
            + ", ".join(f"`{k}` ({{spacing.{k}}})" for k in spacing)
            + ".",
            f"- Grid & containment: align layout rhythm to 4px spacing steps (base {space_ref}), cap reading/app containers at 1280px, enforce 44px minimum touch targets and 0px horizontal overflow.",
            "",
            "### Gestalt Spacing Hierarchy",
            "",
            "| Semantic Role | Spacing Token | Typical Usage |",
            "| :--- | :--- | :--- |",
            f"| `tight` | {_optional_spacing_refs(spacing, ('tight', '2xs'), '4px')} | Icon-to-label gap, inline badges, and tightly coupled pairs |",
            f"| `related` | {_optional_spacing_refs(spacing, ('related', 'xs', 'sm'), '8px–12px')} | Intra-group controls, form label-to-input, and list item rhythm |",
            f"| `inset` | {_optional_spacing_refs(spacing, ('inset', 'md', 'lg'), '16px–24px')} | Card, dialog, and panel container padding |",
            f"| `group` | {_optional_spacing_refs(spacing, ('group', 'lg', 'xl'), '24px–32px')} | Sibling cards, toolbar clusters, and adjacent content groups |",
            f"| `section` | {_optional_spacing_refs(spacing, ('section', '2xl'), '48px+')} | Major page section separation and landmark breaks |",
            "",
            "- Proximity invariant: keep `intra-group < sibling-group < section` strictly monotonic so related items visually bind tighter than separate groups.",
            "- Nested container invariant: enforce `inner-gap <= container-padding < outer-gap` so child spacing never exceeds its parent container padding or outer separation.",
        ]
    )

    body_lines.extend(
        [
            "",
            "## Shapes",
            "",
            "- Radius tokens: "
            + ", ".join(f"`{k}` ({{rounded.{k}}})" for k in rounded)
            + ".",
            f"- Surface edges: use {radius_ref} as default control radius with 1px hairline borders instead of stacked drop shadows.",
        ]
    )

    if norm_modules:
        body_lines.extend(["", "## Companion Modules", ""])
        for mod in norm_modules:
            body_lines.append(_companion_mount(mod))

    body_lines.extend(
        [
            "",
            "## Layered Verification",
            "",
            "1. 文档结构 (Document structure): run `design_catalog.py validate` to verify YAML frontmatter, `{group.token}` references, and `@design/*.md` mounts (0 errors).",
            "2. 素材与 Token 对齐 (Asset & token alignment): run `validate --check-drift` so CSS custom properties match `DESIGN.md` with 0 `token-drift` warnings.",
            "3. 多屏排版与状态 (Multi-viewport layout & states): verify 375px, 768px, and 1280px layouts for 0px horizontal overflow, >= 4.5:1 AA contrast, and light/dark parity.",
            "4. 交互与防 AI 味 (Interaction & anti-slop): verify 2px `:focus-visible` rings, empty/loading/error states, and zero unanchored styling overrides.",
            "",
            "## Do's and Don'ts",
            "",
            "### Do",
            "",
            f"- Anchor all surfaces and text to frontmatter tokens ({ground_ref}, {surface_ref}, {ink_ref}, {accent_ref}) mapped 1:1 to CSS custom properties.",
            f"- Keep spacing on 4px rhythm steps (base {space_ref}) and maintain >= 4.5:1 contrast across light and dark themes.",
            "- Update `DESIGN.md` first (Spec-First) before introducing new semantic color, radius, or spacing tokens in code.",
            "",
            "### Don't",
            "",
            "- Don't scatter undeclared raw hex values outside `DESIGN.md` tokens or drop body text contrast below 4.5:1.",
            "- Don't use unanchored subjective styling labels without concrete px, ratio, or `{group.token}` targets.",
            "- Don't duplicate parallel token sets across components or skip 44px touch-target sizing on interactive controls.",
            "",
            "## Known Gaps",
            "",
            "Spec-First reminder: resolve and remove every item below from `omitted` before promoting `status` from "
            f"`{status}` to `verified`.",
            "",
        ]
    )
    for item in omitted:
        body_lines.append(f"- {item}")

    body_lines.extend(
        [
            "",
            "## Agent Quick-Ref Card",
            "",
            (
                f"- Palette & ground: {ground_ref} canvas, {surface_ref} surface, {ink_ref} ink, "
                f"{accent_ref} / {on_accent_ref} primary action (>= 4.5:1 AA floor)."
            ),
            (
                f"- Type & geometry: {type_display_ref} / {type_body_ref} ({type_mono_ref} code), "
                f"radius {radius_ref}, spacing base {space_ref}, 44px min touch target."
            ),
            (
                "- Guardrails & Spec-First: zero undeclared hex overrides and zero text below 4.5:1 contrast; "
                "update DESIGN.md first before changing CSS tokens or promoting status to verified."
            ),
        ]
    )

    design_md = _normalize_md("\n".join(fm_lines) + "\n" + "\n".join(body_lines))
    module_stubs = {mod: _render_companion_stub(mod, clean_name, norm_modules) for mod in norm_modules}
    return design_md, module_stubs, notes
