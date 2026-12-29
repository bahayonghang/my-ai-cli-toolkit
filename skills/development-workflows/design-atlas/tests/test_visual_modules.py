"""Exercise Visual contract v1 with the public CLI and #231 project trees."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _effect_cli import capture_text

SKILL = Path(__file__).resolve().parents[1]
CLI = SKILL / "scripts" / "design_catalog.py"
FIXTURES = SKILL / "tests" / "fixtures" / "visual-effects" / "modules"
MODULES = ("effects", "shaders", "scenes")
CHECK = "--check-visual-modules"


def snapshot(root):
    return {
        p.relative_to(root): hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
        for p in root.rglob("*")
    }


class VisualContractTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.main = self.root / "DESIGN.md"

    def cli(self, *args, code=0):
        result = capture_text(
            [sys.executable, "-X", "utf8", "-I", "-S", "-B", str(CLI), *args],
        )
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return result.stdout

    def validate(self, *args, code=0, text=False, check=True):
        before = snapshot(self.root)
        location = [] if "--design" in args else ["--root", str(self.root)]
        flags = [CHECK] if check else []
        output = self.cli("validate", *location, *flags, *args, "--format",
                          "text" if text else "json", code=code)
        self.assertEqual(snapshot(self.root), before)
        return output if text or code == 2 else json.loads(output)

    def fixture(self, name):
        shutil.copytree(FIXTURES / name, self.root, dirs_exist_ok=True)

    def test_new_and_incremental_projects_report_only_mounted_visual_records(self):
        self.cli("init", "--root", str(self.root), "--mode", "scratch", "--modules", "effects")
        single = self.validate()["visual_modules"]
        self.assertEqual(single["scope"], ["effects"])
        self.assertEqual((single["checked_modules"], single["records"]), (1, 1))
        self.assertEqual(single["diagnostics"], [])

        self.main.write_text("---\nstatus: verified\n---\n@custom.md\n", encoding="utf-8")
        (self.root / "custom.md").write_text("Handwritten.", encoding="utf-8")
        self.cli("init", "--root", str(self.root), "--add-modules", ",".join(MODULES))
        report = self.validate("--design", str(self.main), "--strict")["visual_modules"]
        self.assertEqual(report["scope"], list(MODULES))
        self.assertEqual((report["checked_modules"], report["records"]), (3, 3))
        self.assertEqual(report["diagnostics"], [])
        self.assertIn("3 module(s), 3 record(s)", self.validate(text=True))

    def test_scoped_references_allow_cycles_and_require_the_right_target_type(self):
        self.fixture("bad-ref")
        self.assertNotIn("visual_modules", self.validate(check=False))
        issue, = self.validate(code=1)["visual_modules"]["diagnostics"]
        self.assertEqual((issue["module"], issue["field"]), ("effects", "items[0].refs[0].id"))
        self.assertIn("shaders/absent", issue["message"])
        self.fixture("linked")
        self.validate("--strict")
        effect = self.root / "design/effects.md"
        original = effect.read_text(encoding="utf-8")
        effect.write_text(original.replace('"shaders"', '"scenes"'), encoding="utf-8")
        issue, = self.validate(code=1)["errors"]
        self.assertEqual(issue["field"], "items[0].refs[0].module")
        self.assertIn("shaders/edge", issue["message"])
        output = self.validate(text=True, code=1)
        self.assertIn("effects items[0].refs[0].module", output)
        self.assertIn(issue["message"], output)
        self.assertIn("FAIL", output)
        effect.write_text(original, encoding="utf-8")
        self.assertEqual(self.validate("--strict")["summary"], {"errors": 0, "warnings": 0})
        self.main.write_text("@design/effects.md", encoding="utf-8")
        issue, = self.validate(code=1)["errors"]
        self.assertIn("@design/shaders.md", issue["message"])

    def test_all_single_module_fixtures_work_in_isolation(self):
        for name in MODULES:
            with self.subTest(module=name):
                self.fixture(name)
                report = self.validate("--strict")["visual_modules"]
                self.assertEqual((report["scope"], report["records"]), ([name], 1))

    def test_empty_draft_is_a_warning_until_strict(self):
        self.fixture("draft")
        report = self.validate()
        warn, = report["warnings"]
        self.assertEqual(report["visual_modules"]["diagnostics"], [warn])
        self.assertEqual((warn["field"], warn["severity"]), ("items", "WARN"))
        self.assertIn("zero coverage", self.validate(text=True))
        strict = self.validate("--strict", code=1)
        self.assertEqual(strict["visual_modules"]["diagnostics"], strict["errors"])
        self.assertEqual(strict["errors"], [dict(warn, severity="ERROR")])
        self.assertIn("[ERROR]", self.validate("--strict", text=True, code=1))

    def document(self, name):
        file = self.root / "design" / f"{name}.md"
        before, _, block = file.read_text(encoding="utf-8").partition("```json\n")
        data = json.loads(block.split("```")[0])

        def save():
            file.write_text(before + "```json\n" + json.dumps(data) + "\n```\n", encoding="utf-8")

        return data, save

    def test_all_required_fields_are_checked_in_one_pass(self):
        self.fixture("linked")
        expected = set()
        for name in MODULES:
            data, save = self.document(name)
            item = data["items"][0]
            expected.update((name, f"items[0].{key}") for key in item)
            item.clear()
            save()
        errors = self.validate(code=1)["errors"]
        self.assertEqual({(d["module"], d["field"]) for d in errors}, expected)

    def test_unique_ids_fallback_types_and_chapters(self):
        self.fixture("linked")
        effects, save = self.document("effects")
        effects["items"].append(dict(effects["items"][0], target=False, fallback="   ", refs=[None]))
        effects["items"].append(dict(effects["items"][0], id="Bad ID", fallback="TBD"))
        save()
        scenes, save = self.document("scenes")
        scenes["items"][0].update(chapters=["intro", "intro", "", 0], budget=[])
        save()
        fields = {(d["module"], d["field"]) for d in self.validate(code=1)["errors"]}
        self.assertEqual(fields, {
            ("effects", f"items[{i}].{key}") for i, key in [
                (1, "id"), (1, "target"), (1, "fallback"), (1, "refs[0]"),
                (2, "id"), (2, "fallback"),
            ]
        } | {("scenes", f"items[0].{key}") for key in [
            "chapters[1]", "chapters[2]", "chapters[3]", "budget",
        ]})

    def test_numbers_are_finite_in_range_and_match_the_declared_type(self):
        self.fixture("linked")
        shaders, save = self.document("shaders")
        params = shaders["items"][0]["parameters"]
        params.clear()
        for unit, low, high in [
            ("unitless", -10**9, 10**9), ("ratio", 0, 1), ("deg", -360, 360),
            ("px", 0, 65536), ("ms", 0, 60000), ("count", 0, 10**9), ("bytes", 0, 2**40),
        ]:
            for value in (low, high):
                params.append(dict(name=f"p{len(params)}", type="integer", unit=unit, value=value))
        save()
        self.validate("--strict")
        for index, param in enumerate(params):
            param["value"] += 1 if index % 2 else -1
        params.extend([
            dict(name="p1", type="number", unit="ms", value=True),
            dict(name="width", type="integer", unit="px", value=1.25),
            dict(name="parts", type="number", unit="count", value=2),
            dict(name="memory", type="number", unit="bytes", value=3.5),
            dict(name="bad", type=["number"], unit="pt", value="4"),
            dict(name="x", type="number", unit=[], value=3),
        ])
        shaders["items"][0]["textures"][0]["parameters"][0]["value"] = False
        save()
        scenes, save = self.document("scenes")
        scenes["items"][0]["budget"][0]["value"] = 0
        save()
        errors = self.validate(code=1)["errors"]
        fields = {d["field"] for d in errors}
        for index in range(16):
            self.assertIn(f"items[0].parameters[{index}].value", fields)
        for suffix in ["14].name", "16].type", "17].type", "18].unit", "18].type", "19].unit"]:
            self.assertIn(f"items[0].parameters[{suffix}", fields)
        self.assertIn("items[0].textures[0].parameters[0].value", fields)
        self.assertIn("items[0].budget[0].value", fields)

    def test_envelope_and_markdown_section_cannot_be_faked_or_ambiguous(self):
        self.fixture("effects")
        file = self.root / "design/effects.md"
        original = file.read_text(encoding="utf-8")
        block = original[original.index("```json"):]
        example = "````markdown\n" + original + "````\n"
        comment = "<!--\n" + original + "-->\n"
        file.write_text(example + comment + original + "## An example\n" + block, encoding="utf-8")
        self.validate("--strict")
        for bad in [
            example, comment, "<pre>\n" + original + "</pre>\n",
            original + "## Visual contract\n", original + block,
            original.replace("```json", "## Other\n```json"), original.rstrip()[:-3],
            original.replace('"version": 1', '"version": 2'),
            original.replace('"version": 1', '"version": true'),
            original.replace('"version": 1', '"version": 1.0'),
            original.replace('"module": "effects"', '"module": "shaders"'),
            original.replace('"items": [', '"items": false, "unrelated": ['),
        ]:
            with self.subTest(end=bad[-50:]):
                file.write_text(bad, encoding="utf-8")
                report = self.validate(code=1)["visual_modules"]
                self.assertEqual(report["checked_modules"], 0)
                self.assertEqual(report["diagnostics"][0]["module"], "effects")

    def test_setext_headings_end_the_contract_before_a_sibling_json_example(self):
        self.fixture("effects")
        file = self.root / "design/effects.md"
        original = file.read_text(encoding="utf-8")
        block = original[original.index("```json"):]
        heading = "## Visual contract\n\nPending review.\n\n"
        for next_section in ("Examples\n--------", "Notes\n===", "More\nexamples\n  ---  ", "## Examples"):
            with self.subTest(missing=next_section):
                file.write_bytes((heading + next_section + "\n\n" + block).encode())
                self.assertEqual(self.validate("--strict", code=1)["visual_modules"]["checked_modules"], 0)
            with self.subTest(valid=next_section):
                file.write_bytes((original + "\n\n" + next_section + "\n\n```json\n{}\n```\n").encode())
                self.assertEqual(self.validate("--strict")["visual_modules"]["records"], 1)
        for inside in ("---", "***", "### Details", "> Notes\n> ---", "- Notes\n  ---", "> Notes\n---"):
            with self.subTest(inside=inside):
                file.write_bytes((heading + inside + "\n\n" + block).encode())
                self.assertEqual(self.validate("--strict")["visual_modules"]["records"], 1)

    def test_only_an_independent_section_can_supply_the_json_contract(self):
        self.fixture("effects")
        file = self.root / "design/effects.md"
        original = file.read_text(encoding="utf-8")
        entry = original[original.index("## Visual contract"):]
        indented = entry.strip().replace("\n", "\n  ")
        example = "- ````md\n  " + indented + "\n    ````\n"
        for bad in (
            example, "- Guide\n  " + indented + "\n",
            "## Visual contract\n\n- Example\n  " + indented[indented.index("```json"):] + "\n",
            entry.replace('"version":', '<!-- note --> "version":'),
        ):
            with self.subTest(invalid=bad[:64]):
                file.write_bytes(bad.encode())
                report = self.validate("--strict", code=1)["visual_modules"]
                self.assertEqual(report["checked_modules"], 0)
                self.assertEqual(report["diagnostics"][0]["module"], "effects")

        for preface in (
            example, "- ```js\n  const x=1\n  ```", "Use the `<code>` element.",
            "> <pre>\n> sample", "- <!--\n  note",
            "Use `<pre>`.", "Show ``<script>``.", "Example `<!--`.",
        ):
            with self.subTest(preface=preface[:32]):
                data = entry.replace("chapter navigator", "<!-- literal ``` in JSON")
                file.write_bytes((preface + "\n\n" + data).encode())
                report = self.validate("--strict")["visual_modules"]
                self.assertEqual((report["checked_modules"], report["records"]), (1, 1))

    def test_bad_json_always_reports_an_error(self):
        self.fixture("effects")
        file = self.root / "design/effects.md"
        original = file.read_text(encoding="utf-8")
        for bad in [
            original.replace('"id":', '"id":"other","id":'),
            original.replace('"version":', '"version":1,"version":'),
            original.replace('"version":', '"unknown": NaN, "version":'),
            original.replace('"version":', '"unknown": Infinity, "version":'),
            original.replace('"version":', '"unknown":' + "[" * 2000 + "]" * 2000 + ',"version":'),
            original.replace('"version": 1', '"version":' + "9" * 5000),
            original.replace('"version":', '"version"'),
        ]:
            file.write_text(bad, encoding="utf-8")
            issue, = self.validate(code=1)["errors"]
            self.assertEqual(issue["module"], "effects")
            self.assertTrue(issue["field"])
            self.assertTrue(issue["message"])
        file.write_bytes(b"\xff\xfe")
        self.validate(code=1)

    def test_asset_declarations_and_boundaries_without_fetching_or_requiring_bytes(self):
        self.fixture("linked")
        scenes, save = self.document("scenes")
        resources = scenes["items"][0]["resources"]
        resources.append(dict(source="https://example.invalid/paper", path="./assets/grain.png"))
        save()
        self.validate("--strict")
        paths = [
            "/absolute", "../outer", "assets/../outer", "D:drive", "C:/tmp/a",
            r"..\outer", r"\\server\share\file", "https://example.invalid/x", "file:///foo",
            "a/NUL.txt", "name:stream", "x\0x", "file.", "", True, ["x"],
        ]
        resources[:] = [dict(source="local", path=path) for path in paths]
        resources.extend([
            dict(path="ok"), dict(source="", path="ok"), dict(source="generated", parameters=[]),
            dict(source="generated", path="run.js", parameters=[{"name": "seed"}]),
            dict(source="local", parameters=[]),
        ])
        save()
        issues = self.validate(code=1)["errors"]
        self.assertTrue(all(d["module"] == "scenes" for d in issues))
        for i in range(len(resources)):
            self.assertTrue(any(d["field"].startswith(f"items[0].resources[{i}].") for d in issues), i)

    def test_reject_file_aliases_and_missing_or_duplicated_visual_mounts(self):
        self.fixture("effects")
        self.main.write_text("@design/effects.md\n@design/effects.md\n", encoding="utf-8")
        issue, = self.validate(code=1)["errors"]
        self.assertEqual((issue["module"], issue["line"]), ("effects", 2))
        self.main.write_text("@design/effects.md", encoding="utf-8")
        file = self.root / "design/effects.md"
        other = file.rename(self.root / "other.md")
        self.assertEqual(self.validate(code=1)["visual_modules"]["checked_modules"], 0)
        file.hardlink_to(other)
        self.assertEqual(self.validate(code=1)["visual_modules"]["checked_modules"], 0)

    def test_links_do_not_expand_the_declaration_boundary(self):
        self.fixture("scenes")
        with tempfile.TemporaryDirectory() as tmp:
            external = Path(tmp)
            shutil.copy(FIXTURES / "effects/design/effects.md", external)
            for name in ("assets", "embedded/design"):
                path = self.root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                if os.name == "nt":
                    subprocess.run(["cmd", "/c", "mklink", "/J", str(path), tmp],
                                   capture_output=True, check=True)
                else:
                    path.symlink_to(external, target_is_directory=True)
            scenes, save = self.document("scenes")
            scenes["items"][0]["resources"] = [dict(source="local", path="assets/missing")]
            save()
            error, = self.validate(code=1)["errors"]
            self.assertEqual(error["field"], "items[0].resources[0].path")
            main = self.root / "embedded/DESIGN.md"
            main.write_text("@design/effects.md", encoding="utf-8")
            result = self.validate("--design", str(main), code=1)
            self.assertEqual(result["visual_modules"]["checked_modules"], 0)

    def test_no_implicit_coverage_from_files_examples_or_custom_mounts(self):
        self.fixture("bad-ref")
        (self.root / "custom.md").write_text("@design/effects.md", encoding="utf-8")
        self.main.write_text(
            "@custom.md\n`@design/effects.md`\n<!-- @design/shaders.md -->\n"
            "```md\n@design/scenes.md\n```\n~~~\n@design/effects.md\n~~~\n\n"
            "    @design/effects.md\n\t@design/effects.md\n"
            "<pre>\n@design/effects.md\n</pre>\n<!-- omitted\n@design/scenes.md\n", encoding="utf-8",
        )
        report = self.validate("--strict")["visual_modules"]
        self.assertEqual((report["scope"], report["checked_modules"], report["records"]), ([], 0, 0))
        self.assertTrue(report["zero_coverage"])
        output = self.validate(text=True)
        self.assertIn("zero coverage", output)
        self.assertNotIn("PASS", output)
        self.assertNotIn("visual_modules", self.validate(check=False))
        self.assertEqual(self.validate("--design", str(self.root / "missing.md"), code=2), "")

    def test_real_mount_after_an_inline_code_example_is_still_visible(self):
        self.fixture("effects")
        self.main.write_text("`example` @design/effects.md\n", encoding="utf-8")
        self.assertEqual(self.validate()["visual_modules"]["scope"], ["effects"])

    def test_examples_cannot_hide_real_mounts_or_block_an_addition(self):
        self.fixture("bad-ref")
        for example in ("    <!--", "\t<pre>", "    ~~~", "    ```md", "`<!--`",
                        "<pre>\n~~~\n</pre>", "<!--\n~~~\n-->", "> ~~~md\n> <!--\n> ~~~"):
            with self.subTest(example=example):
                self.main.write_bytes(f"# Notes\n\n{example}\n\n@design/effects.md\n".encode())
                report = self.validate("--strict", code=1)["visual_modules"]
                self.assertEqual(report["scope"], ["effects"])
                before = snapshot(self.root)
                self.cli("init", "--root", str(self.root), "--add-modules", "effects")
                self.assertEqual(snapshot(self.root), before)

    def test_indented_paragraph_mount_is_checked_and_never_added_twice(self):
        self.fixture("bad-ref")
        for text in (
            "- > @design/effects.md",
            "- >@design/effects.md",
            "> >@design/effects.md",
            "1. > - >@design/effects.md",
            "> **Modules**\n    @design/effects.md",
            "- > Rules\n      @design/effects.md",
            "> Rules\n    more details\n>     @design/effects.md",
            "Modules:\n    @design/effects.md",
            "- Rules\n      @design/effects.md",
            "> 1. **Rules**\n>        @design/effects.md",
            "Modules:\n    ~~~md\n    @design/effects.md",
            "<code>Modules</code>\n    @design/effects.md",
        ):
            self.main.write_bytes((text + "\n").encode())
            with self.subTest(text=text, action="validate"):
                report = self.validate("--strict", code=1)["visual_modules"]
                self.assertEqual(report["scope"], ["effects"])
                issue, = report["diagnostics"]
                self.assertEqual(issue["rule"], "visual-reference")
                self.assertIn("@design/shaders.md", issue["message"])
            with self.subTest(text=text, action="init"):
                before = snapshot(self.root)
                self.cli("init", "--root", str(self.root), "--add-modules", "effects")
                self.assertEqual(snapshot(self.root), before)

    def test_only_blockquote_markers_give_a_mount_a_word_boundary(self):
        self.fixture("bad-ref")
        for prefix in ("compare >", r"\>", "> compare >", "> `quote` >", "Rules\n    >", "    >"):
            with self.subTest(prefix=prefix):
                self.main.write_bytes((prefix + "@design/effects.md\n").encode())
                self.assertTrue(self.validate("--strict")["visual_modules"]["zero_coverage"])

    def test_indented_examples_after_paragraph_boundaries_stay_unmounted(self):
        self.fixture("bad-ref")
        for prefix in (
            "> Rules\n\n", "> Rules\n>\n", "> # Rules\n", "> ~~~\n",
            "> Rules\n- ", "> Rules\n    more details\n\n",
            "Modules:\n\n", "- Rules\n\n  ", "Modules:\n    \n",
            "# Title\n", "Title\n===\n", "Title\n-\n", "- Title\n  ---\n  ",
            "***\n", "* * *\n", "~~~md\n~~~\n", "    code\n", "<!-- note -->\n",
        ):
            with self.subTest(prefix=prefix):
                self.main.write_bytes((prefix + "    @design/effects.md\n").encode())
                self.assertTrue(self.validate("--strict")["visual_modules"]["zero_coverage"])

    def test_quoted_and_list_fences_ignore_only_the_example(self):
        self.fixture("effects")
        for example in ("> ~~~md\n> @design/shaders.md\n> ~~~",
                        "> > ```\n> > @design/shaders.md\n> > ```",
                        "- Example\n    ~~~md\n    @design/shaders.md\n    ~~~",
                        "- ```md\n  @design/shaders.md\n  ```",
                        "- Example\n\n      @design/shaders.md"):
            with self.subTest(example=example):
                self.main.write_bytes(f"{example}\n\n@design/effects.md\n".encode())
                self.assertEqual(self.validate("--strict")["visual_modules"]["scope"], ["effects"])
                before = snapshot(self.root)
                self.cli("init", "--root", str(self.root), "--add-modules", "effects")
                self.assertEqual(snapshot(self.root), before)

    def test_mixed_list_and_quote_examples_do_not_mount_existing_modules(self):
        self.fixture("effects")
        module = self.root / "design/shaders.md"
        module.write_bytes(b"\xff")
        for example, real in (
            ("> <!--\n> @design/shaders.md", "@design/effects.md"),
            ("- <pre>\n  @design/shaders.md", "@design/effects.md"),
            ("- > ~~~md\n  > @design/shaders.md\n  > ~~~\n", "@design/effects.md"),
            ("> 1. > - ```md\n>    >   @design/shaders.md\n>    >   ```", ">    >   @design/effects.md"),
            ("- Notes\n    1. > ~~~\n       > @design/shaders.md", "       @design/effects.md"),
            ("- > Notes\n  >\n  >     @design/shaders.md", "  > @design/effects.md"),
            ("- > ~~~\n  > > ~~~\n  > @design/shaders.md\n  > ~~~", "- > @design/effects.md"),
        ):
            with self.subTest(example=example):
                original = f"{example}\n{real}\n".encode()
                self.main.write_bytes(original)
                self.assertEqual(self.validate("--strict")["visual_modules"]["scope"], ["effects"])
                command = ("init", "--root", str(self.root), "--add-modules", "shaders")
                self.cli(*command)
                self.assertEqual(module.read_bytes(), b"\xff")
                self.assertEqual(self.main.read_bytes()[len(original):].count(b"@design/shaders.md"), 1)
                report = self.validate("--strict", code=1)["visual_modules"]
                self.assertEqual(report["scope"], ["effects", "shaders"])
                before = snapshot(self.root)
                self.cli(*command)
                self.assertEqual(snapshot(self.root), before)

    def test_nested_list_mount_present_missing_and_idempotent(self):
        self.fixture("scenes")
        for marker in ("    - ", "\t* ", "    1. "):
            with self.subTest(marker=marker):
                self.main.write_bytes(("- @design/scenes.md\r\n- UI modules\r\n"
                                       + marker + "@design/effects.md\r\n").encode())
                module = self.root / "design/effects.md"
                if module.exists():
                    module.unlink()
                report = self.validate("--strict", code=1)["visual_modules"]
                self.assertIn("effects", report["scope"])
                self.assertEqual(report["diagnostics"][0]["line"], 3)
                before = snapshot(self.root)
                args = ("init", "--root", str(self.root), "--add-modules", "effects")
                self.cli(*args, code=2)
                self.assertEqual(snapshot(self.root), before)
                shutil.copyfile(FIXTURES / "effects/design/effects.md", module)
                before = snapshot(self.root)
                self.cli(*args)
                self.assertEqual(snapshot(self.root), before)
                self.assertEqual(self.validate("--strict")["visual_modules"]["checked_modules"], 2)

    def test_syntax_error_points_at_the_module_file_line(self):
        self.fixture("effects")
        file = self.root / "design/effects.md"
        data = file.read_text(encoding="utf-8").replace('"id":', '"id"!')
        file.write_text(data, encoding="utf-8")
        error, = self.validate(code=1)["errors"]
        self.assertEqual(error["line"], data[:data.index('"id"!')].count("\n") + 1)

    def test_visual_coverage_is_independent_of_colour_and_drift_findings(self):
        self.fixture("linked")
        text = self.main.read_text(encoding="utf-8").replace(
            "status: verified", 'status: verified\ncolors:\n  primary: "#333333"')
        self.main.write_text(text, encoding="utf-8")
        (self.root / "site.css").write_text(":root { --primary: #ffffff; }", encoding="utf-8")
        flags = ("--check-color-roles", "--check-drift", "--strict")
        old = self.validate(*flags, check=False, code=1)
        self.assertIn("token-drift", [d["rule"] for d in old["errors"]])
        self.assertIn("color_roles", old)
        new = self.validate(*flags, code=1)
        self.assertEqual(new.pop("visual_modules")["checked_modules"], 3)
        self.assertEqual(new, old)

    def test_incremental_mounts_ignore_examples_and_preserve_existing_files(self):
        for kind in ("absent", "valid", "handwritten"):
            with self.subTest(existing=kind):
                root = self.root / kind
                root.mkdir()
                main = root / "DESIGN.md"
                original = b"# Reader\r\n\r\n    @design/effects.md\r\n"
                main.write_bytes(original)
                module = root / "design/effects.md"
                if kind != "absent":
                    module.parent.mkdir()
                    content = ((FIXTURES / "effects/design/effects.md").read_bytes()
                               if kind == "valid" else b"Handwritten\r\n")
                    module.write_bytes(content)
                # Only opted-in checks and additions use the new Markdown mask.
                self.validate("--design", str(main), check=False, code=int(kind == "absent"))
                self.assertTrue(self.validate("--design", str(main))["visual_modules"]["zero_coverage"])
                command = ("init", "--root", str(root), "--add-modules", "effects")
                self.cli(*command)
                self.assertTrue(main.read_bytes().startswith(original))
                self.assertEqual(main.read_bytes()[len(original):].count(b"@design/effects.md"), 1)
                if kind != "absent":
                    self.assertEqual(module.read_bytes(), content)
                result = self.validate("--design", str(main), "--strict", code=int(kind == "handwritten"))
                self.assertEqual(result["visual_modules"]["scope"], ["effects"])
                self.assertEqual(result["visual_modules"]["records"], int(kind != "handwritten"))
                before = snapshot(root)
                self.cli(*command)
                self.assertEqual(snapshot(root), before)

    def test_incremental_preflight_still_rejects_missing_real_mounts_and_unclosed_code(self):
        for line in ("@design/effects.md", "@custom.md", "<pre>\n@design/effects.md"):
            with self.subTest(line=line):
                self.main.write_text("# Reader\n\n" + line, encoding="utf-8")
                before = snapshot(self.root)
                self.cli("init", "--root", str(self.root), "--add-modules", "effects", code=2)
                self.assertEqual(snapshot(self.root), before)


if __name__ == "__main__":
    unittest.main()
