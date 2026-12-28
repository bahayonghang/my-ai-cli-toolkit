"""#216. Optional browser regression. See reports/216.md for prerequisites."""
from pathlib import Path
from collections import Counter
import json
import re
import sys
from urllib.parse import urlsplit

from browser_replay import browser_replay, log

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from font_transfer import initial_transfer


def offline(browser):
    page = browser.new_page(viewport={"width": 320, "height": 800})
    urls = []
    page.on("request", lambda request: urls.append(request.url))
    page.goto((DEMO / "index.html").as_uri())
    phase = page.get_by_label("Font state")
    action = page.get_by_role("button", name="View ticket")
    language = page.get_by_text("Chinese", exact=False).first
    readout = page.locator("#measure")
    initial = readout.inner_text()
    top = action.bounding_box()["y"]
    assert initial
    page.keyboard.press("Tab")
    expect(phase).to_be_focused()
    phase.press("ArrowDown")
    assert readout.inner_text() != initial
    assert action.bounding_box()["y"] > top
    phase.press("Home")
    expect(readout).to_have_text(initial)
    controls = ("Reserve two lines", "Include 中", "Use system Han")
    for label in controls:
        control = page.get_by_label(label)
        control.press("Space")
        expect(control).to_be_checked()
    expect(language).to_contain_text("中")
    expect(page.locator("#coverage")).to_contain_text("system")
    anchored = action.bounding_box()["y"]
    phase.press("ArrowDown")
    assert action.bounding_box()["y"] == anchored
    phase.press("End")
    expect(page.locator("#state")).to_contain_text("Failed")
    action.press("Enter")
    expect(page.locator("#result")).to_contain_text("East")
    page.get_by_role("button", name="Reset").press("Enter")
    expect(phase).to_have_value("fallback")
    for label in controls:
        expect(page.get_by_label(label)).not_to_be_checked()
    expect(readout).to_have_text(initial)
    expect(language).not_to_contain_text("中")
    expect(page.locator("#result")).to_be_empty()
    assert action.bounding_box()["y"] == top
    phase.press("ArrowDown")
    assert action.bounding_box()["y"] > top
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert all(url.startswith("file:") for url in urls)
    log("Offline keyboard, failure, reset and narrow viewport passed")
    page.close()


def snapshot(page, cdp):
    root = cdp.send("DOM.getDocument")["root"]["nodeId"]

    def fonts(selector):
        node = cdp.send("DOM.querySelector", {"nodeId": root, "selector": selector})
        used = cdp.send("CSS.getPlatformFontsForNode", node)["fonts"]
        return [font["postScriptName"] for font in used if font["glyphCount"]]

    layout = page.evaluate("""() => {
        const title = document.querySelector('#departure');
        const rect = title.getBoundingClientRect();
        const leading = parseFloat(getComputedStyle(title).lineHeight);
        const {x,y} = document.querySelector('#action').getBoundingClientRect();
        const range = document.createRange();
        range.setStart(title.firstChild, 0);
        range.setEnd(title.firstChild, 5);
        return {width: range.getBoundingClientRect().width, container: rect.width,
                leading, lines: rect.height / leading, button: [x,y],
                faces: [...document.fonts].map(face => [face.family,face.status])};
    }""")
    return {**layout, "font": fonts("#departure"), "mark": fonts("#mark"),
            "fare": fonts("strong"), "stop": fonts("#stop")}


def navigate(browser, variant):
    with serve(variant) as (url, gate, sent):
        context = browser.new_context(viewport={"width": 780, "height": 745}, service_workers="block")
        page = context.new_page()
        cdp = context.new_cdp_session(page)
        for domain in ["DOM", "CSS", "Network"]:
            cdp.send(domain + ".enable")
        cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
        requests = {}
        cached = set()

        def start(event):
            if event["type"] == "Font":
                request = event["request"]
                assert request["url"].startswith(url)
                requests[event["requestId"]] = {
                    "path": urlsplit(request["url"]).path,
                    "preload": request.get("isLinkPreload", False),
                }

        def response(event):
            key, details = event["requestId"], event["response"]
            if key in requests:
                requests[key]["status"] = details["status"]
                if any(details.get(k) for k in ("fromDiskCache", "fromServiceWorker", "fromPrefetchCache")):
                    cached.add(key)

        def finish(event):
            key = event["requestId"]
            if key in requests:
                requests[key]["bytes"] = event.get("encodedDataLength")
                if "errorText" in event:
                    requests[key]["failure"] = event["errorText"]

        cdp.on("Network.requestWillBeSent", start)
        cdp.on("Network.responseReceived", response)
        cdp.on("Network.requestServedFromCache", lambda e: cached.add(e["requestId"]))
        cdp.on("Network.loadingFinished", finish)
        cdp.on("Network.loadingFailed", finish)
        page.goto(url, wait_until="domcontentloaded")
        page.wait_for_function("document.fonts.status === 'loading'")
        page.evaluate("() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)))")
        before = snapshot(page, cdp)
        gate.set()
        page.wait_for_load_state()
        page.evaluate("() => document.fonts.ready")
        page.evaluate("""async () => {
            const rect = () => document.querySelector('#action').getBoundingClientRect().y;
            let last = rect(), stable = 0;
            for (let i = 0; i < 60; i++) {
                await new Promise(requestAnimationFrame);
                stable = rect() === last ? stable + 1 : 0;
                if (stable === 3) return;
                last = rect();
            }
            throw Error("Layout unstable");
        }""")
        after = snapshot(page, cdp)
        cdp.send("Network.disable")
        text = page.locator("body").inner_text()
        assert page.locator("html").get_attribute("lang") == variant.split("-")[0]
        if variant.startswith("en"):
            expected = ["中"] if variant in ("en-han", "en-system") else []
            assert re.findall("[一-鿿]", text) == expected, text
        assert "¥18.50" in text and "11:11 EAST" in text
        assert page.locator("strong").evaluate("e => getComputedStyle(e).fontWeight") == "700"
        assert after["fare"] and after["stop"]
        rows = [("cache" if key in cached else "network", row.get("bytes"))
                for key, row in requests.items()]
        if Counter(sent) != Counter((r["path"], r.get("bytes")) for r in requests.values()):
            rows.append(("missing", None))
        result = {"variant": variant, "before": before, "after": after,
                  "requests": list(requests.values()), "budget": initial_transfer(rows)}
        print(json.dumps(result, ensure_ascii=False))
        assert result["budget"][1] == "pass"
        page.get_by_role("button", name="View ticket").press("Enter")
        expect(page.locator("#result")).to_contain_text("East")
        page.locator("summary").press("Space")
        expect(page.locator("details p")).to_be_visible()
        context.close()
        return result


def cold_loads(browser):
    assert document("en-han").replace("中".encode(), b"", 1) == document("en")
    plain = navigate(browser, "en")
    han = navigate(browser, "en-han")
    system = navigate(browser, "en-system")
    zh = navigate(browser, "zh")
    for sample in (han, zh):
        assert sorted(r["path"] for r in sample["requests"]) == ["/han.woff2", "/time.woff2"]
        assert sample["after"]["mark"] == ["AtlasHan"]
        assert sample["budget"][0] > plain["budget"][0]
    assert system["requests"] == plain["requests"]
    assert system["after"]["mark"] and system["after"]["mark"] != han["after"]["mark"]
    assert "AtlasHan" not in zh["after"]["stop"]
    assert len(plain["requests"]) == 1 and plain["requests"][0]["preload"]
    assert plain["before"]["font"] != plain["after"]["font"]
    assert plain["after"]["button"][1] > plain["before"]["button"][1]
    assert plain["before"]["lines"] == 1 and plain["after"]["lines"] == 2
    reserved = navigate(browser, "en-reserve")
    assert reserved["before"]["font"] != reserved["after"]["font"]
    assert reserved["before"]["button"] == reserved["after"]["button"]
    failed = navigate(browser, "en-failed")
    assert ["Clock", "error"] in failed["after"]["faces"]
    for field in ["font", "width", "lines", "button"]:
        assert failed["before"][field] == failed["after"][field]
    retry = navigate(browser, "en-retry")
    assert [row["path"] for row in retry["requests"]] == ["/bad.woff2", "/time.woff2"]
    assert retry["after"]["font"] == plain["after"]["font"]


if __name__ == "__main__":
    with browser_replay("font-loading") as options:
        from playwright.sync_api import expect, sync_playwright
        from font_fixture import DEMO, document, serve

        with sync_playwright() as playwright:
            chromium = playwright.chromium.launch(**options)
            log("Chromium", chromium.version)
            offline(chromium)
            cold_loads(chromium)
            chromium.close()
