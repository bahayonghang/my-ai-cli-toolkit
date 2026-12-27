"""Offline browser replay. Run separately with Python Playwright and Chrome."""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


HERE = Path(__file__).resolve().parent
PAGE = HERE / "index.html"
STATES = ("swap", "selected", "invalid", "busy", "digits", "media", "more")


def settle(page):
    page.evaluate("""async () => {
        await document.fonts.ready;
        if (document.images[0].src) await document.images[0].decode();
        await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
    }""")


def capture(page, directory, name):
    if directory:
        directory.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=directory / f"{name}.png")


def rect(button):
    box = button.bounding_box()
    return tuple(round(box[k], 2) for k in ("x", "y", "width", "height"))


def clipped(slot):
    return slot.evaluate("el => el.scrollWidth > el.clientWidth")


def verify_selectable(page, slot, text):
    slot.select_text()
    assert page.evaluate("getSelection().toString()") == text
    page.evaluate("getSelection().removeAllRanges()")


def open_drawer(page, fixed):
    page.goto(PAGE.as_uri())
    if fixed:
        page.add_style_tag(path=HERE / "after.css")
        page.add_script_tag(path=HERE / "after.js")
    settle(page)


def check_updates(page, fixed, captures):
    name = "after" if fixed else "before"
    open_drawer(page, fixed)
    target = page.get_by_role("button", name="查看").first
    original = rect(target)
    x, y, width, _ = original
    points = [(x + 1.5, y + 6), (x + width - 1.5, y + 6)]
    print(name, original, points)
    capture(page, captures, name)
    results = {}
    for state in (*STATES, "combined"):
        changed = STATES if state == "combined" else (state,)
        for update in changed:
            page.locator("#" + update).check()
        settle(page)
        current = rect(target)
        hits = []
        for point in points:
            last = page.locator("output").inner_text()
            page.mouse.click(*point)
            result = page.locator("output").inner_text()
            hits.append(result.split(" · ")[0] if result != last else "miss")
            if result != last:
                assert "A7.csv" in result, result
        results[state] = (current, hits)
        print(state, current, hits)
        if state in ("digits", "combined"):
            price = page.locator(".price").first
            assert price.inner_text() == "−¥1,000.00"
            assert clipped(price) != fixed
            if fixed:
                verify_selectable(page, price, "−¥1,000.00")
            capture(page, captures, name + "-" + state)
        if state == "more":
            assert page.locator("main").evaluate("el => el.scrollHeight > el.clientHeight")
        for update in changed:
            page.locator("#" + update).uncheck()
        settle(page)
        assert rect(target) == original
    if fixed:
        for state, (bounds, hits) in results.items():
            assert bounds == original and hits == ["查看", "查看"], state
    else:
        assert any("miss" in hits for _, hits in results.values())
        assert all(clipped(n) for n in page.locator(".name").all())
        page.set_viewport_size({"width": 1024, "height": 800})
        settle(page)
        assert all(not clipped(n) for n in page.locator(".name").all())
        page.set_viewport_size({"width": 320, "height": 800})


def check_edges(page, expected):
    settle(page)
    sides = page.locator(".serial").evaluate("""el => ['::before', '::after'].map(
        side => getComputedStyle(el, side).content !== 'none')""")
    assert sides == expected, sides


def check_names(page, captures):
    track = page.get_by_role("region", name="流水号")
    check_edges(page, [False, True])
    track.focus()
    page.keyboard.press("ArrowRight")
    page.wait_for_function("document.querySelector('.track').scrollLeft > 0")
    check_edges(page, [True, True])
    track.evaluate("el => el.scrollLeft = el.scrollWidth")
    check_edges(page, [True, False])
    capture(page, captures, "end")
    full = page.get_by_role("button", name="全文")
    assert full.count() == 2
    for index, tail in enumerate(("A7.csv", "B9.csv")):
        label = page.locator(".name bdi").nth(index)
        value = "结算中心-Exports-2026-12-本期账单与交易明细-华东分部-" + tail
        assert label.text_content() == value
        suffix = label.get_by_text(tail, exact=True)
        assert suffix.is_visible() and not clipped(suffix)
        if index == 0:
            full.nth(index).focus()
            page.keyboard.press("Enter")
        else:
            full.nth(index).tap()
        dialog = page.get_by_role("dialog")
        assert dialog.is_visible() and value in dialog.text_content()
        verify_selectable(page, dialog.locator("bdi"), value)
        capture(page, captures, "file-" + tail[0])
        if index == 0:
            page.keyboard.press("Escape")
            assert full.first.evaluate("el => el === document.activeElement")
        else:
            dialog.get_by_role("button", name="关闭").tap()
        assert not dialog.is_visible()
    page.set_viewport_size({"width": 1024, "height": 800})
    check_edges(page, [False, False])
    assert full.count() == 0
    assert all(not clipped(n) for n in page.locator(".name bdi, .name bdi span").all())
    capture(page, captures, "roomy")
    page.set_viewport_size({"width": 320, "height": 800})
    settle(page)
    assert full.count() == 2


def check_large_text(page, captures):
    page.emulate_media(color_scheme="dark")
    page.locator("#long").check()
    page.locator("#digits").check()
    page.locator("#invalid").check()
    page.add_style_tag(content=":root {font-size:200%}")
    settle(page)
    for selector in ("main", "h1", "p", ".price", ".facts", ".error", ".view", ".export"):
        assert all(not clipped(node) for node in page.locator(selector).all()), selector
    assert page.locator("p").inner_text().endswith("for this billing period.")
    page.locator(".view").first.tap()
    assert page.locator("output").text_content().startswith("查看 · A7.csv")
    capture(page, captures, "large-dark")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--captures", type=Path)
    args = parser.parse_args()
    source = {file.name: file.read_bytes() for file in HERE.iterdir() if file.is_file()}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", ignore_default_args=["--hide-scrollbars"])
        print("Chrome", browser.version)
        page = browser.new_page(viewport={"width": 320, "height": 800}, has_touch=True, offline=True)
        check_updates(page, False, args.captures)
        assert source == {file.name: file.read_bytes() for file in HERE.iterdir() if file.is_file()}
        check_updates(page, True, args.captures)
        check_names(page, args.captures)
        check_large_text(page, args.captures)
        browser.close()


if __name__ == "__main__":
    main()
