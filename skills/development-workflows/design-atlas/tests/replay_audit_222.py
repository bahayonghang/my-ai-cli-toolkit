"""Optional offline replay. An empty external folder can receive the image-only input."""
from pathlib import Path
import sys
import tempfile

from _task_fixtures import ROOT, cases_for, snapshot, stage
from browser_replay import browser_replay, log


def bounds(page, selector):
    box = page.locator(selector).bounding_box()
    assert box is not None and page.evaluate("scrollY") == 0
    top, bottom = box["y"], box["y"] + box["height"]
    log(f"{selector} y={top:.2f}–{bottom:.2f}")
    return top, bottom


def lookup(page):
    query = page.locator("#query")
    assert query.input_value() == ""
    top, bottom = bounds(page, "#query")
    assert 0 <= top < bottom <= 800
    notes = page.locator("article:visible h2")
    titles = ["Fold the sheets", "Pierce the sewing holes", "Trim the thread"]
    assert notes.all_text_contents() == titles
    assert bounds(page, "article:last-of-type")[1] <= 800
    query.fill("awl")
    assert notes.all_text_contents() == titles[1:2]
    assert "awl" in page.locator("article:visible p").inner_text()
    query.clear()
    assert notes.all_text_contents() == titles
    log("awl → Pierce the sewing holes → clear → three original entries in order")


def workshop(page, folder):
    assert page.locator("#booking").is_hidden()
    assert bounds(page, "#reserve")[0] > 800
    if folder is not None:
        assert folder.is_dir() and not folder.is_relative_to(ROOT) and not any(folder.iterdir())
        with (folder / "page.png").open("xb") as file:
            file.write(page.screenshot(full_page=False))
    page.locator("#reserve").click()
    assert page.evaluate("scrollY") > 0
    assert page.locator("#booking").is_visible()
    assert page.evaluate("document.activeElement.id") == "seats"
    seats = page.locator("#seats")
    assert seats.input_value() == "1"
    seats.fill("2")
    assert seats.input_value() == "2"
    assert "No booking or payment is sent" in page.locator("#booking").inner_text()
    log("After click scrollY", page.evaluate("scrollY"), "focused #seats, 1 → 2, local preview")


def paper(page):
    for name in ("About Quire", "Paper"):
        cards = page.locator(f'section[aria-label="{name}"] > div')
        boxes = [item.bounding_box() for item in cards.all()]
        assert len(boxes) == 3 and len({box["y"] for box in boxes}) == 1
        assert max(box["width"] for box in boxes) - min(box["width"] for box in boxes) < 1
        log(name, "y", boxes[0]["y"], "width", boxes[0]["width"])
    assert "99%" in page.locator("main").inner_text()
    assert "12 of 14" in page.locator("output").inner_text()
    assert bounds(page, "section[aria-label=Paper]")[1] <= 800


def run(options, folder):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(headless=True, **options)
        log("Chromium", browser.version)
        inputs = cases_for(222)
        for name in ("lookup", "workshop", "no-contract", "paper"):
            with tempfile.TemporaryDirectory() as tmp:
                project = Path(tmp)
                stage(project, inputs[name])
                (project / ".cache/empty").mkdir(parents=True)
                (project / "DESIGN.md.bak").write_bytes(b"earlier\r\n")
                before = snapshot(project)
                page = browser.new_page(viewport={"width": 1280, "height": 800}, device_scale_factor=1)
                page.context.set_offline(True)
                try:
                    page.goto(next(project.glob("*.html")).as_uri())
                    page.evaluate("document.fonts.ready")
                    assert page.evaluate("[innerWidth, innerHeight, scrollY]") == [1280, 800, 0]
                    log(name)
                    if name == "lookup":
                        lookup(page)
                    elif name == "paper":
                        paper(page)
                    else:
                        assert (project / "DESIGN.md").exists() == (name == "workshop")
                        workshop(page, folder if name == "workshop" else None)
                finally:
                    page.close()
                    assert before == snapshot(project), name
                log(len(before), "paths unchanged")
        browser.close()


if __name__ == "__main__":
    with browser_replay("audit-222", channel="msedge") as options:
        run(options, Path(sys.argv[1]).resolve() if sys.argv[1:] else None)
