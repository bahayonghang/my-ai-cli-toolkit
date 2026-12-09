#!/usr/bin/env python3
"""Release 0.12.0 contract tests for design-atlas entrypoint, evals, and clean-room rules."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES = SKILL_ROOT / "references"
NATIVE_GLASS_PREVIEW = SKILL_ROOT / "assets" / "reference" / "native-glass" / "index.html"
EVALS_PATH = SKILL_ROOT / "evals" / "evals.json"

LOCAL_USER_PATH = re.compile(r"(?:[A-Za-z]:\\Users\\|/Users/|/home/)[A-Za-z0-9._-]+")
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

EXPECTED_NATIVE_GLASS_PRESETS = (
    "fluent-blue",
    "terracotta",
    "emerald",
    "violet",
    "rose",
    "graphite",
)

DESKTOP_REFERENCES = (
    "references/implementation-gpui.md",
    "references/gpui-windows.md",
    "references/desktop-shell-settings.md",
    "references/desktop-materials.md",
    "references/implementation-tauri.md",
    "references/implementation-macos.md",
)


def skill_version(text: str) -> tuple[int, int, int]:
    m = re.search(r"^version:\s*(\d+)\.(\d+)\.(\d+)$", text, re.MULTILINE)
    assert m is not None, "SKILL.md frontmatter version missing"
    return tuple(int(part) for part in m.groups())  # type: ignore[return-value]


class Release0120EntrypointContractTests(unittest.TestCase):
    def test_skill_md_0120_frontmatter_and_description_budget(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(skill_version(skill_md), (0, 12, 0))
        m = re.search(r'^description:\s*"([^"]+)"', skill_md, re.MULTILINE)
        self.assertIsNotNone(m, "SKILL.md description missing")
        assert m is not None
        desc = m.group(1)
        self.assertLessEqual(len(desc), 1024, f"description length {len(desc)} > 1024")
        self.assertNotRegex(desc, r"[<>]", "description must not contain angle brackets")

        for token in (
            "205",
            "70 styles",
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
        ):
            with self.subTest(token=token):
                self.assertIn(token, desc)

    def test_skill_md_commands_workflow_and_six_desktop_references(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        for token in (
            "style:native-glass",
            *EXPECTED_NATIVE_GLASS_PRESETS,
            "hue:<0-359>",
            "assets/reference/native-glass/index.html",
        ):
            with self.subTest(skill_token=token):
                self.assertIn(token, skill_md)

        refs_match = re.search(r"^## References\n(?P<body>.*?)(?=^## |\Z)", skill_md, re.M | re.S)
        self.assertIsNotNone(refs_match, "SKILL.md missing ## References")
        assert refs_match is not None
        refs_body = refs_match.group("body")
        for rel in DESKTOP_REFERENCES:
            with self.subTest(ref=rel):
                self.assertTrue((SKILL_ROOT / rel).is_file(), f"missing {rel}")
                self.assertIn(f"`{rel}`", refs_body)

        self.assertTrue(NATIVE_GLASS_PREVIEW.is_file())
        gpui_win_row = next(
            (line for line in refs_body.splitlines() if "`references/gpui-windows.md`" in line),
            "",
        )
        self.assertIn("implementation-tauri.md", gpui_win_row)
        self.assertIn("skip", gpui_win_row.lower())

    def test_companion_docs_and_cross_references_synced_to_0120(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        for token in (
            "0.12.0",
            "205",
            "70",
            "206",
            "205 条",
            "style:native-glass",
            *EXPECTED_NATIVE_GLASS_PRESETS,
            "hue:<0-359>",
            "OLED",
            "assets/reference/native-glass/index.html",
            "references/desktop-shell-settings.md",
            "references/desktop-materials.md",
            "references/implementation-tauri.md",
            "references/implementation-macos.md",
            "rustyfiles",
            "tomacco/amazing-glass",
            "| 质感与空间深度 / Tactile & Depth | 8 |",
        ):
            with self.subTest(readme_token=token):
                self.assertIn(token, readme)

        interface_yaml = (SKILL_ROOT / "agents" / "interface.yaml").read_text(encoding="utf-8")
        keys = [
            line.strip().split(":", 1)[0]
            for line in interface_yaml.splitlines()
            if line.startswith("  ") and not line.startswith("    ") and ":" in line
        ]
        self.assertEqual(keys, ["display_name", "short_description", "default_prompt"])
        self.assertNotIn("204", interface_yaml)
        self.assertNotIn("203", interface_yaml)
        for token in (
            "205",
            "style:native-glass",
            "references/desktop-shell-settings.md",
            "references/desktop-materials.md",
            "references/implementation-tauri.md",
            "references/implementation-macos.md",
        ):
            with self.subTest(interface_token=token):
                self.assertIn(token, interface_yaml)

        fmt_doc = (REFERENCES / "design-md-format.md").read_text(encoding="utf-8")
        self.assertIn("| `stitch` | 145 |", fmt_doc)
        self.assertIn("style:native-glass", fmt_doc)

        routing_doc = (REFERENCES / "routing.md").read_text(encoding="utf-8")
        for token in (
            "style:native-glass",
            *EXPECTED_NATIVE_GLASS_PRESETS,
            "hue:<0-359>",
            "src-tauri",
            "swift-appkit",
            "style:airy-glass",
            "style:glassmorphism",
            "theme:refract",
            "scene:bi",
        ):
            with self.subTest(routing_token=token):
                self.assertIn(token, routing_doc)

        impl_doc = (REFERENCES / "implementation.md").read_text(encoding="utf-8")
        self.assertIn("[implementation-tauri.md](implementation-tauri.md)", impl_doc)
        self.assertNotIn("gpui-windows.md", impl_doc)

        gpui_win_doc = (REFERENCES / "gpui-windows.md").read_text(encoding="utf-8")
        self.assertIn("[implementation-tauri.md](implementation-tauri.md)", gpui_win_doc.splitlines()[2])


class Release0120EvalsAndCleanRoomTests(unittest.TestCase):
    def test_evals_preserve_id_37_verbatim_and_add_65_to_71(self) -> None:
        manifest = json.loads(EVALS_PATH.read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")
        self.assertTrue(set(range(1, 72)).issubset(by_id))

        # Preserve ID 37 verbatim (GPUI-negative Tauri + React + Tailwind).
        case_37 = by_id[37]
        self.assertEqual(
            case_37["prompt"],
            "这是一个 Tauri 应用，前端是 React 加 Tailwind。用轻盈毛玻璃重做设置页。",
        )
        dumped_37 = json.dumps(case_37, ensure_ascii=False)
        self.assertIn("references/implementation-gpui.md", dumped_37)
        self.assertIn("references/implementation.md", dumped_37)

        expected_new = {
            65: ("style:native-glass", "hue:", "OLED", "--format css", "stdout"),
            66: ("22621", "Windows 10", "Opaque", "desktop-materials.md"),
            67: ("NSGlassEffectView", "NSVisualEffectView", "Screen Recording", "desktop-materials.md"),
            68: ("HyperGlass", "hg_frost", "hg_tint", "hg_refraction", "hg_saturation", "hg_surface", "Optical Lens", "Liquid Control", "desktop-materials.md"),
            69: ("Tauri", "implementation-tauri.md", "implementation.md", "implementation-gpui.md"),
            70: ("Swift", "AppKit", "swift-appkit", "implementation-macos.md"),
            71: ("desktop-shell-settings.md", "232", "assets/reference/native-glass/index.html"),
        }
        for eval_id, tokens in expected_new.items():
            case = by_id[eval_id]
            with self.subTest(eval_id=eval_id):
                self.assertTrue(case["prompt"].strip())
                self.assertTrue(case["expected_output"].strip())
                self.assertIsInstance(case["files"], list)
                self.assertGreaterEqual(len(case["assertions"]), 4)
            dumped = json.dumps(case, ensure_ascii=False)
            for token in tokens:
                with self.subTest(eval_id=eval_id, token=token):
                    self.assertIn(token, dumped)

    def test_clean_room_and_anti_doxxing_across_skill_and_research(self) -> None:
        roots = [SKILL_ROOT]
        research_dir = SKILL_ROOT.parents[2] / ".trellis" / "research" / "design-atlas-118"
        if research_dir.is_dir():
            roots.append(research_dir)
        suffixes = {".md", ".json", ".yaml", ".yml", ".py", ".mjs", ".js", ".html", ".css", ".txt"}
        for root in roots:
            for path in sorted(root.rglob("*")):
                if not path.is_file() or "__pycache__" in path.parts or path.suffix not in suffixes:
                    continue
                text = path.read_text(encoding="utf-8", errors="replace")
                rel = path.relative_to(root).as_posix()
                with self.subTest(root=root.name, file=rel):
                    for bad in FORBIDDEN_TOKENS:
                        self.assertNotIn(bad, text)
                    self.assertIsNone(LOCAL_USER_PATH.search(text))


if __name__ == "__main__":
    unittest.main()
