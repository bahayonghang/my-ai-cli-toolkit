"""Opt-in offline browser replay. Pass an actual scaffold directory and a fresh evidence directory."""

import json
from pathlib import Path
import sys
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree


def replay(browser, work, output):
    output.mkdir()
    context = browser.new_context(offline=True, viewport={"width": 1280, "height": 800})
    requests, errors = [], []
    def record(request):
        url = urlsplit(request.url)
        requests.append(url.scheme + ("://" + url.netloc if url.netloc else ""))

    context.on("request", record)
    page = context.new_page()
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto((work / "index.html").as_uri())
    art, seed, swell, frame = [page.locator(f"#{key}") for key in ("art", "seed", "swell", "frame")]

    def pixels():
        art.evaluate("img => img.decode()")
        return art.screenshot()

    first = None
    for width in (1280, 1440, 851, 850, 768, 390, 320):
        page.set_viewport_size({"width": width, "height": 800})
        page.evaluate("document.fonts.ready")
        data = page.evaluate("""() => ({
          width: innerWidth, height: innerHeight, scroll: scrollY,
          overflow: document.documentElement.scrollWidth - innerWidth,
          art: document.querySelector('img').getBoundingClientRect(),
          save: document.querySelector('#save').getBoundingClientRect()
        })""")
        print(json.dumps(data))
        assert data["scroll"] == data["overflow"] == 0
        page.screenshot(path=output / f"view-{width}.png")
        if first is None:
            first = pixels()

    page.set_viewport_size({"width": 1280, "height": 800})
    assert pixels() == first
    seed.fill("48")
    changed = pixels()
    assert changed != first
    swell.press("End")
    raised = pixels()
    assert raised != changed
    frame.press("End")
    selected = pixels()
    assert selected != raised
    with page.expect_download() as download:
        page.locator("#save").click()
    assert download.value.suggested_filename == "tide-v1-48-100-119.svg"
    image = output / download.value.suggested_filename
    download.value.save_as(image)
    assert image.read_text(encoding="utf-8") == unquote(art.get_attribute("src").split(",", 1)[1])
    root = ElementTree.parse(image).getroot()
    assert (root.get("width"), root.get("height")) == ("1200", "960")
    still = context.new_page()
    still.set_viewport_size({"width": 1200, "height": 960})
    still.goto(image.as_uri())
    assert still.locator("svg").is_visible()
    still.screenshot(path=output / "reopened.png")
    still.close()

    page.locator("[type=reset]").click()
    assert [control.input_value() for control in (seed, swell, frame)] == ["47", "55", "0"]
    assert pixels() == first
    page.reload()
    assert pixels() == first
    play = page.locator("#play")
    play.click()
    page.wait_for_function("document.querySelector('#frame').value !== '0'", timeout=3000)
    play.click()
    paused = pixels()
    page.wait_for_timeout(330)
    assert pixels() == paused
    play.click()
    page.set_viewport_size({"width": 390, "height": 320})
    page.evaluate("scrollTo(0, document.body.scrollHeight)")
    page.wait_for_function("document.querySelector('#play').textContent === '播放'", timeout=3000)
    stopped = frame.input_value()
    page.evaluate("scrollTo(0, 0)")
    page.set_viewport_size({"width": 1280, "height": 800})
    page.wait_for_timeout(330)
    assert frame.input_value() == stopped
    play.click()
    assert play.inner_text() == "暂停"
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_function("document.querySelector('#play').disabled")
    paused = pixels()
    page.wait_for_timeout(330)
    assert pixels() == paused
    frame.press("Home")
    assert pixels() == first
    page.get_by_text("初始静帧").click()
    page.wait_for_url("**/still.svg")
    page.go_back()
    assert pixels() == first

    fallback = browser.new_page(offline=True, java_script_enabled=False,
                                viewport={"width": 1280, "height": 800})
    fallback.goto((work / "index.html").as_uri())
    assert fallback.locator("form").is_hidden()
    assert fallback.locator("#art").screenshot() == first
    fallback.screenshot(path=output / "static.png")
    assert not errors, errors
    # Edge opens its own local download UI when saving the SVG.
    assert not set(requests) - {"file", "data", "edge://downloads-hub", "edge://fileicon",
                                "edge://resources"}, set(requests)
    print(browser.version, "offline replay passed", sorted(set(requests)))
    context.close()


if __name__ == "__main__":
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        # This replay compares exact PNG bytes for a static SVG. GPU compositing
        # can round the same edge differently after a viewport resize.
        edge = p.chromium.launch(channel="msedge", headless=True, args=["--disable-gpu"])
        try:
            gpu = edge.new_browser_cdp_session().send("SystemInfo.getInfo")["gpu"]
            print("2D SVG rasterization", gpu["featureStatus"]["rasterization"])
            replay(edge, *(Path(arg).resolve() for arg in sys.argv[1:]))
        finally:
            edge.close()
