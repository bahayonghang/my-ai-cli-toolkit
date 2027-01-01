#!/usr/bin/env python3
"""Unit tests for interactive-essay CLI (validate, audit IE01-IE14, audit-runtime fallback) and package integrity."""

from __future__ import annotations

import importlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SKILL_DIR = Path(__file__).resolve().parent.parent
CLI_PATH = SKILL_DIR / "scripts" / "interactive_essay_cli.py"
sys.path.insert(0, str(SKILL_DIR / "scripts"))
import interactive_essay_cli as cli  # noqa: E402


def valid_blueprint() -> dict:
    return {
        "title": "Understanding Bloom Filters",
        "host": "vite-spa",
        "narrative_hook": "Start with a spell-checker that must reject 99% of typos using almost zero RAM.",
        "library_dependencies": [],
        "widgets": [
            {
                "id": "bit-array-lab",
                "concept": "Hash probes flip bits in a fixed array",
                "medium": "inline-svg",
                "state_model": "pure step(word, bitCount, hashes) -> {indices, collision, bits}",
                "controls_position": "below-visual",
                "first_frame_explains": True,
                "aspect_ratio": "640/240",
                "reduced_motion_fallback": "Instant highlight without sweeping stroke animation.",
                "colorblind_secondary_channel": "Filled square vs hollow dashed circle plus index labels.",
                "control_count": 3,
            },
            {
                "id": "false-positive-field",
                "concept": "Dense probability sweep over load factor",
                "medium": "canvas-2d",
                "state_model": "pure curve(m, n, k) -> Float64Array",
                "controls_position": "below-visual",
                "first_frame_explains": True,
                "aspect_ratio": "16/9",
                "reduced_motion_fallback": "Static curve with crisp readout table.",
                "colorblind_secondary_channel": "Solid vs dashed lines with direct endpoint labels.",
                "canvas_contract": {
                    "sync_redraw_on_resize": True,
                    "dynamic_dpr_listener": True,
                },
            },
        ],
    }


class TestBlueprintValidation(unittest.TestCase):
    def test_valid_blueprint_passes(self) -> None:
        report = cli.validate_blueprint(valid_blueprint())
        self.assertTrue(report["ok"], report["errors"])
        self.assertEqual(report["widget_count"], 2)

    def test_controls_above_visual_fails_without_waiver(self) -> None:
        bp = valid_blueprint()
        bp["widgets"][0]["controls_position"] = "above-visual"
        report = cli.validate_blueprint(bp)
        self.assertFalse(report["ok"])
        self.assertTrue(any("IE07" in err for err in report["errors"]))

    def test_unwaived_library_dependency_fails(self) -> None:
        bp = valid_blueprint()
        bp["library_dependencies"] = [{"name": "chart.js"}]
        report = cli.validate_blueprint(bp)
        self.assertFalse(report["ok"])
        self.assertTrue(any("IE13" in err for err in report["errors"]))

    def test_canvas_missing_sync_redraw_or_dpr_fails(self) -> None:
        bp = valid_blueprint()
        bp["widgets"][1]["canvas_contract"] = {
            "sync_redraw_on_resize": False,
            "dynamic_dpr_listener": False,
        }
        report = cli.validate_blueprint(bp)
        self.assertFalse(report["ok"])
        self.assertTrue(any("IE03" in err for err in report["errors"]))
        self.assertTrue(any("IE04" in err for err in report["errors"]))

    def test_cli_validate_via_stdin(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(CLI_PATH), "validate", "-", "--json"],
            input=json.dumps(valid_blueprint()),
            text=True,
            encoding="utf-8",
            capture_output=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertTrue(payload["ok"])


class TestStaticAuditGates(unittest.TestCase):
    def _audit_files(self, files: dict[str, str]) -> dict:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel, content in files.items():
                fp = root / rel
                fp.parent.mkdir(parents=True, exist_ok=True)
                fp.write_text(content, encoding="utf-8")
            return cli.run_audit(str(root))

    def _gates(self, report: dict) -> set[str]:
        return {f["gate"] for f in report["findings"]}

    def test_clean_fixture_has_zero_errors_and_includes_ie14(self) -> None:
        report = self._audit_files(
            {
                "widget.css": (
                    "button { touch-action: manipulation; }\n"
                    ".essay-stage { aspect-ratio: 16 / 9; width: 100%; }\n"
                    ".essay-stage svg { width: 100%; height: auto; transition: opacity 0.2s; }\n"
                    "@media (prefers-reduced-motion: reduce) { .essay-stage svg { transition: none; } }\n"
                ),
                "widget.ts": (
                    "export function mount(host: HTMLElement) {\n"
                    "  const html = `<div class=\"essay-stage\"><svg role=\"img\" aria-label=\"demo\"><title>demo</title>"
                    "<circle data-point-status=\"inside\" fill=\"var(--scene-teal)\" r=\"4\"/>"
                    "<polygon data-point-status=\"outside\" fill=\"var(--scene-red)\" points=\"0,4 4,0 8,4 4,8\"/></svg></div>"
                    "<div class=\"pt-player-controls\"></div><div class=\"pt-scene-explanation\"></div>`;\n"
                    "  host.insertAdjacentHTML('beforeend', html);\n"
                    "  host.addEventListener('pointerdown', (e) => host.setPointerCapture(e.pointerId));\n"
                    "  host.addEventListener('pointermove', () => {});\n"
                    "}\n"
                ),
            }
        )
        self.assertEqual(report["summary"]["errors"], 0, report["findings"])
        self.assertEqual(len(report["runtime_missing_evidence"]), 6)

    def test_ie01_ie02_ie05_flags_raf_innerhtml_and_no_observer(self) -> None:
        report = self._audit_files(
            {
                "anim.ts": (
                    "function tick() {\n"
                    "  canvas.innerHTML = '<svg></svg>';\n"
                    "  requestAnimationFrame(tick);\n"
                    "}\n"
                )
            }
        )
        gates = self._gates(report)
        self.assertIn("IE01", gates)
        self.assertIn("IE02", gates)
        self.assertIn("IE05", gates)

    def test_ie03_ie04_canvas_resize_and_dpr(self) -> None:
        bad = self._audit_files(
            {
                "canvas.ts": (
                    "const ctx = canvas.getContext('2d');\n"
                    "window.addEventListener('resize', () => {\n"
                    "  canvas.width = 400;\n"
                    "  requestAnimationFrame(() => ctx.clearRect(0, 0, 400, 300));\n"
                    "});\n"
                )
            }
        )
        bad_gates = self._gates(bad)
        self.assertIn("IE03", bad_gates)
        self.assertIn("IE04", bad_gates)

        good = self._audit_files(
            {
                "canvas.ts": (
                    "const ctx = canvas.getContext('2d');\n"
                    "function draw() { ctx?.fillRect(0, 0, 10, 10); }\n"
                    "function resize() {\n"
                    "  const dpr = window.devicePixelRatio || 1;\n"
                    "  canvas.width = 400 * dpr;\n"
                    "  canvas.height = 300 * dpr;\n"
                    "  draw();\n"
                    "}\n"
                    "matchMedia(`(resolution: ${window.devicePixelRatio}dppx)`).addEventListener('change', resize);\n"
                )
            }
        )
        good_errors = [f for f in good["findings"] if f["gate"] in {"IE03", "IE04"} and f["severity"] == "error"]
        self.assertEqual(good_errors, [])

    def test_ie06_ie07_ie08_ie09_ie10_ie11_ie12_ie13(self) -> None:
        report = self._audit_files(
            {
                "bad.css": (
                    ".pt-scene-canvas { padding: 4px; }\n"
                    ".pt-scene-canvas svg { min-width: 520px; transition: transform 0.2s; }\n"
                ),
                "bad.ts": (
                    "import Chart from 'chart.js/auto';\n"
                    "const tpl = `<div class=\"practice-controls\"></div><output></output>`;\n"
                    "const p = `<div class=\"pt-scene-explanation\"></div><div class=\"pt-player-controls\"></div>`;\n"
                    "presetBtn.addEventListener('click', () => recompute(true));\n"
                    "el.addEventListener('pointermove', () => {});\n"
                    "const svg = `<svg><circle fill=\"var(--scene-teal)\"/><circle fill=\"var(--scene-red)\"/></svg>`;\n"
                ),
            }
        )
        gates = self._gates(report)
        for expected in ("IE06", "IE07", "IE08", "IE09", "IE10", "IE11", "IE12", "IE13"):
            self.assertIn(expected, gates, f"Expected {expected} in {report['findings']}")

    def test_inline_waiver_suppresses_flagged_gate(self) -> None:
        report = self._audit_files(
            {
                "waived.ts": (
                    "// ie-allow: IE13 — 1M-point scatter approved\n"
                    "import * as d3 from 'd3';\n"
                )
            }
        )
        self.assertNotIn("IE13", self._gates(report))

    def test_markdown_format_renders_findings_and_missing_evidence(self) -> None:
        report = self._audit_files({"x.ts": "import gsap from 'gsap';\n"})
        md = cli.format_audit_markdown(report)
        self.assertIn("IE13", md)
        self.assertIn("missing evidence", md)


class TestRuntimeFallbackAndPackageIntegrity(unittest.TestCase):
    def test_audit_runtime_degrades_gracefully_without_playwright(self) -> None:
        real_import = importlib.import_module

        def fake_import(name: str, *args, **kwargs):
            if name == "playwright.sync_api":
                raise ModuleNotFoundError("No module named 'playwright'")
            return real_import(name, *args, **kwargs)

        with mock.patch.object(importlib, "import_module", side_effect=fake_import):
            report = cli.run_audit_runtime("http://127.0.0.1:4173/", "1360x864,390x864")
        self.assertEqual(report["status"], "missing_evidence")
        self.assertTrue(report["manual_devtools_steps"])
        self.assertTrue(report["missing_evidence"])

        # Namespace stub lacking sync_playwright attribute must also degrade to missing_evidence.
        fake_stub = mock.Mock(spec=[])
        with mock.patch.object(importlib, "import_module", return_value=fake_stub):
            stub_report = cli.run_audit_runtime("http://127.0.0.1:4173/", "1360x864")
        self.assertEqual(stub_report["status"], "missing_evidence")

    def test_skill_package_links_and_evals_exist(self) -> None:
        expected_refs = [
            "references/rendering-medium-ladder.md",
            "references/canvas-and-workers.md",
            "references/controls-touch-and-cls.md",
            "references/accessibility-and-devtools.md",
            "references/narrative-and-state-contract.md",
            "references/host-integration.md",
            "agents/interface.yaml",
            "README.md",
            "evals/evals.json",
            "evals/trigger_cases.json",
        ]
        for rel in expected_refs:
            self.assertTrue((SKILL_DIR / rel).is_file(), f"Missing expected file: {rel}")

        trigger_data = json.loads((SKILL_DIR / "evals" / "trigger_cases.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(trigger_data["should_trigger"]), 12)
        self.assertGreaterEqual(len(trigger_data["should_not_trigger"]), 8)
        self.assertGreaterEqual(len(trigger_data["near_neighbor"]), 6)

        eval_data = json.loads((SKILL_DIR / "evals" / "evals.json").read_text(encoding="utf-8"))
        self.assertEqual(eval_data["skill_name"], "interactive-essay")
        self.assertGreaterEqual(len(eval_data["evals"]), 16)


if __name__ == "__main__":
    unittest.main()
