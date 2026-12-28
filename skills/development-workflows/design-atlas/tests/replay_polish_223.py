"""Replay one local Restyle in disposable projects, independent of model evaluation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from _task_fixtures import ROOT, cases_for, snapshot, stage
from browser_replay import browser_replay, log
from replay_audit_222 import lookup


def scan(project):
    args = ["node", ROOT / "scripts/slop_check.mjs", ".", "--json"]
    design = "DESIGN.md" if (project / "DESIGN.md").is_file() else None
    if design:
        args += ["--design", design]
    result = subprocess.run(args, cwd=project, capture_output=True, encoding="utf-8")
    assert result.returncode == 0, result.stderr or result.stdout
    report = json.loads(result.stdout)
    assert report["summary"]["design"] == design, "Use a temporary parent outside other contracts"
    assert report["summary"]["files"] == 2 and not report["findings"], report


def pickup(page):
    titles = page.locator("h2")
    assert titles.all_text_contents() == ["Q-38 · Reed", "Q-39 · Flax"]
    assert page.locator("article > p").all_text_contents() == ["11:00 · $8 due", "12:00 · $12 due"]
    controls = page.locator("summary")
    assert controls.all_inner_texts() == ["Photo ID required · Pickup steps", "Locker pickup steps"]
    assert not page.locator("details[open]").count()
    first = controls.first.bounding_box()
    terms = page.locator("#q38 > p").bounding_box()
    neighbor = titles.last.bounding_box()
    last = controls.last.bounding_box()
    assert 0 < first["y"] < last["y"] and last["y"] + last["height"] <= 800
    own = first["y"] - terms["y"] - terms["height"]
    other = neighbor["y"] - first["y"] - first["height"]
    log(page.viewport_size["width"], "first y", first["y"], "gaps", own, other)

    for order, steps in (("q38", "Show your ID and Q-38 at the west desk. Pay at the counter."),
                         ("q39", "Pay at the kiosk and scan your Q-39 receipt at locker B.")):
        page.keyboard.press("Tab")
        control = page.locator(f"#{order} summary")
        assert control.evaluate("s => s.matches(':focus-visible') && getComputedStyle(s).outlineWidth !== '0px'")
        page.keyboard.press("Enter")
        assert page.locator("details[open] p").all_text_contents() == [steps]
        assert page.locator(f"#{order} details p").is_visible()
        assert control.evaluate("s => s === document.activeElement")
        page.keyboard.press("Space")
        assert not page.locator("details[open]").count()
        assert control.evaluate("s => s === document.activeElement")
    return own, other


def check_loss(page):
    """Try removing the warning in memory after closing both native disclosures."""
    notice = page.locator("#q38 summary")
    assert "Photo ID required" in page.locator("main").inner_text()
    notice.evaluate("s => s.textContent = 'Pickup steps'")
    assert "Photo ID required" not in page.locator("main").inner_text()
    assert "Show your ID" not in page.locator("main").inner_text()
    assert "Show your ID" in page.locator("#q38 details p").text_content()
    log("Without the summary warning the ID instruction is only available after opening")


def replay(browser, project, phase):
    original = snapshot(project)
    lookup_page = phase == "conditional"
    name = "index.html" if lookup_page else "pickup.html"
    log(phase)
    scan(project)
    for width in ([1280] if lookup_page else [1280, 1440, 390, 320]):
        page = browser.new_page(viewport={"width": width, "height": 800}, color_scheme="light")
        page.context.set_offline(True)
        try:
            page.goto((project / name).as_uri())
            page.evaluate("document.fonts.ready")
            assert page.evaluate("[innerWidth, innerHeight, scrollY]") == [width, 800, 0]
            if lookup_page:
                lookup(page)
            else:
                own, other = pickup(page)
                assert (own < other if phase == "after" else own > other), "Pickup steps grouped with wrong order"
            assert page.evaluate("document.documentElement.scrollWidth === innerWidth && scrollY === 0")
            if phase == "after" and width == 1280:
                check_loss(page)
        finally:
            page.close()
    assert original == snapshot(project)
    log(len(original), "paths unchanged")


def polish(project):
    """One worked edit for the replay only. Keep the model inputs unchanged."""
    contract = project / "DESIGN.md"
    original = contract.read_bytes()
    anchor = b"## Agent quick reference"
    assert original.count(anchor) == 1
    rule = b"Group the ID requirement and pickup steps with the order balance using the item gap."
    newline = b"\r\n" if b"\r\n" in original else b"\n"
    contract.write_bytes(original.replace(anchor, rule + 2 * newline + anchor))
    check = [sys.executable, "-X", "utf8", "-B", ROOT / "scripts/design_catalog.py",
             "validate", "--strict", "--root", "."]
    subprocess.run(check, cwd=project, check=True, stdout=sys.stderr)
    css = project / "desk.css"
    override = b".counter { margin-block-start: var(--space-section); }"
    lines = css.read_bytes().splitlines(keepends=True)
    kept = [line for line in lines if line.strip() != override]
    assert len(kept) == len(lines) - 1
    css.write_bytes(b"".join(kept))
    subprocess.run([*check, "--check-drift"], cwd=project, check=True, stdout=sys.stderr)


def run(options, parent):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as runtime, tempfile.TemporaryDirectory(dir=parent) as tmp:
        browser = runtime.chromium.launch(headless=True, **options)
        log("Chromium", browser.version)
        projects = {}
        rows = cases_for(223)
        for name in ("inspect", "edit", "conditional"):
            project = Path(tmp) / name
            (project / ".data/empty").mkdir(parents=True)
            (project / "DESIGN.md.bak").write_bytes(b"previous\r\n")
            stage(project, rows[name])
            projects[name] = project
            replay(browser, project, name)

        edit = projects["edit"]
        original = snapshot(projects["inspect"])
        assert original == snapshot(edit)
        polish(edit)
        changed = snapshot(edit)
        assert original.keys() == changed.keys()
        assert {key.name for key in changed if changed[key] != original[key]} == {"DESIGN.md", "desk.css"}
        replay(browser, edit, "after")
        assert original == snapshot(projects["inspect"])
        browser.close()


if __name__ == "__main__":
    with browser_replay("polish-223", channel="msedge") as options:
        run(options, sys.argv[1] if sys.argv[1:] else None)
