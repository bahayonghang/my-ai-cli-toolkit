"""Run separately with Playwright and Chrome. The pages themselves use only local files."""
import re
import sys
from io import BytesIO
from PIL import Image
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

STUDIO = Path(__file__).resolve().parents[3] / "assets/reference/field-studio"
OUTPUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None


def capture(page, name):
    if OUTPUT:
        page.wait_for_timeout(180)
        page.screenshot(path=OUTPUT / f"{page.viewport_size['width']}-{name}.png")


def button(page, name):
    return page.get_by_role("button", name=name, exact=True)


def workbench(page):
    page.goto((STUDIO / "workbench.html").as_uri())
    capture(page, "workbench")
    expect(page.get_by_role("heading", name="North Jetty")).to_be_visible()
    if page.viewport_size["width"] < 1060:
        button(page, "Library").tap()
    button(page, "Open East Channel · B9.wav").click()
    expect(page.get_by_role("heading", name="East Channel")).to_be_visible()
    expect(page.get_by_text("潮汐记录 / Estuary survey — East Channel · B9.wav")).to_be_visible()

    move = button(page, "Move recording")
    move.press("Enter")
    page.keyboard.press("End")
    last = page.get_by_role("menuitem", name="18 · East Channel · R1.wav")
    expect(last).to_be_focused()
    expect(last).to_be_in_viewport(ratio=1)
    capture(page, "last-position")
    page.keyboard.press("Escape")
    expect(move).to_be_focused()
    page.keyboard.press("Alt+ArrowDown")
    expect(move).to_be_focused()
    expect(move).to_have_text("3 of 18")
    choose = "tap" if page.viewport_size["width"] == 390 else "click"
    getattr(move, choose)()
    getattr(page.get_by_role("menuitem", name="01 · North Jetty · A7.wav"), choose)()
    expect(move).to_have_text("1 of 18")
    expect(move).to_be_focused()
    expect(page.get_by_role("heading", name="East Channel")).to_be_visible()

    page.get_by_label("Review decision").select_option("Keep")
    for name in ("Add marker", "Remove marker", "Remove marker"):
        button(page, name).click()
    expect(page.get_by_text("98 markers", exact=True)).to_be_visible()
    option(page, "Fail next save")
    option(page, "Dark theme")
    save = button(page, "Save changes")
    save.press("Enter")
    page.keyboard.press("Space")
    retry = button(page, "Retry save")
    expect(retry).to_be_focused()
    expect(page.get_by_text("Save failed. Draft kept.")).to_be_visible()
    capture(page, "failure")
    retry.press("Enter")
    expect(page.get_by_text("Saved locally · Keep · 98 markers")).to_be_visible()
    expect(save).to_be_focused()
    retry_position = save.bounding_box()
    button(page, "Reload waveform").click()
    expect(page.get_by_text("Loading waveform…")).to_be_visible()
    assert save.bounding_box() == retry_position
    expect(page.get_by_text("Loading waveform…")).to_be_hidden()
    assert save.bounding_box() == retry_position


def option(page, label):
    button(page, "Simulation settings").click()
    page.get_by_label(label, exact=True).press("Space")
    page.keyboard.press("Escape")
    expect(button(page, "Simulation settings")).to_be_focused()


def conversation(page):
    page.goto((STUDIO / "conversation.html").as_uri())
    capture(page, "conversation")
    start = button(page, "Start review")
    start.press("Enter")
    expect(page.get_by_role("status", name="Request")).to_have_text("Waiting for first packet")
    page.wait_for_timeout(350)
    button(page, "First packet").press("Enter")
    button(page, "Request access").click()
    button(page, "Cancel").click()
    expect(page.get_by_role("status", name="Request")).to_have_text("Cancelled")
    button(page, "New conversation").click()
    expect(page.get_by_role("heading", name="No messages yet")).to_be_visible()
    start.click()
    button(page, "First packet").click()
    button(page, "Late packet").click()
    expect(page.get_by_role("status", name="Request")).to_have_text("Receiving")
    expect(page.get_by_role("region", name="Message history").get_by_text("STALE", exact=False)).to_have_count(0)
    button(page, "Request access").click()
    capture(page, "approval")
    button(page, "Allow once").press("Enter")
    button(page, "Resume").click()
    button(page, "Send burst").click()
    button(page, "Disconnect").click()
    idle(page)
    button(page, "Retry review").click()
    for name in ("First packet", "Request access", "Allow once", "Resume", "Send burst", "Finish"):
        button(page, name).press("Enter")
    expect(page.get_by_role("status", name="Request")).to_have_text("Complete")
    button(page, "Copy reply").click()
    expect(page.get_by_label("Local copy")).to_have_value(
        "Use the quieter section.\n👩‍💻 标记 · Cafe\u0301 buoy fades just before the wake.\n"
        "```js\n  const range = [33, 54];\n```\n")
    capture(page, "copy")
    page.keyboard.press("Escape")
    expect(button(page, "Copy reply")).to_be_focused()


def image_and_motion(page):
    if page.viewport_size["width"] < 1060:
        button(page, "Source").tap()
    expect(page.get_by_role("img", name="North Jetty lighthouse")).to_be_visible()
    capture(page, "source")
    if page.viewport_size["width"] < 1060:
        button(page, "Close library").tap()
    option(page, "Corrupt next image")
    if page.viewport_size["width"] < 1060:
        button(page, "Source").tap()
    button(page, "Reload image").press("Enter")
    expect(page.get_by_text("Image unavailable. Field log retained.")).to_be_visible()
    expect(page.get_by_role("img", name="North Jetty lighthouse")).to_have_count(0)
    expect(page.get_by_text("潮汐记录 · A7.wav")).to_be_visible()
    capture(page, "image-error")
    button(page, "Retry image").press("Enter")
    expect(page.get_by_role("img", name="North Jetty lighthouse")).to_be_visible()
    if page.viewport_size["width"] < 1060:
        button(page, "Close library").tap()


# Observe only browser-visible behavior, including outstanding callbacks, without a service.
OBSERVE = """
window.pending = new Set();
for (const [start, stop] of [['setTimeout','clearTimeout'], ['setInterval','clearInterval'],
                             ['requestAnimationFrame','cancelAnimationFrame']]) {
  const add = window[start], remove = window[stop];
  window[start] = (fn, ...args) => {
    const key = add((...values) => {
      if (start !== 'setInterval') pending.delete(start + key);
      fn(...values);
    }, ...args);
    pending.add(start + key);
    return key;
  };
  window[stop] = key => { pending.delete(start + key); remove(key); };
}
"""


def idle(page):
    page.wait_for_timeout(100)
    page.evaluate("""() => {
        window.changes = 0;
        new MutationObserver(() => changes++).observe(document.body, {
            subtree:true, childList:true, attributes:true, characterData:true
        });
    }""")
    page.wait_for_timeout(350)
    result = page.evaluate("[changes, document.getAnimations().length, pending.size]")
    assert result == [0, 0, 0], result
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def reset(page):
    with page.expect_navigation():
        button(page, "Reset demo").click()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def compare_layout(page):
    size = page.viewport_size
    for broken in (True, False):
        reset(page)
        expect(button(page, "Move recording")).to_have_text("1 of 18")
        expect(page.get_by_text("Saved locally · Pending · 99 markers")).to_be_visible()
        expect(page.get_by_role("heading", name="North Jetty")).to_be_visible()
        if broken:
            option(page, "Reproduce layout shifts")
        if size["width"] < 1060:
            button(page, "Library").tap()
        capture(page, "library")
        button(page, "Open East Channel · B9.wav").click()
        target = button(page, "Save changes")
        before = target.bounding_box()
        reload_button = button(page, "Reload waveform")
        reload_button.press("Space")
        expect(page.get_by_text("Loading waveform…")).to_be_visible()
        during = target.bounding_box()
        print(size["width"], "broken" if broken else "fixed", "save y", before["y"], during["y"])
        assert (before != during) == broken
        capture(page, "loading-before" if broken else "loading-after")
        expect(page.get_by_text("Loading waveform…")).to_be_hidden()
        expect(reload_button).to_be_focused()
        assert target.bounding_box() == before

    if size["width"] != 1440:
        return
    for broken in (True, False):
        reset(page)
        if broken:
            option(page, "Reproduce layout shifts")
        button(page, "Open East Channel · B9.wav").click()
        for width, expanded in ((1060, True), (1059, False), (1060, not broken)):
            page.set_viewport_size({"width": width, "height": 900})
            expect(button(page, "Library")).to_have_attribute("aria-expanded", str(expanded).lower())
            expect(page.get_by_role("heading", name="East Channel")).to_be_focused()
            capture(page, "boundary-before" if broken else "boundary-after")
    button(page, "Library").click()
    for width in (1059, 1060):
        page.set_viewport_size({"width": width, "height": 900})
        expect(button(page, "Library")).to_have_attribute("aria-expanded", "false")
    page.set_viewport_size(size)


def compare_stream(page):
    for broken in (True, False):
        reset(page)
        if broken:
            option(page, "Reproduce stale replies")
        status = page.get_by_role("status", name="Request")
        status.evaluate("""s => {
            window.notices = [];
            new MutationObserver(records => records.forEach(() => notices.push(s.innerText)))
              .observe(s, {subtree:true, childList:true, characterData:true});
        }""")
        history = page.get_by_role("region", name="Message history")
        for name in ("Start review", "First packet", "Request access", "Allow once", "Resume"):
            button(page, name).press("Enter")
        history.press("Home")
        expect(page.get_by_role("heading", name="North Jetty review")).to_be_in_viewport()
        button(page, "Send burst").click()
        top = history.evaluate("node => node.scrollTop")
        assert (top > 0) == broken, top
        capture(page, "history-before" if broken else "history-after")
        if not broken:
            button(page, "Latest ↓").click()
            expect(history).to_be_focused()
        button(page, "Cancel").click()
        idle(page)
        for name in ("New conversation", "Start review", "First packet", "Late packet"):
            button(page, name).click()
        expect(status).to_have_text("Complete" if broken else "Receiving")
        assert ("STALE" in history.inner_text()) == broken
        capture(page, "late-before" if broken else "late-after")
        print(page.viewport_size["width"], "broken" if broken else "fixed", "history y", top,
              "request notifications", page.evaluate("notices"))
        if not broken:
            assert page.evaluate("notices") == [
                "Waiting for first packet", "Receiving", "Permission needed", "Waiting for confirmation",
                "Receiving", "Cancelled", "Ready for review", "Waiting for first packet", "Receiving"
            ]
            button(page, "Disconnect").click()
            idle(page)


def contrast(a, b):
    def luminance(rgb):
        values = [x / 255 for x in rgb]
        r, g, b = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in values]
        return .2126 * r + .7152 * g + .0722 * b
    low, high = sorted([luminance(a), luminance(b)])
    return (high + .05) / (low + .05)


def sample_rail(page, label):
    # Sample the actual composited rail behind the heading and secondary text.
    heading = page.get_by_role("heading", name="Source recording")
    field = page.get_by_role("heading", name="Field log")
    for element in (heading, field):
        color = element.evaluate("e => getComputedStyle(e).color")
        rgb = tuple(map(int, re.findall(r"\d+", color)))
        box = element.evaluate("""node => {
            const range = new Range();
            range.selectNodeContents(node);
            return range.getBoundingClientRect().toJSON();
        }""")
        element.evaluate("e => e.style.color = 'transparent'")
        image = Image.open(BytesIO(page.screenshot())).convert("RGB")
        element.evaluate("e => e.style.removeProperty('color')")
        x, y, w, h = (round(box[key]) for key in ("x", "y", "width", "height"))
        area = image.crop((x, y, x + w, y + h))
        worst = min(contrast(rgb, bg) for _, bg in area.getcolors(w * h))
        print(page.viewport_size["width"], label, element.inner_text(), round(worst, 2))
        assert worst >= 4.5


def check_effects(page):
    reset(page)
    source = button(page, "Source")
    mobile = page.viewport_size["width"] == 390
    for switch, glass in ((None, True), ("Dark theme", True), ("Disable decoration", True),
                          ("Simulate missing filters", False), ("Reduce transparency", False),
                          ("High contrast", False), ("Reduce motion", True)):
        if switch:
            option(page, switch)
        if mobile:
            source.tap()
        rail = page.get_by_role("heading", name="Source recording").locator("..")
        assert (rail.evaluate("el => getComputedStyle(el).backdropFilter") != "none") == glass
        if switch in (None, "Dark theme", "High contrast"):
            sample_rail(page, switch or "Light")
        button(page, "Reload image").hover()
        expected = 1 if switch in (None, "Dark theme") else 0
        assert page.evaluate("document.getAnimations().length") == expected, switch
        if switch in ("Dark theme", "High contrast", "Reduce motion"):
            capture(page, switch.replace(" ", "-"))
        page.get_by_role("heading", name="Field log").hover()
        assert page.evaluate("document.getAnimations().length") == 0
        if mobile:
            page.keyboard.press("Escape")
            expect(source).to_be_focused()
        if switch:
            option(page, switch)
    if not mobile:
        button(page, "Reload image").hover()
        page.emulate_media(reduced_motion="reduce")
        idle(page)
        page.emulate_media(reduced_motion="no-preference", forced_colors="active")
        expect(rail).to_have_css("backdrop-filter", "none")
        button(page, "Reload image").hover()
        idle(page)
        page.emulate_media(forced_colors="none")
    reset(page)
    button(page, "Start review").press("Enter")
    expect(page.get_by_role("status", name="Request")).to_have_text("Waiting for first packet")
    button(page, "Cancel").press("Enter")
    idle(page)


def pending_navigation(page):
    # Freeze the mock service clock while moving focus, then deliver the pending save.
    from datetime import datetime, timedelta, timezone
    now = datetime(2026, 12, 27, tzinfo=timezone.utc)
    page.clock.install(time=now)
    page.clock.pause_at(now + timedelta(seconds=2))
    mobile = page.viewport_size["width"] == 390
    for filtered in (False, True):
        page.goto((STUDIO / "workbench.html").as_uri())
        if filtered:
            if mobile:
                button(page, "Library").press("Enter")
            page.get_by_role("button", name=re.compile("^Unreviewed")).press("Enter")
            if mobile:
                page.keyboard.press("Escape")
        page.get_by_label("Review decision").select_option("Keep")
        button(page, "Save changes").press("Enter")
        if mobile:
            button(page, "Library").press("Enter")
        target = button(page, "Open North Jetty · A7.wav" if filtered else "Open East Channel · R1.wav")
        if filtered:
            target.focus()
        elif mobile:
            button(page, "Open North Jetty · Q9.wav").press("Tab")
        else:
            button(page, "Library").press("Shift+Tab")
        expect(target).to_be_focused()
        top = target.bounding_box()["y"]
        page.clock.run_for(700)
        if filtered:
            target = button(page, "Open East Channel · B9.wav")
        expect(target).to_be_focused(timeout=800)
        expect(target).to_be_in_viewport()
        if not filtered:
            assert target.bounding_box()["y"] == top
        if mobile:
            page.keyboard.press("Escape")
        expect(page.get_by_text("Saved locally · Keep · 99 markers")).to_be_visible()
        expect(page.get_by_role("heading", name="North Jetty")).to_be_visible()

    page.goto((STUDIO / "workbench.html").as_uri())
    page.get_by_label("Review decision").select_option("Keep")
    button(page, "Save changes").press("Enter")
    if mobile:
        button(page, "Library").press("Enter")
    button(page, "Open East Channel · B9.wav").press("Enter")
    button(page, "Add marker").press("Enter")
    page.clock.run_for(700)
    expect(page.get_by_role("heading", name="East Channel")).to_be_visible()
    expect(page.get_by_text("Unsaved changes")).to_be_visible()
    expect(page.get_by_text("100 markers")).to_be_visible()
    expect(button(page, "Add marker")).to_be_focused()


def run(browser):
    print(browser.version)
    for width, height in ((1440, 900), (390, 844)):
        page = browser.new_page(viewport={"width": width, "height": height}, offline=True, has_touch=width == 390)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("console", lambda m: errors.append(m.text) if m.type in ("error", "warning") else None)
        page.on("request", lambda r: errors.append(r.url) if not r.url.startswith(("file:", "data:")) else None)
        page.set_default_timeout(2500)
        page.add_init_script(OBSERVE)
        workbench(page)
        idle(page)
        compare_layout(page)
        conversation(page)
        idle(page)
        image_and_motion(page)
        compare_stream(page)
        check_effects(page)
        pending_navigation(page)
        assert not errors, errors
        page.context.close()


if __name__ == "__main__":
    if OUTPUT:
        assert not OUTPUT.is_relative_to(STUDIO.parents[1])
        OUTPUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        run(playwright.chromium.launch(channel="chrome", headless=True))
