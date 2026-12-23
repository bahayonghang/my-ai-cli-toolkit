#!/usr/bin/env python3
"""Preview and distribute project-local verify-* packages. No writes without a matching preview."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import stat
import sys
import tempfile
from contextlib import suppress
from pathlib import Path

from check_verification_skill import audit_skill_dir, parse_frontmatter_simple

ROOTS = {
    'universal': '.agents/skills',
    'claude-code': '.claude/skills',
    'cursor': '.cursor/skills',
    'pi': '.pi/skills',
    'opencode': '.opencode/skills',
    'gemini': '.gemini/skills',
}
DEFAULT = ['universal', 'claude-code']
NAME = re.compile(r'verify-[a-z0-9]+(?:-[a-z0-9]+)*')
EXCLUDED = {'.git', '.venv', '__pycache__', 'node_modules', 'artifacts', 'evidence', 'scratch',
            'credentials.json', 'auth.json', 'id_rsa', 'id_ed25519'}


def check_path(path: Path) -> bool:
    """Reject links, including dangling links and pre-Python 3.12 Windows junctions."""
    for part in (*reversed(path.parents), path):
        try:
            info = part.lstat()
        except FileNotFoundError:
            return False
        if stat.S_ISLNK(info.st_mode) or getattr(info, 'st_file_attributes', 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
            raise ValueError(f'Linked path: {part}')
    return True


def snapshot(root: Path) -> dict[str, str] | None:
    if not check_path(root):
        return None
    files = {}
    pending = [root]
    while pending:
        for item in pending.pop().iterdir():
            check_path(item)
            name = item.name.lower()
            if name in EXCLUDED or name.startswith('.env') or name.endswith(('.log', '.pyc', '.key', '.pem', '.pfx')):
                raise ValueError(f'Keep runtime data and credentials outside the skill: {item}')
            if item.is_dir():
                pending.append(item)
            elif item.is_file():
                digest = hashlib.sha256(item.read_bytes()).hexdigest()
                files[item.relative_to(root).as_posix()] = digest + (':x' if item.stat().st_mode & 0o111 else '')
            else:
                raise ValueError(f'Not a regular file: {item}')
    return files


def fingerprint(data: object) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()


def selection(root: Path, args: argparse.Namespace) -> tuple[list[str], str]:
    config = root / '.verification-skill.json'
    if args.path:
        if not args.maintain or args.names or args.add or args.agents:
            raise ValueError('--path requires --maintain and no other selectors')
        path = Path(args.path)
        if path.parent.as_posix() not in ROOTS.values() or not NAME.fullmatch(path.name):
            raise ValueError('Expected a supported project-relative verify-* directory')
        args.names = [path.name]
        return [path.parent.as_posix()], 'path'
    if args.agents:
        agents, source = args.agents, 'explicit'
    elif check_path(config):
        try:
            data = json.loads(config.read_text(encoding='utf-8-sig'))
        except (OSError, ValueError) as exc:
            raise ValueError(f'Cannot read {config}: {exc}') from exc
        if not isinstance(data, dict) or set(data) != {'agents'}:
            raise ValueError('Expected only an agents list in .verification-skill.json')
        agents, source = data['agents'], 'config'
    else:
        agents, source = DEFAULT, 'default'
    if not isinstance(agents, list) or not agents:
        raise ValueError('agents must be a non-empty list')
    agents = agents + args.add
    if any(not isinstance(key, str) or key not in ROOTS for key in agents):
        raise ValueError('Supported agents: ' + ', '.join(ROOTS))
    if args.maintain and not args.agents:
        agents += ['universal', 'claude-code', 'cursor', 'pi']
    return list(dict.fromkeys(ROOTS[key] for key in agents)), source + ('+add' if args.add else '')


def preview(root: Path, args: argparse.Namespace) -> tuple[dict, dict]:
    roots, source = selection(root, args)
    if (not args.maintain and not args.names) or any(not NAME.fullmatch(name) for name in args.names):
        raise ValueError('Specify verify-* names in lowercase kebab-case')
    targets, groups = {}, {}
    for folder in roots:
        parent = root / folder
        exists = check_path(parent)
        names = args.names or (sorted(p.name for p in parent.iterdir() if NAME.fullmatch(p.name)) if exists else [])
        for name in names:
            dest = parent / name
            state = snapshot(dest)
            if state is None and args.maintain:
                continue
            rel = dest.relative_to(root).as_posix()
            targets[dest] = state
            if state is not None:
                if 'SKILL.md' not in state:
                    raise ValueError(f'Not an existing skill: {rel}')
                groups.setdefault(name, {}).setdefault(fingerprint(state), []).append(rel)
    if not targets or (args.maintain and set(args.names) - groups.keys()):
        raise ValueError('No matching existing skill; maintenance never creates a target')
    paths = {p.relative_to(root).as_posix(): fingerprint(s) if s is not None else None for p, s in targets.items()}
    token = fingerprint([str(root), args.maintain, source, paths])
    return targets, {'source': source, 'targets': paths, 'groups': groups, 'token': token}


def audit(path: Path, name: str) -> None:
    report = audit_skill_dir(path)
    if not report['ok']:
        raise ValueError(f"Audit failed for {path}: {report['findings']}")
    fields, _, _ = parse_frontmatter_simple((path / 'SKILL.md').read_text(encoding='utf-8-sig'))
    if fields.get('name') != name:
        raise ValueError(f'Skill name does not match {name}: {path}')


def check_links(dest: Path, packages: dict, targets: dict) -> None:
    """Validate relative Markdown links against the installed copy, including hybrid siblings."""
    for rel in packages[dest.name]:
        if not rel.lower().endswith('.md'):
            continue
        doc = dest / rel
        text = re.sub(r'```.*?```|`[^`\n]*`', '', doc.read_text(encoding='utf-8'), flags=re.S)
        for link in re.findall(r'\]\(([^\s)#]+)', text):
            if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', link):
                continue
            path = doc.parent / link.split('#')[0]
            if not path.is_absolute() or not path.resolve().is_relative_to(dest.parents[2]):
                raise ValueError(f'Link outside project: {doc}: {link}')
            if not check_path(path):
                raise ValueError(f'Broken link: {doc}: {link}')
            for sibling in targets:
                if sibling.parent != dest.parent and path.resolve().is_relative_to(sibling):
                    raise ValueError(f'Cross-copy link: {doc}: {link}')


def preflight(targets: dict, draft: Path, maintain: bool, remove: set[str]) -> dict:
    packages = {}
    removed = set()
    for dest, before in targets.items():
        src = draft / dest.name
        if dest.name not in packages:
            state = snapshot(src)
            if not state or 'SKILL.md' not in state:
                raise ValueError(f'Missing draft package: {src}')
            audit(src, dest.name)
            packages[dest.name] = state
        if src == dest or dest in src.parents or src in dest.parents:
            raise ValueError('Use a separate draft directory')
        if not maintain and before is not None and before != packages[dest.name]:
            raise ValueError(f'Existing skill differs: {dest}; use maintain')

        if before:
            removed.update(f'{dest.name}/{rel}' for rel in before.keys() - packages[dest.name].keys())
    if removed != remove:
        raise ValueError(f'Confirm exact removals with --remove or restore missing files: {sorted(removed)}')
    return packages


def rollback(staged: dict, installed: set, packages: dict, created: list) -> list[str]:
    unresolved = []
    for dest, tmp in reversed(staged.items()):
        try:
            if dest in installed:
                if snapshot(dest) != packages[dest.name]:
                    raise ValueError('concurrent change')
                dest.rename(tmp / 'new')
            if check_path(tmp / 'old'):
                if check_path(dest):
                    raise ValueError('target occupied')
                (tmp / 'old').rename(dest)
            shutil.rmtree(tmp)
        except (OSError, ValueError) as error:
            unresolved.append(f'{dest}: {error}; recovery: {tmp}')
    for parent in reversed(created):
        with suppress(OSError):  # Never recursively delete newly occupied parents.
            parent.rmdir()
    return unresolved


def distribute(targets: dict, draft: Path, *, maintain: bool = False, remove: tuple[str, ...] = ()) -> list[str]:
    """Stage siblings on the same volume; preserve recovery copies if a rollback is unsafe."""
    packages = preflight(targets, draft, maintain, set(remove))
    staged: dict[Path, Path] = {}
    installed: set[Path] = set()
    created = []
    try:
        for dest, before in targets.items():
            if before == packages[dest.name]:
                continue
            for parent in (dest.parent.parent, dest.parent):
                if not check_path(parent):
                    parent.mkdir()
                    created.append(parent)
            tmp = Path(tempfile.mkdtemp(prefix='.verify-stage-', dir=dest.parent))
            staged[dest] = tmp
            shutil.copytree(draft / dest.name, tmp / 'new', symlinks=True)
            if snapshot(tmp / 'new') != packages[dest.name]:
                raise ValueError(f'Draft changed during staging: {dest.name}')
        for dest, tmp in staged.items():
            if snapshot(dest) != targets[dest]:
                raise ValueError(f'Target changed: {dest}')
            if targets[dest] is not None:
                dest.rename(tmp / 'old')
                if snapshot(tmp / 'old') != targets[dest]:
                    raise ValueError(f'Target changed during replacement: {dest}')
            (tmp / 'new').rename(dest)
            installed.add(dest)
        for dest in targets:
            if snapshot(dest) != packages[dest.name]:
                raise ValueError(f'Content mismatch: {dest}')
            audit(dest, dest.name)
            check_links(dest, packages, targets)
    except (Exception, KeyboardInterrupt) as exc:
        unresolved = rollback(staged, installed, packages, created)
        if unresolved:
            raise OSError(f'{exc}; rollback incomplete: {unresolved}') from exc
        raise
    cleanup_errors = []
    for dest, tmp in staged.items():
        try:
            if snapshot(tmp / 'old') != targets[dest]:
                raise ValueError('backup changed')
            shutil.rmtree(tmp)
        except (OSError, ValueError) as exc:
            cleanup_errors.append(f'{tmp}: {exc}')
    if cleanup_errors:
        raise OSError(f'Installed but staging cleanup incomplete: {cleanup_errors}')
    return [str(dest) for dest in staged]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names', nargs='*')
    parser.add_argument('--maintain', action='store_true')
    parser.add_argument('--path', help='Maintain one project-relative package only')
    parser.add_argument('--agents', nargs='+', help='Replace configured/default agents')
    parser.add_argument('--add', nargs='+', default=[], help='Append agents')
    parser.add_argument('--draft', type=Path, help='Clean directory containing the named packages')
    parser.add_argument('--expect', help='Token from the matching preview')
    parser.add_argument('--remove', nargs='+', default=[], help='Exact approved removals: verify-name/relative-file')
    args = parser.parse_args()
    result = {}
    try:
        targets, result = preview(Path.cwd(), args)
        if any(len(versions) > 1 for versions in result['groups'].values()):
            raise ValueError('Divergent copies; compare and select a source and scope before maintenance')
        if args.draft is not None or args.expect is not None:
            if not args.draft or args.expect != result['token']:
                raise ValueError('Missing draft or stale preview; review the targets again')
            if args.maintain and not args.names:
                raise ValueError('Name the skills or use --path before applying maintenance')
            result['written'] = distribute(targets, args.draft.absolute(), maintain=args.maintain, remove=tuple(args.remove))
        result['ok'] = True
    except (OSError, ValueError) as exc:
        result.update(ok=False, error=str(exc))
    print(json.dumps(result, indent=2))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
