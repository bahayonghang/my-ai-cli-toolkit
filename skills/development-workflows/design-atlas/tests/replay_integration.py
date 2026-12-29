"""Replay #243 only on fresh copies. The optional --three path adds hardware checks."""
import argparse
import hashlib
import json
from pathlib import Path
import re
from runpy import run_path
import shutil
import sys

TESTS = Path(__file__).resolve().parent
# Isolated Python (-I) omits the script directory from the import path.
capture_text = run_path(str(TESTS / "_effect_cli.py"))["capture_text"]
FIXTURE = TESTS / "fixtures/visual-effects/243"
CLI = TESTS.parent / "scripts/design_catalog.py"
SCENE = "build-threejs-scroll-worlds"
MODULES = ("effects", "shaders", "scenes")


def snapshot(root):
    return {path.relative_to(root).as_posix():
            hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
            for path in sorted(root.rglob("*"))}


def changed(before, after):
    return {name for name in before.keys() | after.keys()
            if name not in before or name not in after or before[name] != after[name]}


def cli(root, *args, code=0):
    result = capture_text([sys.executable, "-I", "-B", "-X", "utf8", CLI, *args], cwd=root)
    assert result.returncode == code, result.stderr + result.stdout
    if "--format" in args or args[0] == "signals":
        return json.loads(result.stdout)


def check(root, code=0):
    before = snapshot(root)
    report = cli(root, "validate", "--root", ".", "--strict", "--check-visual-modules",
                 "--format", "json", code=code)
    assert before == snapshot(root)
    return report["visual_modules"]


def prepare(out, three):
    # Local archive and its approved libraries predate all four authorization branches.
    source = out / "source"
    source.mkdir()
    for kind in ("shader-dev", SCENE):
        query = cli(source, "effects", "show", kind, "--format", "json")
        assert query["items"][0]["starter_available"]
    cli(source, "effects", "scaffold", "shader-dev", "--out", "sky")
    if three:
        from replay_beacon import prepare as prepare_scene
        prepare_scene(three, source / "watch", SCENE)
    else:
        cli(source, "effects", "scaffold", SCENE, "--out", "watch")
    cli(source, "effects", "scaffold", "threejs-shaders", "--out", "study")
    for name in ("lamp.js", "beacon.js", "still.svg"):
        assert (source / "watch" / name).read_bytes() == (source / "study" / name).read_bytes()
    original = shutil.copytree(FIXTURE / "project", out / "original")
    for name in ("sky", "watch"):
        shutil.copytree(source / name, original / "works" / name)
    return original


def restyle(shell, baseline, proof, render):
    main = shell / "DESIGN.md"
    doc = main.read_bytes()
    newline = b"\r\n" if b"\r\n" in doc else b"\n"
    rule = b"For the header visit-list button (#visit), use a 1px solid border and 12px inline padding."
    anchor = b"Keep the visit list"
    main.write_bytes(doc.replace(anchor, rule + newline + anchor, 1))
    assert check(shell)["scope"] == []
    proof["before_css"] = snapshot(shell)
    assert changed(baseline, proof["before_css"]) == {"DESIGN.md"}

    css = shell / "paper.css"
    css.write_bytes(css.read_bytes().replace(b"#visit { padding-inline: 8px; border: none }",
                                             b"#visit { padding-inline: 12px; border: 1px solid }"))
    assert check(shell)["scope"] == []
    render(shell, "shell")
    proof["shell"] = snapshot(shell)
    assert changed(proof["before_css"], proof["shell"]) == {"paper.css"}


def adjust(project, proof, render):
    path = project / "works/watch/manifest.json"
    before = snapshot(project)
    original = path.read_bytes()
    data = json.loads(original)
    tide = data["parameters"]["chapters"]["tide"]
    proof["glaze"] = [tide["glaze"]]
    tide["glaze"] = 96
    try:
        path.write_bytes(json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"))
        proof["glaze_edit"] = snapshot(project)
        assert changed(before, proof["glaze_edit"]) == {"works/watch/manifest.json"}
        proof["glaze"].append(json.loads(path.read_bytes())["parameters"]["chapters"]["tide"]["glaze"])
        render(project, "internal")
    finally:
        path.write_bytes(original)
    proof["glaze"].append(json.loads(path.read_bytes())["parameters"]["chapters"]["tide"]["glaze"])
    assert snapshot(project) == before


def contract(project, proof):
    before = snapshot(project)
    cli(project, "init", "--root", ".", "--add-modules", ",".join(MODULES))
    backup, = project.glob("DESIGN.md.bak-*")
    main = project / "DESIGN.md"
    assert main.read_bytes().startswith(backup.read_bytes())
    assert hashlib.sha256(backup.read_bytes()).hexdigest() == before["DESIGN.md"]
    records = json.loads((FIXTURE / "contract.json").read_bytes())
    for module in MODULES:
        path = project / "design" / (module + ".md")
        payload = {"version": 1, "module": module, "items": [records[module]]}
        text = json.dumps(payload, ensure_ascii=False, indent=2)
        document = f"# BW-02 · {module}\n\n## Visual contract\n\n```json\n{text}\n```\n"
        path.write_bytes(document.encode("utf-8"))
    assert check(project)["records"] == 3
    path = project / "design/effects.md"
    good = path.read_bytes()
    bad = good.replace(b'"module": "shaders"', b'"module": "scenes"', 1)
    path.write_bytes(bad)
    issue, = check(project, 1)["diagnostics"]
    proof["broken"] = issue
    assert issue["field"] == "items[0].refs[0].module" and "shaders/vesper" in issue["message"]
    path.write_bytes(good)
    proof["repair"] = check(project)
    assert proof["repair"]["scope"] == list(MODULES)
    proof["before_page"] = snapshot(project)
    assert changed(before, proof["before_page"]) == {
        "DESIGN.md", backup.name, "design/effects.md", "design/shaders.md", "design/scenes.md"}
    return backup


def mount(project):
    html = project / "index.html"
    for name in ("mount.js", "mount.css"):
        shutil.copyfile(FIXTURE / name, project / name)
    html.write_bytes(html.read_bytes()
                     .replace(b"</head>", b'<link rel="stylesheet" href="mount.css">\n</head>')
                     .replace(b"</body>", b'<script src="mount.js"></script>\n</body>'))
    assert check(project)["records"] == 3


def undo(project, backup, original, mounted):
    # Move precisely this run's additions outside the host. Stop on any intervening edits.
    assert snapshot(project) == mounted
    archive = project.parent / "removed"
    archive.mkdir()
    for path in ("mount.js", "mount.css", "design/effects.md", "design/shaders.md", "design/scenes.md"):
        (project / path).rename(archive / Path(path).name)
    backup.replace(project / "DESIGN.md")
    shutil.copyfile(original / "index.html", project / "index.html")
    assert snapshot(project) == snapshot(original) and check(project)["scope"] == []


def variants(out, original, proof, render):
    # Build an alternate initial state with no icon convention, then advise without installing.
    plain = shutil.copytree(FIXTURE / "project", out / "plain",
                            ignore=shutil.ignore_patterns("marks.svg", "design"))
    main, html = plain / "DESIGN.md", plain / "index.html"
    main.write_bytes(main.read_bytes().split(b"@design/icons.md")[0])
    html.write_bytes(re.sub(rb"<svg .*?</svg>", b"", html.read_bytes()))
    start = snapshot(plain)
    assert check(plain)["scope"] == []
    item, = cli(plain, "effects", "show", "Kubai Icons", "--format", "json")["items"]
    assert "优先" in item["purpose"] and "不自动安装" in item["avoid"]
    proof["icons"] = {"id": item["id"], "action": "text", "reason": item["avoid"]}
    render(plain, "plain")
    assert start == snapshot(plain)

    # Synthetic stack signals only. The same brief names either WebView content or native chrome.
    proof["routes"] = {}
    for target, dependency in (("tauri", 'tauri = "2"'), ("gpui", 'gpui = "0.3"'),
                               ("nsh", 'nsh-core = "0.11"')):
        root = out / target
        root.mkdir()
        manifest = f'[package]\nname = "plate"\n[dependencies]\n{dependency}\n'
        (root / "Cargo.toml").write_bytes(manifest.encode("utf-8"))
        content = shutil.copytree(original, root / "content")
        before = snapshot(root)
        surface = "WebView 内容" if target == "tauri" else target.upper() + " 原生窗口"
        prompt = f"将夜航灯的暮色和滚动图记接入{surface}，保留参观单。"
        hints = cli(root, "signals", "--root", ".", "--prompt", prompt)
        assert snapshot(root) == before and target in hints["frameworks"]
        if target == "tauri":
            contract(content, {})
            mount(content)
        changes = sorted({p.split("/")[0] for p in changed(before, snapshot(root))})
        assert changes == (["content"] if target == "tauri" else [])
        proof["routes"][target] = {"prompt": prompt, "frameworks": hints["frameworks"],
                                   "notes": hints["notes"], "changed": changes}


def exercise(out, original, render):
    baseline = snapshot(original)
    sources = snapshot(out / "source")
    proof = {"original": baseline, "sources": sources}
    for name in ("audit", "shell", "internal", "undo"):
        copy = shutil.copytree(original, out / name)
        assert snapshot(copy) == baseline

    audit = out / "audit"
    assert check(audit)["scope"] == []
    render(audit, "audit")
    assert snapshot(audit) == baseline

    restyle(out / "shell", baseline, proof, render)
    adjust(out / "internal", proof, render)

    project = out / "undo"
    backup = contract(project, proof)
    mount(project)
    proof["mounted"] = snapshot(project)
    assert changed(proof["before_page"], proof["mounted"]) == {"index.html", "mount.css", "mount.js"}
    shutil.copytree(project, out / "mounted")
    for mode in ("live", "static", "failure", "reduced"):
        render(project, mode)
    undo(project, backup, original, proof["mounted"])
    render(project, "undo")
    proof["undo"] = snapshot(project)
    variants(out, original, proof, render)
    assert snapshot(original) == proof["undo"] == baseline and snapshot(out / "source") == sources
    (out / "evidence.json").write_bytes(json.dumps(proof, ensure_ascii=False, indent=2).encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--three", type=Path)
    args = parser.parse_args()
    out = args.output.absolute()
    out.mkdir()
    original = prepare(out, args.three)
    if args.three:
        from exhibition_screen import screens
        with screens(out) as render:
            exercise(out, original, render)
    else:
        exercise(out, original, lambda *_: None)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Replay requires Python assertions.")
    main()
