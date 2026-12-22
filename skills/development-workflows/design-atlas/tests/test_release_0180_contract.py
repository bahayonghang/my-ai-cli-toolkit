#!/usr/bin/env python3
"""Release 0.18.0 contract tests for design-atlas entrypoint, evals, ADR-0010, Trellis specs, and clean-room rules."""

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
    REPO_ROOT,
    SKILL_ROOT,
    assert_adr_0010_and_glossary,
    assert_clean_room_and_anti_doxxing,
)

EVALS_PATH = SKILL_ROOT / "evals" / "evals.json"
BACKEND_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "backend" / "skill-helper-command-contracts.md"
AUTHORING_SPEC_PATH = REPO_ROOT / ".trellis" / "spec" / "guides" / "skill-authoring-conventions.md"

# Exact canonical JSON SHA-256 digest of 0.17.0 baseline evals IDs 1..104
# (covers prompt, expected_output, files, assertions verbatim).
BASELINE_EVALS_1_104_SHA256 = "759c20a89c348227160f37f5359bd00ec365dd76ea80eb086e77678e84ca7007"

LOCKED_0120_DESC_TOKENS = (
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

NEW_0180_DESC_TOKENS = (
    "motion libraries",
    "micro-interactions",
    "动效组件库",
    "微交互",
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


def subsection_body(text: str, heading: str) -> str:
    m = re.search(
        rf"^{re.escape(heading)}\n(?P<body>.*?)(?=^### |^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    assert m is not None, f"Missing subsection {heading}"
    return m.group("body")


class Release0180EntrypointContractTests(unittest.TestCase):
    def test_skill_md_0180_frontmatter_and_description_budget(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(skill_version(skill_md), (0, 18, 0))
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
        ):
            with self.subTest(token=token):
                self.assertIn(token, desc)

    def test_skill_md_workflow_restyle_audit_and_references_wired_for_0180(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")

        workflow = section_body(skill_md, "## Workflow")
        for token in (
            "references/motion-libraries.md",
            "Motion Library Tier",
            "Motion Frequency Gate",
            "Post-Install Token Sanitation",
            "with_spring",
            "Presence",
            "MotionTokens",
            "DA13",
        ):
            with self.subTest(workflow_token=token):
                self.assertIn(token, workflow)

        restyle = subsection_body(workflow, "### Restyle branch")
        for token in (
            "references/motion-libraries.md",
            "Spacing-First Triage",
            "references/sidebar-architecture.md",
        ):
            with self.subTest(restyle_token=token):
                self.assertIn(token, restyle)
        self.assertRegex(restyle.lower(), r"explicit.*approval|user.*approv")
        self.assertRegex(restyle.lower(), r"already[- ]installed|reuse")
        self.assertRegex(restyle.lower(), r"build path|standalone.*page")

        audit = subsection_body(workflow, "### Audit branch: `audit <path>`")
        for token in ("DA12", "DA13"):
            with self.subTest(audit_token=token):
                self.assertIn(token, audit)

        refs = section_body(skill_md, "## References")
        self.assertTrue((SKILL_ROOT / "references" / "motion-libraries.md").is_file())
        self.assertIn("`references/motion-libraries.md`", refs)

    def test_readme_and_interface_yaml_synced_to_0180(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        for token in (
            "0.18.0",
            "references/motion-libraries.md",
            "Motion Library Tier",
            "Motion Frequency Gate",
            "Post-Install Token Sanitation",
            "Cross-Stack Motion Translation",
            "Tier 1",
            "Tier 2",
            "Tier 3",
            "Motion Primitives",
            "Cult UI",
            "Libraries.dev",
            "Animate UI",
            "React Bits",
            "Aceternity UI",
            "magnetic",
            "voice-position",
            "mood-recognition",
            "MotionConfig",
            "with_spring",
            "Presence",
            "MotionTokens",
            "DA13",
            "DA1`–`DA13",
            "ADR-0010",
            "ADR-0005",
            "Track B",
            "@jackluos3lpo",
            "emilkowalski/skills@find-animation-opportunities",
            "TryGhost/Ghost@shade-shadcn-install",
            "pbakaus/impeccable",
            "freshtechbro/claudedesignskills@animated-component-libraries",
            "philotheephilix/reactbits.dev-skill@react-bits",
            "NOASSERTION",
            "rating evidence unavailable",
            "missing evidence",
            "未验证",
        ):
            with self.subTest(readme_token=token):
                self.assertIn(token, readme)

        anti_slop_sec = section_body(readme, "## Anti-AI-slop")
        self.assertIn("DA1`–`DA13", anti_slop_sec)
        self.assertNotIn("DA1`–`DA12", anti_slop_sec)

        limits = section_body(readme, "## 限制")
        for token in ("DA1`–`DA13", "DA13", "missing evidence", "未验证"):
            with self.subTest(limits_token=token):
                self.assertIn(token, limits)
        self.assertNotIn("DA1`–`DA12", limits)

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
            "205",
            "references/motion-libraries.md",
            "Motion Library Tier",
            "Motion Frequency Gate",
            "Post-Install Token Sanitation",
            "with_spring",
            "Presence",
            "MotionTokens",
            "DA13",
        ):
            with self.subTest(interface_token=token):
                self.assertIn(token, interface_yaml)
        self.assertRegex(interface_yaml.lower(), r"explicit.*approval|user.*approv")


class Release0180EvalsAdrSpecsAndCleanRoomTests(unittest.TestCase):
    def test_evals_preserve_1_to_104_canonical_digest_and_lock_105_to_112(self) -> None:
        manifest = json.loads(EVALS_PATH.read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")
        self.assertEqual(sorted(by_id), list(range(1, 113)))

        baseline_1_104 = [by_id[i] for i in range(1, 105)]
        canon = json.dumps(baseline_1_104, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        self.assertEqual(
            hashlib.sha256(canon).hexdigest(),
            BASELINE_EVALS_1_104_SHA256,
            "Baseline evals 1..104 must remain byte-identical in canonical content",
        )

        case_37 = by_id[37]
        self.assertEqual(
            case_37["prompt"],
            "这是一个 Tauri 应用，前端是 React 加 Tailwind。用轻盈毛玻璃重做设置页。",
        )
        dumped_37 = json.dumps(case_37, ensure_ascii=False)
        self.assertIn("references/implementation-gpui.md", dumped_37)
        self.assertIn("references/implementation.md", dumped_37)

        expected_new = {
            105: (
                "references/motion-libraries.md",
                "Motion Library Tier",
                "Post-Install Token Sanitation",
                "27",
                "DA13",
                "MotionConfig",
            ),
            106: (
                "Motion Frequency Gate",
                "100+/day",
                "Animate UI",
                "Radix",
                "Base UI",
            ),
            107: (
                "Libraries.dev",
                "Tier 1",
                "Tier 3",
                "magnetic",
                "voice-position",
                "mood-recognition",
                "Pro",
            ),
            108: (
                "Restyle",
                "references/motion-libraries.md",
                "WAAPI",
                "CSS",
                "Vue",
            ),
            109: (
                "DA13",
                "Reflex",
                "Tier 3",
                "ADR-0005",
                "Track B",
                "27",
                "48",
                "33",
            ),
            110: (
                "v0.3.0",
                "v1.0.0",
                "with_spring",
                "Presence",
                "MotionTokens",
                "reduce_motion",
                "Shimmer",
                "WebGL",
                "Track B",
                "ADR-0005",
                "未验证",
            ),
            111: (
                "signals",
                "notes",
                "9",
                "prompt",
                "@base-ui-components/react",
                "route",
                "references/motion-libraries.md",
            ),
            112: (
                "ADR-0010",
                "205",
                "206",
                "style:riso",
                "missing evidence",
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

    def test_adr_0010_glossary_and_trellis_specs_document_0180_contracts(self) -> None:
        assert_adr_0010_and_glossary(self)

        self.assertTrue(BACKEND_SPEC_PATH.is_file())
        backend_spec = BACKEND_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "0.18.0",
            "DA13",
            "da13-waiver",
            "references/motion-libraries.md",
            "test_motion_libraries_contract.py",
            "test_da13_contract.py",
            "test_release_0180_contract.py",
        ):
            with self.subTest(backend_token=token):
                self.assertIn(token, backend_spec)

        self.assertTrue(AUTHORING_SPEC_PATH.is_file())
        authoring_spec = AUTHORING_SPEC_PATH.read_text(encoding="utf-8")
        for token in (
            "0.18.0",
            "references/motion-libraries.md",
            "DA13",
            "da13-waiver",
            "ADR-0010",
            "test_release_0170_contract.py",
            "test_release_0180_contract.py",
            "missing evidence",
        ):
            with self.subTest(authoring_token=token):
                self.assertIn(token, authoring_spec)

    def test_clean_room_and_anti_doxxing_across_skill_root(self) -> None:
        assert_clean_room_and_anti_doxxing(self)


if __name__ == "__main__":
    unittest.main()
