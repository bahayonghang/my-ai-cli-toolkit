"""Optional offline browser replay for the print desk. Requires Playwright and Chrome."""

import argparse
import shutil
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


HERE = Path(__file__).resolve().parent


def capture(page, name):
    if captures:
        page.screenshot(path=captures / (name + ".png"))


def visit(page, left=False):
    page.goto(url + ("?left" if left else ""))
    page.mouse.move(1, 1)
    page.get_by_role("button", name="Export").click()
    page.get_by_role("menuitem", name="Print").hover()
    expect(page.locator("#print")).to_be_visible()


def cross_gap(page, left):
    # Aim for the last row through the next trigger, then pause inside the gap.
    row = page.get_by_role("menuitem", name="Print").bounding_box()
    child = page.locator("#print").bounding_box()
    x, y = row["x"] + row["width"] / 2, row["y"] + row["height"] / 2
    edge = child["x"] if left else child["x"] + child["width"]
    parent = page.locator("#formats").bounding_box()
    gap = (edge + parent["x"] + (parent["width"] if left else 0)) / 2
    assert (gap > x) == left and abs(gap - edge) > 2
    target = child["y"] + child["height"] - 28
    page.mouse.move(gap, y + (target - y) * (gap - x) / (edge - x), steps=9)
    page.wait_for_timeout(60)
    page.mouse.move(edge + (14 if left else -14), target)
    page.wait_for_timeout(350)
    return page.locator("#print").is_visible()


def switch_and_return(page):
    page.get_by_role("menuitem", name="Screen").hover()
    expect(page.locator("#screen")).to_be_visible()
    page.mouse.move(10, 10)
    page.get_by_role("menuitem", name="Screen").hover()
    page.wait_for_timeout(450)
    return page.locator('[role=menu]:visible').evaluate_all("nodes => nodes.map(n => n.id)")


def open_editions(page):
    page.goto(url)
    page.get_by_role("button", name="Export").click()
    page.keyboard.press("Enter")
    page.keyboard.press("Enter")
    expect(page.locator("#editions")).to_be_visible()


def bottom(locator):
    box = locator.bounding_box()
    return round(box["y"] + box["height"])


def escape_levels(page):
    for selector in ("[aria-controls=editions]", "[aria-controls=print]", "#export"):
        page.keyboard.press("Escape")
        expect(page.locator(selector)).to_be_focused()
    expect(page.get_by_role("menu")).to_have_count(0)


def long_menu(page, repaired):
    open_editions(page)
    last = page.get_by_role("menuitem", name="Edition 24")
    limit = page.locator(".tools").bounding_box()["y"]
    name = "after" if repaired else "before"
    page.keyboard.press("End")
    page.wait_for_timeout(300)
    print(name, "last row bottom", bottom(last), "toolbar at", limit)
    capture(page, name + "-end")
    if not repaired:
        assert bottom(last) > limit
        return
    expect(last).to_be_focused()
    assert bottom(last) < limit
    escape_levels(page)
    open_editions(page)
    page.get_by_role("menuitem", name="Edition 1", exact=True).hover()
    page.mouse.wheel(0, 1600)
    expect(last).to_be_in_viewport()
    assert bottom(last) < limit
    last.click()
    expect(page.get_by_role("status")).to_have_text("Edition 24")
    expect(page.locator("#export")).to_be_focused()
    open_editions(page)
    page.keyboard.press("Tab")
    expect(page.locator("#review")).to_be_focused()
    expect(page.get_by_role("menu")).to_have_count(0)


def anchor_loss(page, repaired):
    visit(page)
    page.mouse.move(70, 230)
    page.mouse.wheel(0, 720)
    expect(page.locator("#export")).not_to_be_in_viewport()
    page.wait_for_timeout(400)
    remaining = page.get_by_role("menu").count()
    print("anchor gone, remaining menus", remaining)
    assert bool(remaining) != repaired
    if repaired:
        expect(page.locator("main")).to_be_focused()


def quick(page, touch=False):
    page.goto(url)
    button = page.locator("#quick")
    for action in ([button.tap] if touch else [button.click, lambda: button.press("Enter")]):
        action()
        assert page.locator("#short").is_visible()
        expect(page.get_by_role("menuitem", name="Save proof")).to_be_focused()
        page.keyboard.press("Escape")
        expect(button).to_be_focused()


def sweep(page):
    page.goto(url)
    page.locator("#export").click()
    for row in ("Print", "Screen", "Original"):
        page.get_by_role("menuitem", name=row).hover()
    page.wait_for_timeout(400)
    expect(page.get_by_role("menu")).to_have_count(1)
    page.locator("[aria-controls=print]").hover()
    expect(page.locator("#print")).to_be_visible()
    page.locator("[aria-controls=editions]").hover()
    expect(page.locator("#editions")).to_be_visible()
    page.keyboard.press("End")
    expect(page.get_by_role("menuitem", name="Edition 24")).to_be_focused()
    escape_levels(page)


def exercise(page, repaired):
    quick(page)
    anchor_loss(page, repaired)
    long_menu(page, repaired)
    if repaired:
        sweep(page)
    for left in (False, True):
        visit(page, left)
        name = ("after" if repaired else "before") + ("-right" if left else "-left")
        kept = cross_gap(page, left)
        capture(page, name)
        if repaired:
            assert bottom(page.locator("#print")) < page.locator(".tools").bounding_box()["y"]
        menus = switch_and_return(page)
        print(name, "crossing", kept, "after switch", menus)
        assert kept == repaired
        assert menus == (["formats", "screen"] if repaired else ["formats"])
        if repaired:
            page.locator("[aria-controls=print]").hover()
            page.locator("[aria-controls=editions]").hover()
            expect(page.locator("#editions")).to_be_visible()
            page.keyboard.press("End")
            last = page.get_by_role("menuitem", name="Edition 24")
            expect(last).to_be_focused()
            expect(last).to_be_in_viewport()
            escape_levels(page)
            page.locator("#export").click()
            page.locator("#quick").click(timeout=1000)
            expect(page.get_by_role("menu")).to_have_count(1)
            expect(page.locator("#short")).to_be_visible()


def review(page, repaired):
    page.goto(url)
    page.locator("#review").tap()
    page.wait_for_timeout(300)
    heading = page.locator("#title")
    approve = page.get_by_role("button", name="Approve")
    bounds = (heading.bounding_box()["y"], bottom(approve))
    name = "after" if repaired else "before"
    capture(page, name + "-dialog")
    print(name, "dialog title / primary", bounds)
    fits = bounds[0] >= bottom(page.locator("header")) and bounds[1] < page.locator("footer").bounding_box()["y"]
    assert fits == repaired
    if repaired:
        expect(page.get_by_role("button", name="Cancel")).to_be_focused()
        page.keyboard.press("Shift+Tab")
        expect(page.locator("ol")).to_be_focused()
        page.keyboard.press("End")
        expect(page.locator("li").last).to_be_in_viewport()
        assert bottom(page.locator("li").last) < approve.bounding_box()["y"]
        assert (heading.bounding_box()["y"], bottom(approve)) == bounds
        for _ in range(5):
            page.keyboard.press("Tab")
            assert not page.locator("main :focus").count()
        page.keyboard.press("Escape")
        expect(page.locator("#review")).to_be_focused()


def touch(page, repaired):
    page.goto(url)
    for selector in ("#export", "[aria-controls=print]"):
        page.locator(selector).tap()
    first = page.locator("[aria-controls=editions]")
    name = "after" if repaired else "before"
    capture(page, name + "-touch")
    box = first.bounding_box()
    print(name, "touch Edition x", box["x"], "width", box["width"])
    assert (box["x"] >= 0 and box["x"] + box["width"] <= 360) == repaired
    if not repaired:
        return
    first.tap()
    expect(page.get_by_role("menu")).to_have_count(1)
    page.get_by_role("menuitem", name="Back").tap()
    expect(first).to_be_focused()
    first.tap()
    page.keyboard.press("End")
    capture(page, "after-touch-end")
    page.get_by_role("menuitem", name="Edition 24").tap()
    expect(page.get_by_role("status")).to_have_text("Edition 24")
    page.locator("#export").tap()
    page.locator("#export").tap()
    expect(page.get_by_role("menu")).to_have_count(0, timeout=700)


def replay(browser):
    global url
    with tempfile.TemporaryDirectory() as tmp:
        index = Path(tmp) / "index.html"
        shutil.copyfile(HERE / "index.html", index)
        url = index.as_uri()
        for source in ("menu.js", "after.js"):
            shutil.copyfile(HERE / source, index.with_name("menu.js"))
            mobile = browser.new_page(viewport={"width": 360, "height": 480}, has_touch=True, offline=True)
            quick(mobile, touch=True)
            review(mobile, source == "after.js")
            touch(mobile, source == "after.js")
            mobile.close()
            page = browser.new_page(viewport={"width": 960, "height": 560}, offline=True)
            exercise(page, source == "after.js")
            page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path)
    captures = parser.parse_args().captures
    if captures:
        captures.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        chrome = playwright.chromium.launch(channel="chrome", headless=True)
        print("Chrome", chrome.version)
        replay(chrome)
        chrome.close()
