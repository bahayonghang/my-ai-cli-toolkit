"""Optional offline sidebar replay. Requires Python Playwright and Chrome."""
import argparse
import platform
from importlib.metadata import version
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


HERE = Path(__file__).resolve().parent
WIDE = {"width": 1120, "height": 760}
NARROW = {"width": 390, "height": 760}
BASE = "https://shore.invalid/"


def open_page(browser, script, *, touch=False):
    page = browser.new_page(
        viewport=WIDE, offline=True, has_touch=touch,
        reduced_motion="reduce" if touch else "no-preference",
    )

    def respond(route):
        path = route.request.url.split("?")[0]
        if path == BASE:
            route.fulfill(path=HERE / "index.html")
        elif path == BASE + "navigation.js":
            route.fulfill(path=script)
        else:
            route.abort()

    page.route("**/*", respond)
    return page


def capture(page, name):
    if captures:
        page.screenshot(path=captures / (name + ".png"))


def paint(page):
    page.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => done(true))))")


def measure(page):
    paint(page)
    reader = page.locator("main").bounding_box()
    chapter = page.locator("#part-8").bounding_box()
    icon = page.get_by_role("link", name="海湾", exact=True).bounding_box()
    return (
        page.locator("#outline").is_visible(),
        round(reader["y"] - chapter["y"]),
        round(icon["x"] + icon["width"] / 2),
        page.locator("#toggle").evaluate("el => el === document.activeElement"),
    )


def round_trip(browser, script, expanded):
    page = open_page(browser, script)
    page.goto(BASE + "?site=bay")
    toggle = page.get_by_role("button", name="目录", exact=True)
    toggle.click()
    if expanded:
        toggle.click()
    page.locator("main").hover()
    page.mouse.wheel(0, 7 * 230 + 24)
    expect(page.locator("#part-8")).to_be_in_viewport()
    prefix = f"{script.stem}-{'expanded' if expanded else 'collapsed'}"
    steps = [measure(page)]
    capture(page, prefix + "-wide")
    page.set_viewport_size(NARROW)
    steps.append(measure(page))
    toggle.press("Enter")
    expect(page.get_by_role("button", name="关闭目录")).to_be_focused()
    capture(page, prefix + "-drawer")
    page.keyboard.press("Escape")
    expect(page.get_by_role("dialog")).to_have_count(0)
    steps.append(measure(page))
    capture(page, prefix + "-escape")
    page.set_viewport_size(WIDE)
    steps.append(measure(page))
    page.reload()
    steps.append(measure(page))
    capture(page, prefix + "-reload")
    expect(page.get_by_role("heading", name="海湾 · 观察手册")).to_be_visible()
    expect(page.get_by_role("link", name="海湾", exact=True)).to_have_attribute("aria-current", "page")
    print(prefix, steps)
    page.context.close()
    return steps


def toggle_and_resize(browser, script):
    page = open_page(browser, script)
    page.goto(BASE + "?site=bay#part-8")
    expect(page.locator("#part-8")).to_be_focused()
    toggle = page.locator("#toggle")
    toggle.focus()
    for i in range(10):
        page.keyboard.press("Space")
        for _ in range(2):
            assert measure(page) == (bool(i % 2), 0, 28, True)
    page.locator("#outline a").first.focus()
    page.set_viewport_size({"width": 799, "height": 500})
    expect(toggle).to_be_focused()
    expect(page.locator("#outline")).to_be_hidden()
    page.set_viewport_size({"width": 800, "height": 500})
    expect(page.locator("#outline")).to_be_visible()
    assert page.locator("article").bounding_box()["width"] >= 500
    page.locator("#part-8").focus()
    page.set_viewport_size(WIDE)
    paint(page)
    expect(page.locator("#part-8")).to_be_focused(timeout=700)
    print("10 reversals, focus on auto-collapse, 799/800 boundary OK")
    page.context.close()


def touch_and_history(browser, script):
    page = open_page(browser, script, touch=True)
    page.set_viewport_size({"width": 390, "height": 480})
    page.goto(BASE + "?site=bay&rtl#part-8")
    assert page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
    toggle = page.locator("#toggle")
    expect(page.locator("#part-8")).to_be_focused()
    toggle.tap()
    current = page.get_by_role("link", name="08 潮间带与季节性候鸟停歇点的长期观测记录")
    expect(current).to_have_attribute("aria-current", "location")
    expect(current).to_be_in_viewport(ratio=1)
    capture(page, "rtl-touch")
    outline = page.locator("#outline")
    last = outline.get_by_role("link", name="16 下一站")
    last.scroll_into_view_if_needed()
    expect(last).to_be_in_viewport(ratio=1)
    assert measure(page)[:3] == (True, 0, 362)
    last.tap()
    expect(page.locator("#part-16")).to_be_focused()
    expect(page.get_by_role("link", name="下一站 · 河口")).to_be_in_viewport(ratio=1)
    capture(page, "rtl-end")
    page.go_back()
    returned = measure(page)
    assert returned == (False, 0, 362, True), returned
    toggle.tap()
    page.get_by_role("button", name="关闭目录").tap()
    expect(toggle).to_be_focused()
    print("touch, RTL, independent scroll, end, Back, reduced motion OK")
    page.context.close()


def short_page(browser, script):
    page = open_page(browser, script, touch=True)
    page.goto(BASE + "?brief")
    for viewport in (WIDE, NARROW):
        page.set_viewport_size(viewport)
        expect(page.get_by_role("navigation")).to_have_count(0)
        expect(page.get_by_role("button")).to_have_count(0)
        link = page.get_by_role("link", name="返回海湾")
        expect(link).to_be_in_viewport(ratio=1)
        assert link.bounding_box()["height"] >= 44
    capture(page, script.stem + "-brief")
    link.tap()
    expect(page.get_by_role("heading", name="海湾 · 观察手册")).to_be_visible()
    print(script.stem, "short page OK")
    page.context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path)
    parser.add_argument("--candidate", type=Path, default=HERE / "after.js")
    args = parser.parse_args()
    captures = args.captures
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        print(platform.system(), platform.version(), platform.python_version(), version("playwright"), browser.version)
        for before, script in ((True, HERE / "navigation.js"), (False, args.candidate)):
            observations = [round_trip(browser, script, shown) for shown in (False, True)]
            expected = [[(visible, 24, 28, True) for visible in (shown, False, False, shown, shown)]
                        for shown in (False, True)]
            short_page(browser, script)
            if before:
                assert all(actual != target for actual, target in zip(observations, expected))
            else:
                assert observations == expected, observations
                toggle_and_resize(browser, script)
                touch_and_history(browser, script)
        browser.close()
