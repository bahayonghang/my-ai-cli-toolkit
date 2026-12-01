#!/usr/bin/env python3
"""Deterministic reachability of the GPUI implementation reference; not a model or visual evaluation."""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES = SKILL_ROOT / "references"
GPUI_SPEC = REFERENCES / "implementation-gpui.md"
GPUI_WINDOWS_SPEC = REFERENCES / "gpui-windows.md"
SLOP_CHECK = SKILL_ROOT / "scripts" / "slop_check.mjs"

_spec = importlib.util.spec_from_file_location(
    "design_catalog_gpui_contract", SKILL_ROOT / "scripts" / "design_catalog.py"
)
dc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dc)

GPUI_MANIFEST = '[package]\nname = "desk"\n\n[dependencies]\ngpui = "0.2"\n'
TAURI_MANIFEST = '[package]\nname = "desk"\n\n[dependencies]\ntauri = "2"\n'

SECTIONS = (
    "Scope and project root",
    "Probe capabilities",
    "Token layer",
    "Material translation",
    "Component states and motion",
    "Fonts and icons",
    "Layout",
    "Window material",
    "Verify",
    "gpui-kit",
    "Platform status and sources",
)
PROBED = (
    "backdrop_blur",
    "radial_gradient",
    "inset",
    "add_fonts",
    "with_animation",
    "reduce_motion",
    "Opaque",
    "Transparent",
    "Blurred",
    "MicaBackdrop",
    "MicaAltBackdrop",
    "WindowControlArea",
    "FontFallbacks",
    "resolve_font",
    "get_font_for_id",
    "shadow_none",
    "ScrollHandle::bounds",
)
GPUI_KIT_PROBED = (
    "gpui-pre",
    "=0.3.15",
    "Theme::update",
    "apply_semantic_tokens",
    "Theme::sync_base",
    "SemanticThemeTokens",
    "Root",
    "LayoutDirection",
    "set_locale",
)
LINK_DEFINITION = re.compile(r"^\[([^\]]+)\]:\s*(\S+)\s*$", re.MULTILINE)
WINDOWS_SECTIONS = (
    "Window material and rendering pitfalls",
    "Native title bar, Snap Layouts, and high-DPI layout",
    "Fonts, CJK fallback, icons, and documented Windows system queries",
    "Non-intrusive native window verification protocol",
    "Upstream Windows GPUI limitations and patch boundary",
)
WINDOWS_DOCUMENTED_SYMBOLS = (
    "SPI_GETCLIENTAREAANIMATION",
    "UISettings",
    "UIColorType::Foreground",
    "AdvancedEffectsEnabled",
    "SPI_GETHIGHCONTRAST",
    "HIGHCONTRASTW",
    "RtlGetVersion",
    "DWMWA_SYSTEMBACKDROP_TYPE",
    "DWMWA_USE_IMMERSIVE_DARK_MODE",
    "HWND_BOTTOM",
    "SWP_NOACTIVATE",
    "Windows.Graphics.Capture",
    "PrintWindow",
    "UIAutomationClient",
)
PRIVATE_VENDOR_PATCH_APIS = (
    "set_content_zoom",
    "paint_composition_overlay",
    "hover_fills_in_place",
    "request_isolated_animation_frame",
    "report_a11y_text",
)


def inline_targets(text: str) -> list[str]:
    return re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text)


def spec_text() -> str:
    return GPUI_SPEC.read_text(encoding="utf-8")


def windows_spec_text() -> str:
    return GPUI_WINDOWS_SPEC.read_text(encoding="utf-8")


def section_body(text: str, heading: str, next_heading: str | None = None) -> str:
    body = text.split(heading, 1)[1]
    if next_heading is not None:
        body = body.split(next_heading, 1)[0]
    return body


def subsection_body(section: str, heading: str) -> str:
    parts = re.split(r"(?m)^### ", section)
    for part in parts[1:]:
        title, _, rest = part.partition("\n")
        if title.strip() == heading:
            return rest
    raise AssertionError(f"missing subsection ### {heading}")


def parse_markdown_table(block: str) -> list[list[str]]:
    rows = []
    for line in block.splitlines():
        if line.startswith("| ") and not line.startswith("| ---"):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows[1:] if len(rows) > 1 else []


def signals(manifest: str) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "Cargo.toml").write_text(manifest, encoding="utf-8")
        return dc.collect_signals(Path(tmp))


class GpuiReferenceTests(unittest.TestCase):
    def test_spec_is_reachable_from_skill_and_implementation(self) -> None:
        for relative in ("SKILL.md", "references/implementation.md", "references/review-prompt.md"):
            with self.subTest(relative=relative):
                path = SKILL_ROOT / relative
                text = path.read_text(encoding="utf-8")
                targets = inline_targets(text)
                targets += re.findall(r"`(references/implementation-gpui\.md)`", text)
                resolved = {(path.parent / target).resolve() for target in targets}
                self.assertIn(GPUI_SPEC.resolve(), resolved)

    def test_spec_local_links_resolve_inside_the_skill(self) -> None:
        local_targets = [target for target in inline_targets(spec_text()) if "://" not in target]
        self.assertTrue(local_targets, "the GPUI reference must link the files it replaces")
        for target in local_targets:
            with self.subTest(target=target):
                resolved = (GPUI_SPEC.parent / target).resolve()
                self.assertTrue(resolved.is_relative_to(SKILL_ROOT.resolve()))
                self.assertTrue(resolved.is_file(), target)

    def test_every_reference_style_link_is_defined_and_used(self) -> None:
        text = spec_text()
        defined = dict(LINK_DEFINITION.findall(text))
        used = set(re.findall(r"\]\[([^\]]+)\]", text))
        self.assertTrue(used)
        self.assertEqual(used, set(defined))
        for label, url in defined.items():
            with self.subTest(label=label):
                self.assertTrue(url.startswith("https://"), url)

    def test_external_facts_carry_a_dated_source(self) -> None:
        text = spec_text()
        defined = dict(LINK_DEFINITION.findall(text))
        stamps = re.findall(r"Last verified: (\d{4}-\d{2}-\d{2}) against \[[^\]]+\]\[([^\]]+)\]", text)
        self.assertTrue(stamps, "at least one `Last verified: <date> against <URL>` line")
        self.assertEqual(len(stamps), text.count("Last verified: 2"), "every stamp has a date and a source")
        for _date, label in stamps:
            self.assertIn(label, defined)

    def test_spec_has_the_eleven_sections_in_order(self) -> None:
        headings = re.findall(r"^## (\d+)\. (.+)$", spec_text(), re.MULTILINE)
        self.assertEqual([title for _number, title in headings], list(SECTIONS))
        self.assertEqual([int(number) for number, _title in headings], list(range(1, 12)))

    def test_opening_defines_three_tier_evidence_policy(self) -> None:
        opening = spec_text().split("## 1. ", 1)[0]
        for token in ("**run**", "**source**", "**未验证**", "322cd509", "v0.12.0", "Microsoft Learn", "gpui-pre"):
            with self.subTest(token=token):
                self.assertIn(token, opening)

    def test_scope_tokens_and_verify_cover_workspace_union_and_dual_palette_models(self) -> None:
        text = spec_text()
        scope = section_body(text, "## 1. Scope and project root", "## 2. ")
        for token in ("[workspace] members", "exclude", "cargo metadata", "style:airy-glass", "style:ink-paper"):
            with self.subTest(section="scope", token=token):
                self.assertIn(token, scope)

        tokens = section_body(text, "## 3. Token layer", "## 4. ")
        for token in (
            "palette --format json",
            "airy-glass",
            "semantic-ink",
            "style:ink-paper",
            "canvas",
            "surface",
            "surface-raised",
            "dark.colors",
            "DESIGN.md",
        ):
            with self.subTest(section="tokens", token=token):
                self.assertIn(token, tokens)

        verify = section_body(text, "## 9. Verify", "## 10. ")
        for token in (
            "assets/reference/<slug>/index.html",
            "style:airy-glass",
            "style:ink-paper",
            "airy-glass",
            "semantic-ink",
            "dark.contrast",
            "DESIGN.md",
        ):
            with self.subTest(section="verify", token=token):
                self.assertIn(token, verify)

    def test_probe_table_names_the_required_symbols(self) -> None:
        probe = section_body(spec_text(), "## 2. Probe capabilities", "## 3. ")
        upstream_table = subsection_body(probe, "Upstream GPUI (`322cd509`)")
        kit_table = subsection_body(probe, "gpui-kit (`v0.12.0`)")
        self.assertIn("At `322cd509`", upstream_table)
        self.assertIn("At `v0.12.0`", kit_table)
        for symbol in PROBED:
            with self.subTest(table="upstream", symbol=symbol):
                self.assertIn(symbol, upstream_table)
        for leaked in ("Theme::update", "apply_semantic_tokens", "LayoutDirection"):
            with self.subTest(table="upstream-no-leak", symbol=leaked):
                self.assertNotIn(leaked, upstream_table)
        for symbol in GPUI_KIT_PROBED:
            with self.subTest(table="gpui-kit", symbol=symbol):
                self.assertIn(symbol, kit_table)
        self.assertIn("Last verified:", kit_table)

    def test_every_material_row_cites_the_spike_or_is_marked_unverified(self) -> None:
        section = section_body(spec_text(), "## 4. Material translation", "## 5. ")
        airy = subsection_body(section, "style:airy-glass")
        table = airy.split("Last verified:", 1)[0]
        rows = [
            [cell.strip() for cell in line.strip().strip("|").split("|")]
            for line in table.splitlines()
            if line.startswith("| ") and not line.startswith("| ---") and not line.startswith("| Item")
        ]
        self.assertGreaterEqual(len(rows), 10)
        for row in rows:
            with self.subTest(item=row[0]):
                self.assertEqual(len(row), 4, row)
                cites_spike = re.match(r"[A-F]\b", row[2]) is not None
                self.assertTrue(cites_spike or "未验证" in row[3], row)
                self.assertTrue(row[3].lower().startswith(("run", "shadow")) or "未验证" in row[3], row)

    def test_rows_the_spike_did_not_measure_are_marked_unverified(self) -> None:
        section = section_body(spec_text(), "## 4. Material translation", "## 5. ")
        airy = subsection_body(section, "style:airy-glass")
        for item in ("Radius", "Focus ring", "Overlay, with blur"):
            rows = [line for line in airy.splitlines() if line.startswith(f"| {item} |")]
            with self.subTest(item=item):
                self.assertEqual(len(rows), 1)
                status = rows[0].rstrip().rstrip("|").rsplit("|", 1)[1].strip()
                self.assertTrue(status.startswith("未验证"), rows[0])

    def test_general_material_subsection_has_no_run_claims(self) -> None:
        section = section_body(spec_text(), "## 4. Material translation", "## 5. ")
        airy_pos = section.index("### style:airy-glass")
        gen_heading = "### General GPUI surfaces (opaque and semantic-ink)"
        self.assertIn(gen_heading, section)
        self.assertGreater(section.index(gen_heading), airy_pos)
        general = subsection_body(section, "General GPUI surfaces (opaque and semantic-ink)")
        for token in ("style:ink-paper", "semantic-ink", "canvas", "surface", "surface-raised"):
            with self.subTest(token=token):
                self.assertIn(token, general)
        rows = parse_markdown_table(general)
        self.assertGreaterEqual(len(rows), 4)
        for row in rows:
            status = row[-1]
            with self.subTest(item=row[0]):
                self.assertTrue("source" in status.lower() or "未验证" in status, row)
                self.assertIsNone(re.search(r"\brun\b", status, re.IGNORECASE), row)
        self.assertNotIn("**run**", general)

    def test_runtime_pitfalls_cover_all_six_cases_with_honest_provenance(self) -> None:
        text = spec_text()
        self.assertIn("### Runtime pitfalls", text)
        section7 = section_body(text, "## 7. Layout", "## 8. ")
        pitfalls = subsection_body(section7, "Runtime pitfalls")
        rows = parse_markdown_table(pitfalls)
        self.assertGreaterEqual(len(rows), 6)
        for marker in (
            ".hover()",
            "img()",
            "overflow_y_scroll",
            "ScrollHandle::bounds",
            "WindowKind::PopUp",
            "use super::*",
            "gpui::test",
            ".cached(",
        ):
            with self.subTest(marker=marker):
                self.assertIn(marker, pitfalls)
        for row in rows:
            status = row[-1]
            with self.subTest(pitfall=row[0]):
                self.assertTrue("source" in status.lower() or "未验证" in status, row)
                self.assertIsNone(re.search(r"\brun\b", status, re.IGNORECASE), row)
        popup_rows = [row for row in rows if "PopUp" in " ".join(row)]
        self.assertEqual(len(popup_rows), 1)
        self.assertIn("未验证", popup_rows[0][-1])
        self.assertIn("gpui-pre", " ".join(popup_rows[0]))
        self.assertNotIn("**run**", pitfalls)

    def test_gpui_kit_section_uses_verified_v012_symbols_without_run_claims(self) -> None:
        kit = section_body(spec_text(), "## 10. gpui-kit", "## 11. ")
        for token in (
            "v0.12.0",
            "Theme::update",
            "apply_semantic_tokens",
            "Theme::sync_base",
            "SemanticThemeTokens",
            "Root",
            "FontFallbacks",
            "tnum",
            "line_height",
            "gpui_base::LayoutDirection",
            "set_locale",
            "gpui-kit#3598",
            "source",
            "未验证",
        ):
            with self.subTest(token=token):
                self.assertIn(token, kit)
        self.assertNotIn("**run**", kit)
        self.assertIsNone(re.search(r"\|\s*run\s*\|", kit, re.IGNORECASE))
        self.assertIn("Last verified:", kit)

    def test_clean_room_and_platform_status_invariants(self) -> None:
        text = spec_text()
        self.assertNotIn("ref/repo/Argus", text)
        self.assertIn("No text in this file comes from the `longbridge/gpui-kit` skills.", text)
        defined = dict(LINK_DEFINITION.findall(text))
        kit_links = [url for url in defined.values() if "longbridge/gpui-kit/blob/v0.12.0/" in url]
        self.assertGreaterEqual(len(kit_links), 6)
        for url in defined.values():
            with self.subTest(url=url):
                self.assertNotIn("/skills/", url)
        platform = section_body(text, "## 11. Platform status and sources")
        for os_name in ("macOS", "Linux"):
            rows = [line for line in platform.splitlines() if line.startswith(f"| {os_name} |")]
            self.assertEqual(len(rows), 1)
            self.assertIn("未验证", rows[0])

    def test_signals_note_names_an_existing_file(self) -> None:
        notes = signals(GPUI_MANIFEST)["notes"]
        hints = [note for note in notes if dc.GPUI_SPEC in note]
        self.assertEqual(len(hints), 1, notes)
        self.assertEqual((SKILL_ROOT / dc.GPUI_SPEC).resolve(), GPUI_SPEC.resolve())
        self.assertTrue((SKILL_ROOT / dc.GPUI_SPEC).is_file())

    def test_a_project_without_gpui_gets_no_gpui_note(self) -> None:
        data = signals(TAURI_MANIFEST)
        self.assertEqual(data["frameworks"], [])
        self.assertFalse([note for note in data["notes"] if "implementation-gpui" in note], data["notes"])

    def test_windows_spec_exists_and_is_reachable_from_skill_gpui_and_review_only(self) -> None:
        self.assertTrue(GPUI_WINDOWS_SPEC.is_file(), "references/gpui-windows.md must exist")
        for relative in (
            "SKILL.md",
            "references/implementation-gpui.md",
            "references/review-prompt.md",
        ):
            with self.subTest(relative=relative):
                path = SKILL_ROOT / relative
                text = path.read_text(encoding="utf-8")
                targets = inline_targets(text)
                targets += re.findall(r"`(references/gpui-windows\.md)`", text)
                resolved = {(path.parent / target).resolve() for target in targets}
                self.assertIn(GPUI_WINDOWS_SPEC.resolve(), resolved)

        web_impl = (REFERENCES / "implementation.md").read_text(encoding="utf-8")
        self.assertNotIn("gpui-windows.md", web_impl)

    def test_windows_spec_local_links_resolve_inside_the_skill(self) -> None:
        local_targets = [target for target in inline_targets(windows_spec_text()) if "://" not in target]
        self.assertTrue(local_targets, "gpui-windows.md must link back to the main GPUI reference")
        for target in local_targets:
            with self.subTest(target=target):
                resolved = (GPUI_WINDOWS_SPEC.parent / target).resolve()
                self.assertTrue(resolved.is_relative_to(SKILL_ROOT.resolve()))
                self.assertTrue(resolved.is_file(), target)

    def test_windows_spec_has_the_five_sections_in_order(self) -> None:
        headings = re.findall(r"^## (\d+)\. (.+)$", windows_spec_text(), re.MULTILINE)
        self.assertEqual([title for _number, title in headings], list(WINDOWS_SECTIONS))
        self.assertEqual([int(number) for number, _title in headings], list(range(1, 6)))

    def test_windows_spec_external_links_and_dated_sources_are_valid(self) -> None:
        text = windows_spec_text()
        defined = dict(LINK_DEFINITION.findall(text))
        used = set(re.findall(r"\]\[([^\]]+)\]", text))
        self.assertTrue(used)
        self.assertEqual(used, set(defined))
        for label, url in defined.items():
            with self.subTest(label=label):
                self.assertTrue(url.startswith("https://"), url)
                self.assertNotIn("/skills/", url)
        self.assertTrue(
            any(url.startswith("https://learn.microsoft.com/") for url in defined.values()),
            "gpui-windows.md must cite Microsoft Learn official docs",
        )
        stamps = re.findall(r"Last verified: (\d{4}-\d{2}-\d{2}) against \[[^\]]+\]\[([^\]]+)\]", text)
        self.assertTrue(stamps, "at least one `Last verified: <date> against [label]` stamp")
        self.assertEqual(len(stamps), text.count("Last verified: 2"), "every stamp has a date and a defined source")
        for _date, label in stamps:
            self.assertIn(label, defined)

    def test_windows_spec_covers_documented_queries_and_never_cites_learn_for_registry_keys(self) -> None:
        text = windows_spec_text()
        for symbol in WINDOWS_DOCUMENTED_SYMBOLS:
            with self.subTest(symbol=symbol):
                self.assertIn(symbol, text)

        sec3 = section_body(text, "## 3. Fonts, CJK fallback, icons, and documented Windows system queries", "## 4. ")
        for key in ("AppsUseLightTheme", "EnableTransparency"):
            for line in sec3.splitlines():
                if key in line:
                    self.assertIn("未验证", line, f"registry fallback {key} must be marked 未验证: {line}")
                    self.assertNotIn("][ms-", line, f"registry fallback {key} must not cite Microsoft Learn: {line}")

        sec5 = section_body(text, "## 5. Upstream Windows GPUI limitations and patch boundary")
        rows = parse_markdown_table(sec5)
        self.assertGreaterEqual(len(rows), 7, "section 5 must cover all 7 upstream Windows limitations")
        for marker in (
            "VSync",
            "WM_SIZE",
            "gasp",
            "WM_IME_ENDCOMPOSITION",
            "AccessKit",
            "ValidateRect",
            "Mica",
        ):
            with self.subTest(limitation=marker):
                self.assertIn(marker, sec5)

    def test_clean_room_and_no_private_patch_apis_in_gpui_references(self) -> None:
        main_text = spec_text()
        win_text = windows_spec_text()
        for doc_name, text in (("implementation-gpui.md", main_text), ("gpui-windows.md", win_text)):
            self.assertNotIn("ref/repo/Argus", text, doc_name)
            for api in PRIVATE_VENDOR_PATCH_APIS:
                with self.subTest(doc=doc_name, api=api):
                    self.assertNotIn(api, text)

        self.assertIn("AGPL-3.0", win_text)
        self.assertIn("longbridge/gpui-kit", win_text)
        self.assertIn("NOASSERTION", win_text)
        self.assertIn("gpui-pre", win_text)
        self.assertIn("未验证", win_text)
        self.assertNotIn("**run**", win_text)
        self.assertIsNone(re.search(r"\|\s*run\s*\|", win_text, re.IGNORECASE))

    def test_slop_check_exits_2_on_rust_only_directory(self) -> None:
        node = shutil.which("node")
        self.assertIsNotNone(node, "node must be available to run slop_check.mjs")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Cargo.toml").write_text(GPUI_MANIFEST, encoding="utf-8")
            (root / "src").mkdir()
            (root / "src" / "main.rs").write_text("fn main() {}\n", encoding="utf-8")
            proc = subprocess.run(
                [node, str(SLOP_CHECK), str(root)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 2, proc.stderr)
            self.assertEqual(proc.stdout, "")
            self.assertIn("no scannable files", proc.stderr)


class DesignAtlasRelease0100ContractTests(unittest.TestCase):
    def test_skill_md_upgraded_to_0100_preserving_length_and_090_keywords(self) -> None:
        skill_md = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertRegex(skill_md, r"(?m)^version:\s*0\.10\.0$")
        m = re.search(r'^description:\s*"([^"]+)"', skill_md, re.MULTILINE)
        self.assertIsNotNone(m, "SKILL.md frontmatter description missing")
        assert m is not None
        desc = m.group(1)
        self.assertLessEqual(len(desc), 1024, f"SKILL.md description is {len(desc)} chars (> 1024)")
        for token in ("204", "69 styles", "纸墨", "Flexoki", "GPUI"):
            with self.subTest(token=token):
                self.assertIn(token, desc)

        refs_match = re.search(r"^## References\n(?P<body>.*?)(?=^## |\Z)", skill_md, re.M | re.S)
        self.assertIsNotNone(refs_match, "SKILL.md is missing a References section")
        assert refs_match is not None
        refs_body = refs_match.group("body")
        self.assertIn("`references/implementation-gpui.md`", refs_body)
        self.assertIn("`references/gpui-windows.md`", refs_body)

    def test_agents_interface_yaml_keeps_three_keys_and_0100_gpui_routing(self) -> None:
        raw = (SKILL_ROOT / "agents" / "interface.yaml").read_text(encoding="utf-8")
        keys: list[str] = []
        for line in raw.splitlines():
            if line.startswith("  ") and not line.startswith("    ") and ":" in line:
                keys.append(line.strip().split(":", 1)[0])
        self.assertEqual(keys, ["display_name", "short_description", "default_prompt"])
        self.assertNotIn("203", raw)
        for token in (
            "204",
            "style:ink-paper",
            "Flexoki",
            "references/implementation-gpui.md",
            "references/gpui-windows.md",
            "semantic-ink",
            "gpui-kit",
        ):
            with self.subTest(token=token):
                self.assertIn(token, raw)

    def test_readme_covers_0100_gpui_capabilities_and_honest_limits(self) -> None:
        readme = (SKILL_ROOT / "README.md").read_text(encoding="utf-8")
        for token in (
            "references/implementation-gpui.md",
            "references/gpui-windows.md",
            "style:ink-paper",
            "semantic-ink",
            "gpui-kit",
            "v0.12.0",
            "workspace",
            "[patch.*]",
            "cargo metadata",
            "devsweep#5",
            "macOS",
            "Linux",
            "未验证",
            "slop_check.mjs",
            "退出码 2",
            "no scannable files",
        ):
            with self.subTest(token=token):
                self.assertIn(token, readme)
        self.assertNotIn("ref/repo/Argus", readme)
        for api in PRIVATE_VENDOR_PATCH_APIS:
            with self.subTest(private_api=api):
                self.assertNotIn(api, readme)

    def test_evals_json_preserves_1_to_57_and_adds_four_gpui_0100_cases(self) -> None:
        manifest = json.loads((SKILL_ROOT / "evals" / "evals.json").read_text(encoding="utf-8"))
        evals = manifest["evals"]
        by_id = {case["id"]: case for case in evals}
        self.assertEqual(len(by_id), len(evals), "Duplicate eval IDs")

        for existing_id in range(1, 58):
            self.assertIn(existing_id, by_id)
        # Spot-check preserved GPUI (35-36), Tauri negative (37), and ink-paper (55-57) IDs.
        self.assertIn("Tauri", by_id[37]["prompt"])
        self.assertIn("implementation-gpui.md", json.dumps(by_id[37], ensure_ascii=False))
        self.assertIn("style:ink-paper", json.dumps(by_id[55], ensure_ascii=False))

        for new_id in (58, 59, 60, 61):
            with self.subTest(eval_id=new_id):
                self.assertIn(new_id, by_id)
                case = by_id[new_id]
                self.assertTrue(case["prompt"].strip())
                self.assertTrue(case["expected_output"].strip())
                self.assertIsInstance(case["files"], list)
                self.assertGreaterEqual(len(case["assertions"]), 4)

        case_58 = json.dumps(by_id[58], ensure_ascii=False)
        for token in ("style:ink-paper", "semantic-ink", "palette --format json", "airy-glass", "slop_check.mjs"):
            with self.subTest(eval_id=58, token=token):
                self.assertIn(token, case_58)

        case_59 = json.dumps(by_id[59], ensure_ascii=False)
        for token in ("gpui-kit", "cargo metadata", "FontFallbacks", "tnum", "line_height", "longbridge/gpui-kit"):
            with self.subTest(eval_id=59, token=token):
                self.assertIn(token, case_59)

        case_60 = json.dumps(by_id[60], ensure_ascii=False)
        for token in (
            "references/gpui-windows.md",
            "RtlGetVersion",
            "22621",
            "Opaque",
            "DWMWA_USE_IMMERSIVE_DARK_MODE",
            "FontFallbacks",
            "HWND_BOTTOM",
            "SWP_NOACTIVATE",
            "UIAutomationClient",
            "未验证",
        ):
            with self.subTest(eval_id=60, token=token):
                self.assertIn(token, case_60)

        case_61 = json.dumps(by_id[61], ensure_ascii=False)
        for token in ("signals", "--root", "[patch", "cargo metadata", "vendor"):
            with self.subTest(eval_id=61, token=token):
                self.assertIn(token, case_61)


if __name__ == "__main__":
    unittest.main()
