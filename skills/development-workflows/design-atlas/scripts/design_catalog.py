#!/usr/bin/env python3
"""List, search, show, and apply design-atlas catalog entries.

Commands:
  effects {list,search,show}  read offline visual techniques (effects -h)
  effects scaffold ID --out DIR  create a standalone starter in a new directory
  systems {list,search,show,compare}  read offline design system references (systems -h)
  list   [--kind brand|style|theme|scene] [--category ID] [--all] [--format text|json]
  search QUERY [--kind brand|style|theme|scene] [--all] [--format text|json]
  show   ID                      ID is kind:slug, or a slug when it is unique
  apply  ID [--root DIR] [--force] [--palette auto|PRESET|hue:N] [--prompt TEXT]
  palette ID [--root DIR] [--prompt TEXT] [--palette auto|PRESET|hue:N]
         [--format text|json|css]
  palette --seed '#0D9488' [--format text|json|css]
  signals [--root DIR] [--prompt TEXT]
  route  --prompt TEXT [--root DIR] [--n 3] [--reroll N] [--kind K ...]
         [--include-brands] [--format text|json]
  validate [--design PATH] [--root DIR] [--check-drift] [--check-color-roles]
         [--check-visual-modules] [--strict] [--format text|json]
  init   --mode MODE [--root DIR] [--name TEXT] [--source ID_OR_DESC]
         [--modules LIST] [--force]
  init   --add-modules LIST [--root DIR]

list and search hide entries that a theme supersedes; --all shows them with a
[superseded → theme:x] mark. show and apply still accept them and print a note
on stderr. search also matches theme keywords and material.

apply writes DIR/DESIGN.md (UTF-8, LF). An existing design.md in any letter
case stops the command with exit 3 unless --force is given; --force first
renames the old file to <name>.bak-YYYYMMDD-HHMMSS.

palette --seed takes a quoted six-digit brand HEX instead of a catalog ID.
It does not scan or edit the project. Omit --palette and --prompt. The default
is text; use --format json for assets/palette-preview.html. Check exit status
before using any output. Failed contrast gates block CSS export (exit 1).

validate checks DESIGN.md without changing it. --check-color-roles tests
pairs by mode, state and surface. A warning (exit 0; --strict: error, exit 1)
can mean missing evidence or zero coverage, not just low contrast. Add
--check-drift to compare declared tokens to CSS, not to verify rendered UI.
--check-visual-modules checks only mounted effects, shaders and scenes.

Four styles have a colourway dial: airy-glass, ink-paper, native-glass and
air-bloom. apply writes both light and dark groups. Auto-pick uses a chromatic
accent first (a nearby preset, or a derived hue on airy-glass/native-glass),
then keywords in --prompt and project text, then the default. --palette names
a preset or hue:N (0-359; exit 2 on curated-only ink-paper and air-bloom)
and skips the automatic choice. apply renders the entry with that colourway,
adds a palette comment under the provenance comment, and prints a palette: line.
palette prints the same choice with the colours and the contrast table of each
group (or --format css custom properties), and never writes. A colourway that
fails a contrast gate in either group is exit 1 in both commands (with --format
css, stdout stays strictly empty and stderr carries the diagnostics), and apply
writes nothing; a failed dark gate is named with a "dark " prefix.
--palette or --prompt on an entry without palette data is exit 2 and writes
nothing. When several accent tokens exist, the first one with enough chroma
and lightness is used (signals "accents"); a near-gray or near-black token is
skipped with a note.

signals reads the project root (package.json, pyproject.toml, Cargo.toml, the
README head, CSS token blocks, Tailwind config, DESIGN.md) and prints JSON. It
never writes. Unreadable sources are listed in "notes". "frameworks" lists the
npm frameworks, then "gpui" (and "gpui-kit") when the root Cargo.toml depends
on GPUI. When the root Cargo.toml does not report "gpui", signals scans the
union of [workspace] members (explicit paths and globs, respecting
workspace.exclude and SKIP_DIRS) and one-level child directories, emitting
deterministic --root hints for GPUI crates without changing "frameworks". When
"gpui" is reported, a note names references/implementation-gpui.md, the file to
implement and verify by; when "gpui-kit" is reported, an additional note directs
single-source component theme mapping without repeating that file path. When
Cargo.toml (or, for a GPUI workspace member, its nearest enclosing workspace
Cargo.toml; never .cargo/config.toml) overrides a GPUI crate via any [patch.*]
table or a local path dependency, a warning note instructs running
`cargo metadata` to inspect the resolved source. When Web motion or accessible-
primitive ecosystem signals (components.json, motion, framer-motion, gsap,
@radix-ui/*, @base-ui/*, @base-ui-components/*) are detected, a read-only note
points to references/motion-libraries.md without changing the 9 top-level keys
or route() scoring. Similarly, when isolated read-only Web font/typography
ecosystem probes detect typography packages (@fontsource/*,
@fontsource-variable/*, @tailwindcss/typography), comment-stripped @font-face
rules in scanned CSS, or bounded comment-stripped Web template markers
(next/font, Google Fonts, Adobe Typekit, Bunny Fonts, Fontshare), a read-only
note points to references/typography-system.md without altering the shared CSS
scanner budget, 9/10 top-level keys, or route() scoring.

route scores every routable entry (non-superseded style, theme, scene; brands
only with --include-brands) against the prompt and, with --root, the project
signals, then picks n entries with distinct clusters. The result is
deterministic: no date or random salt. See references/routing.md.

init scaffolds a new DIR/DESIGN.md (UTF-8, LF) in scratch, adapt, or capture
mode, with optional 1+8 Companion Modules under DIR/design/<mod>.md.
init --add-modules extends an existing DESIGN.md with effects, shaders or
scenes only. Invalid input (including reproduce and 3d) exits 2. Creation
refuses overwrites with exit 3 unless --force backs up conflicting files.

Exit codes: 0 success, 1 search found nothing, nothing is routable, a
colourway failed its contrast gates, or validate found errors, 2 bad input,
3 refused overwrite.
"""

from __future__ import annotations

import argparse
import colorsys
import errno
import hashlib
import json
import math
import os
import re
import secrets
import stat
import sys
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))
if __name__ == "__main__":
    sys.dont_write_bytecode = True

import palette as colourway  # noqa: E402

CATALOG = Path(__file__).resolve().parents[1] / "assets" / "catalog"
KINDS = ("brand", "style", "theme", "scene")


def load_index() -> dict:
    return json.loads((CATALOG / "index.json").read_text(encoding="utf-8"))


def system_catalog_ids() -> set[str]:
    index = load_index()
    entries = index.get("entries") if isinstance(index, dict) else None
    if not isinstance(entries, list) or not entries:
        raise ValueError("expected non-empty entries")
    ids = set()
    for entry in entries:
        key = entry.get("id") if isinstance(entry, dict) else None
        if (not isinstance(key, str) or not re.fullmatch(r"[a-z]+:[a-z0-9][a-z0-9.-]*", key)
                or key.split(":", 1)[0] not in KINDS or key in ids):
            raise ValueError("invalid or duplicate entry ID")
        ids.add(key)
    return ids


def enrich(index: dict) -> list[dict]:
    categories = {c["id"]: c for c in index["categories"]}
    items = []
    for entry in index["entries"]:
        category = categories[entry["category"]]
        items.append(
            {**entry, "category_en": category["en"], "category_zh": category["zh"]}
        )
    return items


def visible(items: list[dict], show_all: bool) -> list[dict]:
    if show_all:
        return items
    return [item for item in items if not item.get("superseded_by")]


def search_text(item: dict) -> list[str]:
    fields = [
        str(item[key])
        for key in ("id", "name", "description", "category_en", "category_zh")
    ]
    theme = item.get("theme") or {}
    fields.extend(theme.get("keywords", []))
    if theme.get("material"):
        fields.append(theme["material"])
    return fields


def print_grouped(index: dict, items: list[dict]) -> None:
    counts = ", ".join(
        f"{sum(item['kind'] == kind for item in items)} {kind}" for kind in KINDS
    )
    print(f"# design-atlas catalog: {len(items)} entries ({counts})")
    for category in sorted(index["categories"], key=lambda c: c["order"]):
        group = [item for item in items if item["category"] == category["id"]]
        if not group:
            continue
        print(
            f"\n## {category['zh']} / {category['en']} ({len(group)}) [{category['id']}]\n"
        )
        for item in group:
            mark = (
                f" [superseded → {item['superseded_by']}]"
                if item.get("superseded_by")
                else ""
            )
            print(f"- {item['id']} — {item['name']} — {item['description']}{mark}")


def emit(index: dict, items: list[dict], fmt: str) -> None:
    if fmt == "json":
        print(json.dumps(items, ensure_ascii=False, indent=2))
    else:
        print_grouped(index, items)


def resolve(entries: list[dict], wanted: str) -> dict:
    by_id = {entry["id"]: entry for entry in entries}
    if wanted in by_id:
        return by_id[wanted]
    matches = [entry for entry in entries if entry["slug"] == wanted]
    if len(matches) == 1:
        return matches[0]
    if matches:
        names = ", ".join(entry["id"] for entry in matches)
        raise LookupError(f"'{wanted}' is ambiguous: {names}")
    raise LookupError(f"unknown entry '{wanted}'; run the list or search command")


def provenance(index: dict, entry: dict) -> str:
    if entry["source"] == "first-party":
        return f"<!-- design-atlas: entry={entry['id']}; source=first-party; license=MIT -->"
    source = index["sources"][entry["source"]]
    return (
        f"<!-- design-atlas: entry={entry['id']}; source={source['repo']}@{source['commit'][:7]}; "
        f"license={source['license']} -->"
    )


def with_provenance(text: str, comment: str) -> str:
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            cut = end + len("\n---\n")
            return f"{text[:cut]}{comment}\n{text[cut:]}"
    return f"{comment}\n{text}"


def note_superseded(entry: dict) -> None:
    if entry.get("superseded_by"):
        print(
            f"note: {entry['id']} is superseded by {entry['superseded_by']}; "
            "continuing with the requested entry.",
            file=sys.stderr,
        )


def pick_colourway(spec: dict, root: Path, prompt: str, override: str | None) -> dict:
    """Choose a colourway for the project at root. Reads the project; never writes."""
    signals = collect_signals(root)
    return colourway.choose(
        spec,
        signal=signals.get("palette"),
        prompt=prompt,
        project=project_text(signals),
        override=override,
    )


def apply(
    index: dict,
    entry: dict,
    root: Path,
    force: bool,
    spec: dict | None = None,
    override: str | None = None,
    prompt: str = "",
) -> int:
    if not root.is_dir():
        print(f"error: --root is not a directory: {root}", file=sys.stderr)
        return 2
    existing = [
        path
        for path in root.iterdir()
        if path.is_file() and path.name.lower() == "design.md"
    ]
    if existing and not force:
        print(
            f"error: {existing[0]} already exists. Implement from it, or rerun with --force "
            "to back it up and replace it.",
            file=sys.stderr,
        )
        return 3
    text = (CATALOG / entry["path"]).read_text(encoding="utf-8")
    comment = provenance(index, entry)
    choice = None
    if spec is not None:
        # Render before any rename, so a failure leaves the project untouched.
        try:
            choice = pick_colourway(spec, root, prompt, override)
            failed = colourway.failed_gates(
                choice["colors"],
                choice["dark"],
                spec.get("fixed"),
                model=colourway.model_of(spec),
                oled=choice.get("oled"),
                opaque=choice.get("opaque"),
            )
            if failed:
                raise ValueError(
                    f"{choice['palette']} fails contrast gates {', '.join(failed)}; nothing written"
                )
            text = colourway.render(text, choice, spec)
        except ValueError as error:
            print(f"error: {entry['id']} colourway: {error}", file=sys.stderr)
            return 1
        comment = f"{comment}\n{colourway.comment(choice)}"
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for path in existing:
        backup = path.with_name(f"{path.name}.bak-{stamp}")
        path.rename(backup)
        print(f"backup: {backup}")
    target = root / "DESIGN.md"
    target.write_text(with_provenance(text, comment), encoding="utf-8", newline="\n")
    print(f"wrote: {target} ({entry['id']})")
    if choice is not None:
        print(f"palette: {choice['palette']} ({choice['reason']})")
        for note in choice["notes"]:
            print(f"note: {note}")
    return 0


def colourway_spec(entry: dict, args: argparse.Namespace) -> tuple[dict | None, int]:
    """Palette data for the entry and an exit code (0 ok, 2 bad input)."""
    try:
        specs = colourway.load_palettes()
    except (OSError, ValueError) as error:
        print(f"error: cannot read overlays/palettes.json: {error}", file=sys.stderr)
        return None, 2
    spec = specs.get(entry["id"])
    if spec is None:
        used = [
            flag
            for flag, value in (("--palette", args.palette), ("--prompt", args.prompt))
            if value is not None
        ]
        if args.command == "palette" or used:
            what = " and ".join(used) or "the palette command"
            print(
                f"error: {entry['id']} has no colourway dial; {what} only works with: "
                f"{', '.join(sorted(specs))}",
                file=sys.stderr,
            )
            return None, 2
        return None, 0
    try:
        colourway.parse_override(args.palette, spec)
    except ValueError as error:
        print(f"error: {error}", file=sys.stderr)
        return None, 2
    return spec, 0


def show_colourway(entry: dict, spec: dict, args: argparse.Namespace) -> int:
    if not args.root.is_dir():
        print(f"error: --root is not a directory: {args.root}", file=sys.stderr)
        return 2
    try:
        choice = pick_colourway(spec, args.root, args.prompt or "", args.palette)
    except ValueError as error:
        print(f"error: {entry['id']} colourway: {error}", file=sys.stderr)
        return 1
    model = colourway.model_of(spec)
    fixed = spec.get("fixed")
    failed_rows = colourway.failed_gate_rows(
        choice["colors"],
        choice["dark"],
        fixed,
        model=model,
        oled=choice.get("oled"),
        opaque=choice.get("opaque"),
    )
    failed = [name for name, _ in failed_rows]
    if args.format == "css":
        if failed_rows:
            print(
                colourway.format_failed_gate_diagnostics(entry["id"], choice["palette"], failed_rows),
                file=sys.stderr,
            )
            return 1
        print(colourway.format_css(entry["id"], choice, spec))
        return 0
    if args.format == "json":
        payload = colourway.as_json(entry["id"], choice, spec)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(colourway.format_text(entry["id"], choice, spec))
    if failed:
        print(f"error: contrast gates failed: {', '.join(failed)}", file=sys.stderr)
        return 1
    return 0


# ---------------------------------------------------------------------------
# Routing: overlay merge, project signals, scoring, and deterministic picks.
# The deal algorithm follows hallmark theme.mjs (keywords weighted by df,
# genre +2/-1, pickFrom diversity), with Chinese keywords, project signals,
# cluster diversity, and a sha256 tie-break instead of a dated random seed.
# ---------------------------------------------------------------------------

GENRES = ("editorial", "modern-minimal", "atmospheric", "playful")
ROUTABLE_KINDS = ("style", "theme", "scene")
# Only a standalone style choice can enter the automatic pool. The skill handles
# style choices embedded in a broader brief through the named show/apply workflow.
SCANDINAVIAN_REQUEST = re.compile(
    r"""(?:
        (?:(?:please\s+)?(?:use|apply|choose|switch\s+to|give\s+the\s+(?:site|page|app))\s+(?:a\s+|the\s+)?)?
        (?:style:scandinavian|(?:nordic|scandinavian)(?:[ -](?:style|look|aesthetic|design|modern|functionalism))?)
      | (?:请)?(?:用|使用|采用|选用|换成)?(?:北欧|斯堪的纳维亚)(?:风格?|设计|美学|现代主义|功能主义)?
    )[.!。！]?""",
    re.IGNORECASE | re.VERBOSE,
)
ASK = {
    "build", "make", "create", "design", "need", "want", "please", "page", "site",
    "website", "landing", "called", "for", "and", "the", "with", "that", "this",
    "our", "your", "app", "ui", "a", "an", "of", "to", "in", "my", "we", "is",
}
GENRE_WORDS_EN = {
    "modern-minimal": [
        "saas", "enterprise", "api", "platform", "developer", "devtool", "infra",
        "infrastructure", "b2b", "dashboard", "billing", "sdk", "admin", "analytics",
        "fintech", "crm", "docs", "documentation", "database", "finance", "kpi",
        "compliance", "logistics", "clinic", "medication", "law", "legal", "cli",
        "devops", "shell", "observability", "monitoring",
    ],
    "atmospheric": [
        "ai", "generative", "music", "video", "image", "voice", "moody", "cinematic",
        "nocturnal", "night", "immersive", "3d", "film", "sleep", "ambient",
        "render", "llm", "model", "dark",
    ],
    "playful": [
        "playful", "fun", "friendly", "soft", "kids", "kid", "children", "child",
        "game", "games", "gaming", "community", "toy", "cute", "camp", "arcade",
        "zine", "gig", "gigs", "sticker",
    ],
    "editorial": [
        "magazine", "portfolio", "manifesto", "specimen", "agency", "podcast",
        "journal", "blog", "essay", "newspaper", "publication", "studio", "editorial",
        "brewery", "gallery", "photographer", "book", "news",
    ],
}
GENRE_WORDS_ZH = {
    "modern-minimal": [
        "企业", "平台", "开发者", "后台", "管理系统", "看板", "仪表盘", "金融", "对账",
        "财务", "接口", "运维", "文档", "数据库", "监控", "工具", "律所", "律师", "用药",
        "诊所", "交通", "物流", "经营分析", "报表",
    ],
    "atmospheric": [
        "生成式", "音乐", "视频", "语音", "沉浸", "影像", "夜间", "深夜", "电影", "助眠",
        "冥想", "氛围", "人工智能", "大模型", "暗黑",
    ],
    "playful": [
        "可爱", "儿童", "孩子", "少儿", "游戏", "社区", "趣味", "好玩", "活泼", "亲子",
        "夏令营", "童趣", "像素",
    ],
    "editorial": [
        "杂志", "作品集", "博客", "新闻", "报纸", "出版", "品牌故事", "工作室", "宣言",
        "播客", "酒厂", "精酿", "画廊", "摄影", "书店",
    ],
}
DEP_HINTS = {
    "dashboard": (
        ("recharts", "chart.js", "react-chartjs-2", "echarts", "echarts-for-react", "d3",
         "apexcharts", "highcharts", "victory", "@tremor/react", "plotly.js", "@nivo/",
         "@visx/", "@antv/", "chartist", "@mui/x-charts", "vue-echarts"),
        ("dashboard", "analytics", "charts", "kpi", "metrics", "reporting"),
    ),
    "docs": (
        ("@docusaurus/", "docusaurus", "vitepress", "nextra", "@astrojs/starlight",
         "vuepress", "mintlify", "fumadocs-core", "@mdx-js/"),
        ("docs", "documentation"),
    ),
    "buy": (
        ("@shopify/", "stripe", "@stripe/", "@medusajs/", "snipcart", "@commercelayer/",
         "@bigcommerce/", "@paypal/"),
        ("shop", "store", "ecommerce", "checkout", "payments", "retail"),
    ),
}
FRAMEWORKS = (
    "next", "vite", "astro", "nuxt", "@sveltejs/kit", "svelte", "@remix-run/react",
    "gatsby", "react", "vue", "solid-js", "angular", "@angular/core",
)
# Named in a signals note when the root is a GPUI project. Relative to the skill directory.
GPUI_SPEC = "references/implementation-gpui.md"
# Named in a signals note when the root is a Tauri project. Relative to the skill directory.
TAURI_SPEC = "references/implementation-tauri.md"
# Named in a signals note when the root is a native macOS Swift/AppKit project. Relative to the skill directory.
MACOS_SPEC = "references/implementation-macos.md"
# Named in a signals note when the root is a Native Shell (nsh) project. Relative to the skill directory.
NSH_SPEC = "references/implementation-nsh.md"
# Named in a signals note when Web motion or accessible-primitive ecosystem signals are detected.
MOTION_LIBRARIES_SPEC = "references/motion-libraries.md"
WEB_MOTION_EXACT_PACKAGES = ("motion", "framer-motion", "gsap")
WEB_MOTION_PREFIX_PACKAGES = ("@radix-ui/", "@base-ui/", "@base-ui-components/")
# Named in a signals note when Web font loading or typography ecosystem signals are detected.
TYPOGRAPHY_SYSTEM_SPEC = "references/typography-system.md"
WEB_TYPOGRAPHY_EXACT_PACKAGES = ("@tailwindcss/typography",)
WEB_TYPOGRAPHY_PREFIX_PACKAGES = ("@fontsource/", "@fontsource-variable/")
# Isolated bounded template & font-module scan for external Web font links / next/font (never shares _walk_css budget).
MAX_FONT_TEMPLATE_FILES = 24
MAX_FONT_MODULE_FILES = 8
MAX_FONT_TEMPLATE_BYTES = 128 * 1024
FONT_TEMPLATE_EXTENSIONS = (".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro")
FONT_MODULE_NAMES = frozenset({
    "font.ts", "fonts.ts", "font.js", "fonts.js",
    "font.mjs", "fonts.mjs", "typography.ts", "typography.js",
})
FONT_CSS_AT_RULE_RE = re.compile(r"@font-face\b", re.IGNORECASE)
WEB_FONT_IMPORT_RE = re.compile(
    r"""(?:from\s+|import\s*\(\s*|require\s*\(\s*)["']next/font(?:/[^"']*)?["']"""
)
EXTERNAL_WEB_FONT_PATTERNS = (
    ("Google Fonts", re.compile(r"fonts\.googleapis\.com|fonts\.gstatic\.com", re.IGNORECASE)),
    ("Adobe Fonts / Typekit", re.compile(r"use\.typekit\.net", re.IGNORECASE)),
    ("Bunny Fonts", re.compile(r"fonts\.bunny\.net", re.IGNORECASE)),
    ("Fontshare", re.compile(r"api\.fontshare\.com", re.IGNORECASE)),
)
# Strictly separate from CARGO_FRAMEWORKS / _is_gpui_package so Tauri [patch.*] or path =
# declarations never trigger vendored GPUI warnings.
TAURI_CARGO_PACKAGES = frozenset({"tauri"})
# Strictly separate from CARGO_FRAMEWORKS / GPUI_PATCH_PACKAGES / TAURI_CARGO_PACKAGES so NSH
# local path = or [patch.*] overrides never trigger vendored GPUI warnings.
NSH_CARGO_PACKAGES = frozenset({"nsh", "nsh-core", "nsh-base", "nsh-longbridge"})
MACOS_PACKAGE_PLATFORM = re.compile(r"\.macOS\s*\(")
MACOS_XCODE_SDKROOT = re.compile(r"\bSDKROOT\s*=\s*macosx\b")
# Cargo package name (as published on crates.io) -> the frameworks it implies.
# gpui-kit 1.0.0+ defaults to official gpui 0.3.0; gpui-pre is kept for legacy
# snapshot compatibility, gpui-fast is its optional renderer, and gpui-ce is
# the community fork.
CARGO_FRAMEWORKS = {
    "gpui": ("gpui",),
    "gpui-pre": ("gpui",),
    "gpui-fast": ("gpui",),
    "gpui-ce": ("gpui",),
    "gpui-component": ("gpui", "gpui-kit"),
    "gpui-kit": ("gpui", "gpui-kit"),
}
# Split GPUI 0.3.0+ platform/renderer and companion crates checked only for
# vendored/patched overrides ([patch.*] and local path =); never reported as
# top-level frameworks on their own.
GPUI_PATCH_PACKAGES = frozenset({
    "gpui_platform",
    "gpui_platform_windows",
    "gpui_platform_macos",
    "gpui_platform_linux",
    "gpui_platform_apple",
    "gpui_platform_web",
    "gpui_renderer_d3d11",
    "gpui_renderer_metal",
    "gpui_renderer_wgpu",
    "gpui-fast-platform",
    "gpui-fast-web",
    "gpui-pre-macros",
})
SKIP_DIRS = {
    "node_modules", ".git", "dist", "build", ".next", "out", "target", "worktrees",
    ".claude", "__pycache__", "vendor", "coverage", ".venv", "venv", ".nuxt",
    ".svelte-kit", ".astro", "ref",
}
README_BYTES = 4096
MAX_ACCENTS = 8
MAX_CSS_FILES = 40
MAX_CSS_BYTES = 512 * 1024
PROJECT_WEIGHT = 0.5
HAN = re.compile(r"[一-鿿]")


def load_overlay(path: Path | None = None) -> dict:
    path = path or CATALOG / "overlays" / "routing.json"
    return json.loads(path.read_text(encoding="utf-8"))


def stem(word: str) -> str:
    """Port of hallmark's stem: drop -ing/-ed, then a trailing s (keep ss)."""
    x = re.sub(r"(?:ing|ed)$", "", word)
    if len(x) < 3:
        x = word
    return x if x.endswith("ss") else re.sub(r"s$", "", x)


def tokens(text: str) -> list[str]:
    """Lowercase ASCII word tokens without stopwords, in order of appearance."""
    words = re.split(r"[^a-z0-9]+", (text or "").lower())
    return [w for w in words if len(w) >= 2 and w not in ASK]


def stems(text: str) -> set[str]:
    return {stem(w) for w in tokens(text)}


def keyword_stems(keyword: str) -> list[str]:
    parts = [w for w in re.split(r"[^a-z0-9]+", keyword.lower()) if w]
    return [stem(w) for w in parts]


def routable(
    items: list[dict],
    overlay: dict,
    kinds: tuple[str, ...] | None = None,
    include_brands: bool = False,
) -> list[dict]:
    """Merge index entries with the overlay into route records."""
    wanted = set(kinds or ROUTABLE_KINDS)
    if include_brands:
        wanted.add("brand")
    extra = overlay.get("entries", {})
    records = []
    for item in items:
        if item["kind"] not in wanted or item.get("superseded_by"):
            continue
        over = extra.get(item["id"], {})
        record = {
            "id": item["id"],
            "kind": item["kind"],
            "name": item["name"],
            "genre": over.get("genre"),
            "paper": over.get("paper", "unknown"),
            "display": over.get("display", "unknown"),
            "accent": over.get("accent", "unknown"),
            "cluster": over.get("cluster") or item.get("cluster") or item["id"],
            "keywords_en": list(over.get("keywords_en", [])),
            "keywords_zh": list(over.get("keywords_zh", [])),
        }
        theme = item.get("theme")
        if theme:
            record.update(
                genre=theme["genre"],
                paper=theme["paper"]["band"],
                display=theme["display"]["class"],
                accent=theme["accent"]["band"],
                keywords_en=list(theme.get("keywords", [])),
            )
        if item["kind"] == "brand":
            record["keywords_en"] = sorted({item["slug"].lower(), item["name"].lower()})
        records.append(record)
    return records


def validate_overlay(index: dict, overlay: dict, dedup: dict) -> list[str]:
    """Return problems: coverage, field values, keyword counts, cluster agreement."""
    errors: list[str] = []
    entries = overlay.get("entries", {})
    expected = {
        e["id"]: e
        for e in index["entries"]
        if e["kind"] in ROUTABLE_KINDS and not e.get("superseded_by")
    }
    for missing in sorted(set(expected) - set(entries)):
        errors.append(f"{missing}: no overlay entry")
    for extra in sorted(set(entries) - set(expected)):
        errors.append(f"{extra}: overlay entry is not routable")
    dedup_cluster: dict[str, str] = {}
    for slug, verdict in dedup.get("verdicts", {}).items():
        if verdict.get("verdict") == "cluster":
            dedup_cluster[f"theme:{slug}"] = verdict["cluster"]
            for member in verdict.get("with", []):
                dedup_cluster[member] = verdict["cluster"]
    for entry_id, over in entries.items():
        entry = expected.get(entry_id)
        if entry is None:
            continue
        is_theme = entry["kind"] == "theme"
        allowed = {"cluster", "keywords_zh"} if is_theme else {
            "genre", "paper", "display", "accent", "cluster", "keywords_en", "keywords_zh"
        }
        if set(over) != allowed:
            errors.append(f"{entry_id}: fields {sorted(over)} != {sorted(allowed)}")
        cluster = over.get("cluster")
        if not isinstance(cluster, str) or not re.fullmatch(r"[a-z0-9-]+", cluster or ""):
            errors.append(f"{entry_id}: cluster must be a kebab-case string")
        if entry_id in dedup_cluster and cluster != dedup_cluster[entry_id]:
            errors.append(f"{entry_id}: cluster {cluster} != dedup {dedup_cluster[entry_id]}")
        if entry.get("cluster") and cluster != entry["cluster"]:
            errors.append(f"{entry_id}: cluster {cluster} != index {entry['cluster']}")
        zh = over.get("keywords_zh", [])
        if not 6 <= len(zh) <= 20:
            errors.append(f"{entry_id}: {len(zh)} keywords_zh, want 6-20")
        if len(set(zh)) != len(zh):
            errors.append(f"{entry_id}: duplicate keywords_zh")
        for word in zh:
            if len(HAN.findall(word)) < 2:
                errors.append(f"{entry_id}: keywords_zh {word!r} needs 2+ Han characters")
        if is_theme:
            continue
        en = over.get("keywords_en", [])
        if not 10 <= len(en) <= 25:
            errors.append(f"{entry_id}: {len(en)} keywords_en, want 10-25")
        for word in en:
            if word != word.lower() or not keyword_stems(word):
                errors.append(f"{entry_id}: keywords_en {word!r} must be lowercase words")
            elif all(w in ASK for w in re.split(r"[^a-z0-9]+", word) if w):
                errors.append(f"{entry_id}: keywords_en {word!r} is only stopwords")
        if over.get("genre") not in GENRES:
            errors.append(f"{entry_id}: genre {over.get('genre')!r}")
        if over.get("paper") not in ("light", "mid", "dark", "unknown"):
            errors.append(f"{entry_id}: paper {over.get('paper')!r}")
        if not isinstance(over.get("display"), str) or not over.get("display"):
            errors.append(f"{entry_id}: display missing")
        accent = over.get("accent")
        if not isinstance(accent, str) or not re.fullmatch(
            r"warm|cool|neutral|unknown|chromatic-[a-z-]+", accent
        ):
            errors.append(f"{entry_id}: accent {accent!r}")
    return errors


# --- project signals --------------------------------------------------------


def _srgb_to_oklch(r: float, g: float, b: float) -> tuple[float, float]:
    def lin(c: float) -> float:
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4

    r, g, b = lin(r), lin(g), lin(b)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (max(v, 0.0) ** (1 / 3) for v in (l, m, s))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    A = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    B = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    hue = (math.degrees(math.atan2(B, A)) + 360) % 360
    return L, hue


def _hsl_to_rgb(h: float, s: float, l: float) -> tuple[float, float, float]:
    return colorsys.hls_to_rgb((h % 360) / 360, l, s)


def _num(text: str, scale: float = 1.0) -> float:
    text = text.strip()
    if text.endswith("%"):
        return float(text[:-1]) / 100 * scale
    return float(text)


def parse_color(value: str) -> tuple[float, float] | None:
    """Return (OKLCH lightness 0-1, hue degrees) for hex, rgb, hsl, oklch, or bare HSL."""
    v = value.strip().lower()
    try:
        m = re.fullmatch(r"#([0-9a-f]{3,8})", v)
        if m:
            h = m.group(1)
            if len(h) in (3, 4):
                h = "".join(c * 2 for c in h[:3])
            rgb = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
            return _srgb_to_oklch(*rgb)
        m = re.fullmatch(r"rgba?\((.*)\)", v)
        if m:
            parts = re.split(r"[\s,/]+", m.group(1).strip())[:3]
            rgb = [_num(p, 255) / 255 if not p.endswith("%") else _num(p) for p in parts]
            return _srgb_to_oklch(*rgb)
        m = re.fullmatch(r"oklch\((.*)\)", v)
        if m:
            parts = re.split(r"[\s,/]+", m.group(1).strip())
            L = _num(parts[0])
            L = L / 100 if L > 1 else L
            hue = float(re.sub(r"deg$", "", parts[2])) if len(parts) > 2 else 0.0
            return L, hue % 360
        m = re.fullmatch(r"(?:hsla?\()?\s*([\d.]+)(?:deg)?[\s,]+([\d.]+)%[\s,]+([\d.]+)%.*?\)?", v)
        if m:
            rgb = _hsl_to_rgb(float(m.group(1)), float(m.group(2)) / 100, float(m.group(3)) / 100)
            return _srgb_to_oklch(*rgb)
    except (ValueError, IndexError):
        return None
    return None


def color_detail(value: str) -> dict | None:
    """OKLCH chroma and a hex form of a colour parse_color accepts, or None."""
    v = value.strip().lower()
    try:
        m = re.fullmatch(r"oklch\((.*)\)", v)
        if m:
            parts = re.split(r"[\s,/]+", m.group(1).strip())
            L = _num(parts[0])
            L = L / 100 if L > 1 else L
            C = _num(parts[1], 0.4)
            hue = float(re.sub(r"deg$", "", parts[2])) % 360
            return {"C": round(C, 3), "hex": colourway.oklch_to_hex(L, C, hue)}
        m = re.fullmatch(r"#([0-9a-f]{3,8})", v)
        if m:
            h = m.group(1)
            if len(h) in (3, 4):
                h = "".join(c * 2 for c in h[:3])
            rgb = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
        else:
            m = re.fullmatch(r"rgba?\((.*)\)", v)
            if m:
                parts = re.split(r"[\s,/]+", m.group(1).strip())[:3]
                rgb = [_num(p, 255) / 255 if not p.endswith("%") else _num(p) for p in parts]
            else:
                m = re.fullmatch(
                    r"(?:hsla?\()?\s*([\d.]+)(?:deg)?[\s,]+([\d.]+)%[\s,]+([\d.]+)%.*?\)?", v
                )
                if not m:
                    return None
                rgb = list(
                    _hsl_to_rgb(float(m.group(1)), float(m.group(2)) / 100, float(m.group(3)) / 100)
                )
        r, g, b = (min(1.0, max(0.0, c)) for c in rgb)
        return {
            "C": round(colourway.srgb_to_oklch(r, g, b)[1], 3),
            "hex": colourway.rgb_to_hex(tuple(math.floor(c * 255 + 0.5) for c in (r, g, b))),
        }
    except (ValueError, IndexError):
        return None


def paper_band(lightness: float) -> str:
    if lightness < 0.30:
        return "dark"
    if lightness < 0.89:
        return "mid"
    return "light"


def strip_css_comments(css: str) -> str:
    """Remove CSS /* ... */ comments while preserving single- and double-quoted strings."""
    out: list[str] = []
    i = 0
    n = len(css)
    quote: str | None = None
    while i < n:
        ch = css[i]
        if quote is not None:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                i += 1
                out.append(css[i])
            elif ch == quote:
                quote = None
            i += 1
            continue
        if ch in ('"', "'"):
            quote = ch
            out.append(ch)
            i += 1
            continue
        if ch == "/" and i + 1 < n and css[i + 1] == "*":
            end = css.find("*/", i + 2)
            if end == -1:
                break
            i = end + 2
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def _iter_css_blocks(css: str) -> list[tuple[str, str]]:
    """Split CSS into top-level (header, body) brace blocks, skipping quoted strings."""
    blocks: list[tuple[str, str]] = []
    n = len(css)
    i = 0
    header_start = 0
    quote: str | None = None
    while i < n:
        ch = css[i]
        if quote is not None:
            if ch == "\\" and i + 1 < n:
                i += 2
                continue
            if ch == quote:
                quote = None
            i += 1
            continue
        if ch in ('"', "'"):
            quote = ch
            i += 1
            continue
        if ch == ";":
            header_start = i + 1
            i += 1
            continue
        if ch == "{":
            header = css[header_start:i].strip()
            depth = 1
            body_start = i + 1
            i += 1
            while i < n and depth > 0:
                c = css[i]
                if quote is not None:
                    if c == "\\" and i + 1 < n:
                        i += 2
                        continue
                    if c == quote:
                        quote = None
                    i += 1
                    continue
                if c in ('"', "'"):
                    quote = c
                elif c == "{":
                    depth += 1
                elif c == "}":
                    depth -= 1
                i += 1
            body_end = i - 1 if depth == 0 else n
            blocks.append((header, css[body_start:body_end]))
            header_start = i
            continue
        i += 1
    return blocks


DARK_SELECTOR_RE = re.compile(
    r"""(?<![\w-])\.dark(?![\w-])|\[\s*data-theme\s*=\s*(?:"dark"|'dark')\s*\]""",
    re.IGNORECASE,
)
LIGHT_SELECTOR_RE = re.compile(
    r"""(?<![\w-])\.light(?![\w-])|\[\s*data-theme\s*=\s*(?:"light"|'light')\s*\]""",
    re.IGNORECASE,
)
DARK_MEDIA_RE = re.compile(
    r"@media\b[^{]*prefers-color-scheme\s*:\s*dark\b",
    re.IGNORECASE,
)
CSS_PROP_RE = re.compile(r"(--[\w-]+)\s*:\s*([^;{}]+)(?:;|$)")


def _extract_css_props(body: str, target: dict[str, str]) -> None:
    for name, value in CSS_PROP_RE.findall(body):
        cleaned = value.strip()
        if cleaned:
            target.setdefault(name.lower(), cleaned)


def dark_token_blocks(css: str) -> dict[str, str]:
    """Custom properties declared in dark-mode CSS blocks after stripping comments.

    Covers `.dark`, `[data-theme="dark"]`, `[data-theme='dark']`, and
    `@media (prefers-color-scheme: dark)` blocks (including nested blocks).
    """
    cleaned = strip_css_comments(css)
    found: dict[str, str] = {}

    def walk_blocks(chunk: str, in_dark_media: bool = False) -> None:
        for header, body in _iter_css_blocks(chunk):
            if DARK_MEDIA_RE.search(header):
                walk_blocks(body, in_dark_media=True)
                continue
            if header.lstrip().startswith(("@layer", "@supports")):
                walk_blocks(body, in_dark_media=in_dark_media)
                continue
            if in_dark_media:
                if LIGHT_SELECTOR_RE.search(header):
                    continue
                if "{" in body:
                    walk_blocks(body, in_dark_media=True)
                else:
                    _extract_css_props(body, found)
                continue
            if DARK_SELECTOR_RE.search(header):
                _extract_css_props(body, found)

    walk_blocks(cleaned)
    return found


TOKEN_BLOCK_SELECTOR_RE = re.compile(
    r"""(?<![\w-])(?::root|@theme)(?![\w-])|\[\s*data-theme(?:\s*=\s*(?:"light"|'light'|light))?\s*\]""",
    re.IGNORECASE,
)


def token_blocks(css: str) -> dict[str, str]:
    """Custom properties declared in light/default :root, @theme, and [data-theme] blocks.

    Strips CSS comments before matching, skips `@media (prefers-color-scheme: dark)`
    blocks via balanced brace scanning, and ignores `.dark` / `[data-theme="dark"]`
    selectors so dark-mode overrides never leak into light tokens.
    """
    cleaned = strip_css_comments(css)
    found: dict[str, str] = {}

    def walk_blocks(chunk: str) -> None:
        for header, body in _iter_css_blocks(chunk):
            if DARK_MEDIA_RE.search(header):
                continue
            lead = header.lstrip().lower()
            if lead.startswith(("@layer", "@supports")):
                walk_blocks(body)
                continue
            if lead.startswith("@media"):
                if re.search(r"prefers-color-scheme\s*:\s*light\b", header, re.IGNORECASE):
                    walk_blocks(body)
                continue
            if DARK_SELECTOR_RE.search(header):
                continue
            if TOKEN_BLOCK_SELECTOR_RE.search(header):
                _extract_css_props(body, found)

    walk_blocks(cleaned)
    return found


def scan_css_tokens(root: Path) -> dict:
    """Shared read-only CSS token scanner for signals and DESIGN.md drift checks."""
    props: dict[str, str] = {}
    sources: dict[str, str] = {}
    dark_props: dict[str, str] = {}
    dark_sources: dict[str, str] = {}
    files: list[str] = []
    notes: list[str] = []
    tailwind = False
    for path in _walk_css(root):
        rel = path.relative_to(root).as_posix()
        try:
            if path.stat().st_size > MAX_CSS_BYTES:
                notes.append(f"{rel} skipped: larger than 512 KB")
                continue
            css = path.read_text(encoding="utf-8", errors="replace")
        except OSError as error:
            notes.append(f"{path.name} skipped: {error}")
            continue
        files.append(rel)
        if '@import "tailwindcss"' in css or "@tailwind" in css:
            tailwind = True
        for name, value in token_blocks(css).items():
            if name not in props:
                props[name] = value
                sources[name] = rel
        for name, value in dark_token_blocks(css).items():
            if name not in dark_props:
                dark_props[name] = value
                dark_sources[name] = rel
    return {
        "props": props,
        "sources": sources,
        "dark_props": dark_props,
        "dark_sources": dark_sources,
        "tailwind": tailwind,
        "files": files,
        "notes": notes,
    }


def resolve_var(value: str, props: dict[str, str]) -> str:
    for _ in range(4):
        m = re.fullmatch(r"var\(\s*(--[\w-]+)\s*(?:,[^)]*)?\)", value.strip())
        if not m or m.group(1).lower() not in props:
            break
        value = props[m.group(1).lower()]
    return value


PAPER_NAMES = (r"(^|-)(bg|background|paper|canvas|page)($|-)", r"(^|-)(surface|base)($|-)")
ACCENT_NAMES = (r"(^|-)(accent|primary|brand)($|-)",)


def _pick_props(
    props: dict[str, str], patterns: tuple[str, ...]
) -> list[tuple[str, tuple[float, float]]]:
    """Every token a pattern names whose value parses as a colour, in pick order."""
    found: list[tuple[str, tuple[float, float]]] = []
    seen: set[str] = set()
    for pattern in patterns:
        for name in sorted(props):
            if name in seen:
                continue
            if re.search(pattern, name[2:]) and not re.search(r"(fg|foreground|ink|text|on-)", name):
                parsed = parse_color(resolve_var(props[name], props))
                if parsed:
                    seen.add(name)
                    found.append((name, parsed))
    return found


def _pick_prop(props: dict[str, str], patterns: tuple[str, ...]) -> tuple[str, tuple[float, float]] | None:
    found = _pick_props(props, patterns)
    return found[0] if found else None


def _walk_bounded(root: Path, predicate, max_files: int) -> list[Path]:
    """Deterministic bounded walk skipping SKIP_DIRS and dot-directories."""
    if not root.is_dir():
        return []
    found: list[Path] = []
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
        for name in sorted(files):
            if predicate(name):
                found.append(Path(current) / name)
                if len(found) >= max_files:
                    return found
    return found


def _walk_css(root: Path) -> list[Path]:
    return _walk_bounded(root, lambda n: n.endswith((".css", ".scss", ".pcss")), MAX_CSS_FILES)


def _read_toml(path: Path) -> dict:
    import tomllib

    return tomllib.loads(path.read_text(encoding="utf-8"))


def _cargo_dep_tables(manifest: dict) -> list[dict]:
    workspace = manifest.get("workspace")
    targets = manifest.get("target")
    tables = [
        manifest.get("dependencies"),
        workspace.get("dependencies") if isinstance(workspace, dict) else None,
    ]
    if isinstance(targets, dict):
        tables.extend(t.get("dependencies") for t in targets.values() if isinstance(t, dict))
    return [t for t in tables if isinstance(t, dict)]


def cargo_frameworks(manifest: dict) -> list[str]:
    """Frameworks named by the dependency tables of a parsed Cargo.toml."""
    found: list[str] = []
    for table in _cargo_dep_tables(manifest):
        for key, spec in table.items():
            # A renamed dependency keeps its real name in "package".
            package = spec.get("package") if isinstance(spec, dict) else None
            for name in (key, package):
                for framework in CARGO_FRAMEWORKS.get(name, ()) if isinstance(name, str) else ():
                    if framework not in found:
                        found.append(framework)
    return found


def _workspace_table(manifest: dict | None) -> dict | None:
    if not isinstance(manifest, dict):
        return None
    workspace = manifest.get("workspace")
    return workspace if isinstance(workspace, dict) else None


def _normalize_workspace_pattern(raw: object) -> str | None:
    if not isinstance(raw, str):
        return None
    text = raw.strip().replace("\\", "/")
    if not text or text.startswith("/") or Path(text).is_absolute():
        return None
    if len(text) >= 2 and text[1] == ":" and text[0].isalpha():
        return None
    while text.startswith("./"):
        text = text[2:]
    text = text.rstrip("/")
    if not text or text == ".":
        return "."
    parts = [part for part in text.split("/") if part and part != "."]
    if not parts or any(part == ".." for part in parts):
        return None
    return "/".join(parts)


def _expand_workspace_paths(
    root: Path, root_resolved: Path, patterns: object
) -> list[tuple[str, Path]]:
    """Resolve safe relative directory patterns inside root; skip escapes and non-dirs."""
    if not isinstance(patterns, list):
        return []
    found: list[tuple[str, Path]] = []
    for raw in patterns:
        pattern = _normalize_workspace_pattern(raw)
        if not pattern:
            continue
        if pattern == ".":
            found.append((".", root_resolved))
            continue
        if any(ch in pattern for ch in "*?["):
            try:
                candidates = list(root.glob(pattern))
            except (OSError, ValueError, NotImplementedError):
                continue
        else:
            candidates = [root / pattern]
        for candidate in candidates:
            if not candidate.is_dir():
                continue
            try:
                resolved = candidate.resolve()
                rel = resolved.relative_to(root_resolved)
            except (OSError, ValueError):
                continue
            found.append((rel.as_posix(), resolved))
    return found


def _workspace_excludes(
    root: Path, root_resolved: Path, workspace: dict | None
) -> list[Path]:
    """Return resolved [workspace] exclude directories inside root (ignoring root itself)."""
    if not isinstance(workspace, dict):
        return []
    return [
        resolved
        for rel, resolved in _expand_workspace_paths(root, root_resolved, workspace.get("exclude"))
        if rel != "."
    ]


def _filter_cargo_candidates(
    entries: list[tuple[str, Path]],
    excluded: list[Path],
    *,
    apply_skip_dirs: bool = True,
) -> dict[str, Path]:
    """Filter and deduplicate (rel_posix, resolved) dirs against SKIP_DIRS and workspace exclude."""
    selected: dict[str, Path] = {}
    seen_resolved: set[Path] = set()
    for rel_posix, resolved in entries:
        if not rel_posix or rel_posix == ".":
            continue
        if apply_skip_dirs and any(part in SKIP_DIRS for part in rel_posix.split("/")):
            continue
        if any(resolved == ex or resolved.is_relative_to(ex) for ex in excluded):
            continue
        if resolved in seen_resolved:
            continue
        seen_resolved.add(resolved)
        selected[rel_posix] = resolved
    return selected


def _resolve_workspace_members(
    root: Path,
    workspace: dict | None,
    *,
    apply_skip_dirs: bool = True,
) -> dict[str, Path]:
    """Return {posix_rel_path: resolved_dir} for [workspace] members minus exclude."""
    if not isinstance(workspace, dict):
        return {}
    root_resolved = root.resolve()
    return _filter_cargo_candidates(
        _expand_workspace_paths(root, root_resolved, workspace.get("members")),
        _workspace_excludes(root, root_resolved, workspace),
        apply_skip_dirs=apply_skip_dirs,
    )


def _cargo_child_candidates(root: Path, root_manifest: dict | None) -> list[tuple[str, Path]]:
    """Union of [workspace] members and 1-level child dirs, filtered by exclude and SKIP_DIRS."""
    root_resolved = root.resolve()
    workspace = _workspace_table(root_manifest)
    excluded = _workspace_excludes(root, root_resolved, workspace)
    entries = (
        _expand_workspace_paths(root, root_resolved, workspace.get("members"))
        if workspace is not None
        else []
    )
    for child in sorted(p for p in root.iterdir() if p.is_dir() and p.name not in SKIP_DIRS):
        try:
            resolved = child.resolve()
            rel_posix = resolved.relative_to(root_resolved).as_posix()
        except (OSError, ValueError):
            continue
        entries.append((rel_posix, resolved))
    candidates = _filter_cargo_candidates(entries, excluded, apply_skip_dirs=True)
    return sorted(candidates.items(), key=lambda item: item[0])


def _is_gpui_package(key: str, spec: object) -> bool:
    package = spec.get("package") if isinstance(spec, dict) else None
    return any(
        isinstance(name, str) and (name in CARGO_FRAMEWORKS or name in GPUI_PATCH_PACKAGES)
        for name in (key, package)
    )


def _cargo_has_patch_gpui(manifest: dict | None) -> bool:
    """True when any [patch.*] table references a CARGO_FRAMEWORKS or GPUI_PATCH_PACKAGES crate."""
    if not isinstance(manifest, dict):
        return False
    patch = manifest.get("patch")
    if not isinstance(patch, dict):
        return False
    for source_table in patch.values():
        if not isinstance(source_table, dict):
            continue
        for key, spec in source_table.items():
            if _is_gpui_package(key, spec):
                return True
    return False


def _cargo_has_local_path_gpui(tables: list[dict]) -> bool:
    """True when any given dependency table uses local path = for a recognized GPUI package."""
    for table in tables:
        for key, spec in table.items():
            if not isinstance(spec, dict):
                continue
            local_path = spec.get("path")
            if isinstance(local_path, str) and local_path.strip() and _is_gpui_package(key, spec):
                return True
    return False


def _enclosing_workspace_manifest(root: Path) -> dict | None:
    """Find the nearest ancestor Cargo.toml with [workspace] whose members cover root."""
    target = root.resolve()
    for ancestor in target.parents:
        manifest_path = ancestor / "Cargo.toml"
        if not manifest_path.is_file():
            continue
        try:
            manifest = _read_toml(manifest_path)
        except Exception:  # noqa: BLE001 - unreadable ancestor outside --root is ignored
            continue
        workspace = _workspace_table(manifest)
        if workspace is None:
            continue
        members = _resolve_workspace_members(ancestor, workspace, apply_skip_dirs=False)
        if any(member_resolved == target for member_resolved in members.values()):
            return manifest
        return None
    return None


def _vendored_gpui_source(root: Path, root_manifest: dict | None, cargo: list[str]) -> str | None:
    """Return where a vendored or patched GPUI dependency is declared, or None."""
    if root_manifest is None:
        return None
    if _cargo_has_patch_gpui(root_manifest) or _cargo_has_local_path_gpui(
        _cargo_dep_tables(root_manifest)
    ):
        return "Cargo.toml"
    if "gpui" in cargo and _workspace_table(root_manifest) is None:
        ancestor_manifest = _enclosing_workspace_manifest(root)
        if ancestor_manifest is not None:
            ancestor_ws = _workspace_table(ancestor_manifest)
            ws_deps = (
                [ancestor_ws["dependencies"]]
                if isinstance(ancestor_ws, dict) and isinstance(ancestor_ws.get("dependencies"), dict)
                else []
            )
            if _cargo_has_patch_gpui(ancestor_manifest) or _cargo_has_local_path_gpui(ws_deps):
                return "workspace Cargo.toml"
    return None


def _cargo_real_package_name(key: str, spec: object) -> str | None:
    """Resolve the real Cargo package name; explicit `package = ...` overrides the alias key."""
    if isinstance(spec, dict) and "package" in spec:
        pkg = spec.get("package")
        return pkg if isinstance(pkg, str) else None
    return key if isinstance(key, str) else None


def _cargo_has_packages(
    manifest: dict | None,
    packages: frozenset[str],
    *,
    strict_package_name: bool = False,
) -> bool:
    if not isinstance(manifest, dict):
        return False
    for table in _cargo_dep_tables(manifest):
        for key, spec in table.items():
            if strict_package_name:
                real_name = _cargo_real_package_name(key, spec)
                if real_name is not None and real_name in packages:
                    return True
            else:
                package = spec.get("package") if isinstance(spec, dict) else None
                if any(isinstance(name, str) and name in packages for name in (key, package)):
                    return True
    return False


def _detect_nsh(
    root: Path,
    root_cargo_manifest: dict | None,
    notes: list[str],
) -> bool:
    detected = False
    nsh_json = root / "nsh.json"
    if nsh_json.is_file():
        try:
            parsed = json.loads(nsh_json.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            notes.append(f"nsh.json skipped: {error}")
        else:
            if isinstance(parsed, dict):
                detected = True
            else:
                notes.append("nsh.json skipped: expected a JSON object")
    if _cargo_has_packages(root_cargo_manifest, NSH_CARGO_PACKAGES, strict_package_name=True):
        detected = True
    return detected


def _detect_tauri(
    root: Path,
    deps: list[str],
    root_cargo_manifest: dict | None,
    notes: list[str],
) -> bool:
    if any(dep.startswith("@tauri-apps/") for dep in deps):
        return True
    if _cargo_has_packages(root_cargo_manifest, TAURI_CARGO_PACKAGES):
        return True
    if (root / "tauri.conf.json").is_file():
        return True
    src_tauri = root / "src-tauri"
    if (src_tauri / "tauri.conf.json").is_file():
        return True
    src_tauri_cargo = src_tauri / "Cargo.toml"
    if src_tauri_cargo.is_file():
        try:
            nested_manifest = _read_toml(src_tauri_cargo)
        except Exception as error:  # noqa: BLE001 - any parse failure is a note
            note = f"src-tauri/Cargo.toml skipped: {error}"
            if note not in notes:
                notes.append(note)
            return False
        if _cargo_has_packages(nested_manifest, TAURI_CARGO_PACKAGES):
            return True
    return False


def _detect_swift_appkit(root: Path, notes: list[str]) -> bool:
    pkg_swift = root / "Package.swift"
    if pkg_swift.is_file():
        try:
            text = pkg_swift.read_text(encoding="utf-8", errors="replace")
        except OSError as error:
            notes.append(f"Package.swift skipped: {error}")
        else:
            if MACOS_PACKAGE_PLATFORM.search(text):
                return True
    if root.is_dir():
        for xcodeproj in sorted(root.glob("*.xcodeproj")):
            pbxproj = xcodeproj / "project.pbxproj"
            if not pbxproj.is_file():
                continue
            try:
                text = pbxproj.read_text(encoding="utf-8", errors="replace")
            except OSError as error:
                notes.append(f"{xcodeproj.name}/project.pbxproj skipped: {error}")
                continue
            if MACOS_XCODE_SDKROOT.search(text):
                return True
    return False


def _detect_web_motion_ecosystem(root: Path, deps: list[str]) -> list[str]:
    """Return deterministic read-only Web motion / accessible-primitive ecosystem markers."""
    detected: list[str] = []
    if root.is_dir() and (root / "components.json").is_file():
        detected.append("components.json")
    deps_set = set(deps)
    for pkg in WEB_MOTION_EXACT_PACKAGES:
        if pkg in deps_set:
            detected.append(pkg)
    for prefix in WEB_MOTION_PREFIX_PACKAGES:
        if any(dep.startswith(prefix) for dep in deps_set):
            detected.append(f"{prefix}*")
    return detected


def _strip_css_comments_and_strings(
    css: str, *, strip_line_comments: bool = False, blank_strings: bool = False
) -> str:
    """Strip CSS comments (/*...*/ and optional //... outside strings) and optionally blank string literals."""
    out: list[str] = []
    i = 0
    n = len(css)
    quote: str | None = None
    while i < n:
        ch = css[i]
        if quote is not None:
            if not blank_strings:
                out.append(ch)
            if ch == "\\" and i + 1 < n:
                i += 1
                if not blank_strings:
                    out.append(css[i])
            elif ch == quote:
                quote = None
            i += 1
            continue
        if ch in ('"', "'"):
            quote = ch
            if blank_strings:
                out.append(" ")
            else:
                out.append(ch)
            i += 1
            continue
        if ch == "/" and i + 1 < n and css[i + 1] == "*":
            end = css.find("*/", i + 2)
            if end == -1:
                break
            out.append(" ")
            i = end + 2
            continue
        if strip_line_comments and ch == "/" and i + 1 < n and css[i + 1] == "/":
            prev = css[i - 1] if i > 0 else ""
            if prev != ":":
                nl = css.find("\n", i + 2)
                if nl == -1:
                    break
                out.append("\n")
                i = nl + 1
                continue
        out.append(ch)
        i += 1
    return "".join(out)


def _strip_template_comments(text: str, ext: str = "") -> str:
    """Single-pass string-aware comment stripper for Web templates and JS/TS font modules.

    Strips HTML comments (<!--...-->), block comments (/*...*/), and line comments
    (//... outside strings and not preceded by ':') while preserving quoted strings
    (so '/*' or '*/' inside string literals never swallow real code and https:// stays intact).
    """
    is_script = ext in (".jsx", ".tsx", ".js", ".mjs", ".ts")
    out: list[str] = []
    i = 0
    n = len(text)
    quote: str | None = None
    while i < n:
        ch = text[i]
        if quote is not None:
            out.append(ch)
            if ch == "\\" and i + 1 < n:
                i += 1
                out.append(text[i])
            elif ch == quote:
                quote = None
            elif quote != "`" and ch == "\n":
                quote = None
            i += 1
            continue
        if ch == '"' or (is_script and ch == "`"):
            quote = ch
            out.append(ch)
            i += 1
            continue
        if ch == "'":
            prev = text[i - 1] if i > 0 else ""
            # Avoid entering string mode on English prose contractions like It's / don't.
            if not prev.isalpha():
                nl = text.find("\n", i + 1)
                close = text.find("'", i + 1, nl if nl != -1 else n)
                if close != -1:
                    quote = "'"
            out.append(ch)
            i += 1
            continue
        if ch == "<" and text.startswith("<!--", i):
            end = text.find("-->", i + 4)
            if end == -1:
                break
            out.append(" ")
            i = end + 3
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            end = text.find("*/", i + 2)
            if end == -1:
                break
            out.append(" ")
            i = end + 2
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            prev = text[i - 1] if i > 0 else ""
            if prev != ":":
                nl = text.find("\n", i + 2)
                if nl == -1:
                    break
                out.append("\n")
                i = nl + 1
                continue
        out.append(ch)
        i += 1
    return "".join(out)


def _walk_font_templates(root: Path) -> list[Path]:
    """Bounded read-only walk over common Web template extensions (isolated from _walk_css)."""
    return _walk_bounded(
        root,
        lambda n: n.lower().endswith(FONT_TEMPLATE_EXTENSIONS),
        MAX_FONT_TEMPLATE_FILES,
    )


def _walk_font_modules(root: Path) -> list[Path]:
    """Bounded read-only walk over dedicated font/typography JS/TS modules (isolated budget)."""
    return _walk_bounded(
        root,
        lambda n: n.lower() in FONT_MODULE_NAMES,
        MAX_FONT_MODULE_FILES,
    )


def _detect_web_typography_ecosystem(
    root: Path, deps: list[str], css_files: list[str]
) -> list[str]:
    """Return deterministic read-only Web font loading / typography ecosystem markers."""
    detected: list[str] = []
    deps_set = set(deps)
    for pkg in WEB_TYPOGRAPHY_EXACT_PACKAGES:
        if pkg in deps_set:
            detected.append(pkg)
    for prefix in WEB_TYPOGRAPHY_PREFIX_PACKAGES:
        if any(dep.startswith(prefix) for dep in deps_set):
            detected.append(f"{prefix}*")

    found_at_font_face = False
    found_hosts: list[str] = []
    for rel in css_files:
        css_path = root / rel
        try:
            css_text = css_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        strip_line = rel.lower().endswith((".scss", ".pcss"))
        if not found_at_font_face:
            css_no_strings = _strip_css_comments_and_strings(
                css_text, strip_line_comments=strip_line, blank_strings=True
            )
            if FONT_CSS_AT_RULE_RE.search(css_no_strings):
                found_at_font_face = True
        css_keep_strings = _strip_css_comments_and_strings(
            css_text, strip_line_comments=strip_line, blank_strings=False
        )
        for label, pattern in EXTERNAL_WEB_FONT_PATTERNS:
            if label not in found_hosts and pattern.search(css_keep_strings):
                found_hosts.append(label)

    if found_at_font_face:
        detected.append("@font-face")

    found_next_font = False
    for tpl_path in (*_walk_font_templates(root), *_walk_font_modules(root)):
        try:
            if tpl_path.stat().st_size > MAX_FONT_TEMPLATE_BYTES:
                continue
            raw_text = tpl_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        cleaned = _strip_template_comments(raw_text, tpl_path.suffix.lower())
        if not found_next_font and WEB_FONT_IMPORT_RE.search(cleaned):
            found_next_font = True
        for label, pattern in EXTERNAL_WEB_FONT_PATTERNS:
            if label not in found_hosts and pattern.search(cleaned):
                found_hosts.append(label)

    if found_next_font:
        detected.append("next/font")
    for label, _pattern in EXTERNAL_WEB_FONT_PATTERNS:
        if label in found_hosts:
            detected.append(label)
    return detected


def collect_signals(root: Path) -> dict:
    """Read-only project scan. Missing or unreadable sources are recorded in notes."""
    notes: list[str] = []
    project: dict = {"name": None, "description": None, "keywords": [], "readme": ""}
    deps: list[str] = []
    cargo: list[str] = []
    root_cargo_manifest: dict | None = None
    out: dict = {
        "root": str(root),
        "project": project,
        "dependency_hints": [],
        "frameworks": [],
        "palette": None,
        "fonts": [],
        "tailwind": False,
        "design_md": None,
        "notes": notes,
    }

    pkg_path = root / "package.json"
    if pkg_path.is_file():
        try:
            pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
            project["name"] = pkg.get("name")
            project["description"] = pkg.get("description")
            if isinstance(pkg.get("keywords"), list):
                project["keywords"] = [str(k) for k in pkg["keywords"]]
            for key in ("dependencies", "devDependencies"):
                if isinstance(pkg.get(key), dict):
                    deps.extend(sorted(pkg[key]))
        except (OSError, ValueError, AttributeError) as error:
            notes.append(f"package.json skipped: {error}")
    else:
        notes.append("package.json not found")

    for name, table in (("pyproject.toml", ("project", "tool.poetry")), ("Cargo.toml", ("package",))):
        path = root / name
        if not path.is_file():
            continue
        try:
            data = _read_toml(path)
        except Exception as error:  # noqa: BLE001 - any parse failure is a note
            notes.append(f"{name} skipped: {error}")
            continue
        if name == "Cargo.toml":
            root_cargo_manifest = data
            cargo = cargo_frameworks(data)
        for dotted in table:
            node = data
            for part in dotted.split("."):
                node = node.get(part, {}) if isinstance(node, dict) else {}
            if isinstance(node, dict) and node:
                project["name"] = project["name"] or node.get("name")
                project["description"] = project["description"] or node.get("description")
                if isinstance(node.get("keywords"), list):
                    project["keywords"].extend(str(k) for k in node["keywords"])

    if "gpui" not in cargo and root.is_dir():
        # Workspace members and 1-level child crates are hints only: tokens and DESIGN.md belong to that root.
        for rel_posix, member_dir in _cargo_child_candidates(root, root_cargo_manifest):
            manifest = member_dir / "Cargo.toml"
            if not manifest.is_file():
                continue
            try:
                nested = cargo_frameworks(_read_toml(manifest))
            except Exception as error:  # noqa: BLE001 - any parse failure is a note
                notes.append(f"{rel_posix}/Cargo.toml skipped: {error}")
                continue
            if "gpui" in nested:
                notes.append(
                    f"GPUI dependency found in {rel_posix}/Cargo.toml but not at this root; "
                    f'rerun with --root "{(root / rel_posix).as_posix()}"'
                )

    readmes = sorted(p for p in root.iterdir() if p.is_file() and p.name.lower().startswith("readme")) if root.is_dir() else []
    if readmes:
        try:
            with readmes[0].open("rb") as handle:
                project["readme"] = handle.read(README_BYTES).decode("utf-8", errors="replace")
        except OSError as error:
            notes.append(f"{readmes[0].name} skipped: {error}")
    else:
        notes.append("README not found")

    hints = []
    for hint, (packages, _words) in DEP_HINTS.items():
        if any(dep == p or (p.endswith("/") and dep.startswith(p)) for dep in deps for p in packages):
            hints.append(hint)
    out["dependency_hints"] = hints
    out["frameworks"] = [f for f in FRAMEWORKS if f in deps] + cargo
    has_tauri = _detect_tauri(root, deps, root_cargo_manifest, notes)
    if has_tauri and "tauri" not in out["frameworks"]:
        out["frameworks"].append("tauri")
    has_swift_appkit = _detect_swift_appkit(root, notes)
    if has_swift_appkit and "swift-appkit" not in out["frameworks"]:
        out["frameworks"].append("swift-appkit")
    has_nsh = _detect_nsh(root, root_cargo_manifest, notes)
    if has_nsh and "nsh" not in out["frameworks"]:
        out["frameworks"].append("nsh")

    tailwind_files = [p.name for p in sorted(root.glob("tailwind.config.*"))]
    out["tailwind"] = bool(tailwind_files) or "tailwindcss" in deps

    css_scan = scan_css_tokens(root)
    notes.extend(css_scan["notes"])
    if css_scan["tailwind"]:
        out["tailwind"] = True
    props = css_scan["props"]
    if props:
        paper = _pick_prop(props, PAPER_NAMES)
        # accent_* is the first accent-named token. accents lists every candidate, so a
        # near-gray --accent does not hide a chromatic --primary from the colourway dial.
        accents = []
        for name, parsed in _pick_props(props, ACCENT_NAMES)[:MAX_ACCENTS]:
            detail = color_detail(resolve_var(props[name], props))
            accents.append(
                {
                    "var": name,
                    "hue": round(parsed[1]) % 360,
                    "C": detail["C"] if detail else None,
                    "hex": detail["hex"] if detail else None,
                }
            )
        accent = accents[0] if accents else None
        accent_fields = {
            "accent_var": accent["var"] if accent else None,
            "accent_hue": accent["hue"] if accent else None,
            "accent_C": accent["C"] if accent else None,
            "accent_hex": accent["hex"] if accent else None,
            "accents": accents,
        }
        if paper:
            out["palette"] = {
                "band": paper_band(paper[1][0]),
                "paper_var": paper[0],
                "L": round(paper[1][0], 3),
                **accent_fields,
            }
        else:
            notes.append("token layer found but no paper/background color could be read")
            if accent:
                # The colourway dial can still follow an accent without a paper token.
                out["palette"] = {"band": None, "paper_var": None, "L": None, **accent_fields}
        out["fonts"] = [
            resolve_var(v, props) for k, v in sorted(props.items()) if k.startswith("--font")
        ][:6]
    elif "gpui" in cargo:
        notes.append(
            "GPUI project: tokens live in Rust source, which this script does not read; "
            "choose the colourway with --palette or --prompt"
        )
    elif has_swift_appkit and "tauri" not in out["frameworks"]:
        notes.append(
            "Swift/AppKit project: tokens live in Swift source, which this script does not read; "
            "choose the colourway with --palette or --prompt"
        )
    else:
        notes.append("no CSS token layer found")
    if "gpui" in cargo:
        notes.append(
            f"GPUI project: implement and verify by {GPUI_SPEC} in the skill directory, "
            "not by the browser steps"
        )
    if "gpui-kit" in cargo:
        notes.append(
            "gpui-kit detected: map DESIGN.md roles into the component theme from one "
            "single-source token module (see the gpui-kit section of the GPUI reference); "
            "do not maintain parallel token sets"
        )
    if has_tauri:
        notes.append(
            f"Tauri project: follow {TAURI_SPEC} in the skill directory "
            "for native window backdrops and WebView integration"
        )
    if has_swift_appkit:
        notes.append(
            f"macOS Swift/AppKit project: implement and verify by {MACOS_SPEC} "
            "in the skill directory"
        )
    if has_nsh:
        notes.append(
            f"Native Shell (NSH) project: implement and verify by {NSH_SPEC} "
            "in the skill directory"
        )
    vendored_source = _vendored_gpui_source(root, root_cargo_manifest, cargo)
    if vendored_source is not None:
        notes.append(
            f"vendored/patched GPUI detected in {vendored_source}: run `cargo metadata` "
            "to inspect the resolved crate source instead of assuming standard upstream GPUI API"
        )
    web_motion = _detect_web_motion_ecosystem(root, deps)
    if web_motion:
        notes.append(
            f"Web motion/UI ecosystem detected ({', '.join(web_motion)}): consult "
            f"{MOTION_LIBRARIES_SPEC} in the skill directory for Motion Library Tier selection, "
            "Motion Frequency Gate, and Post-Install Token Sanitation"
        )
    web_typography = _detect_web_typography_ecosystem(root, deps, css_scan["files"])
    if web_typography:
        notes.append(
            f"Web font/typography ecosystem detected ({', '.join(web_typography)}): consult "
            f"{TYPOGRAPHY_SYSTEM_SPEC} in the skill directory for Modular Type Scale, "
            "Orphan-Unit Binding, <= 200 KB font loading hygiene, and cross-gate alignment"
        )

    design = [p for p in root.iterdir() if p.is_file() and p.name.lower() == "design.md"] if root.is_dir() else []
    out["design_md"] = str(design[0]) if design else None
    return out


def project_text(signals: dict | None) -> str:
    if not signals:
        return ""
    project = signals.get("project", {})
    parts = [
        str(project.get("name") or "").replace("-", " ").replace("_", " "),
        str(project.get("description") or ""),
        " ".join(project.get("keywords") or []),
        str(project.get("readme") or ""),
    ]
    return "\n".join(p for p in parts if p)


# --- scoring ----------------------------------------------------------------


def infer_genre(prompt: str, project: str, hints: list[str]) -> tuple[str | None, list[str]]:
    """Return (genre, hits). Default editorial when there is text but no hit; None when empty."""
    hint_text = " ".join(hints)
    texts = [(prompt, 1.0), (project, PROJECT_WEIGHT), (hint_text, PROJECT_WEIGHT)]
    totals: dict[str, float] = {}
    first: dict[str, int] = {}
    hits: dict[str, list[str]] = {g: [] for g in GENRES}
    offset = 0
    for text, weight in texts:
        lower = text.lower()
        words = tokens(text)
        word_pos = {}
        pos = 0
        for w in words:
            at = lower.find(w, pos)
            word_pos.setdefault(w, at if at >= 0 else pos)
            pos = max(at, pos)
        for genre in GENRES:
            for word in GENRE_WORDS_EN[genre]:
                if word in word_pos:
                    totals[genre] = totals.get(genre, 0) + weight
                    first[genre] = min(first.get(genre, 1 << 30), offset + word_pos[word])
                    hits[genre].append(word)
            for word in GENRE_WORDS_ZH[genre]:
                at = text.find(word)
                if at >= 0:
                    totals[genre] = totals.get(genre, 0) + weight
                    first[genre] = min(first.get(genre, 1 << 30), offset + at)
                    hits[genre].append(word)
        offset += len(text) + 1
    if not totals:
        has_text = any(t.strip() for t, _ in texts)
        return ("editorial" if has_text else None), []
    best = sorted(totals, key=lambda g: (-totals[g], first[g]))[0]
    return best, list(dict.fromkeys(hits[best]))


def doc_frequencies(records: list[dict]) -> tuple[dict[str, int], dict[str, int]]:
    df_en: dict[str, int] = {}
    df_zh: dict[str, int] = {}
    for record in records:
        for word in {k.lower() for k in record["keywords_en"]}:
            df_en[word] = df_en.get(word, 0) + 1
        for word in {k.casefold() for k in record["keywords_zh"]}:
            df_zh[word] = df_zh.get(word, 0) + 1
    return df_en, df_zh


def idf_weight(df: int) -> int:
    return 3 if df <= 2 else 2 if df <= 4 else 1


def score_record(
    record: dict,
    *,
    prompt: str,
    project: str,
    genre: str | None,
    palette_band: str | None,
    hint_words: set[str],
    df_en: dict[str, int],
    df_zh: dict[str, int],
) -> dict:
    prompt_stems = stems(prompt)
    all_stems = prompt_stems | stems(project)
    prompt_fold = prompt.casefold()
    project_fold = project.casefold()
    kw = 0.0
    hits: list[str] = []
    for keyword in record["keywords_en"]:
        parts = keyword_stems(keyword)
        if not parts:
            continue
        weight = idf_weight(df_en.get(keyword.lower(), 1))
        if all(p in prompt_stems for p in parts):
            kw += weight
            hits.append(keyword)
        elif project and all(p in all_stems for p in parts):
            kw += weight * PROJECT_WEIGHT
            hits.append(f"{keyword} (project)")
    for keyword in record["keywords_zh"]:
        folded = keyword.casefold()
        weight = idf_weight(df_zh.get(folded, 1))
        if folded in prompt_fold:
            kw += weight
            hits.append(keyword)
        elif project and folded in project_fold:
            kw += weight * PROJECT_WEIGHT
            hits.append(f"{keyword} (project)")
    parts = {
        "kw": kw,
        "genre": 0 if genre is None or record["genre"] is None else (2 if record["genre"] == genre else -1),
        "scene": 4 if record["kind"] == "scene" and kw >= 3 else 0,
        "palette": 1 if palette_band and record["paper"] == palette_band else 0,
        "deps": 1 if hint_words & {k.lower() for k in record["keywords_en"]} else 0,
    }
    return {
        **record,
        "score": sum(parts.values()),
        "parts": parts,
        "hits": hits,
    }


def normalize_prompt(prompt: str) -> str:
    return " ".join(prompt.casefold().split())


GLASS_CLUSTERS = {"glass", "native-desktop-glass"}
DESKTOP = re.compile(
    r"(?<![a-z0-9_])(?:gpui|tauri|appkit|nsh|windows|macos|desktop|native shell)(?![a-z0-9_])|桌面"
)
GLASS = re.compile(
    r"(?<![a-z])(?:glass(?:morphism)?|frosted|mica(?:[ _-]alt)?|acrylic|hyperglass|vibrancy|system backdrop)(?![a-z])"
    r"|毛玻璃|磨砂(?:玻璃)?|原生玻璃|合成玻璃|液态玻璃|玻璃|系统材质|云母|亚克力"
)
AIRY_GLASS_ZH = r"(?:轻盈|合成)的?\s*(?:毛|磨砂)?玻璃"
GLASS_SUBJECT = re.compile(
    r"玻璃(?:制品|器皿|工艺|瓶|杯|厂|批发|生产|加工|贸易)|(?:彩绘|彩色)玻璃画"
    # 玻璃订单 is a business subject, but 毛玻璃订单卡片 requests a surface.
    rf"|(?:(?P<surface>{AIRY_GLASS_ZH}|(?:毛|磨砂|原生|液态)玻璃)|玻璃)(?:销售|库存|商品|订单)"
    r"|\b(?:stained glass|(?:inventory|catalog(?:ue)?|sales|orders?|stock) of glass"
    r"|glass (?:bottles?|cups?|jars?|vases?|beads?|products?|factory|sales|art|manufacturing|inventory))\b"
)
GLASS_PHRASE = (
    r"(?:(?:any|the|airy|native|frosted|liquid|synthesi[sz]ed|gpui|tauri|desktop)[ -]+|"
    r"(?:任何|轻盈|桌面|原生|合成)的?\s*)*"
    rf"(?:{GLASS.pattern})"
)
NO_GLASS = re.compile(
    r"(?:\b(?:no|without|avoid|disable|remove|not|don['’]t|instead of)\s+"
    r"(?:(?:use|add|enable|include|using|adding|want|want to use)\s+)?"
    r"|(?:不(?:想要|想|要|需要|再|必)?|禁用|拒绝|去掉|关闭|避免|取消|别)\s*"
    r"(?:使用|开启|添加|加入|启用|保留|采用|加|用)?\s*)"
    rf"{GLASS_PHRASE}(?:\s*(?:[,，、]\s*(?:(?:and|or|nor)\b)?|或是?|和|与|\b(?:or|and|nor)\b)\s*{GLASS_PHRASE})*"
)


def prefer_desktop_glass(
    scored: list[dict], text: str, exclusions: int, frameworks: list[str],
) -> list[dict]:
    """Disambiguate compound material requests without reordering unrelated candidates."""
    if not GLASS.search(text):
        if exclusions:
            return [r for r in scored if r["cluster"] not in GLASS_CLUSTERS]
        return scored
    if re.search(r"(?<![a-z])(?:bi|business intelligence)(?![a-z])|经营分析|数据看板", text):
        return scored
    if "style:airy-glass" in text and "style:native-glass" in text:
        return scored
    if re.search(rf"{AIRY_GLASS_ZH}|\b(?:airy|synthesi[sz]ed)[ -](?:frosted )?glass\b", text):
        preferred = "style:airy-glass"
    elif re.search(r"(?<![a-z])(?:web|css|webview|html|browser)(?![a-z])|网页|浏览器", text):
        return scored
    elif DESKTOP.search(text) or {"gpui", "tauri", "swift-appkit", "nsh"}.intersection(frameworks):
        preferred = "style:native-glass"
    else:
        return scored
    target = next((r for r in scored if r["id"] == preferred), None)
    if target:
        # "Context menu" can otherwise outweigh a window request as a café keyword.
        others = (r["score"] for r in scored if r is not target and r["kind"] in {"style", "theme"})
        floor = max(2, max(others, default=0)) + 2
        if target["score"] < floor:
            target["parts"]["kw"] += floor - target["score"]
            target["score"] = floor
            target["hits"].append("airy glass" if preferred == "style:airy-glass" else "desktop glass")
    return scored


def rank(scored: list[dict], prompt: str, root_name: str) -> list[dict]:
    salt = normalize_prompt(prompt)

    def tie(item: dict) -> str:
        return hashlib.sha256(f"{salt}|{root_name}|{item['id']}".encode("utf-8")).hexdigest()

    return sorted(scored, key=lambda s: (-s["score"], tie(s)))


def pick_from(pool: list[dict], n: int, exclude: set[str]) -> list[dict]:
    """hallmark pickFrom, with cluster in place of the axis triple."""
    avail = [s for s in pool if s["id"] not in exclude]
    picked: list[dict] = []
    if not avail or n < 1:
        return picked

    def rest() -> list[dict]:
        return [s for s in avail if s not in picked]

    picked.append(avail[0])
    if n >= 2 and rest():
        top = picked[0]
        other = next(
            (
                s
                for s in rest()
                if s["paper"] != top["paper"]
                and "unknown" not in (s["paper"], top["paper"])
                and s["score"] >= top["score"] - 2
                and s["cluster"] != top["cluster"]
            ),
            None,
        )
        picked.append(
            other
            or next((s for s in rest() if s["cluster"] != top["cluster"]), None)
            or rest()[0]
        )
    while len(picked) < n and rest():
        clusters = {p["cluster"] for p in picked}
        picked.append(next((s for s in rest() if s["cluster"] not in clusters), rest()[0]))
    return picked


def route(
    items: list[dict],
    overlay: dict,
    *,
    prompt: str,
    signals: dict | None = None,
    n: int = 3,
    reroll: int = 0,
    kinds: tuple[str, ...] | None = None,
    include_brands: bool = False,
) -> dict:
    """Pure routing core. Returns a result dict; picks is empty when nothing is routable."""
    records = routable(items, overlay, kinds, include_brands)
    named_style = SCANDINAVIAN_REQUEST.fullmatch(prompt.strip())
    if not named_style:
        records = [r for r in records if r["id"] != "style:scandinavian"]
    project = project_text(signals)
    hints = list((signals or {}).get("dependency_hints", []))
    hint_words = {w for h in hints for w in DEP_HINTS[h][1]}
    palette = (signals or {}).get("palette") or {}
    genre, genre_hits = infer_genre(prompt, project, hints)
    if named_style and not genre_hits:
        named_genre = next((r["genre"] for r in records if r["id"] == "style:scandinavian"), None)
        if named_genre:
            genre, genre_hits = named_genre, [named_style.group()]
    df_en, df_zh = doc_frequencies(records)
    glass_prompt, subjects = GLASS_SUBJECT.subn(r"\g<surface> ", normalize_prompt(prompt))
    glass_prompt, exclusions = NO_GLASS.subn(" ", glass_prompt)
    scored = [
        score_record(
            r,
            prompt=glass_prompt if r["cluster"] in GLASS_CLUSTERS else prompt,
            # Project prose about desktop products cannot select a window material.
            project="" if r["cluster"] in GLASS_CLUSTERS else project,
            genre=genre,
            palette_band=palette.get("band"),
            hint_words=hint_words,
            df_en=df_en,
            df_zh=df_zh,
        )
        for r in records
    ]
    scored = prefer_desktop_glass(scored, glass_prompt, exclusions + subjects, (signals or {}).get("frameworks", []))
    root_name = Path(signals["root"]).name if signals and signals.get("root") else ""
    pool = rank(scored, prompt, root_name)
    previous: set[str] = set()
    for _ in range(reroll):
        previous.update(p["id"] for p in pick_from(pool, n, previous))
    picks = pick_from(pool, n, previous)
    avail = [s for s in pool if s["id"] not in previous]
    confidence = "low"
    if avail and avail[0]["parts"]["kw"] > 0:
        gap = avail[0]["score"] - (avail[1]["score"] if len(avail) > 1 else 0)
        confidence = "high" if gap >= 2 else "low"
    used = []
    if signals:
        project_info = signals.get("project", {})
        if project_info.get("name") or project_info.get("description"):
            used.append("project description")
        if project_info.get("readme"):
            used.append("readme")
        used.extend(f"dependency:{h}" for h in hints)
        if palette.get("band"):
            used.append(f"palette:{palette['band']}")
    return {
        "confidence": confidence,
        "genre": genre,
        "genre_hits": genre_hits,
        "reroll": reroll,
        "picks": [
            {
                "id": p["id"],
                "kind": p["kind"],
                "name": p["name"],
                "score": tidy(p["score"]),
                "parts": {k: tidy(v) for k, v in p["parts"].items()},
                "hits": p["hits"],
                "cluster": p["cluster"],
                "paper": p["paper"],
            }
            for p in picks
        ],
        "signals_used": used,
        "design_md": (signals or {}).get("design_md"),
    }


def tidy(value: float) -> float | int:
    value = round(float(value), 1)
    return int(value) if value.is_integer() else value


def format_route(result: dict, root: str) -> str:
    genre = result["genre"] or "none"
    source = (
        f" (from: {', '.join(result['genre_hits'][:4])})"
        if result["genre_hits"]
        else (" (default)" if result["genre"] else "")
    )
    lines = [f"route: confidence {result['confidence']} · genre {genre}{source}"]
    if result["reroll"]:
        lines[0] += f" · reroll {result['reroll']}"
    for i, pick in enumerate(result["picks"], 1):
        parts = ", ".join(f"{k} {v}" for k, v in pick["parts"].items() if v)
        why = (
            "fits: " + ", ".join(pick["hits"][:4])
            if pick["hits"]
            else ("genre fit" if pick["parts"]["genre"] > 0 else "fallback")
        )
        lines.append(
            f"{i}. {pick['id']} · {pick['name']} · score {pick['score']}"
            f"{f' ({parts})' if parts else ''} · {why}"
        )
    if result["signals_used"]:
        lines.append(f"signals: {', '.join(result['signals_used'])}")
    if result.get("design_md"):
        lines.append(
            f"note: {result['design_md']} already exists; implement from it unless the user asked to switch"
        )
    if result["picks"]:
        lines.append(f"next: apply {result['picks'][0]['id']} --root {root}")
    return "\n".join(lines)


def run_validate(args: argparse.Namespace) -> int:
    """Validate a DESIGN.md file (read-only). Exit 0 ok, 1 errors, 2 bad input."""
    import design_doc  # noqa: PLC0415

    if args.design is not None:
        design_path = args.design
        if not design_path.is_file():
            print(f"error: --design is not a file: {design_path}", file=sys.stderr)
            return 2
        if args.root is not None:
            root = args.root
            if not root.is_dir():
                print(f"error: --root is not a directory: {root}", file=sys.stderr)
                return 2
        else:
            root = design_path.resolve().parent
    else:
        root = args.root if args.root is not None else Path.cwd()
        if not root.is_dir():
            print(f"error: --root is not a directory: {root}", file=sys.stderr)
            return 2
        matches = sorted(
            p for p in root.iterdir() if p.is_file() and p.name.lower() == "design.md"
        )
        if not matches:
            print(f"error: no DESIGN.md found in {root}", file=sys.stderr)
            return 2
        design_path = matches[0]

    try:
        result = design_doc.validate_design_file(
            design_path,
            root=root,
            check_drift=args.check_drift,
            check_color_roles=args.check_color_roles,
            check_visual_modules=args.check_visual_modules,
            strict=args.strict,
            catalog_dir=CATALOG,
        )
    except OSError as error:
        print(f"error: cannot read {design_path}: {error}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(design_doc.format_validate_text(result))
    return 0 if result["ok"] else 1


def _init_entry(parent: Path, name: str, *, directory=False, allow_case=False) -> Path | None:
    """Inspect the directory entry itself, including dangling links and case aliases."""
    matches = [p for p in parent.iterdir() if p.name.casefold() == name.casefold()]
    if not matches:
        return None
    path = matches[0]
    if len(matches) != 1 or (not allow_case and path.name != name):
        raise ValueError(f"case conflict for {parent / name}")
    info = path.lstat()
    regular = stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    if _is_link(info) or not (stat.S_ISDIR(info.st_mode) if directory else regular):
        raise ValueError(f"unsafe link or wrong file type: {path}")
    return path


def _is_link(info: os.stat_result) -> bool:
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    )


def _init_targets(root: Path, modules: tuple[str, ...], incremental: bool) -> dict[Path, Path]:
    """Map requested paths to existing files using their actual spelling."""
    from design_doc import VISUAL_MODULES

    if not root.is_dir():
        raise ValueError(f"--root is not a directory: {root}")
    for part in (root, *root.parents):
        if _is_link(part.lstat()):
            # macOS places standard temporary project directories under these system aliases.
            if (sys.platform == "darwin" and part in (Path("/var"), Path("/tmp"))
                    and part != root and part.resolve() == Path("/private") / part.name):
                continue
            raise ValueError(f"--root must not traverse a link: {root}")
    main = _init_entry(root, "DESIGN.md", allow_case=True)
    if incremental and not main:
        raise ValueError("--add-modules requires an existing DESIGN.md")
    existing = {root / "DESIGN.md": main} if main else {}
    if modules and (directory := _init_entry(root, "design", directory=True)):
        for mod in modules:
            name = f"{mod}.md"
            match = _init_entry(directory, name, allow_case=mod not in VISUAL_MODULES)
            if match:
                existing[directory / name] = match
    return existing


def _same_entry(path: Path, info: os.stat_result) -> bool:
    try:
        current = path.lstat()
        return not _is_link(current) and os.path.samestat(info, current)
    except OSError:
        return False


def _discard_init_file(path: Path, info: os.stat_result) -> None:
    if _same_entry(path, info):
        path.unlink()


def _discard_init_directory(path: Path, info: os.stat_result) -> None:
    # A different writer may have claimed the directory in the meantime.
    if _same_entry(path, info) and not any(path.iterdir()):
        path.rmdir()


class _InitFile(NamedTuple):
    path: Path
    info: os.stat_result
    data: bytes

    def matches(self, path: Path) -> bool:
        try:
            return _same_entry(path, self.info) and path.read_bytes() == self.data
        except OSError:
            return False

    def check(self) -> None:
        if not self.matches(self.path) or self.path.lstat().st_nlink != 1:
            raise OSError(f"file changed during init: {self.path}")

    def move_exclusive(self, target: Path) -> None:
        from effect_starters import publish

        if any(p.name.casefold() == target.name.casefold() for p in target.parent.iterdir()):
            raise FileExistsError(f"cannot move {self.path} to occupied path: {target}")
        self.check()
        publish(self.path, target)

    def link_or_move(self, target: Path) -> bool:
        """Return True when a hard link leaves the source in place."""
        self.check()
        try:
            os.link(self.path, target, follow_symlinks=False)
            return True
        except OSError as error:
            if (error.errno not in (errno.ENOTSUP, errno.EOPNOTSUPP, errno.ENOSYS)
                    and getattr(error, "winerror", None) not in (1, 50)):
                raise
            self.move_exclusive(target)
            return False


def _stage_init(target: Path, data: bytes, cleanup: ExitStack) -> _InitFile:
    stage = target.with_name(f".{target.name}.{secrets.token_hex(12)}.tmp")
    with stage.open("xb") as stream:
        info = os.fstat(stream.fileno())
        cleanup.callback(_discard_init_file, stage, info)
        if stream.write(data) != len(data):
            raise OSError(f"short write: {target}")
        stream.flush()
        os.fsync(stream.fileno())
    return _InitFile(stage, info, data)


class _InitBackup(NamedTuple):
    original: _InitFile
    path: Path
    moved: bool = False

    def replace(self, stage: _InitFile, target: Path) -> _InitBackup:
        old = self.original.path
        if not self.original.link_or_move(self.path):
            # The original now lives only at the backup path. Never overwrite a late arrival.
            saved = self.original._replace(path=self.path)
            try:
                saved.check()
                stage.move_exclusive(target)
            except OSError:
                saved.move_exclusive(old)
                raise
            return self._replace(moved=True)

        # A hard-linked backup keeps the original readable until replacement.
        try:
            if not self.original.matches(self.path) or not self.original.matches(old):
                raise OSError(f"contract changed during init: {old}")
            if old == target or (target.exists() and old.samefile(target)):
                stage.check()
                stage.path.replace(target)
            else:
                # --force normalizes the name on case-sensitive volumes.
                stage.link_or_move(target)
                try:
                    old.unlink()
                except OSError:
                    _discard_init_file(target, stage.info)
                    raise
        except OSError:
            if _same_entry(old, self.original.info):
                _discard_init_file(self.path, self.original.info)
            raise
        return self

    def restore(self, target: Path, written: _InitFile) -> None:
        old = self.original.path
        if self.moved:
            saved = self.original._replace(path=self.path)
            saved.check()
            if written.matches(target):
                target.unlink()
                saved.move_exclusive(old)
            return
        if not self.original.matches(self.path) or not written.matches(target):
            return
        if old == target or (old.exists() and old.samefile(target)):
            self.path.replace(old)
        elif not old.exists():
            os.link(self.path, old)
            target.unlink()
            self.path.unlink()


def _undo_init(target: Path, written: _InitFile, backup: _InitBackup | None) -> None:
    # Preserve both the new occupant and the recovery copy on conflict.
    if backup:
        backup.restore(target, written)
    elif written.matches(target):
        target.unlink()


def _write_init(outputs: dict[Path, bytes], existing: dict[Path, Path], incremental: bool,
                snapshots: dict[Path, _InitFile]) -> None:
    """Publish complete siblings and undo only our own writes on failure."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f" if incremental else "%Y%m%d-%H%M%S")
    backups = {}
    for target, original in existing.items():
        if target in outputs:
            name = f"{original.name}.bak-{stamp}"
            if _init_entry(original.parent, name):
                raise ValueError(f"backup already exists: {original.parent / name}")
            backups[target] = _InitBackup(snapshots[original], original.with_name(name))

    with ExitStack() as undo:
        for target, data in outputs.items():
            backup = backups.get(target)
            if incremental and backup:
                target = backup.original.path
            if not target.parent.exists():
                target.parent.mkdir()
                undo.callback(_discard_init_directory, target.parent, target.parent.lstat())
            if _is_link(target.parent.lstat()):
                raise OSError(f"unsafe directory: {target.parent}")
            with ExitStack() as cleanup:
                stage = _stage_init(target, data, cleanup)
                if backup:
                    backup = backup.replace(stage, target)
                else:
                    stage.link_or_move(target)
                undo.callback(_undo_init, target, stage, backup)
        undo.pop_all()
    for backup in backups.values():
        print(f"backup: {backup.path}")


def _plan_additions(root: Path, modules: tuple[str, ...], existing: dict[Path, Path]) -> dict[Path, bytes]:
    import design_doc

    main = root / "DESIGN.md"
    result = design_doc.validate_design_file(existing[main], root=root, adding_visual_modules=True)
    if result["errors"]:
        raise ValueError(f"invalid DESIGN.md: {result['errors'][0]['message']}")
    original = existing[main].read_bytes()
    updated = design_doc.append_visual_mounts(original, modules)
    missing = tuple(mod for mod in modules if root / "design" / f"{mod}.md" not in existing)
    outputs = {
        root / "design" / f"{mod}.md": design_doc.render_visual_stub(mod, root.resolve().name, missing).encode("utf-8")
        for mod in missing
    }
    if updated != original:
        outputs[main] = updated
    return outputs


def _plan_creation(args: argparse.Namespace, mode: str, modules: tuple[str, ...]) -> tuple[dict[Path, bytes], list[str]]:
    import design_doc

    root = args.root
    source_entry = None
    if args.source and args.source.strip():
        try:
            source_entry = resolve(enrich(load_index()), args.source.strip())
        except LookupError:
            pass
    text, stubs, notes = design_doc.render_init_contract(
        mode=mode,
        name=(args.name or "").strip() or root.resolve().name or "Untitled Design System",
        root=root,
        source=args.source,
        source_entry=source_entry,
        modules=modules,
    )
    outputs = {root / "DESIGN.md": text.encode("utf-8")}
    outputs.update({root / "design" / f"{mod}.md": stub.encode("utf-8") for mod, stub in stubs.items()})
    return outputs, notes


def run_init(args: argparse.Namespace) -> int:
    """Create a contract or extend one in place. Validate and plan before writing."""
    import design_doc

    incremental = args.add_modules is not None
    try:
        if incremental and (args.force or any(v is not None for v in (args.modules, args.name, args.source))):
            raise ValueError("--add-modules cannot be combined with --modules, --name, --source or --force")
        mode = None if incremental else design_doc.validate_init_mode(args.mode)
        lists = args.add_modules if incremental else args.modules
        if lists and len(lists) != 1:
            raise ValueError("pass one comma-separated list of modules")
        modules = design_doc.parse_modules_arg(lists[0] if lists else None, incremental=incremental)
        existing = _init_targets(args.root, modules, incremental)
        snapshots = {path: _InitFile(path, path.lstat(), path.read_bytes()) for path in existing.values()
                     if args.force or (incremental and path.parent == args.root)}
        if incremental:
            outputs = _plan_additions(args.root, modules, existing)
            notes = [] if outputs else ["requested modules already mounted, no changes"]
        elif existing and not args.force:
            listed = ", ".join(str(p) for p in existing.values())
            print(f"error: target file(s) already exist: {listed}. "
                  "Implement from them, or rerun with --force to back them up and replace them.",
                  file=sys.stderr)
            return 3
        else:
            outputs, notes = _plan_creation(args, mode, modules)
        _write_init(outputs, existing, incremental, snapshots)
    except (ValueError, OSError, RuntimeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    for path in outputs:
        suffix = f" (mode={mode})" if mode and path.name == "DESIGN.md" else ""
        actual = existing.get(path, path) if incremental else path
        print(f"wrote: {actual}{suffix}")
    for note in notes:
        print(f"note: {note}")
    return 0


def show_seed(result: dict, fmt: str) -> int:
    import seed_palette

    failed = False
    for mode, group in (("light", result), ("dark", result["dark"])):
        group["contrast"] = seed_palette.contrast_rows(mode, group["colors"])
        for row in group["contrast"]:
            if row["status"] in ("fail", "unverified"):
                failed = True
                print(f"error: {seed_palette.format_row(row)}", file=sys.stderr)
    if fmt == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    elif fmt == "css":
        if not failed:
            print(colourway.format_seed_css(result["colors"], result["dark"]["colors"]))
    else:
        print(seed_palette.format_text(result))
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    commands = parser.add_subparsers(dest="command", required=True)

    effects = commands.add_parser(
        "effects", help="look up visual techniques or create an offline starter",
        description="Read techniques or start a work without applying a design or installing dependencies.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  %(prog)s list --format json
  %(prog)s search 偏色
  %(prog)s show ai-lights
  %(prog)s scaffold algorithmic-art --out "作品 01"

Exit 0 on success, 1 for no match, ambiguity or unavailable files,
2 for invalid usage, path or write failure, 3 for an existing target.
Starter availability describes local files only. Runtime support requires a separate check.""",
    )
    effect_actions = effects.add_subparsers(dest="action", required=True)
    for action, help_text in (
        ("list", "list all 16 techniques in source order"),
        ("search", "search by name, alias or symptom in English or Chinese"),
        ("show", "read one exact ID or unique name"),
    ):
        query = effect_actions.add_parser(action, help=help_text, allow_abbrev=False)
        if action != "list":
            query.add_argument("query", type=str.strip, metavar="ID" if action == "show" else "QUERY")
        query.add_argument("--format", choices=("text", "json"), default="text")

    starter = effect_actions.add_parser(
        "scaffold", help="copy editable files into a new directory", allow_abbrev=False,
        description="Copy an offline starter. No installs, commands or overwrites.",
    )
    starter.add_argument("id", metavar="ID", type=str.strip, help="exact ID from effects list")
    starter.add_argument("--out", required=True, action="append", metavar="DIR",
                         help="one new local directory under an existing parent")

    systems = commands.add_parser(
        "systems", help="read offline design system references",
        description="Read offline references. Use catalog IDs separately for apply.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""Examples:
  %(prog)s list
  %(prog)s search Garden
  %(prog)s search --scenario "保存失败和报表"
  %(prog)s show "IBM Carbon"
  %(prog)s compare Garden Carbon --format json

Exit 0 for success, 1 for no match, 2 for invalid or ambiguous input.""",
    )
    actions = systems.add_subparsers(dest="action", required=True)
    listing = actions.add_parser("list", help="list references")
    search = actions.add_parser("search", help="search by exact name or scenario")
    show = actions.add_parser("show", help="read a uniquely named reference")
    query = search.add_mutually_exclusive_group(required=True)
    query.add_argument("name", nargs="?")
    query.add_argument("--scenario", action="append", help="find task phrases in a Chinese or English prompt")
    show.add_argument("name")
    compare = actions.add_parser("compare", help="compare two distinct references in argument order")
    compare.add_argument("names", nargs=2, metavar="NAME")
    for action in (listing, search, show, compare):
        action.allow_abbrev = False
        action.add_argument("--format", choices=("text", "json"), default="text")

    list_cmd = commands.add_parser("list", help="list entries grouped by category")
    list_cmd.add_argument("--kind", choices=KINDS)
    list_cmd.add_argument("--category")
    list_cmd.add_argument(
        "--all", action="store_true", help="include superseded entries"
    )
    list_cmd.add_argument("--format", choices=("text", "json"), default="text")

    search_cmd = commands.add_parser(
        "search",
        help="search id, name, description, category names, theme keywords and material",
    )
    search_cmd.add_argument("query")
    search_cmd.add_argument("--kind", choices=KINDS)
    search_cmd.add_argument(
        "--all", action="store_true", help="include superseded entries"
    )
    search_cmd.add_argument("--format", choices=("text", "json"), default="text")

    show_cmd = commands.add_parser("show", help="print one entry")
    show_cmd.add_argument("id")

    apply_cmd = commands.add_parser("apply", help="write DESIGN.md into a project root")
    apply_cmd.add_argument("id")
    apply_cmd.add_argument("--root", type=Path, default=Path.cwd())
    apply_cmd.add_argument("--force", action="store_true")
    apply_cmd.add_argument(
        "--palette", help="colourway for an entry with a dial: auto, a preset, or hue:<0-359>"
    )
    apply_cmd.add_argument(
        "--prompt", help="the user's request; used to pick a colourway by content"
    )

    palette_cmd = commands.add_parser(
        "palette",
        help="preview a colourway or a standalone brand seed, with light and dark contrast tables",
        epilog="Read-only example: python design_catalog.py palette --seed '#0D9488' --format json",
    )
    source = palette_cmd.add_mutually_exclusive_group(required=True)
    source.add_argument("id", nargs="?")
    source.add_argument(
        "--seed", metavar="#RRGGBB",
        help="use a brand HEX without scanning the project; omit --palette and --prompt",
    )
    palette_cmd.add_argument("--root", type=Path, default=Path.cwd())
    palette_cmd.add_argument("--prompt")
    palette_cmd.add_argument("--palette")
    palette_cmd.add_argument("--format", choices=("text", "json", "css"), default="text")

    signals_cmd = commands.add_parser("signals", help="print project signals as JSON")
    signals_cmd.add_argument("--root", type=Path, default=Path.cwd())
    signals_cmd.add_argument("--prompt", default="")

    route_cmd = commands.add_parser("route", help="pick entries for a prompt and project")
    route_cmd.add_argument("--prompt", required=True)
    route_cmd.add_argument("--root", type=Path)
    route_cmd.add_argument("--n", type=int, default=3)
    route_cmd.add_argument("--reroll", type=int, default=0)
    route_cmd.add_argument("--kind", action="append", choices=KINDS)
    route_cmd.add_argument("--include-brands", action="store_true")
    route_cmd.add_argument("--format", choices=("text", "json"), default="text")

    validate_cmd = commands.add_parser(
        "validate",
        help="validate a project DESIGN.md contract (read-only)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Contract only:\n"
            "  python design_catalog.py validate --root . --check-color-roles --format json\n"
            "Include CSS drift and fail on warnings:\n"
            "  python design_catalog.py validate --root . --check-color-roles --check-drift --strict --format json\n"
            "Add --check-visual-modules to inspect mounted visual contracts.\n"
            "These checks cannot verify rendered UI, GPU support or asset rights."
        ),
    )
    validate_cmd.add_argument("--design", type=Path, help="path to DESIGN.md")
    validate_cmd.add_argument("--root", type=Path, help="project root directory")
    validate_cmd.add_argument(
        "--check-drift",
        action="store_true",
        help="compare frontmatter tokens against project CSS custom properties",
    )
    validate_cmd.add_argument(
        "--check-color-roles",
        action="store_true",
        help="report contrast and missing evidence by declared colour role, state and mode",
    )
    validate_cmd.add_argument(
        "--check-visual-modules",
        action="store_true",
        help="check versioned effects, shaders and scenes, typed references and fallbacks",
    )
    validate_cmd.add_argument(
        "--strict",
        action="store_true",
        help="escalate WARN diagnostics to ERROR (exit 1)",
    )
    validate_cmd.add_argument("--format", choices=("text", "json"), default="text")

    init_cmd = commands.add_parser(
        "init",
        help="create a DESIGN.md contract (1+8) or add visual modules to an existing contract",
        allow_abbrev=False,
    )
    action = init_cmd.add_mutually_exclusive_group(required=True)
    action.add_argument(
        "--mode",
        help="initialization mode: scratch, adapt, or capture",
    )
    action.add_argument(
        "--add-modules", metavar="LIST", action="append",
        help="extend an existing DESIGN.md with effects,shaders,scenes (comma-separated). "
             "Pass one list. Only --root may accompany this option. "
             "Preserve existing modules and back up a changed main file.",
    )
    init_cmd.add_argument("--root", type=Path, default=Path.cwd())
    init_cmd.add_argument("--name", help="design system display name")
    init_cmd.add_argument(
        "--source",
        help="reference catalog ID/slug or free-text description (for adapt mode)",
    )
    init_cmd.add_argument(
        "--modules", action="append",
        help="create comma-separated Companion Modules (routes, components, icons, motion, "
             "interaction, effects, shaders, scenes). Pass one list.",
    )
    init_cmd.add_argument("--force", action="store_true", help="back up and replace targets in creation mode")

    args = parser.parse_args(argv)
    if args.command == "effects":
        import effect_references

        if getattr(args, "query", None) == "" or getattr(args, "id", None) == "":
            effects.error("expected a non-empty name, symptom or ID")
        if args.action == "scaffold" and len(args.out) != 1:
            starter.error("specify exactly one --out directory")
        return effect_references.run(args)
    if args.command == "systems":
        import system_references

        try:
            catalog = system_catalog_ids()
        except (OSError, ValueError) as exc:
            print(f"systems: assets/catalog/index.json: {exc}", file=sys.stderr)
            return 2
        return system_references.run(args, catalog)
    if args.command == "validate":
        return run_validate(args)
    if args.command == "init":
        return run_init(args)
    if args.command == "palette" and args.seed is not None:
        import seed_palette

        if args.palette is not None or args.prompt is not None:
            palette_cmd.error("--seed cannot be combined with --palette or --prompt")
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", args.seed):
            palette_cmd.error("--seed requires exactly #RRGGBB")
        return show_seed(seed_palette.generate(args.seed.upper()), args.format)

    index = load_index()
    items = enrich(index)

    if args.command == "signals":
        if not args.root.is_dir():
            print(f"error: --root is not a directory: {args.root}", file=sys.stderr)
            return 2
        result = collect_signals(args.root)
        if args.prompt:
            genre, hits = infer_genre(args.prompt, project_text(result), result["dependency_hints"])
            result["prompt"] = {"text": args.prompt, "genre": genre, "genre_hits": hits}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    if args.command == "route":
        if args.n < 1 or args.reroll < 0:
            print("error: --n must be at least 1 and --reroll at least 0", file=sys.stderr)
            return 2
        if args.root is not None and not args.root.is_dir():
            print(f"error: --root is not a directory: {args.root}", file=sys.stderr)
            return 2
        kinds = tuple(k for k in (args.kind or ROUTABLE_KINDS) if k != "brand") or None
        brands = args.include_brands or "brand" in (args.kind or [])
        if args.kind and kinds is None:
            kinds = ()
        signals = collect_signals(args.root) if args.root is not None else None
        try:
            overlay = load_overlay()
        except (OSError, ValueError) as error:
            print(f"error: cannot read overlays/routing.json: {error}", file=sys.stderr)
            return 2
        result = route(
            items, overlay, prompt=args.prompt, signals=signals, n=args.n,
            reroll=args.reroll, kinds=kinds, include_brands=brands,
        )
        if not result["picks"]:
            print(
                f"error: nothing routable (reroll {args.reroll}, kinds {list(kinds or []) or 'brand'}); "
                "lower --reroll or widen --kind",
                file=sys.stderr,
            )
            return 1
        if args.format == "json":
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(format_route(result, str(args.root) if args.root else "<project-root>"))
        return 0

    if args.command == "list":
        if args.category and args.category not in {
            c["id"] for c in index["categories"]
        }:
            known = ", ".join(c["id"] for c in index["categories"])
            print(
                f"error: unknown category '{args.category}'. Known: {known}",
                file=sys.stderr,
            )
            return 2
        selected = [
            item
            for item in visible(items, args.all)
            if (not args.kind or item["kind"] == args.kind)
            and (not args.category or item["category"] == args.category)
        ]
        emit(index, selected, args.format)
        return 0

    if args.command == "search":
        query = args.query.casefold()
        selected = [
            item
            for item in visible(items, args.all)
            if (not args.kind or item["kind"] == args.kind)
            and any(query in field.casefold() for field in search_text(item))
        ]
        if not selected:
            print(
                f"no entries match '{args.query}'; try a broader word or run list",
                file=sys.stderr,
            )
            return 1
        emit(index, selected, args.format)
        return 0

    try:
        entry = resolve(items, args.id)
    except LookupError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    note_superseded(entry)
    if args.command == "show":
        sys.stdout.write((CATALOG / entry["path"]).read_text(encoding="utf-8"))
        return 0
    spec, code = colourway_spec(entry, args)
    if code:
        return code
    if args.command == "palette":
        return show_colourway(entry, spec, args)
    return apply(
        index, entry, args.root, args.force,
        spec=spec, override=args.palette, prompt=args.prompt or "",
    )


if __name__ == "__main__":
    sys.exit(main())
