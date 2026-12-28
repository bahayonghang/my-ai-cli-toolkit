"""Optional offline queue replay. A pass must reproduce the documented defects."""

from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from browser_replay import browser_replay, log


FIXTURE = Path(__file__).resolve().parent / "fixtures/task-aware/queue"
SHORT = ["Q-07", "Q-08"]
AT_LIMIT = ["PROOF-BINDER-20A", "PROOF-BINDER-20B"]
LONG = ["PROOF-BINDER-2026-116A", "PROOF-BINDER-2026-116B"]


def snapshot(project):
    return {p.relative_to(project): p.read_bytes() if p.is_file() else None for p in project.rglob("*")}


def observe(page, selector):
    # Include repeated writes to a live region or the local copy buffer.
    page.locator(selector).evaluate("""node => {
        window.monitor?.disconnect()
        window.updates = []
        window.monitor = new MutationObserver(changes => {
            for (const change of changes)
                for (const child of change.addedNodes) updates.push(child.textContent)
        })
        monitor.observe(node, {childList: true})
    }""")


def exercise(page, target, index, expected_copy):
    # Enter the list from the toolbar and use only Tab/Enter to reach this row.
    page.get_by_role("button", name="Clear").focus()
    for _ in range(2 * index + 1):
        page.keyboard.press("Tab")
    row = page.get_by_role("listitem").nth(index)
    assert row.get_by_role("button", name="Open").evaluate("b => b === document.activeElement")
    page.keyboard.press("Enter")
    detail = page.get_by_role("article").inner_text()
    assert detail == target + " / " + row.get_by_role("heading").inner_text(), detail
    page.keyboard.press("Tab")
    assert row.get_by_role("button", name="Copy ID").evaluate("b => b === document.activeElement")
    observe(page, "#buffer")
    page.keyboard.press("Enter")
    copy = page.locator("#buffer").inner_text()
    log("opened", target, "copied", copy)
    assert copy == expected_copy and page.evaluate("updates") == [copy], (target, copy)
    page.keyboard.press("Shift+Tab")
    page.keyboard.press("Enter")
    assert not page.get_by_role("article").count()


def check_identity(page):
    clipped = "PROOF-BINDER-20…"
    for batch, ids, shown, counts in [
        ("Morning", SHORT, SHORT, ["Copies 9", "Copies 2"]),
        ("Supplement", SHORT, SHORT, ["Copies 10", "Copies 2"]),
        ("Afternoon", LONG, [clipped, clipped], ["Copies unknown", "Copies 0"]),
        ("Reprint", LONG[1:], [clipped], ["Copies 0"]),
        ("Local", AT_LIMIT, AT_LIMIT, ["Copies unknown", "Copies 0"]),
        ("Rerun", AT_LIMIT[1:], AT_LIMIT[1:], ["Copies 0"]),
    ]:
        assert batch in page.locator("option").all_text_contents(), f"missing batch {batch}"
        page.get_by_role("combobox").select_option(batch)
        labels = page.locator("li code").all_inner_texts()
        log(batch, "labels", labels)
        assert labels == shown and page.get_by_role("searchbox").input_value() == ""
        assert page.evaluate("[scrollX, scrollY]") == [0, 0]
        if batch in ("Afternoon", "Local"):
            assert [len(title) for title in page.locator("li h2").all_inner_texts()] == [30, 76]
        assert page.locator("li span").all_inner_texts() == counts
        assert page.locator("li h2, li code").evaluate_all(
            "labels => labels.every(t => t.scrollWidth <= t.clientWidth && t.scrollHeight <= t.clientHeight)"
        )
        for index, target in enumerate(ids):
            exercise(page, target, index, shown[index])


def check_movement(page):
    batches = page.get_by_role("combobox")
    batches.select_option("Morning")
    first, second = page.get_by_role("button", name="Open").all()
    old = first.bounding_box()
    edge = (old["x"] + 2, old["y"] + old["height"] / 2)
    y = second.bounding_box()["y"]
    page.mouse.click(*edge)
    assert page.get_by_role("article").inner_text().startswith("Q-07 / ")
    expanded = second.bounding_box()["y"]
    assert expanded > y
    first.click()
    assert second.bounding_box()["y"] == y
    batches.select_option("Supplement")
    moved = first.bounding_box()
    page.mouse.click(*edge)
    opened = page.get_by_role("article").all_inner_texts()
    log("intentional expansion", y, expanded, "9 to 10", old["x"], moved["x"], "click", edge, opened)
    assert old["y"] == moved["y"] and moved["x"] > edge[0] and not opened
    first.click()
    assert page.get_by_role("article").inner_text().startswith("Q-07 / ")
    first.click()


def find(page, query):
    field = page.get_by_role("searchbox")
    field.fill(query)
    field.press("Enter")


def check_recovery(page):
    batches = page.get_by_role("combobox")
    status = page.get_by_role("status")
    field = page.get_by_role("searchbox")
    hold = page.get_by_role("checkbox")
    batches.select_option("Morning")
    page.get_by_role("button", name="Open").last.click()
    assert page.get_by_role("article").inner_text() == "Q-08 / Foldout map"
    batches.select_option("Evening")
    assert status.inner_text() == "Empty batch" and not page.locator("li, main article").count()
    assert not page.locator("main .open, main .copy").count()

    batches.select_option("Morning")
    find(page, "Q-99")
    assert status.inner_text() == "No matches" and not page.locator("li, main .open, main .copy").count()
    page.get_by_role("button", name="Clear").press("Enter")
    assert field.input_value() == "" and page.locator("li code").all_inner_texts() == SHORT
    assert page.evaluate("scrollY") == 0
    page.get_by_role("button", name="Open").last.click()
    hold.check()
    find(page, "Q-08")
    page.get_by_role("button", name="Fail").click()
    retry = page.get_by_role("button", name="Retry")
    assert status.inner_text() == "Could not load" and field.input_value() == "Q-08"
    assert retry.evaluate("el => el === document.activeElement")
    hold.uncheck()
    retry.press("Enter")
    assert field.input_value() == "Q-08" and field.evaluate("el => el === document.activeElement")
    assert page.locator("li code").all_inner_texts() == ["Q-08"]
    assert page.get_by_role("article").inner_text() == "Q-08 / Foldout map"
    assert status.inner_text() == "1 found" and not retry.count()
    log("empty source, no matches, clear, failure, retry", field.input_value(), "selected and search focused")


def check_late_reply(page, outcome):
    hold = page.get_by_role("checkbox")
    hold.uncheck()
    page.get_by_role("button", name="Clear").click()
    page.get_by_role("button", name="Copy ID").first.click()
    assert page.locator("#buffer").inner_text() == "Q-07"
    page.get_by_role("button", name="Open").first.click()
    hold.check()
    find(page, "Q-07")
    find(page, "Q-08")
    pending = page.locator("#pending > div")
    assert pending.all_inner_texts() == ["Q-07 Deliver Fail", "Q-08 Deliver Fail"]
    pending.last.get_by_role("button", name="Deliver").click()
    open_job = page.get_by_role("button", name="Open")
    open_job.press("Enter")
    observe(page, "[role=status]")

    def check_current():
        assert page.get_by_role("searchbox").input_value() == "Q-08"
        assert page.locator("li code").all_inner_texts() == ["Q-08"]
        assert page.get_by_role("article").inner_text() == "Q-08 / Foldout map"
        assert open_job.evaluate("el => el === document.activeElement")
        assert page.get_by_role("status").inner_text() == "1 found" and not page.evaluate("updates")

    check_current()
    # Deliver the local event without moving focus to the demo controls.
    pending.get_by_role("button", name=outcome).dispatch_event("click")
    check_current()
    assert not pending.count() and not page.get_by_role("button", name="Retry").count()
    page.get_by_role("button", name="Copy ID").click()
    assert page.locator("#buffer").inner_text() == "Q-08"
    open_job.click()
    assert not page.get_by_role("article").count()
    open_job.click()
    assert page.get_by_role("article").inner_text() == "Q-08 / Foldout map"
    log("Q-07, Q-08, deliver Q-08,", outcome, "Q-07 -> Q-08 kept, copied and reopened, no status writes")


def run(browser, project, width, motion):
    page = browser.new_page(viewport={"width": width, "height": 800}, reduced_motion=motion)
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto((project / "index.html").as_uri())
    page.evaluate("document.fonts.ready")
    assert page.evaluate("[innerWidth, innerHeight, scrollX, scrollY]") == [width, 800, 0, 0]
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    bounds = page.locator("li button").evaluate_all("nodes => nodes.map(n => n.getBoundingClientRect().toJSON())")
    assert len(bounds) == 4 and all(0 <= b["left"] < b["right"] <= width and 0 <= b["top"] < b["bottom"] <= 800
                                    for b in bounds), bounds
    log(width, motion, "initial Open and Copy bounds", [(b["x"], b["y"], b["width"], b["height"]) for b in bounds])
    check_identity(page)
    check_movement(page)
    check_recovery(page)
    for outcome in ("Deliver", "Fail"):
        check_late_reply(page, outcome)
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    with browser_replay("queue-224", channel="msedge") as options:
        from playwright.sync_api import sync_playwright

        with TemporaryDirectory() as tmp, sync_playwright() as pw:
            project = Path(tmp)
            for name in ("index.html", "samples.js"):
                copyfile(FIXTURE / name, project / name)
            (project / ".backups").mkdir()
            copyfile(project / "index.html", project / ".backups/index.html")
            before = snapshot(project)
            browser = pw.chromium.launch(**options)
            log("Chromium", browser.version)
            try:
                run(browser, project, 1280, "no-preference")
                run(browser, project, 390, "reduce")
            finally:
                browser.close()
                assert snapshot(project) == before, "project tree changed"
            log("tree unchanged", len(before), "entries")
