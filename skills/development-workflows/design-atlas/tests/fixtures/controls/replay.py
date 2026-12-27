"""Optional offline browser check. See reports/196.md for prerequisites."""

import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


URL = Path(__file__).with_name("index.html").as_uri()


def save_view(page, name):
    if len(sys.argv) > 1:
        page.screenshot(path=Path(sys.argv[1]) / f"{name}.png", full_page=True)


def watch_updates(status):
    # Count writes to the actual live region, including redundant rewrites.
    status.evaluate("""node => {
        window.updates = [];
        new MutationObserver(records => updates.push(...records.map(() => node.textContent)))
          .observe(node, {subtree: true, characterData: true, childList: true});
    }""")


def immediate(page, broken):
    page.goto(URL + ("?before" if broken else ""))
    switch = page.get_by_role("switch", name="Live alerts")
    status = page.locator("#live")
    retry = page.get_by_role("button", name="Retry alerts")
    page.keyboard.press("Tab")
    expect(switch).to_be_focused()
    expect(switch).to_have_accessible_description("Saves immediately")
    page.keyboard.press("Space")
    expect(switch).to_be_checked()
    expect(status).to_have_text("Saving alerts")
    page.keyboard.press("Alt+F")
    expect(switch).not_to_be_checked()
    expect(status).to_have_text("Alerts still off")
    page.keyboard.press("Tab")
    expect(retry).to_be_focused()
    page.keyboard.press("Enter")
    page.keyboard.press("Alt+S")
    expect(status).to_have_text("Alerts on")
    expect(switch).to_be_focused()
    for _ in range(2):
        page.keyboard.press("Space")
    expect(page.locator("#pending")).to_have_text("2 pending")
    watch_updates(status)
    page.keyboard.press("Alt+S")  # newest succeeds
    expect(switch).to_be_checked()
    page.keyboard.press("Alt+F")  # oldest fails
    expect(page.locator("#pending")).to_have_text("0 pending")
    expect(page.locator("#confirmed")).to_have_text("Alerts on")
    expect(switch).to_be_focused()
    expect(switch).to_be_checked(checked=not broken)
    expect(retry).to_be_visible(visible=broken)
    updates = page.evaluate("window.updates")
    assert updates == (["Alerts on", "Alerts still off"] if broken else ["Alerts on"]), updates
    print("before" if broken else "fixed", updates)
    save_view(page, "before" if broken else "fixed")


def delivery(page, broken):
    page.goto(URL + ("?before" if broken else ""))
    weekly = page.get_by_role("radio", name="Weekly")
    email = page.get_by_role("checkbox", name="Email")
    sms = page.get_by_role("checkbox", name="SMS")
    search = page.get_by_role("searchbox", name="Find desk")
    desk = page.get_by_role("combobox", name="Destination")
    save = page.get_by_role("button", name="Save delivery")
    cancel = page.get_by_role("button", name="Discard")
    stored = page.locator("#delivery")
    pending = page.locator("#pending")
    initial = "Daily / Email / Desk 01"

    expect(save).to_be_disabled()
    weekly.check()
    expect(stored).to_have_text("Weekly / Email / Desk 01" if broken else initial)
    if broken:
        return
    cancel.click()
    expect(weekly).not_to_be_checked()
    expect(stored).to_have_text(initial)
    email.uncheck()
    save.press("Enter")
    expect(email).to_be_focused()
    expect(email).to_have_accessible_description("Choose a channel")
    expect(pending).to_have_text("0 pending")

    email.press("Space")
    sms.press("Space")
    weekly.check()
    watch_updates(page.locator("#results"))
    search.press_sequentially("xyz")
    expect(page.get_by_text("No matching desks")).to_be_visible()
    updates = page.evaluate("window.updates")
    assert updates == ["No matching desks"], updates
    expect(desk).to_have_value("Desk 01")
    search.fill("32")
    search.press("Enter")
    expect(pending).to_have_text("0 pending")
    desk.press("End")
    expect(desk).to_have_value("Desk 32")
    expect(stored).to_have_text(initial)
    save.focus()
    expect(save).to_be_focused()
    bounds = [save.bounding_box(), cancel.bounding_box()]
    x, y = bounds[0]["x"] + 10, bounds[0]["y"] + 10
    page.mouse.move(x, y)
    page.mouse.down()
    assert [save.bounding_box(), cancel.bounding_box()] == bounds
    save_view(page, "pressed")
    page.mouse.move(1, 1)
    page.mouse.up()
    expect(pending).to_have_text("0 pending")
    save.press("Enter")
    expect(save).to_be_disabled()
    save.press("Space")
    expect(pending).to_have_text("1 pending")
    assert [save.bounding_box(), cancel.bounding_box()] == bounds
    page.keyboard.press("Alt+F")
    expect(page.locator("#formStatus")).to_have_text("Save failed. Retry Save delivery.")
    expect(stored).to_have_text(initial)
    expect(sms).to_be_checked()
    assert [save.bounding_box(), cancel.bounding_box()] == bounds
    save_view(page, "failed")
    save.press("Enter")
    page.keyboard.press("Alt+S")
    expect(save).to_be_disabled()
    expect(stored).to_have_text("Weekly / Email + SMS / Desk 32")
    expect(page.locator("#confirmed")).to_have_text("Alerts off")
    assert [save.bounding_box(), cancel.bounding_box()] == bounds
    print("batch", stored.inner_text(), "bounds", bounds)


def background(page):
    page.goto(URL)
    export = page.get_by_role("button", name="Export copy")
    hide = page.get_by_role("button", name="Hide copy")
    undo = page.get_by_role("button", name="Undo hide")
    delete = page.get_by_role("button", name="Delete copy")
    job = page.locator("#job")
    save = page.get_by_role("button", name="Save delivery")
    page.get_by_role("checkbox", name="SMS").tap()
    save.tap()
    hit = save.bounding_box()
    page.touchscreen.tap(hit["x"] + 10, hit["y"] + 10)
    expect(page.locator("#pending")).to_have_text("1 pending")
    page.get_by_role("button", name="Succeed newest").tap()
    expect(page.locator("#delivery")).to_have_text("Daily / Email + SMS / Desk 01")
    export.tap()
    expect(job).to_have_text("Export pending")
    page.get_by_role("switch", name="Live alerts").tap()
    page.get_by_role("button", name="Succeed newest", exact=False).tap()
    expect(job).to_have_text("Export pending")
    page.get_by_role("button", name="Succeed newest", exact=False).tap()
    expect(job).to_have_text("Copy ready")
    expect(export).to_have_accessible_name("Export copy")
    hide.tap()
    expect(undo).to_be_visible()
    expect(delete).not_to_be_visible()
    undo.press("Enter")
    expect(hide).to_be_focused()
    delete.press("Enter")
    dialog = page.get_by_role("dialog", name="Delete permanently?")
    expect(dialog.get_by_role("button", name="Cancel")).to_be_focused()
    page.keyboard.press("Escape")
    expect(delete).to_be_focused()
    delete.press("Enter")
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    expect(dialog.get_by_role("alert")).to_have_text("Delete failed")
    retry = dialog.get_by_role("button", name="Retry deletion")
    expect(retry).to_be_focused()
    save_view(page, "dialog")
    retry.press("Enter")
    expect(dialog).not_to_be_visible()
    expect(export).to_be_focused()
    expect(job).to_have_text("Copy deleted")
    expect(undo).not_to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    print("touch with reduced motion", job.inner_text())
    save_view(page, "touch")


def run(browser):
    page = browser.new_page(viewport={"width": 1120, "height": 900}, offline=True)
    page.set_default_timeout(1800)
    expect.set_options(timeout=1800)
    for broken in (True, False):
        immediate(page, broken)
        delivery(page, broken)
    page.close()
    page = browser.new_page(viewport={"width": 390, "height": 844}, offline=True,
                            has_touch=True, color_scheme="dark", reduced_motion="reduce")
    page.set_default_timeout(2500)
    background(page)
    page.close()


if __name__ == "__main__":
    with sync_playwright() as pw:
        with pw.chromium.launch(channel="chrome", headless=True) as chrome:
            print("Chrome", chrome.version)
            run(chrome)
