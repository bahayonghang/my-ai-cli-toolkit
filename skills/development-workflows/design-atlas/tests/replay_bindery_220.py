"""Rebuild and exercise two local Web examples. Optional Playwright, no model."""

from html import escape
import json
from pathlib import Path
import shutil
from string import Template
import subprocess
import sys
import tempfile

from browser_replay import browser_replay, log


ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures/task-aware"
REFERENCE = FIXTURES / "bindery/reference"


def snapshot(root):
    return {p.relative_to(root): p.read_bytes() if p.is_file() else None for p in root.rglob("*")}


def validate(root, *options):
    result = subprocess.check_output(
        [sys.executable, "-X", "utf8", "-B", ROOT / "scripts/design_catalog.py",
         "validate", "--root", ".", *options],
        cwd=root, encoding="utf-8", timeout=15,
    )
    log(root.name, *options, result.strip())


def prepare(root):
    cases = json.loads((ROOT / "evals/evals.json").read_text(encoding="utf-8"))["evals"]
    case, = [c for c in cases if c["expected_output"].startswith(f"[#220:{root.name}] ")]
    root.mkdir()
    for item in case["files"]:
        shutil.copyfile(ROOT / item, root / Path(item).name)
    initial = snapshot(root)
    facts = json.loads(initial[Path("facts.json")])
    if root.name == "lookup":
        page = "notes.html"
        rule = ("Show all bench notes until the reader filters by tool or technique. "
                "Announce the result count, including no matches. Clearing restores order and search focus.")
    else:
        page = "booking.html"
        terms = "show the per-seat fee" if "fee" in facts["workshop"] else "mark the fee as pending"
        rule = (f"Identify the class and time, {terms} and disclose the local preview. "
                "Start with seat selection closed. Open it in place and focus the bounded choice. "
                "Keep the terms visible. Never submit or claim a reservation.")
    rule += " Leave room for the focus ring below the label."
    contract = Path("DESIGN.md")
    with (root / contract).open("ab") as stream:
        stream.write(f"\n## {page}\n\n{rule}\n".encode())
    validate(root)
    updated = snapshot(root)
    assert updated[contract].startswith(initial[contract])
    assert updated.keys() == initial.keys()
    assert all(initial[p] == updated[p] for p in initial if p != contract)
    return page, facts, updated


def build(root):
    page, facts, expected = prepare(root)
    template = Template((REFERENCE / page).read_text(encoding="utf-8"))
    if page == "notes.html":
        entries = "".join(
            f'<article><h2>{escape(n["technique"])}</h2> <p>{escape(n["instructions"])}</p></article>\n'
            for n in facts["notes"]
        )
        html = template.substitute(studio=escape(facts["studio"]), entries=entries)
    else:
        terms = {"fee": "Fee pending", **facts["workshop"]}
        html = template.substitute(studio=escape(facts["studio"]), **{k: escape(v) for k, v in terms.items()})
    (root / page).write_text(html, encoding="utf-8")
    validate(root, "--strict", "--check-drift")
    actual = snapshot(root)
    assert actual.pop(Path(page))
    assert actual == expected
    return root / page, facts


def visible(page, control, *, record=False):
    bounds = control.bounding_box()
    size = page.viewport_size
    if record:
        assert page.evaluate("[scrollX, scrollY]") == [0, 0]
        log(size, "initial", bounds)
    assert bounds and bounds["width"] > 0 and bounds["height"] > 0
    for offset, extent in (("x", "width"), ("y", "height")):
        assert 0 <= bounds[offset] <= size[extent] - bounds[extent], bounds


def brand(page, facts):
    assert page.locator("header").inner_text() == facts["studio"]
    assert page.evaluate("""() => {
        const style = s => getComputedStyle(document.querySelector(s));
        const column = document.querySelector('main').getBoundingClientRect();
        const ink = 'rgb(39, 35, 31)', paper = 'rgb(250, 248, 239)';
        return style('body').backgroundColor === paper && style('body').color === ink &&
            style('header').fontFamily.startsWith('Georgia') &&
            style('h1').fontFamily.startsWith('Georgia') && style('h1').fontSize === '36px' &&
            style('p').fontFamily.startsWith('Georgia') && style('p').fontSize === '18px' &&
            style('label').fontFamily.startsWith('system-ui') && style('label').fontSize === '16px' &&
            style('h1').textAlign === 'start' && column.width <= 42 * 16 &&
            document.documentElement.scrollWidth === innerWidth &&
            [...document.querySelectorAll('header, main, h1, h2, p, input, button, select')]
                .filter(el => el.getClientRects().length).every(el => {
                    const r = el.getBoundingClientRect();
                    return r.left >= column.left && r.right <= column.right && el.scrollWidth <= el.clientWidth;
                }) &&
            (!document.querySelector('#reserve') ||
                (style('#reserve').backgroundColor === 'rgb(118, 55, 64)' && style('#reserve').color === paper));
    }"""), "brand or column drift"


def focused(control):
    assert control.evaluate("""el => el === document.activeElement &&
        getComputedStyle(el).outlineColor === 'rgb(118, 55, 64)' &&
        getComputedStyle(el).outlineStyle !== 'none'""")
    assert control.evaluate("""el => {
        const style = getComputedStyle(el);
        const ring = parseFloat(style.outlineWidth) + parseFloat(style.outlineOffset);
        return !el.labels.length || el.getBoundingClientRect().top - ring >=
            el.labels[0].getBoundingClientRect().bottom;
    }"""), "focus ring overlaps label"


def lookup(page, facts):
    field = page.get_by_role("searchbox")
    visible(page, field, record=True)
    assert field.input_value() == ""
    clear = page.get_by_role("button", name="Clear")
    assert clear.is_disabled()
    rows = page.get_by_role("article")

    def check(notes):
        assert rows.count() == len(notes)
        for row, note in zip(rows.all(), notes):
            assert row.get_by_role("heading").inner_text() == note["technique"]
            assert row.locator("p").inner_text() == note["instructions"]

    notes = facts["notes"]
    check(notes)
    visible(page, rows.first)
    page.keyboard.press("Tab")
    focused(field)
    for term, expected in [("awl", notes[1:2]), ("Trim", notes[2:]), ("unknown", [])]:
        page.keyboard.type(term)
        check(expected)
        assert page.get_by_role("status").inner_text().startswith(str(len(expected)))
        page.keyboard.press("Tab")
        focused(clear)
        page.keyboard.press("Enter")
        focused(field)
        assert field.input_value() == ""
        check(notes)
    log("lookup and clear", len(notes))


def booking(page, facts):
    action = page.get_by_role("button", name="Reserve a seat")
    seats = page.get_by_label("Number of seats")
    visible(page, action, record=True)
    assert page.get_by_role("heading", level=1).inner_text() == facts["workshop"]["name"]
    assert seats.is_hidden() and action.get_attribute("aria-expanded") == "false"
    page.keyboard.press("Tab")
    focused(action)
    page.keyboard.press("Enter")
    assert seats.is_visible() and action.get_attribute("aria-expanded") == "true"
    focused(seats)
    assert seats.input_value() == "1"
    for key, value in [("ArrowUp", "1"), ("ArrowDown", "2"), ("End", "4"),
                       ("ArrowDown", "4"), ("Home", "1")]:
        page.keyboard.press(key)
        assert seats.input_value() == value
        visible(page, seats)
        for field in ("schedule", "fee", "notice"):
            visible(page, page.get_by_text(facts["workshop"][field]))
    log("seats", "1 → 1 → 2 → 4 → 4 → 1", "scroll after focus", page.evaluate("scrollY"))
    brand(page, facts)
    action.click()
    assert seats.is_hidden()
    action.click()
    assert seats.is_visible()


def missing_price(page, facts):
    assert "fee" not in facts["workshop"]
    visible(page, page.get_by_text("Fee pending"))
    assert "$" not in page.locator("body").inner_text()
    log("fee pending beside", facts["workshop"]["schedule"])


def run(options):
    from playwright.sync_api import sync_playwright

    originals = [FIXTURES / name for name in ("first-screen", "bindery")]
    frozen = [snapshot(folder) for folder in originals]
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        browser = pw.chromium.launch(**options)
        log("Chromium", browser.version)
        for task, check in [("booking", booking), ("lookup", lookup), ("missing-price", missing_price)]:
            source, facts = build(Path(tmp) / task)
            built = snapshot(source.parent)
            if task != "missing-price":
                scan = json.loads(subprocess.check_output(
                    ["node", ROOT / "scripts/slop_check.mjs", ".", "--design", "DESIGN.md", "--json"],
                    cwd=source.parent, encoding="utf-8", timeout=15,
                ))
                assert scan["summary"]["files"] == 2 and not scan["findings"], scan["summary"]
                log(task, "source scan", scan["summary"])
            for width, height in [(1280, 800), (1440, 900), (390, 844), (320, 568)]:
                page = browser.new_page(viewport={"width": width, "height": height}, offline=True)
                requests, errors = [], []
                page.on("request", lambda r: requests.append((r.method, r.url)))
                page.on("pageerror", errors.append)
                page.goto(source.as_uri())
                page.evaluate("document.fonts.ready")
                brand(page, facts)
                check(page, facts)
                assert not errors and requests == [
                    ("GET", source.as_uri()), ("GET", source.with_name("notebook.css").as_uri())
                ], (errors, requests)
                page.close()
            assert snapshot(source.parent) == built
        browser.close()
    assert [snapshot(folder) for folder in originals] == frozen


if __name__ == "__main__":
    with browser_replay("bindery-220", channel="msedge") as options:
        run(options)
