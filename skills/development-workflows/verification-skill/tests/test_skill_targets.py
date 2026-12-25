"""Exercise the installed generator against disposable projects, not the user's agent roots."""

from __future__ import annotations

import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_verification_skill import (
    write_valid_behavioral_fixture,
    write_valid_formal_fixture,
)

SCRIPTS = Path(__file__).resolve().parents[1] / 'scripts'
sys.path.insert(0, str(SCRIPTS))
try:
    targets = importlib.import_module('skill_targets')
finally:
    sys.path.pop(0)


class SkillTargetsTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.root = self.base / 'project with spaces'
        self.root.mkdir()
        self.draft = self.base / 'draft'
        self.name = 'verify-notes'
        self.src = self.draft / self.name
        write_valid_behavioral_fixture(self.src)
        self.config = self.root / '.verification-skill.json'
        self.a = self.root / '.agents/skills' / self.name
        self.b = self.root / '.claude/skills' / self.name
        self.script = self.base / 'installed' / 'skill_targets.py'
        self.script.parent.mkdir()
        for filename in ('skill_targets.py', 'check_verification_skill.py'):
            shutil.copy(SCRIPTS / filename, self.script.parent)

    def cli(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(self.script), *map(str, args)], cwd=self.root,
                                text=True, capture_output=True, encoding='utf-8')
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return json.loads(result.stdout)

    def apply(self, *args, ok=True):
        preview = self.cli(*args)
        return self.cli(*args, '--draft', self.draft, '--expect', preview['token'], ok=ok)

    def test_ccr_layout_does_not_redirect_or_require_preexisting_roots(self):
        github = self.root / '.github/skills'
        github.mkdir(parents=True)
        (github / 'keep').write_text('original')
        (self.root / '.gitignore').write_text('.agents/\n')
        preview = self.cli(self.name)
        self.assertFalse(self.a.parent.exists())
        self.assertEqual(list(preview['targets']), ['.agents/skills/verify-notes', '.claude/skills/verify-notes'])
        self.apply(self.name)
        self.assertEqual(list(github.iterdir()), [github / 'keep'])
        self.assertEqual((github / 'keep').read_text(), 'original')
        self.assertEqual((self.root / '.gitignore').read_text(), '.agents/\n')
        for dest in [self.a, self.b]:
            self.assertEqual(targets.snapshot(dest), targets.snapshot(self.src))
            subprocess.run([sys.executable, 'scripts/control-notes.py'], cwd=dest, capture_output=True, check=True)
        self.assertEqual(self.apply(self.name)['written'], [])

    def test_hybrid_and_config_append_replace(self):
        formal = 'verify-lease-formal'
        write_valid_formal_fixture(self.draft / formal)
        for name, other in [(self.name, formal), (formal, self.name)]:
            with (self.draft / name / 'SKILL.md').open('a') as f:
                f.write(f'\n[Other](../{other}/SKILL.md)\n')
        self.config.write_text('{"agents":["universal","claude-code","opencode"]}')
        result = self.apply(self.name, formal, '--add', 'pi', 'pi')
        self.assertEqual(len(result['written']), 8)
        self.assertTrue((self.root / '.pi/skills' / formal / 'SKILL.md').exists())
        self.assertEqual(list(self.cli(self.name, '--agents', 'claude-code')['targets']),
                         ['.claude/skills/verify-notes'])

    def test_invalid_config_no_fallback_or_path_injection(self):
        for value in ['{', '{}', '{"agents":[]}', '{"agents":"pi"}', '{"agents":["github"]}',
                      '{"agents":["../x"]}', '{"agents":[null]}']:
            self.config.write_text(value)
            self.cli(self.name, ok=False)
        self.config.unlink()
        self.cli('verify-../x', ok=False)
        self.cli('--path', '.github/skills/verify-notes', '--maintain', ok=False)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_maintenance_groups_copies_and_detects_drift(self):
        self.apply(self.name)
        found = self.cli('--maintain')
        self.assertEqual(list(found['groups']), [self.name])
        self.assertEqual(len(found['groups'][self.name]), 1)
        with (self.src / 'SKILL.md').open('a') as f:
            f.write('\nUpdated\n')
        self.apply(self.name, ok=False)
        self.apply(self.name, '--maintain')
        self.assertEqual(targets.snapshot(self.a), targets.snapshot(self.b))
        (self.b / 'SKILL.md').write_text('local edit')
        drift = self.cli(self.name, '--maintain', ok=False)
        self.assertEqual(len(drift['groups'][self.name]), 2)
        self.apply('--maintain', '--path', '.agents/skills/verify-notes')
        self.assertEqual((self.b / 'SKILL.md').read_text(), 'local edit')

    def test_legacy_and_stale_preview(self):
        legacy = self.root / '.cursor/skills' / self.name
        shutil.copytree(self.src, legacy)
        plan = self.cli(self.name, '--maintain')
        self.assertEqual(list(plan['targets']), ['.cursor/skills/verify-notes'])
        (legacy / 'SKILL.md').write_text('concurrent edit')
        self.cli(self.name, '--maintain', '--draft', self.draft, '--expect', plan['token'], ok=False)
        self.assertEqual((legacy / 'SKILL.md').read_text(), 'concurrent edit')
        self.assertFalse(self.a.exists())
        self.assertFalse(self.b.exists())

    def test_invalid_or_non_delivery_draft_blocks_before_writes(self):
        for bad in ['.env', 'auth.pem', 'debug.log', 'artifacts/proof.png']:
            path = self.src / bad
            path.parent.mkdir(exist_ok=True)
            path.write_text('not part of the package')
            self.apply(self.name, ok=False)
            path.unlink()
        (self.src / 'SKILL.md').write_text('invalid')
        self.apply(self.name, ok=False)
        self.assertFalse(self.a.exists())

    def test_missing_local_link_rolls_back_and_omissions_require_approval(self):
        with (self.src / 'SKILL.md').open('a') as f:
            f.write('\n[Local](./notes.md)\n')
        self.apply(self.name, ok=False)
        self.assertEqual(list(self.root.iterdir()), [])
        (self.src / 'notes.md').write_text('guide')
        (self.src / 'extra.md').write_text('extra')
        self.apply(self.name)
        (self.src / 'extra.md').unlink()
        self.apply(self.name, '--maintain', ok=False)
        self.assertTrue((self.a / 'extra.md').exists())
        self.apply(self.name, '--maintain', '--remove', 'verify-notes/extra.md')
        self.assertFalse((self.b / 'extra.md').exists())

    def test_missing_maintenance_target_never_creates_directories(self):
        self.cli('--maintain', ok=False)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_other_agent_directory_does_not_change_defaults(self):
        (self.root / '.cursor/skills').mkdir(parents=True)
        self.assertEqual(len(self.apply(self.name)['written']), 2)
        self.assertTrue(self.a.is_dir() and self.b.is_dir())
        self.assertEqual(list((self.root / '.cursor/skills').iterdir()), [])
        self.apply(self.name, '--agents', 'gemini')
        self.assertTrue((self.root / '.gemini/skills/verify-notes/SKILL.md').exists())

    def test_linked_root_rejected(self):
        link = self.root / '.claude'
        if os.name == 'nt':
            subprocess.run(['cmd', '/c', 'mklink', '/J', str(link), str(self.draft)], check=True, capture_output=True)
        else:
            link.symlink_to(self.draft, target_is_directory=True)
        self.cli(self.name, ok=False)
        self.assertFalse(self.a.exists())

    def test_second_write_failure_rolls_back_without_clobbering_concurrent_edits(self):
        self.apply(self.name)
        old = targets.snapshot(self.a)
        with (self.src / 'SKILL.md').open('a') as f:
            f.write('\nNew version\n')
        rename = Path.rename
        for concurrent in (False, True):
            def fail_second(path, dest, concurrent=concurrent):
                if dest == self.b and path.name == 'new':
                    if concurrent:
                        (self.a / 'SKILL.md').write_text('concurrent')
                    raise OSError('simulated failure')
                return rename(path, dest)

            with patch.object(Path, 'rename', fail_second), self.assertRaisesRegex(OSError, 'simulated failure'):
                targets.distribute({self.a: old, self.b: old}, self.draft, maintain=True)
            self.assertEqual(targets.snapshot(self.b), old)
            if concurrent:
                self.assertEqual((self.a / 'SKILL.md').read_text(), 'concurrent')
            else:
                self.assertEqual(targets.snapshot(self.a), old)
