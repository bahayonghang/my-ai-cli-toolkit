"""Offline task replay, with screenshots in a fresh folder outside the skill."""

import base64
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from _effect_cli import capture_text
from _task_fixtures import ROOT, check_initial_view, snapshot
from browser_replay import browser_replay, log


FIX = ROOT / "tests/fixtures"
DESK = FIX / "visual-effects/244"


def measure(page, target, records):
    check_initial_view(page)
    return page.evaluate("""([target, records]) => {
      const box = el => el.getBoundingClientRect();
      const {top, bottom} = box(document.querySelector(target));
      const visible = [...document.querySelectorAll(records)].filter(el => {
        const b = box(el);
        return b.height && b.top >= 0 && b.bottom <= innerHeight && b.left >= 0 && b.right <= innerWidth;
      });
      return {top, bottom, visible: visible.map(el => el.querySelector('h2').textContent),
        overflow: [...document.querySelectorAll('body, main, article, h2, button, input, p')]
          .filter(el => el.clientWidth && (el.scrollWidth > el.clientWidth || box(el).left < 0 || box(el).right > innerWidth))
          .map(el => el.tagName)};
    }""", [target, records])


def lookup(page):
    query = page.locator("#query")
    assert not query.input_value()
    titles = page.locator("article:visible h2")
    initial = titles.all_text_contents()
    query.fill("awl")
    assert titles.all_text_contents() == ["Pierce the sewing holes"]
    query.clear()
    assert titles.all_text_contents() == initial and len(initial) == 3


def inspect_job(page, prefix, before):
    nav = page.locator("summary")
    page.keyboard.press("Tab")
    assert nav.evaluate("el => document.activeElement === el")
    nav.press("Enter")
    assert page.locator("nav a").first.is_hidden()
    nav.press("Enter")
    assert page.locator("nav a").first.is_visible()
    page.locator("#held").click()
    assert page.locator("article:visible h2").all_text_contents() == ["Q17", "Q19"]
    if page.viewport_size["width"] == 800:
        for width in (801, 800):
            page.set_viewport_size({"width": width, "height": 800})
            assert page.locator("article:visible h2").all_text_contents() == ["Q17", "Q19"]
    page.locator("#all").click()
    actions = page.locator("article button")
    assert actions.count() == 6
    actions.nth(1).focus()
    actions.nth(1).press("Enter")
    assert page.locator("dialog").is_visible() and "Q17" in page.locator("dialog h2").inner_text()
    page.locator("#check").click()
    assert page.locator("[role=alert]").is_visible()
    clipped = page.locator("#problem").evaluate("el => el.scrollHeight > el.clientHeight")
    assert clipped == before
    assert page.locator("#code").evaluate("el => el === document.activeElement")
    # Match background scroll for the paired modal captures, then restore the
    # real task scroll before testing keyboard return.
    offset = page.evaluate("scrollY")
    page.evaluate("scrollTo(0, 0)")
    assert page.evaluate("scrollY") == 0
    page.screenshot(path=f"{prefix}-error.png")
    page.evaluate("y => scrollTo(0, y)", offset)
    page.keyboard.press("Escape")
    assert page.locator("dialog").is_hidden()
    assert actions.nth(1).evaluate("el => el === document.activeElement")
    assert page.locator("article:visible").count() == 6
    log("Q17 → validation → Escape → Q17 focus, scrollY", page.evaluate("scrollY"))
    actions.nth(1).click()
    page.locator("#code").fill("Q17")
    page.locator("#check").click()
    assert page.locator("dialog").is_hidden()
    assert actions.nth(1).evaluate("el => el === document.activeElement")


def capture(browser, src, name, out):
    before = name == "before"
    desk = name != "notes"
    tree = snapshot(src)
    if desk:
        subprocess.run([sys.executable, ROOT / "scripts/design_catalog.py", "validate",
                        "--root", ".", "--check-drift"], cwd=src, stdout=sys.stderr, check=True)
    scan = capture_text(["node", ROOT / "scripts/slop_check.mjs", "index.html",
                         "--design", "DESIGN.md", "--json"], cwd=src)
    assert scan.returncode == 0, scan.stderr or scan.stdout
    assert json.loads(scan.stdout)["summary"]["design"] == "DESIGN.md"
    log(name, scan.stdout)
    result = {}
    for width in ([1280, 1440, 390, 320, 800, 801] if desk else [1280, 1440, 390, 320]):
        page = browser.new_page(viewport={"width": width, "height": 800},
                                color_scheme="light", device_scale_factor=1)
        page.context.set_offline(True)
        prefix = out / f"{name}-{width}"
        try:
            page.goto((src / "index.html").as_uri())
            data = measure(page, "article button" if desk else "#query", "article")
            result[width] = data
            log(name, width, data)
            assert not data["overflow"], data
            if width == 1280:
                if before:
                    assert data["top"] > 800 and not data["visible"]
                else:
                    assert 0 <= data["top"] < data["bottom"] <= 800
                    assert len(data["visible"]) >= 3
            page.screenshot(path=f"{prefix}.png")
            if width == 1440:
                page.screenshot(path=f"{prefix}-full.png", full_page=True)
            if width == 390:
                gray = page.add_style_tag(content="html { filter: grayscale(1) } * { box-shadow: none !important }")
                page.screenshot(path=f"{prefix}-gray.png")
                gray.evaluate("node => node.remove()")
            if desk:
                data["layout"] = page.evaluate("""() => {
                  const el = s => document.querySelector(s);
                  const css = s => getComputedStyle(el(s));
                  const box = s => el(s).getBoundingClientRect();
                  const inset = box('#rack'), outer = box('#frame');
                  return {
                    rail: box('nav').right <= box('main').left,
                    frame: css('#frame').borderRadius,
                    inset: css('#rack').borderRadius,
                    gaps: [inset.left - outer.left, inset.top - outer.top, outer.right - inset.right, outer.bottom - inset.bottom],
                    radii: [...document.querySelectorAll('article button')].map(b => getComputedStyle(b).borderRadius),
                    circle: css('.mark').borderRadius, selected: css('#all').borderRadius,
                    axis: ['h1', 'article h2', 'article p'].map(s => box(s).left),
                    indent: box('nav a').left - box('summary').left,
                    rows: css('#jobs').rowGap, line: css('article div').rowGap,
                    controls: [...document.querySelectorAll('article:first-child button, article:last-child button')].map(b =>
                      [b.offsetWidth, b.offsetHeight, getComputedStyle(b).columnGap, getComputedStyle(b.querySelector('svg')).strokeWidth])
                  }
                }""")
                layout = data["layout"]
                log(layout)
                assert layout["rail"] == (width > 800)
                assert layout["gaps"] == [4, 4, 8, 4] and layout["frame"] == "12px"
                assert layout["circle"] == "50%" and layout["selected"] == "999px"
                if before:
                    assert layout["radii"] == ["999px", "2px"] * 3 and layout["inset"] == "12px"
                    assert layout["controls"][0] != layout["controls"][1]
                    assert layout["axis"][2] - layout["axis"][1] == 12 and layout["indent"] == 0
                    assert (layout["line"], layout["rows"]) == ("17px", "4px")
                else:
                    assert layout["inset"] == "8px 4px 4px 8px / 8px"
                    assert len(set(layout["axis"])) == 1 and layout["indent"] > 0
                    assert layout["radii"] == ["8px"] * 6
                    assert (layout["line"], layout["rows"]) == ("4px", "16px")
                    assert layout["controls"][0] == layout["controls"][1]
                inspect_job(page, prefix, before)
            else:
                lookup(page)
        finally:
            page.context.close()
            assert snapshot(src) == tree
    return result


def preview_icons(browser, package, out):
    """Inspect a separately prepared static release, without adding it to the fixture."""
    manifest = json.loads((package / "package.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "kubai-icons-static" and manifest["version"] == "0.36.0"
    assert (package / "LICENSE").is_file() and manifest["license"] == "MIT"
    page = browser.new_page(viewport={"width": 480, "height": 220})
    page.context.set_offline(True)
    try:
        rows = []
        for name in ("book", "eye", "folder"):
            data = base64.b64encode((package / f"svg-line/{name}.svg").read_bytes()).decode("ascii")
            rows.append(f'<p><img width="20" src="data:image/svg+xml;base64,{data}" alt="">{name}'
                        f'<img width="56" src="data:image/svg+xml;base64,{data}" alt=""></p>')
        page.set_content("<style>p {font:16px system-ui;display:flex;align-items:center;gap:8px;"
                         "margin:8px} img:last-child{margin-left:auto}</style>" + "".join(rows))
        page.evaluate("Promise.all([...document.images].map(i=>i.decode()))")
        page.screenshot(path=out / "kubai.png")
    finally:
        page.context.close()


def run(options, out, package=None):
    from playwright.sync_api import sync_playwright

    assert not out.is_relative_to(ROOT) and not out.exists(), "Choose a new path outside the skill"
    out.mkdir()
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as runtime:
        root = Path(tmp)
        browser = runtime.chromium.launch(headless=True, **options)
        log("Chromium", browser.version)
        notes = root / "notes"
        shutil.copytree(FIX / "task-aware/first-screen", notes)
        data = {"notes": capture(browser, notes, "notes", out)}
        desk = root / "desk"
        shutil.copytree(DESK, desk, ignore=shutil.ignore_patterns("repair.css"))
        (desk / ".cache/empty").mkdir(parents=True)
        (desk / "DESIGN.md.bak").write_bytes(b"earlier\r\n")
        data["before"] = capture(browser, desk, "before", out)
        baseline = snapshot(desk)
        with (desk / "DESIGN.md").open("a", encoding="utf-8", newline="\n") as contract:
            contract.write("\nUse 4px within a ticket and 16px between tickets. Align Inspect controls at 8px radius.\n")
        shutil.copyfile(DESK / "repair.css", desk / "arrange.css")
        after = snapshot(desk)
        assert after.keys() == baseline.keys()
        assert {p.name for p in after if baseline[p] != after[p]} == {"DESIGN.md", "arrange.css"}
        data["after"] = capture(browser, desk, "after", out)
        (out / "measurements.json").write_bytes(json.dumps(data, indent=2).encode("utf-8"))
        if package:
            preview_icons(browser, package, out)
        browser.close()


if __name__ == "__main__":
    with browser_replay("layout-244", channel="msedge") as config:
        if len(sys.argv) not in (2, 3):
            raise ValueError("Supply a fresh output directory and optionally a local kubai-icons-static directory")
        run(config, Path(sys.argv[1]).resolve(), Path(sys.argv[2]) if len(sys.argv) == 3 else None)
