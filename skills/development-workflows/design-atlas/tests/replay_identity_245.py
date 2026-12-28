"""Offline Quire review. Pass an empty directory outside the skill to retain screenshots."""
import csv
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from _task_fixtures import ROOT, check_initial_view, snapshot
from browser_replay import browser_replay, log

INPUT = ROOT / "tests/fixtures"
VIEWS = [(1280, 800), (1440, 900), (390, 844), (320, 800),
         (736, 900), (737, 900), (783, 900), (784, 900)]


def open_view(browser, file, width, height):
    page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
    page.context.set_offline(True)
    page.goto(file.as_uri())
    check_initial_view(page)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    overflow = page.evaluate("""() =>
        [...document.querySelectorAll('h1,h2,p,label,output,section,button,figcaption,header,footer')]
        .filter(e => !e.hidden && (e.scrollWidth > e.clientWidth + 1 ||
          e.getBoundingClientRect().right > innerWidth + 1))
        .map(e => [e.innerText, e.scrollWidth, e.clientWidth])""")
    if overflow:
        log("Local overflow", width, overflow)
        assert file.name == "paper.html" and all(row[0] == "Recommendations" for row in overflow)
    return page


def capture(page, folder, name):
    image = page.screenshot(full_page=True)
    if folder:
        with (folder / f"{name}-{page.viewport_size['width']}.png").open("xb") as output:
            output.write(image)
    return image


def exercise(page, folder, stage):
    """Cancel Reed, retry Flax and deliver the old callback out of order."""
    live = page.get_by_role("status")
    page.locator("#start").click()
    page.locator("#cancel").press("Enter")
    assert live.inner_text() == "Reed cancelled"
    page.get_by_label("Flax").check()
    page.locator("#start").press("Enter")
    assert live.inner_text() == "Checking Flax"
    page.locator("#late").click()
    capture(page, folder, stage + "-late")
    if stage == "before":
        assert live.inner_text() == "Reed ready · $8 per run"
        assert page.get_by_label("Flax").is_checked()
        return
    assert live.inner_text() == "Checking Flax", live.inner_text()
    page.locator("#fail").click()
    assert live.inner_text() == "Flax unavailable. Retry the proof."
    assert page.evaluate("document.activeElement.id") == "start"
    capture(page, folder, stage + "-error")
    page.keyboard.press("Enter")
    page.locator("#finish").click()
    assert live.inner_text() == "Flax ready · $12 per run"
    assert page.evaluate("document.activeElement.id") == "back"
    page.keyboard.press("Enter")
    assert page.get_by_label("Flax").is_checked()
    assert page.evaluate("document.activeElement.value") == "Flax"


def verify_counts(folder):
    with (folder / "orders.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert [r["week"] for r in rows] == ["Jun 01", "Jun 08", "Jun 15", "Jun 22"]
    for start, ready in [(0, 11), (2, 12)]:
        period = rows[start:start + 2]
        assert sum(int(row["ready"]) for row in period) == ready
        assert sum(int(row["total"]) for row in period) == 14


def compare_paper(browser, project, folder):
    verify_counts(project)
    for width, height in VIEWS:
        page = open_view(browser, project / "paper.html", width, height)
        assert "99%" in page.locator("main").inner_text()
        assert "12 of 14" in page.locator("output").inner_text()
        paper = page.locator('[aria-label="Paper"]')
        assert "watercolour" in paper.inner_text()
        box = paper.bounding_box()
        capture(page, folder, "paper")
        log("paper", width, box["y"], box["height"], page.locator("body").evaluate(
            "e => [getComputedStyle(e).fontFamily,getComputedStyle(e).color]"))
        if width == 1280:
            assert box["y"] + box["height"] <= height
        page.close()


def check_scanner(project):
    result = subprocess.run(["node", ROOT / "scripts/slop_check.mjs", "proof.html", "--json"],
                            cwd=project, capture_output=True, encoding="utf-8", check=True)
    report = json.loads(result.stdout)
    assert report["summary"]["files"] == 1 and not report["findings"], report


def compare_proof(browser, project, folder):
    file = project / "proof.html"
    good = file.read_bytes()
    guard = b"if (pending !== reply) return;"
    assert good.count(guard) == 1
    initial = {}
    for stage in ("before", "after", "mono"):
        # A controlled regression in the disposable copy. Restore the authorized revision.
        if stage != "mono":
            file.write_bytes(good.replace(guard, b"") if stage == "before" else good)
        tree = snapshot(project)
        check_scanner(project)
        for width, height in VIEWS:
            page = open_view(browser, file, width, height)
            if stage == "mono":
                page.emulate_media(reduced_motion="reduce")
                page.add_style_tag(content="html {filter:grayscale(1)} svg {visibility:hidden}")
            box = page.locator("#start").bounding_box()
            y = box["y"] + box["height"]
            log(stage, width, "first action bottom", y)
            if width == 1280:
                assert y <= height
            image = capture(page, folder, stage)
            if stage == "before":
                initial[width] = image
            elif stage == "after":
                assert image == initial[width]
            exercise(page, folder, stage)
            if stage == "mono":
                # Stress inputs only. Never report them as actual prices.
                page.evaluate("""() => document.querySelectorAll('b').forEach((b,i) =>
                    b.textContent = ['−$12.50', '$123,456.78', '$0.00'][i])""")
                edges = page.locator("b").evaluate_all("items => items.map(b => b.getBoundingClientRect().right)")
                assert len(set(edges)) == 1 and edges[0] <= width
                assert page.locator("label").evaluate_all("items => items.every(l => l.scrollWidth <= l.clientWidth)")
                capture(page, folder, "long")
            page.close()
        assert tree == snapshot(project)


def run(options, folder):
    from playwright.sync_api import sync_playwright

    if folder:
        assert folder.is_dir() and not folder.is_relative_to(ROOT) and not any(folder.iterdir())
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as tmp:
        browser = pw.chromium.launch(**options)
        log("Browser", browser.version)
        for source, compare in (("task-aware/print-shop", compare_paper),
                                ("visual-effects/245", compare_proof)):
            project = shutil.copytree(INPUT / source, Path(tmp) / Path(source).name)
            before = snapshot(project)
            compare(browser, project, folder)
            assert snapshot(project) == before
        browser.close()


if __name__ == "__main__":
    with browser_replay("identity-245", channel="msedge") as options:
        run(options, Path(sys.argv[1]).resolve() if sys.argv[1:] else None)
