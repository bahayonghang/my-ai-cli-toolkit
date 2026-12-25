#!/usr/bin/env python3
"""Release 0.15.0 contract tests for design-atlas entrypoint, evals, ADR-0005, Trellis specs, and clean-room rules."""

from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = SKILL_ROOT.parents[2]
EVALS_PATH = SKILL_ROOT / "evals" / "evals.json"
BACKEND_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "backend" / "skill-helper-command-contracts.md"
AUTHORING_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "guides" / "skill-authoring-conventions.md"
ADR_0002_PATH = REPO_ROOT / "docs" / "adr" / "0002-hyperglass-external-composition-without-gpui-fork.md"
ADR_0005_PATH = REPO_ROOT / "docs" / "adr" / "0005-gpui-030-directcomposition-and-source-baseline.md"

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


def skill_version(text: str) -> tuple[int, int, int]:
    m = re.search(r"^version:\s*(\d+)\.(\d+)\.(\d+)$", text, re.MULTILINE)
    assert m is not None, "SKILL.md frontmatter version missing"
    return tuple(int(part) for part in m.groups())  # type: ignore[return-value]


def section_body(text: str, heading: str) -> str:
    m = re.search(
        rf"^{re.escape(heading)}\n(?P<body>.*?)(?=^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    assert m is not None, f"Missing section {heading}"
    return m.group("body")


class Release0150EntrypointContractTests(unittest.TestCase):
    def test_skill_md_0150_frontmatter_and_description_budget(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(skill_version(skill_md), (0, 15, 0))
        m = re.search(r'^description:\s*"([^"]+)"', skill_md, re.MULTILINE)
        self.assertIsNotNone(m, "SKILL.md description missing")
        assert m is not None
        desc = m.group(1)
        self.assertLessEqual(len(desc), 1024, f"description length {len(desc)} > 1024")
        self.assertNotRegex(desc, r"[<>]", "description must not contain angle brackets")

        for token in (
            *LOCKED_0120_DESC_TOKENS,
            *LOCKED_0130_DESC_TOKENS,
            *LOCKED_0140_DESC_TOKENS,
        ):
            with self.subTest(token=token):
                self.assertIn(token, desc)

        refs = section_body(skill_md, "## References")
        for token in (
            "`references/implementation-gpui.md`",
            "`references/gpui-windows.md`",
            "`references/desktop-materials.md`",
            "v0.3.0",
            "ADR-0005",
        ):
            with self.subTest(refs_token=token):
                self.assertIn(token, refs)
        self.assertRegex(refs, r"gpui-kit v1\.\d+\.\d+")

    def test_readme_and_interface_yaml_synced_to_0150(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        for token in (
            "0.15.0",
            "v0.3.0",
            "531fd5df",
            "v1.0.0",
            "gpui_platform_windows",
            "gpui_renderer_d3d11",
            "open_window",
            "Colorize::mix",
            "gpui_kit::driver",
            "closed as not planned",
            "ADR-0005",
            "CreateTargetForHwnd(hwnd, false)",
            "未验证",
            "missing evidence",
            "devsweep#5",
            "stock gpui-pre 0.3.15",
            "v0.12.0",
        ):
            with self.subTest(readme_token=token):
                self.assertIn(token, readme)

        limits = section_body(readme, "## 限制")
        for token in ("gpui v0.3.0", "gpui-kit v1.0.0", "未验证", "missing evidence"):
            with self.subTest(limits_token=token):
                self.assertIn(token, limits)

        interface_yaml = (SKILL_ROOT / "agents" / "interface.yaml").read_text(encoding="utf-8")
        keys = [
            line.strip().split(":", 1)[0]
            for line in interface_yaml.splitlines()
            if line.startswith("  ") and not line.startswith("    ") and ":" in line
        ]
        self.assertEqual(keys, ["display_name", "short_description", "default_prompt"])
        for stale in ("203", "204"):
            self.assertNotIn(stale, interface_yaml)
        for token in (
            "206",
            "v0.3.0",
            "ADR-0005",
            "CreateTargetForHwnd(hwnd, false)",
            "cargo metadata",
        ):
            with self.subTest(interface_token=token):
                self.assertIn(token, interface_yaml)
        self.assertRegex(interface_yaml, r"gpui-kit v1\.\d+\.\d+")


class Release0150EvalsAdrSpecsAndCleanRoomTests(unittest.TestCase):
    def test_evals_preserve_id_37_verbatim_and_lock_85_to_88(self) -> None:
        manifest = json.loads(EVALS_PATH.read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")
        self.assertTrue(set(range(1, 89)).issubset(by_id))

        case_37 = by_id[37]
        self.assertEqual(
            case_37["prompt"],
            "这是一个 Tauri 应用，前端是 React 加 Tailwind。用轻盈毛玻璃重做设置页。",
        )
        dumped_37 = json.dumps(case_37, ensure_ascii=False)
        self.assertIn("references/implementation-gpui.md", dumped_37)
        self.assertIn("references/implementation.md", dumped_37)

        expected_new = {
            85: (
                "=0.3.0",
                "gpui-kit",
                "gpui_platform_windows",
                "gpui_renderer_d3d11",
                "open_window",
                "Colorize::mix",
                "3598",
                "未验证",
            ),
            86: (
                "HyperGlass",
                "CreateTargetForHwnd(hwnd, false)",
                "ADR-0005",
                "MicaBackdrop",
                "Opaque",
                "未验证",
            ),
            87: (
                "gpui_kit::driver",
                "debug_assertions",
                "GPUI_KIT_DRIVER",
                "Metal",
                "WGPU",
                "Track A",
                "Track B",
                "slop_check.mjs",
            ),
            88: (
                "[patch.crates-io]",
                "gpui_platform_windows",
                "gpui_renderer_d3d11",
                "cargo metadata",
                "Tauri",
            ),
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

    def test_adr_0005_and_trellis_specs_document_0150_contracts(self) -> None:
        self.assertTrue(ADR_0005_PATH.is_file())
        adr5 = ADR_0005_PATH.read_text(encoding="utf-8")
        for token in (
            "status: accepted",
            "ADR-0002",
            "CreateTargetForHwnd(hwnd, false)",
            "531fd5df",
            "v1.0.0",
            "未验证",
        ):
            with self.subTest(adr5_token=token):
                self.assertIn(token, adr5)
        self.assertIn("ADR-0005", ADR_0002_PATH.read_text(encoding="utf-8"))

        self.assertTrue(BACKEND_SPEC_PATH.is_file())
        backend_spec = BACKEND_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "0.15.0",
            "GPUI_PATCH_PACKAGES",
            "gpui_platform_windows",
            "gpui_renderer_d3d11",
            "gpui-fast-platform",
            "TAURI_CARGO_PACKAGES",
        ):
            with self.subTest(backend_token=token):
                self.assertIn(token, backend_spec)

        self.assertTrue(AUTHORING_SPEC_PATH.is_file())
        authoring_spec = AUTHORING_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "### GPUI v0.3.0 & GPUI Kit v1.0.0 source baseline and ADR-0005 boundary (design-atlas 0.15.0)",
            "ADR-0005",
            "CreateTargetForHwnd(hwnd, false)",
            "test_release_0140_contract.py",
            "test_release_0150_contract.py",
            "missing evidence",
            "未验证",
        ):
            with self.subTest(authoring_token=token):
                self.assertIn(token, authoring_spec)

    def test_clean_room_and_anti_doxxing_across_skill_root(self) -> None:
        suffixes = {".md", ".json", ".yaml", ".yml", ".py", ".mjs", ".js", ".html", ".css", ".txt"}
        for path in sorted(SKILL_ROOT.rglob("*")):
            if not path.is_file() or "__pycache__" in path.parts or path.suffix not in suffixes:
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            rel = path.relative_to(SKILL_ROOT).as_posix()
            with self.subTest(file=rel):
                for bad in FORBIDDEN_TOKENS:
                    self.assertNotIn(bad, text)
                self.assertIsNone(LOCAL_USER_PATH.search(text))


if __name__ == "__main__":
    unittest.main()
