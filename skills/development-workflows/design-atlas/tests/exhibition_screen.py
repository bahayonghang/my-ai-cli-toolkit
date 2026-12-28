"""Optional offline Edge replay for #243. Run via replay_integration.py --three."""
from contextlib import contextmanager
import json
from urllib.parse import urlsplit

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

from replay_beacon import ORIGIN
from replay_scroll import state

VIEW = {"width": 1280, "height": 800}
FRAMES = ("live", "static", "reduced")
BROKEN = {"works/sky/index.html", "works/watch/index.html"}
ITEM = "夜航灯　黄铜、玻璃、青釉陶　西廊 · 2 号展柜"


def device(frame):
    result = frame.locator("canvas").evaluate("""c => {
      const g = c.getContext("webgl2");
      const ext = g.getExtension("WEBGL_debug_renderer_info");
      return [g.getParameter(g.VERSION), g.getParameter(ext.UNMASKED_RENDERER_WEBGL), c.width, c.height];
    }""")
    assert "WebGL 2" in result[0] and min(result[2:]) > 0
    assert result[1] and not any(tag in result[1].lower() for tag in
                                 ("swiftshader", "llvmpipe", "basic render", "software", "warp"))
    return result


def compare(path, reference, identical):
    with Image.open(path) as a, Image.open(reference) as b:
        assert a.size == b.size
        delta = ImageChops.difference(a.convert("RGB"), b.convert("RGB"))
        peak = max(high for _, high in delta.getextrema())
        # Hardware rasterization of the SVG has varied by one red level in one pixel.
        assert (peak <= 1 if identical else peak > 8), (path, reference, peak)
        return peak


def measure(page, shots, mode):
    records = {}
    for width, height in [(1280, 800), (1440, 900), (901, 960), (900, 960), (390, 844), (320, 720)]:
        page.set_viewport_size({"width": width, "height": height})
        info = page.evaluate("""async () => {
          await document.fonts.ready;
          await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
          const box = id => {
            const {x,y,width,height} = document.querySelector(id).getBoundingClientRect();
            return [x,y,width,height].map(Math.round);
          };
          return { scrollY, width: document.body.scrollWidth, root: document.documentElement.scrollWidth,
            plate: box('#plate'), title: box('h1'), save: box('#save'), open: box('#read'),
            list: box('#visit'), item: document.querySelector("article").innerText };
        }""")
        records[width] = info
        assert info["scrollY"] == 0 and max(info["width"], info["root"]) <= width, info
        for key in ("save", "open", "list"):
            x, y, w, h = info[key]
            assert 0 <= x <= width - w and min(w, h) >= 44
            if width in (1280, 1440, 390):
                assert y + h <= height, (width, info)
        path = shots / f"{width}.png"
        page.screenshot(path=path)
        if mode in ("undo", "live", "failure", "static", "reduced"):
            info["peak"] = compare(path, shots.parent / "audit" / path.name, mode != "live")
            audit = json.loads((shots.parent / "audit/measurements.json").read_bytes())
            assert audit["viewports"][str(width)] == {k: v for k, v in info.items() if k != "peak"}
    page.set_viewport_size(VIEW)
    return records


def focus(page, selector):
    page.wait_for_selector(selector + ":focus")
    assert page.locator(selector).evaluate("e => getComputedStyle(e).outlineStyle !== 'none'")


def press(page, key):
    page.keyboard.press(key)


def read_dialog(page, mode, shots, evidence, touch):
    if touch:
        page.set_viewport_size({"width": 390, "height": 844})
        page.locator("#read").tap()
    else:
        for target in ("#visit", "#save", "#read"):
            press(page, "Tab")
            focus(page, target)
        page.screenshot(path=shots / "focus.png")
        press(page, "Enter")
        focus(page, "dialog button")
    page.locator("dialog[open]").wait_for()
    if mode in FRAMES:
        handle = page.wait_for_selector("dialog iframe")
        assert page.locator("dialog iframe").count() == 1
        reader = handle.content_frame()
        reader.locator("nav [aria-current]").wait_for()
        assert reader.evaluate("document.documentElement.scrollWidth <= innerWidth")
        if mode == "live":
            reader.locator("canvas").wait_for()
            evidence["scene_touch" if touch else "scene"] = device(reader)
        else:
            reader.locator("img").wait_for()
            assert not reader.locator("canvas").is_visible()
        initial = state(reader)
        if touch:
            reader.locator('nav a[href="#tide"]').tap()
        else:
            page.screenshot(path=shots / "reader.png")
            for _ in range(8):
                press(page, "Tab")
                if reader.locator('a[href="#tide"]:focus').count():
                    break
            assert reader.locator('a[href="#tide"]:focus').count() == 1
            press(page, "Enter")
        reader.wait_for_selector('a[aria-current][href="#tide"]')
        tide = state(reader)
        assert initial["chapter"] == "dusk" and tide["chapter"] == "tide"
        if mode == "live":
            assert tide["glaze"] == 70 and tide["frames"] > initial["frames"] > 0
            assert tide["calls"] > 0 and tide["textures"] == 2
        evidence["touch" if touch else "keyboard"] = [initial, tide]
        if touch:
            reader.locator('nav a[href="#dusk"]').tap()
            assert state(reader)["chapter"] == "dusk"
        else:
            page.screenshot(path=shots / "tide.png")
            if mode == "live":
                reader.locator("canvas").screenshot(path=shots / "glaze.png")
                compare(shots / "glaze.png", shots.parent / "internal/glaze.png", False)
    else:
        page.locator("#notes").wait_for()
        assert page.locator("#notes p").count() == 4
    if touch:
        page.screenshot(path=shots / "touch.png")
        page.locator("dialog button").tap()
    else:
        press(page, "Escape")
    page.locator("dialog").wait_for(state="hidden")
    page.locator("dialog iframe").wait_for(state="detached")
    page.wait_for_selector("#read:focus")
    if mode in FRAMES:
        assert reader.is_detached()


def visit(page, mode, touch, shots):
    if mode == "audit":
        page.locator("#visit").click()
        assert page.locator("#list p").inner_text() == "还没有展品。"
        page.locator("#back").click()
        return
    if mode == "undo" and not touch:
        page.locator("#visit").click()
        assert page.locator("#list p").inner_text() == ITEM
        page.locator("#remove").click()
        page.locator("#back").click()
        page.locator("#read").focus()
    if touch:
        page.locator("#save").tap()
    else:
        press(page, "Shift+Tab")
        focus(page, "#save")
        press(page, "Enter")
    page.wait_for_selector("#list h1:focus")
    assert page.locator("#list p").inner_text() == ITEM
    assert page.evaluate("sessionStorage.getItem('visit:BW-02')") == ITEM
    page.screenshot(path=shots / ("saved-touch.png" if touch else "saved.png"))
    if touch:
        page.locator("#back").tap()
    else:
        press(page, "Tab")
        focus(page, "#back")
        press(page, "Enter")
    page.wait_for_selector("#save:focus")
    if not (touch and mode == "reduced"):
        page.locator("#visit").tap()
        page.locator("#remove").tap()
        assert page.locator("#list p").inner_text() == "还没有展品。"
        page.locator("#back").tap()
        assert not page.evaluate("sessionStorage.length")


def run(page, project, shots, mode):
    shots.mkdir(parents=True)
    paths = {p.relative_to(project).as_posix(): p for p in project.rglob("*") if p.is_file()}
    errors, loaded, missing = [], {}, set()

    def serve(route):
        url = urlsplit(route.request.url)
        name = url.path.lstrip("/")
        if not route.request.url.startswith(ORIGIN) or name not in paths:
            errors.append(route.request.url)
            route.abort()
        elif fail and name in BROKEN:
            missing.add(name)
            route.abort()
        else:
            loaded[name] = paths[name].stat().st_size
            route.fulfill(path=paths[name])

    # Unload the previous document before resetting its media preferences. Otherwise
    # the old page may request its sky during the undo run. Keep the same tab and data.
    page.goto("about:blank")
    page.unroute_all(behavior="wait")
    fail = mode == "failure"
    page.route("**/*", serve)
    page.set_viewport_size(VIEW)
    page.emulate_media(reduced_motion="reduce" if mode == "reduced" else "no-preference")
    evidence = {}
    if mode == "internal":
        page.set_viewport_size({"width": 1160, "height": 640})
        page.goto(ORIGIN + "works/watch/index.html#tide")
        page.wait_for_selector('a[aria-current][href="#tide"]')
        page.locator("canvas").wait_for()
        evidence["tide"] = state(page)
        assert evidence["tide"]["glaze"] == 96, evidence["tide"]
        page.locator("canvas").screenshot(path=shots / "glaze.png")
    else:
        page.goto(ORIGIN + "index.html" + ("?static" if mode == "static" else ""))
        if mode == "live":
            sky = page.wait_for_selector("iframe.painted").content_frame()
            evidence["sky"] = device(sky)
            assert sky.locator("#percent").text_content() == "72%"
            assert sky.locator("#seconds").text_content() == "2.00 s"
        assert not any(path.startswith("works/watch/") for path in loaded), loaded
        evidence["viewports"] = measure(page, shots, mode)
        marks = page.locator("#visit use, #save use").evaluate_all("xs => xs.map(x => x.getBBox().width)")
        if mode == "plain":
            assert not marks
        else:
            assert len(marks) == 2 and min(marks) > 0
        for touch in (False, True):
            read_dialog(page, mode, shots, evidence, touch)
            visit(page, mode, touch, shots)
        if mode == "failure":
            assert missing == BROKEN and not page.locator("iframe").count()
            fail = False
            page.reload()
            page.wait_for_selector("iframe.painted")
            page.locator("#read").tap()
            page.frame_locator("dialog iframe").locator("canvas").wait_for()
            page.screenshot(path=shots / "recovered.png")
            page.locator("dialog button").tap()
            page.locator("dialog iframe").wait_for(state="detached")
        if mode in ("static", "reduced"):
            assert not any("three/" in path or "works/sky" in path for path in loaded)
        if mode in ("audit", "shell", "undo", "plain"):
            assert not any(path.startswith("works/") for path in loaded), loaded
        if mode == "live":
            total = sum(size for name, size in loaded.items() if name.startswith("works/watch/"))
            assert 0 < total <= 2100000
            evidence["scene_bytes"] = total
    assert not errors, errors
    evidence["loaded"] = loaded
    evidence["missing"] = sorted(missing)
    (shots / "measurements.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8")


@contextmanager
def screens(out):
    with sync_playwright() as driver:
        browser = driver.chromium.launch(channel="msedge", headless=True,
                                         args=["--enable-gpu", "--use-angle=d3d11"])
        print(browser.version, flush=True)
        page = browser.new_page(viewport=VIEW, service_workers="block", has_touch=True)
        page.set_default_timeout(5000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def render(project, mode):
            print(mode, flush=True)
            run(page, project, out / "screens" / mode, mode)
            assert not errors, errors

        try:
            yield render
        finally:
            browser.close()
