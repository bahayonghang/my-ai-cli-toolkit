"""Opt-in offline Playwright replay. Never uses the operating-system clipboard."""

import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


HERE = Path(__file__).resolve().parent


def press(page, label):
    page.get_by_role("button", name=label, exact=True).click()


def observe_status(status):
    status.evaluate("""live => {
        window.updates = []
        new MutationObserver(events => {
            for (const e of events) for (const node of e.addedNodes) updates.push(node.textContent)
        }).observe(live, {childList:true})
    }""")


def check_list(page, before):
    field = page.get_by_role("searchbox")
    queue = page.get_by_role("status", name="Queue")
    observe_status(queue)
    field.fill("absent")
    field.press("Enter")
    expect(queue).to_have_text("No matches")
    refresh = page.get_by_role("button", name="Refresh")
    old = refresh.bounding_box()
    press(page, "Clear filter")
    expect(page.get_by_text("Basin survey", exact=True)).to_be_visible()
    current = refresh.bounding_box()
    print("refresh y", old["y"], "→", current["y"])
    assert (old != current) == before
    expect(page.get_by_role("button", name="Clear filter")).to_be_focused()
    assert page.evaluate("updates") == ["No matches", "3 reports"]
    field.fill("ridge")
    page.get_by_label("Offline").check()
    press(page, "Refresh")
    expect(queue).to_have_text("Offline · saved results")
    expect(field).to_have_value("ridge")
    page.get_by_label("Offline").uncheck()
    press(page, "Retry")
    expect(page.get_by_role("listitem")).to_contain_text("East ridge")
    expect(refresh).to_be_focused()
    if not before:
        pin = page.get_by_role("button", name="Pin East ridge")
        pin.click()
        expect(pin).to_have_attribute("aria-pressed", "true")
        press(page, "Reject")
        expect(pin).to_have_attribute("aria-pressed", "false")
        expect(queue).to_have_text("Save failed · retry pinning")
        pin.click()
        press(page, "Confirm")
        expect(pin).to_have_attribute("aria-pressed", "true")
        expect(queue).to_have_text("Saved")


def check_chat(page, before, screens):
    phase = page.get_by_role("status", name="Assistant")
    thread = page.get_by_role("region", name="Thread")
    observe_status(phase)
    press(page, "Start A")
    expect(phase).to_have_text("A · Waiting for reply")
    page.wait_for_timeout(300)
    expect(phase).to_have_text("A · Waiting for reply")
    press(page, "First packet")
    press(page, "Ask permission")
    expect(page.get_by_role("button", name="Approve A")).to_be_visible()
    press(page, "Stop")
    expect(phase).to_have_text("A · Cancelled")
    expect(page.get_by_role("button", name="Approve A")).to_have_count(0)
    cancelled = thread.get_by_role("article", name="A")
    original = cancelled.inner_text()
    press(page, "Start B")
    press(page, "First packet")
    prior = page.evaluate("updates")
    press(page, "Late A")
    press(page, "Copy reply")
    copied = page.get_by_label("Copy buffer").text_content()
    changes = page.evaluate("updates")[len(prior):]
    print("after late A", phase.text_content(), repr(copied), "new status updates", changes)
    if before:
        assert "stale" in copied and changes
        if screens:
            page.screenshot(path=screens / "before.png")
        return
    assert not changes
    assert copied == "B · 校验 "
    expect(phase).to_have_text("B · Working")
    expect(page.get_by_role("button", name="Approve A")).to_have_count(0)
    press(page, "Ask permission")
    page.get_by_role("button", name="Approve B").press("Enter")
    expect(phase).to_have_text("B · Awaiting confirmation")
    press(page, "Resume")
    expect(phase).to_have_text("B · Working")
    thread.press("Home")
    expect(thread.get_by_text("01 · Archived")).to_be_in_viewport()
    prior = page.evaluate("updates")
    press(page, "Burst")
    assert thread.evaluate("el => el.scrollTop") == 0
    assert page.evaluate("updates") == prior
    if screens:
        page.screenshot(path=screens / "history.png")
    press(page, "Latest")
    expect(thread.get_by_text("01 · Archived")).not_to_be_in_viewport()
    press(page, "Copy reply")
    assert page.get_by_label("Copy buffer").text_content() == (
        "B · 校验 cafe\u0301 👩‍💻\n```js\n  const 项 = 'field';\n```\n"
    )
    assert cancelled.inner_text() == original
    press(page, "Disconnect")
    expect(phase).to_have_text("B · Interrupted")
    interrupted = thread.get_by_role("article", name="B").first
    partial = interrupted.inner_text()
    assert "const 项" in partial
    press(page, "Retry reply")
    press(page, "First packet")
    press(page, "Burst")
    press(page, "Finish")
    expect(phase).to_have_text("B · Complete")
    assert interrupted.inner_text() == partial
    assert page.evaluate("updates").count("B · Complete") == 1
    assert not page.evaluate("document.getAnimations().length")
    page.evaluate("""() => {
        window.changed = false
        new MutationObserver(() => { window.changed = true }).observe(document.body,
            {childList:true, subtree:true, attributes:true, characterData:true})
    }""")
    page.wait_for_timeout(300)
    assert not page.evaluate("changed")


def check_image(page, before, screens):
    # Hold one successful native decode at the browser boundary. Keep the real decoder.
    page.evaluate("""() => {
        const decode = HTMLImageElement.prototype.decode
        HTMLImageElement.prototype.decode = async function () {
            HTMLImageElement.prototype.decode = decode
            await decode.call(this)
            await new Promise(resolve => window.releaseImage = resolve)
        }
    }""")
    status = page.get_by_role("status", name="Preview")
    preview = page.get_by_role("img", name="East ridge")
    press(page, "Image ready")
    page.wait_for_function("window.releaseImage !== undefined")
    print("held decode", status.text_content(), "visible", preview.is_visible())
    if before:
        assert preview.is_visible()
        return
    expect(status).to_have_text("Decoding image")
    expect(preview).to_have_count(0)
    assert page.evaluate("document.getAnimations().length") == 1
    page.emulate_media(reduced_motion="reduce")
    assert not page.evaluate("document.getAnimations().length")
    expect(status).to_have_text("Decoding image")
    page.emulate_media(reduced_motion="no-preference")
    press(page, "Hide preview")
    assert not page.evaluate("document.getAnimations().length")
    press(page, "Show preview")
    press(page, "Cancel image")
    expect(status).to_have_text("Cancelled")
    press(page, "No image")
    page.evaluate("releaseImage()")
    expect(status).to_have_text("No image supplied")
    expect(preview).to_have_count(0)
    press(page, "Corrupt image")
    expect(status).to_have_text("Image unavailable")
    expect(preview).to_have_count(0)
    assert not page.evaluate("document.getAnimations().length")
    press(page, "Retry image")
    expect(status).to_have_text("Preview ready")
    expect(preview).to_be_visible()
    assert preview.evaluate("el => el.complete && el.naturalWidth > 0")
    assert not page.evaluate("document.getAnimations().length")
    if screens:
        page.screenshot(path=screens / "ready.png")


def replay(browser, screens):
    for before, width in [(True, 1060), (False, 1060), (False, 390)]:
        page = browser.new_page(offline=True, viewport={"width": width, "height": 760})
        page.emulate_media(reduced_motion="no-preference")
        page.set_default_timeout(2500)
        page.goto((HERE / "index.html").as_uri() + ("?before" if before else ""))
        check_list(page, before)
        destination = screens if width == 1060 else None
        check_chat(page, before, destination)
        check_image(page, before, destination)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if screens and width == 390:
            page.screenshot(path=screens / "narrow.png", full_page=True)
        assert not page.page_errors()
        if not before:
            press(page, "Start B")
            assert page.evaluate("document.getAnimations().length") == 1
            page.evaluate("""() => window.addEventListener("pagehide", () => {
                sessionStorage.setItem("exitAnimationCount", document.getAnimations().length)
            })""")
            page.reload()
            assert page.evaluate("sessionStorage.getItem('exitAnimationCount')") == "0"
        page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screens", type=Path, help="existing directory outside the repository")
    with sync_playwright() as playwright:
        with playwright.chromium.launch(channel="chrome", headless=True) as chrome:
            print("Chrome", chrome.version)
            replay(chrome, parser.parse_args().screens)
