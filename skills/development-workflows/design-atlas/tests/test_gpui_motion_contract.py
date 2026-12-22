#!/usr/bin/env python3
"""Row-level contract tests for GPUI v0.3.0 & gpui-kit v1.0.0 motion baseline and cross-stack translation (#168)."""

from __future__ import annotations

import os
import re
import sys
import unittest
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
if str(TESTS_DIR) not in sys.path:
    sys.path.insert(0, str(TESTS_DIR))

from _contract_helpers import (  # noqa: E402
    SKILL_ROOT,
    assert_clean_room_and_anti_doxxing,
)

REFERENCES = SKILL_ROOT / "references"
GPUI_SPEC = REFERENCES / "implementation-gpui.md"
MOTION_DOC = REFERENCES / "motion-libraries.md"
SELF_TEST = Path(__file__).resolve()

EXPECTED_SECTIONS = (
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

LINK_DEFINITION = re.compile(r"^\[([^\]]+)\]:\s*(\S+)\s*$", re.MULTILINE)
REF_LINK_USE = re.compile(r"\[[^\]]+\]\[([^\]]+)\]")
DATED_STAMP = re.compile(r"Last verified: (\d{4}-\d{2}-\d{2}) against \[[^\]]+\]\[([^\]]+)\]")
INLINE_LINK = re.compile(r"\]\(([^)#]+)(?:#[^)]*)?\)")
STOCK_RUN = "**run** (stock gpui-pre 0.3.15)"
DEVSWEEP_RUN_PREFIX = re.compile(r"\([A-F](?:[\u2013-][A-F])?, (?:all )?$")

EXPECTED_NEW_URLS = {
    "g-spring": "https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/spring.rs",
    "g-anim": "https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/elements/animation.rs",
    "g-canvas": "https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/elements/canvas.rs",
    "kit-base-motion": "https://github.com/longbridge/gpui-kit/blob/v1.0.0/crates/base/src/motion.rs",
    "kit-base-reduce-motion": "https://github.com/longbridge/gpui-kit/blob/v1.0.0/crates/base/src/reduce_motion.rs",
    "kit-theme-motion": "https://github.com/longbridge/gpui-kit/blob/v1.0.0/crates/component/src/theme/motion.rs",
    "kit-shimmer": "https://github.com/longbridge/gpui-kit/blob/v1.0.0/crates/component/src/shimmer.rs",
    "kit-skeleton": "https://github.com/longbridge/gpui-kit/blob/v1.0.0/crates/component/src/skeleton.rs",
    "kit-spinner": "https://github.com/longbridge/gpui-kit/blob/v1.0.0/crates/component/src/spinner.rs",
    "kit-motion-docs": "https://github.com/longbridge/gpui-kit/blob/v1.0.0/docs/STYLING-AND-MOTION.md",
}

UPSTREAM_V030_MOTION_ROWS = (
    {
        "name": "spring.rs analytical spring physics",
        "key_tokens": ("SpringConfig", "SpringState", "step", "step_ramp", "spring.rs"),
        "version": "v0.3.0",
        "date": "2026-12-22",
        "urls": (EXPECTED_NEW_URLS["g-spring"],),
    },
    {
        "name": "AnimationExt::with_spring",
        "key_tokens": ("AnimationExt::with_spring", "with_spring<T>", "cx.set_reduce_motion"),
        "version": "v0.3.0",
        "date": "2026-12-22",
        "urls": (EXPECTED_NEW_URLS["g-anim"], EXPECTED_NEW_URLS["g-spring"]),
    },
    {
        "name": "with_animations chained sequence",
        "key_tokens": ("with_animations",),
        "version": "v0.3.0",
        "date": "2026-12-22",
        "urls": (EXPECTED_NEW_URLS["g-anim"],),
    },
    {
        "name": "Animation::with_max_fps, with_steps, repeat_synced & easing",
        "key_tokens": (
            "Animation::with_max_fps",
            "with_steps",
            "repeat_synced",
            "ease_out_quint",
            "pulsating_between",
        ),
        "version": "v0.3.0",
        "date": "2026-12-22",
        "urls": (EXPECTED_NEW_URLS["g-anim"],),
    },
    {
        "name": "canvas() bounded active-state drawing",
        "key_tokens": ("canvas(", "elements/canvas.rs"),
        "version": "v0.3.0",
        "date": "2026-12-22",
        "urls": (EXPECTED_NEW_URLS["g-canvas"],),
    },
)

GPUI_KIT_V100_MOTION_ROWS = (
    {
        "name": "gpui_base::motion primitives",
        "key_tokens": (
            "gpui_base::motion",
            "Presence",
            "PresencePhase",
            "MotionReveal",
            "Sequence",
            "Stagger",
            "StaggerOrigin",
            "Keyframes",
            "Easing::cubic_bezier",
            "MotionTransform",
            "Interpolate",
        ),
        "version": "v1.0.0",
        "date": "2026-12-22",
        "urls": (EXPECTED_NEW_URLS["kit-base-motion"], EXPECTED_NEW_URLS["kit-motion-docs"]),
    },
    {
        "name": "gpui_base::reduce_motion auto OS sync",
        "key_tokens": (
            "gpui_base::reduce_motion",
            "gpui_base::init",
            "gpui_component::init",
            "NSWorkspace",
            "SPI_GETCLIENTAREAANIMATION",
            "org.freedesktop.appearance",
            "reduced-motion",
            "set_reduce_motion_preference",
            "cx.set_reduce_motion",
        ),
        "version": "v1.0.0",
        "date": "2026-12-22",
        "urls": (EXPECTED_NEW_URLS["kit-base-reduce-motion"], EXPECTED_NEW_URLS["kit-motion-docs"]),
    },
    {
        "name": "gpui_component::theme::motion::MotionTokens",
        "key_tokens": ("gpui_component::theme::motion::MotionTokens", "MotionTokens"),
        "version": "v1.0.0",
        "date": "2026-12-22",
        "urls": (EXPECTED_NEW_URLS["kit-theme-motion"], EXPECTED_NEW_URLS["kit-motion-docs"]),
    },
    {
        "name": "Shimmer, Skeleton & Spinner components",
        "key_tokens": ("Shimmer", "ShimmerStyle", "Skeleton", "Spinner"),
        "version": "v1.0.0",
        "date": "2026-12-22",
        "urls": (
            EXPECTED_NEW_URLS["kit-shimmer"],
            EXPECTED_NEW_URLS["kit-skeleton"],
            EXPECTED_NEW_URLS["kit-spinner"],
        ),
    },
)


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
            inner = line.strip().strip("|")
            cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", inner)]
            rows.append(cells)
    return rows[1:] if len(rows) > 1 else []


def unanchored_run_claims(text: str, *, allow_devsweep: bool = True) -> list[str]:
    bad = []
    for match in re.finditer(r"\*\*run\*\*", text):
        if text.startswith(STOCK_RUN[len("**run**") :], match.end()):
            continue
        before = text[max(0, match.start() - 12) : match.start()]
        if allow_devsweep and DEVSWEEP_RUN_PREFIX.search(before):
            continue
        bad.append(text[max(0, match.start() - 40) : match.end() + 40])
    return bad


class GpuiMotionContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.gpui_text = GPUI_SPEC.read_text(encoding="utf-8")
        cls.motion_text = MOTION_DOC.read_text(encoding="utf-8")
        cls.defined_links = dict(LINK_DEFINITION.findall(cls.gpui_text))

    def _assert_probe_row_binding(
        self,
        rows: list[list[str]],
        expected: dict,
        *,
        table_name: str,
    ) -> None:
        joined_rows = [(row, " | ".join(row)) for row in rows]
        matching = [
            row for row, joined in joined_rows if all(tok in joined for tok in expected["key_tokens"])
        ]
        self.assertEqual(
            len(matching),
            1,
            f"[{table_name}] expected exactly 1 row matching {expected['name']} ({expected['key_tokens']}), "
            f"found {len(matching)}",
        )
        row = matching[0]
        self.assertEqual(len(row), 5, f"[{table_name}] row must have 5 columns: {row}")
        capability, grep_for, version_cell, fallback, last_verified = row
        row_text = " | ".join(row)

        # Bind exact version token
        self.assertIn(expected["version"], version_cell, f"[{table_name}:{capability}] missing version token")

        # Bind source / runtime 未验证 evidence grades and forbid any run claim
        self.assertIn("source", version_cell.lower(), f"[{table_name}:{capability}] missing source grade")
        self.assertIn("未验证", version_cell, f"[{table_name}:{capability}] missing runtime 未验证 grade")
        self.assertNotIn("**run**", row_text, f"[{table_name}:{capability}] must not claim **run**")
        self.assertIsNone(
            re.search(r"\brun\b", version_cell, re.IGNORECASE),
            f"[{table_name}:{capability}] must not claim runtime run: {version_cell}",
        )

        # Bind exact verification date and resolved primary-source HTTPS URLs
        self.assertIn(
            f"Last verified: {expected['date']} against ",
            last_verified,
            f"[{table_name}:{capability}] missing dated anchor {expected['date']}: {last_verified}",
        )
        labels = REF_LINK_USE.findall(last_verified)
        self.assertTrue(labels, f"[{table_name}:{capability}] Last verified must cite reference links")
        resolved_urls = []
        for label in labels:
            self.assertIn(label, self.defined_links, f"undefined reference link [{label}]")
            url = self.defined_links[label]
            self.assertTrue(url.startswith("https://"), f"non-HTTPS URL for [{label}]: {url}")
            resolved_urls.append(url)
        for required_url in expected["urls"]:
            self.assertIn(
                required_url,
                resolved_urls,
                f"[{table_name}:{capability}] expected URL {required_url}, got {resolved_urls}",
            )

        # Non-empty fallback & grep columns
        self.assertTrue(grep_for.strip(), f"[{table_name}:{capability}] empty grep column")
        self.assertTrue(fallback.strip(), f"[{table_name}:{capability}] empty fallback column")

    def test_eleven_sections_reference_links_dated_stamps_and_historical_anchors_intact(self) -> None:
        headings = re.findall(r"^## (\d+)\. (.+)$", self.gpui_text, re.MULTILINE)
        self.assertEqual([title for _n, title in headings], list(EXPECTED_SECTIONS))
        self.assertEqual([int(n) for n, _title in headings], list(range(1, 12)))

        used = set(re.findall(r"\]\[([^\]]+)\]", self.gpui_text))
        self.assertEqual(used, set(self.defined_links), "every reference-style link must be defined and used")
        for label, url in self.defined_links.items():
            with self.subTest(label=label):
                self.assertTrue(url.startswith("https://"), url)

        for label, expected_url in EXPECTED_NEW_URLS.items():
            with self.subTest(required_link=label):
                self.assertEqual(self.defined_links.get(label), expected_url)

        stamps = DATED_STAMP.findall(self.gpui_text)
        self.assertEqual(len(stamps), self.gpui_text.count("Last verified: 2"))
        dates = {d for d, _label in stamps}
        self.assertIn("2026-12-16", dates, "historical 2026-12-16 baseline anchors must be preserved")
        self.assertIn("2026-12-22", dates, "new 2026-12-22 motion anchors must be present")

        # Historical run anchors preserved and zero unanchored run claims introduced
        body_1_to_10 = "## 1. " + self.gpui_text.split("## 1. ", 1)[1].split("## 11. ", 1)[0]
        self.assertEqual(unanchored_run_claims(body_1_to_10), [])
        self.assertIn("`devsweep#5`", self.gpui_text)
        self.assertIn(STOCK_RUN, self.gpui_text)

    def test_upstream_v030_motion_probe_rows_bind_symbols_version_url_date_and_grade(self) -> None:
        probe = section_body(self.gpui_text, "## 2. Probe capabilities", "## 3. ")
        upstream = subsection_body(probe, "Upstream GPUI (`v0.3.0` / `531fd5df`)")
        rows = parse_markdown_table(upstream)

        baseline_rows = [r for r in rows if "Last verified: 2026-12-16 against " in r[4]]
        new_rows = [r for r in rows if "Last verified: 2026-12-22 against " in r[4]]
        self.assertGreaterEqual(len(baseline_rows), 20, "all 20 existing 2026-12-16 upstream rows must stay intact")
        self.assertEqual(len(new_rows), len(UPSTREAM_V030_MOTION_ROWS))
        self.assertEqual(len(baseline_rows) + len(new_rows), len(rows))

        for expected in UPSTREAM_V030_MOTION_ROWS:
            with self.subTest(upstream_row=expected["name"]):
                self._assert_probe_row_binding(new_rows, expected, table_name="upstream-v0.3.0")

        # Raw upstream GPUI must explicitly warn about manual OS reduce_motion sync
        self.assertIn("cx.set_reduce_motion", upstream)
        for leaked in ("Theme::update", "apply_semantic_tokens", "LayoutDirection", "gpui_base::motion"):
            with self.subTest(upstream_no_leak=leaked):
                self.assertNotIn(leaked, upstream)

    def test_gpui_kit_v100_motion_probe_rows_bind_symbols_version_url_date_and_grade(self) -> None:
        probe = section_body(self.gpui_text, "## 2. Probe capabilities", "## 3. ")
        kit = subsection_body(probe, "gpui-kit (`v1.0.0`)")
        rows = parse_markdown_table(kit)

        baseline_rows = [r for r in rows if "Last verified: 2026-12-16 against " in r[4]]
        new_rows = [r for r in rows if "Last verified: 2026-12-22 against " in r[4]]
        self.assertGreaterEqual(len(baseline_rows), 9, "all 9 existing 2026-12-16 gpui-kit rows must stay intact")
        self.assertEqual(len(new_rows), len(GPUI_KIT_V100_MOTION_ROWS))
        self.assertEqual(len(baseline_rows) + len(new_rows), len(rows))

        for expected in GPUI_KIT_V100_MOTION_ROWS:
            with self.subTest(gpui_kit_row=expected["name"]):
                self._assert_probe_row_binding(new_rows, expected, table_name="gpui-kit-v1.0.0")

        self.assertIn("cargo metadata", kit)

    def test_bidirectional_cross_stack_motion_link_and_section_5_contract(self) -> None:
        # Bidirectional links between implementation-gpui.md and motion-libraries.md
        gpui_local_links = {
            (GPUI_SPEC.parent / t).resolve()
            for t in INLINE_LINK.findall(self.gpui_text)
            if "://" not in t
        }
        motion_local_links = {
            (MOTION_DOC.parent / t).resolve()
            for t in INLINE_LINK.findall(self.motion_text)
            if "://" not in t
        }
        self.assertIn(MOTION_DOC.resolve(), gpui_local_links)
        self.assertIn(GPUI_SPEC.resolve(), motion_local_links)

        sec5 = section_body(self.gpui_text, "## 5. Component states and motion", "## 6. ")
        self.assertIn("[motion-libraries.md](motion-libraries.md)", sec5)
        self.assertIn("Cross-Stack Motion Translation", sec5)
        self.assertNotIn("**run**", sec5)
        self.assertIn("Last verified: 2026-12-16 against ", sec5)
        self.assertIn("Last verified: 2026-12-22 against ", sec5)

        # Required Web <-> GPUI translation tokens, non-portable red lines, and independent hard constraints
        for token in (
            # Upstream v0.3.0 & gpui-kit v1.0.0 motion mechanisms
            "SpringConfig",
            "SpringState",
            "step_ramp",
            "with_spring",
            "with_animations",
            "with_max_fps",
            "with_steps",
            "repeat_synced",
            "ease_out_quint",
            "pulsating_between",
            "cx.set_reduce_motion",
            "gpui_base::motion",
            "Presence",
            "PresencePhase",
            "MotionReveal",
            "Sequence",
            "Stagger",
            "StaggerOrigin",
            "Keyframes",
            "Easing::cubic_bezier",
            "MotionTransform",
            "Interpolate",
            "gpui_base::reduce_motion",
            "NSWorkspace",
            "SPI_GETCLIENTAREAANIMATION",
            "org.freedesktop.appearance",
            "reduced-motion",
            "set_reduce_motion_preference",
            "MotionTokens",
            "Shimmer",
            "ShimmerStyle",
            "Skeleton",
            "Spinner",
            "canvas()",
            "tabular-nums",
            "cargo metadata",
            # Non-portable GPUI red lines
            "WebGL",
            "Three.js",
            "feColorMatrix",
            "Gooey",
            "backdrop-filter",
            "3D",
            "Transformation",
            "svg()",
            # Independent hard constraints & DA13 non-waivability
            "Track B",
            "<= 1",
            "60s",
            "ADR-0005",
            "DA13",
            "unverified",
            "未验证",
        ):
            with self.subTest(sec5_token=token):
                self.assertIn(token, sec5)

        # Explicit non-waivability under DA13 and Track B unverified rule
        self.assertRegex(
            sec5,
            r"(?is)DA13.*(never|cannot|not).*(waiv|bypass|override)|(never|cannot|not).*(waiv|bypass|override).*DA13",
        )
        self.assertRegex(
            sec5,
            r"(?is)Track B.*unverified|unverified.*Track B",
        )

        # Row-level verification of the Cross-Stack Motion Translation table
        cross_stack = subsection_body(sec5, "Cross-Stack Motion Translation (Web ↔ GPUI)")
        translation_rows = parse_markdown_table(cross_stack)
        self.assertEqual(len(translation_rows), 5, "Cross-Stack Motion Translation table must cover all 5 mappings")
        expected_row_groups = (
            ("with_spring", "step_ramp", "MotionTokens"),
            ("Presence", "PresencePhase", "MotionReveal", "Sequence", "Stagger", "Keyframes"),
            ("Shimmer", "Skeleton", "Spinner", "canvas()", "with_max_fps"),
            ("canvas()", "with_animation"),
            ("tabular-nums", "Interpolate", "with_spring"),
        )
        for tokens, row in zip(expected_row_groups, translation_rows):
            joined = " | ".join(row)
            with self.subTest(translation_row=row[0]):
                self.assertEqual(len(row), 3, row)
                for tok in tokens:
                    self.assertIn(tok, joined)
                self.assertIn("source", row[2].lower())
                self.assertIn("未验证", row[2])
                self.assertNotIn("**run**", joined)

    def test_section_10_gpui_kit_motion_subsystem_and_section_11_platform_status(self) -> None:
        sec10 = section_body(self.gpui_text, "## 10. gpui-kit", "## 11. ")
        for token in (
            "gpui_base::motion",
            "Presence",
            "PresencePhase",
            "MotionReveal",
            "Sequence",
            "Stagger",
            "Keyframes",
            "MotionTransform",
            "Interpolate",
            "gpui_base::reduce_motion",
            "NSWorkspace",
            "SPI_GETCLIENTAREAANIMATION",
            "org.freedesktop.appearance",
            "reduced-motion",
            "set_reduce_motion_preference",
            "MotionTokens",
            "Shimmer",
            "ShimmerStyle",
            "Skeleton",
            "Spinner",
            "cargo metadata",
            "Last verified: 2026-12-22 against ",
            "未验证",
        ):
            with self.subTest(sec10_token=token):
                self.assertIn(token, sec10)
        self.assertEqual(unanchored_run_claims(sec10, allow_devsweep=False), [])

        sec11 = section_body(self.gpui_text, "## 11. Platform status and sources")
        for token in (
            "2026-12-16",
            "2026-12-22",
            "spring.rs",
            "with_spring",
            "with_animations",
            "with_max_fps",
            "canvas.rs",
            "gpui_base::motion",
            "gpui_base::reduce_motion",
            "MotionTokens",
            "Shimmer",
            "Skeleton",
            "Spinner",
            "STYLING-AND-MOTION.md",
            "Windows",
            "macOS",
            "Linux",
            "未验证",
        ):
            with self.subTest(sec11_token=token):
                self.assertIn(token, sec11)

        # Verify each platform row still reports 未验证 appropriately
        for os_name in ("Windows", "macOS", "Linux"):
            rows = [line for line in sec11.splitlines() if line.startswith(f"| {os_name} |")]
            self.assertEqual(len(rows), 1, f"expected 1 row for {os_name}")
            self.assertIn("未验证", rows[0])
            self.assertIn("motion", rows[0].lower())

    def test_touched_files_hygiene_and_clean_room(self) -> None:
        for path in (GPUI_SPEC, SELF_TEST):
            rel = path.relative_to(SKILL_ROOT).as_posix()
            with self.subTest(file=rel):
                raw = path.read_bytes()
                self.assertNotIn(b"\r", raw.replace(b"\r\n", b"\n"), f"{rel} has bare CR bytes")
                if os.name != "nt":
                    self.assertNotIn(b"\r\n", raw, f"{rel} must use LF line endings")
                text = raw.decode("utf-8").replace("\r\n", "\n")
                self.assertTrue(text.endswith("\n"), f"{rel} must end with a single newline")
                self.assertFalse(text.endswith("\n\n"), f"{rel} must not end with blank lines")
                for idx, line in enumerate(text.splitlines(), start=1):
                    self.assertEqual(line, line.rstrip(" \t"), f"{rel}:{idx} has trailing whitespace")

        assert_clean_room_and_anti_doxxing(self)


if __name__ == "__main__":
    unittest.main()
