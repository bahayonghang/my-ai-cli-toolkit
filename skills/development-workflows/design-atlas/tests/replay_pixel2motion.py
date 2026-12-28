"""Optional offline Edge acceptance. Run with a fresh directory as the sole argument."""
import hashlib
import io
import json
from math import dist
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageChops, ImageFilter
from playwright.sync_api import sync_playwright


TESTS = Path(__file__).resolve().parent
CLI = TESTS.parent / "scripts/design_catalog.py"
SIZES = [(1280, 800), (1440, 900), (390, 844), (320, 640), (640, 800), (641, 800), (768, 1024)]
MONITOR = """
  const pending = new Set(), schedule = requestAnimationFrame, cancel = cancelAnimationFrame;
  window.pendingFrames = pending;
  window.framesDrawn = 0;
  window.requestAnimationFrame = callback => {
    const id = schedule(time => { pending.delete(id); framesDrawn++; callback(time); });
    pending.add(id);
    return id;
  };
  window.cancelAnimationFrame = id => { pending.delete(id); cancel(id); };
  window.addEventListener("load", () => window.addEventListener("pagehide", () => {
    if (document.querySelector("figure")) {
      localStorage.setItem("unloaded", JSON.stringify([pending.size, document.images.length]));
    }
  }));
"""


def pixels(png):
    return Image.open(io.BytesIO(png)).convert("RGB")


def edges(mask):
    return ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(3)))


def edge_error(left, right):
    """Worst bidirectional distance, in pixel squares, between foreground boundaries."""
    a, b = edges(left), edges(right)
    assert a.getbbox() and b.getbbox()
    for radius in range(5):
        grow = ImageFilter.MaxFilter(2 * radius + 1)
        if not (ImageChops.subtract(a, b.filter(grow)).getbbox() or
                ImageChops.subtract(b, a.filter(grow)).getbbox()):
            return radius
    raise AssertionError("edge displacement exceeds four pixels")


def ink(image):
    return image.getchannel("G").point(lambda g: 255 if g < 160 else 0)


def inspect(image):
    # Locate the actual turn by the red wing, independent of the clock or JS transforms.
    x, y, r, b = ink(image).getbbox()
    clearance = min(x, y, image.width - r, image.height - b)
    assert clearance >= 3, (x, y, r, b)
    red = ImageChops.subtract(image.getchannel("R"), image.getchannel("G"))
    l, t, r, b = red.point(lambda p: 255 if p > 90 else 0).getbbox()
    return (l + r) / 2, (t + b) / 2, clearance


def sail_trial(browser, output):
    """Original sail study. Deliver only the native screenshot to the separate tracer."""
    master = output / "sail-original.svg"
    master.write_text("""<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256"
      viewBox="0 0 256 256"><title>Sail study</title>
      <path d="M34 172L127 29Q147 120 86 172Z M117 172Q166 115 148 56L219 172Z"/>
      <path fill-rule="evenodd" d="M20 185H236L203 222H60Z M164 196H197V210H164Z"/>
    </svg>""", encoding="utf-8")
    page = browser.new_page(offline=True)
    page.goto(master.as_uri())
    png = output / "sail-input.png"
    source = pixels(page.locator("svg").screenshot(path=png))
    assert source.size == (256, 256)
    original = png.read_bytes()
    sandbox = output / "empty"
    sandbox.mkdir()
    traced = subprocess.check_output(
        [sys.executable, "-E", "-P", TESTS / "trace_sail.py"], cwd=sandbox, input=original
    )
    assert not list(sandbox.iterdir()) and png.read_bytes() == original
    result = output / "sail-traced.svg"
    result.write_bytes(traced)
    assert traced.count(b"M") == 4 and b"C" in traced, "keep the aperture and smooth sail edges"
    assert b"<image" not in traced
    # Separate overlay. Orange marks pixels sensitive to a threshold change.
    grey = source.convert("L")
    band = " ".join(f"M{x},{y}h1v1h-1Z" for x in range(256) for y in range(256)
                    if 96 <= grey.getpixel((x, y)) <= 160)
    overlay = (f'<path fill="#ff8400" d="{band}"/><circle cx="148.5" cy="58.5" r="4" '
               'fill="none" stroke="#df0044"/></svg>')
    (output / "sail-review.svg").write_bytes(traced.replace(b"</svg>", overlay.encode()))
    page.goto(result.as_uri())
    vector = pixels(page.locator("svg").screenshot(path=output / "sail-reopened.png"))
    page.close()
    assert source.size == vector.size
    assert vector.getpixel((180, 203)) == (255, 255, 255)
    for box in [(163, 195, 198, 211), (24, 184, 230, 186)]:
        assert source.crop(box) == vector.crop(box), "keep the horizontal gunwale and rectangular opening"
    error = edge_error(ink(source), ink(vector))
    print("sail", hashlib.sha256(original).hexdigest(), "edge error", error,
          "bounds", ink(source).getbbox(), ink(vector).getbbox())
    assert error <= 1


def exercise(browser, folder, shots, duration):
    shots.mkdir()
    page = browser.new_page(offline=True)
    page.add_init_script(MONITOR)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    stage = page.locator(".stage")
    slider = page.get_by_role("slider")
    status = page.get_by_role("status")

    def capture(name):
        return pixels(stage.screenshot(path=shots / (name + ".png")))

    def idle():
        before = page.evaluate("[framesDrawn, pendingFrames.size]")
        page.wait_for_timeout(120)
        assert before[1] == 0 and before == page.evaluate("[framesDrawn, pendingFrames.size]"), before
        assert page.evaluate("document.getAnimations().length") == 0

    url = (folder / "index.html").as_uri()
    for width, height in SIZES:
        page.set_viewport_size({"width": width, "height": height})
        page.goto(url)
        page.evaluate("document.fonts.ready")
        assert page.evaluate("scrollY === 0 && document.documentElement.scrollWidth <= innerWidth")
        footer = page.locator("footer").bounding_box()
        assert footer["y"] + footer["height"] <= height
        if width == 1280:
            print(folder.name, "figure", page.locator("figure").bounding_box(),
                  "play", page.get_by_role("button", name="播放").bounding_box())
        page.screenshot(path=shots / f"{width}.png")
        slider.fill(str(duration // 2))
        inspect(capture(f"{width}-open"))
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=shots / f"{width}-pause.png")

    page.set_viewport_size({"width": 1280, "height": 800})
    page.goto(url)
    base = capture("approved")
    assert int(slider.get_attribute("max")) == duration
    first = inspect(base)
    sweep = []
    for ms in [1, *range(150, duration, 150), duration - 1]:
        slider.fill(str(ms))
        sample = capture(f"at-{ms}")
        x, y, gap = inspect(sample)
        sweep.append((ms, x, y, gap))
        if ms in (1, duration - 1):
            error = edge_error(ink(base), ink(sample))
            assert error <= 1
            print("seam", ms, error)
    peak = max(sweep, key=lambda row: dist(row[1:3], first[:2]))
    assert dist(peak[1:3], first[:2]) > 75
    print("red wing", first, "peak", peak, "minimum clearance", min(row[3] for row in sweep))
    slider.press("Home")
    assert capture("start") == base

    page.get_by_role("button", name="播放").press("Space")
    page.wait_for_timeout(340)
    page.get_by_role("button", name="暂停").click()
    paused = capture("pause")
    assert paused != base and status.inner_text() == "已暂停"
    idle()
    page.get_by_role("button", name="继续").click()
    page.evaluate("document.body.hidden = true")
    page.wait_for_function("document.querySelector('[role=status]').textContent === '已暂停'")
    page.evaluate("document.body.hidden = false")
    idle()
    page.get_by_role("button", name="继续").click()
    replay = page.get_by_role("button", name="重播")
    for _ in range(4):
        replay.click()
        assert int(slider.input_value()) < duration / 3
    page.get_by_text("已归位", exact=True).wait_for()
    idle()
    assert capture("finish") == base
    native = page.add_style_tag(content="figure { width: 320px } body { background: white }")
    proof = pixels(page.locator("figure").screenshot(path=shots / "native-finish.png"))
    native.evaluate("node => node.remove()")
    replay.click()
    page.emulate_media(reduced_motion="reduce")
    page.get_by_text("已减动", exact=False).wait_for()
    assert slider.is_hidden() and capture("reduced") == base
    idle()
    page.emulate_media(reduced_motion="no-preference")
    replay.click()
    page.evaluate("localStorage.removeItem('unloaded')")
    page.get_by_role("link", name="静态原稿 SVG").click()
    page.wait_for_url((folder / "mark.svg").as_uri())
    static = pixels(page.locator("svg").screenshot(path=shots / "standalone.png"))
    assert static.size == (320, 320) and static == proof
    print("native bounds", ink(static).getbbox())
    page.go_back()
    assert page.evaluate("localStorage.getItem('unloaded')") == "[0,1]"
    assert capture("returned") == base
    assert not errors, errors
    page.close()

    page = browser.new_page(reduced_motion="reduce", offline=True, viewport={"width": 1280, "height": 800})
    page.goto(url)
    assert page.get_by_role("button").count() == 0
    assert pixels(page.locator(".stage").screenshot()) == base
    page.close()

    for scripted in (False, True):
        page = browser.new_page(java_script_enabled=scripted, offline=True,
                                viewport={"width": 1280, "height": 800})
        if scripted:
            page.route("**/motion.js", lambda route: route.abort())
        page.goto(url)
        assert page.get_by_role("button").count() == 0
        assert pixels(page.locator(".stage").screenshot()) == base
        if scripted:
            page.unroute("**/motion.js")
            page.reload()
            page.get_by_role("button", name="播放").click()
            page.get_by_role("button", name="暂停").click()
        page.close()
    return sum(peak[1:3]) - sum(first[:2])


def main(output):
    output.mkdir()
    cli = [sys.executable, "-I", CLI, "effects"]
    subprocess.run([*cli, "show", "网页动标"], cwd=output, check=True)
    subprocess.run([*cli, "scaffold", "pixel2motion", "--out", "start"], cwd=output, check=True)
    start, final = output / "start", output / "final"
    shutil.copytree(start, final)
    manifest = final / "manifest.json"
    data = json.loads(manifest.read_text("utf-8"))
    script = final / data["entry"]
    code = script.read_text("utf-8")
    for key, value in dict(durationMs=3000, turnDeg=-60, liftPercent=5, delayMs=210).items():
        code = code.replace(f"{key}: {data['parameters'][key]}", f"{key}: {value}")
        data["parameters"][key] = value
    script.write_text(code, encoding="utf-8")
    manifest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert (start / "mark.svg").read_bytes() == (final / "mark.svg").read_bytes()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True,
                                     args=["--enable-gpu", "--use-angle=d3d11"])
        print("Edge", browser.version)
        sail_trial(browser, output)
        before = exercise(browser, start, output / "start-shots", 2400)
        after = exercise(browser, final, output / "final-shots", 3000)
        assert before > 0 > after
        browser.close()


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
