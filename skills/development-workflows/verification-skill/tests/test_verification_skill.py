#!/usr/bin/env python3
"""Unit tests for verification-skill auditor and package contract."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
AUDITOR = SKILL_ROOT / "scripts" / "check_verification_skill.py"


def run_auditor(target_dir: Path, *extra_args: str) -> tuple[int, dict]:
    proc = subprocess.run(
        [sys.executable, str(AUDITOR), str(target_dir), "--json", *extra_args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    payload = json.loads(proc.stdout)
    return proc.returncode, payload


def write_valid_behavioral_fixture(root: Path) -> None:
    (root / "scripts").mkdir(parents=True, exist_ok=True)
    (root / "features").mkdir(parents=True, exist_ok=True)
    (root / "scripts" / "control-notes.py").write_text("#!/usr/bin/env python3\nprint('ok')\n", encoding="utf-8")
    (root / "SKILL.md").write_text(
        """---
name: verify-notes
description: "Drive and verify the local Notes web and CLI app with isolated data dirs and preserved proof artifacts."
---

# Verify Notes

## Launch

Start with a disposable dir `NOTES_DATA_DIR=/tmp/notes-verify-run` and wait for `Notes listening on 127.0.0.1:4173`.

## Doctor

Run `python scripts/control-notes.py doctor` to verify process, port ownership, and revision.

## Drive

Use ARIA role and accessible names via `python scripts/control-notes.py browser ...`.

## Evidence

Save ARIA snapshots and screenshots under `artifacts/verify-notes/`, separate from scratch state.

## Cleanup

Stop only the recorded server PID. Never run `pkill -f` or `taskkill /im`. Cleanup removes scratch state only and retains `artifacts/verify-notes/`.

## Helpers

Run `python scripts/control-notes.py --help` for subcommands.
""",
        encoding="utf-8",
    )
    (root / "features" / "README.md").write_text(
        """# Notes verification map

## Baseline preconditions

- Isolated data dir and healthy doctor check.

## Features

- [Create a note](./create-note.md) covers creating and reopening a note.
""",
        encoding="utf-8",
    )
    (root / "features" / "create-note.md").write_text(
        """# Create a note

Create note saves a note and confirms persistence from the list view.

## Sub-features

- `create-save` persists a title and body.

## How to get to it (user POV)

- Click `New note` in the toolbar.

## Driving it with control-notes

Preconditions:

- Notes is healthy at `http://127.0.0.1:4173`.

- **Save note.** Fill title and click `Save note`.
- **Proof.** Reopen from `All notes` and capture `artifacts/verify-notes/create.png`.

## Gotchas

- Remove test notes in cleanup while keeping proof artifacts.
""",
        encoding="utf-8",
    )


def write_valid_formal_fixture(root: Path) -> None:
    root.mkdir(parents=True, exist_ok=True)
    (root / "SKILL.md").write_text(
        """---
name: verify-lease-formal
description: "Model-check the lease renewal state machine in src/lease/manager.rs with TLC before merging lease changes."
---

# Verify Lease Renewal (Formal)

## Covered Code & Sync Anchor

- Covered files: `src/lease/manager.rs`, `src/lease/clock.rs`
- sync_commit: `a1b2c3d4e5f6`

## Property & Bounds

- Plain property: Two workers never hold an active lease for the same shard simultaneously.
- Bounds and assumptions: Checked for up to 3 workers and 2 clock ticks; network partition recovery beyond clock skew bound is not covered.

## Run

```bash
tlc -workers 1 specs/LeaseRenewal.tla -config specs/LeaseRenewal.cfg
```

## Able to Fail & Triage

- Mutation check: Removing the fencing-token guard in `src/lease/manager.rs` as a scratch break must fail `NoDualLease`.
- Bug vs modeling error: Replay every step of the counterexample against `src/lease/manager.rs`; an impossible step means a modeling error, while a reproducible path is a real bug.
""",
        encoding="utf-8",
    )


class VerificationSkillAuditorTests(unittest.TestCase):
    def test_valid_behavioral_skill_passes_auto_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "verify-notes"
            write_valid_behavioral_fixture(root)
            rc, report = run_auditor(root)
            self.assertEqual(rc, 0, msg=report)
            self.assertTrue(report["ok"])
            self.assertEqual(report["resolved_track"], "behavioral")
            self.assertEqual(report["error_count"], 0)

    def test_behavioral_rejects_placeholders_unsafe_kill_and_missing_helper(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "verify-broken"
            write_valid_behavioral_fixture(root)
            (root / "scripts" / "control-notes.py").unlink()
            skill_md = root / "SKILL.md"
            text = skill_md.read_text(encoding="utf-8")
            text = text.replace("verify-notes", "<app>")
            text += "\nRun `pkill -f node` to stop everything.\nTODO: add auth.\n"
            skill_md.write_text(text, encoding="utf-8")

            rc, report = run_auditor(root, "--track", "behavioral")
            self.assertEqual(rc, 1)
            codes = {item["code"] for item in report["findings"]}
            self.assertIn("placeholder_found", codes)
            self.assertIn("unsafe_process_name_kill", codes)
            self.assertIn("missing_helper_script", codes)

    def test_behavioral_feature_map_catches_orphan_broken_link_and_bad_h2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "verify-notes"
            write_valid_behavioral_fixture(root)
            (root / "features" / "README.md").write_text(
                "# Map\n\n- [Missing](./does-not-exist.md)\n",
                encoding="utf-8",
            )
            (root / "features" / "create-note.md").write_text(
                "# Create a note\n\n## Sub-features\n- a\n\n## Driving it with <harness>\nNo preconditions here.\n",
                encoding="utf-8",
            )

            rc, report = run_auditor(root, "--track", "behavioral")
            self.assertEqual(rc, 1)
            codes = {item["code"] for item in report["findings"]}
            self.assertIn("broken_feature_link", codes)
            self.assertIn("orphan_feature_file", codes)
            self.assertIn("feature_h2_count_invalid", codes)
            self.assertIn("placeholder_found", codes)

    def test_valid_formal_skill_passes_auto_detection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "verify-lease-formal"
            write_valid_formal_fixture(root)
            rc, report = run_auditor(root)
            self.assertEqual(rc, 0, msg=report)
            self.assertTrue(report["ok"])
            self.assertEqual(report["resolved_track"], "formal")

    def test_formal_catches_missing_sync_commit_bounds_mutation_and_triage(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "verify-weak-formal"
            root.mkdir()
            (root / "SKILL.md").write_text(
                """---
name: verify-weak-formal
description: "Run TLA+ on our worker."
---

# Weak Formal

Run TLA+ sometime.
""",
                encoding="utf-8",
            )
            rc, report = run_auditor(root, "--track", "formal")
            self.assertEqual(rc, 1)
            codes = {item["code"] for item in report["findings"]}
            self.assertIn("missing_coverage_record", codes)
            self.assertIn("missing_sync_commit", codes)
            self.assertIn("missing_scope_bounds", codes)
            self.assertIn("missing_able_to_fail", codes)
            self.assertIn("missing_bug_vs_model_triage", codes)
            self.assertIn("missing_rerun_command", codes)

    def test_nested_skill_md_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "verify-lease-formal"
            write_valid_formal_fixture(root)
            (root / "examples").mkdir()
            (root / "examples" / "SKILL.md").write_text("---\nname: leak\ndescription: x\n---\n", encoding="utf-8")
            rc, report = run_auditor(root, "--track", "formal")
            self.assertEqual(rc, 1)
            codes = {item["code"] for item in report["findings"]}
            self.assertIn("nested_skill_md", codes)


class PackageContractTests(unittest.TestCase):
    def test_verification_skill_package_integrity_and_root_isolation(self) -> None:
        skill_md = SKILL_ROOT / "SKILL.md"
        self.assertTrue(skill_md.is_file())
        content = skill_md.read_text(encoding="utf-8")
        self.assertIn("name: verification-skill", content)
        self.assertIn("category: development-workflows", content)
        self.assertNotIn("disable-model-invocation", content)
        self.assertTrue((SKILL_ROOT / "agents" / "interface.yaml").is_file())
        self.assertFalse((SKILL_ROOT / "agents" / "openai.yaml").exists())

        manifest = json.loads((SKILL_ROOT / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "verification-skill")
        self.assertEqual(manifest["category"], "development-workflows")

        for ref in (
            "references/behavioral-track.md",
            "references/formal-track.md",
            "references/feature-map-template.md",
            "references/maintenance-loop.md",
        ):
            self.assertTrue((SKILL_ROOT / ref).is_file(), msg=f"Missing {ref}")

        # Root isolation: no second SKILL.md anywhere inside verification-skill package
        nested = []
        for dirpath, _dirnames, filenames in os.walk(SKILL_ROOT):
            cur = Path(dirpath)
            if cur.resolve() != SKILL_ROOT.resolve() and "SKILL.md" in filenames:
                nested.append(cur / "SKILL.md")
        self.assertEqual(nested, [], msg=f"Nested SKILL.md found: {nested}")


if __name__ == "__main__":
    unittest.main()
