"""Opt-in Chrome replay. Supply an optional external directory for screenshots."""

import io
import sys
from pathlib import Path

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright


FIXTURE = Path(__file__).with_name("index.html")
URL = "https://proof.invalid/"
OUTPUT = Path(sys.argv[1]) if sys.argv[1:] else None


def snapshot(page, name):
    raw = page.screenshot(path=OUTPUT / f"{name}.png" if OUTPUT else None)
    return Image.open(io.BytesIO(raw)).convert("RGB")


def running(page):
    return page.evaluate("document.getAnimations().length")


def reachable(button):
    return button.evaluate("""button => {
        const {x, y, width, height} = button.getBoundingClientRect();
        const samples = d => [8, d / 2, d - 8];
        return samples(width).every(dx => samples(height).every(dy =>
          document.elementFromPoint(x + dx, y + dy) === button));
    }""")


def verify_theme(page, theme):
    page.emulate_media(color_scheme=theme, reduced_motion="no-preference")
    feature = page.locator("#feature button")
    row = page.locator("#row button")
    page.goto(URL + "?before")
    for button in (feature, row):
        box = button.bounding_box()
        page.mouse.click(box["x"] + 12, box["y"] + 12)
        assert not reachable(button) and button.get_attribute("aria-pressed") == "false"
    page.mouse.move(2, 2)
    assert running(page) == 2
    snapshot(page, theme + "-before")

    page.goto(URL)
    assert page.locator("#feature").inner_text() == page.locator("#row").inner_text()
    page.keyboard.press("Tab")
    assert feature.evaluate("b => b.matches(':focus-visible') && getComputedStyle(b).outlineStyle === 'solid'")
    assert running(page) == 1 and reachable(feature) and reachable(row)
    page.wait_for_function("document.getAnimations()[0]?.currentTime >= 450")
    wave = snapshot(page, theme + "-wave")
    page.wait_for_function("!document.getAnimations().length")
    still = snapshot(page, theme + "-still")
    diff = ImageChops.difference(wave, still).getbbox()
    box = page.locator("#feature").bounding_box()
    assert diff and box["y"] <= diff[1] < diff[3] <= box["y"] + 16, diff
    assert box["x"] <= diff[0] < diff[2] <= box["x"] + box["width"]
    assert feature.evaluate("b => b.matches(':focus-visible')")
    page.keyboard.press("Enter")
    assert row.get_attribute("aria-pressed") == "true"
    page.keyboard.press("Tab")
    page.keyboard.press("Space")
    assert feature.get_attribute("aria-pressed") == "false" and running(page) == 0

    for _ in range(6):
        feature.hover()
        assert running(page) == 1
        row.hover()
        assert running(page) == 0
    for switch in ("filter", "graphics", "budget", "solid"):
        toggle = page.locator("#" + switch)
        toggle.focus()
        feature.hover()
        assert running(page) == 1
        page.keyboard.press("Space")
        assert running(page) == 0
        row.hover()
        feature.hover()
        assert running(page) == 0
        assert reachable(feature) and reachable(row)
        page.keyboard.press("Space")
        row.hover()
    for preference in ({"reduced_motion": "reduce"}, {"forced_colors": "active"}):
        feature.hover()
        assert running(page) == 1
        page.emulate_media(**preference)
        page.wait_for_function("!document.getAnimations().length")
        row.click()
        assert row.get_attribute("aria-pressed") == "true"
        feature.click()
        assert row.get_attribute("aria-pressed") == "false" and running(page) == 0
        snapshot(page, theme + "-" + next(iter(preference)))
        page.emulate_media(reduced_motion="no-preference", forced_colors="none")
        row.hover()
    print(theme, "before=2 blocked, changed pixel bounds", diff, "keyboard, pointer and overrides passed")


def verify_visibility(page, disabled):
    page.goto(URL)
    if disabled:
        page.locator("#filter").uncheck()
        page.locator("#graphics").uncheck()
        page.emulate_media(reduced_motion="reduce")
    page.evaluate("""() => {
      window.events = [];
      document.addEventListener('visibilitychange', () =>
        events.push([document.visibilityState, document.getAnimations().length]));
      window.addEventListener('pageshow', e => events.push(['restored', e.persisted]));
    }""")
    feature = page.locator("#feature button")
    row = page.locator("#row button")
    feature.hover()
    assert running(page) == (0 if disabled else 1)
    page.goto(URL + "away")
    page.go_back(wait_until="commit")
    events = page.evaluate("window.events")
    assert events == [["hidden", 0], ["visible", 0], ["restored", True]], events
    assert running(page) == 0
    row.click()
    assert row.get_attribute("aria-pressed") == "true"
    if disabled:
        feature.click()
        assert running(page) == 0 and row.get_attribute("aria-pressed") == "false"
        snapshot(page, "disabled-return")
        page.emulate_media(reduced_motion="no-preference")
        print("disabled", events, "still operable")
        return
    page.locator("#remove").focus()
    feature.hover()
    assert running(page) == 1
    page.keyboard.press("Enter")
    assert feature.count() == running(page) == 0 and row.evaluate("b => b.matches(':focus')")
    page.keyboard.press("Space")
    assert row.get_attribute("aria-pressed") == "false"
    print("visibility", events, "unmounted, queue still works")


def verify_touch(page):
    page.goto(URL)
    feature = page.locator("#feature button")
    row = page.locator("#row button")
    feature.tap()
    assert row.get_attribute("aria-pressed") == "true" and running(page) == 0
    row.tap()
    assert feature.get_attribute("aria-pressed") == "false" and running(page) == 0
    snapshot(page, "touch")
    print("touch first tap passed")


def serve(route):
    if route.request.url in (URL, URL + "?before"):
        route.fulfill(path=FIXTURE, content_type="text/html; charset=utf-8")
    elif route.request.url == URL + "away":
        route.fulfill(body="<title>Archive</title>", content_type="text/html")
    else:
        route.abort()


def main():
    with sync_playwright() as api:
        browser = api.chromium.launch(channel="chrome", headless=True,
                                      ignore_default_args=["--disable-back-forward-cache"])
        print("Chrome", browser.version)
        for touch, width, height in ((False, 1040, 760), (True, 390, 844)):
            context = browser.new_context(offline=True, has_touch=touch,
                                          viewport={"width": width, "height": height})
            # Fulfil the entire origin locally. file:// is ineligible for the history cache.
            context.route("**/*", serve)
            page = context.new_page()
            page.set_default_timeout(5000)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            if touch:
                verify_touch(page)
            else:
                for theme in ("light", "dark"):
                    verify_theme(page, theme)
                verify_visibility(page, disabled=True)
                verify_visibility(page, disabled=False)
            assert not errors, errors
            context.close()
        browser.close()


if __name__ == "__main__":
    main()
