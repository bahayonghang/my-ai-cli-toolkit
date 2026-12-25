#!/usr/bin/env python3
"""Deterministic tests for Tauri/WebView and macOS Swift/AppKit signals & reference contracts."""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCES = SKILL_ROOT / "references"
TAURI_SPEC = REFERENCES / "implementation-tauri.md"
MACOS_SPEC = REFERENCES / "implementation-macos.md"
SCRIPT = SKILL_ROOT / "scripts" / "design_catalog.py"

_spec = importlib.util.spec_from_file_location(
    "design_catalog_desktop_stacks", SCRIPT
)
dc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dc)

SIGNALS_KEYS = [
    "root",
    "project",
    "dependency_hints",
    "frameworks",
    "palette",
    "fonts",
    "tailwind",
    "design_md",
    "notes",
]

# Assemble forbidden tokens from fragments so literal forbidden strings never appear in this file.
_FORBIDDEN_NAME = "".join(("Ar", "gus"))
_FORBIDDEN_PATHS = (f"ref/{_FORBIDDEN_NAME}", f"ref/repo/{_FORBIDDEN_NAME}")
_PRIVATE_PATCH_APIS = tuple(
    "_".join(parts)
    for parts in (
        ("set", "content", "zoom"),
        ("paint", "composition", "overlay"),
        ("hover", "fills", "in", "place"),
        ("request", "isolated", "animation", "frame"),
        ("report", "a11y", "text"),
    )
)
_LOCAL_USER_PATH = re.compile(r"[A-Za-z]:[\\/]+Users[\\/]|/home/[a-z]|/Users/[A-Za-z]")
_INLINE_LINK = re.compile(r"\]\(([^)#]+)(?:#[^)]*)?\)")
_LINK_DEF = re.compile(r"^\[([^\]]+)\]:\s*(\S+)\s*$", re.MULTILINE)


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


class TauriSignalsTests(unittest.TestCase):
    def _assert_single_tauri_hit(self, data: dict) -> None:
        self.assertEqual(data["frameworks"].count("tauri"), 1, data["frameworks"])
        tauri_notes = [n for n in data["notes"] if dc.TAURI_SPEC in n]
        self.assertEqual(len(tauri_notes), 1, data["notes"])
        self.assertTrue((SKILL_ROOT / dc.TAURI_SPEC).is_file())
        self.assertNotIn("gpui", data["frameworks"])
        self.assertFalse(
            [n for n in data["notes"] if "implementation-gpui" in n], data["notes"]
        )

    def test_five_tauri_detection_fixtures(self) -> None:
        cases = (
            (
                "root_npm_tauri_apps",
                {
                    "package.json": json.dumps(
                        {
                            "name": "tauri-web",
                            "dependencies": {"react": "19", "@tauri-apps/api": "2"},
                        }
                    )
                },
            ),
            (
                "root_npm_tauri_apps_dev",
                {
                    "package.json": json.dumps(
                        {
                            "name": "tauri-web-dev",
                            "devDependencies": {"@tauri-apps/cli": "2"},
                        }
                    )
                },
            ),
            (
                "root_cargo_tauri",
                {
                    "Cargo.toml": '[package]\nname = "desk"\n\n[dependencies]\ntauri = "2"\n'
                },
            ),
            (
                "root_cargo_renamed_tauri",
                {
                    "Cargo.toml": (
                        '[package]\nname = "desk"\n\n'
                        '[target.\'cfg(windows)\'.dependencies]\n'
                        'shell = { package = "tauri", version = "2" }\n'
                    )
                },
            ),
            (
                "root_tauri_conf",
                {"tauri.conf.json": '{"productName": "Desk"}\n'},
            ),
            (
                "nested_src_tauri_cargo",
                {
                    "package.json": json.dumps({"name": "web", "dependencies": {"vite": "6"}}),
                    "src-tauri/Cargo.toml": (
                        '[package]\nname = "app"\n\n[dependencies]\ntauri = "2"\n'
                    ),
                },
            ),
            (
                "nested_src_tauri_conf",
                {
                    "src-tauri/tauri.conf.json": '{"productName": "Desk"}\n',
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
                self._assert_single_tauri_hit(data)

    def test_multiple_tauri_indicators_are_deduplicated(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                json.dumps(
                    {
                        "name": "hybrid-tauri",
                        "dependencies": {"vite": "6", "@tauri-apps/api": "2"},
                    }
                ),
                encoding="utf-8",
            )
            (root / "tauri.conf.json").write_text("{}\n", encoding="utf-8")
            (root / "src-tauri").mkdir()
            (root / "src-tauri" / "tauri.conf.json").write_text("{}\n", encoding="utf-8")
            (root / "src-tauri" / "Cargo.toml").write_text(
                '[package]\nname = "app"\n\n[dependencies]\ntauri = "2"\n',
                encoding="utf-8",
            )
            data = dc.collect_signals(root)
        self.assertEqual(data["frameworks"], ["vite", "tauri"])
        self._assert_single_tauri_hit(data)

    def test_malformed_src_tauri_cargo_is_recorded_without_duplicate_note(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src-tauri").mkdir()
            (root / "src-tauri" / "Cargo.toml").write_text(
                "not = [valid", encoding="utf-8"
            )
            data = dc.collect_signals(root)
        self.assertEqual(data["frameworks"], [])
        skipped = [n for n in data["notes"] if n.startswith("src-tauri/Cargo.toml skipped:")]
        self.assertEqual(len(skipped), 1, data["notes"])

    def test_tauri_patch_and_local_path_never_trigger_vendored_gpui_warning(self) -> None:
        self.assertNotIn("tauri", dc.CARGO_FRAMEWORKS)
        self.assertTrue(dc.TAURI_CARGO_PACKAGES.isdisjoint(dc.GPUI_PATCH_PACKAGES))
        self.assertFalse(dc._is_gpui_package("tauri", {"path": "vendor/tauri"}))
        self.assertFalse(
            dc._is_gpui_package("shell", {"package": "tauri", "path": "vendor/tauri"})
        )

        cases = (
            {
                "Cargo.toml": (
                    '[package]\nname = "tauri-app"\n\n'
                    '[dependencies]\ntauri = { path = "vendor/tauri" }\n\n'
                    '[patch.crates-io]\ntauri = { path = "vendor/tauri" }\n'
                )
            },
            {
                "src-tauri/Cargo.toml": (
                    '[package]\nname = "tauri-app"\n\n'
                    '[dependencies]\ntauri = { path = "../vendor/tauri" }\n\n'
                    '[patch.crates-io]\ntauri = { path = "../vendor/tauri" }\n'
                )
            },
        )
        for files in cases:
            with self.subTest(files=list(files)):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    for rel, content in files.items():
                        path = root / rel
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_text(content, encoding="utf-8")
                    data = dc.collect_signals(root)
                self._assert_single_tauri_hit(data)
                self.assertFalse(
                    [n for n in data["notes"] if "cargo metadata" in n or "vendored/patched" in n.lower()],
                    data["notes"],
                )

    def test_generic_nested_cargo_crates_remain_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Cargo.toml").write_text(
                '[workspace]\nmembers = ["apps/*", "desktop"]\n', encoding="utf-8"
            )
            (root / "apps" / "helper").mkdir(parents=True)
            (root / "apps" / "helper" / "Cargo.toml").write_text(
                '[package]\nname = "helper"\n\n[dependencies]\ntauri = "2"\n',
                encoding="utf-8",
            )
            (root / "desktop").mkdir()
            (root / "desktop" / "Cargo.toml").write_text(
                '[package]\nname = "desk"\n\n[dependencies]\ngpui = "0.2"\n',
                encoding="utf-8",
            )
            (root / "src-tauri").mkdir()
            (root / "src-tauri" / "Cargo.toml").write_text(
                '[package]\nname = "not-tauri"\n\n[dependencies]\nserde = "1"\n',
                encoding="utf-8",
            )
            data = dc.collect_signals(root)
        self.assertEqual(data["frameworks"], [])
        self.assertFalse([n for n in data["notes"] if dc.TAURI_SPEC in n], data["notes"])
        gpui_hints = [n for n in data["notes"] if "desktop/Cargo.toml" in n and "--root" in n]
        self.assertEqual(len(gpui_hints), 1, data["notes"])


class SwiftAppKitSignalsTests(unittest.TestCase):
    def _assert_single_swift_hit(self, data: dict) -> None:
        self.assertEqual(data["frameworks"].count("swift-appkit"), 1, data["frameworks"])
        macos_notes = [n for n in data["notes"] if dc.MACOS_SPEC in n]
        self.assertEqual(len(macos_notes), 1, data["notes"])
        self.assertTrue((SKILL_ROOT / dc.MACOS_SPEC).is_file())

    def test_swift_appkit_positive_fixtures_and_token_note(self) -> None:
        cases = (
            (
                "package_swift_macos",
                {
                    "Package.swift": (
                        "// swift-tools-version: 5.9\n"
                        "import PackageDescription\n"
                        "let package = Package(\n"
                        '    name: "GlassDesk",\n'
                        "    platforms: [.macOS(.v14)],\n"
                        "    targets: []\n"
                        ")\n"
                    )
                },
            ),
            (
                "package_swift_macos_space",
                {
                    "Package.swift": "let package = Package(platforms: [.macOS (.v13)])\n"
                },
            ),
            (
                "xcodeproj_macosx",
                {
                    "Desk.xcodeproj/project.pbxproj": (
                        "// !$*UTF8*$!\n"
                        "{\n"
                        "  buildSettings = {\n"
                        "    SDKROOT = macosx;\n"
                        "  };\n"
                        "}\n"
                    )
                },
            ),
            (
                "both_package_and_xcodeproj_dedup",
                {
                    "Package.swift": "let package = Package(platforms: [.macOS(.v14)])\n",
                    "Desk.xcodeproj/project.pbxproj": "SDKROOT = macosx;\n",
                },
            ),
        )
        expected_token_note = (
            "Swift/AppKit project: tokens live in Swift source, which this script does not read; "
            "choose the colourway with --palette or --prompt"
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
                self._assert_single_swift_hit(data)
                self.assertIn(expected_token_note, data["notes"])
                self.assertNotIn("no CSS token layer found", data["notes"])

    def test_swift_appkit_negative_fixtures_are_excluded(self) -> None:
        cases = (
            (
                "ios_only_package_swift",
                {
                    "Package.swift": (
                        "// swift-tools-version: 5.9\n"
                        "let package = Package(name: \"Mobile\", platforms: [.iOS(.v17)])\n"
                    )
                },
            ),
            (
                "linux_server_package_swift",
                {
                    "Package.swift": (
                        "// swift-tools-version: 5.9\n"
                        'let package = Package(name: "Server", products: [], targets: [])\n'
                    )
                },
            ),
            (
                "ios_only_xcodeproj",
                {
                    "Mobile.xcodeproj/project.pbxproj": (
                        "buildSettings = {\n  SDKROOT = iphoneos;\n};\n"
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
                self.assertNotIn("swift-appkit", data["frameworks"])
                self.assertFalse(
                    [n for n in data["notes"] if dc.MACOS_SPEC in n], data["notes"]
                )
                self.assertIn("no CSS token layer found", data["notes"])

    def test_swift_token_note_not_emitted_when_css_or_tauri_present(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Package.swift").write_text(
                "let package = Package(platforms: [.macOS(.v14)])\n", encoding="utf-8"
            )
            (root / "tokens.css").write_text(
                ":root { --bg: #F3F3F3; --accent: #005FB8; }\n", encoding="utf-8"
            )
            with_css = dc.collect_signals(root)
        self._assert_single_swift_hit(with_css)
        self.assertIsNotNone(with_css["palette"])
        self.assertFalse(
            [n for n in with_css["notes"] if "Swift source" in n], with_css["notes"]
        )

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Package.swift").write_text(
                "let package = Package(platforms: [.macOS(.v14)])\n", encoding="utf-8"
            )
            (root / "tauri.conf.json").write_text("{}\n", encoding="utf-8")
            hybrid = dc.collect_signals(root)
        self.assertIn("tauri", hybrid["frameworks"])
        self.assertIn("swift-appkit", hybrid["frameworks"])
        self.assertIn("no CSS token layer found", hybrid["notes"])
        self.assertFalse(
            [n for n in hybrid["notes"] if "Swift source" in n], hybrid["notes"]
        )

    def test_cli_signals_schema_and_read_only_for_tauri_and_swift(self) -> None:
        fixtures = (
            (
                "tauri",
                {
                    "src-tauri/Cargo.toml": '[package]\nname = "app"\n\n[dependencies]\ntauri = "2"\n',
                    "src-tauri/tauri.conf.json": '{"productName": "Desk"}\n',
                },
                ["tauri"],
            ),
            (
                "swift-appkit",
                {
                    "Package.swift": "let package = Package(platforms: [.macOS(.v14)])\n",
                },
                ["swift-appkit"],
            ),
        )
        for label, files, expected_frameworks in fixtures:
            with self.subTest(fixture=label):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    for rel, content in files.items():
                        path = root / rel
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_text(content, encoding="utf-8")
                    before = {
                        p.as_posix(): p.read_bytes()
                        for p in root.rglob("*")
                        if p.is_file()
                    }
                    result = run_cli("signals", "--root", str(root))
                    after = {
                        p.as_posix(): p.read_bytes()
                        for p in root.rglob("*")
                        if p.is_file()
                    }
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(before, after)
                payload = json.loads(result.stdout)
                self.assertEqual(list(payload), SIGNALS_KEYS)
                self.assertEqual(payload["frameworks"], expected_frameworks)


class ReferenceContractTests(unittest.TestCase):
    def _assert_local_links_resolve(self, doc: Path) -> None:
        text = doc.read_text(encoding="utf-8")
        targets = [
            target
            for target in _INLINE_LINK.findall(text)
            if not target.startswith(("http://", "https://", "mailto:"))
        ]
        self.assertIn("desktop-shell-settings.md", targets)
        self.assertIn("desktop-materials.md", targets)
        for target in targets:
            resolved = (doc.parent / target).resolve()
            self.assertTrue(
                resolved.is_relative_to(SKILL_ROOT.resolve()),
                f"{doc.name} link escapes skill dir: {target}",
            )
            self.assertTrue(
                resolved.is_file(), f"{doc.name} broken local link: {target}"
            )
        defs = dict(_LINK_DEF.findall(text))
        used = set(re.findall(r"\]\[([^\]]+)\]", text))
        self.assertTrue(defs, f"{doc.name} should define reference links for source citations")
        self.assertEqual(used, set(defs), f"{doc.name}: every reference link must be defined and used")
        for label, url in defs.items():
            self.assertTrue(url.startswith("https://"), f"{doc.name}: [{label}] must be https://")
            self.assertNotIn("/skills/", url)
        stamps = re.findall(r"Last verified: (\d{4}-\d{2}-\d{2}) against \[[^\]]+\]\[([^\]]+)\]", text)
        self.assertTrue(stamps, f"{doc.name}: missing dated Last verified anchor")
        self.assertEqual(len(stamps), text.count("Last verified: 2"))
        for _date, label in stamps:
            self.assertIn(label, defs)

    def _assert_clean_room_and_honest_grading(self, doc: Path) -> None:
        """Mechanical clean-room/anti-doxxing scan; upstream zero-copy originality is source-review evidence, not replaced by regex tests."""
        raw = doc.read_bytes()
        self.assertNotIn(b"\r", raw.replace(b"\r\n", b"\n"), f"{doc.name} has bare CR bytes")
        text = raw.decode("utf-8").replace("\r\n", "\n")
        self.assertTrue(text.endswith("\n"), f"{doc.name} must end with a single newline")
        self.assertFalse(text.endswith("\n\n"), f"{doc.name} must not have extra trailing blank lines")
        for lineno, line in enumerate(text.splitlines(), start=1):
            self.assertEqual(line, line.rstrip(" \t"), f"{doc.name}:{lineno} trailing whitespace")
        self.assertIn("**source**", text)
        self.assertIn("**未验证**", text)
        self.assertNotIn("**run**", text, f"{doc.name} must never fabricate a **run** anchor")
        self.assertIn("Last verified:", text)
        for forbidden in _FORBIDDEN_PATHS + _PRIVATE_PATCH_APIS:
            self.assertNotIn(forbidden, text)
        self.assertNotIn(_FORBIDDEN_NAME, text)
        self.assertIsNone(_LOCAL_USER_PATH.search(text))

    def test_implementation_tauri_contract(self) -> None:
        self.assertTrue(TAURI_SPEC.is_file())
        self._assert_local_links_resolve(TAURI_SPEC)
        self._assert_clean_room_and_honest_grading(TAURI_SPEC)
        text = TAURI_SPEC.read_text(encoding="utf-8")
        required_tokens = (
            "tauri.conf.json",
            '"transparent": true',
            "Mica",
            "Mica Alt",
            "Acrylic",
            "Solid",
            "build < 22621",
            "DirectComposition",
            "topmost = false",
            "HyperGlass",
            "NSGlassEffectView",
            "NSVisualEffectView",
            "ScreenCaptureKit",
            "theme",
            "backdrop",
            "menu_material",
            "solid_cleartype",
            "hg_frost",
            "hg_tint",
            "hg_refraction",
            "hg_saturation",
            "hg_surface",
            "hg_freeze_behind",
            "backdrop-filter",
            "Surface Wash",
            "Optical Lens",
            "Liquid Control",
            "#000000",
            "#FFFFFF",
            ":root",
            "slop_check.mjs",
            "observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI",
            # window-vibrancy v0.9.0 & universal WKWebView/WebView2 host pitfalls (#179)
            "window-vibrancy",
            "v0.9.0",
            "Apache-2.0",
            "LiquidGlassOptions",
            "content_view",
            "opaque",
            "radius",
            "clipsToBounds",
            ".interactive(true)",
            "effectIsInteractive",
            "macOS 27.0+",
            "macOS 26",
            "macOSPrivateApi",
            "DwmSetWindowAttribute",
            "DWMWA_USE_IMMERSIVE_DARK_MODE",
            "apply_wayland_blur",
            "clear_wayland_blur",
            "ext-background-effect-v1",
            "KDE Plasma 6.8+",
            "RoundedRect",
            "joeseesun/qiaomu-macos-dev",
            "window.confirm",
            "window.alert",
            "window.prompt",
            "Promise",
            "overscroll-behavior: none",
            "trafficLightPosition",
            "--toolbar-height",
        )
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, text)

        # Verify section 1 mandates universal WKWebView/WebView2 pitfall loading even for opaque Tauri apps
        sec1 = text.split("## 1. Scope and project layout", 1)[1].split("## 2. ", 1)[0]
        for token in (
            "opaque",
            "WKWebView",
            "WebView2",
            "implementation.md",
            "implementation-gpui.md",
            "joeseesun/qiaomu-macos-dev",
            "MIT",
            "window.confirm",
            "window.alert",
            "window.prompt",
            "Promise",
            "whole-store",
            "child components inside a parent",
            "overscroll-behavior: none",
            "trafficLightPosition",
            "--toolbar-height",
            "backdrop-filter",
            "opacity",
            "filter",
        ):
            with self.subTest(sec1_token=token):
                self.assertIn(token, sec1)

        # Hygiene check on this test file itself
        self_raw = Path(__file__).resolve().read_bytes()
        self.assertNotIn(b"\r", self_raw.replace(b"\r\n", b"\n"))
        self_text = self_raw.decode("utf-8").replace("\r\n", "\n")
        self.assertTrue(self_text.endswith("\n"))
        self.assertFalse(self_text.endswith("\n\n"))
        for lineno, line in enumerate(self_text.splitlines(), start=1):
            self.assertEqual(line, line.rstrip(" \t"), f"{Path(__file__).name}:{lineno} trailing whitespace")

        # Verify Linux cross-stack AppearanceConfig stays strictly Opaque (no Wayland blur enum value)
        sec3 = text.split("## 3. Rust host backdrop wiring by OS tier", 1)[1].split("## 4. ", 1)[0]
        sec4 = text.split("## 4. Canonical IPC configuration and state synchronization", 1)[1].split("## 5. ", 1)[0]
        self.assertNotIn("wayland_blur", sec4)
        self.assertIn('supported_backdrops = ["solid"]', sec3)
        self.assertIn('effective_surface = "opaque"', sec3)
        self.assertRegex(
            sec3,
            r"(?is)apply_wayland_blur.*optional extension|optional extension.*apply_wayland_blur",
        )
        self.assertRegex(
            sec3,
            r"(?is)not.*AppearanceConfig|AppearanceConfig.*not",
        )

        # Verify window-vibrancy-v0.9.0 and qiaomu-macos-dev primary-source URLs and 2026-12-24 anchor
        defs = dict(_LINK_DEF.findall(text))
        wv_links = [
            url for url in defs.values() if "tauri-apps/window-vibrancy/blob/window-vibrancy-v0.9.0/" in url
        ]
        self.assertGreaterEqual(len(wv_links), 4)
        self.assertTrue(
            any("github.com/joeseesun/qiaomu-macos-dev" in url for url in defs.values()),
            "implementation-tauri.md must cite joeseesun/qiaomu-macos-dev MIT provenance",
        )
        self.assertIn("Last verified: 2026-12-24 against ", text)

    def test_implementation_macos_contract(self) -> None:
        self.assertTrue(MACOS_SPEC.is_file())
        self._assert_local_links_resolve(MACOS_SPEC)
        self._assert_clean_room_and_honest_grading(MACOS_SPEC)
        text = MACOS_SPEC.read_text(encoding="utf-8")
        required_tokens = (
            "NSGlassEffectView",
            ".regular",
            "hasShadow = false",
            "NSVisualEffectView",
            ".sidebar",
            ".behindWindow",
            ".followsWindowActiveState",
            ".popover",
            "Solid",
            "isOpaque = true",
            "windowBackgroundColor",
            "ScreenCaptureKit",
            "Surface Wash",
            "0.62",
            "0.78",
            "0.85",
            "0.92",
            "0.18",
            "0.22",
            "0.40",
            "0.45",
            "accessibilityDisplayShouldReduceTransparency",
            "accessibilityDisplayShouldIncreaseContrast",
            "accessibilityDisplayShouldReduceMotion",
            "effectiveAppearance",
            'theme == "black"',
            "#000000",
            "Palette",
            "contrastRatio",
            "Liquid Control",
            "SettingsCardView",
        )
        for token in required_tokens:
            with self.subTest(token=token):
                self.assertIn(token, text)


if __name__ == "__main__":
    unittest.main()
