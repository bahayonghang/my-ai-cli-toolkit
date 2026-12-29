"""Public CLI and workflow checks for #203. No upstream access, even on regressions."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
CHECKER = "scripts/check_upstreams.py"
SAMPLES = "assets/upstream-samples.json"
MANIFEST = "assets/upstream-versions.json"

BLOCK_NETWORK = """
import runpy, sys
def deny(event, args):
    if event.startswith("socket."):
        print("socket attempted", file=sys.stderr)
        raise OSError("blocked for offline verification")
sys.addaudithook(deny)
sys.argv = sys.argv[1:]
sys.path.insert(0, "scripts")
runpy.run_path(sys.argv[0], run_name="__main__")
"""


class UpstreamCheckTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.pack = Path(folder.name)
        for name in (MANIFEST, SAMPLES, CHECKER, "scripts/upstream_versions.py"):
            (self.pack / name).parent.mkdir(exist_ok=True)
            shutil.copyfile(ROOT / name, self.pack / name)
        shutil.copytree(ROOT / "references", self.pack / "references")

    def invoke(self, *args, code=0):
        def snapshot():
            return {p: (p.stat().st_mtime_ns, p.read_bytes()) for p in self.pack.rglob("*") if p.is_file()}

        before = snapshot()
        result = subprocess.run([sys.executable, "-c", BLOCK_NETWORK, CHECKER, *args],
                                cwd=self.pack, capture_output=True, timeout=20)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertEqual(before, snapshot())
        return result

    def test_default_is_the_same_read_only_offline_report(self):
        default = self.invoke()
        self.assertEqual(default.stdout, self.invoke("--offline").stdout)
        self.assertFalse(default.stderr)
        report = json.loads(default.stdout)
        self.assertEqual(report["mode"], "offline")
        self.assertEqual(report["queried_at"], "2026-12-27T23:59:59Z")
        manifest = json.loads((self.pack / MANIFEST).read_text(encoding="utf-8"))
        self.assertEqual([r["id"] for r in report["components"]],
                         sorted(r["id"] for r in manifest["components"]))
        self.assertTrue(all(row["source"].startswith("https://") for row in report["components"]))

    def test_numeric_candidates_respect_pins_carets_and_independent_release_lines(self):
        rows = {r["id"]: r for r in json.loads(self.invoke("--offline").stdout)["components"]}
        for key, status, candidate, latest in (
            ("nsh-core", "compatible_update", "0.11.10", "0.12.0"),
            ("nsh-cli", "potentially_incompatible", "0.12.0", "0.12.0"),
            ("gpui", "potentially_incompatible", "0.3.1", "0.3.1"),
            ("gpui-platform-web", "unknown", None, None),
            ("tauri", "potentially_incompatible", "3.0.0", "3.0.0"),
            ("tauri-cli", "compatible_update", "2.14.0", "2.14.0"),
            ("tauri-js-cli", "compatible_update", "2.13.2", "2.13.2"),
            ("tauri-js-api", "same", "2.13.0", "2.13.0"),
            ("tailwind-v3", "compatible_update", "3.4.20", "3.4.20"),
            ("tailwind-v4", "same", "4.3.5", "4.3.5"),
            ("img-fx", "same", "0.5.1", "0.5.1"),
            ("animate-ui", "compatible_update", "2.10.0", "2.10.0"),
            ("react-bits", "snapshot_changed", "a" * 40, None),
        ):
            row = rows[key]
            self.assertEqual((row["status"], row["candidate"], row["latest_stable"]),
                             (status, candidate, latest), key)
            self.assertTrue(row["recommendation"])
            if status != "same":
                self.assertTrue(row["review_reason"])
        self.assertEqual(rows["aceternity"]["status"], "snapshot_changed")
        self.assertEqual(len(rows["aceternity"]["candidate"]), 64)
        self.assertEqual(rows["motion-primitives"]["status"], "same")
        self.assertEqual(rows["gpui"]["compatibility"], "=0.3.0")
        self.assertEqual(rows["gpui"]["current"], "0.3.0")
        self.assertIn("0.12.0", rows["nsh-core"]["review_reason"])

    def test_partial_report_never_promotes_failed_or_untrusted_results(self):
        path = self.pack / SAMPLES
        sample = json.loads(path.read_text(encoding="utf-8"))
        rows = {r["id"]: r for r in json.loads((self.pack / MANIFEST).read_text(encoding="utf-8"))["components"]}

        def response(key):
            return sample["responses"][rows[key]["query"]["url"]]

        response("gpui").update(status=429)
        response("gsap").update(status=302)
        response("motion").update(timeout=True)
        response("nsh-core")["records"][0]["name"] = "nsh"
        response("tauri-js-api")["json"]["versions"]["2.13.0"]["repository"]["url"] = "https://wrong.invalid/"
        response("shadcn")["json"]["name"] = "wrong"
        response("react-bits")["json"][0]["sha"] = "private-marker"
        response("animate-ui").update(json=[], next=False)
        response("aceternity").update(text="")
        path.write_text(json.dumps(sample), encoding="utf-8")
        result = self.invoke("--offline", code=1)
        report = json.loads(result.stdout)
        self.assertNotIn(b"private-marker", result.stdout + result.stderr)
        components = {r["id"]: r for r in report["components"]}
        self.assertEqual(components["tauri-cli"]["status"], "compatible_update")
        self.assertEqual(components["animate-ui"]["status"], "unknown")
        for key, reason in (("gpui", "rate limit"), ("gsap", "redirect"), ("motion", "timeout"),
                            ("nsh-core", "identity"), ("tauri-js-api", "identity"), ("shadcn", "identity"),
                            ("react-bits", "invalid"), ("aceternity", "invalid")):
            row = components[key]
            self.assertEqual(row["status"], "query_failed", key)
            self.assertIn(reason, row["review_reason"].lower())
            self.assertIn(key, result.stderr.decode())
            self.assertIsNone(row["candidate"])
            self.assertIsNone(row["latest_stable"])
            self.assertEqual(row["last_verified"], rows[key]["upstream"])
            self.assertEqual(row["verified_at"], rows[key]["verified_at"])
            self.assertNotEqual(row["verified_at"], report["queried_at"])

    def test_invalid_configuration_is_refused_before_any_network_access(self):
        for args in (("--li",), ("--offline", "--live")):
            result = self.invoke(*args, code=2)
            self.assertFalse(result.stdout)
            self.assertTrue(result.stderr)
        path = self.pack / MANIFEST
        data = json.loads(path.read_text(encoding="utf-8"))
        data["schema_version"] = 42
        path.write_text(json.dumps(data), encoding="utf-8")
        result = self.invoke("--live", code=2)
        self.assertFalse(result.stdout)
        self.assertIn(b"manifest", result.stderr)

    def test_source_drift_stops_live_checks_before_any_query(self):
        path = self.pack / MANIFEST
        original = path.read_text(encoding="utf-8")
        for key, changes in (
            ("tauri", {"source": "https://github.com/tauri-apps/tauri/releases/tag/tauri-driver-v3.0.0-alpha.1"}),
            ("gpui", {"source": "https://github.com/zed-industries/gpui/blob/v0.2.2/Cargo.toml"}),
            ("motion-primitives", {"reference": "a" * 40, "upstream": "a" * 40}),
            ("img-fx", {"published_repository": 42}),
        ):
            with self.subTest(component=key):
                data = json.loads(original)
                next(r for r in data["components"] if r["id"] == key).update(changes)
                path.write_text(json.dumps(data), encoding="utf-8")
                result = self.invoke("--live", code=2)
                self.assertFalse(result.stdout)
                self.assertIn(b"manifest", result.stderr)
                self.assertNotIn(b"socket attempted", result.stderr)

    def test_live_never_uses_offline_responses_when_disconnected(self):
        result = self.invoke("--live", code=1)
        report = json.loads(result.stdout)
        self.assertEqual(report["mode"], "live")
        self.assertTrue(all(row["status"] == "query_failed" for row in report["components"]))

    def test_unfinished_pagination_and_0_0_patch_are_never_compatible(self):
        manifest_path, sample_path = self.pack / MANIFEST, self.pack / SAMPLES
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        samples = json.loads(sample_path.read_text(encoding="utf-8"))
        responses = samples["responses"]
        page = next(url for url in responses if url.endswith("releases?per_page=100"))
        for number in range(2, 6):
            responses[f"{page}&page={number}"] = {"json": [], "next": True}
        bot = next(row for row in manifest["components"] if row["id"] == "bot-avatars")
        url = bot["query"]["url"]
        bot.update(reference="0.0.1", upstream="0.0.1", compatibility="^0.0.1", source=url + "/0.0.1")
        package = responses[url]["json"]
        package["versions"] = {"0.0.2": dict(package["versions"]["0.2.2"], version="0.0.2")}
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        sample_path.write_text(json.dumps(samples), encoding="utf-8")
        rows = {r["id"]: r for r in json.loads(self.invoke("--offline", code=1).stdout)["components"]}
        self.assertEqual(rows["animate-ui"]["status"], "query_failed")
        self.assertIsNone(rows["animate-ui"]["candidate"])
        self.assertIn("page limit", rows["animate-ui"]["review_reason"])
        self.assertEqual(rows["bot-avatars"]["status"], "potentially_incompatible")

    def test_malformed_release_listing_is_distinct_from_an_empty_list(self):
        path = self.pack / SAMPLES
        samples = json.loads(path.read_text(encoding="utf-8"))
        for url, response in samples["responses"].items():
            if url.endswith("releases?per_page=100"):
                response.update(json={}, next=False)
        path.write_text(json.dumps(samples), encoding="utf-8")
        rows = {r["id"]: r for r in json.loads(self.invoke("--offline", code=1).stdout)["components"]}
        self.assertEqual(rows["animate-ui"]["status"], "query_failed")


class WorkflowTests(unittest.TestCase):
    def test_isolated_read_only_schedule_preserves_partial_reports_and_exit_status(self):
        import yaml  # Existing repository CI dependency. The shipped CLI uses only the standard library.

        workflows = ROOT.parents[2] / ".github/workflows"
        workflow = yaml.safe_load((workflows / "design-atlas-upstreams.yml").read_text(encoding="utf-8"))
        self.assertEqual(workflow["on"], {"workflow_dispatch": None, "schedule": [{"cron": "17 4 1 * *"}]})
        self.assertEqual(workflow["permissions"], {"contents": "read"})
        self.assertEqual(len(workflow["jobs"]), 1)
        job = next(iter(workflow["jobs"].values()))
        self.assertNotIn("permissions", job)
        self.assertNotIn("continue-on-error", job)
        checkout, report = job["steps"]
        self.assertRegex(checkout["uses"], r"^actions/checkout@[a-f0-9]{40}$")
        self.assertIs(checkout["with"]["persist-credentials"], False)
        self.assertEqual(report["working-directory"], "skills/development-workflows/design-atlas")
        self.assertNotIn("continue-on-error", report)
        script = report["run"]
        self.assertIn('python scripts/check_upstreams.py --live >> "$GITHUB_STEP_SUMMARY" || status=$?', script)
        self.assertTrue(script.startswith("status=0\n"))
        self.assertTrue(script.rstrip().endswith('exit "$status"'))
        self.assertEqual(script.count("GITHUB_STEP_SUMMARY"), 3)
        self.assertNotIn("secrets.", str(workflow))
        self.assertNotIn("check_upstreams", (workflows / "agentkit-desktop.yml").read_text(encoding="utf-8"))
        self.assertNotIn("check_upstreams", (ROOT.parents[2] / "justfile").read_text(encoding="utf-8"))
