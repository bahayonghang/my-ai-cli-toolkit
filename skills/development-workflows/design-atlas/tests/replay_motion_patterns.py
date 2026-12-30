"""Opt-in browser replay for references/motion-patterns.md. See reports/motion-patterns.md.

Pass an empty directory to keep screenshots. Six states run in parallel with four seeded defects
that must be caught by the same checks.
"""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

from _task_fixtures import check_initial_view
from browser_replay import browser_replay, log


PAGE = Path(__file__).resolve().parent / "fixtures/motion-patterns/index.html"
# Count scripted frames from the first line of page code.
COUNT_FRAMES = """window.frames_asked = 0
const ask = window.requestAnimationFrame
window.requestAnimationFrame = run => { window.frames_asked++; return ask.call(window, run) }"""

# A headless page never goes to the background, so simulate the event it would receive.
HIDE_PAGE = """() => {
    Object.defineProperty(document, 'hidden', {value: true, configurable: true})
    document.dispatchEvent(new Event('visibilitychange'))
    delete document.hidden }"""


def writes(page):
    return page.evaluate("writes.splice(0)")


def middle(locator):
    box = locator.bounding_box()
    return box["x"] + box["width"] / 2, box["y"] + box["height"] / 2


def speed(page):
    slider = page.get_by_role("slider")
    shown = page.get_by_label("Exact speed").input_value()
    assert float(slider.get_attribute("aria-valuenow")) == float(shown)
    assert slider.get_attribute("aria-valuetext") == f"{shown} times"
    return shown


def thumb(page):
    return page.locator("#rail").evaluate("rail => rail.getBoundingClientRect().left")


def at_speed(page, value):
    box = page.get_by_role("slider").bounding_box()
    return box["x"] + 11 + (value - 0.5) / 1.5 * (box["width"] - 22), box["y"] + box["height"] / 2


def check_value(page):
    slider = page.get_by_role("slider")
    slider.scroll_into_view_if_needed()
    mark = page.locator("#home").evaluate("node => node.getBoundingClientRect().left + 1")
    assert abs(thumb(page) + 11 - mark) < 0.6, "the default mark and the thumb disagree"
    page.mouse.move(*at_speed(page, 1.0))
    page.mouse.down()
    page.mouse.move(*at_speed(page, 1.4), steps=4)
    x, y = at_speed(page, 1.62)
    page.mouse.move(x, y + 200, steps=4)
    dragged, place = speed(page), thumb(page)
    assert abs(float(dragged) - 1.62) <= 0.02 and writes(page) == [], dragged
    page.mouse.up()
    page.mouse.move(2, 2)
    page.wait_for_timeout(2000)
    assert speed(page) == dragged and thumb(page) == place, "value moved after release"
    assert writes(page) == [f"speed {dragged}"]

    # Interrupt a real drag by each route. The later release must not write.
    for route in (lambda: page.keyboard.press("Escape"), lambda: page.evaluate(HIDE_PAGE), lambda: slider.evaluate(
            "node => { for (let id = 0; id < 99; id++) if (node.hasPointerCapture(id)) node.releasePointerCapture(id) }")):
        page.mouse.move(*at_speed(page, float(dragged)))
        page.mouse.down()
        page.mouse.move(*at_speed(page, 0.7), steps=3)
        assert speed(page) != dragged
        route()
        page.mouse.move(*at_speed(page, 0.6))
        page.mouse.up()
        assert speed(page) == dragged and writes(page) == [], "cancel changed the value"

    # Pointer drags snap to the default. Keys and typing reach its neighbours.
    page.mouse.move(*at_speed(page, 1.3))
    page.mouse.down()
    page.mouse.move(*at_speed(page, 1.03), steps=3)
    assert speed(page) == "1.00"
    page.mouse.up()
    slider.press("ArrowRight")
    slider.press("ArrowRight")
    by_key = speed(page)
    field = page.get_by_label("Exact speed")
    field.fill("1.5")
    field.press("Enter")
    field.fill("1.02")
    field.press("Enter")
    assert by_key == speed(page) == "1.02"
    page.get_by_label("Snap to normal").uncheck()
    page.mouse.click(*at_speed(page, 0.97))
    assert 0.95 <= float(speed(page)) < 1, "snap still on"
    slider.press("Home")
    slider.press("ArrowLeft")
    assert speed(page) == "0.50"
    slider.press("End")
    assert speed(page) == "2.00"
    writes(page)
    field.fill("9")
    field.press("Enter")
    assert field.input_value() == "9" and field.get_attribute("aria-invalid") == "true"
    assert slider.get_attribute("aria-valuenow") == "2" and writes(page) == []
    field.fill("1")
    field.press("Enter")
    assert field.get_attribute("aria-invalid") is None and speed(page) == "1.00"
    writes(page)


def check_segments(page, still):
    names = ["All", "Marked", "Open"]
    counts = {"All": 6, "Marked": 3, "Open": 2}
    # Ten synchronous choices, ending on a reversal, with every result read at once.
    seen = page.evaluate("""() => ['open','all','marked','open','marked','all','open','marked','open','marked'].map(id => {
        document.getElementById(id).click()
        return [id, document.querySelectorAll('[name=show]:checked').length,
                document.querySelectorAll('#notes li').length]
    })""")
    expected = {name.lower(): count for name, count in counts.items()}
    assert all(checked == 1 and rows == expected[name] for name, checked, rows in seen), seen
    running = page.evaluate("document.getAnimations().length")
    assert running == 0 if still else running <= 1, running
    page.wait_for_timeout(200)
    places = page.evaluate("""() => ['marker', 'marked'].map(id => {
        const node = document.getElementById(id)
        return (id === 'marker' ? node : node.nextElementSibling).getBoundingClientRect().left
    })""")
    assert abs(places[0] - places[1]) < 0.6, places
    page.locator("#marked").focus()
    page.keyboard.press("ArrowRight")
    assert page.get_by_role("radio", name=names[2]).is_checked() and page.locator("#notes li").count() == 2
    assert page.locator("#open").evaluate("node => node === document.activeElement")
    page.keyboard.press("ArrowRight")
    assert page.get_by_role("radio", name=names[0]).is_checked()


def check_copy(page):
    copy, note = page.locator("#copy"), page.locator("#share-note")
    # Page coordinates, because focus may scroll a narrow viewport.
    boxes = lambda: page.locator("#copy, #reveal").evaluate_all("""nodes => nodes.map(node => {
        const box = node.getBoundingClientRect()
        return [box.left + scrollX, box.top + scrollY, box.width, box.height].map(n => Math.round(n * 100) / 100)
    })""")
    copy.scroll_into_view_if_needed()
    rest = boxes()
    page.get_by_label("Simulate a refused").check()
    copy.press("Enter")
    page.wait_for_function("document.querySelector('#share-note').textContent !== ''")
    assert not page.locator("#copy .done").is_visible(), "success shown for a refused copy"
    assert "not copied" in note.inner_text() and writes(page) == []
    page.get_by_label("Simulate a refused").uncheck()
    copy.press("Enter")
    assert page.locator("#copy .rest").is_visible(), "success shown before the reply"
    page.locator("#copy .done").wait_for(state="visible")
    assert boxes() == rest, "the button or its neighbour moved"
    assert copy.evaluate("node => node === document.activeElement") and writes(page) == ["copy"]

    # A second press restarts the hold time.
    page.wait_for_timeout(1000)
    copy.press("Enter")
    page.locator("#copy .done").wait_for(state="visible")
    page.wait_for_timeout(1100)
    assert page.locator("#copy .done").is_visible()
    page.locator("#copy .rest").wait_for(state="visible", timeout=2000)
    assert boxes() == rest and note.inner_text() == "" and writes(page) == ["copy"]

    # The first request replies last and must be ignored.
    page.evaluate("""() => { window.replies = []; window.kept = clipboard
        clipboard = () => new Promise((accept, refuse) => replies.push({accept, refuse})) }""")
    copy.press("Enter")
    copy.press("Enter")
    page.evaluate("replies[1].refuse(Error('refused'))")
    page.wait_for_function("document.querySelector('#share-note').textContent !== ''")
    page.evaluate("replies[0].accept()")
    page.wait_for_timeout(50)
    assert "not copied" in note.inner_text() and writes(page) == [], "an old reply won"
    page.evaluate("clipboard = kept")

    # The recovery named in the message works, and a pending reply cannot replace it.
    copy.press("Enter")
    page.locator("#reveal").click()
    page.wait_for_timeout(150)
    assert note.inner_text() == "desk.example/tape-14" and writes(page) == []


def check_hold(page, still):
    hold, note = page.locator("#hold"), page.locator("#archive-note")
    hold.scroll_into_view_if_needed()
    x, y = middle(hold)

    def press(wait):
        page.mouse.move(x, y)
        page.mouse.down()
        page.wait_for_timeout(wait)

    def cancelled(route):
        assert "Not archived" in note.inner_text(), route
        assert writes(page) == [] and hold.get_attribute("data-state") == "rest", route
        assert page.locator("#fill").evaluate("node => new DOMMatrix(getComputedStyle(node).transform).a") == 0, route

    press(200)
    fill = page.locator("#fill").evaluate("node => new DOMMatrix(getComputedStyle(node).transform).a")
    assert fill == 0 if still else 0 < fill < 1, fill
    page.mouse.up()
    cancelled("early release")
    press(1000)
    assert "Release now" in hold.inner_text() and writes(page) == [], "wrote before release"
    page.mouse.move(x, y - 120)
    page.mouse.move(x, y)
    page.mouse.up()
    cancelled("moved out and back")
    press(1000)
    page.keyboard.press("Escape")
    page.mouse.up()
    cancelled("Escape")
    press(1000)
    page.evaluate("window.dispatchEvent(new Event('blur'))")
    page.mouse.up()
    cancelled("window blur")
    press(100)
    page.evaluate(HIDE_PAGE)
    page.mouse.up()
    cancelled("page hidden")
    press(1000)
    page.mouse.up()
    assert writes(page) == ["archive"] and note.inner_text() == "Tape 14 is archived."
    undo = page.locator("#undo")
    assert undo.evaluate("node => node === document.activeElement")
    undo.press("Enter")
    assert writes(page) == ["restore"]

    # Keyboard and plain taps reach the same result without timing.
    for open_with in (lambda: hold.press("Space"), lambda: hold.press("Enter"), lambda: page.locator("#tap").click()):
        open_with()
        assert page.locator("#yes").evaluate("node => node === document.activeElement") and writes(page) == []
        page.locator("#no").click()
        assert hold.is_visible() and writes(page) == []
        open_with()
        page.locator("#yes").press("Enter")
        assert writes(page) == ["archive"]
        undo.click()
        assert writes(page) == ["restore"]


def check_touch_cancel(page):
    """The browser takes over a gesture: a real pointercancel through the touch pipeline."""
    cdp = page.context.new_cdp_session(page)

    def touch(kind, point=None):
        points = [{"x": point[0], "y": point[1]}] if point else []
        cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})

    page.get_by_role("slider").scroll_into_view_if_needed()
    before = speed(page)
    touch("touchStart", at_speed(page, 1.6))
    touch("touchMove", at_speed(page, 1.8))
    assert speed(page) != before, "touch did not reach the slider"
    touch("touchCancel")
    assert speed(page) == before and writes(page) == [], "touch cancel changed the value"
    hold = page.locator("#hold")
    hold.scroll_into_view_if_needed()
    touch("touchStart", middle(hold))
    page.wait_for_timeout(1000)
    assert hold.get_attribute("data-state") == "ready"
    touch("touchCancel")
    assert "Not archived" in page.locator("#archive-note").inner_text() and writes(page) == []


def check_rest(page):
    page.wait_for_timeout(200)
    # Playwright polls with frames in the page, so count only an undisturbed interval.
    page.evaluate("frames_asked = 0")
    page.wait_for_timeout(300)
    assert page.evaluate("document.getAnimations().length") == 0, "movement at rest"
    assert page.evaluate("frames_asked") == 0, "scripted frames at rest"


def open_page(browser, html, width, height, scheme, motion):
    context = browser.new_context(viewport={"width": width, "height": height}, color_scheme=scheme,
                                  reduced_motion=motion, has_touch=width < 500)
    context.add_init_script(COUNT_FRAMES)
    page = context.new_page()
    page.set_default_timeout(5000)
    page.errors = []
    page.on("pageerror", lambda error: page.errors.append(str(error)))
    page.route("**/*", lambda route: route.fulfill(body=html, content_type="text/html")
               if route.request.url == "http://tape.test/" else route.abort())
    page.goto("http://tape.test/")
    return page


def run(browser, html, state, out):
    width, height, scheme, motion = state
    page = open_page(browser, html, *state)
    still = motion == "reduce"
    check_initial_view(page)
    # The page clips sideways overflow, so read element edges instead of scroll width.
    wide = page.locator("main *:visible").evaluate_all("""nodes => nodes.filter(node => {
        const box = node.getBoundingClientRect()
        return box.left < 0 || box.right > innerWidth
    }).map(node => node.id || node.tagName)""")
    assert not wide, wide
    small = page.locator("button:visible, .segments label, [type=number], #speed").evaluate_all(
        "nodes => nodes.filter(n => n.getBoundingClientRect().height < 44).map(n => n.id || n.textContent)")
    assert not small, small
    name = f"{width}-{scheme}-{motion}"
    if out:
        page.screenshot(path=out / f"{name}.png", full_page=True)
    check_value(page)
    check_segments(page, still)
    check_copy(page)
    check_hold(page, still)
    if width < 500:
        check_touch_cancel(page)
    check_rest(page)
    if out:
        page.screenshot(path=out / f"{name}-after.png", full_page=True)
    assert not page.errors, page.errors
    page.context.close()
    log("passed", name)


# Each seeded defect restores a counterexample from the guide.
DEFECTS = [
    ("the reading drifts after release", "    drag = null\n    commit()\n",
     "    drag = null\n    commit()\n    setTimeout(() => show(draft + 0.05), 400)\n", check_value),
    ("a cancelled drag keeps its draft", "releasePointerCapture(pointer)\n    show(confirmed)",
     "releasePointerCapture(pointer)", check_value),
    ("a refused copy looks successful", "copy.dataset.state = worked ? 'done' : 'rest'",
     "copy.dataset.state = 'done'", check_copy),
    ("the hold writes before release", "label.textContent = 'Release now' }, HOLD)",
     "label.textContent = 'Release now'; writes.push('archive') }, HOLD)", lambda page: check_hold(page, False)),
]


def run_defect(browser, html, defect):
    name, good, bad, check = defect
    assert html.count(good) == 1, name
    page = open_page(browser, html.replace(good, bad), 1280, 800, "light", "no-preference")
    try:
        check(page)
    except AssertionError as exc:
        log("caught", name, "->", str(exc).splitlines()[0])
    else:
        raise AssertionError(f"seeded defect passed: {name}")
    page.context.close()


def main(options, out):
    from playwright.sync_api import sync_playwright

    html = PAGE.read_text(encoding="utf-8")
    states = [(*size, *look) for size in ((1280, 800), (390, 844))
              for look in (("light", "no-preference"), ("dark", "no-preference"), ("light", "reduce"))]
    jobs = [lambda browser, state=state: run(browser, html, state, out) for state in states]
    jobs += [lambda browser, defect=defect: run_defect(browser, html, defect) for defect in DEFECTS]

    # The sync API belongs to one thread, so every job owns a browser.
    def work(job):
        with sync_playwright() as pw:
            browser = pw.chromium.launch(**options)
            try:
                job(browser)
                return browser.version
            finally:
                browser.close()

    with ThreadPoolExecutor(max_workers=4) as pool:
        versions = set(pool.map(work, jobs))
    log("Chromium", *versions, len(states), "states,", len(DEFECTS), "defects caught")


if __name__ == "__main__":
    with browser_replay("motion-patterns", channel="msedge") as options:
        out = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else None
        assert out is None or (out.is_dir() and not any(out.iterdir())), "output must be an empty directory"
        main(options, out)
