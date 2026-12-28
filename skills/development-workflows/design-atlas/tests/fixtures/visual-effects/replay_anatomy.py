"""Opt-in, offline Edge replay for an unedited anatomy scaffold and a new evidence folder."""

import io
import json
from pathlib import Path
import sys

from PIL import Image
from playwright.sync_api import sync_playwright


BRIEF = json.loads(Path(__file__).with_name("anatomy-brief.json").read_text(encoding="utf-8"))


def finish(starter, result):
    """Apply only the F-16 brief. Keep the original table and SVG in the starter."""
    result.mkdir()
    for name in ("section.svg", "parts.txt", "index.html", "manifest.json"):
        content = (starter / name).read_text(encoding="utf-8")
        content = content.replace("F-08", BRIEF["drawing"]).replace("#ef932b", BRIEF["ink"])
        content = content.replace("厚度 8", f"厚度 {BRIEF['thickness']}")
        if name == "section.svg":
            # Anchor C on y=330. Keep the outer ports fixed and share the extra depth.
            height = BRIEF["thickness"] * 3
            top = 330 - height // 2
            content = content.replace('height="132"', f'height="{top - 186}"')
            content = content.replace('y="318" width="144" height="24"',
                                      f'y="{top}" width="144" height="{height}"')
            content = content.replace('y="342"', f'y="{top + height}"')
        (result / name).write_text(content, encoding="utf-8")


def preview(page, folder, evidence):
    page.goto((folder / "index.html").as_uri())
    for width in (1280, 1440, 841, 840, 768, 390, 320):
        page.set_viewport_size({"width": width, "height": 800})
        page.evaluate("document.fonts.ready")
        page.locator("img").evaluate("img => img.decode()")
        assert page.evaluate("scrollY === 0 && document.documentElement.scrollWidth <= innerWidth")
        # Keep at least three characters with the terminal punctuation in the short note.
        assert page.locator("p").evaluate("""p => {
          const r = document.createRange()
          r.setStart(p.firstChild, p.textContent.length - 4)
          r.setEnd(p.firstChild, p.textContent.length)
          return r.getClientRects().length === 1
        }""")
        print(width, page.locator("img").bounding_box(), page.locator("a").first.bounding_box())
        page.screenshot(path=evidence / f"preview-{width}.png", full_page=True)
    page.set_viewport_size({"width": 390, "height": 800})
    page.keyboard.press("Tab")
    assert page.locator("a").first.evaluate("a => a === document.activeElement && a.matches(':focus-visible')")
    assert page.locator("a").count() == 2
    for file in ("section.svg", "parts.txt"):
        page.locator(f'a[href="{file}"]').press("Enter")
        page.wait_for_url((folder / file).as_uri())
        if file == "parts.txt":
            assert "墨路滤筒" in page.locator("body").inner_text()
        page.go_back()
        assert page.locator("ol li").count() == 5
    page.locator("img").evaluate("img => img.style.display = 'none'")
    assert all(step.is_visible() for step in page.locator("li").all())


# Read rendered endpoints and text. Compute hits in the actual target's coordinate system.
INSPECT = """() => {
  const box = e => e.getBoundingClientRect()
  const labels = Array.from(document.querySelectorAll('text'), box)
  const overlaps = (a,b) => a.right > b.left && b.right > a.left && a.bottom > b.top && b.bottom > a.top
  const clipped = labels.some(r => !r.width || r.left < 0 || r.right > innerWidth || r.top < 0 || r.bottom > innerHeight)
  const crowded = labels.some((r,i) => labels.slice(i+1).some(s => overlaps(r,s)))
  const parts = Array.from(document.querySelectorAll('#channel rect'))
  const hits = {}
  for (const wire of document.querySelectorAll('polyline')) {
    const end = wire.getPointAtLength(wire.getTotalLength()).matrixTransform(wire.getScreenCTM())
    hits[wire.id] = parts.filter(p => p.isPointInFill(end.matrixTransform(p.getScreenCTM().inverse()))).map(p => p.id)
  }
  return {hits, clipped, crowded, seams: parts.slice(1).map((p,i) => box(p).top - box(parts[i]).bottom)}
}"""


def inspect(page, folder, evidence, thickness):
    page.goto((folder / "section.svg").as_uri())
    table = (folder / "parts.txt").read_text(encoding="utf-8")
    assert f"厚度 {thickness} mm" in (folder / "index.html").read_text(encoding="utf-8")
    assert f"C 滤片 D 厚度 {thickness}" in table
    assert page.locator("#C").get_attribute("height") == str(3 * thickness)
    assert f"厚度 {thickness} mm" in page.locator("#label-C").text_content()
    for width in (480, 390, 320, 1440):
        page.set_viewport_size({"width": width, "height": max(648, width * 648 // 480)})
        page.evaluate("document.fonts.ready")
        result = page.evaluate(INSPECT)
        print(width, result)
        assert not result["clipped"] and not result["crowded"]
        assert result["hits"] == {"to-" + key: [key] for key in "ABCDE"}
        assert all(abs(gap) < .01 for gap in result["seams"])
        pixels = page.screenshot(path=evidence / f"section-{width}.png")
        if width == 480:
            # C must cross the dark collar with a visible outline.
            image = Image.open(io.BytesIO(pixels)).convert("L")
            assert image.getpixel((222, 332)) - image.getpixel((222, 330)) > 100, "C disappears on collar"
            for key in ("sheet", "housing", "channel", "flow", "leaders", "labels"):
                layer = page.locator("#" + key)
                layer.evaluate("e => e.style.display = 'none'")
                assert page.screenshot(path=evidence / f"without-{key}.png") != pixels
                layer.evaluate("e => e.style.display = ''")
                assert page.screenshot() == pixels
        if width == 1440:
            page.screenshot(path=evidence / "joint.png", clip={"x": 90, "y": 820, "width": 1330, "height": 340})
    page.set_viewport_size({"width": 390, "height": 800})
    page.evaluate("document.documentElement.style.filter = 'grayscale(1)'")
    page.screenshot(path=evidence / "gray.png")


def replay(browser, starter, output):
    output.mkdir()
    context = browser.new_context(offline=True, java_script_enabled=False)
    requests = []
    context.on("request", lambda r: requests.append(r.url))
    finished = output / BRIEF["drawing"]
    finish(starter, finished)
    for folder, depth in ((starter, 8), (finished, BRIEF["thickness"])):
        evidence = output / f"check-{depth}"
        evidence.mkdir()
        page = context.new_page()
        preview(page, folder, evidence)
        inspect(page, folder, evidence, depth)
        page.close()
    assert (output / "check-8/section-480.png").read_bytes() != (output / "check-16/section-480.png").read_bytes()

    # Move the physical endpoint without changing IDs, label text, or the correct table.
    fault = BRIEF["miswire"]
    wrong = output / "miswire.svg"
    original = (finished / "section.svg").read_text(encoding="utf-8")
    wrong.write_text(original.replace("305,330 197,330", fault["points"]), encoding="utf-8")
    initial = {f: f.read_bytes() for f in (wrong, *finished.iterdir(), *starter.iterdir())}
    page = context.new_page()
    page.set_viewport_size({"width": 480, "height": 648})
    page.goto(wrong.as_uri())
    hits = page.evaluate(INSPECT)["hits"]
    errors = {key: value for key, value in hits.items() if value != [key.removeprefix("to-")]}
    assert errors == {"to-" + fault["label"]: [fault["lands_on"]]}, errors
    page.screenshot(path=output / "miswire.png")
    assert initial == {f: f.read_bytes() for f in (wrong, *finished.iterdir(), *starter.iterdir())}
    assert requests and all(url.startswith("file:") for url in requests), requests
    print(browser.version, "offline replay passed, caught", errors)
    context.close()


if __name__ == "__main__":
    with sync_playwright() as p:
        edge = p.chromium.launch(channel="msedge", headless=True)
        try:
            replay(edge, *(Path(arg).resolve() for arg in sys.argv[1:]))
        finally:
            edge.close()
