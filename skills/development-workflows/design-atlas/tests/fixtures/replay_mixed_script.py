"""Offline #214 replay. Run directly with Playwright's headless Chromium."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from browser_replay import UnsupportedReplay, browser_replay, log


DEMO = Path(__file__).resolve().parents[2] / "assets/reference/mixed-script/index.html"


def punctuation(page):
    title = page.get_by_role("heading", name="山径明天开放。")
    sample = title.get_by_text("山径明天开放。", exact=True)

    def center():
        box = title.bounding_box()
        line = sample.bounding_box()
        return line["x"] + line["width"] / 2 - box["x"] - box["width"] / 2

    assert abs(center()) < 0.1
    page.keyboard.press("Tab")
    option = page.get_by_label("单行标题显得偏左")
    expect(option).to_be_focused()
    page.keyboard.press("Space")
    assert center() > 0.5
    expect(title).to_have_text("山径明天开放。")
    log("Title shift", center())
    for control in ("模拟反向布局", "缩窄标题"):
        toggle = page.get_by_label(control)
        toggle.press("Space")
        assert abs(center()) < 0.1
        if control == "缩窄标题":
            assert title.bounding_box()["height"] > 50
        else:
            expect(title).to_have_css("direction", "rtl")
        toggle.press("Space")
        assert center() > 0.5
    page.get_by_role("button", name="复位").press("Enter")
    expect(option).not_to_be_checked()
    expect(page.get_by_role("status").first).to_contain_text("未偏移")
    assert abs(center()) < 0.1


def wrapping(page):
    widths = page.get_by_role("radio")
    protect = page.get_by_label("只保护“临时入口”")
    passage = page.get_by_text("请从松林出发", exact=False)
    original = "请从松林出发，沿着溪谷缓坡前行，找到临时入口后出示电子票。全程约 10 km，中途可在西亭补水。若遇大雨，原路返回入口并提醒后面的队伍。"

    def lines(width):
        expect(passage).to_have_text(original)
        assert passage.bounding_box()["width"] == width
        assert passage.evaluate("p => p.scrollWidth <= p.clientWidth")
        assert page.get_by_text("10 km", exact=True).evaluate("e => e.getClientRects().length == 1")
        text = page.get_by_label("各行末尾").inner_text()
        log(width, text)
        return text

    for index, width in enumerate((320, 390, 640)):
        if index:
            widths.nth(index - 1).press("ArrowRight")
        baseline = lines(width)
        phrase = page.get_by_text("临时入口", exact=True)
        if width == 320:
            assert phrase.evaluate("e => e.getClientRects().length") == 2
        protect.press("Space")
        trial = lines(width)
        assert phrase.evaluate("e => e.getClientRects().length") == 1
        if width == 320:
            assert "临时" in baseline and "找到" in trial
            assert baseline != trial
        protect.press("Space")
        assert lines(width) == baseline
    protect.press("Space")
    page.get_by_role("button", name="复位").press("Enter")
    expect(widths.first).to_be_checked()
    expect(protect).not_to_be_checked()
    expect(passage).to_have_css("width", "320px")
    assert "临时" in lines(320)


def spacing(page):
    if not page.evaluate("CSS.supports('text-autospace', 'normal')"):
        raise UnsupportedReplay("CSS text-autospace unsupported")
    compact = page.get_by_text("路线A组", exact=True)
    authored = page.get_by_text("路线 A 组", exact=True)
    option = page.get_by_label("启用自动间距")
    fallback = page.get_by_label("模拟不支持自动间距")

    def widths():
        return [item.bounding_box()["width"] for item in (compact, authored)]

    initial = widths()
    option.press("Space")
    spaced = widths()
    log("Spacing", initial, spaced)
    assert spaced[0] > initial[0] and spaced[1] == initial[1]
    fallback.press("Space")
    assert widths() == initial
    expect(page.get_by_text("模拟不可用", exact=False)).to_be_visible()
    page.get_by_role("button", name="复位").press("Enter")
    expect(fallback).not_to_be_checked()
    expect(option).not_to_be_checked()
    assert widths() == initial


def copy_and_resize(page):
    page.set_viewport_size({"width": 320, "height": 800})
    page.get_by_label("启用自动间距").press("Space")
    page.get_by_label("单行标题显得偏左").press("Space")
    page.get_by_label("只保护“临时入口”").press("Space")
    sink = page.get_by_role("textbox", name="行程备注")
    values = ['ETA("A-07")', "https://example.org/hike?path=A07&day=3", "RIDGE-07-I1",
              "路口 A · بوابة ٣", "−¥1,000.00", "10 km", "路线A组", "路线 A 组",
              "RIDGE-" + "1234567890" * 6, "山径明天开放。", "临时入口"]
    expect(page.get_by_role("link", name=values[1])).to_have_attribute("href", values[1])
    long_value = page.get_by_label("可滚动的长编号")
    long_value.press("ArrowRight")
    expect(long_value).to_be_focused()
    page.wait_for_function("e => e.scrollLeft > 0", arg=long_value.element_handle())
    for value in values:
        token = page.get_by_text(value, exact=True).first
        sink.blur()
        token.evaluate("""element => {
            const range = document.createRange();
            range.selectNodeContents(element);
            getSelection().removeAllRanges();
            getSelection().addRange(range);
        }""")
        assert page.evaluate("getSelection().toString()") == value
        page.keyboard.press("Control+c")
        sink.press("Control+a")
        page.keyboard.press("Control+v")
        assert sink.input_value() == value, value
    log("Selected and pasted", len(values), "values")
    sink.fill("从松林出发，沿着溪谷缓坡前行。" * 6)
    preview = page.get_by_role("listitem")
    expect(preview).to_have_text(sink.input_value())
    assert preview.bounding_box()["height"] > 60
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.get_by_role("button", name="复位").press("Enter")
    expect(sink).to_have_value("从西亭出发，途中补水。")
    expect(long_value).to_have_js_property("scrollLeft", 0, timeout=800)
    expect(preview).to_have_text("从西亭出发，途中补水。")
    expect(page.get_by_label("各行末尾")).to_contain_text("未溢出")
    expect(page.get_by_role("status").first).to_contain_text("未偏移")


def replay(options):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(**options)
        log("Chromium", browser.version)
        page = browser.new_page(viewport={"width": 1000, "height": 800}, offline=True)
        page.set_default_timeout(2000)
        page.goto(DEMO.as_uri())
        punctuation(page)
        wrapping(page)
        spacing(page)
        copy_and_resize(page)
        browser.close()


if __name__ == "__main__":
    with browser_replay("mixed-script") as options:
        from playwright.sync_api import expect, sync_playwright

        replay(options)
