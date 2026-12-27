#!/usr/bin/env python3
"""Colourway dial for catalog entries that ship palette data.

Palette data lives in assets/catalog/overlays/palettes.json, keyed by entry id.
This module is pure: colour math, WCAG contrast gates, preset choice, hue
derivation, and DESIGN.md rendering. It never reads or writes project files;
design_catalog.py passes in the project signals and does the I/O.

A colourway always pairs light and dark groups (plus OLED Pure Black and opaque
fallback groups for ``native-glass``); all active groups are chosen, gated, and
rendered together. Four palette models are supported via the entry's optional
``model`` field:
- ``airy-glass`` (default when omitted): translucent glass over a graded field
  with three radial blobs and nine roles per mode; supports presets and
  ``hue:<0-359>`` derivation.
- ``semantic-ink`` (curated-only): three opaque paper/ink grounds (``canvas``,
  ``surface``, ``surface-raised``) and eight semantic ink families (33 roles
  per mode); renders strictly by ``(mode, role)`` without hex substitution.
- ``native-glass``: cross-platform native desktop glass with 17 canonical roles
  across six gated groups (Light/Dark translucent-reference, OLED Pure Black at
  ``#000000`` with ``alpha == 1.0``, and three opaque fallback groups at
  ``alpha == 1.0``); supports curated presets and ``hue:<0-359>`` derivation.
- ``air-bloom`` (curated-only): soft-mist three-stop atmospheric bloom gradient
  over a protective translucent/opaque sheet floor with 15 canonical roles per
  mode (34 automated WCAG 2.2 AA gates across Light and Dark); renders strictly
  by ``(mode, role)`` without hex substitution.

Contrast method: for ``airy-glass``, every layer is mixed over the one below
per sRGB channel with 8-bit rounding before WCAG 2.x relative luminance (eight
field backgrounds, translucent paper, dark overlays, and worst-case rows). For
``semantic-ink``, solid surfaces, washes, fills, text, and ``on-accent`` pairs
are checked directly with unrounded WCAG 2.x ratios. For ``native-glass``,
translucent washes are composited over their light (``#F3F3F3``) / dark
(``#202020``) reference bases while OLED and opaque groups enforce ``alpha == 1.0``
before checking WCAG 2.2 AA contrast.
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "assets" / "catalog"
PALETTES = CATALOG / "overlays" / "palettes.json"
MODEL_AIRY_GLASS = "airy-glass"
MODEL_SEMANTIC_INK = "semantic-ink"
MODEL_NATIVE_GLASS = "native-glass"
MODEL_AIR_BLOOM = "air-bloom"
MODELS = (MODEL_AIRY_GLASS, MODEL_SEMANTIC_INK, MODEL_NATIVE_GLASS, MODEL_AIR_BLOOM)
CURATED_ONLY_MODELS = (MODEL_SEMANTIC_INK, MODEL_AIR_BLOOM)
WHITE = "#FFFFFF"
BLOBS = ("blob-start", "blob-end", "blob-mid")
ROLES = ("field-start", "field-end", *BLOBS, "input", "input-wash", "output", "output-wash")
AIR_BLOOM_STOPS = ("bloom-start", "bloom-mid", "bloom-core")
AIR_BLOOM_PRESET_ROLES = (*AIR_BLOOM_STOPS, "accent-fill", "accent-text", "accent-wash")
AIR_BLOOM_ROLES = (
    "canvas",
    *AIR_BLOOM_STOPS,
    "surface",
    "surface-solid",
    "surface-muted",
    "border-subtle",
    "control-edge",
    "ink",
    "muted",
    "on-accent",
    "accent-fill",
    "accent-text",
    "accent-wash",
)
NATIVE_GLASS_ROLES = (
    "window-bg",
    "content-bg",
    "tile-bg",
    "card-bg",
    "bar-bg",
    "hover",
    "pressed",
    "selection",
    "border",
    "divider",
    "control-edge",
    "ink",
    "muted",
    "accent",
    "accent-text",
    "on-accent",
    "danger",
)
NATIVE_GLASS_SURFACE_LABELS = (
    ("window-bg", "窗口参考底"),
    ("content-bg", "内容画布"),
    ("tile-bg", "瓷砖/入口面"),
    ("card-bg", "设置卡片面"),
    ("bar-bg", "顶栏/命令栏"),
    ("hover", "悬停态"),
    ("pressed", "按压态"),
    ("selection", "选中态"),
)
NATIVE_GLASS_BASES = {
    "light": "#F3F3F3",
    "dark": "#202020",
    "oled": "#000000",
}
NATIVE_GLASS_OPAQUE_OVERRIDE_ROLES = (
    "window-bg",
    "content-bg",
    "tile-bg",
    "card-bg",
    "bar-bg",
    "hover",
    "pressed",
    "selection",
    "border",
    "divider",
    "control-edge",
)
SEMANTIC_SURFACES = ("canvas", "surface", "surface-raised")
SEMANTIC_SURFACE_LABELS = (
    ("canvas", "主底"),
    ("surface", "卡片/侧栏底"),
    ("surface-raised", "悬浮/浮层底"),
)
SEMANTIC_FAMILIES = (
    "accent",
    "danger",
    "warning",
    "success",
    "info",
    "code",
    "syntax",
    "series",
)
SEMANTIC_FAMILY_LABELS = {
    "accent": "主强调",
    "danger": "报错/危险",
    "warning": "警告",
    "success": "成功",
    "info": "信息/链接",
    "code": "代码/标签",
    "syntax": "语法/常量",
    "series": "辅助序列",
}
SEMANTIC_NEUTRAL_ROLES = (
    "canvas",
    "surface",
    "surface-raised",
    "border-subtle",
    "subtle",
    "control-edge",
    "muted",
    "ink",
    "on-accent",
)
SEMANTIC_INK_ROLES = (
    *SEMANTIC_NEUTRAL_ROLES,
    *(f"{fam}-{part}" for fam in SEMANTIC_FAMILIES for part in ("fill", "text", "wash")),
)
AI_SLOP_DEFAULTS = (
    ("#FFFFFF", "canvas", "light", "亮色主底（替纯白底）"),
    ("#0F172A", "canvas-dark", "dark", "暗色主底（替蓝黑模板底）"),
    ("#6366F1", "accent", "both", "主强调（替紫蓝模板主色）"),
    ("#EF4444", "danger", "both", "报错/危险（替霓虹红）"),
    ("#FACC15", "warning", "both", "警告（替刺眼黄）"),
    ("#22C55E", "success", "both", "成功（替荧光绿）"),
    ("#3B82F6", "info", "both", "信息/链接（替默认蓝）"),
    ("#06B6D4", "code", "both", "代码/标签（替霓虹青）"),
    ("#A855F7", "syntax", "both", "语法/常量（替霓虹紫）"),
    ("#EC4899", "series", "both", "辅助序列（替霓虹粉）"),
)
TEXT_MIN = 4.5
EDGE_MIN = 3.0
PROJECT_WEIGHT = 0.5
MAX_SKIP_NOTES = 3

# Derivation template (OKLCH lightness, chroma), modelled on the mint preset.
FIELD_START = (0.96, 0.020)
FIELD_END = (0.94, 0.025)
FIELD_MAX_C = 0.03
BLOB_START = (0.92, 0.038)
BLOB_END = (0.895, 0.041)
BLOB_MID = (0.93, 0.025)
WASH = (0.965, 0.020)
ACCENT = (0.52, 0.12)
ACCENT_MIN_L = 0.30
ACCENT_MIN_C = 0.04
STEP_L = 0.005
STEP_C = 0.02

# Dark derivation template (OKLCH lightness, chroma), modelled on the dark group of
# the mint preset. The lightness order is reversed: the field is the darkest layer,
# a blob is a little lighter than it, and an accent is light enough to be text.
DARK_FIELD_START = (0.213, 0.019)
DARK_FIELD_END = (0.217, 0.039)
DARK_BLOB_START = (0.284, 0.038)
DARK_BLOB_END = (0.294, 0.076)
DARK_BLOB_MID = (0.258, 0.039)
DARK_WASH = (0.31, 0.035)
DARK_ACCENT = (0.79, 0.125)


def load_palettes(path: Path | None = None) -> dict:
    return json.loads((path or PALETTES).read_text(encoding="utf-8"))


def spec_for(entry_id: str, path: Path | None = None) -> dict | None:
    """Palette data for one entry, or None when the entry has no colourway dial."""
    return load_palettes(path).get(entry_id)


def model_of(spec: dict) -> str:
    """Return the colourway engine model for a spec (defaults to 'airy-glass')."""
    model = spec.get("model", MODEL_AIRY_GLASS)
    if model not in MODELS:
        raise ValueError(f"unsupported palette model {model!r}; expected {', '.join(MODELS)}")
    return model


# --- colour math -------------------------------------------------------------


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    h = value.strip().lstrip("#")
    if len(h) in (3, 4):
        h = "".join(c * 2 for c in h[:3])
    if not re.fullmatch(r"[0-9a-fA-F]{6}([0-9a-fA-F]{2})?", h):
        raise ValueError(f"not a hex colour: {value}")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(rgb: tuple[int, int, int]) -> str:
    return "#" + "".join(f"{max(0, min(255, int(c))):02X}" for c in rgb)


def _to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _to_gamma(c: float) -> float:
    return 12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055


def srgb_to_oklch(r: float, g: float, b: float) -> tuple[float, float, float]:
    """sRGB channels 0-1 to OKLCH (L 0-1, C, H degrees)."""
    r, g, b = _to_linear(r), _to_linear(g), _to_linear(b)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (max(v, 0.0) ** (1 / 3) for v in (l, m, s))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    A = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    B = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L, math.hypot(A, B), (math.degrees(math.atan2(B, A)) + 360) % 360


def hex_to_oklch(value: str) -> tuple[float, float, float]:
    return srgb_to_oklch(*(c / 255 for c in hex_to_rgb(value)))


def oklch_to_srgb(L: float, C: float, H: float) -> tuple[float, float, float]:
    """OKLCH to sRGB channels 0-1. May fall outside [0, 1] when out of gamut."""
    a = C * math.cos(math.radians(H))
    b = C * math.sin(math.radians(H))
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bl = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s

    def gamma(c: float) -> float:
        return _to_gamma(c) if c >= 0 else -_to_gamma(-c)

    return gamma(r), gamma(g), gamma(bl)


def _in_gamut(rgb: tuple[float, float, float]) -> bool:
    return all(-1e-6 <= c <= 1 + 1e-6 for c in rgb)


def oklch_to_hex(L: float, C: float, H: float) -> str:
    """Convert to hex; outside sRGB, lower chroma until the colour fits."""
    rgb = oklch_to_srgb(L, C, H)
    if not _in_gamut(rgb):
        lo, hi = 0.0, C
        for _ in range(30):
            mid = (lo + hi) / 2
            if _in_gamut(oklch_to_srgb(L, mid, H)):
                lo = mid
            else:
                hi = mid
        rgb = oklch_to_srgb(L, lo, H)
    return rgb_to_hex(tuple(math.floor(max(0.0, min(1.0, c)) * 255 + 0.5) for c in rgb))


def luminance(value: str) -> float:
    r, g, b = (_to_linear(c / 255) for c in hex_to_rgb(value))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg: str, bg: str) -> float:
    a, b = luminance(fg), luminance(bg)
    return (max(a, b) + 0.05) / (min(a, b) + 0.05)


def over(fg: str, bg: str, alpha: float) -> str:
    """fg at alpha over bg, per sRGB channel, rounded to 8 bits."""
    top, base = hex_to_rgb(fg), hex_to_rgb(bg)
    return rgb_to_hex(
        tuple(math.floor(alpha * t + (1 - alpha) * b + 0.5) for t, b in zip(top, base))
    )


RGBA_RE = re.compile(
    r"rgba?\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})(?:\s*,\s*([0-9]*\.?[0-9]+))?\s*\)",
    re.I,
)


def _parse_color_rgba(value: str) -> tuple[str, float]:
    """Parse '#RRGGBB', '#RRGGBBAA', or 'rgba(r,g,b,a)' into (uppercase '#RRGGBB', alpha)."""
    raw = value.strip()
    m = RGBA_RE.fullmatch(raw)
    if m:
        r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if not all(0 <= c <= 255 for c in (r, g, b)):
            raise ValueError(f"RGB channel out of range: {value}")
        alpha = float(m.group(4)) if m.group(4) is not None else 1.0
        if not 0.0 <= alpha <= 1.0:
            raise ValueError(f"alpha out of range: {value}")
        return rgb_to_hex((r, g, b)), alpha
    h = raw.lstrip("#")
    if len(h) == 6 and re.fullmatch(r"[0-9a-fA-F]{6}", h):
        return f"#{h.upper()}", 1.0
    if len(h) == 8 and re.fullmatch(r"[0-9a-fA-F]{8}", h):
        return f"#{h[:6].upper()}", int(h[6:8], 16) / 255.0
    raise ValueError(f"unsupported colour value: {value}")


def _composite_over(value: str, base_hex: str) -> str:
    """Composite a solid or translucent colour over an opaque #RRGGBB base."""
    rgb_hex, alpha = _parse_color_rgba(value)
    if alpha >= 1.0:
        return rgb_hex
    return over(rgb_hex, base_hex, alpha)


def _opaque_from_native_glass(colors: dict, base_hex: str) -> dict:
    """Pre-composite every native-glass token over its opaque reference ground (alpha == 1.0)."""
    content_base = _composite_over(colors["content-bg"], base_hex)
    out: dict[str, str] = {}
    for role in NATIVE_GLASS_ROLES:
        if role == "selection":
            out[role] = _composite_over(colors[role], content_base)
        else:
            out[role] = _composite_over(colors[role], base_hex)
    return out


def _build_native_glass_groups(
    spec: dict,
    *,
    light_accent: str,
    light_accent_text: str,
    dark_accent: str,
    dark_accent_text: str,
) -> dict:
    """Assemble all six native-glass colour groups from fixed neutrals and accents."""
    fixed = spec["fixed"]
    light_base = fixed["light"]
    dark_base = fixed["dark"]
    oled_base = fixed["oled"]

    light_colors = {
        **light_base,
        "selection": _rgba_css(light_accent, float(fixed.get("selection-alpha-light", 0.12))),
        "accent": light_accent.upper(),
        "accent-text": light_accent_text.upper(),
    }
    dark_colors = {
        **dark_base,
        "selection": _rgba_css(dark_accent, float(fixed.get("selection-alpha-dark", 0.18))),
        "accent": dark_accent.upper(),
        "accent-text": dark_accent_text.upper(),
    }
    oled_colors = {
        **oled_base,
        "selection": over(dark_accent.upper(), oled_base["content-bg"], float(fixed.get("selection-alpha-dark", 0.18))),
        "accent": dark_accent.upper(),
        "accent-text": dark_accent_text.upper(),
    }
    light_ordered = {role: light_colors[role] for role in NATIVE_GLASS_ROLES}
    dark_ordered = {role: dark_colors[role] for role in NATIVE_GLASS_ROLES}
    oled_ordered = {role: oled_colors[role] for role in NATIVE_GLASS_ROLES}
    opaque = {
        "light": _opaque_from_native_glass(light_ordered, NATIVE_GLASS_BASES["light"]),
        "dark": _opaque_from_native_glass(dark_ordered, NATIVE_GLASS_BASES["dark"]),
        "oled": _opaque_from_native_glass(oled_ordered, NATIVE_GLASS_BASES["oled"]),
    }
    return {
        "colors": light_ordered,
        "dark": dark_ordered,
        "oled": oled_ordered,
        "opaque": opaque,
    }


def hue_distance(a: float, b: float) -> float:
    d = abs(a - b) % 360
    return min(d, 360 - d)


def in_reserved(hue: float, reserved: list[list[float]]) -> bool:
    """True inside any [lo, hi] band. A band with lo > hi wraps through 0."""
    h = hue % 360
    return any(
        lo <= h <= hi if lo <= hi else (h >= lo or h <= hi) for lo, hi in reserved
    )


# --- gates -------------------------------------------------------------------


def backgrounds(colors: dict, fixed: dict) -> list[tuple[str, str]]:
    """Every field colour that paper or text can meet, as (hex, label).

    The two bare field ends come first, then each blob at blob-alpha over each end.
    """
    alpha = float(fixed["blob-alpha"])
    ends = (colors["field-start"], colors["field-end"])
    out = [(end, f"`{end}`") for end in ends]
    for role in BLOBS:
        out.extend(
            (over(colors[role], end, alpha), f"`{colors[role]}` {alpha:.2f} 叠 `{end}`")
            for end in ends
        )
    return out


def _on(label: str) -> str:
    """A background label as the lower layer of another mix."""
    return f"({label})" if " 叠 " in label else label


def _worst(fg: str, surfaces: list[tuple[str, str]]) -> tuple[str, str]:
    """The (hex, label) surface on which fg has the lowest contrast."""
    return min(surfaces, key=lambda surface: contrast(fg, surface[0]))


def _layer(value: dict) -> tuple[str, float]:
    return value["color"], float(value["alpha"])


def _material(fixed: dict, theme: str) -> dict:
    """The fixed values of one group in one shape: a surface is a (colour, alpha) pair.

    Light paper is white at an alpha. Dark paper and overlays are their own colour
    at their own alpha; white at any alpha would be lighter than the text on it.
    """
    if theme == "light":
        return {
            "ink": fixed["ink"],
            "muted": fixed["muted"],
            "sheet": (WHITE, float(fixed["sheet-alpha"])),
            "control-edge": _layer(fixed["control-edge"]),
        }
    if theme == "dark":
        dark = fixed["dark"]
        return {
            "ink": dark["ink"],
            "muted": dark["muted"],
            "sheet": _layer(dark["sheet"]),
            "overlay": _layer(dark["overlay"]),
            "sheet-edge": _layer(dark["sheet-edge"]),
            "control-edge": _layer(dark["control-edge"]),
        }
    raise ValueError(f"theme must be light or dark; got {theme!r}")


def _name(color: str) -> str:
    """A colour as the upper layer of a mix. White is spelled out, the rest are hex."""
    return "白" if color.upper() == WHITE else f"`{color}`"


def _semantic_ink_gates(colors: dict, theme: str) -> list[dict]:
    """Contrast matrix for opaque dual-mode semantic-ink colourways (73 gated + 6 reported)."""
    if theme not in ("light", "dark"):
        raise ValueError(f"theme must be light or dark; got {theme!r}")

    def tick(value: str) -> str:
        return f"`{value}`"

    rows: list[tuple[str, str, str, float | None, str]] = []
    for surf, surf_zh in SEMANTIC_SURFACE_LABELS:
        rows.append((f"ink-{surf}", colors["ink"], colors[surf], TEXT_MIN, f"正文/标题,{surf_zh}"))
    for surf, surf_zh in SEMANTIC_SURFACE_LABELS:
        rows.append(
            (f"muted-{surf}", colors["muted"], colors[surf], TEXT_MIN, f"次要文字与启用占位字,{surf_zh}")
        )
    for surf, surf_zh in SEMANTIC_SURFACE_LABELS:
        rows.append(
            (f"control-edge-{surf}", colors["control-edge"], colors[surf], EDGE_MIN, f"表单控件边界,{surf_zh}")
        )
    for surf, surf_zh in SEMANTIC_SURFACE_LABELS:
        rows.append(
            (
                f"border-subtle-{surf}",
                colors["border-subtle"],
                colors[surf],
                None,
                f"装饰分割线,只报告,不可作控件边界,{surf_zh}",
            )
        )
    for surf, surf_zh in SEMANTIC_SURFACE_LABELS:
        rows.append(
            (
                f"subtle-{surf}",
                colors["subtle"],
                colors[surf],
                None,
                f"禁用态与纯装饰,只报告,禁止用于启用占位字,{surf_zh}",
            )
        )
    on_accent = colors["on-accent"]
    for fam in SEMANTIC_FAMILIES:
        label = SEMANTIC_FAMILY_LABELS[fam]
        fill_hex = colors[f"{fam}-fill"]
        text_hex = colors[f"{fam}-text"]
        wash_hex = colors[f"{fam}-wash"]
        for surf, surf_zh in SEMANTIC_SURFACE_LABELS:
            rows.append(
                (f"{fam}-fill-{surf}", fill_hex, colors[surf], EDGE_MIN, f"{label}填充/图标/聚焦环,{surf_zh}")
            )
        rows.append((f"on-accent-{fam}-fill", on_accent, fill_hex, TEXT_MIN, f"{label}按钮前景字"))
        for surf, surf_zh in SEMANTIC_SURFACE_LABELS:
            rows.append(
                (f"{fam}-text-{surf}", text_hex, colors[surf], TEXT_MIN, f"{label}正文小字/标签,{surf_zh}")
            )
        rows.append((f"{fam}-text-wash", text_hex, wash_hex, TEXT_MIN, f"{label}洗色底上的小字"))

    out = []
    for gate_id, fg, bg, minimum, use in rows:
        ratio = contrast(fg, bg)
        out.append(
            {
                "id": gate_id,
                "fg": fg,
                "bg": bg,
                "fg_label": tick(fg),
                "bg_label": tick(bg),
                "ratio": round(ratio, 2),
                "min": minimum,
                "pass": None if minimum is None else ratio >= minimum,
                "use": use,
            }
        )
    return out


def _native_glass_gates(
    colors: dict, theme: str, *, surface_mode: str = "translucent"
) -> list[dict]:
    """Contrast matrix for one native-glass group ({light,dark,oled} x {translucent,opaque})."""
    if theme not in NATIVE_GLASS_BASES:
        raise ValueError(f"theme must be light, dark, or oled; got {theme!r}")
    if surface_mode not in ("translucent", "opaque"):
        raise ValueError(f"surface_mode must be translucent or opaque; got {surface_mode!r}")

    def tick(value: str) -> str:
        return f"`{value}`"

    base_hex = NATIVE_GLASS_BASES[theme]
    out: list[dict] = []
    if surface_mode == "opaque" or theme == "oled":
        for role in NATIVE_GLASS_ROLES:
            _, alpha = _parse_color_rgba(colors[role])
            if alpha < 1.0:
                out.append(
                    {
                        "id": f"alpha-opaque-{role}",
                        "fg": colors[role],
                        "bg": base_hex,
                        "fg_label": tick(colors[role]),
                        "bg_label": tick(base_hex),
                        "ratio": round(alpha, 2),
                        "min": 1.0,
                        "pass": False,
                        "use": f"不透明回退/OLED 纯黑强制 alpha==1.0 ({role})",
                    }
                )

    surf_bg: dict[str, str] = {}
    content_hex = _composite_over(colors["content-bg"], base_hex)
    for surf, _ in NATIVE_GLASS_SURFACE_LABELS:
        if surf == "selection" and surface_mode == "translucent":
            surf_bg[surf] = _composite_over(colors[surf], content_hex)
        else:
            surf_bg[surf] = _composite_over(colors[surf], base_hex)

    ink = _composite_over(colors["ink"], base_hex)
    muted = _composite_over(colors["muted"], base_hex)
    accent = _composite_over(colors["accent"], base_hex)
    accent_text = _composite_over(colors["accent-text"], base_hex)
    on_accent = _composite_over(colors["on-accent"], base_hex)
    danger = _composite_over(colors["danger"], base_hex)

    rows: list[tuple[str, str, str, float | None, str]] = []
    for surf, surf_zh in NATIVE_GLASS_SURFACE_LABELS:
        rows.append((f"ink-{surf}", ink, surf_bg[surf], TEXT_MIN, f"正文/标题,{surf_zh}"))
    for surf, surf_zh in NATIVE_GLASS_SURFACE_LABELS:
        rows.append((f"muted-{surf}", muted, surf_bg[surf], TEXT_MIN, f"次要文字,{surf_zh}"))
    for surf, surf_zh in NATIVE_GLASS_SURFACE_LABELS:
        rows.append((f"accent-text-{surf}", accent_text, surf_bg[surf], TEXT_MIN, f"强调链接/文字,{surf_zh}"))
    rows.append(("on-accent-accent", on_accent, accent, TEXT_MIN, "主按钮/强调块前景字"))
    for surf, surf_zh in NATIVE_GLASS_SURFACE_LABELS[:5]:
        rows.append((f"danger-{surf}", danger, surf_bg[surf], TEXT_MIN, f"危险/报错文字,{surf_zh}"))
    for surf, surf_zh in NATIVE_GLASS_SURFACE_LABELS[:7]:
        edge_hex = _composite_over(colors["control-edge"], surf_bg[surf])
        rows.append((f"control-edge-{surf}", edge_hex, surf_bg[surf], EDGE_MIN, f"控件边界,{surf_zh}"))
    for surf, surf_zh in NATIVE_GLASS_SURFACE_LABELS[:5]:
        rows.append((f"accent-focus-{surf}", accent, surf_bg[surf], EDGE_MIN, f"焦点环/选中指示,{surf_zh}"))
    for role, label_zh in (("border", "装饰边框"), ("divider", "装饰分割线")):
        for surf, surf_zh in (("window-bg", "窗口参考底"), ("card-bg", "设置卡片面")):
            line_hex = _composite_over(colors[role], surf_bg[surf])
            rows.append((f"{role}-{surf}", line_hex, surf_bg[surf], None, f"{label_zh},只报告,{surf_zh}"))

    for gate_id, fg, bg, minimum, use in rows:
        ratio = contrast(fg, bg)
        out.append(
            {
                "id": gate_id,
                "fg": fg,
                "bg": bg,
                "fg_label": tick(fg),
                "bg_label": tick(bg),
                "ratio": round(ratio, 2),
                "min": minimum,
                "pass": None if minimum is None else ratio >= minimum,
                "use": use,
            }
        )
    return out


def _air_bloom_gates(colors: dict, theme: str) -> list[dict]:
    """Contrast matrix for one air-bloom group (17 gated + 2 reported pairs)."""
    if theme not in ("light", "dark"):
        raise ValueError(f"theme must be light or dark; got {theme!r}")

    def tick(value: str) -> str:
        return f"`{value}`"

    canvas = colors["canvas"]
    solid = colors["surface-solid"]
    ink = colors["ink"]
    muted = colors["muted"]
    on_accent = colors["on-accent"]
    accent_fill = colors["accent-fill"]
    accent_text = colors["accent-text"]
    accent_wash = colors["accent-wash"]

    bloom_bgs: list[tuple[str, str]] = [
        (canvas, tick(canvas)),
        *((colors[role], f"{tick(colors[role])} ({role})") for role in AIR_BLOOM_STOPS),
    ]
    raw_blooms: list[tuple[str, str]] = [
        (colors[role], f"{tick(colors[role])} ({role})") for role in AIR_BLOOM_STOPS
    ]
    surf_hex, surf_alpha = _parse_color_rgba(colors["surface"])
    sheets: list[tuple[str, str]] = [
        (
            over(surf_hex, bg, surf_alpha) if surf_alpha < 1.0 else surf_hex,
            f"{_name(surf_hex)} {surf_alpha:.2f} 叠 {label}",
        )
        for bg, label in bloom_bgs
    ]
    sm_hex, sm_alpha = _parse_color_rgba(colors["surface-muted"])
    muted_surfs: list[tuple[str, str]] = [
        (
            over(sm_hex, sh, sm_alpha) if sm_alpha < 1.0 else sm_hex,
            f"{tick(sm_hex)} {sm_alpha:.2f} 叠 ({label})",
        )
        for sh, label in sheets
    ]
    edge_hex, edge_alpha = _parse_color_rgba(colors["control-edge"])

    def weakest_edge(surfaces: list[tuple[str, str]]) -> tuple[str, tuple[str, str]]:
        return min(
            (
                (over(edge_hex, sh, edge_alpha) if edge_alpha < 1.0 else edge_hex, (sh, label))
                for sh, label in surfaces
            ),
            key=lambda pair: contrast(pair[0], pair[1][0]),
        )

    edge_solid_fg = over(edge_hex, solid, edge_alpha) if edge_alpha < 1.0 else edge_hex
    edge_worst_fg, edge_worst_bg = weakest_edge(sheets)
    border_fg = _composite_over(colors["border-subtle"], solid)
    ink_bloom_worst = _worst(ink, raw_blooms)
    bloom_verdict = (
        "本色板可以"
        if contrast(ink, ink_bloom_worst[0]) >= TEXT_MIN
        else "本色板不可，正文须经保护托板"
    )

    fg_labels = {
        "control-edge-surface-solid": f"{_name(edge_hex)} {edge_alpha:.2f} 叠不透明托板",
        "control-edge-surface-worst": f"{_name(edge_hex)} {edge_alpha:.2f} 叠保护托板",
    }
    rows: list[tuple[str, str, tuple[str, str], float | None, str]] = [
        ("ink-canvas", ink, (canvas, tick(canvas)), TEXT_MIN, "正文/标题,纯画布底"),
        ("ink-surface-solid", ink, (solid, tick(solid)), TEXT_MIN, "正文/标题,不透明回退托板"),
        ("ink-surface-worst", ink, _worst(ink, sheets), TEXT_MIN, "正文/标题,最差保护托板"),
        ("ink-surface-muted-worst", ink, _worst(ink, muted_surfs), TEXT_MIN, "正文/标题,最差次级凹槽"),
        ("muted-canvas", muted, (canvas, tick(canvas)), TEXT_MIN, "次要文字,纯画布底"),
        ("muted-surface-solid", muted, (solid, tick(solid)), TEXT_MIN, "次要文字,不透明回退托板"),
        ("muted-surface-worst", muted, _worst(muted, sheets), TEXT_MIN, "次要文字,最差保护托板"),
        ("muted-surface-muted-worst", muted, _worst(muted, muted_surfs), TEXT_MIN, "次要文字,最差次级凹槽"),
        ("control-edge-surface-solid", edge_solid_fg, (solid, tick(solid)), EDGE_MIN, "表单控件边界,不透明回退托板"),
        ("control-edge-surface-worst", edge_worst_fg, edge_worst_bg, EDGE_MIN, "表单控件边界,最差保护托板"),
        ("accent-fill-surface-solid", accent_fill, (solid, tick(solid)), EDGE_MIN, "主强调填充/聚焦环,不透明回退托板"),
        ("accent-fill-surface-worst", accent_fill, _worst(accent_fill, sheets), EDGE_MIN, "主强调填充/聚焦环,最差保护托板"),
        ("on-accent-accent-fill", on_accent, (accent_fill, tick(accent_fill)), TEXT_MIN, "主按钮/强调块前景字"),
        ("accent-text-surface-solid", accent_text, (solid, tick(solid)), TEXT_MIN, "主强调正文/链接,不透明回退托板"),
        ("accent-text-surface-worst", accent_text, _worst(accent_text, sheets), TEXT_MIN, "主强调正文/链接,最差保护托板"),
        ("accent-text-wash", accent_text, (accent_wash, tick(accent_wash)), TEXT_MIN, "主强调洗色标签正文"),
        ("ink-accent-wash", ink, (accent_wash, tick(accent_wash)), TEXT_MIN, "洗色底上的中性正文"),
        ("ink-bloom-worst", ink, ink_bloom_worst, None, f"正文直压原雾核,只报告,{bloom_verdict}"),
        ("border-subtle-surface", border_fg, (solid, tick(solid)), None, "装饰发丝线,只报告,不可作控件边界"),
    ]
    out: list[dict] = []
    for gate_id, fg, (bg, bg_label), minimum, use in rows:
        ratio = contrast(fg, bg)
        out.append(
            {
                "id": gate_id,
                "fg": fg,
                "bg": bg,
                "fg_label": fg_labels.get(gate_id, tick(fg)),
                "bg_label": bg_label,
                "ratio": round(ratio, 2),
                "min": minimum,
                "pass": None if minimum is None else ratio >= minimum,
                "use": use,
            }
        )
    return out


def gates(
    colors: dict,
    fixed: dict | None = None,
    theme: str = "light",
    *,
    model: str = MODEL_AIRY_GLASS,
    surface_mode: str = "translucent",
) -> list[dict]:
    """The contrast pairs for one group of a colourway. Rows with min None are reported, not gated.

    For airy-glass, the dark group measures the same pairs on its own paper, with the
    paper colour as the opaque fallback, then repeats the text and control-edge pairs on
    overlays. For semantic-ink, opaque surfaces (canvas, surface, surface-raised) and
    eight semantic families are measured directly without alpha blending. For native-glass,
    six groups ({light, dark, oled} x {translucent, opaque}) are composited over opaque
    reference grounds (#F3F3F3 / #202020 / #000000) and gated unrounded. For air-bloom,
    translucent protective sheets over canvas and all three bloom stops plus opaque
    fallbacks and accent washes are gated unrounded in both light and dark modes.
    """
    if model == MODEL_SEMANTIC_INK:
        return _semantic_ink_gates(colors, theme)
    if model == MODEL_NATIVE_GLASS:
        return _native_glass_gates(colors, theme, surface_mode=surface_mode)
    if model == MODEL_AIR_BLOOM:
        return _air_bloom_gates(colors, theme)
    if model != MODEL_AIRY_GLASS:
        raise ValueError(f"unsupported palette model {model!r}; expected {', '.join(MODELS)}")
    if fixed is None:
        raise ValueError("airy-glass gates require fixed material parameters")
    material = _material(fixed, theme)
    dark = theme == "dark"
    sheet_color = material["sheet"][0]
    well_alpha = float(fixed["well-alpha"])
    edge_color, edge_alpha = material["control-edge"]
    ink, muted = material["ink"], material["muted"]
    start = colors["field-start"]

    def tick(value: str) -> str:
        return f"`{value}`"

    fields = backgrounds(colors, fixed)

    def laid(layer: tuple[str, float]) -> list[tuple[str, str]]:
        """One translucent layer over every field background, as (hex, label)."""
        color, alpha = layer
        return [
            (over(color, bg, alpha), f"{_name(color)} {alpha:.2f} 叠 {_on(label)}")
            for bg, label in fields
        ]

    def weakest_edge(surfaces: list[tuple[str, str]]) -> tuple[str, tuple[str, str]]:
        """The control edge and the surface under it, where the two are closest."""
        return min(
            ((over(edge_color, surface, edge_alpha), (surface, label)) for surface, label in surfaces),
            key=lambda pair: contrast(pair[0], pair[1][0]),
        )

    papers = laid(material["sheet"])
    wells = [
        (over(ink, paper, well_alpha), f"{tick(ink)} {well_alpha:.2f} 叠 {label}")
        for paper, label in papers
    ]
    sheet_start, sheet_end = papers[0], papers[1]
    edge, edge_paper = weakest_edge(papers)
    flat_paper, flat_field = min(
        zip(papers, fields), key=lambda pair: contrast(pair[0][0], pair[1][0])
    )
    muted_field = _worst(muted, fields)
    verdict = "可以" if contrast(muted, muted_field[0]) >= TEXT_MIN else "不可"
    solid = (sheet_color, tick(sheet_color))
    input_wash = (colors["input-wash"], tick(colors["input-wash"]))
    output_wash = (colors["output-wash"], tick(colors["output-wash"]))
    fg_labels = {
        "control-edge-sheet": f"{_name(edge_color)} {edge_alpha:.2f} 叠纸",
        "sheet-field": flat_paper[1],
    }
    if dark:
        ink_solid, input_solid, output_solid = "ink-solid", "input-solid", "output-solid"
        on_input = "深色字"
        line_color, line_alpha = material["sheet-edge"]
        paper_edge = over(line_color, sheet_start[0], line_alpha)
        paper_edge_use = "纸的描边,不能当控件边界"
        fg_labels["edge-field"] = f"{_name(line_color)} {line_alpha:.2f} 叠纸"
    else:
        ink_solid, input_solid, output_solid = "ink-white", "input-white", "output-white"
        on_input = "白字"
        paper_edge = WHITE
        paper_edge_use = "白描边,不能当控件边界"
    rows = [
        (ink_solid, ink, solid, TEXT_MIN, "正文,不透明回退"),
        ("ink-sheet-start", ink, sheet_start, TEXT_MIN, "正文,纸在底场起点上"),
        ("ink-sheet-end", ink, sheet_end, TEXT_MIN, "正文,纸在底场终点上"),
        ("muted-sheet-start", muted, sheet_start, TEXT_MIN, "次要文字,纸在底场起点上"),
        ("muted-sheet-end", muted, sheet_end, TEXT_MIN, "次要文字,纸在底场终点上"),
        ("ink-sheet-worst", ink, _worst(ink, papers), TEXT_MIN, "正文,最差的纸"),
        ("muted-sheet-worst", muted, _worst(muted, papers), TEXT_MIN, "次要文字,最差的纸"),
        ("muted-well-worst", muted, _worst(muted, wells), TEXT_MIN, "次要文字,最差的纸上的中性内容块"),
        ("ink-field-worst", ink, _worst(ink, fields), TEXT_MIN, "正文直接落在底场上,最差的色斑"),
        ("muted-field-worst", muted, muted_field, None, f"次要文字落在底场上,只报告,本色板{verdict}"),
        ("control-edge-sheet", edge, edge_paper, EDGE_MIN, "输入框、复选框、单选、开关的边界,最差的纸"),
        ("input-wash", colors["input"], input_wash, TEXT_MIN, "输入或完成,正文与大号数字"),
        ("input-sheet-worst", colors["input"], _worst(colors["input"], papers), TEXT_MIN, "链接,最差的纸"),
        (input_solid, colors["input"], solid, TEXT_MIN, f"主要按钮上的{on_input},不透明回退上的链接"),
        ("output-wash", colors["output"], output_wash, TEXT_MIN, "输出,正文与大号数字"),
        ("output-sheet-worst", colors["output"], _worst(colors["output"], papers), TEXT_MIN, "输出色的文字,最差的纸"),
        (output_solid, colors["output"], solid, TEXT_MIN, "输出色,不透明回退"),
        ("edge-field", paper_edge, (start, tick(start)), None, paper_edge_use),
        ("sheet-field", flat_paper[0], flat_field, None, "纸与底场的明度比,只报告,层次不靠它"),
    ]
    if dark:
        overlays = laid(material["overlay"])
        overlay_edge, edge_overlay = weakest_edge(overlays)
        rows += [
            ("ink-overlay-worst", ink, _worst(ink, overlays), TEXT_MIN, "正文,最差的浮层"),
            ("muted-overlay-worst", muted, _worst(muted, overlays), TEXT_MIN, "次要文字,最差的浮层"),
            ("control-edge-overlay", overlay_edge, edge_overlay, EDGE_MIN, "输入框、复选框、单选、开关的边界,最差的浮层"),
            ("input-overlay-worst", colors["input"], _worst(colors["input"], overlays), TEXT_MIN, "链接,最差的浮层"),
            ("output-overlay-worst", colors["output"], _worst(colors["output"], overlays), TEXT_MIN, "输出色的文字,最差的浮层"),
        ]
        fg_labels["control-edge-overlay"] = f"{_name(edge_color)} {edge_alpha:.2f} 叠浮层"
    out = []
    for gate_id, fg, (bg, bg_label), minimum, use in rows:
        ratio = contrast(fg, bg)
        out.append(
            {
                "id": gate_id,
                "fg": fg,
                "bg": bg,
                "fg_label": fg_labels.get(gate_id, tick(fg)),
                "bg_label": bg_label,
                "ratio": round(ratio, 2),
                "min": minimum,
                "pass": None if minimum is None else ratio >= minimum,
                "use": use,
            }
        )
    return out


def failures(rows: list[dict]) -> list[str]:
    return [row["id"] for row in rows if row["pass"] is False]


def failed_gate_rows(
    colors: dict,
    dark: dict,
    fixed: dict | None = None,
    *,
    model: str = MODEL_AIRY_GLASS,
    oled: dict | None = None,
    opaque: dict | None = None,
) -> list[tuple[str, dict]]:
    """Failed (prefixed_id, row) pairs for all groups of one colourway."""
    if model == MODEL_NATIVE_GLASS:
        if oled is None or opaque is None:
            raise ValueError("native-glass contrast gates require oled and opaque groups")
        groups = (
            ("", colors, "light", "translucent"),
            ("dark ", dark, "dark", "translucent"),
            ("oled ", oled, "oled", "opaque"),
            ("opaque-light ", opaque["light"], "light", "opaque"),
            ("opaque-dark ", opaque["dark"], "dark", "opaque"),
            ("opaque-oled ", opaque["oled"], "oled", "opaque"),
        )
        failed: list[tuple[str, dict]] = []
        for prefix, grp_colors, grp_theme, grp_mode in groups:
            for row in _native_glass_gates(grp_colors, grp_theme, surface_mode=grp_mode):
                if row["pass"] is False:
                    failed.append((f"{prefix}{row['id']}", row))
        return failed
    light_rows = gates(colors, fixed, "light", model=model)
    dark_rows = gates(dark, fixed, "dark", model=model)
    return [
        (row["id"], row) for row in light_rows if row["pass"] is False
    ] + [
        (f"dark {row['id']}", row) for row in dark_rows if row["pass"] is False
    ]


def failed_gates(
    colors: dict,
    dark: dict,
    fixed: dict | None = None,
    *,
    model: str = MODEL_AIRY_GLASS,
    oled: dict | None = None,
    opaque: dict | None = None,
) -> list[str]:
    """Failed gate ids of all groups of one colourway."""
    return [
        name
        for name, _ in failed_gate_rows(
            colors, dark, fixed, model=model, oled=oled, opaque=opaque
        )
    ]


def format_failed_gate_diagnostics(
    entry_id: str,
    palette_name: str,
    failed_rows: list[tuple[str, dict]],
) -> str:
    """Human- and machine-readable stderr diagnostics for failed contrast gates."""
    names = ", ".join(name for name, _ in failed_rows)
    lines = [f"error: {entry_id} colourway {palette_name}: contrast gates failed: {names}"]
    for name, row in failed_rows:
        lines.append(
            f"  {name}: {row['fg']} on {row['bg']} = {row['ratio']:.2f}:1 "
            f"(min >= {row['min']:g}:1)"
        )
    return "\n".join(lines)


# --- derivation --------------------------------------------------------------


def output_hue(hue: int, spec: dict) -> int:
    for offset in spec["output_offsets"]:
        candidate = (hue + offset) % 360
        if not in_reserved(candidate, spec["reserved_hues"]):
            return candidate
    raise ValueError(f"no output hue for {hue} outside the reserved bands")


def _accent(hue: float, wash: str) -> str:
    chroma_steps = int(round((ACCENT[1] - ACCENT_MIN_C) / STEP_C))
    light_steps = int(round((ACCENT[0] - ACCENT_MIN_L) / STEP_L))
    for ci in range(chroma_steps + 1):
        C = ACCENT[1] - ci * STEP_C
        for li in range(light_steps + 1):
            candidate = oklch_to_hex(ACCENT[0] - li * STEP_L, C, hue)
            if contrast(candidate, wash) >= TEXT_MIN and contrast(candidate, WHITE) >= TEXT_MIN:
                return candidate
    raise ValueError(f"no accent at hue {hue} reaches {TEXT_MIN}:1")


def _field(hue: float, template: tuple[float, float], fixed: dict) -> str:
    L, C = template
    C = min(C, FIELD_MAX_C)
    alpha = float(fixed["sheet-alpha"])
    for li in range(int(round((0.985 - L) / STEP_L)) + 1):
        candidate = oklch_to_hex(L + li * STEP_L, C, hue)
        sheet = over(WHITE, candidate, alpha)
        if min(contrast(fixed["ink"], sheet), contrast(fixed["muted"], sheet)) >= TEXT_MIN:
            return candidate
    raise ValueError(f"no field at hue {hue} keeps text at {TEXT_MIN}:1")


def mid_hue(a: float, b: float) -> float:
    """The hue halfway from a to b along the shorter arc."""
    return (a + (((b - a + 180) % 360) - 180) / 2) % 360


def _dark(hue: int, out_hue: int) -> dict:
    """The dark group at the same two hues: every role is the dark template at one hue."""

    def at(template: tuple[float, float], h: float) -> str:
        return oklch_to_hex(template[0], template[1], h)

    return {
        "field-start": at(DARK_FIELD_START, hue),
        "field-end": at(DARK_FIELD_END, out_hue),
        "blob-start": at(DARK_BLOB_START, hue),
        "blob-end": at(DARK_BLOB_END, out_hue),
        "blob-mid": at(DARK_BLOB_MID, mid_hue(hue, out_hue)),
        "input": at(DARK_ACCENT, hue),
        "input-wash": at(DARK_WASH, hue),
        "output": at(DARK_ACCENT, out_hue),
        "output-wash": at(DARK_WASH, out_hue),
    }


def _search_oklch_hex(
    hue: int,
    c_values: list[float],
    l_values: list[float],
    predicate,
    error_message: str,
) -> str:
    """Return the first OKLCH (L, C, hue) hex satisfying predicate, or raise ValueError."""
    for C in c_values:
        for L in l_values:
            cand = oklch_to_hex(L, C, hue)
            if predicate(cand):
                return cand
    raise ValueError(error_message)


def _derive_native_glass(hue: int, spec: dict) -> dict:
    """Derive a 6-group native-glass colourway for one hue. Every gate passes or ValueError."""
    hue = int(hue) % 360
    fixed = spec["fixed"]
    on_accent_light = fixed["light"]["on-accent"]
    on_accent_dark = fixed["dark"]["on-accent"]
    surface_roles = ("window-bg", "content-bg", "tile-bg", "card-bg", "bar-bg", "hover", "pressed")

    light_surfaces = [
        _composite_over(fixed["light"][s], NATIVE_GLASS_BASES["light"]) for s in surface_roles
    ]
    light_c = [0.15 - ci * 0.015 for ci in range(9)]
    light_accent = _search_oklch_hex(
        hue,
        light_c,
        [0.52 - li * 0.01 for li in range(28)],
        lambda cand: contrast(on_accent_light, cand) >= TEXT_MIN
        and all(contrast(cand, bg) >= EDGE_MIN for bg in light_surfaces),
        f"no light accent at hue {hue} reaches contrast gates",
    )

    light_sel_t = _composite_over(
        _rgba_css(light_accent, float(fixed.get("selection-alpha-light", 0.12))),
        _composite_over(fixed["light"]["content-bg"], NATIVE_GLASS_BASES["light"]),
    )
    light_text_surfaces = [*light_surfaces, light_sel_t]
    light_accent_text = _search_oklch_hex(
        hue,
        light_c,
        [0.48 - li * 0.01 for li in range(30)],
        lambda cand: all(contrast(cand, bg) >= TEXT_MIN for bg in light_text_surfaces),
        f"no light accent-text at hue {hue} reaches {TEXT_MIN}:1",
    )

    dark_surfaces = [
        _composite_over(fixed["dark"][s], NATIVE_GLASS_BASES["dark"]) for s in surface_roles
    ]
    oled_surfaces = [fixed["oled"][s] for s in surface_roles]
    dark_c = [0.13 - ci * 0.014 for ci in range(8)]
    dark_accent = _search_oklch_hex(
        hue,
        dark_c,
        [0.77 + li * 0.01 for li in range(18)],
        lambda cand: contrast(on_accent_dark, cand) >= TEXT_MIN
        and all(contrast(cand, bg) >= EDGE_MIN for bg in (*dark_surfaces, *oled_surfaces)),
        f"no dark accent at hue {hue} reaches contrast gates",
    )

    dark_sel_t = _composite_over(
        _rgba_css(dark_accent, float(fixed.get("selection-alpha-dark", 0.18))),
        _composite_over(fixed["dark"]["content-bg"], NATIVE_GLASS_BASES["dark"]),
    )
    oled_sel = over(dark_accent, fixed["oled"]["content-bg"], float(fixed.get("selection-alpha-dark", 0.18)))
    dark_text_surfaces = [*dark_surfaces, dark_sel_t, *oled_surfaces, oled_sel]
    dark_accent_text = _search_oklch_hex(
        hue,
        dark_c,
        [0.78 + li * 0.01 for li in range(18)],
        lambda cand: all(contrast(cand, bg) >= TEXT_MIN for bg in dark_text_surfaces),
        f"no dark accent-text at hue {hue} reaches {TEXT_MIN}:1",
    )

    groups = _build_native_glass_groups(
        spec,
        light_accent=light_accent,
        light_accent_text=light_accent_text,
        dark_accent=dark_accent,
        dark_accent_text=dark_accent_text,
    )
    failed = failed_gates(
        groups["colors"],
        groups["dark"],
        fixed,
        model=MODEL_NATIVE_GLASS,
        oled=groups["oled"],
        opaque=groups["opaque"],
    )
    if failed:
        raise ValueError(f"derived hue {hue} fails {', '.join(failed)}")
    return {"hue": hue, **groups}


def derive(hue: int, spec: dict) -> dict:
    """A full colourway for one input hue, light and dark (plus oled/opaque for native-glass).

    Every gate passes or ValueError. For airy-glass, blobs are tints of the field.
    For native-glass, light and dark/OLED accents are shaded separately against all six groups.
    """
    model = model_of(spec)
    if model == MODEL_NATIVE_GLASS:
        return _derive_native_glass(hue, spec)
    if model != MODEL_AIRY_GLASS:
        raise ValueError(
            f"model {model!r} is curated-only and does not support hue derivation"
        )
    hue = int(hue) % 360
    out_hue = output_hue(hue, spec)
    fixed = spec["fixed"]
    input_wash = oklch_to_hex(WASH[0], WASH[1], hue)
    output_wash = oklch_to_hex(WASH[0], WASH[1], out_hue)
    colors = {
        "field-start": _field(hue, FIELD_START, fixed),
        "field-end": _field(out_hue, FIELD_END, fixed),
        "blob-start": oklch_to_hex(BLOB_START[0], BLOB_START[1], hue),
        "blob-end": oklch_to_hex(BLOB_END[0], BLOB_END[1], out_hue),
        "blob-mid": oklch_to_hex(BLOB_MID[0], BLOB_MID[1], mid_hue(hue, out_hue)),
        "input": _accent(hue, input_wash),
        "input-wash": input_wash,
        "output": _accent(out_hue, output_wash),
        "output-wash": output_wash,
    }
    dark = _dark(hue, out_hue)
    failed = failed_gates(colors, dark, fixed)
    if failed:
        raise ValueError(f"derived hue {hue} fails {', '.join(failed)}")
    return {"hue": hue, "output_hue": out_hue, "colors": colors, "dark": dark}


# --- choice ------------------------------------------------------------------

OVERRIDE_HUE = re.compile(r"hue:(\d{1,3})")


def parse_override(value: str | None, spec: dict) -> tuple[str, str | int] | None:
    """None or 'auto' → None; preset → ('preset', name); hue:N → ('hue', N) for airy-glass."""
    if value is None or value == "auto":
        return None
    if value in spec["presets"]:
        return "preset", value
    names = ", ".join(spec["presets"])
    if model_of(spec) in CURATED_ONLY_MODELS:
        if value.startswith("hue:"):
            raise ValueError(
                f"--palette does not support hue:<0-359> for this curated-only entry; "
                f"use auto or a preset ({names}); got {value!r}"
            )
        raise ValueError(f"--palette must be auto or a preset ({names}); got {value!r}")
    m = OVERRIDE_HUE.fullmatch(value)
    if m and 0 <= int(m.group(1)) <= 359:
        return "hue", int(m.group(1))
    raise ValueError(
        f"--palette must be auto, a preset ({names}), or hue:<0-359>; got {value!r}"
    )


def _keyword_hits(text: str, words_en: list[str], words_zh: list[str]) -> list[str]:
    lower = text.lower()
    hits = [
        w for w in words_en
        if re.search(rf"(?<![a-z0-9]){re.escape(w.lower())}(?![a-z0-9])", lower)
    ]
    hits.extend(w for w in words_zh if w in text)
    return hits


def _accent_candidates(signal: dict) -> list[dict]:
    """Accent tokens to try, in order: signals 'accents', or the single accent_* fields."""
    listed = signal.get("accents")
    if listed is None:
        listed = [
            {
                "var": signal.get("accent_var"),
                "hue": signal.get("accent_hue"),
                "C": signal.get("accent_C"),
                "hex": signal.get("accent_hex"),
            }
        ]
    return [c for c in listed if c.get("hue") is not None]


def _lightness(candidate: dict) -> float | None:
    """OKLCH lightness of an accent candidate, read from its hex; None without one."""
    value = candidate.get("hex")
    return hex_to_oklch(value)[0] if value else None


def _native_glass_preset_groups(name: str, spec: dict) -> dict:
    preset = spec["presets"][name]
    return _build_native_glass_groups(
        spec,
        light_accent=preset["accent"],
        light_accent_text=preset["accent-text"],
        dark_accent=preset["accent-dark"],
        dark_accent_text=preset["accent-text-dark"],
    )


def _air_bloom_preset_group(name: str, spec: dict, theme: str) -> dict:
    fixed_mode = spec["fixed"][theme]
    preset = spec["presets"][name]
    source = preset["dark"] if theme == "dark" else preset
    merged = {**fixed_mode, **{role: source[role] for role in AIR_BLOOM_PRESET_ROLES}}
    return {role: merged[role] for role in AIR_BLOOM_ROLES}


def _preset(name: str, spec: dict) -> dict:
    model = model_of(spec)
    if model == MODEL_NATIVE_GLASS:
        return _native_glass_preset_groups(name, spec)["colors"]
    if model == MODEL_AIR_BLOOM:
        return _air_bloom_preset_group(name, spec, "light")
    preset = spec["presets"][name]
    if model == MODEL_SEMANTIC_INK:
        light = preset["light"]
        return {role: light[role] for role in SEMANTIC_INK_ROLES}
    return {role: preset[role] for role in ROLES}


def _preset_dark(name: str, spec: dict) -> dict:
    model = model_of(spec)
    if model == MODEL_NATIVE_GLASS:
        return _native_glass_preset_groups(name, spec)["dark"]
    if model == MODEL_AIR_BLOOM:
        return _air_bloom_preset_group(name, spec, "dark")
    dark = spec["presets"][name]["dark"]
    roles = SEMANTIC_INK_ROLES if model == MODEL_SEMANTIC_INK else ROLES
    return {role: dark[role] for role in roles}


def choose(
    spec: dict,
    *,
    signal: dict | None = None,
    prompt: str = "",
    project: str = "",
    override: str | None = None,
) -> dict:
    """Pick a colourway. signal is the signals 'palette' object (or None).

    Order: explicit override, the first accent token with enough chroma and
    lightness, preset keywords in the prompt and project text, then the default.
    Returns {palette, kind, hue, reason, colors, dark, notes}: colors is the light
    group and dark the dark one. The project's paper band picks neither; it only
    adds a note. Deterministic.
    """
    notes: list[str] = []
    signal = signal or {}
    if signal.get("band") == "dark":
        notes.append(
            "the project paper is dark; DESIGN.md carries a light and a dark group, "
            "and this project starts from the dark one"
        )

    def preset_result(name: str, reason: str) -> dict:
        if model_of(spec) == MODEL_NATIVE_GLASS:
            preset = spec["presets"][name]
            groups = _native_glass_preset_groups(name, spec)
            return {
                "palette": name,
                "kind": "preset",
                "hue": preset["anchor"],
                "reason": reason,
                "notes": notes,
                **groups,
            }
        return {"palette": name, "kind": "preset", "hue": spec["presets"][name]["anchor"],
                "reason": reason, "colors": _preset(name, spec),
                "dark": _preset_dark(name, spec), "notes": notes}

    def derived_result(hue: int, reason: str) -> dict:
        derived = derive(hue, spec)
        if model_of(spec) == MODEL_NATIVE_GLASS:
            return {
                "palette": f"hue:{derived['hue']}",
                "kind": "derived",
                "hue": derived["hue"],
                "reason": reason,
                "colors": derived["colors"],
                "dark": derived["dark"],
                "oled": derived["oled"],
                "opaque": derived["opaque"],
                "notes": notes,
            }
        return {"palette": f"hue:{derived['hue']}", "kind": "derived", "hue": derived["hue"],
                "output_hue": derived["output_hue"], "reason": reason,
                "colors": derived["colors"], "dark": derived["dark"], "notes": notes}

    parsed = parse_override(override, spec)
    if parsed and parsed[0] == "preset":
        return preset_result(str(parsed[1]), f"explicit --palette {parsed[1]}")
    if parsed and parsed[0] == "hue":
        return derived_result(int(parsed[1]), f"explicit --palette hue:{parsed[1]}")

    # The first accent token with enough chroma and lightness wins. A near-gray or
    # near-black one is skipped with a note, so a gray --accent or an ink-coloured
    # --primary does not hide a chromatic token further down the list.
    skipped = 0
    dark = 0
    for candidate in _accent_candidates(signal):
        accent_hue = int(round(candidate["hue"])) % 360
        accent_c = candidate.get("C")
        accent_l = _lightness(candidate)
        why = None
        if accent_c is None:
            why = "has no readable chroma"
        elif accent_c < spec["min_accent_chroma"]:
            why = f"is near gray (chroma {accent_c})"
        elif accent_l is not None and accent_l < spec["min_accent_lightness"]:
            why = f"is near black (lightness {accent_l:.2f})"
            dark += 1
        if why:
            skipped += 1
            if skipped <= MAX_SKIP_NOTES:
                notes.append(f"accent {candidate.get('var')} {why}; not used as an accent")
            continue
        where = f"accent {candidate.get('var')} {candidate.get('hex') or ''}".rstrip()
        where += f" (hue {accent_hue})"
        name, distance = min(
            ((n, hue_distance(accent_hue, p["anchor"])) for n, p in spec["presets"].items()),
            key=lambda item: item[1],
        )
        if distance <= spec["match_degrees"]:
            anchor = spec["presets"][name]["anchor"]
            return preset_result(name, f"{where} is within {distance:g}° of {name} (anchor {anchor})")
        if model_of(spec) in CURATED_ONLY_MODELS:
            notes.append(
                f"{where} is outside {spec['match_degrees']}° of every preset; "
                "checking keywords and default"
            )
            break
        return derived_result(
            accent_hue,
            f"{where}; no preset within {spec['match_degrees']}°, derived from its hue",
        )
    if skipped > MAX_SKIP_NOTES:
        kind = "near gray or near black" if dark else "near gray"
        notes.append(f"{skipped - MAX_SKIP_NOTES} more accent tokens are {kind}; not used")

    scores: dict[str, float] = {}
    hits: dict[str, list[str]] = {}
    for name, preset in spec["presets"].items():
        in_prompt = _keyword_hits(prompt, preset["keywords_en"], preset["keywords_zh"])
        in_project = [
            w for w in _keyword_hits(project, preset["keywords_en"], preset["keywords_zh"])
            if w not in in_prompt
        ]
        scores[name] = len(in_prompt) + PROJECT_WEIGHT * len(in_project)
        hits[name] = in_prompt + [f"{w} (project)" for w in in_project]
    best = max(spec["presets"], key=lambda n: scores[n])  # first preset wins ties
    if scores[best] > 0:
        return preset_result(best, f"keywords {', '.join(hits[best])} match {best}")
    default = spec["default"]
    return preset_result(default, "fallback (no palette or content signal)")


# --- rendering ---------------------------------------------------------------

# A block name is lowercase words joined by single hyphens: colourway, colourway-dark.
BLOCK = re.compile(
    r"(<!-- palette:begin (?P<name>[a-z]+(?:-[a-z]+)*) -->\n)(?P<body>.*?)(\n<!-- palette:end (?P=name) -->)",
    re.S,
)


def colourway_block(choice: dict, spec: dict, theme: str = "light") -> str:
    """The nine hex values of one group of the chosen colourway."""
    dark = theme == "dark"
    c = choice["dark"] if dark else choice["colors"]
    if dark:
        head = f"Dark group of `{choice['palette']}`."
    elif choice["kind"] == "preset":
        label = spec["presets"][choice["palette"]]["label"]
        head = f"Colourway: `{choice['palette']}` ({label['zh']} / {label['en']})."
    else:
        head = (
            f"Colourway: `{choice['palette']}` (derived: input hue {choice['hue']}, "
            f"output hue {choice['output_hue']})."
        )
    blobs = ", ".join(f"`{c[role]}`" for role in BLOBS)
    lines = [
        head,
        "",
        f"- Field: `{c['field-start']}` to `{c['field-end']}`.",
        f"- Blobs: {blobs}, each at opacity {float(spec['fixed']['blob-alpha']):.2f}.",
        f"- Input: `{c['input']}` on `{c['input-wash']}`.",
        f"- Output: `{c['output']}` on `{c['output-wash']}`.",
    ]
    if not dark:
        presets = ", ".join(f"`{name}`" for name in spec["presets"])
        lines.append(f"- Other colourways: {presets}, or `hue:<0-359>`.")
    return "\n".join(lines)


def contrast_block(choice: dict, spec: dict, theme: str = "light") -> str:
    """The lead numbers and the measured table of one group."""
    dark = theme == "dark"
    colors = choice["dark"] if dark else choice["colors"]
    rows = gates(colors, spec["fixed"], theme)
    by_id = {row["id"]: row for row in rows}
    ring_paper = by_id["input-sheet-worst"]
    edge, control = by_id["edge-field"], by_id["control-edge-sheet"]
    ink_field, muted_field = by_id["ink-field-worst"], by_id["muted-field-worst"]
    if muted_field["ratio"] >= TEXT_MIN:
        muted_verdict = "so 12px secondary text may sit on the field in this colourway."
    else:
        muted_verdict = (
            f"below {TEXT_MIN:g}:1, so secondary text stays on paper or a well in this colourway."
        )
    if dark:
        ring_overlay, control_overlay = by_id["input-overlay-worst"], by_id["control-edge-overlay"]
        lead = (
            "In the dark group, inputs, checkboxes, radios, and switches draw their boundary in "
            f"`{{colors.control-edge-dark}}`. That edge is {control['ratio']:.2f}:1 on the worst "
            f"paper and {control_overlay['ratio']:.2f}:1 on the worst overlay; the non-text "
            f"minimum is {EDGE_MIN:g}:1. The 2px focus ring is `{{colors.input-dark}}` "
            f"(`{colors['input']}`): {ring_paper['ratio']:.2f}:1 on the worst paper and "
            f"{ring_overlay['ratio']:.2f}:1 on the worst overlay. The paper edge on the field "
            f"start is {edge['ratio']:.2f}:1, so it cannot be a control boundary."
        )
        ink_token, muted_token = "{colors.ink-dark}", "{colors.muted-dark}"
    else:
        ring = by_id["input-white"]
        lead = (
            "Inputs, checkboxes, radios, and switches draw their boundary in `{colors.control-edge}`. "
            f"On the worst paper that edge is {control['ratio']:.2f}:1; the non-text minimum is "
            f"{EDGE_MIN:g}:1. The 2px focus ring is `{{colors.input}}` (`{colors['input']}`): "
            f"{ring['ratio']:.2f}:1 on white and {ring_paper['ratio']:.2f}:1 on the worst paper. "
            f"The white paper edge on the field start is {edge['ratio']:.2f}:1, so it cannot be a "
            "control boundary."
        )
        ink_token, muted_token = "{colors.ink}", "{colors.muted}"
    lines = [
        lead,
        "",
        f"`{ink_token}` may sit directly on the field: {ink_field['ratio']:.2f}:1 on the worst "
        f"blob. `{muted_token}` on the field is {muted_field['ratio']:.2f}:1 at worst, "
        f"{muted_verdict}",
        "",
        "| 前景 | 背景 | 比值 | 门槛 | 用途 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        minimum = "只报告" if row["min"] is None else f"{row['min']:g}"
        lines.append(
            f"| {row['fg_label']} | {row['bg_label']} | {row['ratio']:.2f} | {minimum} | {row['use']} |"
        )
    return "\n".join(lines)


def replacements(choice: dict) -> list[dict]:
    """Structured 10-item AI-slop default colour replacement table for semantic-ink."""
    light, dark = choice["colors"], choice["dark"]
    items: list[dict] = []
    for slop_hex, role, scope, use in AI_SLOP_DEFAULTS:
        if scope == "light":
            items.append(
                {
                    "from": slop_hex,
                    "role": role,
                    "use": use,
                    "light": {"canvas": light["canvas"]},
                    "dark": None,
                }
            )
        elif scope == "dark":
            items.append(
                {
                    "from": slop_hex,
                    "role": role,
                    "use": use,
                    "light": None,
                    "dark": {"canvas": dark["canvas"]},
                }
            )
        else:
            items.append(
                {
                    "from": slop_hex,
                    "role": role,
                    "use": use,
                    "light": {
                        "fill": light[f"{role}-fill"],
                        "text": light[f"{role}-text"],
                        "wash": light[f"{role}-wash"],
                    },
                    "dark": {
                        "fill": dark[f"{role}-fill"],
                        "text": dark[f"{role}-text"],
                        "wash": dark[f"{role}-wash"],
                    },
                }
            )
    return items


def _rgba_css(color: str, alpha: float) -> str:
    r, g, b = hex_to_rgb(color)
    return f"rgba({r},{g},{b},{alpha:.2f})"


def _css_safe(text: str) -> str:
    return text.replace("*/", "* /")


def _source_summary(source: dict | None) -> str | None:
    if not isinstance(source, dict):
        return None
    kind = source.get("kind", "first-party")
    lic = source.get("license", "MIT")
    adoption = source.get("adoption", kind)
    if kind == "upstream" and source.get("repo"):
        commit = str(source.get("commit") or "")[:7]
        pfile = source.get("palette_file") or ""
        parts = [f"{source['repo']}@{commit}" if commit else source["repo"]]
        if pfile:
            parts.append(pfile)
        parts.extend([lic, adoption])
        return ", ".join(parts)
    return f"{kind}, {lic}, {adoption}"


def _css_blocks(light_decls: list[tuple[str, str]], dark_decls: list[tuple[str, str]]) -> str:
    def body(indent: str, scheme: str, decls: list[tuple[str, str]]) -> list[str]:
        return [f"{indent}color-scheme: {scheme};", *(f"{indent}{k}: {v};" for k, v in decls)]

    lines = [
        ":root {",
        *body("  ", "light", light_decls),
        "}",
        "@media (prefers-color-scheme: dark) {",
        '  :root:not([data-theme="light"]) {',
        *body("    ", "dark", dark_decls),
        "  }",
        "}",
        ':root[data-theme="dark"] {',
        *body("  ", "dark", dark_decls),
        "}",
    ]
    return "\n".join(lines)


def format_seed_css(light: dict, dark: dict) -> str:
    """Export both semantic role maps with the same theme cascade as the dials."""
    def declarations(colors: dict) -> list[tuple[str, str]]:
        return [(f"--color-{role}", value) for role, value in colors.items()]

    return _css_blocks(declarations(light), declarations(dark))


def _semantic_ink_css_decls(colors: dict) -> list[tuple[str, str]]:
    return [(f"--color-{role}", colors[role]) for role in SEMANTIC_INK_ROLES]


def _airy_glass_css_decls(choice: dict, spec: dict) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    fixed = spec["fixed"]
    fdark = fixed["dark"]
    light_c, dark_c = choice["colors"], choice["dark"]
    light_decls = [
        *((f"--color-{role}", light_c[role]) for role in ROLES[:5]),
        ("--color-sheet", _rgba_css(WHITE, float(fixed["sheet-alpha"]))),
        ("--color-sheet-solid", _rgba_css(WHITE, 0.96)),
        ("--color-sheet-edge", _rgba_css(WHITE, 0.70)),
        ("--color-overlay", _rgba_css(WHITE, float(fixed["overlay-alpha"]))),
        ("--color-well", _rgba_css(fixed["ink"], float(fixed["well-alpha"]))),
        ("--color-control-fill", _rgba_css(fixed["ink"], 0.08)),
        ("--color-control-edge", _rgba_css(fixed["control-edge"]["color"], float(fixed["control-edge"]["alpha"]))),
        ("--color-ink", fixed["ink"]),
        ("--color-muted", fixed["muted"]),
        *((f"--color-{role}", light_c[role]) for role in ROLES[5:]),
        ("--color-on-input", WHITE),
        ("--blob-opacity", f"{round(float(fixed['blob-alpha']) * 100)}%"),
    ]
    dark_decls = [
        *((f"--color-{role}", dark_c[role]) for role in ROLES[:5]),
        ("--color-sheet", _rgba_css(fdark["sheet"]["color"], float(fdark["sheet"]["alpha"]))),
        ("--color-sheet-solid", _rgba_css(fdark["sheet"]["color"], 0.96)),
        ("--color-sheet-edge", _rgba_css(fdark["sheet-edge"]["color"], float(fdark["sheet-edge"]["alpha"]))),
        ("--color-overlay", _rgba_css(fdark["overlay"]["color"], float(fdark["overlay"]["alpha"]))),
        ("--color-well", _rgba_css(fdark["ink"], float(fixed["well-alpha"]))),
        ("--color-control-fill", _rgba_css(fdark["ink"], 0.08)),
        ("--color-control-edge", _rgba_css(fdark["control-edge"]["color"], float(fdark["control-edge"]["alpha"]))),
        ("--color-ink", fdark["ink"]),
        ("--color-muted", fdark["muted"]),
        *((f"--color-{role}", dark_c[role]) for role in ROLES[5:]),
        ("--color-on-input", fdark["sheet"]["color"]),
    ]
    return light_decls, dark_decls


def _replacement_group(group: dict | None, *, sep: str = " / ", backtick: bool = False) -> str:
    if group is None:
        return "—"
    if "canvas" in group:
        val = group["canvas"]
        return f"`{val}`" if backtick else val
    vals = (group["fill"], group["text"], group["wash"])
    return sep.join(f"`{v}`" if backtick else v for v in vals)


def _fill_blocks(template: str, blocks: dict[str, str]) -> str:
    seen: set[str] = set()

    def fill(m: re.Match) -> str:
        name = m.group("name")
        if name not in blocks:
            raise ValueError(f"unknown palette block {name!r}")
        seen.add(name)
        return f"{m.group(1)}{blocks[name]}{m.group(4)}"

    text = BLOCK.sub(fill, template)
    missing = [name for name in blocks if name not in seen]
    if missing:
        raise ValueError(f"template has no palette block {', '.join(missing)}")
    return text


def _native_glass_css_decls(colors: dict, roles: tuple[str, ...] = NATIVE_GLASS_ROLES) -> list[tuple[str, str]]:
    return [(f"--color-{role}", colors[role]) for role in roles]


def _native_glass_css_blocks(choice: dict) -> str:
    def body(indent: str, scheme: str | None, decls: list[tuple[str, str]]) -> list[str]:
        lines = [f"{indent}color-scheme: {scheme};"] if scheme else []
        lines.extend(f"{indent}{k}: {v};" for k, v in decls)
        return lines

    light_decls = _native_glass_css_decls(choice["colors"])
    dark_decls = _native_glass_css_decls(choice["dark"])
    oled_decls = _native_glass_css_decls(choice["oled"])
    opaque_light_decls = _native_glass_css_decls(
        choice["opaque"]["light"], NATIVE_GLASS_OPAQUE_OVERRIDE_ROLES
    )
    opaque_dark_decls = _native_glass_css_decls(
        choice["opaque"]["dark"], NATIVE_GLASS_OPAQUE_OVERRIDE_ROLES
    )
    lines = [
        ":root {",
        *body("  ", "light", light_decls),
        "}",
        "@media (prefers-color-scheme: dark) {",
        '  :root:not([data-theme="light"]):not([data-theme="black"]) {',
        *body("    ", "dark", dark_decls),
        "  }",
        "}",
        ':root[data-theme="dark"] {',
        *body("  ", "dark", dark_decls),
        "}",
        ':root[data-theme="black"] {',
        *body("  ", "dark", oled_decls),
        "}",
        ':root[data-surface="opaque"]:not([data-theme="dark"]):not([data-theme="black"]) {',
        *body("  ", None, opaque_light_decls),
        "}",
        "@media (prefers-color-scheme: dark) {",
        '  :root[data-surface="opaque"]:not([data-theme="light"]):not([data-theme="black"]) {',
        *body("    ", None, opaque_dark_decls),
        "  }",
        "}",
        ':root[data-theme="dark"][data-surface="opaque"] {',
        *body("  ", None, opaque_dark_decls),
        "}",
    ]
    return "\n".join(lines)


def _air_bloom_css_decls(colors: dict) -> list[tuple[str, str]]:
    decls = [(f"--color-{role}", colors[role]) for role in AIR_BLOOM_ROLES]
    decls.append(
        (
            "--bg-air-bloom",
            "radial-gradient(62% 56% at 24% 34%, var(--color-bloom-start) 0%, transparent 68%), "
            "radial-gradient(58% 54% at 52% 54%, var(--color-bloom-mid) 0%, transparent 70%), "
            "radial-gradient(56% 52% at 76% 62%, var(--color-bloom-core) 0%, transparent 72%), "
            "var(--color-canvas)",
        )
    )
    return decls


def _air_bloom_css_blocks(choice: dict) -> str:
    base = _css_blocks(
        _air_bloom_css_decls(choice["colors"]),
        _air_bloom_css_decls(choice["dark"]),
    )
    opaque = "\n".join(
        [
            "@media (prefers-reduced-transparency: reduce), (prefers-contrast: more) {",
            "  :root {",
            "    --color-surface: var(--color-surface-solid);",
            "  }",
            "}",
            ':root[data-surface="opaque"] {',
            "  --color-surface: var(--color-surface-solid);",
            "}",
        ]
    )
    return f"{base}\n{opaque}"


def format_css(entry_id: str, choice: dict, spec: dict) -> str:
    """Multi-mode CSS custom properties with source comment (plus AI replacements for semantic-ink)."""
    model = model_of(spec)
    reason = _css_safe(choice["reason"])
    if model == MODEL_AIRY_GLASS:
        header = f"/* design-atlas: entry={entry_id}; palette={choice['palette']}; reason={reason} */"
        light_decls, dark_decls = _airy_glass_css_decls(choice, spec)
        return f"{header}\n{_css_blocks(light_decls, dark_decls)}"
    if model == MODEL_NATIVE_GLASS:
        header = (
            f"/* design-atlas: entry={entry_id}; model={MODEL_NATIVE_GLASS}; "
            f"palette={choice['palette']}; reason={reason} */"
        )
        return f"{header}\n{_native_glass_css_blocks(choice)}"
    if model == MODEL_AIR_BLOOM:
        preset = spec["presets"][choice["palette"]]
        header_lines = [
            f"/* design-atlas: entry={entry_id}; model={MODEL_AIR_BLOOM}; "
            f"palette={choice['palette']}; reason={reason}",
        ]
        src = _source_summary(preset.get("source"))
        if src:
            header_lines.append(f" * source: {_css_safe(src)}")
        header_lines.append(" */")
        return "\n".join(header_lines) + "\n" + _air_bloom_css_blocks(choice)

    preset = spec["presets"][choice["palette"]]
    header_lines = [
        f"/* design-atlas: entry={entry_id}; model={MODEL_SEMANTIC_INK}; "
        f"palette={choice['palette']}; reason={reason}",
    ]
    src = _source_summary(preset.get("source"))
    if src:
        header_lines.append(f" * source: {_css_safe(src)}")
    header_lines.append(" *")
    header_lines.append(" * AI-slop default replacements (10 items):")
    for item in replacements(choice):
        if item["dark"] is None:
            detail = f"light --color-canvas ({_replacement_group(item['light'])})"
        elif item["light"] is None:
            detail = f"dark --color-canvas ({_replacement_group(item['dark'])})"
        else:
            detail = (
                f"{item['role']} "
                f"(light: {_replacement_group(item['light'])}; "
                f"dark: {_replacement_group(item['dark'])})"
            )
        header_lines.append(f" *   {item['from']} -> {detail}")
    header_lines.append(" */")
    light_decls = _semantic_ink_css_decls(choice["colors"])
    dark_decls = _semantic_ink_css_decls(choice["dark"])
    return "\n".join(header_lines) + "\n" + _css_blocks(light_decls, dark_decls)


def _semantic_colourway_block(choice: dict, spec: dict, theme: str = "light") -> str:
    dark = theme == "dark"
    colors = choice["dark"] if dark else choice["colors"]
    preset = spec["presets"][choice["palette"]]
    label = preset["label"]
    if dark:
        head = f"Dark group of `{choice['palette']}` ({label['zh']} / {label['en']})."
    else:
        head = f"Colourway: `{choice['palette']}` ({label['zh']} / {label['en']})."
    lines = [head, ""]
    if not dark:
        src = _source_summary(preset.get("source"))
        if src:
            lines.append(f"- Source: {src}.")
        presets = ", ".join(f"`{name}`" for name in spec["presets"])
        lines.append(f"- Available presets (curated-only): {presets}.")
        lines.append("")
    lines.extend(["| Role | Hex |", "| --- | --- |"])
    for role in SEMANTIC_INK_ROLES:
        lines.append(f"| `{role}` | `{colors[role]}` |")
    return "\n".join(lines)


def _semantic_replacements_block(choice: dict) -> str:
    lines = [
        "| AI 默认色 | 语义角色 | 亮色替换（填充 / 文字 / 洗色） | 暗色替换（填充 / 文字 / 洗色） | 说明 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for item in replacements(choice):
        light_cell = _replacement_group(item["light"], backtick=True)
        dark_cell = _replacement_group(item["dark"], backtick=True)
        if item["light"] and "canvas" in item["light"]:
            light_cell = f"{light_cell} (`{{colors.canvas}}`)"
        if item["dark"] and "canvas" in item["dark"]:
            dark_cell = f"{dark_cell} (`{{colors.canvas-dark}}`)"
        lines.append(
            f"| `{item['from']}` | `{item['role']}` | {light_cell} | {dark_cell} | {item['use']} |"
        )
    return "\n".join(lines)


def _semantic_contrast_block(choice: dict, theme: str = "light") -> str:
    dark = theme == "dark"
    colors = choice["dark"] if dark else choice["colors"]
    rows = _semantic_ink_gates(colors, theme)
    by_id = {row["id"]: row for row in rows}
    min_ink = min(by_id[f"ink-{s}"]["ratio"] for s in SEMANTIC_SURFACES)
    min_muted = min(by_id[f"muted-{s}"]["ratio"] for s in SEMANTIC_SURFACES)
    min_edge = min(by_id[f"control-edge-{s}"]["ratio"] for s in SEMANTIC_SURFACES)
    min_on_accent = min(by_id[f"on-accent-{f}-fill"]["ratio"] for f in SEMANTIC_FAMILIES)
    min_fill = min(
        by_id[f"{f}-fill-{s}"]["ratio"] for f in SEMANTIC_FAMILIES for s in SEMANTIC_SURFACES
    )
    min_text = min(
        by_id[f"{f}-text-{s}"]["ratio"] for f in SEMANTIC_FAMILIES for s in SEMANTIC_SURFACES
    )
    min_wash = min(by_id[f"{f}-text-wash"]["ratio"] for f in SEMANTIC_FAMILIES)
    suffix = "-dark" if dark else ""
    group = "Dark group" if dark else "Light group"
    lead = (
        f"{group} worst-surface minimums across `{{colors.canvas{suffix}}}`, "
        f"`{{colors.surface{suffix}}}`, and `{{colors.surface-raised{suffix}}}`: "
        f"ink {min_ink:.2f}:1, muted (including enabled placeholders) {min_muted:.2f}:1, "
        f"control-edge {min_edge:.2f}:1 (>= 3:1), semantic fill {min_fill:.2f}:1 (>= 3:1), "
        f"`{{colors.on-accent{suffix}}}` on every semantic fill {min_on_accent:.2f}:1 (>= 4.5:1), "
        f"semantic text on surfaces {min_text:.2f}:1 (>= 4.5:1), semantic text on wash {min_wash:.2f}:1 (>= 4.5:1)."
    )
    lines = [
        lead,
        "",
        "| ID | 前景 | 背景 | 比值 | 门槛 | 用途 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        minimum = "只报告" if row["min"] is None else f"{row['min']:g}"
        lines.append(
            f"| `{row['id']}` | {row['fg_label']} | {row['bg_label']} | "
            f"{row['ratio']:.2f} | {minimum} | {row['use']} |"
        )
    return "\n".join(lines)


def _rewrite_frontmatter_color_map(template: str, expected: dict[str, str], label: str) -> str:
    """Rewrite YAML frontmatter colors strictly by key name — never by old hex."""
    if not template.startswith("---\n"):
        raise ValueError(f"{label} template has no YAML frontmatter")
    end = template.find("\n---\n", 4)
    if end == -1:
        raise ValueError(f"{label} template has unclosed YAML frontmatter")
    fm_lines = template[4:end].split("\n")
    colors_idx = next(
        (i for i, line in enumerate(fm_lines) if re.fullmatch(r"colors:\s*", line)),
        None,
    )
    if colors_idx is None:
        raise ValueError(f"{label} template has no frontmatter colors block")
    key_re = re.compile(r'^(\s+)([a-z0-9-]+):(\s*)(?:"[^"]*"|\'[^\']*\'|[^\s#]+)(\s*(?:#.*)?)$')
    written: set[str] = set()
    i = colors_idx + 1
    while i < len(fm_lines):
        line = fm_lines[i]
        if not line.strip():
            i += 1
            continue
        if not line.startswith(" "):
            break
        m = key_re.fullmatch(line)
        if m and m.group(2) in expected:
            key = m.group(2)
            fm_lines[i] = f'{m.group(1)}{key}: "{expected[key]}"{m.group(4)}'
            written.add(key)
        i += 1
    missing = [key for key in expected if key not in written]
    if missing:
        raise ValueError(f"template frontmatter colors missing {', '.join(missing)}")
    return "---\n" + "\n".join(fm_lines) + template[end:]


def _rewrite_frontmatter_colors(template: str, choice: dict) -> str:
    """Rewrite YAML frontmatter colors strictly by (mode, role) key name — never by old hex."""
    expected = {
        **{role: choice["colors"][role] for role in SEMANTIC_INK_ROLES},
        **{f"{role}-dark": choice["dark"][role] for role in SEMANTIC_INK_ROLES},
    }
    return _rewrite_frontmatter_color_map(template, expected, MODEL_SEMANTIC_INK)


def _render_semantic_ink(template: str, choice: dict, spec: dict) -> str:
    """Render a semantic-ink template strictly by (mode, role) without global hex replacement."""
    text = _rewrite_frontmatter_colors(template, choice)
    light_decls = _semantic_ink_css_decls(choice["colors"])
    dark_decls = _semantic_ink_css_decls(choice["dark"])
    blocks = {
        "colourway": _semantic_colourway_block(choice, spec, "light"),
        "colourway-dark": _semantic_colourway_block(choice, spec, "dark"),
        "tokens-css": f"```css\n{_css_blocks(light_decls, dark_decls)}\n```",
        "replacements": _semantic_replacements_block(choice),
        "contrast": _semantic_contrast_block(choice, "light"),
        "contrast-dark": _semantic_contrast_block(choice, "dark"),
    }
    return _fill_blocks(text, blocks)


def _native_glass_colourway_block(choice: dict, spec: dict, group: str) -> str:
    if choice["kind"] == "preset":
        label = spec["presets"][choice["palette"]]["label"]
        title = f"`{choice['palette']}` ({label['zh']} / {label['en']})"
    else:
        title = f"`{choice['palette']}` (derived hue {choice['hue']})"

    if group == "opaque":
        lines = [
            f"Opaque fallback groups (`alpha == 1.0`) for {title}.",
            "",
            "| Role | Light Opaque | Dark Opaque | OLED Pure Black |",
            "| --- | --- | --- | --- |",
        ]
        for role in NATIVE_GLASS_ROLES:
            lines.append(
                f"| `{role}` | `{choice['opaque']['light'][role]}` | "
                f"`{choice['opaque']['dark'][role]}` | `{choice['opaque']['oled'][role]}` |"
            )
        return "\n".join(lines)

    if group == "light":
        colors = choice["colors"]
        head = f"Colourway: {title} — Light translucent-reference (composited over `#F3F3F3`)."
    elif group == "dark":
        colors = choice["dark"]
        head = f"Dark translucent-reference of {title} (composited over `#202020`)."
    elif group == "oled":
        colors = choice["oled"]
        head = f"OLED Pure Black (`#000000`, `alpha == 1.0`) of {title}."
    else:
        raise ValueError(f"unknown native-glass colourway group {group!r}")

    lines = [head, ""]
    if group == "light":
        presets = ", ".join(f"`{name}`" for name in spec["presets"])
        lines.append(f"- Available presets: {presets}, or `hue:<0-359>`.")
        lines.append("")
    lines.extend(["| Role | Value |", "| --- | --- |"])
    for role in NATIVE_GLASS_ROLES:
        lines.append(f"| `{role}` | `{colors[role]}` |")
    return "\n".join(lines)


def _native_glass_contrast_block(choice: dict, group: str) -> str:
    def render_table(rows: list[dict], heading: str | None = None) -> list[str]:
        out: list[str] = []
        if heading:
            out.extend([heading, ""])
        out.extend(["| ID | 前景 | 背景 | 比值 | 门槛 | 用途 |", "| --- | --- | --- | --- | --- | --- |"])
        for row in rows:
            minimum = "只报告" if row["min"] is None else f"{row['min']:g}"
            out.append(
                f"| `{row['id']}` | {row['fg_label']} | {row['bg_label']} | "
                f"{row['ratio']:.2f} | {minimum} | {row['use']} |"
            )
        return out

    if group == "light":
        rows = _native_glass_gates(choice["colors"], "light", surface_mode="translucent")
        return "\n".join(render_table(rows, "Light translucent-reference contrast (composited over `#F3F3F3`):"))
    if group == "dark":
        rows = _native_glass_gates(choice["dark"], "dark", surface_mode="translucent")
        return "\n".join(render_table(rows, "Dark translucent-reference contrast (composited over `#202020`):"))
    if group == "oled":
        rows = _native_glass_gates(choice["oled"], "oled", surface_mode="opaque")
        return "\n".join(render_table(rows, "OLED Pure Black (`#000000`, `alpha == 1.0`) contrast:"))
    if group == "opaque":
        parts = [
            *render_table(
                _native_glass_gates(choice["opaque"]["light"], "light", surface_mode="opaque"),
                "Opaque fallback — Light (`alpha == 1.0`):",
            ),
            "",
            *render_table(
                _native_glass_gates(choice["opaque"]["dark"], "dark", surface_mode="opaque"),
                "Opaque fallback — Dark (`alpha == 1.0`):",
            ),
            "",
            *render_table(
                _native_glass_gates(choice["opaque"]["oled"], "oled", surface_mode="opaque"),
                "Opaque fallback — OLED Pure Black (`alpha == 1.0`):",
            ),
        ]
        return "\n".join(parts)
    raise ValueError(f"unknown native-glass contrast group {group!r}")


def _rewrite_frontmatter_native_glass_colors(template: str, choice: dict) -> str:
    """Rewrite YAML frontmatter colors strictly by (mode, role) key name for native-glass."""
    expected = {
        **{role: choice["colors"][role] for role in NATIVE_GLASS_ROLES},
        **{f"{role}-dark": choice["dark"][role] for role in NATIVE_GLASS_ROLES},
        **{f"{role}-oled": choice["oled"][role] for role in NATIVE_GLASS_ROLES},
    }
    return _rewrite_frontmatter_color_map(template, expected, MODEL_NATIVE_GLASS)


def _render_native_glass(template: str, choice: dict, spec: dict) -> str:
    """Render a native-glass template strictly by (mode, role) and all 8 managed blocks."""
    text = _rewrite_frontmatter_native_glass_colors(template, choice)
    blocks = {
        "colourway": _native_glass_colourway_block(choice, spec, "light"),
        "colourway-dark": _native_glass_colourway_block(choice, spec, "dark"),
        "colourway-oled": _native_glass_colourway_block(choice, spec, "oled"),
        "colourway-opaque": _native_glass_colourway_block(choice, spec, "opaque"),
        "contrast": _native_glass_contrast_block(choice, "light"),
        "contrast-dark": _native_glass_contrast_block(choice, "dark"),
        "contrast-oled": _native_glass_contrast_block(choice, "oled"),
        "contrast-opaque": _native_glass_contrast_block(choice, "opaque"),
    }
    return _fill_blocks(text, blocks)


def _air_bloom_colourway_block(choice: dict, spec: dict, theme: str = "light") -> str:
    dark = theme == "dark"
    colors = choice["dark"] if dark else choice["colors"]
    preset = spec["presets"][choice["palette"]]
    label = preset["label"]
    if dark:
        head = f"Dark group of `{choice['palette']}` ({label['zh']} / {label['en']})."
    else:
        head = f"Colourway: `{choice['palette']}` ({label['zh']} / {label['en']})."
    lines = [head, ""]
    if not dark:
        src = _source_summary(preset.get("source"))
        if src:
            lines.append(f"- Source: {src}.")
        presets = ", ".join(f"`{name}`" for name in spec["presets"])
        lines.append(f"- Available presets (curated-only): {presets}.")
        lines.append("")
    lines.extend(["| Role | Value |", "| --- | --- |"])
    for role in AIR_BLOOM_ROLES:
        lines.append(f"| `{role}` | `{colors[role]}` |")
    return "\n".join(lines)


def _air_bloom_contrast_block(choice: dict, theme: str = "light") -> str:
    dark = theme == "dark"
    colors = choice["dark"] if dark else choice["colors"]
    rows = _air_bloom_gates(colors, theme)
    by_id = {row["id"]: row for row in rows}
    group = "Dark group" if dark else "Light group"
    bloom_row = by_id["ink-bloom-worst"]
    bloom_note = (
        f"direct ink on worst raw bloom stop is {bloom_row['ratio']:.2f}:1 (>= 4.5:1)"
        if bloom_row["ratio"] >= TEXT_MIN
        else f"direct ink on worst raw bloom stop is {bloom_row['ratio']:.2f}:1 (< 4.5:1; place body text on protective surface)"
    )
    lead = (
        f"{group} worst-surface minimums over canvas and all three bloom stops: "
        f"ink on protective sheet {by_id['ink-surface-worst']['ratio']:.2f}:1, "
        f"muted on protective sheet {by_id['muted-surface-worst']['ratio']:.2f}:1, "
        f"control-edge {by_id['control-edge-surface-worst']['ratio']:.2f}:1 (>= 3:1), "
        f"accent-fill {by_id['accent-fill-surface-worst']['ratio']:.2f}:1 (>= 3:1), "
        f"on-accent {by_id['on-accent-accent-fill']['ratio']:.2f}:1 (>= 4.5:1), "
        f"accent-text {by_id['accent-text-surface-worst']['ratio']:.2f}:1 (>= 4.5:1); "
        f"{bloom_note}."
    )
    lines = [
        lead,
        "",
        "| ID | 前景 | 背景 | 比值 | 门槛 | 用途 |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        minimum = "只报告" if row["min"] is None else f"{row['min']:g}"
        lines.append(
            f"| `{row['id']}` | {row['fg_label']} | {row['bg_label']} | "
            f"{row['ratio']:.2f} | {minimum} | {row['use']} |"
        )
    return "\n".join(lines)


def _rewrite_frontmatter_air_bloom_colors(template: str, choice: dict) -> str:
    """Rewrite YAML frontmatter colors strictly by (mode, role) key name for air-bloom."""
    expected = {
        **{role: choice["colors"][role] for role in AIR_BLOOM_ROLES},
        **{f"{role}-dark": choice["dark"][role] for role in AIR_BLOOM_ROLES},
    }
    return _rewrite_frontmatter_color_map(template, expected, MODEL_AIR_BLOOM)


def _render_air_bloom(template: str, choice: dict, spec: dict) -> str:
    """Render an air-bloom template strictly by (mode, role) and all 5 managed blocks."""
    text = _rewrite_frontmatter_air_bloom_colors(template, choice)
    blocks = {
        "colourway": _air_bloom_colourway_block(choice, spec, "light"),
        "colourway-dark": _air_bloom_colourway_block(choice, spec, "dark"),
        "tokens-css": f"```css\n{_air_bloom_css_blocks(choice)}\n```",
        "contrast": _air_bloom_contrast_block(choice, "light"),
        "contrast-dark": _air_bloom_contrast_block(choice, "dark"),
    }
    return _fill_blocks(text, blocks)


def render(template: str, choice: dict, spec: dict) -> str:
    """Render a dial-enabled entry template for the chosen colourway."""
    model = model_of(spec)
    if model == MODEL_SEMANTIC_INK:
        return _render_semantic_ink(template, choice, spec)
    if model == MODEL_NATIVE_GLASS:
        return _render_native_glass(template, choice, spec)
    if model == MODEL_AIR_BLOOM:
        return _render_air_bloom(template, choice, spec)
    default = spec["default"]
    mapping = {
        **{_preset(default, spec)[role]: choice["colors"][role] for role in ROLES},
        **{_preset_dark(default, spec)[role]: choice["dark"][role] for role in ROLES},
    }
    pattern = re.compile("|".join(re.escape(h) for h in mapping))
    text = pattern.sub(lambda m: mapping[m.group(0)], template)
    blocks = {
        "colourway": colourway_block(choice, spec),
        "colourway-dark": colourway_block(choice, spec, "dark"),
        "contrast": contrast_block(choice, spec),
        "contrast-dark": contrast_block(choice, spec, "dark"),
    }
    return _fill_blocks(text, blocks)


def comment(choice: dict) -> str:
    """The line apply writes under the provenance comment."""
    reason = choice["reason"].replace("-->", "->")
    return f"<!-- palette: {choice['palette']}; reason: {reason} -->"


def format_text(entry_id: str, choice: dict, spec: dict) -> str:
    """The choice, then the colours and measured contrast rows of each group, light first."""
    model = model_of(spec)
    if model == MODEL_NATIVE_GLASS:
        roles = NATIVE_GLASS_ROLES
        role_width = max(len(role) for role in roles)
        sections = (
            ("", choice["colors"], _native_glass_gates(choice["colors"], "light", surface_mode="translucent")),
            ("dark ", choice["dark"], _native_glass_gates(choice["dark"], "dark", surface_mode="translucent")),
            ("oled ", choice["oled"], _native_glass_gates(choice["oled"], "oled", surface_mode="opaque")),
            ("opaque-light ", choice["opaque"]["light"], _native_glass_gates(choice["opaque"]["light"], "light", surface_mode="opaque")),
            ("opaque-dark ", choice["opaque"]["dark"], _native_glass_gates(choice["opaque"]["dark"], "dark", surface_mode="opaque")),
            ("opaque-oled ", choice["opaque"]["oled"], _native_glass_gates(choice["opaque"]["oled"], "oled", surface_mode="opaque")),
        )
    else:
        if model == MODEL_SEMANTIC_INK:
            roles = SEMANTIC_INK_ROLES
            role_width = max(len(role) for role in roles)
        elif model == MODEL_AIR_BLOOM:
            roles = AIR_BLOOM_ROLES
            role_width = max(len(role) for role in roles)
        else:
            roles = ROLES
            role_width = 12
        sections = (
            ("", choice["colors"], gates(choice["colors"], spec.get("fixed"), "light", model=model)),
            ("dark ", choice["dark"], gates(choice["dark"], spec.get("fixed"), "dark", model=model)),
        )

    lines = [f"entry: {entry_id}", f"palette: {choice['palette']} ({choice['reason']})"]
    lines.extend(f"note: {note}" for note in choice["notes"])
    for prefix, colors, rows in sections:
        lines.append(f"{prefix}colors:")
        lines.extend(f"  {role:<{role_width}} {colors[role]}" for role in roles)
        lines.append(f"{prefix}contrast:")
        width = max(len(row["id"]) for row in rows)
        for row in rows:
            verdict = "report" if row["pass"] is None else ("pass" if row["pass"] else "FAIL")
            minimum = f">= {row['min']:g}" if row["min"] is not None else ""
            lines.append(
                f"  {row['id']:<{width}} {row['fg']} on {row['bg']}  {row['ratio']:>5.2f}  "
                f"{minimum:<6}  {verdict}"
            )
    if model == MODEL_SEMANTIC_INK:
        lines.append("replacements:")
        for item in replacements(choice):
            if item["dark"] is None:
                target_str = f"light {_replacement_group(item['light'], sep='/')}"
            elif item["light"] is None:
                target_str = f"dark {_replacement_group(item['dark'], sep='/')}"
            else:
                target_str = (
                    f"light {_replacement_group(item['light'], sep='/')} | "
                    f"dark {_replacement_group(item['dark'], sep='/')}"
                )
            lines.append(f"  {item['from']} -> {item['role']:<11} {target_str}")
    return "\n".join(lines)


def as_json(entry_id: str, choice: dict, spec: dict) -> dict:
    """The choice and measured tables. The top-level colors and contrast are the light group."""
    model = model_of(spec)

    def table(colors: dict, theme: str, *, surface_mode: str = "translucent") -> list[dict]:
        return [
            {k: row[k] for k in ("id", "fg", "bg", "ratio", "min", "pass")}
            for row in gates(colors, spec.get("fixed"), theme, model=model, surface_mode=surface_mode)
        ]

    if model == MODEL_NATIVE_GLASS:
        return {
            "entry": entry_id,
            "model": MODEL_NATIVE_GLASS,
            "palette": choice["palette"],
            "reason": choice["reason"],
            "notes": choice["notes"],
            "colors": choice["colors"],
            "contrast": table(choice["colors"], "light", surface_mode="translucent"),
            "dark": {
                "colors": choice["dark"],
                "contrast": table(choice["dark"], "dark", surface_mode="translucent"),
            },
            "oled": {
                "colors": choice["oled"],
                "contrast": table(choice["oled"], "oled", surface_mode="opaque"),
            },
            "opaque": {
                "light": {
                    "colors": choice["opaque"]["light"],
                    "contrast": table(choice["opaque"]["light"], "light", surface_mode="opaque"),
                },
                "dark": {
                    "colors": choice["opaque"]["dark"],
                    "contrast": table(choice["opaque"]["dark"], "dark", surface_mode="opaque"),
                },
                "oled": {
                    "colors": choice["opaque"]["oled"],
                    "contrast": table(choice["opaque"]["oled"], "oled", surface_mode="opaque"),
                },
            },
        }

    if model == MODEL_AIR_BLOOM:
        preset = spec["presets"][choice["palette"]]
        return {
            "entry": entry_id,
            "model": MODEL_AIR_BLOOM,
            "palette": choice["palette"],
            "reason": choice["reason"],
            "notes": choice["notes"],
            "source": preset.get("source"),
            "colors": choice["colors"],
            "contrast": table(choice["colors"], "light"),
            "dark": {"colors": choice["dark"], "contrast": table(choice["dark"], "dark")},
        }

    if model == MODEL_SEMANTIC_INK:
        preset = spec["presets"][choice["palette"]]
        return {
            "entry": entry_id,
            "model": MODEL_SEMANTIC_INK,
            "palette": choice["palette"],
            "reason": choice["reason"],
            "notes": choice["notes"],
            "source": preset.get("source"),
            "colors": choice["colors"],
            "contrast": table(choice["colors"], "light"),
            "dark": {"colors": choice["dark"], "contrast": table(choice["dark"], "dark")},
            "replacements": replacements(choice),
        }

    return {
        "entry": entry_id,
        "palette": choice["palette"],
        "reason": choice["reason"],
        "notes": choice["notes"],
        "colors": choice["colors"],
        "contrast": table(choice["colors"], "light"),
        "dark": {"colors": choice["dark"], "contrast": table(choice["dark"], "dark")},
    }
