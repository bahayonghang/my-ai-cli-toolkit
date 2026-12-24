#!/usr/bin/env python3
"""Tests for the committed catalog assets and the design_catalog.py CLI."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
CATALOG = SKILL_ROOT / "assets" / "catalog"
CLI = SKILL_ROOT / "scripts" / "design_catalog.py"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(CLI), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class CatalogAssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = json.loads((CATALOG / "index.json").read_text(encoding="utf-8"))

    def test_counts(self) -> None:
        entries = self.index["entries"]
        self.assertEqual(len(entries), 207)
        self.assertEqual(sum(e["kind"] == "brand" for e in entries), 84)
        self.assertEqual(sum(e["kind"] == "style" for e in entries), 72)
        self.assertEqual(sum(e["kind"] == "theme" for e in entries), 50)
        self.assertEqual(sum(e["kind"] == "scene" for e in entries), 1)
        self.assertEqual(len(self.index["categories"]), 23)
        self.assertEqual(self.index["categories"][-1]["id"], "scene-analytics")
        self.assertEqual(entries[-1]["id"], "scene:bi")

    def test_every_entry_has_file_and_known_category(self) -> None:
        categories = {c["id"] for c in self.index["categories"]}
        ids = set()
        for entry in self.index["entries"]:
            self.assertNotIn(entry["id"], ids)
            ids.add(entry["id"])
            self.assertIn(entry["category"], categories, entry["id"])
            self.assertTrue((CATALOG / entry["path"]).is_file(), entry["id"])
            self.assertTrue(entry["description"], entry["id"])
        used = {e["category"] for e in self.index["entries"]}
        self.assertEqual(used, categories)

    def test_style_entries_carry_style_sections_only(self) -> None:
        for path in sorted((CATALOG / "styles").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            self.assertIn("## Accessibility", text, path.name)
            self.assertIn("### Do", text, path.name)
            self.assertNotIn("Guideline Authoring Workflow", text, path.name)
            self.assertNotIn("TYPEUI_SH_MANAGED", text, path.name)

    def test_assets_are_normalized(self) -> None:
        for path in CATALOG.rglob("*"):
            if not path.is_file():
                continue
            data = path.read_bytes()
            self.assertNotIn(b"\r", data, path.name)
            for line in data.decode("utf-8").split("\n"):
                self.assertEqual(line, line.rstrip(), path.name)

    def test_no_asset_is_named_skill_md(self) -> None:
        self.assertEqual(list(CATALOG.rglob("SKILL.md")), [])

    def test_airy_glass_matches_first_party_source(self) -> None:
        entry = next(
            item for item in self.index["entries"] if item["id"] == "style:airy-glass"
        )
        self.assertEqual(entry["name"], "轻盈毛玻璃")
        self.assertEqual(entry["category"], "style-tactile-depth")
        self.assertEqual(entry["source"], "first-party")
        self.assertNotIn("first-party", self.index["sources"])
        style_slugs = [
            item["slug"] for item in self.index["entries"] if item["kind"] == "style"
        ]
        self.assertEqual(style_slugs, sorted(style_slugs))
        self.assertLess(style_slugs.index("agentic"), style_slugs.index("airy-glass"))
        styles = CATALOG / "styles" / "airy-glass.md"
        source = CATALOG / "first-party" / "airy-glass.md"
        self.assertEqual(styles.read_bytes(), source.read_bytes())
        text = styles.read_text(encoding="utf-8")
        self.assertIn("### Do", text)
        self.assertNotIn("## Components", text)
        self.assertNotIn("\u2014", text)
        config = json.loads((CATALOG / "categories.json").read_text(encoding="utf-8"))
        slugs = [slug for names in config["style"].values() for slug in names]
        self.assertNotIn("airy-glass", slugs)

    def test_scene_bi_matches_first_party_source(self) -> None:
        entry = next(item for item in self.index["entries"] if item["id"] == "scene:bi")
        self.assertEqual(entry["kind"], "scene")
        self.assertEqual(entry["name"], "企业级 BI 工作台")
        self.assertEqual(entry["category"], "scene-analytics")
        self.assertEqual(entry["format"], "legacy")
        self.assertEqual(entry["path"], "scenes/analytics/bi.md")
        self.assertEqual(entry["source"], "first-party")
        self.assertEqual(entry["upstream_path"], "assets/catalog/first-party/bi.md")
        self.assertIn("BI", entry["description"])
        self.assertIn("经营分析", entry["description"])
        self.assertIn("数据看板", entry["description"])
        self.assertNotIn("first-party", self.index["sources"])
        scene = (CATALOG / "scenes" / "analytics" / "bi.md").read_bytes()
        source = (CATALOG / "first-party" / "bi.md").read_bytes()
        self.assertEqual(scene, source)
        text = scene.decode("utf-8")
        self.assertTrue(text.startswith("# 企业级 B 端 Web 工作台 UI/UX 设计规范\n"))
        self.assertIn("## 4. 视觉设计系统（Visual Design System）", text)
        self.assertFalse(text.startswith("---\n"))
        config = json.loads((CATALOG / "categories.json").read_text(encoding="utf-8"))
        slugs = [slug for names in config["style"].values() for slug in names]
        self.assertNotIn("bi", slugs)
        category = next(
            item for item in self.index["categories"] if item["id"] == "scene-analytics"
        )
        self.assertEqual(
            category,
            {
                "id": "scene-analytics",
                "kind": "scene",
                "en": "Analytics and BI",
                "zh": "分析与 BI",
                "order": 23,
            },
        )

    def test_scandinavian_preview_loads_its_bundled_print_plates(self) -> None:
        preview = SKILL_ROOT / "assets" / "reference" / "scandinavian"
        html = (preview / "index.html").read_text(encoding="utf-8")
        sources = re.findall(r'<img\b[^>]*\bsrc="([^"]+)"', html)
        self.assertEqual(len(sources), 2)
        for source in sources:
            data = (preview / source).read_bytes()
            self.assertTrue(data.startswith(b"\x89PNG\r\n\x1a\n"), source)

    def test_licenses_present(self) -> None:
        for source in self.index["sources"].values():
            self.assertEqual(source["license"], "MIT")
            self.assertTrue((CATALOG / source["license_file"]).is_file())
            self.assertTrue(source["commit"])


class ThemeAssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.index = json.loads((CATALOG / "index.json").read_text(encoding="utf-8"))
        cls.themes = [e for e in cls.index["entries"] if e["kind"] == "theme"]

    def test_theme_files_and_fields(self) -> None:
        self.assertEqual(len(list((CATALOG / "themes").glob("*.md"))), 50)
        source = self.index["sources"]["hallmark"]
        self.assertEqual(source["commit"], "8f6969f8922caabde9de1784959eae11ddf68073")
        self.assertTrue((CATALOG / "LICENSES" / "hallmark.LICENSE").is_file())
        prefix = (
            f"https://raw.githubusercontent.com/Nutlope/hallmark/{source['commit']}/"
        )
        for entry in self.themes:
            self.assertEqual(entry["format"], "theme", entry["id"])
            self.assertEqual(entry["source"], "hallmark", entry["id"])
            self.assertTrue(entry["category"].startswith("theme-"), entry["id"])
            for key in ("genre", "paper", "display", "accent", "material", "keywords"):
                self.assertIn(key, entry["theme"], entry["id"])
            self.assertTrue(entry["preview_url"].startswith(prefix), entry["id"])

    def test_theme_references_resolve_inside_the_skill(self) -> None:
        references = SKILL_ROOT / "references"
        for path in sorted((CATALOG / "themes").glob("*.md")):
            text = path.read_text(encoding="utf-8")
            for name in ("layout.md", "craft.md", "imagery.md", "gates.md", "flow.md"):
                self.assertNotIn(name, text, path.name)
            for ref in re.findall(r"\b([a-z][a-z-]*\.md)\b", text):
                self.assertIn(
                    ref,
                    {"texture.md", "anti-slop.md", "design-system-core.md"},
                    path.name,
                )
            for ref in re.findall(r"references/([a-z-]+\.md)", text):
                if ref != "anti-slop.md":  # written by the anti-slop subtask
                    self.assertTrue((references / ref).is_file(), f"{path.name}: {ref}")
            self.assertIn("oklch(", text, path.name)
            for heading in (
                "## Overview",
                "## Colors",
                "## Typography",
                "## Layout",
                "## Elevation & Depth",
                "## Components",
                "## Do's and Don'ts",
                "## Known Gaps",
            ):
                self.assertIn(heading, text, path.name)

    def test_dedup_overlay_covers_every_theme(self) -> None:
        dedup = json.loads(
            (CATALOG / "overlays" / "dedup.json").read_text(encoding="utf-8")
        )["verdicts"]
        self.assertEqual(sorted(dedup), sorted(e["slug"] for e in self.themes))
        by_id = {e["id"]: e for e in self.index["entries"]}
        for slug, item in dedup.items():
            self.assertIn(item["verdict"], {"supersede", "cluster", "distinct"}, slug)
            self.assertGreaterEqual(len(item["reason"]), 12, slug)
            if item["verdict"] == "supersede":
                self.assertEqual(
                    by_id[item["target"]]["superseded_by"], f"theme:{slug}"
                )
        self.assertEqual(by_id["style:riso"]["superseded_by"], "theme:riso")


class CliTests(unittest.TestCase):
    def test_list_text_groups_by_category(self) -> None:
        result = run("list")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            sum(line.startswith("## ") for line in result.stdout.splitlines()), 23
        )
        self.assertIn("AI 与大模型平台", result.stdout)
        self.assertIn("brand:linear.app", result.stdout)
        self.assertIn(
            "206 entries (84 brand, 71 style, 50 theme, 1 scene)", result.stdout
        )
        self.assertNotIn("style:riso", result.stdout)
        self.assertIn("theme:riso", result.stdout)
        self.assertIn("分析与 BI / Analytics and BI", result.stdout)
        self.assertIn("scene:bi", result.stdout)

    def test_list_json_filters(self) -> None:
        result = run("list", "--kind", "brand", "--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        items = json.loads(result.stdout)
        self.assertEqual(len(items), 84)
        for key in (
            "id",
            "kind",
            "slug",
            "name",
            "category",
            "category_zh",
            "description",
            "source",
        ):
            self.assertIn(key, items[0])
        result = run("list", "--category", "style-tech-dark", "--format", "json")
        self.assertEqual(len(json.loads(result.stdout)), 8)
        scene = run("list", "--kind", "scene", "--format", "json")
        self.assertEqual(scene.returncode, 0, scene.stderr)
        self.assertEqual(
            [item["id"] for item in json.loads(scene.stdout)], ["scene:bi"]
        )

    def test_list_kind_theme_and_all(self) -> None:
        themes = run("list", "--kind", "theme", "--format", "json")
        self.assertEqual(themes.returncode, 0, themes.stderr)
        self.assertEqual(len(json.loads(themes.stdout)), 50)
        styles = json.loads(run("list", "--kind", "style", "--format", "json").stdout)
        self.assertEqual(len(styles), 71)
        self.assertIn("style:scandinavian", [item["id"] for item in styles])
        self.assertIn("style:ink-paper", [item["id"] for item in styles])
        self.assertIn("style:native-glass", [item["id"] for item in styles])
        self.assertIn("style:air-bloom", [item["id"] for item in styles])
        self.assertNotIn("style:riso", [item["id"] for item in styles])
        everything = run("list", "--all")
        self.assertIn("207 entries (84 brand, 72 style, 50 theme, 1 scene)", everything.stdout)
        line = next(
            row
            for row in everything.stdout.splitlines()
            if row.startswith("- style:riso ")
        )
        self.assertTrue(line.endswith("[superseded \u2192 theme:riso]"), line)
        hidden = run("search", "risograph", "--kind", "style")
        self.assertEqual(hidden.returncode, 1)
        shown = run("search", "risograph", "--kind", "style", "--all")
        self.assertIn("style:riso", shown.stdout)

    def test_search_covers_theme_keywords_and_material(self) -> None:
        self.assertIn("theme:riso", run("search", "small press").stdout)
        self.assertIn("theme:riso", run("search", "fluorescent pink drum").stdout)
        self.assertIn(
            "theme:terminal", run("search", "Martian Mono", "--kind", "theme").stdout
        )

    def test_show_superseded_prints_notice(self) -> None:
        result = run("show", "style:riso")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("superseded by theme:riso", result.stderr)
        self.assertTrue(result.stdout.startswith("---\n"))
        self.assertEqual(run("show", "riso").returncode, 2)
        self.assertEqual(run("show", "theme:riso").stderr, "")

    def test_list_unknown_category(self) -> None:
        self.assertEqual(run("list", "--category", "nope").returncode, 2)

    def test_search(self) -> None:
        result = run("search", "linear")
        self.assertEqual(result.returncode, 0)
        self.assertIn("brand:linear.app", result.stdout)
        self.assertIn("style:minimal", run("search", "minimal").stdout)
        self.assertIn("style:minimal", run("search", "极简").stdout)
        self.assertIn("style:airy-glass", run("search", "轻盈毛玻璃").stdout)
        self.assertIn("style:airy-glass", run("search", "airy-glass").stdout)
        for word in ("BI", "经营分析", "数据看板"):
            found = run("search", word)
            self.assertEqual(found.returncode, 0, found.stderr)
            self.assertIn("scene:bi", found.stdout, word)
        self.assertEqual(run("search", "zzzz-no-match").returncode, 1)

    def test_scandinavian_can_be_discovered_by_each_local_name(self) -> None:
        for term in ("北欧", "斯堪的纳维亚", "Nordic", "Scandinavian"):
            with self.subTest(term=term):
                found = run("search", term, "--kind", "style", "--format", "json")
                self.assertEqual(found.returncode, 0, found.stderr)
                ids = [item["id"] for item in json.loads(found.stdout)]
                self.assertIn("style:scandinavian", ids)

    def test_show_and_ambiguity(self) -> None:
        brand = run("show", "brand:claude")
        style = run("show", "style:claude")
        self.assertEqual(brand.returncode, 0)
        self.assertNotEqual(brand.stdout, style.stdout)
        ambiguous = run("show", "claude")
        self.assertEqual(ambiguous.returncode, 2)
        self.assertIn("brand:claude", ambiguous.stderr)
        self.assertIn("style:claude", ambiguous.stderr)
        self.assertEqual(run("show", "linear.app").returncode, 0)
        self.assertEqual(run("show", "brand:nope").returncode, 2)
        shown = run("show", "scene:bi")
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertTrue(
            shown.stdout.startswith("# 企业级 B 端 Web 工作台 UI/UX 设计规范\n")
        )
        self.assertIn("## 4. 视觉设计系统（Visual Design System）", shown.stdout)


class ApplyTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_apply_writes_design_md_with_provenance(self) -> None:
        result = run("apply", "brand:vercel", "--root", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        data = (self.root / "DESIGN.md").read_bytes()
        self.assertNotIn(b"\r", data)
        text = data.decode("utf-8")
        self.assertTrue(text.startswith("---\n"))
        closing = text.index("\n---\n", 4) + len("\n---\n")
        self.assertTrue(
            text[closing:].startswith("<!-- design-atlas: entry=brand:vercel;")
        )
        self.assertIn("license=MIT", text[closing : closing + 300])

    def test_apply_first_party_provenance_is_not_an_upstream_repo(self) -> None:
        result = run("apply", "style:airy-glass", "--root", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.root / "DESIGN.md").read_text(encoding="utf-8")
        comment = next(
            line for line in text.splitlines() if line.startswith("<!-- design-atlas:")
        )
        self.assertEqual(
            comment,
            "<!-- design-atlas: entry=style:airy-glass; source=first-party; license=MIT -->",
        )
        self.assertNotIn("awesome-design-md", comment)
        self.assertNotIn("awesome-design-skills", comment)
        self.assertNotIn("github.com", comment)

    def test_scandinavian_show_and_explicit_replacement_preserve_sources(self) -> None:
        source = (CATALOG / "first-party" / "scandinavian.md").read_bytes()
        self.assertEqual((CATALOG / "styles" / "scandinavian.md").read_bytes(), source)
        self.assertNotIn(b"## Components", source)
        shown = run("show", "style:scandinavian")
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertEqual(shown.stdout.encode("utf-8"), source)
        original = self.root / "DESIGN.md"
        original.write_bytes(b"# Original identity\n")
        args = ("apply", "style:scandinavian", "--root", str(self.root))
        self.assertEqual(run(*args).returncode, 3)
        self.assertEqual(original.read_bytes(), b"# Original identity\n")
        self.assertEqual(run(*args, "--force").returncode, 0)
        backup, = self.root.glob("DESIGN.md.bak-*")
        self.assertEqual(backup.read_bytes(), b"# Original identity\n")
        self.assertIn(b"entry=style:scandinavian; source=first-party; license=MIT", original.read_bytes())

    def test_apply_theme_writes_hallmark_provenance(self) -> None:
        result = run("apply", "theme:riso", "--root", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.root / "DESIGN.md").read_text(encoding="utf-8")
        closing = text.index("\n---\n", 4) + len("\n---\n")
        comment = text[closing:].splitlines()[0]
        self.assertTrue(
            comment.startswith("<!-- design-atlas: entry=theme:riso;"), comment
        )
        self.assertIn("hallmark@8f6969f", comment)
        self.assertIn("license=MIT", comment)
        self.assertIn('primary: "oklch(68% 0.235 356)"', text[:closing])
        self.assertIn("x-theme:", text[:closing])
        for heading in ("## Overview", "## Colors", "## Typography", "## Known Gaps"):
            self.assertIn(heading, text)

    def test_apply_superseded_style_still_works(self) -> None:
        result = run("apply", "style:riso", "--root", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("superseded by theme:riso", result.stderr)
        self.assertIn(
            "entry=style:riso", (self.root / "DESIGN.md").read_text(encoding="utf-8")
        )

    def test_apply_legacy_entry_puts_comment_first(self) -> None:
        self.assertEqual(
            run("apply", "brand:kraken", "--root", str(self.root)).returncode, 0
        )
        text = (self.root / "DESIGN.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("<!-- design-atlas: entry=brand:kraken;"))

    def test_apply_refuses_existing_file_without_force(self) -> None:
        existing = self.root / "design.md"
        existing.write_bytes(b"mine\n")
        result = run("apply", "style:minimal", "--root", str(self.root))
        self.assertEqual(result.returncode, 3)
        self.assertIn("--force", result.stderr)
        self.assertEqual([p.name for p in self.root.iterdir()], ["design.md"])
        self.assertEqual(existing.read_bytes(), b"mine\n")

    def test_apply_force_backs_up(self) -> None:
        (self.root / "design.md").write_bytes(b"mine\n")
        result = run("apply", "style:minimal", "--root", str(self.root), "--force")
        self.assertEqual(result.returncode, 0, result.stderr)
        backups = [p for p in self.root.iterdir() if ".bak-" in p.name]
        self.assertEqual(len(backups), 1)
        self.assertEqual(backups[0].read_bytes(), b"mine\n")
        self.assertIn(
            "entry=style:minimal", (self.root / "DESIGN.md").read_text(encoding="utf-8")
        )

    def test_apply_scene_bi_writes_first_party_provenance(self) -> None:
        result = run("apply", "scene:bi", "--root", str(self.root))
        self.assertEqual(result.returncode, 0, result.stderr)
        text = (self.root / "DESIGN.md").read_text(encoding="utf-8")
        self.assertTrue(
            text.startswith(
                "<!-- design-atlas: entry=scene:bi; source=first-party; license=MIT -->\n"
                "# 企业级 B 端 Web 工作台 UI/UX 设计规范\n"
            )
        )
        self.assertNotIn("github.com", text.splitlines()[0])
        self.assertNotIn("awesome-design", text.splitlines()[0])

    def test_apply_scene_bi_refuses_without_force_and_backs_up_with_force(self) -> None:
        existing = self.root / "design.md"
        existing.write_bytes(b"mine\n")
        refused = run("apply", "scene:bi", "--root", str(self.root))
        self.assertEqual(refused.returncode, 3)
        self.assertIn("--force", refused.stderr)
        self.assertEqual(existing.read_bytes(), b"mine\n")
        self.assertEqual([path.name for path in self.root.iterdir()], ["design.md"])
        forced = run("apply", "scene:bi", "--root", str(self.root), "--force")
        self.assertEqual(forced.returncode, 0, forced.stderr)
        backups = [path for path in self.root.iterdir() if ".bak-" in path.name]
        self.assertEqual(len(backups), 1)
        self.assertRegex(backups[0].name, r"^design\.md\.bak-\d{8}-\d{6}$")
        self.assertEqual(backups[0].read_bytes(), b"mine\n")
        written = (self.root / "DESIGN.md").read_text(encoding="utf-8")
        self.assertIn("source=first-party", written)
        self.assertIn("# 企业级 B 端 Web 工作台 UI/UX 设计规范", written)

    def test_apply_bad_root(self) -> None:
        self.assertEqual(
            run(
                "apply", "style:minimal", "--root", str(self.root / "missing")
            ).returncode,
            2,
        )


class SkillReferenceTests(unittest.TestCase):
    def test_every_reference_file_is_listed_in_skill_md(self) -> None:
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        match = re.search(
            r"^## References\n(?P<body>.*?)(?=^## |\Z)",
            skill,
            re.M | re.S,
        )
        self.assertIsNotNone(match, "SKILL.md is missing a References section")
        assert match is not None
        listed = set(re.findall(r"`references/([a-z0-9-]+\.md)`", match.group("body")))
        on_disk = {path.name for path in (SKILL_ROOT / "references").glob("*.md")}
        self.assertEqual(sorted(on_disk - listed), [])
        self.assertEqual(sorted(listed - on_disk), [])


if __name__ == "__main__":
    unittest.main()
