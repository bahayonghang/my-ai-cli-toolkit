"""Opt-in offline replay for #240. Provide a new output path. No installs."""

from base64 import b64decode
from io import BytesIO
import json
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright


CLI = Path(__file__).resolve().parents[3] / "scripts/design_catalog.py"
ORIGIN = "http://127.0.0.1:8024/"
SIZE = {"width": 1280, "height": 800}
TYPES = {".js": "text/javascript", ".css": "text/css", ".svg": "image/svg+xml",
         ".html": "text/html", ".json": "application/json"}

# Observe browser APIs, not application internals. Simulated faults are separate.
AUDIT = """
window.stats = {contexts:0, draws:0, programs:0, textures:0, visibility:[]};
document.addEventListener('visibilitychange', () => stats.visibility.push(document.visibilityState));
const api = WebGL2RenderingContext.prototype;
for (const [key, field, change] of [
    ['drawArrays','draws',1], ['createProgram','programs',1], ['deleteProgram','programs',-1],
    ['createTexture','textures',1], ['deleteTexture','textures',-1]
]) {
    const original = api[key];
    api[key] = function(...args) {
        stats[field] += change;
        const result = original.apply(this, args);
        if (key === 'drawArrays' && stats.draws === 1) window.firstLayer = this.canvas.toDataURL();
        return result;
    };
}
const create = HTMLCanvasElement.prototype.getContext;
HTMLCanvasElement.prototype.getContext = function(type, ...args) {
    if (type === 'webgl2') {
        stats.contexts++;
        if (location.search === '?blocked') return null;
    }
    const gl = create.call(this, type, ...args);
    if (type === 'webgl2' && gl) {
        window.device = gl;
        const debug = gl.getExtension('WEBGL_debug_renderer_info');
        stats.renderer = debug && gl.getParameter(debug.UNMASKED_RENDERER_WEBGL);
        stats.backend = gl.getParameter(gl.VERSION);
    }
    return gl;
};
"""


def edition(original, dest):
    # Brief: make the twilight impression, preserve the composition and reading path.
    shutil.copytree(original, dest)
    svg = dest / "inlet.svg"
    picture = svg.read_text(encoding="utf-8")
    for old, new in (("#d85342", "#393966"), ("#f99c66", "#c27586"),
                     ("#ffdd99", "#ffc98d"), ("#ec9265", "#cb8592"),
                     ("#9f8474", "#746995"), ("#467276", "#41547c"),
                     ("#113d50", "#172949"), ("#fff1bd", "#ffedcf"),
                     ("#d8795e", "#9e6583"), ("#aa5c54", "#704b72")):
        assert old in picture
        picture = picture.replace(old, new)
    svg.write_text(picture, encoding="utf-8")
    for name in ("index.html", "README.md", "inlet.svg", "manifest.json"):
        file = dest / name
        file.write_text(file.read_text(encoding="utf-8").replace("归汐", "暮汐")
                        .replace("The turning tide", "Twilight tide")
                        .replace("PLATE &nbsp; 01", "PLATE &nbsp; 02"), encoding="utf-8")
    manifest = dest / "manifest.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    ripple = "ripples" in data["id"]
    data["parameters"].update(edition=2, radiusPx=172 if ripple else 48,
                              strength=9 if ripple else 1, lifetimeMs=1400 if ripple else 820)
    manifest.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def open_print(browser, folder, *, query="", **options):
    context = browser.new_context(offline=True, viewport=SIZE, service_workers="block", **options)
    context.add_init_script(AUDIT)
    requests, errors = [], []
    files = {ORIGIN + p.name: p for p in folder.iterdir() if p.suffix in TYPES}

    def respond(route):
        url = route.request.url.split("?")[0]
        if url not in files:
            errors.append(url)
            return route.abort()
        file = files[url]
        requests.append(file.name)
        route.fulfill(body=file.read_bytes(), content_type=TYPES[file.suffix] + "; charset=utf-8")

    context.route("**/*", respond)
    page = context.new_page()
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(5000)
    page.goto(ORIGIN + "index.html" + query)
    page.evaluate("document.fonts.ready")
    assert page.evaluate("scrollY === 0 && document.images[0].naturalWidth === 1600")
    return page, requests, errors


def shot(page, path=None):
    return Image.open(BytesIO(page.screenshot(path=path))).convert("RGB")


def box(page):
    b = page.locator(".paper").bounding_box()
    return tuple(round(b[k]) for k in ("x", "y", "width", "height"))


def area(image, rect):
    x, y, w, h = rect
    return image.crop((x, y, x+w, y+h))


def same(a, b):
    assert a.size == b.size and ImageChops.difference(a, b).getbbox() is None


def visible(page):
    page.locator("canvas:visible").wait_for()
    assert page.locator("canvas").count() == 1


def stopped(page, released=False):
    page.locator("canvas").wait_for(state="hidden")
    count = page.evaluate("stats.draws")
    page.wait_for_timeout(100)
    assert count == page.evaluate("stats.draws")
    if released:
        assert not page.locator("canvas").count()
        assert page.evaluate("stats.programs === 0 && stats.textures === 0")


def check_region(page, target, radius, original, path):
    visible(page)
    rect = box(page)
    after = area(shot(page, path), rect)
    diff = ImageChops.difference(original, after).convert("L").point(lambda p: 255 if p >= 5 else 0)
    changed = diff.histogram()[-1]
    assert changed > 100, (changed, page.evaluate("stats"))
    x1, y1, x2, y2 = diff.getbbox()
    x, y = target[0] - rect[0], target[1] - rect[1]
    assert x1 < x < x2 and y1 < y < y2, ((x, y), diff.getbbox())
    assert all(abs(edge - centre) <= radius + 2 for edge, centre in
               ((x1, x), (x2, x), (y1, y), (y2, y))), diff.getbbox()
    print(path.name, "local", (x, y), "delta", changed, "bounds", diff.getbbox())
    return changed


def follow(page, touch=False):
    link = page.locator(".paper")
    if touch:
        link.tap()
    else:
        link.click(position={"x": 4, "y": 35})
    page.wait_for_url("**#notes")
    page.locator("#notes").get_by_text("返回画面").click()
    page.wait_for_url("**#print")
    assert page.evaluate("scrollY") == 0


def listeners(cdp):
    handle = cdp.send("Runtime.evaluate", {"expression": "document.querySelector('.paper')"})["result"]
    items = cdp.send("DOMDebugger.getEventListeners", {"objectId": handle["objectId"]})["listeners"]
    return sum(it["type"] == "pointermove" for it in items)


def run(browser, folder, out):
    out.mkdir()
    params = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))["parameters"]
    page, requests, errors = open_print(browser, folder)
    cdp = page.context.new_cdp_session(page)
    initial = box(page)
    x, y, w, h = initial
    print(folder.name, "link", initial, "toggle", page.locator("button").bounding_box(),
          "notes", page.locator("#action").bounding_box())
    static = area(shot(page, out / "1280.png"), initial)
    assert page.evaluate("stats.contexts") == 0 and "ink.js" not in requests
    assert page.locator("img").get_attribute("alt")
    assert listeners(cdp) == 1
    target = x + int(w * .63), y + int(h * .66)
    page.mouse.move(*target)
    check_region(page, target, params["radiusPx"], static, out / "first.png")
    layer = out / "first-layer.png"
    layer.write_bytes(b64decode(page.evaluate("firstLayer.split(',')[1]")))
    alpha = Image.open(layer).getchannel("A")
    l, t, r, b = alpha.getbbox()
    assert l < target[0] - x < r and t < target[1] - y < b
    assert max(r - l, b - t) <= params["radiusPx"] * 2 + 2
    print("first layer", alpha.size, alpha.getbbox())
    stats = page.evaluate("stats")
    print(stats)
    assert "WebGL 2.0" in stats["backend"] and stats["draws"] > 0
    renderer = stats["renderer"].lower()
    assert any(gpu in renderer for gpu in ("nvidia", "intel", "radeon", "apple"))
    assert not any(soft in renderer for soft in ("swiftshader", "llvmpipe", "warp", "software"))
    assert page.evaluate("xy => document.elementFromPoint(...xy).closest('a')?.hash", list(target)) == "#notes"
    stopped(page)
    same(static, area(shot(page), initial))
    page.mouse.move(x + 42, y + 52)
    page.mouse.move(x - 4, y + 52)
    page.mouse.move(*target)
    check_region(page, target, params["radiusPx"], static, out / "reentry.png")
    assert page.evaluate("stats.contexts") == 1
    page.mouse.move(x + 120, y + 50, steps=9)
    visible(page)
    sweep = area(shot(page, out / "sweep.png"), initial)
    change = ImageChops.difference(static, sweep)
    # A sweep leaves a trail along the path. A ripple moves to the last point.
    middle = change.crop((365, 160, 476, 210)).getbbox()
    assert bool(middle) == ("trail" in folder.name), middle
    page.mouse.move(x - 4, y + 10)
    stopped(page)
    page.mouse.move(*target)
    visible(page)
    page.mouse.wheel(0, 112)
    page.wait_for_function("scrollY > 0")
    stopped(page)
    scrolled = area(shot(page), box(page))
    page.mouse.move(target[0] - 12, target[1] - 112)
    check_region(page, (target[0] - 12, target[1] - 112), params["radiusPx"], scrolled, out / "scroll.png")
    follow(page)
    stopped(page)
    page.locator(".paper").focus()
    page.keyboard.press("Enter")
    page.wait_for_url("**#notes")
    page.keyboard.press("Tab")
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    page.wait_for_url("**#print")
    caption = page.locator(".caption p").bounding_box()
    page.mouse.move(caption["x"]+1, caption["y"]+10)
    page.mouse.down()
    page.mouse.move(caption["x"]+120, caption["y"]+10, steps=4)
    page.mouse.up()
    assert "版画" in page.evaluate("getSelection().toString()")
    page.locator("button").click()
    page.mouse.move(*target)
    stopped(page, True)
    page.locator("button").click()
    page.mouse.move(target[0]+4, target[1]+4)
    visible(page)
    cdp.send("Emulation.setFocusEmulationEnabled", {"enabled": False})
    other = page.context.new_page()
    other.bring_to_front()
    assert not page.evaluate("document.hasFocus()")
    print("background tab", page.evaluate("stats"))
    stopped(page, True)
    page.bring_to_front()
    other.close()
    assert page.evaluate("document.hasFocus()")
    page.mouse.move(target[0] - 3, target[1])
    visible(page)
    # Headless tabs can keep visibilityState=visible even after a real blur.
    page.evaluate("""() => {
        Object.defineProperty(document, "hidden", {value: true, configurable: true});
        document.dispatchEvent(new Event("visibilitychange"));
    }""")
    stopped(page, True)
    page.evaluate("""() => {
        delete document.hidden;
        document.dispatchEvent(new Event("visibilitychange"));
    }""")
    page.mouse.move(*target)
    visible(page)
    assert listeners(cdp) == 1
    page.evaluate("device.getExtension('WEBGL_lose_context').loseContext()")
    page.get_by_text("重试效果").wait_for()
    stopped(page, True)
    same(static, area(shot(page, out / "lost.png"), initial))
    page.locator("button").click()
    page.mouse.move(*target)
    visible(page)
    page.emulate_media(reduced_motion="reduce")
    stopped(page, True)
    page.emulate_media(reduced_motion="no-preference")
    page.mouse.move(target[0] - 5, target[1])
    visible(page)
    page.evaluate("window.mount = document.querySelector('tidal-print'); mount.remove()")
    stopped(page, True)
    page.evaluate("document.querySelector('main').prepend(mount)")
    assert listeners(cdp) == 1
    page.mouse.move(*target)
    visible(page)
    page.evaluate("""() => {
        for (const type of ['pagehide','visibilitychange']) {
            const target = type === 'pagehide' ? window : document;
            target.addEventListener(type, () => sessionStorage.setItem(type,
              JSON.stringify([document.visibilityState, stats.programs, stats.textures, stats.draws])));
        }
    }""")
    page.get_by_text("打开完整原图").click()
    page.wait_for_url(ORIGIN + "inlet.svg")
    assert page.locator("svg").get_attribute("viewBox") == "0 0 1600 800"
    shot(page, out / "original.png")
    hidden = page.evaluate("JSON.parse(sessionStorage.visibilitychange)")
    print("navigation", hidden)
    assert hidden[:3] == ["hidden", 0, 0]
    assert page.evaluate("JSON.parse(sessionStorage.pagehide).slice(1)") == hidden[1:]
    page.go_back()
    page.evaluate("""async () => {
        await document.fonts.ready;
        scrollTo(0, 0);
        await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
    }""")
    assert box(page) == initial and page.evaluate("document.hasFocus()")
    assert listeners(cdp) == 1
    page.mouse.move(*target)
    visible(page)
    page.mouse.move(0, 0)
    for width in (1440, 801, 800, 561, 560, 390, 320):
        page.set_viewport_size({"width": width, "height": 900 if width > 800 else 844})
        page.evaluate("document.fonts.ready")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth && scrollY === 0"), width
        rect = box(page)
        assert page.locator("h1").bounding_box()["height"] < 90
        still = area(shot(page, out / f"{width}.png"), rect)
        if width in (1440, 390):
            if width == 390:
                mobile_rect = rect
            target = rect[0]+rect[2]//2, rect[1]+rect[3]//2
            page.mouse.move(*target)
            check_region(page, target, params["radiusPx"], still, out / f"{width}-active.png")
            page.mouse.move(0, 0)
            follow(page)
    assert all(requests.count(asset) <= 2 for asset in ("ink.js", "paint.js"))
    assert not errors, errors
    page.context.close()
    return static, mobile_rect


def fallbacks(browser, folder, out, static, mobile_rect):
    for mode, options in (
        ("blocked", {"query": "?blocked"}), ("reduce", {"reduced_motion": "reduce"}),
        ("noscript", {"java_script_enabled": False}),
        ("touch", {"has_touch": True, "is_mobile": True}),
    ):
        page, requests, errors = open_print(browser, folder, **options)
        page.mouse.move(616, 416)
        page.wait_for_timeout(150)
        assert not {"ink.js", "paint.js", "manifest.json"}.intersection(requests), requests
        assert page.locator("canvas").count() == 0
        same(static, area(shot(page, out / f"{mode}.png"), box(page)))
        page.set_viewport_size({"width": 390, "height": 844})
        assert box(page) == mobile_rect, (mode, box(page))
        mobile = shot(page, out / f"{mode}-390.png")
        same(area(Image.open(out / "390.png").convert("RGB"), mobile_rect), area(mobile, mobile_rect))
        if mode == "touch":
            assert page.evaluate("matchMedia('(pointer:coarse)').matches")
            cdp = page.context.new_cdp_session(page)
            for kind, points in [("touchStart", [{"x": 200, "y": 480}]),
                                 ("touchMove", [{"x": 200, "y": 360}]),
                                 ("touchMove", [{"x": 200, "y": 240}]), ("touchEnd", [])]:
                cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": points})
                page.wait_for_timeout(65)
            page.wait_for_function("scrollY > 0")
            print("touch scroll", page.evaluate("scrollY"))
            page.evaluate("scrollTo(0, 0)")
            assert page.evaluate("stats.contexts === 0")
        if mode == "blocked":
            assert page.evaluate("stats.contexts === 1")
            page.get_by_text("重试效果").wait_for()
        follow(page, touch=mode == "touch")
        assert not errors, errors
        page.context.close()


def main(dest):
    dest.mkdir()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True,
                                     args=["--enable-gpu", "--use-angle=d3d11"])
        print("Edge", browser.version)
        for effect in ("add-shader-cursor-trail", "shaders-cursor-ripples"):
            starter = dest / effect
            final = dest / (effect + "-final")
            cli = [sys.executable, "-I", CLI, "effects"]
            subprocess.run([*cli, "show", effect], cwd=dest, check=True)
            subprocess.run([*cli, "scaffold", effect, "--out", effect], cwd=dest, check=True)
            edition(starter, final)
            originals = []
            for folder in (starter, final):
                out = dest / (folder.name + "-shots")
                static, mobile_rect = run(browser, folder, out)
                fallbacks(browser, folder, out, static, mobile_rect)
                originals.append(static)
            assert ImageChops.difference(*originals).getbbox()
        browser.close()


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
