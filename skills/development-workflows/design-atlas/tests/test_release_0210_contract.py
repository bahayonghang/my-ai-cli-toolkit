#!/usr/bin/env python3
"""Release 0.21.0 contract tests for design-atlas NSH v0.11.0, translucent worst-alpha validation,
GPUI v1.1/Tauri v0.9 refresh, cross-engine governance, DA15, evals 1..136, ADR-0013, Trellis specs,
and full-deliverable hygiene/clean-room scans (#181)."""

from __future__ import annotations

import hashlib
import json
import re
import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

from _contract_helpers import (  # noqa: E402
    LOCKED_0120_DESC_TOKENS,
    LOCKED_0130_DESC_TOKENS,
    LOCKED_0140_DESC_TOKENS,
    LOCKED_0160_DESC_TOKENS,
    LOCKED_0170_DESC_TOKENS,
    LOCAL_USER_PATH,
    REPO_ROOT,
    SKILL_ROOT,
    assert_adr_0013_and_glossary,
    assert_catalog_0190_byte_invariance,
    assert_clean_room_and_anti_doxxing,
    assert_files_utf8_lf_no_trailing_whitespace,
    section_body,
    skill_version,
    subsection_body,
)

CATALOG = SKILL_ROOT / "assets" / "catalog"
EVALS_PATH = SKILL_ROOT / "evals" / "evals.json"
BACKEND_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "backend" / "skill-helper-command-contracts.md"
AUTHORING_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "guides" / "skill-authoring-conventions.md"

# Exact canonical JSON SHA-256 digest of 0.20.0 baseline evals IDs 1..126.
BASELINE_EVALS_1_126_SHA256 = "d8edb97886b4dad37e44951e1f47dd6f1358a8cb428b3f8807e0fc5282b8805d"

NEW_0180_DESC_TOKENS = (
    "motion libraries",
    "micro-interactions",
    "动效组件库",
    "微交互",
)

NEW_0190_DESC_TOKENS = (
    "206",
    "71 styles",
    "air-bloom",
    "柔雾渐变",
    "soft-mist gradients",
)

NEW_0200_DESC_TOKENS = (
    "typography",
    "modular scale",
    "字体排版",
    "模数比例",
    "混排防孤字",
)

NEW_0210_DESC_TOKENS = (
    "NSH",
    "Native Shell",
    "translucent contrast",
    "半透明最差对比度",
    "桌面反 Web 惯性",
    "窄接口封装",
)

_FORBIDDEN_ASSET_EXTS = {".ttf", ".otf", ".woff", ".woff2"}

# All tracked files created or modified inside skills/development-workflows/design-atlas in 0.21.0.
TOUCHED_0210_SKILL_FILES = (
    "SKILL.md",
    "README.md",
    "agents/interface.yaml",
    "evals/evals.json",
    "references/design-system-core.md",
    "references/design-modules.md",
    "references/desktop-shell-settings.md",
    "references/desktop-materials.md",
    "references/motion-libraries.md",
    "references/implementation.md",
    "references/implementation-gpui.md",
    "references/gpui-windows.md",
    "references/implementation-tauri.md",
    "references/implementation-nsh.md",
    "references/anti-slop.md",
    "references/review-prompt.md",
    "references/routing.md",
    "scripts/design_catalog.py",
    "scripts/design_doc.py",
    "scripts/slop_check.mjs",
    "tests/_contract_helpers.py",
    "tests/slop_check.test.mjs",
    "tests/fixtures/slop/da15-waiver/DESIGN.md",
    "tests/fixtures/slop/da15-waiver/index.html",
    "tests/test_nsh_and_governance_contract.py",
    "tests/test_design_validate.py",
    "tests/test_design_init.py",
    "tests/test_gpui_contract.py",
    "tests/test_gpui_motion_contract.py",
    "tests/test_desktop_materials.py",
    "tests/test_desktop_signals_stacks.py",
    "tests/test_da13_contract.py",
    "tests/test_da14_contract.py",
    "tests/test_da15_contract.py",
    "tests/test_release_0150_contract.py",
    "tests/test_release_0200_contract.py",
    "tests/test_release_0210_contract.py",
)

# All tracked deliverables outside skills/development-workflows/design-atlas in 0.21.0.
TOUCHED_0210_REPO_FILES = (
    "GLOSSARY.md",
    "docs/adr/0013-nsh-translucent-contrast-desktop-governance-and-da15-gate.md",
    ".trellis/spec/backend/skill-helper-command-contracts.md",
    ".trellis/spec/guides/skill-authoring-conventions.md",
    "docs/skills/development-workflows/design-atlas.md",
    "docs/en/skills/development-workflows/design-atlas.md",
)


class Release0210EntrypointContractTests(unittest.TestCase):
    def test_skill_md_0210_frontmatter_budget_workflow_tauri_nsh_and_da15(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertGreaterEqual(skill_version(skill_md), (0, 21, 0))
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
            *LOCKED_0160_DESC_TOKENS,
            *LOCKED_0170_DESC_TOKENS,
            *NEW_0180_DESC_TOKENS,
            *NEW_0190_DESC_TOKENS,
            *NEW_0200_DESC_TOKENS,
            *NEW_0210_DESC_TOKENS,
        ):
            with self.subTest(desc_token=token):
                self.assertIn(token, desc)

        workflow = section_body(skill_md, "## Workflow")
        for token in (
            "translucent-contrast-below-aa",
            "0.01",
            "ambiguous-hex-alpha",
            "207",
            "gpui-kit v1.1.0",
            "window-vibrancy v0.9.0",
            "WKWebView",
            "references/implementation-tauri.md",
            "references/implementation-nsh.md",
            "nsh",
            "DA15",
            "33",
        ):
            with self.subTest(workflow_token=token):
                self.assertIn(token, workflow)

        # Tauri universal entry relaxation: must NOT restrict implementation-tauri.md solely to
        # native backdrop / transparent WebView requests.
        self.assertNotIn(
            "load `references/implementation-tauri.md` only when native window backdrop",
            workflow,
        )

        audit = subsection_body(workflow, "### Audit branch: `audit <path>`")
        for token in ("DA14", "DA15", "nsh", "slop_check.mjs"):
            with self.subTest(audit_token=token):
                self.assertIn(token, audit)

        refs = section_body(skill_md, "## References")
        self.assertTrue((SKILL_ROOT / "references" / "implementation-nsh.md").is_file())
        for token in (
            "`references/implementation-nsh.md`",
            "gpui-kit v1.1.0",
            "window-vibrancy v0.9.0",
            "WKWebView",
        ):
            with self.subTest(refs_token=token):
                self.assertIn(token, refs)
        self.assertNotIn(
            "`signals` reports `tauri` and native window backdrop (`window-vibrancy` / Tauri v2 `WindowEffectsConfig`) is requested",
            refs,
        )

    def test_readme_commands_0210_ledger_da15_and_interface_yaml_synced(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")

        commands_sec = section_body(readme, "## 命令")
        for token in (
            "206",
            "207",
            "translucent-contrast-below-aa",
            "ambiguous-hex-alpha",
            "UI Layer Boundary",
            "Motion Inventory",
            "nsh.json",
            "nsh",
        ):
            with self.subTest(commands_token=token):
                self.assertIn(token, commands_sec)

        anti_slop_sec = section_body(readme, "## Anti-AI-slop")
        self.assertIn("DA1`–`DA15", anti_slop_sec)
        self.assertNotIn("DA1`–`DA14", anti_slop_sec)

        limits_sec = section_body(readme, "## 限制")
        for token in ("DA1`–`DA15", "DA15", "missing evidence", "未验证"):
            with self.subTest(limits_token=token):
                self.assertIn(token, limits_sec)
        self.assertNotIn("DA1`–`DA14", limits_sec)

        # Keep the research receipt tied to its release. Current anchors live in the component baseline.
        receipt = readme.split("## NSH ", 1)[1].split("\n## ", 1)[0]
        for name in ("longbridge/nsh v0.11.0", "longbridge/gpui-kit", "v1.1.0",
                     "tauri-apps/window-vibrancy", "v0.9.0"):
            self.assertIn(name, receipt)

        for token in (
            "0.21.0",
            "ADR-0013",
            "references/implementation-nsh.md",
            "UI Layer Boundary",
            "Translucent Contrast Floor",
            "Motion Inventory",
            "Context Economy",
            "translucent-contrast-below-aa",
            "ambiguous-hex-alpha",
            "5,538",
            "828",
            "794",
            "23,855",
            "2.8K",
            "2.5K",
            "longbridge/nsh-longbridge",
            "v0.1.0",
            "28",
            "joeseesun/qiaomu-macos-dev",
            "v1.1.1",
            "sthbryan/design-atlas",
            "v4.5.2",
            "CC-BY-SA-4.0",
            "ShintoKosei/nsh-miuix",
            "v0.2.1",
            "NOASSERTION",
            "1,048",
            "2026-12-24",
            "rating evidence unavailable",
            "源码审阅",
            "missing evidence",
            "未验证",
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
        for stale in ("203", "204", "205", "v1.0.0", "0.20.0"):
            with self.subTest(stale_token=stale):
                self.assertNotIn(stale, interface_yaml)
        for token in (
            "206",
            "207",
            "translucent-contrast-below-aa",
            "ambiguous-hex-alpha",
            "UI Layer Boundary",
            "Motion Inventory",
            "Context Economy",
            "references/implementation-nsh.md",
            "gpui-kit v1.1.0",
            "window-vibrancy v0.9.0",
            "WKWebView",
            "DA15",
        ):
            with self.subTest(interface_token=token):
                self.assertIn(token, interface_yaml)
        self.assertNotIn(
            "When signals reports tauri and native window backdrop is requested",
            interface_yaml,
        )


class Release0210CatalogEvalsAdrSpecsAndHygieneTests(unittest.TestCase):
    def test_catalog_206_visible_207_total_byte_invariant_against_0190_baseline(self) -> None:
        assert_catalog_0190_byte_invariance(self, CATALOG)

    def test_evals_preserve_1_to_126_canonical_digest_and_lock_127_to_136(self) -> None:
        manifest = json.loads(EVALS_PATH.read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")
        self.assertEqual(sorted(by_id)[:136], list(range(1, 137)))

        baseline_1_126 = [by_id[i] for i in range(1, 127)]
        canon = json.dumps(baseline_1_126, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        self.assertEqual(
            hashlib.sha256(canon).hexdigest(),
            BASELINE_EVALS_1_126_SHA256,
            "Baseline evals 1..126 must remain byte-identical in canonical content",
        )

        case_37 = by_id[37]
        self.assertEqual(
            case_37["prompt"],
            "这是一个 Tauri 应用，前端是 React 加 Tailwind。用轻盈毛玻璃重做设置页。",
        )

        expected_new = {
            127: ("translucent-contrast-below-aa", "#FFFFFF", "#000000", "0.01", "min_safe_alpha", "0.459"),
            128: ("ambiguous-hex-alpha", "#RGBA", "#RRGGBBAA", "rgba("),
            129: ("style:air-bloom", "207", "10", "translucent-contrast-below-aa", "provenance"),
            130: ("signals", "nsh.json", "NSH_CARGO_PACKAGES", "implementation-nsh.md", "route()"),
            131: ("props", "<Text>", ".style_when", "PointerEvents::None", "glassEffect", "slop_check.mjs"),
            132: ("UI Layer Boundary", "@design/components.md", "Motion Inventory", "@design/motion.md", "src/ui/"),
            133: ("gpui-kit", "v1.1.0", "accessibility_id", "ADR-0005", "gpui_kit::driver", "未验证"),
            134: ("Tauri", "WKWebView", "window.confirm", "window-vibrancy", "v0.9.0", "clipsToBounds", "ext-background-effect-v1", "Opaque"),
            135: ("DA15", "Reflex", "33", "Surface Wash", "DA12", "review-prompt.md", "Unverified"),
            136: ("Cross-Skill", "206", "207", "ADR-0013", "CC-BY-SA-4.0", "missing evidence"),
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

    def test_adr_0013_glossary_trellis_specs_hygiene_and_clean_room(self) -> None:
        assert_adr_0013_and_glossary(self)

        backend_spec = BACKEND_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "0.21.0",
            "ADR-0013",
            "translucent-contrast-below-aa",
            "ambiguous-hex-alpha",
            "min_safe_alpha",
            "NSH_SPEC",
            "NSH_CARGO_PACKAGES",
            "DA15",
            "da15-waiver",
            "test_nsh_and_governance_contract.py",
            "test_da15_contract.py",
            "test_release_0210_contract.py",
        ):
            with self.subTest(backend_token=token):
                self.assertIn(token, backend_spec)

        authoring_spec = AUTHORING_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "0.21.0",
            "ADR-0013",
            "references/implementation-nsh.md",
            "DA15",
            "da15-waiver",
            "test_release_0200_contract.py",
            "test_release_0210_contract.py",
            "missing evidence",
        ):
            with self.subTest(authoring_token=token):
                self.assertIn(token, authoring_spec)

        # File hygiene across BOTH in-skill files and out-of-skill 0.21.0 deliverables
        # (Windows working tree tolerates core.autocrlf CRLF while forbidding bare CR;
        # Git index and POSIX CI strictly enforce LF).
        assert_files_utf8_lf_no_trailing_whitespace(
            self,
            TOUCHED_0210_SKILL_FILES,
            root=SKILL_ROOT,
        )
        assert_files_utf8_lf_no_trailing_whitespace(
            self,
            TOUCHED_0210_REPO_FILES,
            root=REPO_ROOT,
        )

        # Anti-doxxing & mechanical clean-room across skill root and out-of-skill deliverables.
        assert_clean_room_and_anti_doxxing(self, SKILL_ROOT)
        for rel in TOUCHED_0210_REPO_FILES:
            text = (REPO_ROOT / rel).read_text(encoding="utf-8")
            with self.subTest(out_of_skill_anti_doxxing=rel):
                self.assertIsNone(LOCAL_USER_PATH.search(text))

        # No unauthorized static font assets vendored under the skill directory.
        font_files = [
            p.relative_to(SKILL_ROOT).as_posix()
            for p in SKILL_ROOT.rglob("*")
            if p.is_file() and p.suffix.lower() in _FORBIDDEN_ASSET_EXTS
        ]
        self.assertEqual(font_files, [], f"Unexpected vendored font files: {font_files}")

        # Both generated pages must show the current version, not a historical mention.
        version = skill_version((SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8"))
        current = ".".join(map(str, version))
        for docs_page in (
            "docs/skills/development-workflows/design-atlas.md",
            "docs/en/skills/development-workflows/design-atlas.md",
        ):
            text = (REPO_ROOT / docs_page).read_text(encoding="utf-8")
            with self.subTest(docs_page=docs_page):
                self.assertRegex(text, rf"(?m)^\| (?:版本|Version) \| `{re.escape(current)}` \|$")


if __name__ == "__main__":
    unittest.main()
