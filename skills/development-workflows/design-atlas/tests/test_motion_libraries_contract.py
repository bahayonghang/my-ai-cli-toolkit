#!/usr/bin/env python3
"""Contract and signal tests for references/motion-libraries.md, ADR-0010, glossary terms, and Web motion signals."""

from __future__ import annotations

import hashlib
import json
import os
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
    SKILL_ROOT,
    assert_adr_0010_and_glossary,
    assert_clean_room_and_anti_doxxing,
)

SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import design_catalog as dc  # noqa: E402

REFERENCES = SKILL_ROOT / "references"
CATALOG = SKILL_ROOT / "assets" / "catalog"
CLI = SCRIPTS_DIR / "design_catalog.py"
MOTION_DOC = REFERENCES / "motion-libraries.md"

POINTER_REFERENCES = (
    "references/implementation.md",
    "references/craft-polish.md",
    "references/design-modules.md",
    "references/design-system-core.md",
    "references/restyle.md",
)

ALL_TOUCHED_DOCS = (
    "references/motion-libraries.md",
    *POINTER_REFERENCES,
)

ALL_TOUCHED_FILES = (
    *ALL_TOUCHED_DOCS,
    "scripts/design_catalog.py",
    "tests/_contract_helpers.py",
    "tests/test_motion_libraries_contract.py",
)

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

# Exact SHA-256 baseline digests matching the 0.16.0 / 0.17.0 release catalog (205 visible / 206 total).
BASELINE_INDEX_SHA256 = "fbc584fab9406f4246a4888dac8aa8e114fa2f89ed974f8c02829672346cfe71"
BASELINE_ALL_ENTRIES_MANIFEST_SHA256 = "65548a79666db268ff5876108406671827e62a354092bfa8c60aa4d274872732"
BASELINE_FIRST_PARTY_MANIFEST_SHA256 = "32f3696d4188cd5c22f38ae8cd717ad013442e590458ff07349a415d20302422"
BASELINE_OVERLAYS_MANIFEST_SHA256 = "13435e574f4bdd7becc5d3667beaf3b36022aabd29808724fa24763aeb1e884c"
BASELINE_ALL_CATALOG_MANIFEST_SHA256 = "ca6be31d1e088d748e70cfc28f937a08512c90fa5f54040ddba13e62e3f7c31c"

UNANCHORED_HYPE_PATTERNS = (
    re.compile(r"高级感"),
    re.compile(r"赏心悦目"),
    re.compile(r"\bsleek\b", re.IGNORECASE),
    re.compile(r"\bstunning\b", re.IGNORECASE),
)


def inline_targets(text: str) -> list[str]:
    return re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text)


def manifest_sha256(paths: list[Path], base: Path) -> str:
    h = hashlib.sha256()
    relative_paths = (p.relative_to(base).as_posix() for p in paths)
    for rel in sorted(relative_paths, key=lambda name: (name.casefold(), name)):
        p = base / rel
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        h.update(f"{rel}\0{digest}\n".encode("utf-8"))
    return h.hexdigest()


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class MotionLibrariesContractTests(unittest.TestCase):
    def test_glossary_and_adr_0010_lock_domain_baseline(self) -> None:
        assert_adr_0010_and_glossary(self)

    def test_motion_doc_exists_and_is_reachable_from_all_five_web_references(self) -> None:
        self.assertTrue(
            MOTION_DOC.is_file(),
            "references/motion-libraries.md must exist",
        )
        for relative in POINTER_REFERENCES:
            with self.subTest(relative=relative):
                path = SKILL_ROOT / relative
                text = path.read_text(encoding="utf-8")
                targets = inline_targets(text)
                resolved = {(path.parent / target).resolve() for target in targets if "://" not in target}
                self.assertIn(
                    MOTION_DOC.resolve(),
                    resolved,
                    f"{relative} must link [motion-libraries.md](motion-libraries.md)",
                )

    def test_local_links_in_motion_doc_and_pointer_references_resolve_inside_skill(self) -> None:
        for relative in ALL_TOUCHED_DOCS:
            path = SKILL_ROOT / relative
            text = path.read_text(encoding="utf-8")
            local_targets = [t for t in inline_targets(text) if "://" not in t]
            self.assertTrue(local_targets, f"{relative} should contain local cross-links")
            for target in local_targets:
                with self.subTest(file=relative, target=target):
                    resolved = (path.parent / target).resolve()
                    self.assertTrue(
                        resolved.is_relative_to(SKILL_ROOT.resolve()),
                        f"{relative}: link escapes SKILL_ROOT: {target}",
                    )
                    self.assertTrue(resolved.is_file(), f"{relative}: broken local link: {target}")

    def test_motion_doc_covers_dual_track_tiers_frequency_sanitation_translation_never_copy_and_sources(self) -> None:
        text = MOTION_DOC.read_text(encoding="utf-8")

        for token in (
            # Domain terms
            "Motion Frequency Gate",
            "Post-Install Token Sanitation",
            "Motion Library Tier",
            "Cross-Stack Motion Translation",
            # Dual-track dependency policy & non-React fallback
            "Operate/Workbench",
            "AI-Native",
            "Persuade/Showcase",
            "Restyle",
            "@starting-style",
            "WAAPI",
            "View Transitions",
            "Vue",
            "Svelte",
            "Astro",
            # Tier 1 MIT sources & 9 Libraries.dev packages
            "Tier 1",
            "Motion Primitives",
            "Cult UI",
            "Libraries.dev",
            "border-beam",
            "thinking-orbs",
            "gooey",
            "voice-ring",
            "distortion-waves",
            "bot-avatars",
            "metal",
            "`voice`",
            "`image`",
            "`three`",
            "SwiftUI",
            # Tier 2 end-product free non-OSI sources
            "Tier 2",
            "Animate UI",
            "Commons Clause",
            "React Bits",
            "Aceternity UI",
            "@aceternity",
            "Radix UI",
            "Base UI",
            # Tier 3 explicit exclusions
            "Tier 3",
            "magnetic",
            "voice-position",
            "mood-recognition",
            "Pro",
            "Studio",
            # 4-tier Motion Frequency Gate
            "100+/day",
            "tens/day",
            "occasional",
            "rare",
            "AI-waiting",
            # Pre-install guard & 6-step Post-Install Token Sanitation
            "shadcn",
            "jsrepo",
            "bg-slate-900",
            "text-indigo-500",
            "dark:",
            "prefers-reduced-motion",
            "motion-reduce:",
            "motion-safe:",
            'MotionConfig reducedMotion="user"',
            "matchMedia",
            "transition-all",
            "margin",
            "padding",
            ":focus-visible",
            'aria-hidden="true"',
            "<canvas>",
            "<svg>",
            # Exact gate ownership separation
            "`2a`",
            "`2b`",
            "`10a`",
            "`10b`",
            "`11`",
            "`12`",
            "`15`",
            "`27`",
            "`29`",
            "`33`",
            "`48`",
            "`74`",
            "`DA13`",
            "33",
            # Cross-stack Web <-> GPUI translation & hard boundaries
            "[implementation-gpui.md](implementation-gpui.md)",
            "with_spring",
            "Presence",
            "MotionTokens",
            "Shimmer",
            "Skeleton",
            "Spinner",
            "with_max_fps",
            "WebGL",
            "feColorMatrix",
            "ADR-0005",
            "Track B",
            "<= 1",
            "60s",
            "未验证",
            # Never Copy, clean-room attribution, qiaomu-meta precedent ledger, missing evidence
            "Never Copy",
            "Focal Budget",
            "ADR-0010",
            "205",
            "206",
            "style:riso",
            "<skill-dir>/scripts/design_catalog.py",
            "py -3",
            "@jackluos3lpo",
            "rating evidence unavailable",
            "emilkowalski/skills@find-animation-opportunities",
            "animation-performance",
            "TryGhost/Ghost@shade-shadcn-install",
            "pbakaus/impeccable",
            "freshtechbro/claudedesignskills@animated-component-libraries",
            "philotheephilix/reactbits.dev-skill@react-bits",
            "NOASSERTION",
            "missing evidence",
            # Local cross-links
            "[anti-slop.md](anti-slop.md)",
            "[implementation.md](implementation.md)",
            "[restyle.md](restyle.md)",
            "[craft-polish.md](craft-polish.md)",
        ):
            with self.subTest(token=token):
                self.assertIn(token, text)

        # Step 3 of Post-Install Token Sanitation must explicitly provide independent counter-examples
        # for both CSS Gate 27 and JS DA13 layers.
        self.assertRegex(
            text,
            r"(?is)Gate\s*`?27`?.*counter-example|counter-example.*Gate\s*`?27`?",
            "Step 3 must carry an explicit counter-example for CSS/Tailwind Gate 27",
        )
        self.assertRegex(
            text,
            r"(?is)DA13.*counter-example|counter-example.*DA13",
            "Step 3 must carry an explicit counter-example for JS MotionConfig/matchMedia DA13",
        )

        # Paired Do / Don't across every core section.
        do_count = len(re.findall(r"\*\*Do:\*\*", text))
        dont_count = len(re.findall(r"\*\*Don't:\*\*", text))
        self.assertGreaterEqual(do_count, 6, f"Expected >= 6 **Do:** anchors, got {do_count}")
        self.assertEqual(do_count, dont_count, "Every **Do:** must pair with a **Don't:**")

        for bad_re in UNANCHORED_HYPE_PATTERNS:
            with self.subTest(hype=bad_re.pattern):
                self.assertIsNone(bad_re.search(text))

    def test_pointer_references_align_dual_track_dependency_policy_and_restyle_sections_5_6(self) -> None:
        impl_doc = (REFERENCES / "implementation.md").read_text(encoding="utf-8")
        self.assertNotIn("gpui-windows.md", impl_doc)
        self.assertIn("[motion-libraries.md](motion-libraries.md)", impl_doc)
        self.assertIn("Post-Install Token Sanitation", impl_doc)

        craft_doc = (REFERENCES / "craft-polish.md").read_text(encoding="utf-8")
        self.assertIn("[motion-libraries.md](motion-libraries.md)", craft_doc)
        self.assertNotRegex(craft_doc, r"\bDA13\b", "craft-polish.md must not invent/duplicate DA13")

        mod_doc = (REFERENCES / "design-modules.md").read_text(encoding="utf-8")
        self.assertIn("[motion-libraries.md](motion-libraries.md)", mod_doc)

        core_doc = (REFERENCES / "design-system-core.md").read_text(encoding="utf-8")
        self.assertIn("[motion-libraries.md](motion-libraries.md)", core_doc)

        restyle_doc = (REFERENCES / "restyle.md").read_text(encoding="utf-8")
        self.assertIn("[motion-libraries.md](motion-libraries.md)", restyle_doc)

        sec5 = re.search(r"^## 5\. Preserve\n(?P<body>.*?)(?=^## 6\.)", restyle_doc, re.MULTILINE | re.DOTALL)
        sec6 = re.search(r"^## 6\. Fix order\n(?P<body>.*?)(?=^## 7\.)", restyle_doc, re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(sec5)
        self.assertIsNotNone(sec6)
        assert sec5 is not None and sec6 is not None
        sec5_body = sec5.group("body")
        sec6_body = sec6.group("body")
        self.assertIn("[motion-libraries.md](motion-libraries.md)", sec5_body)
        self.assertRegex(sec5_body.lower(), r"explicit.*approval|user.*approv")
        self.assertRegex(sec5_body.lower(), r"already[- ]installed|existing.*motion|reuse")
        self.assertRegex(sec5_body.lower(), r"build path|new.*page")
        self.assertIn("[motion-libraries.md](motion-libraries.md)", sec6_body)
        self.assertRegex(sec6_body.lower(), r"explicit.*approval|user.*approv")

    def test_no_bare_scripts_design_catalog_path_in_touched_references(self) -> None:
        bare_re = re.compile(r"(?<!<skill-dir>/)scripts/design_catalog\.py")
        for relative in ALL_TOUCHED_DOCS:
            with self.subTest(file=relative):
                text = (SKILL_ROOT / relative).read_text(encoding="utf-8")
                self.assertIsNone(
                    bare_re.search(text),
                    f"{relative} must use <skill-dir>/scripts/design_catalog.py placeholder",
                )

    def test_catalog_count_and_byte_invariance_against_release_baseline(self) -> None:
        index = json.loads((CATALOG / "index.json").read_text(encoding="utf-8"))
        entries = index["entries"]
        self.assertEqual(len(entries), 206)
        visible = [e for e in entries if not e.get("superseded_by")]
        self.assertEqual(len(visible), 205)
        self.assertEqual([e["id"] for e in entries if e.get("superseded_by")], ["style:riso"])
        self.assertEqual(
            hashlib.sha256((CATALOG / "index.json").read_bytes()).hexdigest(),
            BASELINE_INDEX_SHA256,
        )
        entry_paths = [CATALOG / e["path"] for e in entries]
        fp_paths = list((CATALOG / "first-party").glob("*.md"))
        overlay_paths = list((CATALOG / "overlays").glob("*.json"))
        all_files = [p for p in CATALOG.rglob("*") if p.is_file()]
        self.assertEqual(manifest_sha256(entry_paths, CATALOG), BASELINE_ALL_ENTRIES_MANIFEST_SHA256)
        self.assertEqual(manifest_sha256(fp_paths, CATALOG), BASELINE_FIRST_PARTY_MANIFEST_SHA256)
        self.assertEqual(manifest_sha256(overlay_paths, CATALOG), BASELINE_OVERLAYS_MANIFEST_SHA256)
        self.assertEqual(manifest_sha256(all_files, CATALOG), BASELINE_ALL_CATALOG_MANIFEST_SHA256)

    def test_touched_files_are_utf8_lf_without_trailing_whitespace_and_clean_room_holds(self) -> None:
        for relative in ALL_TOUCHED_FILES:
            path = SKILL_ROOT / relative
            with self.subTest(file=relative):
                raw = path.read_bytes()
                self.assertNotIn(b"\r", raw.replace(b"\r\n", b"\n"), f"{relative} has bare CR bytes")
                if os.name != "nt":
                    self.assertNotIn(b"\r\n", raw, f"{relative} must use LF line endings")
                text = raw.decode("utf-8").replace("\r\n", "\n")
                self.assertTrue(text.endswith("\n"), f"{relative} must end with a single newline")
                self.assertFalse(text.endswith("\n\n"), f"{relative} must not have extra trailing blank lines")
                for idx, line in enumerate(text.splitlines(), start=1):
                    self.assertEqual(line, line.rstrip(" \t"), f"{relative}:{idx} has trailing whitespace")

        assert_clean_room_and_anti_doxxing(self)


class WebMotionSignalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = dc.load_index()
        cls.items = dc.enrich(cls.index)
        cls.overlay = dc.load_overlay()

    def test_motion_libraries_spec_constant_points_to_existing_reference(self) -> None:
        self.assertEqual(dc.MOTION_LIBRARIES_SPEC, "references/motion-libraries.md")
        self.assertTrue((SKILL_ROOT / dc.MOTION_LIBRARIES_SPEC).is_file())

    def test_signals_top_level_keys_invariant_with_and_without_prompt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                json.dumps({"name": "motion-app", "dependencies": {"react": "19", "motion": "12"}}),
                encoding="utf-8",
            )
            (root / "components.json").write_text(json.dumps({"style": "new-york"}), encoding="utf-8")

            direct = dc.collect_signals(root)
            self.assertEqual(set(direct.keys()), EXPECTED_SIGNAL_KEYS)
            self.assertEqual(len(direct), 9)

            proc_no_prompt = run_cli("signals", "--root", str(root))
            self.assertEqual(proc_no_prompt.returncode, 0, proc_no_prompt.stderr)
            cli_no_prompt = json.loads(proc_no_prompt.stdout)
            self.assertEqual(set(cli_no_prompt.keys()), EXPECTED_SIGNAL_KEYS)
            self.assertEqual(len(cli_no_prompt), 9)

            proc_with_prompt = run_cli("signals", "--root", str(root), "--prompt", "AI 产品展示页")
            self.assertEqual(proc_with_prompt.returncode, 0, proc_with_prompt.stderr)
            cli_with_prompt = json.loads(proc_with_prompt.stdout)
            self.assertEqual(set(cli_with_prompt.keys()), EXPECTED_SIGNAL_KEYS | {"prompt"})
            self.assertEqual(len(cli_with_prompt), 10)
            self.assertEqual(cli_with_prompt["prompt"]["text"], "AI 产品展示页")

    def test_non_motion_project_notes_stay_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                json.dumps({
                    "name": "plain-next",
                    "dependencies": {"next": "15", "react": "19", "tailwindcss": "4"},
                }),
                encoding="utf-8",
            )
            (root / "README.md").write_text("# Plain Next\n", encoding="utf-8")
            before = sorted(p.as_posix() for p in root.rglob("*"))
            data = dc.collect_signals(root)
            self.assertEqual(before, sorted(p.as_posix() for p in root.rglob("*")))
            self.assertEqual(data["notes"], ["no CSS token layer found"])
            self.assertFalse(any("motion-libraries.md" in n for n in data["notes"]))

    def test_each_web_motion_signal_triggers_read_only_note_across_deps_and_devdeps(self) -> None:
        cases = (
            ("components.json only", None, True, "components.json"),
            ("motion in dependencies", {"dependencies": {"motion": "12.0.0"}}, False, "motion"),
            ("framer-motion in devDependencies", {"devDependencies": {"framer-motion": "11.0.0"}}, False, "framer-motion"),
            ("gsap in dependencies", {"dependencies": {"gsap": "3.12.5"}}, False, "gsap"),
            ("radix-ui in dependencies", {"dependencies": {"@radix-ui/react-dialog": "1.1.0"}}, False, "@radix-ui/*"),
            ("base-ui in dependencies", {"dependencies": {"@base-ui/react": "1.0.0"}}, False, "@base-ui/*"),
            (
                "base-ui-components standalone in dependencies",
                {"dependencies": {"@base-ui-components/react": "1.0.0"}},
                False,
                "@base-ui-components/*",
            ),
            (
                "base-ui-components in devDependencies",
                {"devDependencies": {"@base-ui-components/react": "1.0.0"}},
                False,
                "@base-ui-components/*",
            ),
        )
        for label, pkg_fields, has_components_json, expected_token in cases:
            with self.subTest(case=label):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    if pkg_fields is not None:
                        pkg = {"name": "demo-web", **pkg_fields}
                        (root / "package.json").write_text(json.dumps(pkg), encoding="utf-8")
                    if has_components_json:
                        (root / "components.json").write_text(json.dumps({"style": "default"}), encoding="utf-8")

                    before = sorted(p.as_posix() for p in root.rglob("*"))
                    data = dc.collect_signals(root)
                    self.assertEqual(before, sorted(p.as_posix() for p in root.rglob("*")))
                    self.assertEqual(set(data.keys()), EXPECTED_SIGNAL_KEYS)
                    self.assertEqual(data["dependency_hints"], [])
                    self.assertEqual(data["frameworks"], [])

                    motion_notes = [n for n in data["notes"] if dc.MOTION_LIBRARIES_SPEC in n]
                    self.assertEqual(len(motion_notes), 1, f"Expected exactly 1 motion note, got {data['notes']}")
                    self.assertIn(expected_token, motion_notes[0])

    def test_combined_motion_ecosystem_emits_single_deterministic_note_without_route_perturbation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_plain, tempfile.TemporaryDirectory() as tmp_motion:
            plain_root = Path(tmp_plain) / "ops-console"
            motion_root = Path(tmp_motion) / "ops-console"
            plain_root.mkdir()
            motion_root.mkdir()
            base_pkg = {
                "name": "ops-console",
                "description": "Operations dashboard for telemetry and alerts",
                "dependencies": {"next": "15", "react": "19", "tailwindcss": "4"},
            }
            motion_pkg = {
                **base_pkg,
                "dependencies": {
                    **base_pkg["dependencies"],
                    "motion": "12",
                    "@radix-ui/react-dialog": "1.1",
                    "@radix-ui/react-popover": "1.1",
                    "@base-ui-components/react": "1.0",
                },
                "devDependencies": {"gsap": "3.12"},
            }
            (plain_root / "package.json").write_text(json.dumps(base_pkg), encoding="utf-8")
            (motion_root / "package.json").write_text(json.dumps(motion_pkg), encoding="utf-8")
            (motion_root / "components.json").write_text(json.dumps({"style": "new-york"}), encoding="utf-8")

            plain_signals = dc.collect_signals(plain_root)
            motion_signals = dc.collect_signals(motion_root)

            self.assertEqual(motion_signals["frameworks"], plain_signals["frameworks"])
            self.assertEqual(motion_signals["dependency_hints"], plain_signals["dependency_hints"])
            motion_notes = [n for n in motion_signals["notes"] if dc.MOTION_LIBRARIES_SPEC in n]
            self.assertEqual(len(motion_notes), 1)
            for expected in ("components.json", "motion", "gsap", "@radix-ui/*", "@base-ui-components/*"):
                self.assertIn(expected, motion_notes[0])

            for prompt in (
                "Developer operations console with filters",
                "AI 交互界面与流光等待态",
                "SaaS marketing landing page",
            ):
                with self.subTest(prompt=prompt):
                    r_plain = dc.route(self.items, self.overlay, prompt=prompt, signals=plain_signals)
                    r_motion = dc.route(self.items, self.overlay, prompt=prompt, signals=motion_signals)
                    self.assertEqual(r_motion["picks"], r_plain["picks"])
                    self.assertEqual(r_motion["genre"], r_plain["genre"])
                    self.assertEqual(r_motion["confidence"], r_plain["confidence"])


if __name__ == "__main__":
    unittest.main()
