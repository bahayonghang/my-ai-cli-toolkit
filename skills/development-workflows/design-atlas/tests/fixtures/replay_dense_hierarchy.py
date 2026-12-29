"""Offline browser regression for the settings and handover note. See reports/215.md."""
import base64
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from browser_replay import UnsupportedReplay, browser_replay, log


DEMO = Path(__file__).resolve().parents[2] / "assets/reference/dense-hierarchy/index.html"
SETTINGS = {
    "值班交接": "下一班接手时，发送仍在处理的工单清单。",
    "紧急插单": "仅在队列出现最高优先级的工单时提醒。",
    "每日汇总": "每天收班时，列出今天转交和关闭的工单。",
}
OVERRIDE = """
    * { line-height: 1.5 !important; letter-spacing: .12em !important; word-spacing: .16em !important; }
    p { margin-bottom: 2em !important; }
"""


def capture(page, name):
    if directory := os.environ.get("HIERARCHY_SCREENSHOTS"):
        # Playwright full_page crops the right and bottom at real Chrome zoom.
        cdp = page.context.new_cdp_session(page)
        clip = page.evaluate("""() => ({
            x: 0, y: 0, scale: 1, width: innerWidth * devicePixelRatio,
            height: document.documentElement.scrollHeight * devicePixelRatio
        })""")
        shot = cdp.send("Page.captureScreenshot", {"captureBeyondViewport": True, "clip": clip})
        (Path(directory) / f"215-{name}.png").write_bytes(base64.b64decode(shot["data"]))
        cdp.detach()


def check_layout(page):
    failures = page.evaluate("""() => {
        const errors = [];
        if (document.documentElement.scrollWidth > innerWidth) errors.push('horizontal scroll');
        for (const el of document.querySelectorAll("h3, p, label, output, button")) {
            if (el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1)
                errors.push(el.innerText);
        }
        const rows = [...document.querySelectorAll(".settings h3, p, .log-heading, footer")];
        for (const el of rows) {
            const before = el.previousElementSibling || el.parentElement.previousElementSibling;
            if (before && before.getBoundingClientRect().bottom > el.getBoundingClientRect().top)
                errors.push('overlap: ' + el.innerText);
        }
        return errors;
    }""")
    assert not failures, failures


def settings_snapshot(page):
    # Observe layout and accessible names independently of the demo's readout.
    return page.locator(".settings").evaluate("""panel => {
        const rows = [...panel.querySelectorAll("h3, p")];
        const boxes = rows.map(el => el.getBoundingClientRect());
        return {
            gaps: boxes.slice(1).map((box, i) => box.top - boxes[i].bottom),
            styles: rows.map(el => {
                const s = getComputedStyle(el);
                return [el.innerText, s.font, s.color, el.clientWidth, el.clientHeight];
            })
        };
    }""")


def check_alerts(page, enabled):
    for name, description in SETTINGS.items():
        control = page.get_by_role("checkbox", name=name)
        expect(control).to_have_accessible_description(description)
        expect(control).to_be_checked(checked=name in enabled)


def check_settings(page):
    check_alerts(page, {"值班交接"})
    equal = page.get_by_role("radio", name="等距")
    page.keyboard.press("Tab")
    expect(equal).to_be_focused()
    urgent = page.get_by_role("checkbox", name="紧急插单")
    page.keyboard.press("Tab")
    page.keyboard.press("Tab")
    expect(urgent).to_be_focused()
    page.keyboard.press("Space")
    expect(page.get_by_role("log")).to_have_text("已开启紧急插单")
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Shift+Tab")
    before = settings_snapshot(page)
    capture(page, "even")
    assert before["gaps"] == [12, 12, 12, 12, 12], before
    expect(page.get_by_role("status", name="实测间距")).to_have_text("组内 12 px · 组间 12 px")
    check_alerts(page, {"值班交接", "紧急插单"})
    page.keyboard.press("ArrowRight")
    expect(page.get_by_role("radio", name="分组")).to_be_checked()
    after = settings_snapshot(page)
    capture(page, "grouped")
    assert after["gaps"] == [4, 24, 4, 24, 4], after
    assert after["styles"] == before["styles"]
    expect(page.get_by_role("status", name="实测间距")).to_have_text("组内 4 px · 组间 24 px")
    check_alerts(page, {"值班交接", "紧急插单"})
    page.keyboard.press("Tab")
    page.keyboard.press("Tab")
    expect(urgent).to_be_focused()
    page.keyboard.press("Space")
    expect(urgent).not_to_be_checked()
    expect(page.get_by_role("log")).to_have_text("已关闭紧急插单")
    page.keyboard.press("Space")
    expect(urgent).to_be_checked()
    reset = page.get_by_role("button", name="复位")
    for _ in range(5):
        page.keyboard.press("Tab")
    expect(reset).to_be_focused()
    page.keyboard.press("Enter")
    expect(equal).to_be_focused()
    expect(equal).to_be_checked()
    check_alerts(page, {"值班交接"})
    expect(page.get_by_role("log")).to_have_text("模拟值班，无消息发出。")
    assert settings_snapshot(page) == before


def reading_snapshot(page):
    return page.locator("article").evaluate("""article => {
        const paragraphs = [...article.querySelectorAll('p')];
        const a = paragraphs[0].getBoundingClientRect();
        const b = paragraphs[1].getBoundingClientRect();
        return {
            width: a.width, leading: parseFloat(getComputedStyle(paragraphs[0]).lineHeight),
            gap: b.top - a.bottom, text: article.textContent,
            // Plain paragraphs have no padding or borders. Check the displayed
            // line count independently of text fragment geometry.
            lines: paragraphs.map(p => p.clientHeight / parseFloat(getComputedStyle(p).lineHeight)),
        };
    }""")


def check_reading(page):
    # Reset returned focus to the first radio. Pass the three settings to reach width.
    for _ in range(4):
        page.keyboard.press("Tab")
    expect(page.get_by_role("radio", name="中")).to_be_focused()
    initial = reading_snapshot(page)
    page.keyboard.press("ArrowLeft")
    narrow = reading_snapshot(page)
    previous = None
    for width in (240, 440, 640):
        if previous:
            page.keyboard.press("ArrowRight")
        data = reading_snapshot(page)
        assert data["width"] == width and data["leading"] == 24 and data["gap"] == 12, data
        assert data["text"] == narrow["text"]
        zh, en = data["lines"]
        expect(page.get_by_role("status", name="实测正文")).to_have_text(
            f"实宽 {width} px · 行高 24 px · 段距 12 px · 中文 {zh} 行 · 英文 {en} 行")
        check_layout(page)
        capture(page, str(width))
        if previous:
            assert all(a < b for a, b in zip(data["lines"], previous))
        previous = data["lines"]
        log(width, previous)
    page.keyboard.press("Tab")
    page.keyboard.press("Space")
    assert reading_snapshot(page) == dict(data, leading=28)
    page.keyboard.press("Tab")
    page.keyboard.press("Space")
    assert reading_snapshot(page) == dict(data, leading=28, gap=24)
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    expect(page.get_by_role("radio", name="等距")).to_be_focused()
    assert reading_snapshot(page) == initial


def check_reflow(page, name, override=False):
    if override:
        page.add_style_tag(content=OVERRIDE)
        note = page.locator("article p").first
        expect(note).to_have_css("margin-bottom", "32px")
        expect(note).to_have_css("letter-spacing", "1.92px")
        expect(note).to_have_css("word-spacing", "2.56px")
    initial = reading_snapshot(page)
    check_layout(page)
    page.keyboard.press("ArrowRight")
    expect(page.get_by_role("radio", name="分组")).to_be_checked()
    for _ in range(3):
        page.keyboard.press("Tab")
        page.keyboard.press("Space")
    expect(page.get_by_role("log")).to_have_text("已开启每日汇总")
    page.keyboard.press("Tab")
    page.keyboard.press("ArrowLeft")
    narrow = reading_snapshot(page)
    page.keyboard.press("ArrowRight")
    page.keyboard.press("ArrowRight")
    expect(page.get_by_role("radio", name="宽")).to_be_checked()
    wide = reading_snapshot(page)
    assert wide["width"] > narrow["width"] and initial["text"] == wide["text"]
    log(name, wide["width"], wide["leading"], wide["gap"], wide["lines"])
    for _ in range(2):
        page.keyboard.press("Tab")
        page.keyboard.press("Space")
    adjusted = reading_snapshot(page)
    assert adjusted == dict(wide, leading=24 if override else 28, gap=32 if override else 24)
    page.keyboard.press("Tab")
    reset = page.get_by_role("button", name="复位")
    expect(reset).to_be_focused()
    expect(reset).to_be_in_viewport(ratio=1)
    check_layout(page)
    capture(page, name)
    page.keyboard.press("Enter")
    expect(page.get_by_role("radio", name="等距")).to_be_focused()
    assert reading_snapshot(page) == initial
    check_alerts(page, {"值班交接"})
    check_layout(page)


def print_fonts(context, page):
    cdp = context.new_cdp_session(page)
    cdp.send("DOM.enable")
    cdp.send("CSS.enable")
    root = cdp.send("DOM.getDocument")["root"]["nodeId"]
    for selector in ("h3 label", "#urgent", '[role="log"]', "article p", "article p[lang=en]"):
        node = cdp.send("DOM.querySelector", {"nodeId": root, "selector": selector})
        faces = cdp.send("CSS.getPlatformFontsForNode", node)["fonts"]
        log(selector, [f["postScriptName"] for f in faces if f["glyphCount"]])
    cdp.detach()


if __name__ == "__main__":
    with browser_replay("dense-hierarchy", channel="chrome") as options:
        from playwright.sync_api import expect, sync_playwright

        with sync_playwright() as p:
            with p.chromium.launch_persistent_context(
                "", **options, headless=True, offline=True,
                viewport={"width": 1000, "height": 800},
            ) as context:
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.on("requestfailed", lambda request: errors.append(request.failure))
                page.goto(DEMO.as_uri())
                assert page.evaluate("[innerWidth, devicePixelRatio]") == [1000, 1]
                log(context.browser.version)
                print_fonts(context, page)
                check_settings(page)
                check_reading(page)
                page.set_viewport_size({"width": 320, "height": 800})
                check_reflow(page, "320")
                check_reflow(page, "320-spaced", override=True)
                page.set_viewport_size({"width": 1000, "height": 800})
                # Restrict browser settings to this disposable profile.
                prefs = context.new_page()
                prefs.goto("chrome://settings/appearance")
                if not prefs.evaluate("typeof chrome.settingsPrivate?.setDefaultZoom === 'function'"):
                    raise UnsupportedReplay("Chrome zoom settings unavailable")
                prefs.evaluate("chrome.settingsPrivate.setDefaultZoom(2)")
                page.bring_to_front()
                page.reload()
                assert page.evaluate("[innerWidth, devicePixelRatio]") == [500, 2]
                page.keyboard.press("Tab")
                check_reflow(page, "200-percent")
                check_reflow(page, "200-percent-spaced", override=True)
                assert not errors, errors
