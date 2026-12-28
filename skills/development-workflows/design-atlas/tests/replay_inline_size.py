"""Opt-in browser check for #213. See reports/213.md for the visual pass."""
import argparse
import re
from pathlib import Path

from browser_replay import UnsupportedReplay, browser_replay, log

DEMO = Path(__file__).resolve().parents[1] / "assets/reference/inline-size/index.html"
TOKEN = "x_Il1_O0_rn_m_gyp"
CLIPBOARD = ["clipboard-read", "clipboard-write"]


def copy_code(page):
    button = page.get_by_role("button", name="复制代码")
    page.evaluate("navigator.clipboard.writeText('before')")
    button.press("Enter", timeout=1000)
    expect(page.get_by_role("status", name="复制结果")).to_have_text("已复制")
    assert page.evaluate("navigator.clipboard.readText()") == TOKEN


def fonts(page, cdp):
    page.evaluate("document.fonts.ready")
    page.evaluate("() => new Promise(requestAnimationFrame)")
    root = cdp.send("DOM.getDocument")["root"]["nodeId"]
    result = {}
    for selector in ("#han", "#body", "#number", "code"):
        node = cdp.send("DOM.querySelector", {"nodeId": root, "selector": selector})
        used = cdp.send("CSS.getPlatformFontsForNode", node)["fonts"]
        assert sum(face["glyphCount"] for face in used) > 0
        result[selector] = [face["postScriptName"] for face in used]
    return result


def replay(page, cdp, name, screenshots):
    proof = page.locator("#proof")
    code = proof.locator("code")
    expect(proof).to_have_css("font-size", "16px")
    expect(code).to_have_css("font-size", "16px")
    original = proof.inner_text()
    target = fonts(page, cdp)
    log("Initial fonts", target)
    if "CascadiaMono" not in target["code"][0]:
        raise UnsupportedReplay("Cascadia Mono unavailable. See reports/213.md")
    width = proof.bounding_box()["width"]

    def observe(step):
        expect(proof).to_have_css("font-size", "16px")
        for run in (proof, code):
            expect(run).to_have_css("font-weight", "400")
        assert proof.inner_text() == original and proof.bounding_box()["width"] == width
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), name
        assert proof.evaluate("""p => {
          const box = p.getBoundingClientRect();
          return [...p.querySelectorAll('#body, code, #han')].every(run =>
            [...run.getClientRects()].every(r =>
              r.left >= box.left && r.right <= box.right && r.top >= box.top && r.bottom <= box.bottom));
        }"""), name
        summary = page.locator("#measurements").inner_text()
        log(name, step, summary.replace("\n", " / "))
        if screenshots:
            proof.evaluate("p => p.scrollIntoView({block: 'center'})")
            page.screenshot(path=screenshots / f"{name}-{step}.png")
        return summary

    initial = observe("equal")
    if width >= 600:
        expect(page.locator("#measurements")).to_contain_text("1 行")
        assert proof.bounding_box()["height"] == 28
    size = page.get_by_role("slider", name="行内字号")
    page.keyboard.press("Tab")
    expect(size).to_be_focused()
    before_width = code.bounding_box()["width"]
    page.keyboard.press("ArrowLeft")
    expect(code).to_have_css("font-size", "15px")
    assert fonts(page, cdp) == target
    if width >= 160:
        assert code.bounding_box()["width"] < before_width
    observe("smaller")
    shift = page.get_by_role("slider", name="代码基线")
    page.keyboard.press("Tab")
    expect(shift).to_be_focused()
    before = code.bounding_box()["y"] - proof.locator("#body").bounding_box()["y"]
    page.keyboard.press("ArrowRight")
    after = code.bounding_box()["y"] - proof.locator("#body").bounding_box()["y"]
    assert before - after == 1
    expect(code).to_have_css("font-size", "15px")
    expect(page.locator("#measurements")).to_contain_text("跨行" if width < 160 else "上移 1 px")
    assert fonts(page, cdp) == target
    observe("raised")
    page.keyboard.press("Tab")
    expect(page.get_by_role("checkbox", name="模拟缺失")).to_be_focused()
    page.keyboard.press("Space")
    expect(page.locator("#face")).to_contain_text("回退")
    fallback = fonts(page, cdp)
    log("Fallback", fallback)
    assert fallback["code"] != target["code"]
    for selector in ("#body", "#han", "#number"):
        assert fallback[selector] == target[selector]
    expect(code).to_have_css("font-size", "15px")
    observe("fallback")
    copy_code(page)
    page.keyboard.press("Tab")
    expect(page.get_by_role("button", name="复位")).to_be_focused()
    page.keyboard.press("Enter")
    expect(shift).to_have_value("0")
    expect(size).to_have_value("16")
    expect(page.get_by_role("checkbox")).not_to_be_checked()
    expect(page.get_by_role("status", name="复制结果")).to_be_empty()
    expect(code).to_have_css("font-size", "16px")
    assert fonts(page, cdp) == target
    assert observe("reset") == initial
    copy_code(page)
    # A missing local face must be reported even without the simulation switch.
    cdp.send("CSS.setLocalFontsEnabled", {"enabled": False})
    page.reload()
    expect(page.locator("#face")).to_contain_text(re.compile("不可用或受限|命中未知"))
    assert fonts(page, cdp) == fallback
    observe("unavailable")
    copy_code(page)
    page.context.clear_permissions()
    page.context.grant_permissions([])
    page.wait_for_function("navigator.permissions.query({name:'clipboard-write'}).then(p => p.state === 'denied')",
                           timeout=2000)
    page.get_by_role("button", name="复制代码").press("Enter")
    expect(page.get_by_role("status", name="复制结果")).to_contain_text("手动复制")
    assert page.evaluate("getSelection().toString()") == TOKEN
    page.context.clear_permissions()
    page.context.grant_permissions(CLIPBOARD)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--screenshots", type=Path, help="Optional directory outside the skill")
    args = parser.parse_args()
    with browser_replay("inline-size", channel="chrome") as options:
        from playwright.sync_api import expect, sync_playwright

        expect.set_options(timeout=2000)
        with sync_playwright() as p:
            with p.chromium.launch_persistent_context(
                "", **options, headless=True, offline=True, viewport={"width": 1000, "height": 800},
                permissions=CLIPBOARD,
            ) as context:
                log(context.browser.version)
                settings = context.pages[0]
                settings.goto("chrome://settings/appearance")
                if not settings.evaluate("typeof chrome.settingsPrivate?.setDefaultZoom === 'function'"):
                    raise UnsupportedReplay("Chrome zoom settings unavailable")
                for zoom in (1, 2):
                    settings.evaluate("z => chrome.settingsPrivate.setDefaultZoom(z)", zoom)
                    for px in (1000, 320):
                        demo = context.new_page()
                        errors = []
                        demo.on("pageerror", errors.append)
                        demo.on("request", lambda r: errors.append(r.url) if not r.url.startswith("file:") else None)
                        demo.set_viewport_size({"width": px, "height": 800})
                        demo.goto(DEMO.as_uri())
                        assert demo.evaluate("[innerWidth, devicePixelRatio]") == [px // zoom, zoom]
                        cdp = context.new_cdp_session(demo)
                        cdp.send("DOM.enable")
                        cdp.send("CSS.enable")
                        replay(demo, cdp, f"{px}-{zoom}x", args.screenshots)
                        assert not errors, errors
                        demo.close()
