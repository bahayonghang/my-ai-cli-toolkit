"""Public dependency baselines and reference integrity (#202), entirely offline."""
import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / "assets/upstream-versions.json"
sys.path.insert(0, str(ROOT / "scripts"))
from upstream_versions import load_manifest  # noqa: E402


class UpstreamVersionTests(unittest.TestCase):
    def test_fixed_component_samples_are_distinct_from_project_and_repository_versions(self):
        sample = json.loads((ROOT / "tests/fixtures/upstream-identities.json").read_text(encoding="utf-8"))
        manifest = load_manifest()
        rows = manifest["components"]
        cargo = {row["package"]: row for row in rows if row["ecosystem"] == "cargo"}
        self.assertNotIn(sample["unrelated_registry_entry"]["name"], cargo)
        for package, locked in sample["previous_lock"].items():
            current = cargo[package]["reference"]
            self.assertEqual(locked.rsplit(".", 1)[0], current.rsplit(".", 1)[0])
            self.assertNotEqual(locked, current)
        for alias, declaration in sample["kit_workspace"].items():
            name, version = ((alias, declaration) if isinstance(declaration, str)
                             else (declaration["package"], declaration["version"]))
            self.assertEqual(cargo[name]["compatibility"], version)
        gooey = sample["gooey_package"]
        row = next(row for row in rows if row.get("package") == gooey["name"])
        self.assertEqual((row["repository"], row["path"]), (gooey["repository"], gooey["directory"]))
        commit = next(row for row in rows if row["repository"] == sample["no_tags"]["repository"])
        self.assertEqual(commit["upstream"], sample["no_tags"]["sha"])
        for tag in sample["unrelated_tags"]:
            self.assertFalse(any(tag in row["source"] for row in rows))

    def test_offline_loader_refuses_identity_date_version_and_reference_drift(self):
        original = load_manifest()
        self.assertTrue(all(group["query"] is False for group in original["signals"]))
        with tempfile.TemporaryDirectory() as temp:
            sample = Path(temp) / "sample.json"
            for fault in (
                lambda d, c: d.update(schema_version=2),
                lambda d, c: d["components"].append(c),
                lambda d, c: c.pop("license"),
                lambda d, c: c.update(repository="nuta/nsh"),
                lambda d, c: next(r for r in d["components"] if r["id"] == "motion").update(repository="other/repo"),
                lambda d, c: next(r for r in d["components"] if r["id"] == "gpui").update(path="crates/shaders"),
                lambda d, c: d["runs"]["stock-pre"].update(reference="references/not-found.md"),
                lambda d, c: c.update(package="nsh"),
                lambda d, c: c["query"].update(url="https://index.crates.io/3/n/nsh"),
                lambda d, c: c.update(verified_at="2025-01-01T00:00:00Z"),
                lambda d, c: c.update(upstream="0.11.0"),
                lambda d, c: c.update(reference="0.11.0", upstream="0.11.0", compatibility="^0.11.0"),
                lambda d, c: c["references"][0].update(file="references/missing.md"),
                lambda d, c: c["references"][0].update(anchor="missing symbol"),
                lambda d, c: c.update(runs=["unknown"]),
                lambda d, c: d["signals"][0].update(query=True),
            ):
                with self.subTest(line=fault.__code__.co_firstlineno):
                    data = json.loads(BASELINE.read_text(encoding="utf-8"))
                    fault(data, next(c for c in data["components"] if c["id"] == "nsh-core"))
                    sample.write_text(json.dumps(data), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_manifest(sample)
        self.assertEqual(load_manifest(), original)

    def test_deferred_upgrade_requires_new_evidence_but_keeps_the_adopted_identity(self):
        baseline = BASELINE.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.json"
            for key, upstream, source in (
                ("gpui", "0.4.0", "https://github.com/zed-industries/gpui/blob/v0.4.0/Cargo.toml"),
                ("tauri", "2.14.0", "https://github.com/tauri-apps/tauri/blob/tauri-v2.14.0/crates/tauri/Cargo.toml"),
                ("gpui-kit", "1.2.0", "https://github.com/longbridge/gpui-kit/blob/v1.2.0/Cargo.toml"),
                ("gpui-fast", "0.1.25", "https://crates.io/crates/gpui-fast/0.1.25"),
                ("gpui-pre-macros", "0.3.17", "https://crates.io/crates/gpui-pre-macros/0.3.17"),
                ("tauri-cli", "2.13.2", "https://crates.io/crates/tauri-cli/2.13.2"),
                ("tailwind-v3", "3.4.20", "https://registry.npmjs.org/tailwindcss/3.4.20"),
                ("animate-ui", "2.5.0", "https://github.com/imskyleen/animate-ui/releases/tag/v2.5.0"),
                ("libraries-dev", "a" * 40, "https://github.com/Jakubantalik/Libraries.dev/commit/" + "a" * 40),
            ):
                with self.subTest(component=key):
                    data = json.loads(baseline)
                    row = next(r for r in data["components"] if r["id"] == key)
                    row.update(upstream=upstream, deferred_reason="Await compatibility review.")
                    path.write_text(json.dumps(data), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_manifest(path)
                    row["source"] = source
                    path.write_text(json.dumps(data), encoding="utf-8")
                    self.assertEqual(load_manifest(path), data)

    def test_deferred_version_cannot_cross_the_queried_tailwind_release_line(self):
        data = load_manifest()
        row = next(r for r in data["components"] if r["id"] == "tailwind-v3")
        row.update(upstream="4.0.0", source="https://registry.npmjs.org/tailwindcss/4.0.0",
                   deferred_reason="Await migration.")
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                load_manifest(path)

    def test_sources_and_aliases_must_match_their_component_and_workspace(self):
        baseline = BASELINE.read_text(encoding="utf-8")
        tauri = "https://github.com/tauri-apps/tauri/blob"
        gpui = "https://github.com/zed-industries/gpui/blob"
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.json"
            for key, changes in (
                ("animate-ui", {"source": "https://github.com/imskyleen/animate-ui/releases/tag/v2.4.5"}),
                ("animate-ui", {"head_at_check": 42}),
                ("motion-primitives", {"path": "other"}),
                ("tauri-cli", {"source": f"{tauri}/tauri-v2.13.1/crates/tauri/Cargo.toml"}),
                ("tauri-js-api", {"identity": f"{tauri}/tauri-driver-v3/packages/api/package.json"}),
                ("gpui", {"identity": f"{gpui}/v0.2.2/crates/gpui/Cargo.toml"}),
                ("gpui", {"identity": f"{gpui}/{'a' * 40}/crates/gpui/Cargo.toml"}),
                ("gpui-fast-web", {"source_package": "gpui_platform"}),
                ("gpui-fast", {"source_version": 42}),
                ("gpui-fast", {"packaging": "https://github.com/longbridge/gpui-fast/blob/v0.1.23/script/prepare-release.ts"}),
                ("gpui-pre-macros", {"source": "https://github.com/longbridge/gpui-kit/blob/v1.0.0/Cargo.toml"}),
                ("gpui-pre-macros", {"path": "crates/macros",
                                     "identity": "https://github.com/zed-industries/zed/blob/HEAD/crates/macros/Cargo.toml"}),
                ("img-fx", {"published_repository": "Jakubantalik/Libraries.dev"}),
                ("img-fx", {"identity": "https://github.com/Jakubantalik/Libraries.dev/blob/HEAD/packages/img-fx/package.json"}),
                ("motion", {"source_id": "libraries-dev"}),
                ("motion", {"published_repository": "motiondivision/motion-extra"}),
                ("motion", {"path": None, "path_reason": "n/a", "identity": "https://crates.io/crates/motion/15.0.3"}),
            ):
                with self.subTest(component=key, changes=changes):
                    data = json.loads(baseline)
                    next(r for r in data["components"] if r["id"] == key).update(changes)
                    path.write_text(json.dumps(data), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_manifest(path)

    def test_substituting_a_sibling_package_in_every_path_is_not_a_valid_identity(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.json"
            for key, sibling in (("gpui", "crates/shaders"), ("tauri", "crates/tauri-cli"),
                                 ("tauri-js-api", "packages/cli"), ("motion", "packages/framer-motion")):
                with self.subTest(component=key):
                    data = json.loads(BASELINE.read_text(encoding="utf-8"))
                    row = next(r for r in data["components"] if r["id"] == key)
                    for field in ("identity", "source"):
                        row[field] = row[field].replace(row["path"], sibling)
                    row["path"] = sibling
                    path.write_text(json.dumps(data), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_manifest(path)

    def test_native_shell_patch_keeps_the_registry_and_cli_identities_separate(self):
        baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
        components = {c["id"]: c for c in baseline["components"]}
        guide = (ROOT / "references/implementation-nsh.md").read_text(encoding="utf-8")
        for package in ("nsh-core", "nsh-base", "nsh-cli"):
            row = components[package]
            self.assertEqual((row["repository"], row["package"]), ("longbridge/nsh", package))
            self.assertEqual(row["reference"], "0.11.1")
            self.assertIn(f'longbridge/nsh/releases/tag/v{row["reference"]}', guide)
            self.assertIn(f'Last verified: {row["verified_at"][:10]} against', guide)
        self.assertNotIn("nsh", [row.get("package") for row in components.values()])
        self.assertIn("Rust 1.97", guide)
        motion = (ROOT / "references/motion-libraries.md").read_text(encoding="utf-8")
        self.assertIn("[implementation-nsh.md](implementation-nsh.md)", motion)
        self.assertNotRegex(motion, r"longbridge/nsh v[0-9]")

    def test_engine_constraints_and_runs_do_not_follow_unrelated_releases(self):
        baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
        rows = {c["id"]: c for c in baseline["components"]}
        for suffix in ("", "-platform", "-platform-windows", "-platform-apple", "-platform-linux",
                       "-platform-ios", "-platform-macos", "-platform-web", "-renderer-d3d11", "-renderer-wgpu"):
            row = rows["gpui" + suffix]
            self.assertEqual(row["compatibility"], "=0.3.0")
            self.assertEqual(row["repository"], "zed-industries/gpui")
            self.assertEqual(row["evidence"], "source")
        for package in ("gpui-kit", "gpui-base", "gpui-component", "gpui-kit-assets"):
            self.assertEqual(rows[package]["reference"], "1.1.0")
        for package in ("gpui-fast", "gpui-fast-web", "gpui-fast-platform"):
            self.assertEqual(rows[package]["compatibility"], "^0.1.24")
            self.assertEqual(rows[package]["source_version"], "0.3.0")
            self.assertIn("script/prepare-release.ts", rows[package]["packaging"])
        self.assertEqual(rows["gpui-pre-macros"]["compatibility"], "=0.3.16")
        self.assertIsNone(rows["gpui-pre-macros"]["path"])
        self.assertIn("crates.io/crates/gpui-pre-macros/", rows["gpui-pre-macros"]["identity"])
        self.assertEqual(baseline["runs"]["devsweep#5"]["versions"]["gpui"], "0.2.2")
        self.assertEqual(baseline["runs"]["stock-pre"]["versions"]["gpui-pre"], "0.3.15")
        for name, version in (("tauri", "2.13.1"), ("tauri-cli", "2.13.1"), ("tauri-js-api", "2.13.0"),
                              ("tauri-js-cli", "2.13.1"), ("window-vibrancy", "0.9.0")):
            self.assertEqual(rows[name]["reference"], version)
            self.assertNotIn("driver", rows[name]["query"]["url"])

    def test_motion_uses_the_published_package_even_when_head_is_ahead(self):
        rows = {c["id"]: c for c in json.loads(BASELINE.read_text(encoding="utf-8"))["components"]}
        packages = {row["package"]: row for row in rows.values() if row["ecosystem"] == "npm"}
        self.assertNotIn("gooey", packages)
        for name in ("liquid-gooey", "voice-glow", "voice-ring", "border-beam", "thinking-orbs",
                     "distortion-waves", "metal-fx", "img-fx", "bot-avatars"):
            self.assertEqual(packages[name]["path"], f"packages/{name}")
            self.assertEqual(packages[name]["repository"], "Jakubantalik/Libraries.dev")
            self.assertEqual(packages[name]["license"], "MIT")
        self.assertEqual(packages["voice-glow"]["reference"], "0.5.0")
        self.assertEqual(packages["border-beam"]["reference"], "1.4.1")
        self.assertEqual(packages["border-beam"]["source_version"], "1.6.0")
        self.assertEqual(packages["img-fx"]["reference"], "0.5.1")
        self.assertEqual(packages["img-fx"]["source_version"], "0.5.2")
        for key in ("motion-primitives", "cult-ui", "libraries-dev", "react-bits"):
            self.assertEqual(rows[key]["query"]["kind"], "commit")
            self.assertRegex(rows[key]["reference"], r"^[0-9a-f]{40}$")
        self.assertEqual(rows["animate-ui"]["query"]["kind"], "tag")
        self.assertEqual(rows["aceternity"]["query"]["kind"], "document")
        self.assertEqual(rows["tailwind-v3"]["query"]["major"], 3)
        self.assertEqual(rows["tailwind-v4"]["query"]["major"], 4)
