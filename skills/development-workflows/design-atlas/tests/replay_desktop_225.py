"""Opt-in Web interaction checks. See reports/225.md for the two inputs."""

import json
from pathlib import Path
import shutil
import sys
import tempfile

from browser_replay import browser_replay, log


TESTS = Path(__file__).resolve().parent
CASE = TESTS / "fixtures/task-aware/desktop-commands"
sys.path.insert(0, str(TESTS.parent / "scripts"))


def start(page, project):
    page.goto((project / "index.html").as_uri())
    page.evaluate("document.fonts.ready")
    bounds = page.evaluate("""() => ['queues', 'manifest'].map(id => {
      const {x, y, right, bottom} = document.getElementById(id).getBoundingClientRect()
      return [x, y, right, bottom]
    })""")
    assert page.evaluate("[innerWidth, innerHeight, scrollX, scrollY]") == [1280, 800, 0, 0]
    assert all(0 <= x < r <= 1280 and 0 <= y < b <= 800 for x, y, r, b in bounds), bounds
    assert not page.locator("#panel").is_visible() and not page.locator("#drawer").is_visible()
    return bounds


def commands(page):
    for key, tab, label in [
        ("Control+k", "east", "East · Busy"),
        ("ArrowRight", "west", "West · Error"),
        ("ArrowRight", "north", "North · Complete"),
        ("Escape", "north", None),
        ("Control+k", "north", "North · Complete"),
        ("ArrowLeft", "west", "West · Error"),
    ]:
        page.keyboard.press(key)
        state = page.evaluate("""() => [
          document.activeElement.id,
          [...document.querySelectorAll('[aria-selected=true]')].map(tab => tab.id),
          document.getElementById('panel').hidden ? null : document.getElementById('result').innerText,
          document.getAnimations().length
        ]""")
        assert state == [tab if label else "queues", [tab], label, 0], (key, state)


def reverse(page):
    # Take the opposing action in the measured frame, before another driver round trip.
    page.locator("#manifest").click()
    page.evaluate("Promise.all(document.getAnimations().map(a => a.finished))")
    assert page.evaluate("document.activeElement.id") == "dismiss"
    before, after, width = page.evaluate("""async () => {
      const pane = document.getElementById('drawer')
      const x = () => new DOMMatrix(getComputedStyle(pane).transform).m41
      document.getElementById('dismiss').click()
      const limit = performance.now() + 1000
      do {
        await new Promise(requestAnimationFrame)
      } while (x() < 1 && performance.now() < limit)
      const before = x()
      document.getElementById('manifest').click()
      return [before, x(), pane.offsetWidth]
    }""")
    log("reverse [before, after, width]", before, after, width)
    assert 0 < before < width and abs(after - before) < 1, (before, after, width)
    page.wait_for_timeout(480)  # Past both the 220ms exit and the old cleanup deadline.
    return page.evaluate("""() => [
      document.activeElement.id,
      document.querySelectorAll('#drawer:not([inert])').length,
      document.querySelectorAll('#detail').length,
      document.getElementById('detail').innerText,
      document.getElementById('manifest').ariaExpanded,
      document.getAnimations().length
    ]""")


def dismiss(page):
    page.keyboard.press("Escape")
    assert page.evaluate("document.activeElement.id") == "manifest"
    page.locator("#drawer").wait_for(state="hidden", timeout=1000)
    x, y = page.locator("#queues").evaluate("""node => {
      const rect = node.getBoundingClientRect()
      return [rect.x + rect.width / 2, rect.y + rect.height / 2]
    }""")
    page.mouse.click(x, y)
    assert page.locator("#panel").is_visible()
    assert page.evaluate("document.activeElement.id") == "east"


def check_surface(page, decision):
    from palette import contrast, over

    surface = decision["effective"] + " / " + (decision["reason"] or "available")
    state = page.evaluate("""() => {
      const tab = document.querySelector('#west:focus-visible[aria-selected=true]')
      const panel = getComputedStyle(document.getElementById('panel'))
      const selected = tab && getComputedStyle(tab)
      return [document.getElementById('surface').parentElement.innerText, panel.backgroundColor,
              panel.backdropFilter, selected?.textDecorationLine, selected?.outlineWidth,
              selected?.outlineColor, selected?.color, document.getElementById('result').innerText]
    }""")
    glass = decision["effective"] == "web-filter"
    dark = decision["ground"] == "black"
    fill = "rgb(0, 0, 0)" if dark else "rgb(255, 255, 255)"
    ink = "rgb(255, 255, 255)" if dark else "rgb(17, 34, 58)"
    if decision["ground"] == "contrast":
        ink = "rgb(0, 0, 0)"
    caption = "Preference · web-filter / Surface · " + surface
    assert state == [caption, "rgba(255, 255, 255, 0.86)" if glass else fill,
                     "blur(20px)" if glass else "none", "underline", "3px", ink, ink,
                     "West · Error"], (decision, state)
    floor = over("#ffffff", "#000000", .86) if glass else "#ffffff"
    ratio = contrast("#11223a", floor) if decision["ground"] == "theme" else contrast("#ffffff", "#000000")
    assert ratio >= 4.5, ratio
    return surface, round(ratio, 2)


def preference_replay(page, project):
    import materials

    rows = json.loads((TESTS / "fixtures/material-decisions.json").read_text(encoding="utf-8"))
    row = next(r for r in rows if r["id"] == "web-filter-unavailable")
    motion, solid = "reduce_motion", "app_reduce"
    for sequence in (
        [motion, solid, motion, solid],
        [solid, motion, solid, motion],
        [solid, "system_reduce", solid, "system_reduce", "oled", "high_contrast",
         "high_contrast", "oled", solid, "unsupported", solid, "unsupported"],
    ):
        start(page, project)
        commands(page)
        active = set()
        for toggle in [None, *sequence]:
            if toggle:
                page.locator("#" + toggle).click()
                active.symmetric_difference_update([toggle])
                page.keyboard.press("Escape")
                page.keyboard.press("Control+k")
            host = row["host"] if "unsupported" in active else {**row["host"], **row["restore"]["host"]}
            settings = {key: key in active for key in row["settings"]}
            decision = materials.resolve_material("web-filter", host, settings)
            surface, ratio = check_surface(page, decision)
            moving = page.evaluate("""() => {
              document.getElementById('manifest').click()
              return document.getAnimations().some(a => a.transitionProperty === 'transform')
            }""")
            assert moving == (motion not in active), (active, moving)
            log(toggle, surface, decision["ground"], "moving", moving, "contrast", ratio)
            assert page.evaluate("document.activeElement.id") == "dismiss"
            assert page.locator("#detail").inner_text() == "West manifest"
            page.keyboard.press("Escape")
            assert page.evaluate("document.activeElement.id") == "manifest"
            if not moving:
                assert page.evaluate("document.getAnimations().length") == 0
            page.locator("#drawer").wait_for(state="hidden", timeout=1000)


def run(options):
    from playwright.sync_api import sync_playwright

    with sync_playwright() as api, tempfile.TemporaryDirectory() as directory:
        browser = api.chromium.launch(**options)
        page = browser.new_page(viewport={"width": 1280, "height": 800}, offline=True,
                                reduced_motion="no-preference")
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        project = Path(directory)
        shutil.copytree(CASE / "project", project, dirs_exist_ok=True)
        log(browser.version, "trigger bounds", start(page, project))
        page.keyboard.press("Control+k")
        page.keyboard.press("ArrowRight")
        assert page.locator("#west:focus[aria-selected=true]").count() == 1
        assert page.locator("#result").inner_text() == "East · Busy"
        start(page, project)
        stale = reverse(page)
        assert stale[:5] == ["manifest", 0, 1, "", "true"], stale
        start(page, project)
        page.locator("#reduce_motion").check()
        page.locator("#manifest").click()
        page.keyboard.press("Escape")
        assert page.evaluate("document.activeElement.id") != "manifest"
        shutil.copyfile(CASE / "desk.js", project / "desk.js")
        start(page, project)
        page.locator("#reduce_motion").check()
        commands(page)
        start(page, project)
        observed = reverse(page)
        assert observed == ["dismiss", 1, 1, "East manifest", "true", 0], observed
        dismiss(page)
        preference_replay(page, project)
        assert not errors, errors
        browser.close()


if __name__ == "__main__":
    with browser_replay("desktop-commands", channel="msedge") as launch:
        run(launch)
