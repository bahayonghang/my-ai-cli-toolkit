"""Shared helpers for design-atlas 0.17.0+ contract test suites."""

from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parents[2]
ADR_0008_PATH = REPO_ROOT / "docs" / "adr" / "0008-workbench-sidebar-architecture-and-da12-gate.md"
ADR_0010_PATH = REPO_ROOT / "docs" / "adr" / "0010-web-motion-libraries-gpui-baseline-and-da13-gate.md"
GLOSSARY_PATH = REPO_ROOT / "GLOSSARY.md"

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
