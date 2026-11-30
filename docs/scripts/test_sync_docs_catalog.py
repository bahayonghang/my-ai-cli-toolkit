#!/usr/bin/env python3
"""Unit checks for catalog write skipping (LF vs CRLF) and the generated backend capability table."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

from sync_docs_catalog import (  # noqa: E402
    DOCS_DIR,
    ROOT,
    SkillEntry,
    backend_section,
    load_backend_registry,
    normalize_content,
    should_rewrite,
    skill_detail,
)

CROSS_REVIEW = ROOT / "skills" / "development-workflows" / "cross-review"
# Static fields of ``backends --json`` that the capability table renders. Availability and
# cli_version are runtime-only and must never reach the page.
STATIC_FIELDS = (
    "name", "display_name", "executable", "aliases", "unsupported", "structured_output", "channel",
    "isolation", "effort", "defaults", "evidence",
)


class ShouldRewriteTests(unittest.TestCase):
    def test_missing_file_needs_write(self) -> None:
        with TemporaryDirectory() as raw:
            missing = Path(raw) / "missing.md"
            self.assertTrue(should_rewrite(missing, "hello\n"))

    def test_identical_lf_bytes_skip_write(self) -> None:
        with TemporaryDirectory() as raw:
            path = Path(raw) / "page.md"
            path.write_bytes(normalize_content("hello").encode("utf-8"))
            self.assertFalse(should_rewrite(path, "hello\n"))

    def test_crlf_equivalent_text_needs_write(self) -> None:
        with TemporaryDirectory() as raw:
            path = Path(raw) / "page.md"
            path.write_bytes(b"hello\r\n")
            self.assertTrue(should_rewrite(path, "hello\n"))

    def test_different_content_needs_write(self) -> None:
        with TemporaryDirectory() as raw:
            path = Path(raw) / "page.md"
            path.write_bytes(b"old\n")
            self.assertTrue(should_rewrite(path, "new\n"))


def record(**overrides: object) -> dict:
    base = {
        "name": "alpha",
        "display_name": "Alpha CLI",
        "executable": "alpha-cli",
        "aliases": ["a1"],
        "unsupported": None,
        "structured_output": "native-schema",
        "channel": "stdout",
        "isolation": {"applied": ["temp dir"], "gaps": ["no sandbox | shared", "logs under <home>, see `x <id>`"]},
        "effort": {"supported": ["low", "high"], "mapping": "--effort"},
        "defaults": {
            "model": None,
            "effort": "high",
            "sources": [{"url": "https://example.com/docs/models/", "claim": "claim"}],
            "retrieved": "2026-11-29",
            "note": "no review recommendation",
        },
        "evidence": {
            "level": "live",
            "date": "2026-11-29",
            "cli_version": "1.2.3",
            "fixture": "double-plus-two-v1",
            "model": None,
            "effort": "high",
            "hit_target": True,
        },
    }
    base.update(overrides)
    return base


def skill_entry(registry: dict | None) -> SkillEntry:
    return SkillEntry(
        name="demo",
        category="development-workflows",
        description="Use when testing.",
        version="0.1.0",
        tags=(),
        rel_dir="skills/development-workflows/demo",
        rel_skill_md="skills/development-workflows/demo/SKILL.md",
        resources=(),
        has_python=True,
        has_node_tests=False,
        backend_registry=registry,
    )


class BackendSectionTests(unittest.TestCase):
    def test_skill_without_registry_gets_no_table(self) -> None:
        self.assertNotIn("后端能力表", skill_detail(skill_entry(None), "zh"))
        self.assertNotIn("Backend capability table", skill_detail(skill_entry(None), "en"))

    def test_skill_with_registry_gets_one_table_per_language(self) -> None:
        registry = {"records": [record()], "definitions": {}}
        zh = skill_detail(skill_entry(registry), "zh")
        en = skill_detail(skill_entry(registry), "en")
        self.assertEqual(zh.count("## 后端能力表"), 1)
        self.assertEqual(en.count("## Backend capability table"), 1)
        self.assertLess(zh.index("## 后端能力表"), zh.index("## 验证方式"))

    def test_row_renders_static_fields_and_escapes_for_vitepress(self) -> None:
        help_only = record(
            name="beta",
            display_name="Beta",
            executable="beta",
            aliases=[],
            unsupported="needs a TTY",
            structured_output="prompt-constrained",
            defaults={"model": "m-1", "effort": None, "sources": [], "retrieved": "2026-11-28"},
            evidence={"level": "help-only", "reason": "not logged in <401> | quota"},
        )
        definitions = {
            "availability": {"installed": {"zh": "找到可执行文件", "en": "executable found"}},
            "evidence": {"live": {"zh": "真实运行", "en": "real run"}},
        }
        lines = backend_section([record(), help_only], definitions, "en")
        alpha, beta = lines[6], lines[7]
        self.assertIn("**Alpha CLI** `alpha`<br>alias `a1`<br>executable `alpha-cli`", alpha)
        self.assertIn("`native-schema`<br>answer via `stdout`", alpha)
        self.assertIn("· no sandbox \\| shared<br>· logs under &lt;home&gt;, see `x <id>`", alpha)
        self.assertIn("model CLI default<br>effort `high` (choices: low, high)", alpha)
        self.assertIn("retrieved 2026-11-29: [example.com/docs/models](https://example.com/docs/models/)", alpha)
        self.assertIn("note: no review recommendation", alpha)
        self.assertIn("`live` · 2026-11-29<br>CLI `1.2.3` · fixture `double-plus-two-v1`", alpha)
        self.assertIn("model CLI default · effort `high`<br>hit the target line", alpha)
        self.assertIn("unsupported: needs a TTY", beta)
        self.assertIn("model `m-1`<br>effort not applied", beta)
        self.assertIn("retrieved 2026-11-28: none", beta)
        self.assertIn("`help-only`<br>reason: not logged in &lt;401&gt; \\| quota", beta)
        self.assertEqual(beta.count(" | "), 4, beta)
        self.assertIn("### Availability (probed at runtime by `backends`)", lines)
        self.assertIn("- `installed`: executable found", lines)
        self.assertIn("- `live`: real run", lines)
        zh = backend_section([record()], definitions, "zh")
        self.assertIn("- `installed`：找到可执行文件", zh)
        self.assertNotIn("availability", "\n".join(lines[4:8]).lower())

    def test_registry_loader_is_generic(self) -> None:
        with TemporaryDirectory() as raw:
            skill_dir = Path(raw) / "demo"
            self.assertIsNone(load_backend_registry(skill_dir))
            package = skill_dir / "scripts" / "backends"
            package.mkdir(parents=True)
            (package / "__init__.py").write_text(
                "def records():\n    return [{'name': 'alpha', 'note': '中文'}]\n\n\n"
                "def definitions():\n    return {}\n",
                encoding="utf-8",
            )
            self.assertEqual(
                load_backend_registry(skill_dir),
                {"records": [{"name": "alpha", "note": "中文"}], "definitions": {}},
            )


class CrossReviewBackendPagesTests(unittest.TestCase):
    """After docs-sync, both language pages carry the table rendered from ``backends --json``."""

    @classmethod
    def setUpClass(cls) -> None:
        with TemporaryDirectory() as empty:
            # An empty PATH and cwd: no real reviewer CLI is found or probed.
            env = {**os.environ, "PATH": empty, "NoDefaultCurrentDirectoryInExePath": "1"}
            result = subprocess.run(
                [sys.executable, str(CROSS_REVIEW / "scripts" / "review.py"), "backends", "--json"],
                cwd=empty,
                env=env,
                capture_output=True,
                encoding="utf-8",
                check=True,
            )
            text = subprocess.run(
                [sys.executable, str(CROSS_REVIEW / "scripts" / "review.py"), "backends"],
                cwd=empty,
                env=env,
                capture_output=True,
                encoding="utf-8",
                check=True,
            ).stdout
        cls.rows = json.loads(result.stdout)
        cls.text = text
        cls.registry = load_backend_registry(CROSS_REVIEW)

    def test_backends_json_static_fields_equal_the_records_the_generator_reads(self) -> None:
        records = self.registry["records"]
        self.assertEqual([row["name"] for row in self.rows], [item["name"] for item in records])
        for row, item in zip(self.rows, records):
            self.assertEqual(row["availability"], "not-installed", row["name"])
            for key in STATIC_FIELDS:
                self.assertEqual(row[key], item.get(key), f"{row['name']}.{key}")

    def test_both_language_pages_match_backends_json(self) -> None:
        static_rows = [{key: row[key] for key in STATIC_FIELDS} for row in self.rows]
        definitions = self.registry["definitions"]
        pages = {
            "zh": DOCS_DIR / "skills" / "development-workflows" / "cross-review.md",
            "en": DOCS_DIR / "en" / "skills" / "development-workflows" / "cross-review.md",
        }
        for lang, page in pages.items():
            expected = "\n".join(backend_section(static_rows, definitions, lang))
            self.assertIn(expected, page.read_text(encoding="utf-8"), f"{lang} page is stale; run just docs-sync")

    def test_backends_prints_the_same_definitions_as_the_docs(self) -> None:
        definitions = self.registry["definitions"]
        for group in ("availability", "evidence"):
            for name, text in definitions[group].items():
                self.assertIn(f"{name} = {text['zh']}", self.text)
        for level in ("live", "help-only", "none"):
            self.assertIn(level, definitions["evidence"])
        for state in ("not-installed", "installed", "unsupported"):
            self.assertIn(state, definitions["availability"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
