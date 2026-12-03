"""Exercise the reviewer's frozen instructions and independently count fixture CLI operations."""
import gzip
import json
import pstats
import subprocess
import sys
from pathlib import Path

from support import FIXTURES, REAL_CLIS, Harness


def baseline(source):
    """Reconstruct the committed version of the path-index fixture."""
    source = source.replace("compresslevel=6", "compresslevel=1")
    source = source.replace('elif command == "labels":',
                            'elif command == "labels":\n        known = read_catalog(filename)')
    source = source.replace("print(read_catalog(filename).get(", "print(known.get(")
    return source.replace('elif command == "missing":\n        known = read_catalog(filename)',
                          'elif command == "missing":\n        known = set(read_catalog(filename))')


class PerformanceReviewTest(Harness):
    def test_frozen_resource_criteria_and_located_internal_answer(self):
        for name in REAL_CLIS:
            self.fake(name, "raise SystemExit(1)\n")
        source = (FIXTURES / "path_index.py").read_text(encoding="utf-8")
        self.write("path_index.py", baseline(source))
        self.commit()
        self.write("path_index.py", source)
        info = self.prepare("--reviewer", "internal", "worktree")
        self.assertEqual(info["reviewers"], "internal")
        self.assertIn("## Performance and resources", Path(info["prompt"]).read_text(encoding="utf-8"))
        batch = json.loads(Path(info["batch"]).read_text(encoding="utf-8"))
        entry, = batch["evidence"]
        self.assertEqual((entry["layer"], entry["path"]), ("unstaged", "path_index.py"))

        # A supplied answer checks transport, anchoring and reporting. The commands below
        # independently establish the example's operation counts and unchanged output.
        finding = {"priority": "P2", "path": "path_index.py", "layer": "unstaged", "line": 19,
                   "problem": "labels reparses the same M-entry catalog for each of N input lines.",
                   "verify": "Count json.load calls for four paths: previously one, now four."}
        self.assertIn("print(read_catalog(", source.splitlines()[finding["line"] - 1])
        limit = "Compare archive throughput on representative paths at both compression levels."
        self.cli("submit", info["run-id"], "--reviewer", "internal", "--batch", "1",
                 stdin=json.dumps({"findings": [finding], "limits": [limit]}), code=0)
        report = self.finalize(info["run-id"])
        self.assertEqual(report.count("### internal-"), 1)
        self.assertIn("### internal-001 [P2] `path_index.py:19`", report)
        for detail in (finding["problem"], finding["verify"], limit):
            self.assertIn(detail, report)
        self.assertEqual(list(self.receipts_dir.iterdir()), [])

    def test_catalog_decodes_from_cli(self):
        catalog = self.root / "catalog.json"
        catalog.write_text(json.dumps({"a": "one", "b": "two", "c": "three"}), encoding="utf-8")
        source = (FIXTURES / "path_index.py").read_text(encoding="utf-8")
        paths = b"a\nb\nd\na\n"
        for version, expected_labels_calls in ((baseline(source), 1), (source, 4)):
            self.write("path_index.py", version)
            cases = (("labels", ["one", "two", "unlisted", "one"], expected_labels_calls),
                     ("missing", ["d"], 1))
            for command, expected_output, calls in cases:
                with self.subTest(command=command, labels_calls=expected_labels_calls):
                    stats = self.root / "profile"
                    result = subprocess.run([sys.executable, "-m", "cProfile", "-o", str(stats),
                                             "path_index.py", command, str(catalog)], cwd=self.repo,
                                            input=paths, capture_output=True, env=self.env, check=True)
                    self.assertEqual(result.stdout.decode().splitlines(), expected_output)
                    counts = pstats.Stats(str(stats)).stats
                    self.assertEqual(sum(row[1] for (file, _, name), row in counts.items()
                                         if file == json.__file__ and name == "load"), calls)
            archive = self.root / "paths.gz"
            subprocess.run([sys.executable, "path_index.py", "archive", str(archive)],
                           cwd=self.repo, input=paths, env=self.env, check=True)
            self.assertEqual(gzip.decompress(archive.read_bytes()), paths)
