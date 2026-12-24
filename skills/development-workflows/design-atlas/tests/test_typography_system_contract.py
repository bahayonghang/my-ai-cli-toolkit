#!/usr/bin/env python3
"""Contract and signal tests for references/typography-system.md, ADR-0012, glossary terms, and isolated Web font signals."""

from __future__ import annotations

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
    SKILL_ROOT,
    assert_adr_0012_and_glossary,
    assert_catalog_0190_byte_invariance,
    assert_clean_room_and_anti_doxxing,
    assert_files_utf8_lf_no_trailing_whitespace,
    inline_targets,
    section_body,
)

SCRIPTS_DIR = SKILL_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import design_catalog as dc  # noqa: E402

REFERENCES = SKILL_ROOT / "references"
CATALOG = SKILL_ROOT / "assets" / "catalog"
CLI = SCRIPTS_DIR / "design_catalog.py"
TYPOGRAPHY_DOC = REFERENCES / "typography-system.md"

POINTER_REFERENCES = (
    "references/design-system-core.md",
    "references/implementation.md",
    "references/craft-polish.md",
    "references/restyle.md",
    "references/design-modules.md",
)

ALL_TOUCHED_DOCS = (
    "references/typography-system.md",
    *POINTER_REFERENCES,
)

ALL_TOUCHED_FILES = (
    *ALL_TOUCHED_DOCS,
    "scripts/design_catalog.py",
    "tests/_contract_helpers.py",
    "tests/test_typography_system_contract.py",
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

UNANCHORED_HYPE_PATTERNS = (
    re.compile(r"高级感"),
    re.compile(r"赏心悦目"),
    re.compile(r"\bsleek\b", re.IGNORECASE),
    re.compile(r"\bstunning\b", re.IGNORECASE),
)


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def strip_markdown_code(text: str) -> str:
    """Remove fenced code blocks and inline code spans to inspect bare prose."""
    no_fences = re.sub(r"(?ms)^(`{3,})[^\n]*\n.*?\n\1[ \t]*$", "", text)
    return re.sub(r"`[^`\n]+`", "", no_fences)


class TypographySystemContractTests(unittest.TestCase):
    def test_glossary_and_adr_0012_lock_domain_baseline(self) -> None:
        assert_adr_0012_and_glossary(self)

    def test_typography_doc_exists_and_is_reachable_from_all_five_references(self) -> None:
        self.assertTrue(TYPOGRAPHY_DOC.is_file(), "references/typography-system.md must exist")
        for relative in POINTER_REFERENCES:
            with self.subTest(relative=relative):
                path = SKILL_ROOT / relative
                text = path.read_text(encoding="utf-8")
                targets = inline_targets(text)
                resolved = {(path.parent / target).resolve() for target in targets if "://" not in target}
                self.assertIn(
                    TYPOGRAPHY_DOC.resolve(),
                    resolved,
                    f"{relative} must link [typography-system.md](typography-system.md)",
                )

    def test_local_links_in_typography_doc_and_pointer_references_resolve_inside_skill(self) -> None:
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

    def test_typography_doc_covers_nine_core_contracts_paired_do_dont_and_code_wrapped_html_tags(self) -> None:
        text = TYPOGRAPHY_DOC.read_text(encoding="utf-8")

        for token in (
            # Domain terms
            "Modular Type Scale",
            "Measured-vs-Preferred Typography",
            "Fluid Convergence Guard",
            "Orphan-Unit Binding",
            # Measured vs Preferred & Audit != Redesign
            "Audit ≠ Redesign",
            "100–300",
            "18px",
            "tabular-nums",
            # Density-tiered modular type scale & fluid convergence guard
            "1.067",
            "1.125",
            "1.200",
            "1.250",
            "1.333",
            "1.414",
            "<= 4",
            "H1–H3",
            "H4–H6",
            "DA3",
            "clamp(",
            "rem",
            # Measure x Leading x Size & modern CSS hygiene
            "45ch",
            "55–66ch",
            "75ch",
            "1.4",
            "1.5",
            "1.6–1.7",
            ">= 3",
            "WCAG 1.4.12",
            "1.1–1.25",
            "55a",
            "1.2",
            "font-weight",
            "font-variant-numeric",
            "font-optical-sizing",
            "font-variation-settings",
            "font-feature-settings",
            "font-synthesis-weight",
            "font-synthesis-style",
            "text-box",
            "from-font",
            "16px",
            "iOS",
            "user-select: none",
            # Slot overflow three-step fix & truncation isolation
            "Reduce columns before you scale components down",
            "Keep",
            "min-inline-size: 0",
            "DA2",
            # CJK mixed-script & orphan-unit binding
            "蓝牙耳机 Pro X2 限时 299 元",
            "390px",
            "320px",
            "28–40",
            "1.6–1.8",
            "`<bdi>`",
            "`<br>`",
            "word-break: keep-all",
            "text-wrap: balance",
            # Typeface selection, <= 200 KB performance budget & commercial licensing
            "Type for a moment",
            "Type to live with",
            "Il1",
            "<= 200 KB",
            "1 KB = 1024 B",
            "> 200 KB",
            "WOFF2",
            "preload",
            "font-display: swap",
            "unicode-range",
            "200%",
            # Cross-rule zero-conflict bridges (Gates 19 / 54 / 67, DA11 + Windows GPUI)
            "`19`",
            "`54`",
            "`67`",
            "uppercase",
            "small-caps",
            "> 0.03em",
            "<= 15px",
            "DECLARED['67']",
            "textTransform",
            "letterSpacing",
            "DA11",
            "DirectWrite",
            "NORMAL (400)",
            "SEMIBOLD (600)",
            "FontWeight::MEDIUM (500)",
            # Signal-driven 10-dimension audit router & 4 anti-false-positive laws
            "10",
            "unverified",
            # Scope firewall, Never Copy, clean-room attribution, 6 MIT precedents, missing evidence
            "Never Copy",
            "ADR-0012",
            "make-font",
            "kinetic-typography",
            "206",
            "207",
            "style:riso",
            "<skill-dir>/scripts/design_catalog.py",
            "py -3",
            "@ianneo_ai",
            "2136024654666207449",
            "@rch0618",
            "rating evidence unavailable",
            "jakubkrehel/skills@better-typography",
            "2c72762",
            "wondelai/skills@web-typography",
            "c85fda4",
            "mblode/agent-skills@typography-audit",
            "62166b6",
            "dembrandt/dembrandt-skills@modular-scale-typography",
            "28a409a",
            "arla6ka/design.how@make-font",
            "arla6ka/design.how@kinetic-typography",
            "1ce5304",
            "iart-ai/kinetic-typography-skills",
            "missing evidence",
            "未验证",
            # Local cross-links
            "[design-system-core.md](design-system-core.md)",
            "[anti-slop.md](anti-slop.md)",
            "[brand-boundary.md](brand-boundary.md)",
            "[restyle.md](restyle.md)",
            "[gpui-windows.md](gpui-windows.md)",
        ):
            with self.subTest(token=token):
                self.assertIn(token, text)

        # Gate 67 must illustrate all three cases: uppercase-only fail, tracking-only fail, and compliant declaration.
        self.assertRegex(text, r"(?is)uppercase-only.*fail|only\s+uppercase")
        self.assertRegex(text, r"(?is)tracking-only.*fail|only\s+tracking")
        self.assertRegex(text, r"(?is)compliant\s+declared|declared.*rule")

        # Paired Do / Don't across every core section.
        do_count = len(re.findall(r"\*\*Do:\*\*", text))
        dont_count = len(re.findall(r"\*\*Don't:\*\*", text))
        self.assertGreaterEqual(do_count, 9, f"Expected >= 9 **Do:** anchors, got {do_count}")
        self.assertEqual(do_count, dont_count, "Every **Do:** must pair with a **Don't:**")

        # HTML tag examples in typography-system.md prose must stay inside inline code or fenced blocks.
        bare_prose = strip_markdown_code(text)
        for tag in ("<bdi>", "</bdi>", "<br>", "<input>", "<select>", "<textarea>", "<span"):
            with self.subTest(bare_html_tag=tag):
                self.assertNotIn(tag, bare_prose, f"Bare HTML tag {tag} found outside code spans/fences")

        for bad_re in UNANCHORED_HYPE_PATTERNS:
            with self.subTest(hype=bad_re.pattern):
                self.assertIsNone(bad_re.search(text))

    def test_restyle_diagnostic_order_and_craft_gate_isolation(self) -> None:
        restyle_doc = (REFERENCES / "restyle.md").read_text(encoding="utf-8")
        sec3 = section_body(restyle_doc, "## 3. Diagnose first")
        self.assertIn("[typography-system.md](typography-system.md)", sec3)

        sec6 = section_body(restyle_doc, "## 6. Fix order")
        positions = [
            sec6.index("[spacing-gestalt.md](spacing-gestalt.md)"),
            sec6.index("[information-hierarchy.md](information-hierarchy.md)"),
            sec6.index("[sidebar-architecture.md](sidebar-architecture.md)"),
            sec6.index("[typography-system.md](typography-system.md)"),
            sec6.index("[craft-polish.md](craft-polish.md)"),
        ]
        self.assertEqual(
            positions,
            sorted(positions),
            "Restyle Fix order must run spacing -> information-hierarchy -> sidebar -> typography -> craft-polish",
        )

        craft_doc = (REFERENCES / "craft-polish.md").read_text(encoding="utf-8")
        self.assertIn("[typography-system.md](typography-system.md)", craft_doc)
        self.assertNotRegex(craft_doc, r"\bDA14\b", "craft-polish.md must not invent/duplicate DA14")

        impl_doc = (REFERENCES / "implementation.md").read_text(encoding="utf-8")
        self.assertNotIn("gpui-windows.md", impl_doc)
        self.assertIn("[typography-system.md](typography-system.md)", impl_doc)

    def test_typography_doc_external_evidence_anchors_and_reference_links(self) -> None:
        text = TYPOGRAPHY_DOC.read_text(encoding="utf-8")
        self.assertIn("Last verified: 2026-12-24", text)
        defs = dict(re.findall(r"(?m)^\[([a-z0-9-]+)\]:\s+(\S+)\s*$", text))
        self.assertGreaterEqual(len(defs), 6, "Expected >= 6 primary precedent reference links")
        used = set(re.findall(r"\]\[([a-z0-9-]+)\]", text))
        self.assertEqual(used - set(defs), set(), "Undefined reference-style link in typography-system.md")
        self.assertEqual(set(defs) - used, set(), "Unused reference-style link in typography-system.md")
        for label, url in defs.items():
            with self.subTest(ref_link=label):
                self.assertTrue(url.startswith("https://"), f"{label} must use https://")

    def test_catalog_206_visible_207_total_byte_invariance_against_0190_baseline(self) -> None:
        assert_catalog_0190_byte_invariance(self, CATALOG)

    def test_touched_files_utf8_lf_placeholder_hygiene_and_clean_room(self) -> None:
        assert_files_utf8_lf_no_trailing_whitespace(
            self,
            ALL_TOUCHED_FILES,
            check_bare_catalog_path_in_md=True,
        )
        assert_clean_room_and_anti_doxxing(self)


class WebTypographySignalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = dc.load_index()
        cls.items = dc.enrich(cls.index)
        cls.overlay = dc.load_overlay()

    def test_typography_system_spec_constant_points_to_existing_reference(self) -> None:
        self.assertEqual(dc.TYPOGRAPHY_SYSTEM_SPEC, "references/typography-system.md")
        self.assertTrue((SKILL_ROOT / dc.TYPOGRAPHY_SYSTEM_SPEC).is_file())

    def test_signals_top_level_keys_invariant_with_and_without_prompt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                json.dumps({"name": "typo-app", "dependencies": {"@fontsource/inter": "5.0.0"}}),
                encoding="utf-8",
            )
            direct = dc.collect_signals(root)
            self.assertEqual(set(direct.keys()), EXPECTED_SIGNAL_KEYS)
            self.assertEqual(len(direct), 9)

            proc_no_prompt = run_cli("signals", "--root", str(root))
            self.assertEqual(proc_no_prompt.returncode, 0, proc_no_prompt.stderr)
            cli_no_prompt = json.loads(proc_no_prompt.stdout)
            self.assertEqual(set(cli_no_prompt.keys()), EXPECTED_SIGNAL_KEYS)
            self.assertEqual(len(cli_no_prompt), 9)

            proc_with_prompt = run_cli("signals", "--root", str(root), "--prompt", "中文排版阅读页")
            self.assertEqual(proc_with_prompt.returncode, 0, proc_with_prompt.stderr)
            cli_with_prompt = json.loads(proc_with_prompt.stdout)
            self.assertEqual(set(cli_with_prompt.keys()), EXPECTED_SIGNAL_KEYS | {"prompt"})
            self.assertEqual(len(cli_with_prompt), 10)
            self.assertEqual(cli_with_prompt["prompt"]["text"], "中文排版阅读页")

    def test_no_font_signal_project_notes_stay_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                json.dumps({
                    "name": "plain-web",
                    "dependencies": {"next": "15", "react": "19", "tailwindcss": "4"},
                }),
                encoding="utf-8",
            )
            (root / "README.md").write_text("# Plain Web\n", encoding="utf-8")
            (root / "index.html").write_text("<!doctype html><html><body><h1>Hello</h1></body></html>\n", encoding="utf-8")
            before = sorted(p.as_posix() for p in root.rglob("*"))
            data = dc.collect_signals(root)
            self.assertEqual(before, sorted(p.as_posix() for p in root.rglob("*")))
            self.assertEqual(data["notes"], ["no CSS token layer found"])
            self.assertFalse(any(dc.TYPOGRAPHY_SYSTEM_SPEC in n for n in data["notes"]))

    def test_package_dependency_font_signals_across_deps_and_devdeps(self) -> None:
        cases = (
            ("fontsource in dependencies", {"dependencies": {"@fontsource/inter": "5.0.0"}}, "@fontsource/*"),
            ("fontsource-variable in devDependencies", {"devDependencies": {"@fontsource-variable/plus-jakarta-sans": "5.0.0"}}, "@fontsource-variable/*"),
            ("tailwindcss typography in devDependencies", {"devDependencies": {"@tailwindcss/typography": "0.5.15"}}, "@tailwindcss/typography"),
        )
        for label, pkg_fields, expected_marker in cases:
            with self.subTest(case=label):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    (root / "package.json").write_text(json.dumps({"name": "demo", **pkg_fields}), encoding="utf-8")
                    before = sorted(p.as_posix() for p in root.rglob("*"))
                    data = dc.collect_signals(root)
                    self.assertEqual(before, sorted(p.as_posix() for p in root.rglob("*")))
                    self.assertEqual(set(data.keys()), EXPECTED_SIGNAL_KEYS)
                    self.assertEqual(data["dependency_hints"], [])
                    self.assertEqual(data["frameworks"], [])
                    typo_notes = [n for n in data["notes"] if dc.TYPOGRAPHY_SYSTEM_SPEC in n]
                    self.assertEqual(len(typo_notes), 1, data["notes"])
                    self.assertIn(expected_marker, typo_notes[0])

    def test_css_at_font_face_only_project_triggers_read_only_note(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "styles.css").write_text(
                '@font-face { font-family: "CustomSans"; src: url("/fonts/custom.woff2") format("woff2"); font-display: swap; }\n',
                encoding="utf-8",
            )
            before = sorted(p.as_posix() for p in root.rglob("*"))
            data = dc.collect_signals(root)
            self.assertEqual(before, sorted(p.as_posix() for p in root.rglob("*")))
            typo_notes = [n for n in data["notes"] if dc.TYPOGRAPHY_SYSTEM_SPEC in n]
            self.assertEqual(len(typo_notes), 1, data["notes"])
            self.assertIn("@font-face", typo_notes[0])

    def test_template_only_external_font_links_and_next_font_imports_trigger_note(self) -> None:
        cases = (
            ("html Google Fonts", "index.html", '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter&display=swap">', "Google Fonts"),
            ("htm Typekit", "public/page.htm", '<link rel="stylesheet" href="https://use.typekit.net/abc1234.css">', "Adobe Fonts / Typekit"),
            ("vue Bunny Fonts", "src/App.vue", '<template><link href="https://fonts.bunny.net/css?family=inter:400,600"></template>', "Bunny Fonts"),
            ("astro Fontshare", "src/Layout.astro", '<head><link href="https://api.fontshare.com/v2/css?f[]=satoshi@400,700&display=swap"></head>', "Fontshare"),
            ("tsx next/font", "app/layout.tsx", 'import { Inter } from "next/font/google";\nexport default function L() { return <html />; }\n', "next/font"),
            ("svelte Google Fonts", "src/App.svelte", '<svelte:head><link href="https://fonts.gstatic.com/s/inter/v18.woff2"></svelte:head>', "Google Fonts"),
        )
        for label, relpath, content, expected_marker in cases:
            with self.subTest(case=label):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    target = root / relpath
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(content, encoding="utf-8")
                    data = dc.collect_signals(root)
                    typo_notes = [n for n in data["notes"] if dc.TYPOGRAPHY_SYSTEM_SPEC in n]
                    self.assertEqual(len(typo_notes), 1, data["notes"])
                    self.assertIn(expected_marker, typo_notes[0])

    def test_commented_pseudo_signals_and_skip_dirs_do_not_trigger(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tokens.css").write_text(
                "/* @font-face { font-family: Fake; src: url(x.woff2); } */\n:root { --bg: #faf9f5; --primary: #2563eb; }\n",
                encoding="utf-8",
            )
            (root / "extra.scss").write_text(
                "// @font-face { font-family: CommentedScss; }\n",
                encoding="utf-8",
            )
            (root / "postcss.pcss").write_text(
                '// @font-face { font-family: CommentedPcss; }\n.badge::before { content: "@font-face demo"; }\n',
                encoding="utf-8",
            )
            (root / "index.html").write_text(
                '<!-- <link href="https://fonts.googleapis.com/css2?family=Inter"> -->\n<p>It\'s clean.</p>\n',
                encoding="utf-8",
            )
            (root / "layout.tsx").write_text(
                '// import { Inter } from "next/font/google"\n{/* <link href="https://use.typekit.net/abc.css" /> */}\nexport const X = () => <div/>// https://fonts.googleapis.com/css2?family=Inter\n',
                encoding="utf-8",
            )
            ignored = root / "node_modules" / "demo" / "index.html"
            ignored.parent.mkdir(parents=True, exist_ok=True)
            ignored.write_text('<link href="https://fonts.googleapis.com/css2?family=Inter">', encoding="utf-8")

            data = dc.collect_signals(root)
            self.assertFalse(
                any(dc.TYPOGRAPHY_SYSTEM_SPEC in n for n in data["notes"]),
                f"Commented/ignored pseudo-signals should not trigger typography note: {data['notes']}",
            )

    def test_css_at_import_font_modules_and_string_literal_block_markers(self) -> None:
        # 1. CSS @import external font host detected without @font-face
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "styles.css").write_text(
                '@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;600&display=swap");\n',
                encoding="utf-8",
            )
            data = dc.collect_signals(root)
            typo_notes = [n for n in data["notes"] if dc.TYPOGRAPHY_SYSTEM_SPEC in n]
            self.assertEqual(len(typo_notes), 1, data["notes"])
            self.assertIn("Google Fonts", typo_notes[0])

        # 2. Dedicated app/fonts.ts next/font module detected without crowding template budget
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "app").mkdir()
            (root / "app" / "fonts.ts").write_text(
                'import { Inter } from "next/font/google";\nexport const inter = Inter({ subsets: ["latin"] });\n',
                encoding="utf-8",
            )
            data = dc.collect_signals(root)
            typo_notes = [n for n in data["notes"] if dc.TYPOGRAPHY_SYSTEM_SPEC in n]
            self.assertEqual(len(typo_notes), 1, data["notes"])
            self.assertIn("next/font", typo_notes[0])

        # 3. String literals containing '/*' and '*/' must NOT swallow real next/font or Google Fonts
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "layout.tsx").write_text(
                'const openMarker = "/*";\n'
                'import { Inter } from "next/font/google";\n'
                'const fontHref = "https://fonts.googleapis.com/css2?family=Inter";\n'
                'const closeMarker = "*/";\n'
                'export default function L() { return <link href={fontHref} />; }\n',
                encoding="utf-8",
            )
            data = dc.collect_signals(root)
            typo_notes = [n for n in data["notes"] if dc.TYPOGRAPHY_SYSTEM_SPEC in n]
            self.assertEqual(len(typo_notes), 1, data["notes"])
            self.assertIn("next/font", typo_notes[0])
            self.assertIn("Google Fonts", typo_notes[0])

    def test_isolated_template_scan_does_not_perturb_shared_css_budget_palette_or_routing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_plain, tempfile.TemporaryDirectory() as tmp_heavy:
            plain = Path(tmp_plain) / "editorial-site"
            heavy = Path(tmp_heavy) / "editorial-site"
            plain.mkdir()
            heavy.mkdir()

            base_pkg = {
                "name": "editorial-site",
                "description": "Long-form technical journal and documentation",
                "dependencies": {"next": "15", "react": "19", "tailwindcss": "4"},
            }
            heavy_pkg = {
                **base_pkg,
                "dependencies": {
                    **base_pkg["dependencies"],
                    "@fontsource/newsreader": "5.0.0",
                    "@tailwindcss/typography": "0.5.15",
                },
            }
            css_tokens = ":root { --color-canvas: #faf9f5; --color-primary: #2563eb; --font-body: Inter, sans-serif; }\n"

            for target, pkg in ((plain, base_pkg), (heavy, heavy_pkg)):
                (target / "package.json").write_text(json.dumps(pkg), encoding="utf-8")
                (target / "src").mkdir()
                (target / "src" / "tokens.css").write_text(css_tokens, encoding="utf-8")

            # Add 30 HTML templates (> isolated template file budget) + @font-face in heavy project.
            (heavy / "src" / "fonts.css").write_text(
                '@font-face { font-family: "Newsreader"; src: url("/newsreader.woff2") format("woff2"); }\n',
                encoding="utf-8",
            )
            pages = heavy / "pages"
            pages.mkdir()
            for idx in range(30):
                (pages / f"p{idx:02d}.html").write_text(
                    '<link href="https://fonts.googleapis.com/css2?family=Newsreader">',
                    encoding="utf-8",
                )

            plain_scan = dc.scan_css_tokens(plain)
            heavy_scan = dc.scan_css_tokens(heavy)
            self.assertEqual(heavy_scan["props"], plain_scan["props"])
            self.assertEqual(heavy_scan["dark_props"], plain_scan["dark_props"])
            self.assertEqual(plain_scan["files"], ["src/tokens.css"])
            self.assertEqual(heavy_scan["files"], ["src/fonts.css", "src/tokens.css"])

            plain_signals = dc.collect_signals(plain)
            heavy_signals = dc.collect_signals(heavy)
            self.assertEqual(heavy_signals["palette"], plain_signals["palette"])
            self.assertEqual(heavy_signals["fonts"], plain_signals["fonts"])
            self.assertEqual(heavy_signals["frameworks"], plain_signals["frameworks"])
            self.assertEqual(heavy_signals["dependency_hints"], plain_signals["dependency_hints"])

            typo_notes = [n for n in heavy_signals["notes"] if dc.TYPOGRAPHY_SYSTEM_SPEC in n]
            self.assertEqual(len(typo_notes), 1, heavy_signals["notes"])
            for marker in ("@tailwindcss/typography", "@fontsource/*", "@font-face", "Google Fonts"):
                self.assertIn(marker, typo_notes[0])

            for prompt in (
                "Long-form editorial journal with Chinese and English copy",
                "Developer operations dashboard with tables",
                "SaaS marketing landing page",
            ):
                with self.subTest(prompt=prompt):
                    r_plain = dc.route(self.items, self.overlay, prompt=prompt, signals=plain_signals)
                    r_heavy = dc.route(self.items, self.overlay, prompt=prompt, signals=heavy_signals)
                    self.assertEqual(r_heavy["picks"], r_plain["picks"])
                    self.assertEqual(r_heavy["genre"], r_plain["genre"])
                    self.assertEqual(r_heavy["confidence"], r_plain["confidence"])


if __name__ == "__main__":
    unittest.main()
