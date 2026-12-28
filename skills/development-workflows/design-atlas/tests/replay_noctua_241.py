"""Opt-in offline browser replay. Pass one new, external directory for outputs."""
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/design_catalog.py"
KINDS = ("holo", "ambient-section-particles")
SIZES = [(1280, 800), (1440, 900), (390, 844), (320, 740), (768, 1024), (769, 1024)]


def prepare(out, kind):
    for args in (["show", kind, "--format", "json"], ["scaffold", kind, "--out", "start"]):
        subprocess.run([sys.executable, "-I", CLI, "effects", *args], cwd=out, check=True)
    final = out / "final"
    shutil.copytree(out / "start", final)

    def replace(file, changes):
        path = final / file
        text = path.read_text("utf-8")
        for original, new in changes.items():
            assert original in text, original
            text = text.replace(original, new)
        path.write_bytes(text.encode("utf-8"))

    if kind == "holo":
        replace("index.html", {"夜行图鉴": "霜翅夜行", "月色下": "霜月下", "东门": "北门"})
        replace("plate.svg", {"#abddbf": "#ffce89", "#58b6a9": "#c86940", "#265c68": "#94353b",
                              "薄荷色": "琥珀色"})
        replace("index.html", {"薄荷绿": "琥珀色"})
        changes = {"tiltDegrees": (6, 5), "foilStrength": (0.68, 0.52)}
    else:
        replace("index.html", {"夏夜采光": "仲夏萤窗", "7 月 16 日": "7 月 23 日", "西门": "南门"})
        replace("plate.svg", {"#184948": "#243765", "#092427": "#101535", "#58b6a9": "#4d93de",
                              "薄荷色": "青蓝色"})
        replace("index.html", {"薄荷绿": "青蓝色"})
        changes = {"seed": (241, 719), "areaPerLight": (5200, 3600)}
    for key, (old, new) in changes.items():
        replace("layer.js", {f"const {key} = {old};": f"const {key} = {new};"})
        replace("manifest.json", {f'"{key}": {old}': f'"{key}": {new}'})
    for edition in ("start", "final"):
        subprocess.run(["node", ROOT / "scripts/slop_check.mjs", out / edition, "--scope", "page"],
                       check=True)


def open_work(page, folder):
    page.goto((folder / "index.html").as_uri())
    page.evaluate("document.fonts.ready")
    page.evaluate("document.querySelector('img').decode()")
    page.evaluate("window.art = document.querySelector('noctua-print')")
    page.wait_for_function("art.mode === 'live'")


def shot(page, path):
    return Image.open(BytesIO(page.screenshot(path=path, full_page=True, caret="hide"))).convert("RGB")


def stats(page):
    return page.evaluate("art.stats")


def changed(on, off):
    # Compositing can round antialiased corners by a single channel value.
    return ImageChops.difference(on, off).point(lambda channel: channel if channel > 1 else 0)


def stopped(page):
    n = stats(page)["draws"]
    page.wait_for_timeout(230)
    assert stats(page)["draws"] == n, stats(page)


def measure(page, width):
    row = page.evaluate("""() => {
      const box = name => {
        const {x, y, width, height} = document.querySelector(name).getBoundingClientRect();
        return [x, y, width, height].map(Math.round);
      };
      return {scrollY, width: document.documentElement.scrollWidth, art: box('.plate'),
        title: box('h1'), submit: box('button[type=submit]'), issue: box('#error')};
    }""")
    assert row["scrollY"] == 0 and row["width"] <= width, row
    if width == 1280:
        assert sum(row["submit"][1::2]) <= 800, row
    return row


def submit(page, touch=False):
    field = page.locator("input")
    action = page.locator("button[type=submit]")
    back = page.locator(".result button")
    field.fill("1")
    if touch:
        action.tap()
    else:
        field.press("Tab")
        assert action.evaluate("el => el.matches(':focus-visible')")
        page.keyboard.press("Enter")
    assert "共 2 人" in page.locator("[role=status]").inner_text()
    if touch:
        back.tap()
    else:
        page.keyboard.press("Space")
    assert field.input_value() == "1" and field.evaluate("el => el.matches(':focus')")


def point(page):
    box = page.locator(".plate").bounding_box()
    x, y = box["x"], box["y"]
    for u, v in ((.97, .02), (.03, .97), (.99, .05)):
        page.mouse.move(x + u * box["width"], y + v * box["height"])


def inspect(page, folder):
    sizes = {}
    for width, height in SIZES:
        page.set_viewport_size({"width": width, "height": height})
        open_work(page, folder)
        sizes[width] = measure(page, width)
        shot(page, folder.parent / f"{folder.name}-{width}.png")
        if width in (320, 768, 769):
            page.locator("h1").evaluate("h => h.textContent += ' · 夜间展厅鳞翅图案收藏与观察特别展'")
            measure(page, width)
            submit(page, touch=True)
        elif width == 390:
            field = page.locator("input")
            page.locator("img").tap()
            assert stats(page)["inputs"] == 0
            page.locator(".switch").tap()
            stopped(page)
            assert page.locator(".switch").get_attribute("aria-pressed") == "false"
            field.fill("2")
            page.locator("button[type=submit]").tap()
            assert field.get_attribute("aria-invalid") == "true"
            submit(page, touch=True)
    print(folder.name, json.dumps(sizes))
    page.goto((folder / "plate.svg").as_uri())
    assert "月蛾想象图" in page.locator("title").text_content()


def reachable(page):
    assert page.locator("button[type=submit]").evaluate("""button => {
      const {x, y, width, height} = button.getBoundingClientRect();
      return [5,width/2,width-5].every(dx => [5,height/2,height-5].every(dy =>
        document.elementFromPoint(x+dx, y+dy) === button));
    }""")


def compare(page, folder, holo):
    page.set_viewport_size({"width": 1280, "height": 800})
    open_work(page, folder)
    button = page.locator(".switch")
    field = page.locator("input")
    field.fill("2")
    field.press("Enter")
    assert field.get_attribute("aria-invalid") == "true" and field.evaluate("el => el.matches(':focus')")
    assert "请填 0" in page.locator("[role=alert]").inner_text()
    point(page)
    if holo:
        params = json.loads((folder / "manifest.json").read_text("utf-8"))["parameters"]
        page.wait_for_function("maximum => +document.querySelector('.foil').style.opacity === maximum",
                               arg=params["foilStrength"])
        stopped(page)
    else:
        page.wait_for_function("art.stats.draws >= 2")
    reachable(page)
    print("before comparison", stats(page))
    box = measure(page, 1280)
    peak = shot(page, folder.parent / f"{folder.name}-on.png")
    button.click()
    assert button.get_attribute("aria-pressed") == "false"
    page.mouse.move(1, 1)
    field.focus()
    stopped(page)
    assert measure(page, 1280) == box
    off = shot(page, folder.parent / f"{folder.name}-off.png")
    rect = page.locator("section").bounding_box()
    x, y = int(rect["x"]), int(rect["y"])
    diff = changed(peak, off)
    assert diff.getbbox() and diff.crop((x, y, 1280, 800)).getbbox() is None
    reachable(page)
    submit(page)
    button.press("Space")
    assert button.get_attribute("aria-pressed") == "true"
    if holo:
        point(page)
        page.mouse.move(1, 1)
        page.wait_for_function("document.querySelector('.foil').hidden && document.querySelector('img').style.transform === 'none'")
        stopped(page)
    submit(page)
    rights = page.locator("dl").inner_text()
    page.locator(".desk").click()
    assert not page.locator("figure").is_visible() and page.locator("dl").inner_text() == rights
    stopped(page)
    shot(page, folder.parent / f"{folder.name}-desk.png")
    submit(page)
    page.locator(".desk").click()
    page.wait_for_function("art.mode === 'live'")
    print("desk return", stats(page))



def media(page, folder, holo):
    session = page.context.new_cdp_session(page)
    prefs = {"prefers-reduced-motion": "reduce", "prefers-contrast": "more",
             "forced-colors": "active", "prefers-reduced-transparency": "reduce"}

    def emulate(active):
        features = [{"name": key, "value": value if key == active else
                     ("none" if key == "forced-colors" else "no-preference")}
                    for key, value in prefs.items()]
        session.send("Emulation.setEmulatedMedia", {"features": features})

    for name, value in prefs.items():
        emulate(name)
        page.wait_for_function(f"matchMedia('({name}: {value})').matches")
        if name == "prefers-reduced-transparency":
            point(page)
            if holo:
                page.wait_for_function("document.querySelector('img').style.transform.includes('rotate') && document.querySelector('.foil').hidden")
            else:
                page.wait_for_function("""() => {
                    const c = document.querySelector('canvas');
                    const data = c.getContext('2d').getImageData(0,0,c.width,c.height).data;
                    return data.some((a,i) => i%4===3 && a===255);
                }""")
        else:
            page.wait_for_function("art.mode === 'static'")
            point(page)
            stopped(page)
            assert page.locator(".switch").is_disabled()
        shot(page, folder.parent / f"{name}.png")
        submit(page)
        emulate(None)
        page.wait_for_function("art.mode === 'live'")


def release(page, holo):
    for _ in range(2):
        point(page)
        page.evaluate("document.body.style.paddingBottom='150vh'; scrollTo(0, document.body.scrollHeight)")
        page.wait_for_function("art.mode === 'static'")
        stopped(page)
        page.evaluate("scrollTo(0,0)")
        page.wait_for_function("art.mode === 'live'")
        point(page)
        page.evaluate("art.remove()")
        assert page.evaluate("art.mode") == "detached"
        stopped(page)
        if not holo:
            assert page.evaluate("art.querySelector('canvas').width") == 0
        page.evaluate("document.body.prepend(art)")
        page.wait_for_function("art.mode === 'live'")
    page.evaluate("document.body.style.paddingBottom=''")
    before = stats(page)
    if holo:
        page.mouse.move(1, 1)
        page.wait_for_timeout(80)
        before = stats(page)
        point(page)
        assert stats(page)["inputs"] - before["inputs"] == 4
    page.locator(".switch").click()
    assert stats(page)["toggles"] == before["toggles"] + 1
    stopped(page)
    print("two remounts", stats(page))


def history(browser, folder):
    # History cache requires an HTTP origin. Serve just this local copy while offline.
    context = browser.new_context(offline=True)
    origin = "https://proof.invalid/"

    def serve(route):
        name = route.request.url.removeprefix(origin)
        if name in ("index.html", "paper.css", "exhibit.js", "layer.js", "plate.svg"):
            route.fulfill(path=folder / name)
        else:
            route.fulfill(body="<title>Archive</title>", content_type="text/html")

    context.route("**/*", serve)
    page = context.new_page()
    page.goto(origin + "index.html")
    page.evaluate("""window.art = document.querySelector("noctua-print");
        window.historyLog = [];
        document.addEventListener("visibilitychange", () =>
          historyLog.push([document.visibilityState, art.mode, art.stats.draws]));
        addEventListener("pageshow", e => historyLog.push(["return", e.persisted]));
    """)
    page.wait_for_function("art.mode === 'live'")
    point(page)
    page.wait_for_function("art.stats.draws > 0")
    other = context.new_page()
    other.bring_to_front()
    other.wait_for_timeout(200)
    stopped(page)
    page.bring_to_front()
    point(page)
    page.goto(origin + "away")
    page.wait_for_timeout(500)
    page.go_back(wait_until="commit")
    log = page.evaluate("historyLog")
    print("visibility", log)
    assert log[0][:2] == ["hidden", "static"] and log[1][:2] == ["visible", "static"]
    assert log[0][2] == log[1][2] and log[2] == ["return", True]
    page.wait_for_function("art.mode === 'live'")
    point(page)
    page.wait_for_function("art.stats.draws > historyLog[0][2]")
    submit(page)
    context.close()


def peak_sparks(browser, folder):
    # Pin only the seed comparison to simulated time. Live lifecycle tests use real rAF.
    page = browser.new_page(offline=True)
    page.clock.install(time=datetime(2028, 1, 1, tzinfo=timezone.utc))
    page.clock.pause_at(datetime(2028, 1, 1, 0, 0, 1, tzinfo=timezone.utc))
    page.goto((folder / "index.html").as_uri())
    page.evaluate("window.art = document.querySelector('noctua-print')")
    page.wait_for_function("art.mode === 'live'", polling=25)
    previous = None
    for attempt in range(2):
        page.clock.run_for(16)
        assert stats(page)["step"] == 0
        captured = page.locator("canvas").evaluate("node => node.toDataURL()")
        if previous:
            assert captured == previous
            break
        previous = captured
        page.locator("input").fill("2")
        page.keyboard.press("Enter")
        reachable(page)
        peak = shot(page, folder.parent / f"{folder.name}-peak.png")
        page.clock.fast_forward(10000)
        assert stats(page)["step"] == 1
        page.locator(".switch").click()
        page.mouse.move(1, 1)
        page.locator("input").focus()
        off = shot(page, folder.parent / f"{folder.name}-peak-off.png")
        bounds = changed(peak, off).getbbox()
        assert bounds and bounds[2] < 700, bounds
        page.locator(".switch").click()
    print("seed replay", stats(page))
    page.close()


def fallback(browser, folder, holo):
    page = browser.new_page(offline=True, java_script_enabled=False)
    page.goto((folder / "index.html").as_uri())
    assert page.locator("dl").is_visible() and not page.locator("form").is_visible()
    assert page.locator("img").evaluate("img => img.naturalWidth > 0")
    page.close()
    page = browser.new_page(offline=True)
    fault = ("window.IntersectionObserver = undefined" if holo else
             "window.restore = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = () => null")
    page.add_init_script(f"if (!sessionStorage.retry) {{sessionStorage.retry='1'; {fault};}}")
    page.goto((folder / "index.html").as_uri())
    page.evaluate("window.art = document.querySelector('noctua-print')")
    page.wait_for_function("art.mode === 'static'" if holo else "art.mode === 'fault'")
    stopped(page)
    submit(page)
    if holo:
        open_work(page, folder)
    else:
        page.evaluate("() => { HTMLCanvasElement.prototype.getContext = window.restore }")
        page.locator(".switch").click()
    point(page)
    page.wait_for_function("art.stats.draws > 0")
    page.close()


def main(out):
    out.mkdir()
    with sync_playwright() as api:
        browser = api.chromium.launch(channel="msedge", headless=True,
                                      args=["--enable-gpu", "--use-angle=d3d11"],
                                      ignore_default_args=["--disable-back-forward-cache"])
        print("Edge", browser.version)
        for kind in KINDS:
            holo = kind == "holo"
            root = out / kind
            root.mkdir()
            prepare(root, kind)
            for edition in ("start", "final"):
                folder = root / edition
                page = browser.new_page(offline=True, has_touch=True)
                page.set_default_timeout(6500)
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                inspect(page, folder)
                compare(page, folder, holo)
                if edition == "final":
                    media(page, folder, holo)
                    release(page, holo)
                    history(browser, folder)
                    fallback(browser, folder, holo)
                assert not errors, errors
                page.close()
                if not holo:
                    peak_sparks(browser, folder)
            print(kind, "ok")
        browser.close()


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
