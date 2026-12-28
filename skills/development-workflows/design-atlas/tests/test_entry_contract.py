"""Public entry, its task routes and the single current release pin."""

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / "SKILL.md").read_text(encoding="utf-8")
INTERFACE = (ROOT / "agents/interface.yaml").read_text(encoding="utf-8")


class EntryContractTests(unittest.TestCase):
    def test_current_release(self):
        self.assertRegex(SKILL, r"(?m)^version: 1\.0\.0$")

    def test_archive_focus_is_visible_before_platform_details(self):
        build = SKILL.split("### Build and contract", 1)[1].split("### Restyle", 1)[0]
        self.assertRegex(build, r"归档.*聚焦.*相邻行")
        guide = (ROOT / "references/implementation.md").read_text(encoding="utf-8")
        preflight = guide.split("## Apply a seed palette", 1)[0]
        self.assertIn("archive", preflight)
        self.assertIn("Undo", preflight)
        self.assertIn("selected", preflight)

    def test_diagnosis_and_deck_boundaries_are_visible_before_opening_the_skill(self):
        # These are the public discovery surfaces. Reading Scope is already
        # a false activation for a presentation-only request.
        description = json.loads(re.search(r"^description: (.+)$", SKILL, re.M)[1])
        # Both generated catalog summaries use just the first sentence.
        for intent in ("diagnos", "audit", "build", "restyle"):
            self.assertIn(intent, description.split(".", 1)[0].lower())
        for field, summary in (("description", description), ("interface", INTERFACE)):
            with self.subTest(field=field):
                for term in ("submenu", "switch", "streaming", "chat", "cancel", "slides"):
                    self.assertIn(term, summary.lower())
                self.assertRegex(summary.lower(), r"(?:exclude|skip|do not use)[^.\n]*slides")
        for term in ("子菜单", "开关", "会话", "取消", "幻灯片"):
            self.assertIn(term, description)

    def test_discovery_includes_task_led_sites_before_style_selection(self):
        description = json.loads(re.search(r"^description: (.+)$", SKILL, re.M)[1])
        for term in ("website", "first action", "网站", "首屏"):
            self.assertIn(term, description)
        self.assertRegex(INTERFACE, r"For new pages, [^.]*alternative")
        for term in ("first action", "content", "alternative"):
            self.assertIn(term, INTERFACE.lower())

    def test_review_is_visible_before_reading_the_guide(self):
        description = re.search(r"^description: (.+)$", SKILL, re.M)[1]
        self.assertRegex(description, r"\breview\b")
        self.assertIn("独立复核", description)
        self.assertIn("independent review", INTERFACE.lower())

    def test_prose_exclusion_does_not_require_an_external_skill(self):
        for page in (SKILL, (ROOT / "README.md").read_text(encoding="utf-8")):
            self.assertNotIn("`write`", page)

    def test_name_only_hosts_have_a_portable_preselection_rule(self):
        path = "references/project-routing.md"
        self.assertIn(f"]({path})", (ROOT / "README.md").read_text(encoding="utf-8"))
        rule = (ROOT / path).read_text(encoding="utf-8")
        self.assertIn("design-atlas", rule)
        self.assertIn("read-only", rule)
        self.assertIn("website", rule)
        self.assertIn("first action", rule)
        self.assertRegex(rule, r"(?i)\b(?:skip|exclude|do not)[^.]*slides")
        cases = json.loads((ROOT / "evals/trigger_cases.json").read_text(encoding="utf-8"))
        for bucket in ("should_trigger", "should_not_trigger", "near_neighbor"):
            for item in cases[bucket]:
                self.assertNotIn(item["text"], rule)

    def test_one_entry_routes_actions_without_loading_the_library(self):
        self.assertEqual(list(ROOT.rglob("SKILL.md")), [ROOT / "SKILL.md"])
        self.assertRegex(SKILL, r"(?m)^name: design-atlas$")
        description = re.search(r'^description: "([^"<>]+)"$', SKILL, re.M)[1]
        self.assertLess(len(description), 1020)
        self.assertLess(len(SKILL.split("---\n", 2)[2]), 12000)
        self.assertEqual(INTERFACE.splitlines()[0], "interface:")
        self.assertEqual(len(INTERFACE.splitlines()), 4)
        fields = re.findall(r'^  (\w+): "([^"\n]+)"$', INTERFACE, re.M)
        self.assertEqual([key for key, _ in fields], ["display_name", "short_description", "default_prompt"])
        self.assertEqual(fields[0][1], "Design Atlas")
        self.assertIn("206 designs", fields[1][1])
        self.assertIn("207 with superseded style:riso", SKILL)
        prompt = fields[2][1]
        self.assertLess(len(prompt), 1024)
        self.assertIn("$design-atlas", prompt)
        self.assertIn("references/problem-index.md", prompt)
        self.assertNotRegex(INTERFACE, r"\b(?:203|204|205|v1\.0\.0|0\.20\.0)\b")
        for text in (description, prompt):
            for intent in ("product UI", "read-only", "audit", "build", "restyle",
                           "design contract", "palette", "preview", "slides", "video", "backend"):
                with self.subTest(intent=intent):
                    self.assertIn(intent.lower(), text.lower())
        for cue in ("menu", "states", "streaming", "mixed", "glass", "brand color",
                    "read-only color audit", "菜单", "保存状态", "流式", "混排", "毛玻璃",
                    "品牌配色", "只读配色体检", "新建", "改稿", "诊断"):
            self.assertIn(cue, description)
        self.assertNotIn("When signals reports tauri and native window backdrop is requested", prompt)

    def test_historical_bilingual_intents_remain_reachable(self):
        for old_intent in (
            "206", "71 styles", "纸墨", "Flexoki", "GPUI", "Scandinavian", "北欧",
            "轻盈毛玻璃", "BI", "DESIGN.md", "AI slop", "去 AI 模板味", "native-glass",
            "Mica", "Acrylic", "HyperGlass", "Tauri", "Swift/AppKit", "设置页",
            "init/validate DESIGN.md", "校验 DESIGN.md", "脚手架", "漂移检查",
            "4px Gestalt spacing", "4px 格式塔间距", "微调前先查间距",
            "information hierarchy", "surface tiers", "focal budget", "信息层级", "KPI 卡",
            "工作台层次", "workbench sidebar", "translucent rail", "工作台侧边栏", "毛玻璃侧栏",
            "motion libraries", "micro-interactions", "动效组件库", "微交互", "air-bloom",
            "柔雾渐变", "soft-mist gradients", "typography", "modular scale", "字体排版",
            "模数比例", "混排防孤字", "NSH", "Native Shell", "translucent contrast",
            "半透明最差对比度", "桌面反 Web 惯性", "窄接口封装",
        ):
            with self.subTest(legacy=old_intent):
                self.assertIn(old_intent.casefold(), SKILL.casefold())

    def test_question_index_links_to_shipped_guides(self):
        self.assertIn("`references/problem-index.md`", SKILL)
        path = ROOT / "references/problem-index.md"
        index = path.read_text(encoding="utf-8")
        routes = {
            "Motion": "motion-libraries.md",
            "Interaction": "craft-polish.md",
            "Components": "design-system-core.md",
            "Typography and layout": "typography-system.md",
            "Visual effects": "desktop-materials.md",
        }
        for heading, owner in routes.items():
            with self.subTest(topic=heading):
                section = index.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0]
                self.assertIn(f"]({owner}", section)
        for name in ("sidebar-architecture.md", "information-hierarchy.md", "spacing-gestalt.md"):
            self.assertIn(f"]({name}", index)
        for url in re.findall(r"\]\(([^)]+)\)", index):
            target, _, anchor = url.partition("#")
            doc = (path.parent / target).resolve() if target else path
            self.assertTrue(doc.is_relative_to(ROOT) and doc.is_file(), url)
            if anchor:
                headings = re.findall(r"^#+ (.+)$", doc.read_text(encoding="utf-8"), re.M)
                self.assertIn(anchor, {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                                       for h in headings}, url)

    def test_evals_are_append_only_and_unique_by_ticket_and_scenario(self):
        cases = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
        previous = json.dumps(cases[:202], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        self.assertEqual(hashlib.sha256(previous.encode("utf-8")).hexdigest(),
                         "f1329cc5c4783589db41399658690eb354082cdca60735be5ed8c23df1e97e3c")
        baseline = json.dumps(cases[:198], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        self.assertEqual(hashlib.sha256(baseline.encode("utf-8")).hexdigest(),
                         "8eebaf5dcbf075212a344aa18e553ec93663bccbf1ae87fd6bee26e46b19cd5d")
        canonical = json.dumps(cases[:166], sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        self.assertEqual(hashlib.sha256(canonical.encode("utf-8")).hexdigest(),
                         "af28c5df87d2e22e48de8b24e9f48ad5f9bf275adedae288a88aaabd0a2a4c38")
        self.assertEqual([c["id"] for c in cases], list(range(1, len(cases) + 1)))
        scenarios = set()
        for case in cases[166:]:
            match = re.match(r"\[#([1-9]\d*):([a-z0-9]+(?:-[a-z0-9]+)*)\] \S", case["expected_output"])
            self.assertIsNotNone(match, case["id"])
            self.assertNotIn(match.groups(), scenarios, case["id"])
            scenarios.add(match.groups())
        self.assertIn(("192", "submenu-diagnosis"), scenarios)
        self.assertIn(("192", "near-clone"), scenarios)
        self.assertIn(("207", "support-references"), scenarios)
        self.assertIn(("207", "garden-theme"), scenarios)

    def test_system_lookup_is_distinct_from_catalog_lookup_before_opening_data(self):
        description = json.loads(re.search(r"^description: (.+)$", SKILL, re.M)[1])
        self.assertIn("design systems", description.split(".", 1)[0].lower())
        self.assertIn("设计规范", description)
        self.assertIn("systems", INTERFACE)
        self.assertIn("theme:garden", SKILL)
        self.assertIn("references/systems.md", SKILL)
        tasks = json.loads((ROOT / "tests/fixtures/entry-tasks.json").read_text(encoding="utf-8"))
        self.assertIn("systems", tasks["routes"]["systems"]["after"])
        self.assertNotIn("systems", tasks["routes"]["menu"]["after"])

    def test_each_route_has_a_bilingual_task_and_replay_state(self):
        tasks = json.loads((ROOT / "tests/fixtures/entry-tasks.json").read_text(encoding="utf-8"))
        triggers = json.loads((ROOT / "evals/trigger_cases.json").read_text(encoding="utf-8"))
        pairs = {}
        for bucket in ("should_trigger", "should_not_trigger", "near_neighbor"):
            for item in triggers[bucket]:
                family, language = item["family"], item["lang"]
                with self.subTest(family=family, language=language):
                    self.assertNotIn(language, pairs.setdefault(family, set()))
                    pairs[family].add(language)
                    self.assertTrue(item["text"].strip())
                    self.assertEqual(bool(re.search("[一-龥]", item["text"])), language == "zh")
                    task = tasks["routes"][family]
                    self.assertIn(task["state"], tasks["states"])
                    self.assertEqual(task["route"] == "outside", bucket != "should_trigger")
                    for guide in task["after"]:
                        self.assertTrue((ROOT / "references" / f"{guide}.md").is_file(), guide)
        self.assertEqual(set(pairs), set(tasks["routes"]))
        for family, languages in pairs.items():
            self.assertEqual(languages, {"zh", "en"}, family)

    def test_artwork_and_exclusion_routes_stay_distinct_in_both_languages(self):
        tasks = json.loads((ROOT / "tests/fixtures/entry-tasks.json").read_text(encoding="utf-8"))
        report = json.loads((ROOT / "reports/trigger-eval.json").read_text(encoding="utf-8"))
        results = [row for bucket in report["results"].values() for row in bucket]
        groups = {
            "effects": ["effect-lookup"],
            "artwork": ["web-logo", "svg-art", "tech-art", "poster", "seed-art", "shader-art", "web-scene"],
            "internal edit": ["scene-edit"],
            "audit": ["container-audit"],
            "restyle": ["container-edit"],
            "build": ["icon-choice"],
            "outside": ["video", "video-export", "audio-logo", "general-model", "cinematic",
                        "game", "poster-slides", "paper-prompt"],
        }
        for route, families in groups.items():
            for family in families:
                with self.subTest(family=family):
                    task = tasks["routes"][family]
                    self.assertEqual(task["route"], route)
                    cases = [row for row in results if row["family"] == family]
                    self.assertEqual(len(cases), 2)
                    for row in cases:
                        self.assertEqual(row["predicted_trigger"], route != "outside")
                    if route in ("effects", "artwork"):
                        self.assertEqual(task["after"], ["effects"])
                    if route in ("outside", "audit", "restyle"):
                        self.assertNotIn("effects", task["after"])
        for public in (SKILL, INTERFACE):
            for cue in ("Kubai Icons", "references/effects.md", "standalone artwork", "interactive 3D"):
                self.assertIn(cue, public)
        self.assertIn("Kubai Icons", (ROOT / "references/design-system-core.md").read_text(encoding="utf-8"))

    def test_read_only_cli_preserves_non_glass_ranking_and_public_json(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            cli = [sys.executable, "-X", "utf8", "-B", str(ROOT / "scripts/design_catalog.py")]

            def snapshot():
                return {p.relative_to(root): p.read_bytes() if p.is_file() else None
                        for p in root.rglob("*")}

            def run(*args, code=0):
                initial = snapshot()
                result = subprocess.run([*cli, *args], cwd=root, capture_output=True, encoding="utf-8")
                self.assertEqual(result.returncode, code, result.stderr)
                self.assertEqual(snapshot(), initial)
                return result.stdout

            controls = (("经营分析 BI 看板", "0", ["scene:bi", "style:mono", "style:enterprise"]),
                        ("BI dashboard", "1", ["style:ant", "theme:console", "style:shadcn"]))
            for prompt, page, expected in controls:
                route = json.loads(run("route", "--prompt", prompt, "--reroll", page, "--format", "json"))
                self.assertEqual(set(route), {"confidence", "genre", "genre_hits", "reroll", "picks",
                                              "signals_used", "design_md"})
                self.assertEqual(route["reroll"], int(page))
                self.assertEqual([pick["id"] for pick in route["picks"]], expected)
                for pick in route["picks"]:
                    self.assertEqual(set(pick), {"id", "kind", "name", "score", "parts", "hits",
                                                 "cluster", "paper"})
                    self.assertEqual(set(pick["parts"]), {"kw", "genre", "scene", "palette", "deps"})

            (root / "design.md").write_bytes(b"# Keep this design\n")
            self.assertEqual(run("show", "airy-glass"), run("show", "style:airy-glass"))
            run("show", "style:riso")
            run("search", "no-entry-with-this-long-id", code=1)
            run("palette", "--seed", "#FFFFFF00", code=2)
            run("apply", "style:airy-glass", code=3)
            seed = json.loads(run("palette", "--seed", "#0D9488", "--format", "json"))
            self.assertEqual(set(seed), {"kind", "schema_version", "seed", "colors", "dark",
                                         "notes", "adjustments", "contrast"})
            self.assertEqual((seed["kind"], seed["schema_version"], seed["seed"]), ("seed", 1, "#0D9488"))

    def test_desktop_entry_uses_the_shared_material_and_version_owners(self):
        index = (ROOT / "references/problem-index.md").read_text(encoding="utf-8")
        self.assertIn("(desktop-materials.md#material-decision)", index)
        self.assertIn("(references/desktop-materials.md#material-decision)", SKILL)
        self.assertIn("scripts/materials.py", SKILL)
        desktop = next(line for line in SKILL.splitlines() if "scripts/materials.py" in line)
        for check in ("keyboard focus", "opaque fallback", "restore"):
            self.assertIn(check, desktop.lower())
        self.assertIn("references/implementation-nsh.md", SKILL)
        for entry in (SKILL, INTERFACE):
            self.assertNotRegex(entry, r"(?i)\bnsh[ @]+v?\d+\.\d+\.\d+")
