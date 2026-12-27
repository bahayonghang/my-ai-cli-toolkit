"""Offline Chrome replay for the rush queue. Run separately with Playwright."""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


HERE = Path(__file__).resolve().parent
URL = "https://bindery.invalid/"
ORIGINAL = ["reed", "atlas", "echo"]


def queue_page(browser, script):
    context = browser.new_context(offline=True, viewport={"width": 840, "height": 680})
    page = context.new_page()

    def local(route):
        if route.request.url == URL:
            route.fulfill(path=HERE / "index.html")
        elif route.request.url == URL + "list.js":
            route.fulfill(path=HERE / script)
        else:
            route.fulfill(content_type="text/html", body="<title>Pause</title>")

    page.route("**/*", local)
    page.add_init_script("""
        Object.defineProperty(navigator, 'clipboard', {
            value: {writeText: async text => { window.payload = text }}
        });
        // Count outstanding page work only. Chrome's native animation list is checked separately.
        window.scheduled = new Set();
        for (const [start, stop] of [['setTimeout', 'clearTimeout'],
                                     ['setInterval', 'clearInterval'],
                                     ['requestAnimationFrame', 'cancelAnimationFrame']]) {
            const schedule = window[start], cancel = window[stop];
            window[start] = (callback, ...args) => {
                const id = schedule((...params) => {
                    if (start !== 'setInterval') scheduled.delete(start + id);
                    callback(...params);
                }, ...args);
                scheduled.add(start + id);
                return id;
            };
            window[stop] = id => { scheduled.delete(start + id); cancel(id); };
        }
        window.visibilityLog = [];
        document.addEventListener('visibilitychange', () => visibilityLog.push(document.visibilityState));
        window.inFlight = [];
        document.addEventListener('pointermove', event => {
            if (event.buttons) inFlight.push(document.getAnimations().length);
        });
    """)
    page.set_default_timeout(4000)
    page.goto(URL)
    return page


def order(page):
    return page.locator("ol li:visible").evaluate_all("rows => rows.map(row => row.id)")


def change(page, value):
    field = page.locator("#sheets")
    field.fill(str(value))
    field.press("Enter")


def grab(page):
    box = page.locator("#atlas .handle").bounding_box()
    x = box["x"] + box["width"] / 2
    y = box["y"] + box["height"] / 2
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x, y + 75)
    page.mouse.move(x, y - 75)


def reverse_and_cancel(page, reduced, fixed, captures):
    page.emulate_media(reduced_motion="reduce" if reduced else "no-preference")
    page.goto(URL)
    quantity = page.locator("#atlas .count")
    assert quantity.inner_text() == "99"
    edge = quantity.bounding_box()["x"]
    change(page, 100)
    change(page, 98)
    grab(page)
    if fixed:
        assert page.get_by_role("status").inner_text() == "Position 1"
        assert order(page) == ORIGINAL
    page.keyboard.press("Escape")
    page.mouse.up()
    page.wait_for_timeout(600)
    mode = ("after" if fixed else "before") + ("-reduced" if reduced else "")
    if captures:
        page.screenshot(path=captures / (mode + ".png"))
    focus = page.evaluate("document.activeElement.closest('li')?.id")
    visual = quantity.inner_text()
    semantic = quantity.aria_snapshot()
    page.locator("#atlas .copy").click()
    copied = page.evaluate("window.payload")
    moving = page.evaluate("inFlight")
    print(mode, order(page), focus, visual, semantic, copied, "active on reverse", moving)
    assert moving and bool(moving[-1]) == (not reduced or not fixed)
    if fixed:
        assert order(page) == ORIGINAL and focus == "atlas"
        assert quantity.bounding_box()["x"] == edge
        assert not page.evaluate("scheduled.size")
        assert visual == copied == "98" and semantic == '- text: "98"'
    else:
        assert order(page) != ORIGINAL and focus != "atlas"
        assert visual == copied == "100" and semantic == '- text: "100"'
    page.locator("#sample").click()
    assert page.locator("#rate").inner_text() == "98"
    assert page.locator("table").inner_text().split() == [
        "Feed", "rate", "98", "sheets/min", "Offset", "−2.50", "mm", "Run", "time", "28", "min"
    ]
    assert not page.evaluate("document.getAnimations().length")


def delete_failure(page, fixed):
    page.goto(URL)
    button = page.locator("#atlas .delete")
    button.focus()
    page.keyboard.press("Enter")
    page.keyboard.press("Enter")
    page.wait_for_timeout(250)
    assert page.get_by_role("status").inner_text() == "atlas is locked"
    assert not page.evaluate("scheduled.size")
    print("failed delete", order(page))
    if fixed:
        assert order(page) == ORIGINAL and button.is_enabled()
        assert button.evaluate("node => node === document.activeElement")
    else:
        assert order(page) == ["reed", "echo"]


def keyboard(page):
    page.locator("#atlas .handle").focus()
    for key, expected in (("ArrowDown", ["reed", "echo", "atlas"]), ("ArrowUp", ORIGINAL)):
        for action in ("Space", key, "Enter"):
            page.keyboard.press(action)
        assert order(page) == expected
        assert page.evaluate("document.activeElement.closest('li')?.id") == "atlas"
    for action in ("Space", "ArrowUp", "Escape"):
        page.keyboard.press(action)
    assert order(page) == ORIGINAL
    print("keyboard drop, reverse and cancel", order(page))


def interrupt(page):
    page.emulate_media(reduced_motion="no-preference")
    page.goto(URL)
    for _ in range(10):
        change(page, 100)
        change(page, 98)
    assert page.evaluate("document.getAnimations().length") == 1
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_function("!document.getAnimations().length")
    assert page.locator("#atlas .count").inner_text() == "98"
    page.emulate_media(reduced_motion="no-preference")
    change(page, 100)
    change(page, 98)
    grab(page)
    assert page.evaluate("inFlight.at(-1)") == 1
    page.goto("https://away.invalid/")
    page.mouse.up()
    page.go_back(wait_until="commit")
    page.wait_for_function("visibilityLog.at(-1) === 'visible'")
    assert page.evaluate("visibilityLog") == ["hidden", "visible"]
    assert page.get_by_role("status").inner_text() == "Move cancelled"
    assert page.locator("#atlas .count").inner_text() == "98"
    assert order(page) == ORIGINAL
    print("10 reversals, live reduced motion, hide and resume", page.evaluate("visibilityLog"))
    page.evaluate("""() => {
        window.changes = 0;
        new MutationObserver(() => changes++).observe(document.body,
            {attributes: true, childList: true, subtree: true, characterData: true});
    }""")
    page.wait_for_timeout(1000)
    idle = page.evaluate("[changes, document.getAnimations().length, scheduled.size]")
    print("idle DOM changes, animations, pending callbacks", idle)
    assert idle == [0, 0, 0]


def replay(browser, script, captures):
    page = queue_page(browser, script)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    fixed = script == "after.js"
    try:
        for reduced in (False, True):
            reverse_and_cancel(page, reduced, fixed, captures)
            delete_failure(page, fixed)
        if fixed:
            keyboard(page)
            interrupt(page)
        assert not errors, errors
    finally:
        page.context.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path)
    args = parser.parse_args()
    if args.captures:
        args.captures.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome", ignore_default_args=["--disable-back-forward-cache"])
        try:
            print("Chrome", browser.version)
            for script in ("list.js", "after.js"):
                replay(browser, script, args.captures)
        finally:
            browser.close()
