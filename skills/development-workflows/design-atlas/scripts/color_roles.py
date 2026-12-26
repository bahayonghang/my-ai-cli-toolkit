"""Semantic pairs shared by seed output and Design Contract checks."""
from __future__ import annotations

from typing import NamedTuple

from palette import EDGE_MIN, SEMANTIC_SURFACES, TEXT_MIN

FAMILIES = ("accent", "success", "warning", "danger", "info")


class ColorPair(NamedTuple):
    fg_role: str
    bg_role: str
    minimum: float | None = TEXT_MIN
    state: str = "default"

    def evidence(self, mode: str, fg: str | None, bg: str | None, ratio: float | None) -> dict:
        if ratio is None:
            status = "unverified"
        elif self.minimum is None:
            status = "report_only"
        else:
            status = "pass" if ratio >= self.minimum else "fail"
        return {
            "mode": mode, "state": self.state, "fg_role": self.fg_role, "bg_role": self.bg_role,
            "fg": fg, "bg": bg, "ratio": ratio, "min": self.minimum, "status": status,
        }


PAIRS = (
    *(ColorPair(fg, bg) for fg in ("ink", "muted", *(f"{f}-text" for f in FAMILIES))
      for bg in SEMANTIC_SURFACES),
    *(ColorPair(f"{f}-text", f"{f}-wash", state="selected" if f == "accent" else "default")
      for f in FAMILIES),
    *(ColorPair(f"on-{f}", f"{f}-fill") for f in FAMILIES),
    ColorPair("on-accent", "accent-hover", state="hover"),
    ColorPair("on-accent", "accent-pressed", state="pressed"),
    *(ColorPair("control-edge", bg, EDGE_MIN) for bg in SEMANTIC_SURFACES),
    *(ColorPair("focus", bg, EDGE_MIN, "focus-visible") for bg in SEMANTIC_SURFACES),
    *(ColorPair("border-subtle", bg, None) for bg in SEMANTIC_SURFACES),
)
ROLES = frozenset(role for pair in PAIRS for role in (pair.fg_role, pair.bg_role))
