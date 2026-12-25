#!/usr/bin/env python3
"""Contract and signal tests for ADR-0013, cross-engine governance, and NSH v0.11.0 (#177)."""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

from _contract_helpers import (  # noqa: E402
    ADR_0013_PATH,
    GLOSSARY_PATH,
    REPO_ROOT,
    SKILL_ROOT,
    assert_adr_0013_and_glossary,
    assert_catalog_0190_byte_invariance,
    assert_clean_room_and_anti_doxxing,
    assert_files_utf8_lf_no_trailing_whitespace,
    inline_targets,
    section_body,
)

REFERENCES = SKILL_ROOT / "references"
NSH_DOC = REFERENCES / "implementation-nsh.md"
CORE_DOC = REFERENCES / "design-system-core.md"
MODULES_DOC = REFERENCES / "design-modules.md"
SHELL_DOC = REFERENCES / "desktop-shell-settings.md"
MOTION_DOC = REFERENCES / "motion-libraries.md"
IMPL_DOC = REFERENCES / "implementation.md"
SCRIPT = SKILL_ROOT / "scripts" / "design_catalog.py"

_spec = importlib.util.spec_from_file_location("design_catalog_nsh_contract", SCRIPT)
dc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dc)

EXPECTED_SIGNAL_KEYS = {
    "root",
    "project",
    "dependency_hints",
    "frameworks",
    "palette",
    "fonts",
    "tailwind",
    "design_md",
    "notes",
}

_LINK_DEF = re.compile(r"^\[([^\]]+)\]:\s*(\S+)\s*$", re.MULTILINE)
_FORBIDDEN_ASSET_EXTS = {".ttf", ".otf", ".woff", ".woff2"}

TOUCHED_SKILL_FILES = (
    "references/implementation-nsh.md",
    "references/design-system-core.md",
    "references/design-modules.md",
    "references/desktop-shell-settings.md",
    "references/motion-libraries.md",
    "references/implementation.md",
    "scripts/design_catalog.py",
    "tests/_contract_helpers.py",
    "tests/test_nsh_and_governance_contract.py",
)

TOUCHED_REPO_FILES = (
    "GLOSSARY.md",
    "docs/adr/0013-nsh-translucent-contrast-desktop-governance-and-da15-gate.md",
)


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


class NshAndGovernanceContractTests(unittest.TestCase):
    def test_glossary_and_adr_0013_lock_domain_baseline(self) -> None:
        assert_adr_0013_and_glossary(self)

    def test_cross_engine_governance_increments_and_links(self) -> None:
        core = CORE_DOC.read_text(encoding="utf-8")
        for token in (
            "UI Layer Boundary",
            "src/ui/",
            "variant",
            "size",
            "Context Economy",
            "Delete",
            "删除",
            "Management",
            "管理",
            "Module",
            "模块",
            "Operation",
            "操作",
            "▾",
            "✕",
            "No Double Padding",
            "Accent-Masked Hierarchy Check",
        ):
            with self.subTest(doc="design-system-core.md", token=token):
                self.assertIn(token, core)

        modules = MODULES_DOC.read_text(encoding="utf-8")
        for token in (
            "UI Layer Boundary",
            "## UI Layer Boundary",
            "Motion Inventory",
            "## Motion Inventory",
            "Cross-Skill Precedence Order",
            "跨 UI Skill 冲突裁决优先级",
            "DESIGN.md",
            "5-Level Conflict Priority Order",
        ):
            with self.subTest(doc="design-modules.md", token=token):
                self.assertIn(token, modules)

        shell = SHELL_DOC.read_text(encoding="utf-8")
        for token in (
            "cursor: default",
            "cursor: pointer",
            "overscroll-behavior: none",
            "Escape",
            "backdrop_blur",
            "Linux (`solid`)",
            "No Double Padding",
            "Accent-Masked Hierarchy Check",
        ):
            with self.subTest(doc="desktop-shell-settings.md", token=token):
                self.assertIn(token, shell)

        motion = MOTION_DOC.read_text(encoding="utf-8")
        self.assertIn("Motion Inventory", motion)
        self.assertIn("[implementation-nsh.md](implementation-nsh.md)", motion)

        impl = IMPL_DOC.read_text(encoding="utf-8")
        self.assertIn("[implementation-nsh.md](implementation-nsh.md)", impl)
        self.assertIn("`nsh`", impl)

        for path in (NSH_DOC, CORE_DOC, MODULES_DOC, SHELL_DOC, MOTION_DOC, IMPL_DOC):
            text = path.read_text(encoding="utf-8")
            for target in inline_targets(text):
                if target.startswith(("http://", "https://", "mailto:")):
                    continue
                resolved = (path.parent / target).resolve()
                with self.subTest(file=path.name, link=target):
                    self.assertTrue(resolved.is_file(), f"Broken link {target} in {path.name}")
                    resolved.relative_to(SKILL_ROOT.resolve())

    def test_nsh_reference_covers_v0110_contracts_and_evidence_anchors(self) -> None:
        self.assertTrue(NSH_DOC.is_file(), "references/implementation-nsh.md must exist")
        text = NSH_DOC.read_text(encoding="utf-8")
        for token in (
            "v0.11.0",
            "Apache-2.0",
            "Last verified: 2026-12-24 against",
            "source",
            "未验证",
            "nsh.json",
            "nshm",
            "TSX",
            "props",
            "<Text>",
            "<View>",
            "nsh/base",
            "src/ui/",
            "UI Layer Boundary",
            "window.backdrop",
            "glassEffect",
            "regular interactive",
            "Android 13+",
            "128",
            "backdrop_blur",
            ".style_when",
            "PointerEvents::None",
            "nsh check",
            "nsh build",
            "nsh test",
            "nsh run",
            "Motion Inventory",
            "unverified",
            "slop_check.mjs",
            "anti-slop.md",
            "33",
            "Opaque",
        ):
            with self.subTest(nsh_token=token):
                self.assertIn(token, text)

        defs = dict(_LINK_DEF.findall(text))
        self.assertGreaterEqual(len(defs), 1, "Expected https:// reference links in implementation-nsh.md")
        body = _LINK_DEF.sub("", text)
        used = set(re.findall(r"\]\[([^\]]+)\]", body))
        self.assertEqual(used - set(defs), set(), "Undefined reference-style link in implementation-nsh.md")
        self.assertEqual(set(defs) - used, set(), "Unused reference-style link in implementation-nsh.md")
        for label, url in defs.items():
            with self.subTest(ref_link=label):
                self.assertTrue(url.startswith("https://"), f"{label} must use https://")

    def test_catalog_invariance_hygiene_and_clean_room_mechanical_scan(self) -> None:
        assert_catalog_0190_byte_invariance(self)
        assert_files_utf8_lf_no_trailing_whitespace(
            self,
            TOUCHED_SKILL_FILES,
            root=SKILL_ROOT,
            check_bare_catalog_path_in_md=True,
        )
        assert_files_utf8_lf_no_trailing_whitespace(
            self,
            TOUCHED_REPO_FILES,
            root=REPO_ROOT,
        )
        assert_clean_room_and_anti_doxxing(self)
        # Mechanical check that no unauthorized binary font assets were vendored.
        font_files = [
            p.relative_to(SKILL_ROOT).as_posix()
            for p in SKILL_ROOT.rglob("*")
            if p.is_file() and p.suffix.lower() in _FORBIDDEN_ASSET_EXTS
        ]
        self.assertEqual(font_files, [], f"Unexpected vendored font files: {font_files}")


class NshSignalsTests(unittest.TestCase):
    def _assert_single_nsh_hit(self, data: dict) -> None:
        self.assertEqual(set(data.keys()), EXPECTED_SIGNAL_KEYS)
        self.assertEqual(data["frameworks"].count("nsh"), 1, data["frameworks"])
        nsh_notes = [n for n in data["notes"] if dc.NSH_SPEC in n]
        self.assertEqual(len(nsh_notes), 1, data["notes"])
        self.assertTrue((SKILL_ROOT / dc.NSH_SPEC).is_file())
        self.assertFalse(
            [n for n in data["notes"] if "vendored/patched GPUI" in n],
            data["notes"],
        )

    def test_nsh_constants_and_disjointness(self) -> None:
        self.assertEqual(dc.NSH_SPEC, "references/implementation-nsh.md")
        self.assertEqual(
            dc.NSH_CARGO_PACKAGES,
            frozenset({"nsh", "nsh-core", "nsh-base", "nsh-longbridge"}),
        )
        self.assertTrue(dc.NSH_CARGO_PACKAGES.isdisjoint(dc.GPUI_PATCH_PACKAGES))
        self.assertTrue(dc.NSH_CARGO_PACKAGES.isdisjoint(dc.CARGO_FRAMEWORKS.keys()))
        self.assertTrue(dc.NSH_CARGO_PACKAGES.isdisjoint(dc.TAURI_CARGO_PACKAGES))

    def test_nsh_positive_fixtures_and_deduplication(self) -> None:
        cases = (
            ("valid_nsh_json", {"nsh.json": '{"name": "demo", "targets": ["macos", "ios"]}\n'}),
            ("cargo_nsh", {"Cargo.toml": '[package]\nname = "a"\n\n[dependencies]\nnsh = "0.11"\n'}),
            ("cargo_nsh_core", {"Cargo.toml": '[package]\nname = "a"\n\n[dependencies]\nnsh-core = "0.11"\n'}),
            ("cargo_nsh_base", {"Cargo.toml": '[workspace.dependencies]\nnsh-base = "0.11"\n'}),
            (
                "cargo_target_nsh_longbridge",
                {
                    "Cargo.toml": (
                        '[package]\nname = "a"\n\n'
                        '[target.\'cfg(target_os = "macos")\'.dependencies]\n'
                        'nsh-longbridge = "0.11"\n'
                    )
                },
            ),
            (
                "cargo_renamed_package_nsh_core",
                {
                    "Cargo.toml": (
                        '[package]\nname = "a"\n\n'
                        '[dependencies]\n'
                        'shell = { package = "nsh-core", version = "0.11" }\n'
                    )
                },
            ),
            (
                "both_nsh_json_and_cargo_dedup",
                {
                    "nsh.json": '{"name": "hybrid"}\n',
                    "Cargo.toml": '[package]\nname = "a"\n\n[dependencies]\nnsh = "0.11"\nnsh-core = "0.11"\n',
                },
            ),
            (
                "local_path_and_patch_no_gpui_warning",
                {
                    "Cargo.toml": (
                        '[package]\nname = "a"\n\n'
                        '[dependencies]\n'
                        'nsh = { path = "../nsh" }\n\n'
                        '[patch.crates-io]\n'
                        'nsh-core = { path = "../nsh-core" }\n'
                    )
                },
            ),
        )
        for label, files in cases:
            with self.subTest(fixture=label):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    for rel, content in files.items():
                        path = root / rel
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_text(content, encoding="utf-8")
                    data = dc.collect_signals(root)
                self._assert_single_nsh_hit(data)

    def test_nsh_negative_fixtures_and_malformed_nsh_json(self) -> None:
        bad_json_cases = (
            ("empty_nsh_json", ""),
            ("malformed_nsh_json", "{broken"),
            ("array_nsh_json", '["nsh"]\n'),
            ("string_nsh_json", '"nsh"\n'),
            ("number_nsh_json", "42\n"),
        )
        for label, raw in bad_json_cases:
            with self.subTest(fixture=label):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    (root / "nsh.json").write_text(raw, encoding="utf-8")
                    data = dc.collect_signals(root)
                self.assertEqual(set(data.keys()), EXPECTED_SIGNAL_KEYS)
                self.assertNotIn("nsh", data["frameworks"])
                self.assertTrue(
                    any("nsh.json skipped:" in note for note in data["notes"]),
                    data["notes"],
                )
                self.assertFalse(
                    any(dc.NSH_SPEC in note for note in data["notes"]),
                    data["notes"],
                )

        non_nsh_cargo_cases = (
            ("prefix_nsh_foo", '[package]\nname = "a"\n\n[dependencies]\nnsh-foo = "0.1"\n'),
            (
                "renamed_away_from_nsh",
                '[package]\nname = "a"\n\n[dependencies]\nnsh = { package = "unrelated", version = "1.0" }\n',
            ),
            (
                "dev_dependencies_nsh_ignored",
                '[package]\nname = "a"\n\n[dev-dependencies]\nnsh = "0.11"\n',
            ),
        )
        for label, toml_text in non_nsh_cargo_cases:
            with self.subTest(fixture=label):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    (root / "Cargo.toml").write_text(toml_text, encoding="utf-8")
                    data = dc.collect_signals(root)
                self.assertNotIn("nsh", data["frameworks"])
                self.assertFalse(
                    any(dc.NSH_SPEC in note for note in data["notes"]),
                    data["notes"],
                )

    def test_cli_signals_key_invariance_and_route_zero_perturbation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "nsh.json").write_text('{"name": "nsh-desk"}\n', encoding="utf-8")
            (root / "README.md").write_text("# Operations Workbench\n", encoding="utf-8")

            proc_no_prompt = run_cli("signals", "--root", str(root))
            self.assertEqual(proc_no_prompt.returncode, 0, proc_no_prompt.stderr)
            payload_no_prompt = json.loads(proc_no_prompt.stdout)
            self.assertEqual(set(payload_no_prompt.keys()), EXPECTED_SIGNAL_KEYS)
            self.assertIn("nsh", payload_no_prompt["frameworks"])

            proc_prompt = run_cli("signals", "--root", str(root), "--prompt", "desktop dashboard")
            self.assertEqual(proc_prompt.returncode, 0, proc_prompt.stderr)
            payload_prompt = json.loads(proc_prompt.stdout)
            self.assertEqual(set(payload_prompt.keys()), EXPECTED_SIGNAL_KEYS | {"prompt"})

            route_nsh = run_cli("route", "--root", str(root), "--prompt", "desktop dashboard", "--format", "json")
            self.assertEqual(route_nsh.returncode, 0, route_nsh.stderr)
            (root / "nsh.json").unlink()
            route_plain = run_cli("route", "--root", str(root), "--prompt", "desktop dashboard", "--format", "json")
            self.assertEqual(route_plain.returncode, 0, route_plain.stderr)
            self.assertEqual(
                [(item["id"], item["score"]) for item in json.loads(route_nsh.stdout)["picks"]],
                [(item["id"], item["score"]) for item in json.loads(route_plain.stdout)["picks"]],
            )

    def test_non_nsh_web_gpui_and_tauri_projects_have_zero_perturbation(self) -> None:
        cases = (
            (
                "plain_web_css",
                {
                    "package.json": json.dumps({"name": "web-app", "dependencies": {"react": "19"}}),
                    "styles.css": ":root { --color-canvas: #faf9f5; --color-primary: #2563eb; }\n",
                },
                ["react"],
            ),
            (
                "gpui_rust",
                {
                    "Cargo.toml": '[package]\nname = "desk"\n\n[dependencies]\ngpui = "=0.3.0"\n',
                },
                ["gpui"],
            ),
            (
                "tauri_app",
                {
                    "package.json": json.dumps({"name": "tauri-app", "dependencies": {"@tauri-apps/api": "2"}}),
                },
                ["tauri"],
            ),
        )
        for label, files, expected_frameworks in cases:
            with self.subTest(project=label):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    for rel, content in files.items():
                        (root / rel).write_text(content, encoding="utf-8")
                    data = dc.collect_signals(root)
                self.assertEqual(data["frameworks"], expected_frameworks)
                self.assertFalse(any(dc.NSH_SPEC in note for note in data["notes"]), data["notes"])
                self.assertFalse(any("nsh.json skipped:" in note for note in data["notes"]), data["notes"])


if __name__ == "__main__":
    unittest.main()
