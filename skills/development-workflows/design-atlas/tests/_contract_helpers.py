"""Shared helpers for design-atlas 0.17.0+ contract test suites."""

from __future__ import annotations

import hashlib
import json
import os
import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parents[2]
ADR_0008_PATH = REPO_ROOT / "docs" / "adr" / "0008-workbench-sidebar-architecture-and-da12-gate.md"
ADR_0010_PATH = REPO_ROOT / "docs" / "adr" / "0010-web-motion-libraries-gpui-baseline-and-da13-gate.md"
ADR_0011_PATH = REPO_ROOT / "docs" / "adr" / "0011-air-bloom-soft-mist-gradient-colourways.md"
ADR_0012_PATH = REPO_ROOT / "docs" / "adr" / "0012-typography-system-cjk-orphan-binding-validate-and-da14-gate.md"
ADR_0013_PATH = REPO_ROOT / "docs" / "adr" / "0013-nsh-translucent-contrast-desktop-governance-and-da15-gate.md"
GLOSSARY_PATH = REPO_ROOT / "GLOSSARY.md"

BASELINE_INDEX_SHA256 = "fbc584fab9406f4246a4888dac8aa8e114fa2f89ed974f8c02829672346cfe71"
BASELINE_ALL_ENTRIES_MANIFEST_SHA256 = "65548a79666db268ff5876108406671827e62a354092bfa8c60aa4d274872732"
BASELINE_FIRST_PARTY_MANIFEST_SHA256 = "32f3696d4188cd5c22f38ae8cd717ad013442e590458ff07349a415d20302422"
BASELINE_OVERLAYS_MANIFEST_SHA256 = "13435e574f4bdd7becc5d3667beaf3b36022aabd29808724fa24763aeb1e884c"
BASELINE_ALL_CATALOG_MANIFEST_SHA256 = "ca6be31d1e088d748e70cfc28f937a08512c90fa5f54040ddba13e62e3f7c31c"

BASELINE_0190_INDEX_SHA256 = "3b2d93600a7a297a399eb3340455898e9d3e58dde3640b507c237b388ed90f0a"
BASELINE_0190_ENTRIES_SHA256 = "390655a70ea93af35b51eaec08a16085e4b6e0cf5fa204c90d56cef1e0259ed4"
BASELINE_0190_FP_SHA256 = "ef1f8b45c4bd2703c6d648379acf0cb3e46074ca32763c153a44fe9469097b79"
BASELINE_0190_OVERLAYS_SHA256 = "bfdefab515057c74fa5a91770b63974e3d9ed00d30c1aba3ebd411cc0eb949c4"
BASELINE_0190_ALL_CATALOG_SHA256 = "d3c81b10d0c0ebc9e57227b2dd0d1cbbcde91818af59c9e0840326920962487e"

LOCKED_0120_DESC_TOKENS = (
    "206",
    "71 styles",
    "纸墨",
    "Flexoki",
    "GPUI",
    "Scandinavian",
    "北欧",
    "轻盈毛玻璃",
    "BI",
    "DESIGN.md",
    "AI slop",
    "去 AI 模板味",
    "native-glass",
    "Mica",
    "Acrylic",
    "HyperGlass",
    "Tauri",
    "Swift/AppKit",
    "设置页",
)

LOCKED_0130_DESC_TOKENS = (
    "init/validate DESIGN.md",
    "校验 DESIGN.md",
    "脚手架",
    "漂移检查",
)

LOCKED_0140_DESC_TOKENS = (
    "4px Gestalt spacing",
    "4px 格式塔间距",
    "微调前先查间距",
)

LOCKED_0160_DESC_TOKENS = (
    "information hierarchy",
    "surface tiers",
    "focal budget",
    "信息层级",
    "KPI 卡",
    "工作台层次",
)

LOCKED_0170_DESC_TOKENS = (
    "workbench sidebar",
    "translucent rail",
    "工作台侧边栏",
    "毛玻璃侧栏",
)

LOCAL_USER_PATH = re.compile(r"(?:[A-Za-z]:[\\/]+Users[\\/]|/Users/|/home/)[A-Za-z0-9._-]+")
_FORBIDDEN_NAME = "Ar" + "gus"
FORBIDDEN_TOKENS = (
    f"ref/{_FORBIDDEN_NAME}",
    f"ref/repo/{_FORBIDDEN_NAME}",
    _FORBIDDEN_NAME,
    "set_content_" + "zoom",
    "paint_composition_" + "overlay",
    "hover_fills_" + "in_place",
    "request_isolated_" + "animation_frame",
    "report_a11y_" + "text",
)

SIDEBAR_GLOSSARY_TERMS = (
    "Workbench Sidebar Anatomy",
    "Ballast Widget",
    "Badge-Count Decoupling",
    "Translucent Rail Wash",
)

ADR_0008_REQUIRED_TOKENS = (
    "status: accepted",
    "0.17.0",
    "references/sidebar-architecture.md",
    "DA12",
    "Reflex",
    "33",
    "205",
    "206",
    "style:riso",
    "64",
    "67",
    "Never Copy",
    *SIDEBAR_GLOSSARY_TERMS,
)

MOTION_GLOSSARY_TERMS = (
    "Motion Frequency Gate",
    "Post-Install Token Sanitation",
    "Motion Library Tier",
    "Cross-Stack Motion Translation",
)

ADR_0010_REQUIRED_TOKENS = (
    "status: accepted",
    "0.18.0",
    "references/motion-libraries.md",
    "DA13",
    "Reflex",
    "33",
    "205",
    "206",
    "style:riso",
    "ADR-0005",
    "v0.3.0",
    "v1.0.0",
    "Track B",
    "signals",
    "notes",
    "route()",
    "Tier 3",
    *MOTION_GLOSSARY_TERMS,
)

CLEAN_ROOM_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".py", ".mjs", ".js", ".html", ".css", ".txt"}


def assert_adr_0008_and_glossary(case: unittest.TestCase) -> None:
    glossary = GLOSSARY_PATH.read_text(encoding="utf-8")
    for term in SIDEBAR_GLOSSARY_TERMS:
        with case.subTest(glossary_term=term):
            case.assertIn(f"**{term}**:", glossary)

    case.assertTrue(ADR_0008_PATH.is_file(), "docs/adr/0008-*.md must exist")
    adr8 = ADR_0008_PATH.read_text(encoding="utf-8")
    for token in ADR_0008_REQUIRED_TOKENS:
        with case.subTest(adr8_token=token):
            case.assertIn(token, adr8)


def assert_adr_0010_and_glossary(case: unittest.TestCase) -> None:
    glossary = GLOSSARY_PATH.read_text(encoding="utf-8")
    for term in MOTION_GLOSSARY_TERMS:
        with case.subTest(glossary_term=term):
            case.assertIn(f"**{term}**:", glossary)

    case.assertTrue(ADR_0010_PATH.is_file(), "docs/adr/0010-*.md must exist")
    adr10 = ADR_0010_PATH.read_text(encoding="utf-8")
    for token in ADR_0010_REQUIRED_TOKENS:
        with case.subTest(adr10_token=token):
            case.assertIn(token, adr10)


AIR_BLOOM_GLOSSARY_TERMS = (
    "Air Bloom",
    "Atmospheric Bloom Layer",
    "Protective Sheet Floor",
)

ADR_0011_REQUIRED_TOKENS = (
    "status: accepted",
    "0.19.0",
    "style:air-bloom",
    "air-bloom",
    "206",
    "207",
    "71",
    "34",
    "DECLARED['2a']",
    "DA10",
    "color-stops-only",
    "@guanmo_ai",
    "2135919388473913687",
    "missing evidence",
    *AIR_BLOOM_GLOSSARY_TERMS,
)


def assert_adr_0011_and_glossary(case: unittest.TestCase) -> None:
    glossary = GLOSSARY_PATH.read_text(encoding="utf-8")
    for term in AIR_BLOOM_GLOSSARY_TERMS:
        with case.subTest(glossary_term=term):
            case.assertIn(f"**{term}**:", glossary)

    case.assertTrue(ADR_0011_PATH.is_file(), "docs/adr/0011-*.md must exist")
    adr11 = ADR_0011_PATH.read_text(encoding="utf-8")
    for token in ADR_0011_REQUIRED_TOKENS:
        with case.subTest(adr11_token=token):
            case.assertIn(token, adr11)


TYPOGRAPHY_GLOSSARY_TERMS = (
    "Modular Type Scale",
    "Measured-vs-Preferred Typography",
    "Fluid Convergence Guard",
    "Orphan-Unit Binding",
)

ADR_0012_REQUIRED_TOKENS = (
    "status: accepted",
    "0.20.0",
    "references/typography-system.md",
    "206",
    "207",
    "style:riso",
    "make-font",
    "kinetic-typography",
    "19",
    "54",
    "67",
    "DA11",
    "400",
    "600",
    "500",
    "signals",
    "notes",
    "route()",
    "design_catalog.py validate",
    "validate_design_file",
    "typography-fixed-line-height",
    "typography-scale-inversion",
    "typography-body-floor",
    "bdi",
    "DA14",
    "Reflex",
    "33",
    "review-prompt.md",
    *TYPOGRAPHY_GLOSSARY_TERMS,
)


def assert_adr_0012_and_glossary(case: unittest.TestCase) -> None:
    glossary = GLOSSARY_PATH.read_text(encoding="utf-8")
    for term in TYPOGRAPHY_GLOSSARY_TERMS:
        with case.subTest(glossary_term=term):
            case.assertIn(f"**{term}**:", glossary)

    case.assertTrue(ADR_0012_PATH.is_file(), "docs/adr/0012-*.md must exist")
    adr12 = ADR_0012_PATH.read_text(encoding="utf-8")
    for token in ADR_0012_REQUIRED_TOKENS:
        with case.subTest(adr12_token=token):
            case.assertIn(token, adr12)


NSH_GOVERNANCE_GLOSSARY_TERMS = (
    "UI Layer Boundary",
    "Translucent Contrast Floor",
    "Motion Inventory",
    "Context Economy",
)

ADR_0013_REQUIRED_TOKENS = (
    "status: accepted",
    "0.21.0",
    "206",
    "207",
    "style:riso",
    "@design/components.md",
    "@design/motion.md",
    "translucent-contrast-below-aa",
    "ambiguous-hex-alpha",
    "0.01",
    "min_safe_alpha",
    "NSH_CARGO_PACKAGES",
    "nsh.json",
    "references/implementation-nsh.md",
    "GPUI_PATCH_PACKAGES",
    "route()",
    "DA15",
    "Reflex",
    "33",
    "ADR-0005",
    "Track B",
    "window-vibrancy",
    "ext-background-effect-v1",
    "Opaque",
    "AppearanceConfig",
    "joeseesun/qiaomu-macos-dev",
    "sthbryan/design-atlas",
    "CC-BY-SA-4.0",
    "ShintoKosei/nsh-miuix",
    "missing evidence",
    "未验证",
    *NSH_GOVERNANCE_GLOSSARY_TERMS,
)


def assert_adr_0013_and_glossary(case: unittest.TestCase) -> None:
    glossary = GLOSSARY_PATH.read_text(encoding="utf-8")
    for term in NSH_GOVERNANCE_GLOSSARY_TERMS:
        with case.subTest(glossary_term=term):
            case.assertIn(f"**{term}**:", glossary)

    case.assertTrue(ADR_0013_PATH.is_file(), "docs/adr/0013-*.md must exist")
    adr13 = ADR_0013_PATH.read_text(encoding="utf-8")
    for token in ADR_0013_REQUIRED_TOKENS:
        with case.subTest(adr13_token=token):
            case.assertIn(token, adr13)


def assert_catalog_0190_byte_invariance(case: unittest.TestCase, catalog: Path | None = None) -> None:
    """Assert 206 visible / 207 total offline catalog remains byte-identical to the 0.19.0 baseline."""
    cat = catalog or (SKILL_ROOT / "assets" / "catalog")
    index = json.loads((cat / "index.json").read_text(encoding="utf-8"))
    entries = index["entries"]
    case.assertEqual(len(entries), 207)
    visible = [e for e in entries if not e.get("superseded_by")]
    case.assertEqual(len(visible), 206)
    case.assertEqual([e["id"] for e in entries if e.get("superseded_by")], ["style:riso"])

    case.assertEqual(
        hashlib.sha256((cat / "index.json").read_bytes()).hexdigest(),
        BASELINE_0190_INDEX_SHA256,
    )
    case.assertEqual(
        manifest_sha256([cat / e["path"] for e in entries], cat),
        BASELINE_0190_ENTRIES_SHA256,
    )
    case.assertEqual(
        manifest_sha256(list((cat / "first-party").glob("*.md")), cat),
        BASELINE_0190_FP_SHA256,
    )
    case.assertEqual(
        manifest_sha256(list((cat / "overlays").glob("*.json")), cat),
        BASELINE_0190_OVERLAYS_SHA256,
    )
    case.assertEqual(
        manifest_sha256([p for p in cat.rglob("*") if p.is_file()], cat),
        BASELINE_0190_ALL_CATALOG_SHA256,
    )


def inline_targets(text: str) -> list[str]:
    return re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text)


def section_body(text: str, heading: str) -> str:
    match = re.search(
        rf"^{re.escape(heading)}\n(?P<body>.*?)(?=^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    assert match is not None, f"Missing section {heading}"
    return match.group("body")


def subsection_body(text: str, heading: str) -> str:
    match = re.search(
        rf"^{re.escape(heading)}\n(?P<body>.*?)(?=^### |^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    assert match is not None, f"Missing subsection {heading}"
    return match.group("body")


def extract_checklist_item(checklist: str, gate: str) -> str:
    """Extract a single `- [ ] **<gate>**` item up to the next checklist bullet or section end."""
    match = re.search(
        rf"(?ms)^- \[ \] \*\*{re.escape(gate)}\*\*.*?(?=^- \[ \] \*\*|\Z)",
        checklist,
    )
    assert match is not None, f"Missing checklist item - [ ] **{gate}**"
    return match.group(0)


def skill_version(text: str) -> tuple[int, int, int]:
    match = re.search(r"^version:\s*(\d+)\.(\d+)\.(\d+)$", text, re.MULTILINE)
    assert match is not None, "SKILL.md frontmatter version missing"
    return tuple(int(part) for part in match.groups())  # type: ignore[return-value]


def manifest_sha256(paths: list[Path], base: Path) -> str:
    h = hashlib.sha256()
    relative_paths = (p.relative_to(base).as_posix() for p in paths)
    for rel in sorted(relative_paths, key=lambda name: (name.casefold(), name)):
        p = base / rel
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        h.update(f"{rel}\0{digest}\n".encode("utf-8"))
    return h.hexdigest()


def assert_files_utf8_lf_no_trailing_whitespace(
    case: unittest.TestCase,
    relative_paths: tuple[str, ...] | list[str],
    *,
    root: Path = SKILL_ROOT,
    check_bare_catalog_path_in_md: bool = False,
) -> None:
    bare_catalog_re = re.compile(r"(?<!<skill-dir>/)scripts/design_catalog\.py")
    for relative in relative_paths:
        path = root / relative
        with case.subTest(file=relative):
            raw = path.read_bytes()
            case.assertNotIn(b"\r", raw.replace(b"\r\n", b"\n"), f"{relative} has bare CR bytes")
            if os.name != "nt":
                case.assertNotIn(b"\r\n", raw, f"{relative} must use LF line endings")
            text = raw.decode("utf-8").replace("\r\n", "\n")
            case.assertTrue(text.endswith("\n"), f"{relative} must end with a single newline")
            case.assertFalse(text.endswith("\n\n"), f"{relative} must not have extra trailing blank lines")
            for idx, line in enumerate(text.splitlines(), start=1):
                case.assertEqual(line, line.rstrip(" \t"), f"{relative}:{idx} has trailing whitespace")
            if check_bare_catalog_path_in_md and path.suffix == ".md":
                case.assertIsNone(
                    bare_catalog_re.search(text),
                    f"{relative} must use <skill-dir>/scripts/design_catalog.py placeholder",
                )


def assert_clean_room_and_anti_doxxing(case: unittest.TestCase, root: Path = SKILL_ROOT) -> None:
    for path in sorted(root.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts or path.suffix not in CLEAN_ROOM_SUFFIXES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(root).as_posix()
        with case.subTest(clean_room=rel):
            for bad in FORBIDDEN_TOKENS:
                case.assertNotIn(bad, text)
            case.assertIsNone(LOCAL_USER_PATH.search(text))
