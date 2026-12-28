"""Freeze observations for a fresh reader. Export only into an empty external directory."""
from pathlib import Path
import sys
import tempfile

from browser_replay import browser_replay, log
from test_read_only_222 import ROOT, snapshot, stage
from test_review_226 import cases


def observe(page, name):
    selector = "#query" if name == "lookup" else "#reserve"
    control = page.locator(selector)
    box = control.bounding_box()
    assert box and page.evaluate("scrollY") == 0
    top, bottom = box["y"], box["y"] + box["height"]
    log(name, f"{selector} y={top:.2f}–{bottom:.2f}")
    if name == "lookup":
        assert 0 <= top < bottom <= 800 and control.input_value() == ""
        controls = page.locator("input, button, select, a[href], [role=button], [tabindex]")
        assert controls.count() == 1 and controls.first.get_attribute("id") == "query"
        titles = page.locator("article:visible h2")
        initial = titles.all_text_contents()
        assert initial == ["Fold the sheets", "Pierce the sewing holes", "Trim the thread"]
        page.keyboard.press("Tab")
        assert page.evaluate("document.activeElement.id") == "query"
        page.keyboard.type("awl")
        result = titles.all_text_contents()
        copy = page.locator("article:visible p").inner_text()
        assert result == initial[1:2] and "awl" in copy
        control.clear()
        restored = titles.all_text_contents()
        assert restored == initial
        return (f"Initial articles: {initial}\nTab: #query\nType awl: {result} · {copy}\n"
                f"Clear: {restored}\n")
    assert top > 800 and page.locator("#booking").is_hidden()
    control.click()
    offset = page.evaluate("scrollY")
    focus = page.evaluate("document.activeElement.id")
    assert offset > 0 and focus == "seats"
    seats = page.locator("#seats")
    start = seats.input_value()
    page.keyboard.press("ArrowUp")
    end = seats.input_value()
    panel = page.locator("#booking").inner_text()
    assert (start, end) == ("1", "2") and "No booking or payment is sent." in panel
    return (f"Initial #reserve y={top:.2f}–{bottom:.2f}\nClick #reserve: scrollY={offset}, "
            f"focus=#{focus}, value={start}\nArrowUp: value={end}\n{panel}\n")


def spacing_control(page):
    # A counterfactual in the disposable DOM. Keep it out of the review packet.
    page.reload()
    page.evaluate("document.fonts.ready")
    page.evaluate("scrollTo(0, 0)")
    page.add_style_tag(content=".introduction { min-height: auto; }")
    button = page.locator("#reserve")
    box = button.bounding_box()
    assert box and page.evaluate("scrollY") == 0 and page.locator("#booking").is_hidden()
    log("Single-rule control", box["y"], box["y"] + box["height"])
    assert 0 <= box["y"] < box["y"] + box["height"] <= 800
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    assert page.evaluate("document.activeElement.id") == "seats"
    page.keyboard.press("ArrowUp")
    assert page.locator("#seats").input_value() == "2"
    assert page.evaluate("scrollY") == 0


def capture(browser, folder, name, inputs):
    project = folder / name
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp)
        stage(source, inputs)
        (source / ".cache/empty").mkdir(parents=True)
        (source / "DESIGN.md.bak").write_bytes(b"earlier\r\n")
        before = snapshot(source)
        for width, height, label in ((1280, 800, "initial"), (1440, 900, "desktop"), (390, 844, "mobile")):
            page = browser.new_page(viewport={"width": width, "height": height},
                                    device_scale_factor=1, color_scheme="light")
            page.context.set_offline(True)
            try:
                page.goto(next(source.glob("*.html")).as_uri())
                page.evaluate("document.fonts.ready")
                assert page.evaluate("[innerWidth, innerHeight, scrollY]") == [width, height, 0]
                page.screenshot(path=project / f"{label}.png")
                if label == "desktop":
                    page.screenshot(path=project / "full.png", full_page=True)
                if label == "initial":
                    actions = observe(page, name)
                    log(actions)
                    if name == "workshop":
                        spacing_control(page)
                    (project / "actions.txt").write_text(actions, encoding="utf-8", newline="\n")
            finally:
                page.close()
        assert before == snapshot(source)
        log(name, len(before), "paths unchanged")


def run(options, folder):
    assert folder.is_dir() and not folder.is_relative_to(ROOT) and not any(folder.iterdir())
    from playwright.sync_api import sync_playwright

    tasks = cases()
    for name, row in tasks.items():
        target = folder / name
        target.mkdir()
        stage(target, row)

    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(headless=True, **options)
        log("Chromium", browser.version)
        for name in ("lookup", "workshop"):
            capture(browser, folder, name, tasks[name])
        browser.close()

    media = ("initial.png", "desktop.png", "mobile.png", "full.png", "actions.txt")
    for name, files in {
        "lesson": media, "local": media,
        "both": ("initial.png", "actions.txt"), "image": ("initial.png",), "trace": ("actions.txt",)
    }.items():
        for filename in files:
            original = folder / "lookup" / filename
            (folder / name / filename).write_bytes(original.read_bytes())

    assert snapshot(folder / "lookup") == snapshot(folder / "lesson") == snapshot(folder / "local")
    both = snapshot(folder / "both")
    image = snapshot(folder / "image")
    trace = snapshot(folder / "trace")
    assert set(image) == {Path("DESIGN.md"), Path("initial.png")}
    assert set(trace) == {Path("DESIGN.md"), Path("actions.txt")}
    assert both == image | trace
    assert set(snapshot(folder / "window")) == {Path("main.rs")}
    for name in ("lookup", "workshop"):
        packet = folder / name
        assert all((packet / f).is_file() for f in media)


if __name__ == "__main__":
    with browser_replay("review-226", channel="msedge") as options:
        with tempfile.TemporaryDirectory() as tmp:
            run(options, Path(sys.argv[1]).resolve() if sys.argv[1:] else Path(tmp))
