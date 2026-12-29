"""Opt-in Edge hardware replay. Provide a local three directory and a fresh output path."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

from replay_beacon import ORIGIN, compare, prepare

KIND = "build-threejs-scroll-worlds"
URL = ORIGIN + "index.html"
VIEW = {"width": 1280, "height": 800}


def state(page):
    return page.evaluate("""async () => {
      await new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)));
      return { y: scrollY, ...(await import("./watch.js")).snapshot() };
    }""")


def measure(page, shots):
    for w, h in [(1280, 800), (1440, 900), (801, 920), (800, 920), (390, 844), (320, 720)]:
        page.set_viewport_size({"width": w, "height": h})
        state(page)
        metrics = page.evaluate("""() => {
          const box = selector => {
            const { x, y, width, height } = document.querySelector(selector).getBoundingClientRect();
            return [x, y, width, height].map(Math.round);
          };
          return { y: scrollY, width: document.documentElement.scrollWidth, canvas: box('canvas'),
            title: box('h1'), detail: box('summary'), next: box('.links a') };
        }""")
        print(w, metrics)
        assert metrics["width"] <= w and not metrics["y"]
        assert metrics["next"][1] + metrics["next"][3] <= h
        page.screenshot(path=shots / f"{w}.png")
    page.set_viewport_size(VIEW)


def compare_view(page, shots, name, expected):
    view = state(page)
    for key in ("y", "azimuth", "elevation", "distance", "targetY", "glaze", "glow", "chapter", "mode"):
        assert view[key] == expected[key], (key, name, view)
    assert page.locator("nav a[aria-current]").get_attribute("href") == "#tide"
    page.locator("canvas").screenshot(path=shots / f"{name}.png")
    assert not compare(shots, name, "reference").getbbox()


def round_trip(page, shots):
    page.mouse.move(310, 350)
    page.mouse.wheel(0, 320)
    page.wait_for_function("scrollY === 320")
    midway = state(page)
    print("wheel", midway)
    assert -32 < midway["azimuth"] < 18 and midway["chapter"] == "dusk"
    page.screenshot(path=shots / "midway.png")
    page.mouse.wheel(0, 480)
    page.wait_for_function("scrollY === 800")
    reference = state(page)
    print("tide", reference)
    assert reference["chapter"] == "tide" and reference["mode"] == "live"
    canvas = page.locator("canvas")
    canvas.screenshot(path=shots / "reference.png")
    page.mouse.wheel(0, 800)
    page.wait_for_function("scrollY === 1600")
    assert state(page)["chapter"] == "wick"
    page.mouse.wheel(0, -800)
    page.wait_for_function("scrollY === 800")
    compare_view(page, shots, "reverse", reference)
    page.locator("#tide summary").click()
    page.locator("#tide details[open]").wait_for()
    page.keyboard.press("PageDown")
    page.wait_for_function("scrollY > 1350")
    page.keyboard.press("End")
    page.wait_for_function("scrollY + innerHeight === document.documentElement.scrollHeight")
    page.screenshot(path=shots / "footer.png")
    page.locator('#log a[href="#dusk"]').click()
    assert state(page)["y"] == 0
    assert page.locator("#tide details[open]").count() == 1
    page.keyboard.press("Tab")
    assert page.locator("#dusk summary").evaluate("s => s === document.activeElement")
    page.keyboard.press("Enter")
    page.locator("#dusk details[open]").wait_for()
    page.keyboard.press("Enter")
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    compare_view(page, shots, "keyboard", reference)
    page.locator('#tide a[href="#wick"]').click()
    page.go_back()
    compare_view(page, shots, "back", reference)
    page.set_viewport_size({"width": 390, "height": 844})
    page.locator('nav a[href="#tide"]').tap()
    narrow = state(page)
    print("narrow", narrow)
    assert narrow["chapter"] == "tide"
    assert narrow["azimuth"] == reference["azimuth"]
    page.screenshot(path=shots / "touch.png")
    client = page.context.new_cdp_session(page)
    # Send a real touch sequence over the canvas. The browser must pan the document.
    for action, y in (("touchStart", 284), ("touchMove", 192), ("touchMove", 88), ("touchEnd", 0)):
        client.send("Input.dispatchTouchEvent", {
            "type": action, "touchPoints": [{"x": 155, "y": y}] if y else []
        })
        page.wait_for_timeout(65)
    page.wait_for_function("y => scrollY > y + 90", arg=narrow["y"])
    print("touch scroll", state(page)["y"])
    page.locator('nav a[href="#tide"]').tap()
    page.locator("#tide summary").tap()
    assert not page.locator("#tide details[open]").count()
    page.set_viewport_size(VIEW)
    page.evaluate("scrollTo(0, 800)")
    compare_view(page, shots, "resized", reference)
    page.goto(URL + "?direct#tide")
    canvas.wait_for()
    compare_view(page, shots, "direct", reference)
    page.reload()
    canvas.wait_for()
    compare_view(page, shots, "refresh", reference)
    page.locator('nav a[href="#dawn"]').click()
    page.locator('#dawn a[href="#log"]').click()
    page.locator('#log a[href="still.svg"]').click()
    page.wait_for_url(ORIGIN + "still.svg")
    page.locator("svg").wait_for()
    page.go_back()
    page.locator('nav a[href="#tide"]').click()
    canvas.wait_for()
    compare_view(page, shots, "returned", reference)
    return reference


def lifecycle(page, shots, reference):
    canvas = page.locator("canvas")

    def stopped():
        count = state(page)["frames"]
        page.wait_for_timeout(180)
        assert state(page)["frames"] == count
        return count

    idle = stopped()
    page.locator("button").click()
    page.locator("img").wait_for()
    page.locator('nav a[href="#wick"]').click()
    assert stopped() == idle
    page.locator('nav a[href="#tide"]').click()
    page.locator("button").click()
    compare_view(page, shots, "resume", reference)
    before = stopped()
    page.emulate_media(reduced_motion="reduce")
    page.locator("img").wait_for()
    page.locator('nav a[href="#dawn"]').click()
    assert stopped() == before
    page.emulate_media(reduced_motion="no-preference")
    canvas.wait_for()
    assert state(page)["chapter"] == "dawn"
    page.locator('nav a[href="#tide"]').click()
    compare_view(page, shots, "motion", reference)
    before = stopped()
    page.evaluate("document.querySelector('figure').hidden = true")
    page.evaluate("scrollTo(0,1600)")
    assert stopped() == before
    page.evaluate("document.querySelector('figure').hidden = false")
    canvas.wait_for()
    page.locator('nav a[href="#tide"]').click()
    compare_view(page, shots, "unhide", reference)
    canvas.evaluate("""c => {
      window.loss = c.getContext("webgl2").getExtension("WEBGL_lose_context");
      loss.loseContext();
    }""")
    page.locator("img").wait_for()
    page.get_by_text("WebGL2 已中断", exact=False).wait_for()
    page.locator('nav a[href="#wick"]').click()
    page.evaluate("loss.restoreContext()")
    canvas.wait_for()
    assert state(page)["chapter"] == "wick"
    page.locator('nav a[href="#tide"]').click()
    compare_view(page, shots, "restored", reference)
    frames = stopped()
    page.evaluate("""async () => {
      const watch = await import('./watch.js');
      watch.destroy();
      watch.destroy();
    }""")
    page.wait_for_function("document.querySelector('canvas').getContext('webgl2').isContextLost()")
    page.set_viewport_size({"width": 810, "height": 710})
    page.locator('nav a[href="#dawn"]').click()
    end = state(page)
    assert stopped() == frames and end["mode"] == "destroyed"
    assert end["calls"] == end["textures"] == 0
    print("idle", idle, "destroyed", end)


def read_static(page, shots, reason):
    page.locator("img").wait_for()
    assert page.locator("canvas").is_hidden()
    assert page.locator("h1").inner_text().startswith("夜航灯")
    page.screenshot(path=shots / f"{reason}.png")
    for chapter in ("dusk", "tide", "wick", "dawn"):
        section = page.locator(f"#{chapter}")
        assert section.locator("h1,h2").inner_text() and section.locator("p").count() >= 2
        section.locator("summary").click()
        section.locator("details[open]").wait_for()
        section.locator(".links a").first.click()
    assert page.url.endswith("#log")
    page.locator('#log a[href="#dusk"]').click()
    assert page.evaluate("scrollY") == 0


def shell_only(browser, root, shots):
    # A separate host. Only its caption spacing and weight are in scope.
    folder = root.parent
    host = folder / "shell.html"
    style = folder / "shell.css"
    (folder / "DESIGN.md").write_bytes(
        "# 灯具索引\n\n外壳题注字重 600，内边距 16px。保留嵌入作品原貌、尺寸和导航。\n".encode("utf-8")
    )
    host.write_bytes(f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
      <title>灯具索引</title><link rel="stylesheet" href="shell.css">
      <body style="margin:0"><header style="box-sizing:border-box;height:64px">馆藏 · 灯具</header>
      <iframe style="display:block;border:0;width:100%;height:800px"
        title="夜航灯互动图记" src="{root.name}/index.html#tide"></iframe></html>""".encode("utf-8"))
    style.write_bytes("header { padding: 4px; }".encode("utf-8"))
    paths = [host, style, folder / "DESIGN.md", *(p for p in root.rglob("*") if p.is_file())]
    assets = {ORIGIN + p.relative_to(folder).as_posix(): p for p in paths}

    def hashes():
        return {p: hashlib.sha256(p.read_bytes()).digest() for p in paths}

    before = hashes()
    for name in ("before", "after"):
        if name == "after":
            style.write_bytes("header { padding: 16px; font-weight: 600; }".encode("utf-8"))
        page = browser.new_page(viewport={"width": 1280, "height": 864}, service_workers="block")
        page.route("**/*", lambda r: r.fulfill(path=assets[r.request.url]) if r.request.url in assets else r.abort())
        page.goto(ORIGIN + "shell.html")
        frame = page.frame_locator("iframe")
        frame.locator('nav a[href="#tide"][aria-current]').wait_for()
        frame.locator("canvas").wait_for()
        page.screenshot(path=shots / f"shell-{name}.png")
        frame.locator('nav a[href="#dusk"]').click()
        frame.locator('nav a[href="#dusk"][aria-current]').wait_for()
        frame.locator("button").click()
        frame.locator("img").wait_for()
        page.close()
    assert {p for p, digest in hashes().items() if before[p] != digest} == {style}
    box = compare(shots, "shell-after", "shell-before").getbbox()
    assert box and box[3] <= 64, box


def exercise(browser, root, shots):
    page = browser.new_page(viewport=VIEW, service_workers="block", has_touch=True)
    page.set_default_timeout(8000)
    errors = []
    loaded = {}
    missing = False
    paths = {ORIGIN + p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}

    def serve(route):
        url = urlsplit(route.request.url)._replace(query="", fragment="").geturl()
        path = paths.get(url)
        if missing and url.endswith("Pass.js"):
            route.abort()
        elif path:
            loaded[url.removeprefix(ORIGIN)] = path.stat().st_size
            route.fulfill(path=path)
        else:
            errors.append(url)
            route.abort()

    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.route("**/*", serve)
    page.goto(URL)
    page.evaluate("document.fonts.ready")
    canvas = page.locator("canvas")
    canvas.wait_for()
    device = canvas.evaluate("""c => {
      const gl = c.getContext("webgl2");
      const ext = gl.getExtension("WEBGL_debug_renderer_info");
      return [gl.getParameter(gl.VERSION), gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)];
    }""")
    print(device, "first load bytes", sum(loaded.values()), loaded)
    assert "WebGL 2" in device[0] and device[1] and not any(
        marker in device[1].lower() for marker in ["swiftshader", "llvmpipe", "basic render", "warp", "software"]
    ), "Verify hardware separately"
    initial = state(page)
    assert initial["frames"] > 0 and initial["calls"] > 0 and initial["textures"] == 2
    print("first", initial)
    measure(page, shots)
    for chapter in ["dusk", "tide", "wick", "dawn"]:
        page.locator(f'nav a[href="#{chapter}"]').click()
        page.wait_for_selector(f'nav a[href="#{chapter}"][aria-current]')
        page.screenshot(path=shots / f"{chapter}.png")
    page.locator('nav a[href="#dusk"]').click()
    ref = round_trip(page, shots)
    lifecycle(page, shots, ref)
    page.set_viewport_size(VIEW)
    for reason in ("static", "reduce"):
        loaded.clear()
        if reason == "reduce":
            page.emulate_media(reduced_motion="reduce")
        page.goto(URL + "?" + reason)
        read_static(page, shots, reason)
        assert "beacon.js" not in loaded
        print(reason, "bytes", sum(loaded.values()))
    page.emulate_media(reduced_motion="no-preference")
    canvas.wait_for()
    missing = True
    page.goto(URL)
    page.get_by_text("Pass.js", exact=False).wait_for()
    read_static(page, shots, "missing")
    missing = False
    page.goto(URL + "?retry#tide")
    canvas.wait_for()
    compare_view(page, shots, "retry", ref)
    page.add_init_script("HTMLCanvasElement.prototype.getContext = () => null")
    page.goto(URL)
    page.get_by_text("WebGL2 不可用", exact=False).wait_for()
    read_static(page, shots, "no-gpu")
    page.close()
    page = browser.new_page(viewport=VIEW, service_workers="block", java_script_enabled=False)
    page.set_default_timeout(8000)
    page.route("**/*", serve)
    page.goto(URL)
    read_static(page, shots, "scriptless")
    assert not errors, errors
    page.close()


def main(package, work):
    work.mkdir()
    root = work / KIND
    prepare(package, root, KIND)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True,
                                            args=["--enable-gpu", "--use-angle=d3d11"])
        print(browser.version)
        exercise(browser, root, work / "start")
        shell_only(browser, root, work / "start")
        final = work / (KIND + "-final")
        shutil.copytree(root, final)
        path = final / "manifest.json"
        data = json.loads(path.read_text("utf-8"))
        chapters = data["parameters"]["chapters"]
        chapters["dusk"].update(azimuth=28, glaze=9, glow=24)
        chapters["tide"].update(azimuth=-24, glaze=96, distance=3.65)
        chapters["wick"].update(azimuth=-12, glow=88, distance=3.3)
        chapters["dawn"].update(azimuth=51, elevation=43, glow=12)
        path.write_bytes((json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
        exercise(browser, final, work / "finish")
        for chapter in ("dusk", "tide", "wick", "dawn"):
            diff = compare(work, f"finish/{chapter}", f"start/{chapter}")
            box = diff.getbbox()
            assert box and box[2] <= 704, box
        browser.close()


if __name__ == "__main__":
    main(*[Path(p).resolve() for p in sys.argv[1:]])
