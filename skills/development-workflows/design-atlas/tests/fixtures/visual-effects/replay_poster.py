"""Explicit offline replay. Pass a real scaffold and a fresh evidence directory."""

import hashlib
import json
from pathlib import Path
import shutil
import sys
from urllib.parse import urlsplit

from PIL import Image
from playwright.sync_api import sync_playwright

WIDTHS = (1280, 1440, 761, 760, 768, 390, 320)
EXHIBIT = "候鸟来信"
DESCRIPTION = ("在芦苇荡里寻找冬日来客的足迹，", "跟随 Field Notes 记录丹顶鹤的一天。")


def customize(work, target):
    target.mkdir()
    for filename in ("index.html", "manifest.json", "poster.js", "README.md"):
        shutil.copyfile(work / filename, target / filename)
    readme = target / "README.md"
    original = readme.read_text(encoding="utf-8")
    readme.write_text(original.replace("过境 · In Passage", "候鸟来信 · Air Mail"), encoding="utf-8")
    source = target / "index.html"
    html = source.read_text(encoding="utf-8")
    # A second commission. No price, registration URL or year in the brief.
    for original, revised in (
        ('width="1080" height="1440"', 'width="1200" height="1500"'),
        ('data-cranes="1"', 'data-cranes="2"'), ("#d74c2d", "#eda635"),
        ("一只丹顶鹤掠过朱红落日", "两只丹顶鹤掠过金色落日"),
        ("湿地观察展", "冬季特展"), ("过境", EXHIBIT), ("IN PASSAGE", "AIR MAIL"),
        ("从芦苇荡到浅滩，沿北岸读懂候鸟的迁徙。", "<br>".join(DESCRIPTION)),
        ("11 月 16 日", "12 月 7 日"), ("09:00–17:00", "10:00–16:00"),
        ("北岸自然馆", "北岸自然馆 · B 厅"),
    ):
        assert original in html, original
        html = html.replace(original, revised)
    source.write_text(html, encoding="utf-8")
    receipt = target / "manifest.json"
    data = json.loads(receipt.read_text(encoding="utf-8"))
    data["parameters"].update(width=1200, height=1500, sun="#eda635", cranes=2)
    data["source"] = data["source"].replace("In Passage", "Air Mail")
    receipt.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def open_page(page, path):
    page.set_viewport_size({"width": 1280, "height": 800})
    page.goto(path.as_uri())
    page.evaluate("document.fonts.ready")
    page.evaluate("scrollTo(0, 0)")


def measure(page, output, name, target):
    for width in WIDTHS:
        page.set_viewport_size({"width": width, "height": 800})
        metrics = page.evaluate("""selector => ({
            width: innerWidth, scroll: scrollY, overflow: document.documentElement.scrollWidth - innerWidth,
            action: document.querySelector(selector).getBoundingClientRect(),
            art: document.querySelector("canvas, img").getBoundingClientRect()
        })""", target)
        print(name, json.dumps(metrics))
        assert metrics["overflow"] == metrics["scroll"] == 0
        if width == 1280:
            assert 0 < metrics["action"]["bottom"] <= 800
        page.screenshot(path=output / f"{name}-{width}.png")
    page.set_viewport_size({"width": 1280, "height": 800})


def export(page, folder, output, name, dimensions):
    open_page(page, folder / "index.html")
    save = page.get_by_role("button", name="导出 PNG")
    assert save.is_visible(), page.locator("#status").inner_text()
    assert page.locator("h1").inner_text() == ("过境" if name == "passage" else EXHIBIT)
    measure(page, output, name, "button")
    guide = page.get_by_role("checkbox", name="显示安全区")
    guide.check()
    page.screenshot(path=output / f"{name}-safe.png")
    raw = page.locator("canvas").evaluate("""async canvas => {
        const data = canvas.getContext("2d").getImageData(0, 0, canvas.width, canvas.height).data;
        return Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", data)));
    }""")
    with page.expect_download(timeout=20000) as download:
        save.press("Enter")
    assert download.value.suggested_filename == "poster-%dx%d.png" % dimensions
    png = output / f"{name}.png"
    download.value.save_as(png)
    guide.uncheck()
    assert page.locator("canvas").is_visible()
    # Independent decoder, no HTML, styles or fonts in the file path.
    with Image.open(png) as image:
        assert image.format == "PNG" and image.size == dimensions
        decoded = image.convert("RGBA")
        assert hashlib.sha256(decoded.tobytes()).digest() == bytes(raw)
        assert decoded.getcolors(100) is None
    print(png.name, dimensions, "RGBA identical", bytes(raw).hex())


def check_fallback(browser, revised, output):
    page = browser.new_page(offline=True, java_script_enabled=False)
    open_page(page, revised / "index.html")
    assert page.locator("canvas").is_hidden() and page.locator("button").is_hidden()
    for text in (EXHIBIT, "AIR MAIL", *DESCRIPTION, "北岸自然馆 · B 厅", "10:00–16:00"):
        assert text in page.locator("article").inner_text()
    page.screenshot(path=output / "no-script.png")
    page.close()


def check_bad_copy(page, revised, output):
    # Keep the selected work intact. A rejected layout cannot offer a stale PNG.
    rejected = output / "overlong"
    shutil.copytree(revised, rejected)
    source = rejected / "index.html"
    text = source.read_text(encoding="utf-8")
    source.write_text(text.replace(EXHIBIT, "冬日北岸候鸟观察与自然笔记专题展览"), encoding="utf-8")
    open_page(page, source)
    assert "文字越界" in page.locator("#status").inner_text()
    assert page.locator("button").is_hidden()
    open_page(page, revised / "index.html")
    assert page.locator("button").is_visible()


def check_embed(browser, output):
    page = browser.new_page(offline=True, java_script_enabled=False)
    host = output / "event.html"
    shutil.copyfile(Path(__file__).with_name("poster-event.html"), host)
    open_page(page, host)
    img = page.locator("img")
    assert img.evaluate("img => img.naturalWidth") == 1200
    measure(page, output, "event", "summary")
    action = page.get_by_text("查看展讯海报说明")
    detail = page.get_by_text("两只丹顶鹤掠过金色落日", exact=False)
    action.click()
    assert detail.is_visible()
    action.click()
    assert detail.is_hidden()
    # Even without images or scripts the host owns every fact and operation.
    for width in (1280, 390, 320):
        page.set_viewport_size({"width": width, "height": 800})
        img.evaluate("img => {img.hidden = true}")
        body = page.locator("main").inner_text()
        for text in (EXHIBIT, "AIR MAIL", *DESCRIPTION, "12 月 7 日", "10:00–16:00", "北岸自然馆 · B 厅"):
            assert text in body
        action.press("Enter")
        assert detail.is_visible()
        page.screenshot(path=output / f"event-text-{width}.png")
        action.press("Space")
        assert detail.is_hidden()
    page.close()


def replay(browser, work, output):
    if output.is_relative_to(work):
        raise ValueError("Keep the new evidence directory outside the scaffold.")
    output.mkdir()
    context = browser.new_context(offline=True, viewport={"width": 1280, "height": 800})
    errors, urls = [], set()
    context.on("request", lambda req: urls.add(urlsplit(req.url).scheme))
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    export(page, work, output, "passage", (1080, 1440))
    revised = output / "air-mail"
    customize(work, revised)
    export(page, revised, output, "air-mail", (1200, 1500))
    check_bad_copy(page, revised, output)
    check_fallback(browser, revised, output)
    check_embed(browser, output)
    assert not errors, errors
    assert urls <= {"file", "blob", "data", "edge"}, urls
    print(browser.version, "offline", sorted(urls))
    context.close()


if __name__ == "__main__":
    with sync_playwright() as playwright:
        edge = playwright.chromium.launch(channel="msedge", headless=True)
        try:
            replay(edge, *(Path(arg).resolve() for arg in sys.argv[1:]))
        finally:
            edge.close()
