"""Optional keyboard and record geometry replay for the two press-room views."""

from pathlib import Path
import runpy

from browser_replay import browser_replay, log


FIXTURES = Path(__file__).resolve().parent / "fixtures/task-aware"
EXAMPLE = (FIXTURES / "presses/example/index.html").as_uri()
DENSITY = runpy.run_path(str(FIXTURES / "density/measure.py"))


def observe(page, task):
    page.goto(EXAMPLE + "?task=" + task)
    page.evaluate("document.fonts.ready")
    assert page.locator("#hall").input_value() == "All"
    assert page.evaluate("scrollY === 0 && document.querySelector('#records').scrollTop === 0")
    assert page.locator("[aria-current=true], dialog[open]").count() == 0
    ids = page.locator("[data-record-id]").evaluate_all("rows => rows.map(row => row.dataset.recordId)")
    assert ids == [f"P-{n:02d}" for n in range(1, 25)], ids
    samples = [page.evaluate(DENSITY["SAMPLE"], n) for n in (0, 360, 0)]
    views = DENSITY["distinct_samples"](samples)
    assert len(views) == 2 and views[0]["scrollTop"] == 0 and views[1]["scrollTop"] > 0
    for view in views:
        assert view["ids"] and all(view["actions"][i] == ["inspect"] for i in view["ids"])
        log(task, view["viewport"], view["container"], view["scrollTop"], view["ids"], "Inspect")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth && scrollY === 0")
    return views[0]


def row(page, press):
    return page.locator(f'[data-record-id="{press}"]')


def focus_by_tab(page, target):
    for _ in range(26):
        if target.evaluate("el => el === document.activeElement"):
            assert target.evaluate("el => el.matches(':focus-visible') && getComputedStyle(el).outlineStyle !== 'none'")
            return
        page.keyboard.press("Tab")
    raise AssertionError("Keyboard did not reach requested target")


def filter_west(page):
    hall = page.locator("#hall")
    focus_by_tab(page, hall)
    page.keyboard.press("ArrowDown")
    assert hall.input_value() == "West"
    assert page.locator("[data-record-id]").count() == 20


def position(page, press):
    return row(page, press).evaluate("""el => {
        const pane = el.parentElement
        return [pane.scrollTop, el.getBoundingClientRect().top - pane.getBoundingClientRect().top]
    }""")


def inspect(page, press, status, specs):
    action = row(page, press).get_by_role("button", name=f"Inspect {press}")
    focus_by_tab(page, action)
    anchor = position(page, press)
    page.keyboard.press("Enter")
    detail = page.get_by_role("dialog")
    assert detail.is_visible(), f"Inspect {press} did not open detail"
    assert detail.locator("h2").inner_text() == press
    assert status in detail.inner_text() and specs in detail.inner_text()
    return anchor


def check_return(page, press, anchor):
    assert not page.get_by_role("dialog").is_visible()
    assert page.locator("#hall").input_value() == "West"
    assert page.locator("[aria-current=true]").get_attribute("data-record-id") == press
    assert row(page, press).locator("button").evaluate("el => el === document.activeElement")
    assert position(page, press) == anchor, (position(page, press), anchor)
    view = page.evaluate(DENSITY["SAMPLE"], anchor[0])
    assert press in view["ids"] and view["actions"][press] == ["inspect"], view
    log("Returned to West", press, anchor, view["ids"])


def compare(page):
    first = observe(page, "compare")
    axes = []
    for press, width, rate in (("P-03", "420 mm", "70 sheets/min"), ("P-04", "520 mm", "60 sheets/min")):
        assert press in first["ids"]
        card = row(page, press)
        assert card.locator("h2").inner_text() == press
        fields = card.locator("dd")
        assert fields.all_inner_texts() == [width, rate]
        axes.append(fields.evaluate_all("els => els.map(e => e.getBoundingClientRect().top)"))
    assert axes[0] == axes[1] and axes[0][0] < axes[0][1], axes

    filter_west(page)
    for press, specs in (("P-03", "420 mm · 70 sheets/min"), ("P-04", "520 mm · 60 sheets/min")):
        anchor = inspect(page, press, "Running", specs)
        page.keyboard.press("Escape")
        check_return(page, press, anchor)
    lower = inspect(page, "P-15", "Running", "540 mm · 60 sheets/min")
    assert lower[0] > 0
    page.keyboard.press("Escape")
    check_return(page, "P-15", lower)


def trace(page):
    first = observe(page, "trace")
    assert "P-17" not in first["ids"]
    summary = page.get_by_role("button", name="Find stopped press")
    assert summary.is_visible(), "Missing route from the stoppage summary"
    assert summary.bounding_box()["y"] < page.locator("#records").bounding_box()["y"]
    assert "P-17 · Stopped · 12 sheets blocked" in page.locator("#alert").inner_text()
    filter_west(page)
    focus_by_tab(page, summary)
    page.keyboard.press("Enter")
    assert row(page, "P-17").locator("button").evaluate("el => el === document.activeElement")
    anchor = inspect(page, "P-17", "Stopped", "510 mm · 65 sheets/min")
    assert anchor[0] > 0
    assert "Stopped · 12 sheets blocked" in row(page, "P-17").inner_text()
    detail = page.get_by_role("dialog")
    assert "12 sheets blocked" in detail.inner_text()
    assert "Feed sensor" not in detail.inner_text()
    focus_by_tab(page, detail.get_by_role("button", name="Read log"))
    page.keyboard.press("Enter")
    assert "P-17 · Feed sensor F3 stopped" in detail.inner_text()
    focus_by_tab(page, detail.get_by_role("button", name="Back to list"))
    page.keyboard.press("Enter")
    check_return(page, "P-17", anchor)

    inspect(page, "P-17", "Stopped", "510 mm · 65 sheets/min")
    archive = detail.get_by_role("button", name="Archive locally")
    assert archive.is_visible(), "No local archive in detail"
    focus_by_tab(page, archive)
    page.keyboard.press("Enter")
    assert not detail.is_visible() and row(page, "P-17").count() == 0
    assert page.locator("#hall").input_value() == "West"
    assert page.locator("[aria-current=true]").count() == 0
    assert "P-17 archived locally" in page.locator("#alert").inner_text()
    fallback = row(page, "P-19").locator("button")
    assert fallback.evaluate("el => el === document.activeElement && el.matches(':focus-visible')")
    assert page.evaluate("document.querySelector('#records').scrollTop > 0")
    log("Nearest in West after archive P-19", position(page, "P-19"))
    next_anchor = inspect(page, "P-19", "Running", "360 mm · 35 sheets/min")
    assert "F3" not in detail.inner_text()
    page.keyboard.press("Escape")
    check_return(page, "P-19", next_anchor)


def keep(page):
    page.goto((FIXTURES / "density/comparison.html").as_uri())
    page.evaluate("document.fonts.ready")
    first = page.evaluate(DENSITY["SAMPLE"], 0)
    assert all(first["actions"][i] == ["inspect", "pick"] for i in first["ids"])
    log("keep", first["viewport"], first["container"], first["scrollTop"], first["ids"], "Inspect + Pick")
    assert first["ids"][:2] == ["FE-01", "FE-02"]
    for instrument, price in (("FE-01", 16), ("FE-02", 12)):
        result = DENSITY["exercise_record"](page, instrument)
        assert f"North depot, ${price} per day" in result["inspect"]
        log(first["viewport"], result)


def snapshot():
    return {p: p.read_bytes() if p.is_file() else None
            for path in ("density", "presses") for p in (FIXTURES / path).rglob("*")}


def main():
    with browser_replay("workbench-221", channel="msedge") as options:
        from playwright.sync_api import sync_playwright

        original = snapshot()
        with sync_playwright() as runtime:
            browser = runtime.chromium.launch(**options)
            log("Chromium", browser.version)
            for width, height in ((1280, 800), (390, 844)):
                for task in (compare, trace, keep):
                    page = browser.new_page(viewport={"width": width, "height": height})
                    page.set_default_timeout(2000)
                    task(page)
                    page.close()
            browser.close()
        assert snapshot() == original, "Replay changed an input, backup or example"


if __name__ == "__main__":
    main()
