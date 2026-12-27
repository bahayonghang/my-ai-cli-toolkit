"""Standalone sRGB seed palettes. No catalog, project scanner or external inputs."""
from __future__ import annotations

import re

import palette
from color_roles import FAMILIES, PAIRS, ROLES

BLACK = "#000000"


def _status_hues(chroma: float, hue: float, notes: list[str]) -> dict:
    # Choose independent risk families before making tones. This is a design
    # precaution, not a numeric accessibility gate.
    hues = {"success": 150, "warning": 85, "danger": 25, "info": 250}
    if not chroma:
        notes.append("Near gray (C < 0.03): ignore hue for derived accents and neutral surfaces.")
    else:
        if palette.hue_distance(hue, hues["danger"]) < 40:
            hues["danger"] = 320 if 5 <= hue < 65 else 55
            notes.append(
                "DA10 danger hue conflict: keep the brand for actions; "
                "use a separate danger hue and an explicit Delete label."
            )
        if palette.hue_distance(hue, hues["warning"]) < 40:
            hues["warning"] = 108 if hue < 80 else 50
            notes.append(
                "DA10 warning hue conflict: reserve the brand for actions; "
                "mark warnings with a separate hue and a warning icon."
            )
    return hues


def _foreground(fill: str) -> str:
    # max keeps the first candidate on a tie.
    return max((BLACK, palette.WHITE), key=lambda fg: palette.contrast(fg, fill))


def _interactions(lch: tuple[float, float, float], fg: str, dark: bool) -> tuple[str, str]:
    # Keep one direction and the same label colour through both interactions.
    # At black L=0.05 still rounds to #000000 in 8-bit sRGB.
    lightness, chroma, hue = lch
    step = 0.12 if lightness < 0.16 else 0.055
    delta = step if dark else -step

    def states(offset: float) -> tuple[str, str]:
        return (palette.oklch_to_hex(lightness + offset, chroma, hue),
                palette.oklch_to_hex(lightness + 2 * offset, chroma, hue))

    if 0 <= lightness + 2 * delta <= 1:
        preferred = states(delta)
        if all(palette.contrast(fg, c) >= palette.TEXT_MIN for c in preferred):
            return preferred
    # Reverse at a lightness limit or the AA floor. The final matrix still
    # measures both roles and reports any failure before CSS can be printed.
    return states(-delta)


def _colors(
    seed: str, lch: tuple[float, float, float], hues: dict, mode: str,
    adjustments: list[dict], notes: list[str],
) -> dict:
    lightness, chroma, hue = lch
    dark = mode == "dark"

    def neutral(level: float) -> str:
        return palette.oklch_to_hex(level, min(chroma, 0.009), hue)

    colors = {
        "canvas": neutral(min(lightness, 0.16) if dark else 0.95),
        "surface": neutral(0.21 if dark else 0.98),
        "surface-raised": neutral(0.26 if dark else 1),
        "ink": neutral(0.95 if dark else 0.22),
        "muted": neutral(0.74 if dark else 0.47),
        "control-edge": neutral(0.64 if dark else 0.56),
        "border-subtle": neutral(0.34 if dark else 0.88),
    }
    for family in FAMILIES:
        accent = family == "accent"
        h = hue if accent else hues[family]
        c = chroma if accent else 0.16
        fill = seed if accent else palette.oklch_to_hex(0.72 if dark else 0.56, c, h)
        colors[f"{family}-fill"] = fill
        colors[f"on-{family}"] = _foreground(fill)
        if not accent:
            colors[f"{family}-text"] = palette.oklch_to_hex(0.82 if dark else 0.43, c, h)
        colors[f"{family}-wash"] = palette.oklch_to_hex(0.32 if dark else 0.93, min(c, 0.05), h)
    colors["accent-hover"], colors["accent-pressed"] = _interactions(lch, colors["on-accent"], dark)
    for role in ("focus", "accent-text"):
        pairs = [p for p in PAIRS if p.fg_role == role]
        color = seed
        for step in range(1, 41):
            if all(palette.contrast(color, colors[p.bg_role]) >= p.minimum for p in pairs):
                break
            level = lightness + (step if dark else -step) / 40
            color = palette.oklch_to_hex(max(0, min(1, level)), chroma, hue)
        colors[role] = color
        if color != seed:
            adjustments.append({
                "mode": mode, "role": role, "original": seed, "final": color,
                "reason": (
                    f"Shift OKLCH lightness for {pairs[0].minimum:g}:1 on all applicable backgrounds; "
                    "reduce chroma only where needed to fit sRGB."
                ),
            })

    surfaces = [
        s for s in palette.SEMANTIC_SURFACES if palette.contrast(seed, colors[s]) < palette.EDGE_MIN
    ]
    if surfaces:
        notes.append(
            f"{mode}: accent-fill can blend into {', '.join(surfaces)}. Keep the label; "
            "use control-edge where the outline identifies the button. Verify actual adjacent colours in the UI."
        )
    return colors


def generate(seed: str) -> dict:
    lightness, chroma, hue = palette.hex_to_oklch(seed)
    lch = (lightness, 0.0, 0.0) if chroma < 0.03 else (lightness, chroma, hue)
    adjustments = []
    notes = [
        "Mark selected items with a check icon plus accent-text on accent-wash. "
        "Use distinct action and risk labels or icons, never colour alone.",
        "Offset the focus ring so it meets the surface, not the control fill. "
        "These checks cover declared opaque pairs only, not a rendered UI.",
    ]
    hues = _status_hues(lch[1], lch[2], notes)
    light = _colors(seed, lch, hues, "light", adjustments, notes)
    dark = _colors(seed, lch, hues, "dark", adjustments, notes)
    notes.insert(0, (
        f"Keep {seed} as accent-fill. Use {light['on-accent']} for on-accent: "
        f"black {palette.contrast(BLACK, seed):.4f}:1, white {palette.contrast(palette.WHITE, seed):.4f}:1. "
        "Hover and pressed change lightness, not label colour."
    ))
    return {
        "kind": "seed", "schema_version": 1, "seed": seed,
        "colors": light, "dark": {"colors": dark},
        "notes": notes, "adjustments": adjustments,
    }


def contrast_rows(mode: str, colors: dict) -> list[dict]:
    """Always measure the entire matrix from the final quantized role values."""
    valid = {
        role: value for role, value in colors.items()
        if role in ROLES and isinstance(value, str) and re.fullmatch(r"#[0-9A-F]{6}", value)
    }
    rows = []
    for pair in PAIRS:
        fg, bg = valid.get(pair.fg_role), valid.get(pair.bg_role)
        ratio = palette.contrast(fg, bg) if fg and bg else None
        rows.append(pair.evidence(mode, fg, bg, ratio))
    return rows


def format_row(row: dict) -> str:
    ratio = f"{row['ratio']:.4f}:1" if row["ratio"] is not None else "n/a"
    limit = f" (min {row['min']:g}:1)" if row["min"] is not None else ""
    return (
        f"{row['mode']} {row['state']} {row['fg_role']}/{row['bg_role']}  "
        f"{row['fg']} on {row['bg']}  {ratio}{limit}  {row['status']}"
    )


def format_text(result: dict) -> str:
    lines = [f"seed: {result['seed']}", *result["notes"]]
    for change in result["adjustments"]:
        lines.append(
            f"{change['mode']} {change['role']}: {change['original']} -> {change['final']}. "
            f"{change['reason']}"
        )
    for mode, group in (("light", result), ("dark", result["dark"])):
        lines.append(f"{mode} colors:")
        lines.extend(f"  {role}: {value}" for role, value in group["colors"].items())
        lines.append(f"{mode} contrast:")
        lines.extend(f"  {format_row(row)}" for row in group["contrast"])
    return "\n".join(lines)
