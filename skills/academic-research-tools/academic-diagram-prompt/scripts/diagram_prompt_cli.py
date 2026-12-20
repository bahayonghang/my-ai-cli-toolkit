#!/usr/bin/env python3
"""Zero-dependency deterministic Diagram Blueprint validator, compiler, delta-checker, and prompt linter.

Exit codes:
  0: Validation, compilation, delta check, or lint passed.
  1: Semantic validation, delta invariant, or lint rule failure.
  2: CLI argument error, missing/unreadable input, invalid UTF-8, or malformed JSON.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Sequence

POSITIVE_START = "[POSITIVE_PROMPT_START]"
POSITIVE_END = "[POSITIVE_PROMPT_END]"
NEGATIVE_START = "[NEGATIVE_CONSTRAINTS_START]"
NEGATIVE_END = "[NEGATIVE_CONSTRAINTS_END]"

MAX_LABEL_WORDS = 15
MAX_POSITIVE_WORDS = 450
MAX_SENTENCE_WORDS = 95
EDGES_PER_SENTENCE = 3

HEX_COLOR_PATTERN = re.compile(r"^#[0-9A-Fa-f]{6}$")
ASPECT_RATIO_PATTERN = re.compile(r"^(\d+(?:\.\d+)?):(\d+(?:\.\d+)?)$")

FORBIDDEN_BLUEPRINT_KEYS = {
    "api_key",
    "openrouter_api_key",
    "google_api_key",
    "openai_api_key",
    "raw_latex",
    "in_image_caption",
    "figure_caption",
    "black_background",
    "photorealistic_background",
    "watermark",
}

REQUIRED_REFERENCE_STYLE_FIELDS = (
    "canvas_tone",
    "container_grammar",
    "palette_roles",
    "typography_grammar",
    "connector_grammar",
    "layout_rhythm",
)

FORBIDDEN_REFERENCE_STYLE_KEYS = {
    "copied_labels",
    "source_labels",
    "source_topology",
    "source_edges",
    "source_data",
    "source_numbers",
    "source_image_path",
    "original_caption",
}

ALLOWED_EDGE_STYLES = {
    "solid",
    "dashed",
    "dotted",
    "orthogonal",
    "curved",
    "bidirectional",
    "residual",
    "feedback",
    "skip",
}

PRESETS: dict[str, dict[str, str]] = {
    "telescoping-blueprint": {
        "display_name": "Telescoping Vector Blueprint",
        "grammar": (
            "pure white canvas with crisp thin dark-slate borders on pure white operator cards, "
            "subtle light-grey macro containers for outer grouping, dashed zoom-cone callout lines "
            "connecting zoomed module insets, crisp geometric sans-serif typography, and uniform "
            "thin solid vector arrows with dashed secondary paths"
        ),
    },
    "soft-zone-pastel": {
        "display_name": "Soft-Zone Pastel Pipeline",
        "grammar": (
            "pure white canvas partitioned into low-saturation pastel semantic zones with soft "
            "rounded corners, pure white inner operator pills with crisp dark-slate borders, "
            "top-aligned bold zone headers, crisp geometric sans-serif typography, and uniform "
            "thin solid dark-slate vector arrows with dashed auxiliary supervision links"
        ),
    },
    "token-flow": {
        "display_name": "High-Contrast Token Flow",
        "grammar": (
            "pure white canvas with light-neutral horizontal sequence trays holding compact "
            "saturated rounded token chips, compact dark-charcoal frozen-backbone anchor blocks "
            "carrying crisp white labels strictly inside the small frozen chip, clean geometric "
            "sans-serif typography, and uniform thin solid projection arrows with fine dashed "
            "cross-attention links"
        ),
    },
    "closed-loop-grid": {
        "display_name": "Purified Closed-Loop System Grid",
        "grammar": (
            "pure white canvas organized into crisp orthogonal rectangular grid frames with clean "
            "white vector engineering blocks, uniform horizontal sans-serif typography, orthogonal "
            "thin solid forward signal arrows, and clearly distinct dashed feedback and "
            "optimization return paths"
        ),
    },
    "reference-led": {
        "display_name": "Reference-Led Visual Grammar",
        "grammar": "",
    },
}

ARCHETYPES: dict[str, dict[str, str]] = {
    "pipeline": {
        "display_name": "Overall Framework / Pipeline",
        "default_aspect_ratio": "16:9",
        "composition": "horizontal staged pipeline arranged cleanly across aligned left-to-right bands",
    },
    "neural-architecture": {
        "display_name": "Neural / Modular Architecture",
        "default_aspect_ratio": "16:9",
        "composition": "structured multi-branch neural architecture detailing encoders, core operators, fusion gates, and output heads",
    },
    "telescoping-mechanism": {
        "display_name": "Core Trunk + Dashed Zoom-Cone Mechanism Inset",
        "default_aspect_ratio": "2:1",
        "composition": "compact macro pipeline connected by dashed zoom-cone callout lines to an expanded internal mechanism panel",
    },
    "isomorphic-comparison": {
        "display_name": "Isomorphic Side-by-Side Comparison / Paradigm Evolution",
        "default_aspect_ratio": "21:9",
        "composition": "isomorphic parallel side-by-side panels with matched framing contrasting baseline paradigms against the proposed method",
    },
    "closed-loop-system": {
        "display_name": "Closed-Loop Control / Industrial CPS",
        "default_aspect_ratio": "16:9",
        "composition": "disciplined rectangular grid of forward plant and controller blocks linked with explicit dashed feedback loops",
    },
    "token-sequence": {
        "display_name": "Token / Multimodal Sequence Flow",
        "default_aspect_ratio": "21:9",
        "composition": "wide horizontal sequence trays routing discrete multimodal token chips through frozen and trainable blocks",
    },
    "graphical-abstract": {
        "display_name": "Graphical Abstract & Survey Taxonomy",
        "default_aspect_ratio": "16:9",
        "composition": "high-level visual thesis linking problem context, structured core mechanism or taxonomy branches, and key scientific takeaway",
    },
}

PALETTES: dict[str, dict[str, str]] = {
    "okabe-ito": {
        "display_name": "Okabe-Ito Colorblind-Safe",
        "description": (
            "Okabe-Ito colorblind-safe accents: deep blue (#0072B2) for primary encoders, "
            "vermilion (#D55E00) for core novel modules, bluish green (#009E73) for fusion or "
            "output heads, and muted neutral slate (#4A5568) for structural borders and connectors"
        ),
    },
    "navy-coral": {
        "display_name": "Navy & Coral Academic",
        "description": (
            "Navy-Coral academic accents: deep navy (#1B365D) for structural backbones, "
            "muted coral (#E05A47) for core novel modules, steel blue (#4A7C9B) for secondary "
            "branches, pale blue-grey wash (#E8EEF5) for light region fills, and slate (#4A5568) "
            "for borders and connectors"
        ),
    },
    "teal-amber": {
        "display_name": "Teal & Amber Academic",
        "description": (
            "Teal-Amber academic accents: deep teal (#0F766E) for primary stages, warm amber "
            "(#D97706) for novel gating or emphasis modules, clean cyan (#0284C7) for auxiliary "
            "streams, pale mint tint (#ECFDF5) for soft zone fills, and slate (#475569) for "
            "borders and connectors"
        ),
    },
    "minimal-grey": {
        "display_name": "Minimal Monochrome Grey + Single Accent",
        "description": (
            "Minimal Grey scholarly restraint: charcoal ink (#1F2937) for typography, mid grey "
            "(#6B7280) and pale fill (#F3F4F6) for standard containers, hairline borders (#D1D5DB), "
            "and a single deep blue accent (#0072B2) reserved strictly for the core novel module"
        ),
    },
    "custom": {
        "display_name": "Custom Hex Palette",
        "description": "",
    },
}

MICRO_VISUALS: dict[str, str] = {
    "waveform": "crisp monochrome time-series waveform icon",
    "fft-spectrum": "clean vertical spectral-bar FFT mini-plot",
    "attention-heatmap": "compact dual-tone square attention-weight matrix grid",
    "tensor-slab": "flat layered multi-channel rectangular tensor slice icon",
    "token-tray": "aligned row of uniform rounded token chips",
    "gate-sum": "minimalist circular arithmetic junction icon",
    "distribution-curve": "clean unimodal density curve glyph",
    "graph-nodes": "minimalist four-node connected graph glyph",
    "trapezoid-block": "tapered flat vector encoder-decoder trapezoid glyph",
    "feedback-loop": "compact circular comparator with dashed return arc",
}

DEFAULT_NEGATIVE_ITEMS = [
    "black background",
    "dark mode canvas",
    "neon or rainbow gradients",
    "3D extruded bevels or glossy drop shadows",
    "photorealistic textures, stock photos, or UI screenshots",
    "brand logos, mascots, clipart, or badge clutter",
    'in-image "Figure 1:" captions or title banners',
    "raw LaTeX syntax, backslashes, or literal underscores",
    "prose paragraphs exceeding 15 words inside boxes",
    "mixed arrow styles or inconsistent stroke weights",
    "rotated 90-degree vertical text or overlapping labels",
    "engineering scaffolding such as DataLoader, Trainer, Logger, or ConfigParser",
    "hallucinated modules not listed in the closed visible text",
]

RAW_LATEX_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("raw_latex_command", re.compile(r"\\[A-Za-z]{2,}\b")),
    ("raw_latex_brace_script", re.compile(r"[_^]\{[^}\n]+\}")),
    ("raw_latex_underscore_subscript", re.compile(r"(?<![A-Za-z0-9_])[A-Za-z]_[A-Za-z0-9]{1,8}(?![A-Za-z0-9_])")),
    ("raw_latex_math_delim", re.compile(r"\$\$[^$\n]+\$\$|\$[^$\n]{1,80}\$|\\\(|\\\)|\\\[|\\\]")),
]

MARKDOWN_ARTIFACT_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("markdown_section_divider", re.compile(r"={3,}\s*[^=\n]+={3,}")),
    ("markdown_heading", re.compile(r"(?m)^\s*#{1,6}\s+\S")),
    ("markdown_bullet_list", re.compile(r"(?m)^\s*(?:[-*•]|\d+\.)\s+\S")),
    ("markdown_code_fence", re.compile(r"```")),
    ("markdown_bold", re.compile(r"\*\*[^*\n]+\*\*")),
]

NEGATION_LEAK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "negation_style_leak",
        re.compile(
            r"(?i)\b(?:do not|don't|never|avoid|without|forbid(?:den)?|prohibit(?:ed)?)\s+"
            r"(?:(?:draw|use|include|add|render|show|apply|make|put|display|mix)\s+)?"
            r"(?:any\s+)?(?:black|dark|neon|rainbow|3d|gradient|gradients|shadow|shadows|"
            r"drop shadows?|clutter|caption|captions|watermark|watermarks|photo|photos|"
            r"mascot|mascots|clipart|bevels?|glossy|mixed arrows?|text clutter|background|"
            r"brand logos?|logos?|badges?|vertical text|rotated text|ui screenshots?)"
        ),
    ),
    (
        "negation_no_style_leak",
        re.compile(
            r"(?i)\bno\s+(?:black background|dark background|dark mode|neon|rainbow|gradients?|3d|"
            r"drop shadows?|shadows?|watermarks?|captions?|clutter|mascots?|photos?|"
            r"brand logos?|logos?|badges?|mixed arrows?|vertical text|rotated text)"
        ),
    ),
]

FORBIDDEN_VISUAL_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("black_background", re.compile(r"(?i)\b(?:black background|dark background|dark mode|dark canvas|pitch-black)\b")),
    (
        "forbidden_visual_style",
        re.compile(
            r"(?i)\b(?:neon glow|neon colors?|rainbow gradient|3d glossy|3d extruded|"
            r"drop shadow|photorealistic|stock photo|ui screenshot|powerpoint gradient|"
            r"clipart|mascot|watermark|comic style|rotated 90-degree vertical text)\b"
        ),
    ),
]

SCAFFOLDING_PATTERN = re.compile(
    r"(?i)\b(?:DataLoader|ConfigParser|Logger|LoggingHandler|BaseTrainer|Trainer|"
    r"Checkpointer|ArgParser|ArgumentParser|CLIParser|Serializer|Deserializer|"
    r"FileReader|JSONParser|HTTPClient|DatabaseConnector|ThreadPool|MutexLock|"
    r"EnvLoader|PipelineRunner|HelperClass)\b"
)

IN_IMAGE_CAPTION_PATTERN = re.compile(
    r"(?i)(?:\b(?:Figure|Fig\.?)\s*\d+\s*[:.\-]|图\s*\d+\s*[：:.])"
)


@dataclass
class Diagnostic:
    code: str
    message: str
    location: str = "document"


class InputError(Exception):
    """Raised on CLI/file/encoding/JSON input failures (exit code 2)."""


class StrictArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        sys.stderr.write(f"error: {message}\n")
        raise SystemExit(2)


def configure_stdio() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", newline="\n")


def read_utf8_input(source: str) -> str:
    if source == "-":
        raw = sys.stdin.buffer.read()
    else:
        path = Path(source)
        if not path.exists():
            raise InputError(f"Input file not found: {source}")
        if path.is_dir():
            raise InputError(f"Input path is a directory: {source}")
        try:
            raw = path.read_bytes()
        except OSError as exc:
            raise InputError(f"Failed to read input file {source}: {exc}") from exc
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise InputError(f"Input is not valid UTF-8: {exc}") from exc


def write_utf8_lf(output_path: str, content: str) -> None:
    target = Path(output_path)
    if target.exists() and target.is_dir():
        raise InputError(f"Output path is a directory: {output_path}")
    normalized = content.replace("\r\n", "\n").replace("\r", "\n")
    if not normalized.endswith("\n"):
        normalized += "\n"
    try:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(normalized, encoding="utf-8", newline="\n")
    except OSError as exc:
        raise InputError(f"Failed to write output file {output_path}: {exc}") from exc


def count_words(text: str) -> int:
    tokens = re.findall(r"[A-Za-z0-9_ℝ×^()+\-/.]+|[\u4e00-\u9fff]", text)
    return len(tokens)


def parse_aspect_ratio(value: str) -> tuple[float, float] | None:
    match = ASPECT_RATIO_PATTERN.fullmatch(value.strip())
    if not match:
        return None
    w = float(match.group(1))
    h = float(match.group(2))
    if w <= 0 or h <= 0:
        return None
    return w, h


def scan_positive_rules(text: str, location: str, *, enforce_label_budget: bool = False) -> list[Diagnostic]:
    """Single source of truth for positive-zone lexical & invariant checks."""
    issues: list[Diagnostic] = []
    for code, pattern in RAW_LATEX_PATTERNS:
        m = pattern.search(text)
        if m:
            issues.append(
                Diagnostic(
                    code=code,
                    message=f"Raw LaTeX token '{m.group(0)}' violates Printable Glyph Form.",
                    location=location,
                )
            )
    for code, pattern in MARKDOWN_ARTIFACT_PATTERNS:
        m = pattern.search(text)
        if m:
            issues.append(
                Diagnostic(
                    code=code,
                    message=f"Markdown structural artifact '{m.group(0).strip()}' is forbidden in positive content.",
                    location=location,
                )
            )
    for code, pattern in NEGATION_LEAK_PATTERNS:
        m = pattern.search(text)
        if m:
            issues.append(
                Diagnostic(
                    code=code,
                    message=f"Negated style phrasing '{m.group(0)}' violates Positive-Negative Isolation.",
                    location=location,
                )
            )
    for code, pattern in FORBIDDEN_VISUAL_PATTERNS:
        m = pattern.search(text)
        if m:
            issues.append(
                Diagnostic(
                    code=code,
                    message=f"Forbidden visual token '{m.group(0)}' is disallowed in positive content.",
                    location=location,
                )
            )
    scaff = SCAFFOLDING_PATTERN.search(text)
    if scaff:
        issues.append(
            Diagnostic(
                code="engineering_scaffolding",
                message=f"Engineering scaffolding identifier '{scaff.group(0)}' must be stripped.",
                location=location,
            )
        )
    cap = IN_IMAGE_CAPTION_PATTERN.search(text)
    if cap:
        issues.append(
            Diagnostic(
                code="in_image_caption",
                message=f"In-image figure caption '{cap.group(0)}' is forbidden.",
                location=location,
            )
        )
    if enforce_label_budget and count_words(text) > MAX_LABEL_WORDS:
        issues.append(
            Diagnostic(
                code="verbose_label",
                message=f"Label exceeds {MAX_LABEL_WORDS}-word conciseness budget ({count_words(text)} words).",
                location=location,
            )
        )
    return issues


def validate_blueprint(data: Any) -> list[Diagnostic]:
    issues: list[Diagnostic] = []
    if not isinstance(data, dict):
        return [Diagnostic(code="invalid_root", message="Diagram Blueprint must be a JSON object.")]

    for key in sorted(set(data.keys()) & FORBIDDEN_BLUEPRINT_KEYS):
        issues.append(
            Diagnostic(
                code="forbidden_field",
                message=f"Forbidden blueprint field '{key}' is not permitted.",
                location=key,
            )
        )

    for field in ("title", "purpose", "archetype", "preset", "reading_order"):
        val = data.get(field)
        if not isinstance(val, str) or not val.strip():
            issues.append(
                Diagnostic(
                    code="missing_required_field",
                    message=f"Required non-empty string field '{field}' is missing.",
                    location=field,
                )
            )

    locked_fields = data.get("locked_fields")
    if locked_fields is not None:
        if not isinstance(locked_fields, list) or not all(
            isinstance(item, str) and item.strip() for item in locked_fields
        ):
            issues.append(
                Diagnostic(
                    code="invalid_locked_fields",
                    message="'locked_fields' must be a list of non-empty field name strings.",
                    location="locked_fields",
                )
            )

    archetype = data.get("archetype")
    if isinstance(archetype, str) and archetype.strip() and archetype not in ARCHETYPES:
        issues.append(
            Diagnostic(
                code="unregistered_archetype",
                message=f"Archetype '{archetype}' is not registered (allowed: {', '.join(sorted(ARCHETYPES))}).",
                location="archetype",
            )
        )

    preset = data.get("preset")
    if isinstance(preset, str) and preset.strip() and preset not in PRESETS:
        issues.append(
            Diagnostic(
                code="unregistered_preset",
                message=f"Visual Grammar Preset '{preset}' is not registered (allowed: {', '.join(sorted(PRESETS))}).",
                location="preset",
            )
        )

    palette = data.get("palette", "okabe-ito")
    if not isinstance(palette, str) or palette not in PALETTES:
        issues.append(
            Diagnostic(
                code="unregistered_palette",
                message=f"Palette '{palette}' is not registered (allowed: {', '.join(sorted(PALETTES))}).",
                location="palette",
            )
        )
    elif palette == "custom":
        custom_hex = data.get("custom_hex")
        if (
            not isinstance(custom_hex, list)
            or not (2 <= len(custom_hex) <= 5)
            or not all(isinstance(c, str) and HEX_COLOR_PATTERN.fullmatch(c.strip()) for c in custom_hex)
        ):
            issues.append(
                Diagnostic(
                    code="invalid_custom_hex",
                    message="Palette 'custom' requires 'custom_hex' with 2 to 5 valid #RRGGBB hex colors.",
                    location="custom_hex",
                )
            )

    if preset == "reference-led":
        ref_style = data.get("reference_style")
        if not isinstance(ref_style, dict):
            issues.append(
                Diagnostic(
                    code="missing_reference_style",
                    message="Preset 'reference-led' requires a structured 'reference_style' object.",
                    location="reference_style",
                )
            )
        else:
            for bad_key in sorted(set(ref_style.keys()) & FORBIDDEN_REFERENCE_STYLE_KEYS):
                issues.append(
                    Diagnostic(
                        code="reference_isolation_violation",
                        message=(
                            f"Forbidden key '{bad_key}' inside 'reference_style': "
                            "only visual grammar may be transferred, never source labels, data, or topology."
                        ),
                        location=f"reference_style.{bad_key}",
                    )
                )
            for req_key in REQUIRED_REFERENCE_STYLE_FIELDS:
                val = ref_style.get(req_key)
                if not isinstance(val, str) or not val.strip():
                    issues.append(
                        Diagnostic(
                            code="missing_reference_style_field",
                            message=f"Required 'reference_style.{req_key}' field is missing or empty.",
                            location=f"reference_style.{req_key}",
                        )
                    )
                else:
                    issues.extend(scan_positive_rules(val, f"reference_style.{req_key}"))

    aspect_ratio = data.get("aspect_ratio")
    if aspect_ratio is not None:
        parsed_ratio = parse_aspect_ratio(aspect_ratio) if isinstance(aspect_ratio, str) else None
        if parsed_ratio is None:
            issues.append(
                Diagnostic(
                    code="invalid_aspect_ratio",
                    message=f"Aspect ratio '{aspect_ratio}' must match positive W:H format (e.g. 16:9, 2:1, 21:9).",
                    location="aspect_ratio",
                )
            )
        elif parsed_ratio[0] == parsed_ratio[1]:
            justification = data.get("aspect_ratio_justification")
            if not isinstance(justification, str) or not justification.strip():
                issues.append(
                    Diagnostic(
                        code="unjustified_square_ratio",
                        message="Square (1:1-equivalent) aspect ratio requires explicit 'aspect_ratio_justification' (wide double-column ratios are default).",
                        location="aspect_ratio",
                    )
                )

    for text_field in ("title", "purpose", "reading_order"):
        val = data.get(text_field)
        if isinstance(val, str) and val.strip():
            issues.extend(
                scan_positive_rules(
                    val,
                    text_field,
                    enforce_label_budget=(text_field in ("title", "reading_order")),
                )
            )

    regions = data.get("regions")
    region_ids: set[str] = set()
    if not isinstance(regions, list) or not regions:
        issues.append(Diagnostic(code="missing_regions", message="'regions' must be a non-empty list.", location="regions"))
    else:
        for idx, region in enumerate(regions):
            loc = f"regions[{idx}]"
            if not isinstance(region, dict):
                issues.append(Diagnostic(code="invalid_region", message="Region entry must be an object.", location=loc))
                continue
            rid = region.get("id")
            rlabel = region.get("label")
            if not isinstance(rid, str) or not rid.strip():
                issues.append(Diagnostic(code="missing_region_id", message="Region requires non-empty string 'id'.", location=loc))
            elif rid in region_ids:
                issues.append(Diagnostic(code="duplicate_region_id", message=f"Duplicate region id '{rid}'.", location=loc))
            else:
                region_ids.add(rid)
            if not isinstance(rlabel, str) or not rlabel.strip():
                issues.append(Diagnostic(code="missing_region_label", message="Region requires non-empty string 'label'.", location=loc))
            else:
                issues.extend(scan_positive_rules(rlabel, f"{loc}.label", enforce_label_budget=True))

    nodes = data.get("nodes")
    node_ids: set[str] = set()
    node_labels: list[str] = []
    if not isinstance(nodes, list) or not nodes:
        issues.append(Diagnostic(code="missing_nodes", message="'nodes' must be a non-empty list.", location="nodes"))
    else:
        for idx, node in enumerate(nodes):
            loc = f"nodes[{idx}]"
            if not isinstance(node, dict):
                issues.append(Diagnostic(code="invalid_node", message="Node entry must be an object.", location=loc))
                continue
            nid = node.get("id")
            nregion = node.get("region")
            nlabel = node.get("label")
            if not isinstance(nid, str) or not nid.strip():
                issues.append(Diagnostic(code="missing_node_id", message="Node requires non-empty string 'id'.", location=loc))
            elif nid in node_ids:
                issues.append(Diagnostic(code="duplicate_node_id", message=f"Duplicate node id '{nid}'.", location=loc))
            else:
                node_ids.add(nid)
            if not isinstance(nregion, str) or nregion not in region_ids:
                issues.append(
                    Diagnostic(
                        code="dangling_node_region",
                        message=f"Node '{nid}' references unknown region '{nregion}'.",
                        location=f"{loc}.region",
                    )
                )
            if not isinstance(nlabel, str) or not nlabel.strip():
                issues.append(Diagnostic(code="missing_node_label", message="Node requires non-empty string 'label'.", location=loc))
            else:
                node_labels.append(nlabel.strip())
                issues.extend(scan_positive_rules(nlabel, f"{loc}.label", enforce_label_budget=True))
            if "locked" in node and not isinstance(node["locked"], bool):
                issues.append(
                    Diagnostic(
                        code="invalid_locked_flag",
                        message=f"Node '{nid}' 'locked' flag must be a boolean.",
                        location=f"{loc}.locked",
                    )
                )
            mv = node.get("micro_visual")
            if mv is not None:
                if not isinstance(mv, str) or mv not in MICRO_VISUALS:
                    issues.append(
                        Diagnostic(
                            code="unregistered_micro_visual",
                            message=(
                                f"Node micro_visual '{mv}' is not registered "
                                f"(allowed: {', '.join(sorted(MICRO_VISUALS))})."
                            ),
                            location=f"{loc}.micro_visual",
                        )
                    )

    edges = data.get("edges")
    if not isinstance(edges, list) or not edges:
        issues.append(Diagnostic(code="missing_edges", message="'edges' must be a non-empty list.", location="edges"))
    else:
        for idx, edge in enumerate(edges):
            loc = f"edges[{idx}]"
            if not isinstance(edge, dict):
                issues.append(Diagnostic(code="invalid_edge", message="Edge entry must be an object.", location=loc))
                continue
            src = edge.get("source")
            tgt = edge.get("target")
            if not isinstance(src, str) or src not in node_ids:
                issues.append(
                    Diagnostic(
                        code="dangling_edge_source",
                        message=f"Edge source '{src}' does not reference a defined node id.",
                        location=f"{loc}.source",
                    )
                )
            if not isinstance(tgt, str) or tgt not in node_ids:
                issues.append(
                    Diagnostic(
                        code="dangling_edge_target",
                        message=f"Edge target '{tgt}' does not reference a defined node id.",
                        location=f"{loc}.target",
                    )
                )
            estyle = edge.get("style")
            if estyle is not None:
                if not isinstance(estyle, str) or estyle.strip().lower() not in ALLOWED_EDGE_STYLES:
                    issues.append(
                        Diagnostic(
                            code="invalid_edge_style",
                            message=(
                                f"Edge style '{estyle}' is invalid "
                                f"(allowed: {', '.join(sorted(ALLOWED_EDGE_STYLES))})."
                            ),
                            location=f"{loc}.style",
                        )
                    )
            if "locked" in edge and not isinstance(edge["locked"], bool):
                issues.append(
                    Diagnostic(
                        code="invalid_locked_flag",
                        message="Edge 'locked' flag must be a boolean.",
                        location=f"{loc}.locked",
                    )
                )
            elabel = edge.get("label")
            if elabel is not None:
                if not isinstance(elabel, str):
                    issues.append(Diagnostic(code="invalid_edge_label", message="Edge label must be a string.", location=f"{loc}.label"))
                elif elabel.strip():
                    issues.extend(scan_positive_rules(elabel, f"{loc}.label", enforce_label_budget=True))

    visible_text = data.get("visible_text")
    if not isinstance(visible_text, list) or not visible_text:
        issues.append(
            Diagnostic(
                code="missing_visible_text",
                message="'visible_text' must be a non-empty closed list of canvas labels.",
                location="visible_text",
            )
        )
    else:
        visible_set: set[str] = set()
        for idx, item in enumerate(visible_text):
            loc = f"visible_text[{idx}]"
            if not isinstance(item, str) or not item.strip():
                issues.append(Diagnostic(code="invalid_visible_text", message="Visible text entry must be a non-empty string.", location=loc))
                continue
            clean_item = item.strip()
            visible_set.add(clean_item)
            issues.extend(scan_positive_rules(clean_item, loc, enforce_label_budget=True))
        for nlabel in node_labels:
            if nlabel not in visible_set:
                issues.append(
                    Diagnostic(
                        code="unclosed_visible_text",
                        message=f"Node label '{nlabel}' is missing from closed 'visible_text' list.",
                        location="visible_text",
                    )
                )

    return issues


def _clean_sentence_fragment(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip()).rstrip(".")


def _aspect_orientation_word(aspect_ratio: str) -> str:
    parsed = parse_aspect_ratio(aspect_ratio)
    if parsed is None:
        return "wide"
    w, h = parsed
    if w == h:
        return "square"
    return "wide" if w > h else "vertical"


def compile_blueprint(data: dict[str, Any]) -> str:
    archetype_key = data["archetype"]
    preset_key = data["preset"]
    palette_key = data.get("palette", "okabe-ito")
    archetype_info = ARCHETYPES[archetype_key]
    preset_info = PRESETS[preset_key]
    palette_info = PALETTES[palette_key]

    aspect_ratio = str(data.get("aspect_ratio") or archetype_info["default_aspect_ratio"]).strip()
    orientation = _aspect_orientation_word(aspect_ratio)
    reading_order = _clean_sentence_fragment(str(data["reading_order"]))
    purpose = _clean_sentence_fragment(str(data["purpose"]))
    title = _clean_sentence_fragment(str(data["title"]))

    region_map: dict[str, str] = {r["id"]: _clean_sentence_fragment(r["label"]) for r in data["regions"]}
    node_map: dict[str, str] = {n["id"]: _clean_sentence_fragment(n["label"]) for n in data["nodes"]}

    # 1. Purpose
    part_purpose = (
        f"Create a clean, publication-grade flat vector academic diagram depicting {title}, "
        f"designed to {purpose}."
    )

    # 2. Composition & Regions
    ordered_regions = ", ".join(f'"{region_map[r["id"]]}"' for r in data["regions"])
    part_composition = (
        f"Compose the figure on a {orientation} {aspect_ratio} rectangular canvas using a "
        f"{archetype_info['composition']} with clear {reading_order} reading flow across "
        f"distinct regions: {ordered_regions}."
    )

    # 3. Closed Topology (split into short sentences so dense topologies remain compact & readable)
    nodes_by_region: dict[str, list[str]] = {r["id"]: [] for r in data["regions"]}
    for node in data["nodes"]:
        desc = f'"{node_map[node["id"]]}"'
        mv = node.get("micro_visual")
        if isinstance(mv, str) and mv in MICRO_VISUALS:
            desc += f" paired with a {MICRO_VISUALS[mv]}"
        nodes_by_region[node["region"]].append(desc)
    placement_sentences = [
        f'Place {", ".join(labels)} inside "{region_map[rid]}".'
        for rid, labels in nodes_by_region.items()
        if labels
    ]
    edge_clauses: list[str] = []
    for edge in data["edges"]:
        src = node_map[edge["source"]]
        tgt = node_map[edge["target"]]
        style = str(edge.get("style") or "solid").strip().lower()
        label = str(edge.get("label") or "").strip()
        if label:
            edge_clauses.append(f'"{src}" to "{tgt}" via a {style} arrow labeled "{label}"')
        else:
            edge_clauses.append(f'"{src}" to "{tgt}" via a {style} arrow')
    edge_sentences: list[str] = []
    for start in range(0, len(edge_clauses), EDGES_PER_SENTENCE):
        chunk = edge_clauses[start : start + EDGES_PER_SENTENCE]
        prefix = "Connect modules strictly along directed pathways: " if start == 0 else "Continue directed pathways: "
        edge_sentences.append(f"{prefix}{'; '.join(chunk)}.")
    part_topology = " ".join([*placement_sentences, *edge_sentences])

    # 4. Visible Text
    quoted_visible = ", ".join(f'"{_clean_sentence_fragment(t)}"' for t in data["visible_text"])
    part_visible_text = (
        f"Render strictly this closed set of short horizontal sans-serif labels in Printable Glyph Form "
        f"with high contrast: {quoted_visible}."
    )

    # 5. Visual Grammar & Semantic Color
    if preset_key == "reference-led":
        ref_style = data["reference_style"]
        grammar_desc = (
            f"{_clean_sentence_fragment(ref_style['canvas_tone'])}, "
            f"{_clean_sentence_fragment(ref_style['container_grammar'])}, "
            f"{_clean_sentence_fragment(ref_style['typography_grammar'])}, "
            f"{_clean_sentence_fragment(ref_style['connector_grammar'])}, and "
            f"{_clean_sentence_fragment(ref_style['layout_rhythm'])}"
        )
        palette_roles_note = _clean_sentence_fragment(ref_style["palette_roles"])
    else:
        grammar_desc = preset_info["grammar"]
        palette_roles_note = ""

    if palette_key == "custom":
        hex_list = ", ".join(c.strip().upper() for c in data["custom_hex"])
        if palette_roles_note:
            palette_desc = f"custom academic palette ({hex_list}) following {palette_roles_note}"
        else:
            palette_desc = (
                f"custom high-contrast academic palette ({hex_list}) mapped consistently "
                "across primary encoders, highlighted novel modules, and neutral structural lines"
            )
    else:
        palette_desc = palette_info["description"]
        if palette_roles_note:
            palette_desc = f"{palette_desc}, organized by reference roles ({palette_roles_note})"

    part_visual_grammar = (
        f"Apply the {preset_info['display_name']} visual grammar featuring {grammar_desc}. "
        f"Use {palette_desc}."
    )

    # 6. Geometry & Canvas Framing (strictly positive framing; exclusions live in negative block)
    part_geometry = (
        "Maintain a compact rectangular bounding geometry, crisp vector alignment, generous uniform "
        "margins, and balanced whitespace across every panel for effortless double-column readability."
    )

    positive_prompt = " ".join(
        [
            part_purpose,
            part_composition,
            part_topology,
            part_visible_text,
            part_visual_grammar,
            part_geometry,
        ]
    )

    extra_negatives = data.get("negative_exclusions") or []
    neg_items = list(DEFAULT_NEGATIVE_ITEMS)
    if isinstance(extra_negatives, list):
        for item in extra_negatives:
            if isinstance(item, str) and item.strip() and item.strip() not in neg_items:
                neg_items.append(item.strip())
    negative_block = "Avoid " + "; ".join(neg_items) + "."

    empirical_presets = ("telescoping-blueprint", "soft-zone-pastel", "token-flow", "closed-loop-grid")
    other_presets = [k for k in empirical_presets if k != preset_key]
    switch_summary = ", ".join(other_presets)

    lines = [
        f"Aspect Ratio: {aspect_ratio}",
        f"Visual Grammar Preset: {preset_key} ({preset_info['display_name']})",
        f"Archetype: {archetype_key} ({archetype_info['display_name']})",
        f"Color Palette: {palette_key} ({palette_info['display_name']})",
        f"Reading Order: {reading_order}",
        f"Switchable Presets: {switch_summary}",
        "",
        POSITIVE_START,
        positive_prompt,
        POSITIVE_END,
        "",
        NEGATIVE_START,
        negative_block,
        NEGATIVE_END,
    ]
    return "\n".join(lines) + "\n"


def parse_prompt_partitions(text: str) -> tuple[str, str | None, list[Diagnostic]]:
    issues: list[Diagnostic] = []
    markers = (POSITIVE_START, POSITIVE_END, NEGATIVE_START, NEGATIVE_END)
    counts = {m: text.count(m) for m in markers}
    any_marker = any(counts.values())

    if not any_marker:
        return text.strip(), None, issues

    if counts[POSITIVE_START] != 1 or counts[POSITIVE_END] != 1:
        issues.append(
            Diagnostic(
                code="malformed_positive_partition",
                message=f"Expected exactly one {POSITIVE_START} and one {POSITIVE_END} marker.",
                location="partitions",
            )
        )
        return "", None, issues

    pos_start_raw = text.index(POSITIVE_START)
    pos_start = pos_start_raw + len(POSITIVE_START)
    pos_end_raw = text.index(POSITIVE_END)
    pos_end_after = pos_end_raw + len(POSITIVE_END)
    if pos_end_raw <= pos_start:
        issues.append(
            Diagnostic(
                code="malformed_positive_partition",
                message=f"{POSITIVE_END} must appear after {POSITIVE_START}.",
                location="partitions",
            )
        )
        return "", None, issues

    positive_text = text[pos_start:pos_end_raw].strip()
    negative_text: str | None = None

    if counts[NEGATIVE_START] or counts[NEGATIVE_END]:
        if counts[NEGATIVE_START] != 1 or counts[NEGATIVE_END] != 1:
            issues.append(
                Diagnostic(
                    code="malformed_negative_partition",
                    message=f"Expected exactly one {NEGATIVE_START} and one {NEGATIVE_END} marker.",
                    location="partitions",
                )
            )
            return positive_text, None, issues
        neg_start_raw = text.index(NEGATIVE_START)
        neg_start = neg_start_raw + len(NEGATIVE_START)
        neg_end_raw = text.index(NEGATIVE_END)
        neg_end_after = neg_end_raw + len(NEGATIVE_END)
        if neg_start_raw < pos_end_after or neg_end_raw <= neg_start:
            issues.append(
                Diagnostic(
                    code="malformed_negative_partition",
                    message="Negative constraints partition must appear strictly after the positive prompt partition without overlap.",
                    location="partitions",
                )
            )
            return positive_text, None, issues
        between = text[pos_end_after:neg_start_raw].strip()
        if between:
            issues.append(
                Diagnostic(
                    code="content_outside_partition",
                    message="Unexpected non-empty content between positive and negative partitions.",
                    location="partitions",
                )
            )
        trailing = text[neg_end_after:].strip()
        if trailing:
            issues.append(
                Diagnostic(
                    code="trailing_content_outside_partition",
                    message="Unexpected trailing content after negative constraints partition.",
                    location="partitions",
                )
            )
        negative_text = text[neg_start:neg_end_raw].strip()
    else:
        trailing = text[pos_end_after:].strip()
        if trailing:
            issues.append(
                Diagnostic(
                    code="trailing_content_outside_partition",
                    message="Unexpected trailing content after positive prompt partition.",
                    location="partitions",
                )
            )

    return positive_text, negative_text, issues


def lint_prompt_text(text: str) -> list[Diagnostic]:
    positive_text, negative_text, issues = parse_prompt_partitions(text)
    if issues:
        return issues

    if not positive_text:
        return [Diagnostic(code="empty_positive_prompt", message="Positive prompt text is empty.", location="positive")]

    issues.extend(scan_positive_rules(positive_text, "positive"))

    for quoted in re.finditer(r'"([^"\n]+)"', positive_text):
        wc = count_words(quoted.group(1))
        if wc > MAX_LABEL_WORDS:
            issues.append(
                Diagnostic(
                    code="verbose_label",
                    message=f"Quoted canvas label exceeds {MAX_LABEL_WORDS} words ({wc} words).",
                    location="positive",
                )
            )

    total_words = count_words(positive_text)
    if total_words > MAX_POSITIVE_WORDS:
        issues.append(
            Diagnostic(
                code="prompt_too_long",
                message=f"Positive prompt exceeds compact budget ({total_words} > {MAX_POSITIVE_WORDS} words).",
                location="positive",
            )
        )

    for sentence in re.split(r"(?<=[.!?])\s+", positive_text):
        swc = count_words(sentence)
        if swc > MAX_SENTENCE_WORDS:
            issues.append(
                Diagnostic(
                    code="overlong_sentence",
                    message=f"Single sentence in positive prompt exceeds {MAX_SENTENCE_WORDS} words ({swc} words).",
                    location="positive",
                )
            )

    if negative_text is not None and not negative_text:
        issues.append(
            Diagnostic(
                code="empty_negative_block",
                message="Negative constraints partition is present but empty.",
                location="negative",
            )
        )

    return issues


def check_blueprint_delta(previous: dict[str, Any], revised: dict[str, Any]) -> list[Diagnostic]:
    issues: list[Diagnostic] = []
    for err in validate_blueprint(previous):
        issues.append(Diagnostic(code=err.code, message=f"previous blueprint: {err.message}", location=f"previous.{err.location}"))
    for err in validate_blueprint(revised):
        issues.append(Diagnostic(code=err.code, message=f"revised blueprint: {err.message}", location=f"revised.{err.location}"))
    if issues:
        return issues

    locked_fields = previous.get("locked_fields")
    if isinstance(locked_fields, list):
        for field_name in locked_fields:
            if isinstance(field_name, str) and previous.get(field_name) != revised.get(field_name):
                issues.append(
                    Diagnostic(
                        code="locked_field_changed",
                        message=(
                            f"Locked field '{field_name}' changed from {previous.get(field_name)!r} "
                            f"to {revised.get(field_name)!r}."
                        ),
                        location=field_name,
                    )
                )

    rev_nodes_by_id = {n["id"]: n for n in revised["nodes"]}
    for node in previous["nodes"]:
        if node.get("locked") is True:
            nid = node["id"]
            if nid not in rev_nodes_by_id:
                issues.append(
                    Diagnostic(
                        code="locked_node_dropped",
                        message=f"Locked node '{nid}' ('{node['label']}') was dropped in revised blueprint.",
                        location=f"nodes.{nid}",
                    )
                )
            else:
                rev_node = rev_nodes_by_id[nid]
                if rev_node.get("label") != node.get("label") or rev_node.get("region") != node.get("region"):
                    issues.append(
                        Diagnostic(
                            code="locked_node_modified",
                            message=(
                                f"Locked node '{nid}' changed region/label from "
                                f"({node.get('region')!r}, {node.get('label')!r}) to "
                                f"({rev_node.get('region')!r}, {rev_node.get('label')!r})."
                            ),
                            location=f"nodes.{nid}",
                        )
                    )

    rev_edges_by_pair: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for edge in revised["edges"]:
        rev_edges_by_pair.setdefault((edge["source"], edge["target"]), []).append(edge)

    for edge in previous["edges"]:
        if edge.get("locked") is True:
            pair = (edge["source"], edge["target"])
            reversed_pair = (edge["target"], edge["source"])
            if pair not in rev_edges_by_pair:
                if reversed_pair in rev_edges_by_pair:
                    issues.append(
                        Diagnostic(
                            code="locked_edge_reversed",
                            message=f"Locked directed edge '{pair[0]} -> {pair[1]}' was reversed to '{pair[1]} -> {pair[0]}'.",
                            location=f"edges.{pair[0]}->{pair[1]}",
                        )
                    )
                else:
                    issues.append(
                        Diagnostic(
                            code="locked_edge_dropped",
                            message=f"Locked directed edge '{pair[0]} -> {pair[1]}' was dropped in revised blueprint.",
                            location=f"edges.{pair[0]}->{pair[1]}",
                        )
                    )
            else:
                prev_style = str(edge.get("style") or "solid").strip().lower()
                prev_label = str(edge.get("label") or "").strip()
                matched_exact = any(
                    str(candidate.get("style") or "solid").strip().lower() == prev_style
                    and str(candidate.get("label") or "").strip() == prev_label
                    for candidate in rev_edges_by_pair[pair]
                )
                if not matched_exact:
                    issues.append(
                        Diagnostic(
                            code="locked_edge_modified",
                            message=(
                                f"Locked directed edge '{pair[0]} -> {pair[1]}' modified its style or label "
                                f"(expected style={prev_style!r}, label={prev_label!r})."
                            ),
                            location=f"edges.{pair[0]}->{pair[1]}",
                        )
                    )

    return issues


def emit_diagnostic_result(command: str, issues: list[Diagnostic], *, as_json: bool) -> int:
    ok = len(issues) == 0
    if as_json:
        print(
            json.dumps(
                {
                    "command": command,
                    "ok": ok,
                    "errors": [asdict(item) for item in issues],
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        if ok:
            print(f"[OK] {command} passed.")
        else:
            print(f"[FAIL] {command} found {len(issues)} issue(s):")
            for item in issues:
                print(f"  - [{item.code}] ({item.location}): {item.message}")
    return 0 if ok else 1


def build_parser() -> argparse.ArgumentParser:
    parser = StrictArgumentParser(
        prog="diagram_prompt_cli.py",
        description="Deterministic Diagram Blueprint validator, compiler, delta-checker, and prompt linter (stdlib only).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_val = sub.add_parser("validate", help="Validate a Diagram Blueprint JSON file or '-' stdin.")
    p_val.add_argument("input", help="Path to Diagram Blueprint JSON or '-' for stdin.")
    p_val.add_argument("--json", action="store_true", help="Emit machine-readable JSON diagnostics.")

    p_comp = sub.add_parser("compile", help="Validate and compile a Diagram Blueprint into a partitioned English prompt.")
    p_comp.add_argument("input", help="Path to Diagram Blueprint JSON or '-' for stdin.")
    p_comp.add_argument("--output", help="Write compiled prompt directly as UTF-8 LF.")
    p_comp.add_argument("--json", action="store_true", help="Emit machine-readable JSON output.")

    p_lint = sub.add_parser("lint", help="Lint a standalone prompt or partitioned compiled output (file or '-' stdin).")
    p_lint.add_argument("input", help="Path to prompt text or '-' for stdin.")
    p_lint.add_argument("--json", action="store_true", help="Emit machine-readable JSON diagnostics.")

    p_delta = sub.add_parser(
        "check-delta",
        help="Verify locked nodes, directed edges, and locked fields between previous and revised Diagram Blueprints.",
    )
    p_delta.add_argument("previous", help="Path to previous Diagram Blueprint JSON (or '-' for stdin).")
    p_delta.add_argument("revised", help="Path to revised Diagram Blueprint JSON (or '-' for stdin).")
    p_delta.add_argument("--json", action="store_true", help="Emit machine-readable JSON diagnostics.")

    return parser


def load_blueprint_json(source: str) -> Any:
    raw_text = read_utf8_input(source)
    try:
        return json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise InputError(f"Malformed JSON input: {exc.msg} (line {exc.lineno}, col {exc.colno})") from exc


def main(argv: Sequence[str] | None = None) -> int:
    configure_stdio()
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "validate":
            data = load_blueprint_json(args.input)
            issues = validate_blueprint(data)
            return emit_diagnostic_result("validate", issues, as_json=args.json)

        if args.command == "compile":
            data = load_blueprint_json(args.input)
            issues = validate_blueprint(data)
            if issues:
                return emit_diagnostic_result("compile", issues, as_json=args.json)
            compiled = compile_blueprint(data)
            self_lint_issues = lint_prompt_text(compiled)
            if self_lint_issues:
                return emit_diagnostic_result("compile", self_lint_issues, as_json=args.json)
            if args.output:
                write_utf8_lf(args.output, compiled)
            if args.json:
                print(
                    json.dumps(
                        {
                            "command": "compile",
                            "ok": True,
                            "output_path": args.output,
                            "compiled": compiled,
                            "errors": [],
                        },
                        ensure_ascii=False,
                        indent=2,
                    )
                )
            elif not args.output:
                sys.stdout.write(compiled)
            else:
                print(f"[OK] Compiled prompt written as UTF-8 LF to {args.output}")
            return 0

        if args.command == "lint":
            text = read_utf8_input(args.input)
            issues = lint_prompt_text(text)
            return emit_diagnostic_result("lint", issues, as_json=args.json)

        if args.command == "check-delta":
            if args.previous == "-" and args.revised == "-":
                raise InputError("Cannot pass '-' stdin for both previous and revised blueprints.")
            prev_data = load_blueprint_json(args.previous)
            rev_data = load_blueprint_json(args.revised)
            issues = check_blueprint_delta(prev_data, rev_data)
            return emit_diagnostic_result("check-delta", issues, as_json=args.json)

        raise InputError(f"Unknown command: {args.command}")
    except InputError as exc:
        if getattr(args, "json", False):
            print(
                json.dumps(
                    {
                        "command": getattr(args, "command", "unknown"),
                        "ok": False,
                        "errors": [{"code": "input_error", "message": str(exc), "location": "input"}],
                    },
                    ensure_ascii=False,
                    indent=2,
                )
            )
        else:
            sys.stderr.write(f"error: {exc}\n")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
