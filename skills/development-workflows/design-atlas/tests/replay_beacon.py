"""Optional offline check. Pass an existing three package and a fresh output directory."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "http://127.0.0.1:8000/"
FILES = {
    "LICENSE": "bfe119ea4fd413f5f7ca3fcd63adb0c4a073ed39daa2fe7d3e6b769e21272601",
    "build/three.core.js": "d08f241a087f0bd4e44ee434df62a105710d58384dccf003d8bcf888414d06fd",
    "build/three.module.js": "9175fd878af6eb6b58ae4cfa722ea7b627ca211c5382c031c9ec19143b07a0cd",
    "examples/jsm/postprocessing/Pass.js": "444b409c235ead986893c472e720da1b779a56985c7d10b279c7944b52bd61c5",
}


def prepare(package, out, kind):
    assert json.loads((package / "package.json").read_text("utf-8"))["version"] == "0.177.0"
    subprocess.run([sys.executable, "-I", ROOT / "scripts/design_catalog.py",
                    "effects", "scaffold", kind, "--out", out.name], cwd=out.parent, check=True)
    for name, digest in FILES.items():
        assert hashlib.sha256((package / name).read_bytes()).hexdigest() == digest, name
        dest = out / "vendor/three" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(package / name, dest)


def compare(images, name, reference="base"):
    a = Image.open(images / f"{reference}.png").convert("RGB")
    b = Image.open(images / f"{name}.png").convert("RGB")
    delta = ImageChops.difference(a, b)
    peaks = [high for _, high in delta.getextrema()]
    print(name, "vs", reference, delta.getbbox(), peaks)
    return delta


def measure(page, images, width, height):
    page.set_viewport_size({"width": width, "height": height})
    page.wait_for_function("""() => {
      const c = document.querySelector("canvas");
      return c.width === c.parentElement.clientWidth && c.height === c.parentElement.clientHeight;
    }""")
    metrics = page.evaluate("""() => {
      const box = selector => {
        const { x, y, width, height } = document.querySelector(selector).getBoundingClientRect();
        return [x, y, width, height].map(Math.round);
      };
      return {scrollY, width: document.documentElement.scrollWidth, canvas: box('canvas'),
              title: box('h1'), action: box('#save'), control: box('#toggle')};
    }""")
    print(width, metrics)
    assert metrics["width"] <= width and not metrics["scrollY"]
    page.screenshot(path=images / f"{width}.png", full_page=True)


def check_reuse(page, images):
    # Start a separate consumer through the documented API, with no demo controls.
    page.goto(ORIGIN + "consumer.html")
    page.evaluate("""async () => {
      const { createBeacon } = await import('./beacon.js');
      window.scene = createBeacon(document.querySelector("canvas"));
      scene.set({post:true, material:true});
    }""")
    page.wait_for_function("scene.snapshot().mode === 'live'")
    canvas = page.locator("canvas")
    canvas.screenshot(path=images / "reused.png")
    post = page.evaluate("scene.snapshot()")
    direct = page.evaluate("() => { scene.set({post:false}); return scene.snapshot() }")
    print("on/off", post, direct)
    assert post["calls"] > direct["calls"] > 0 and post["textures"] == 2 and direct["textures"] == 0
    page.evaluate("scene.set({azimuth:-38,elevation:22,distance:6.5,targetY:1.45})")
    canvas.screenshot(path=images / "view.png")
    assert compare(images, "view", "reused").getbbox()
    page.evaluate("document.body.hidden = true")
    hidden = page.evaluate("scene.snapshot().frames")
    page.evaluate("scene.set({post:true,azimuth:18,elevation:12,distance:7,targetY:1.51})")
    page.wait_for_timeout(180)
    assert page.evaluate("scene.snapshot().frames") == hidden
    page.evaluate("document.body.hidden = false")
    page.wait_for_function("count => scene.snapshot().frames > count", arg=hidden)
    canvas.screenshot(path=images / "resume.png")
    assert not compare(images, "resume", "reused").getbbox()
    page.evaluate("scene.set({staticMode:true})")
    idle = page.evaluate("scene.snapshot().frames")
    page.set_viewport_size({"width": 770, "height": 750})
    page.evaluate("scene.set({glaze:75})")
    page.wait_for_timeout(150)
    assert page.evaluate("scene.snapshot().frames") == idle
    page.evaluate("scene.set({staticMode:false})")
    client = page.context.new_cdp_session(page)
    client.send("Emulation.setDeviceMetricsOverride", {
        "width": 770, "height": 750, "deviceScaleFactor": 2, "mobile": False
    })
    page.wait_for_timeout(120)
    # CDP may change devicePixelRatio silently, without a media or resize event.
    assert page.evaluate("devicePixelRatio") == 2
    page.evaluate("scene.set({})")
    page.wait_for_function("scene.snapshot().width === 1540 && scene.snapshot().height === 1500")
    before = page.evaluate("scene.snapshot()")
    print("DPR2", before)
    page.wait_for_timeout(180)
    assert page.evaluate("scene.snapshot().frames") == before["frames"]
    page.evaluate("scene.destroy(); scene.destroy(); scene.set({post:true})")
    page.wait_for_function("document.querySelector('canvas').getContext('webgl2').isContextLost()")
    client.send("Emulation.clearDeviceMetricsOverride")
    page.set_viewport_size({"width": 920, "height": 700})
    page.wait_for_timeout(180)
    after = page.evaluate("scene.snapshot()")
    assert after["mode"] == "destroyed" and after["frames"] == before["frames"]
    assert after["textures"] == after["calls"] == 0


def exercise(browser, root, images):
    page = browser.new_page(viewport={"width": 1280, "height": 800}, service_workers="block")
    page.set_default_timeout(6000)
    errors = []
    requests = {ORIGIN + p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file()}
    missing = False

    def serve(route):
        path = requests.get(route.request.url)
        if missing and route.request.url.endswith("/Pass.js"):
            route.abort()
        elif route.request.url == ORIGIN + "consumer.html":
            imports = (root / "index.html").read_text("utf-8").split("</script>")[0].split('type="importmap">')[1]
            route.fulfill(content_type="text/html", body=(
                f'<!doctype html><script type="importmap">{imports}</script><body style="margin:0">'
                '<div style="width:100%;height:100vh">'
                '<canvas style="display:block;width:100%;height:100%"></canvas></div>'))
        elif path:
            route.fulfill(path=path)
        else:
            errors.append(route.request.url)
            route.abort()

    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.route("**/*", serve)
    page.goto(ORIGIN + "index.html")
    page.evaluate("document.fonts.ready")
    canvas = page.locator("canvas")
    canvas.wait_for()
    device = canvas.evaluate("""canvas => {
      const gl = canvas.getContext("webgl2");
      const ext = gl.getExtension("WEBGL_debug_renderer_info");
      return [gl.getParameter(gl.VERSION), gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)];
    }""")
    print(device)
    assert "WebGL 2" in device[0] and not any(
        marker in device[1].lower() for marker in ["swiftshader", "llvmpipe", "basic render", "warp", "software"]
    ), "Verify the hardware path separately"
    for w, h in [(1280, 800), (1440, 900), (841, 930), (840, 930), (390, 844), (320, 720)]:
        measure(page, images, w, h)
    page.set_viewport_size({"width": 1280, "height": 800})
    canvas.screenshot(path=images / "first.png")
    page.locator("#material").uncheck()
    page.locator("#post").uncheck()
    canvas.screenshot(path=images / "base.png")
    page.locator("#material").check()
    canvas.screenshot(path=images / "material.png")
    page.locator("#glaze").press("Home")
    canvas.screenshot(path=images / "pigment.png")
    assert compare(images, "material", "pigment").getbbox()
    page.locator("#material").uncheck()
    page.locator("#post").check()
    canvas.screenshot(path=images / "post.png")
    for name in ["material", "post"]:
        diff = compare(images, name)
        assert diff.getbbox(), name
        # Mask controls at 1280x800. Check the handle, left wall, foot and brass knob.
        for box in [(305, 122, 445, 181), (20, 290, 116, 480), (290, 703, 443, 744)]:
            assert not diff.crop(box).getbbox(), (name, box)
    material = compare(images, "material")
    assert material.crop((376, 588, 441, 638)).getbbox()
    assert not material.crop((287, 358, 456, 425)).getbbox()
    post = compare(images, "post")
    assert post.crop((239, 358, 257, 425)).getbbox()
    assert not post.crop((276, 579, 456, 648)).getbbox()
    page.locator("#glow").press("End")
    canvas.screenshot(path=images / "peak.png")
    assert compare(images, "post", "peak").getbbox()
    peak = Image.open(images / "peak.png").convert("RGB").crop((298, 351, 403, 452))
    print("peak lens RGB", peak.getextrema())
    assert max(high for _, high in peak.getextrema()) < 255
    page.locator("#post").uncheck()
    canvas.screenshot(path=images / "off.png")
    assert not compare(images, "off").getbbox()
    page.locator("#azimuth").press("End")
    canvas.screenshot(path=images / "turned.png")
    assert compare(images, "turned").getbbox()
    page.locator("#reset").click()
    page.emulate_media(reduced_motion="reduce")
    page.locator("#toggle").click()
    assert canvas.is_hidden()
    page.screenshot(path=images / "still.png")
    page.locator("#toggle").click()
    canvas.wait_for()
    canvas.screenshot(path=images / "reset.png")
    assert not compare(images, "reset", "first").getbbox()
    with page.expect_download() as download:
        page.locator("#save").click()
    download.value.save_as(images / "frame.png")
    # The downloaded frame intentionally excludes the labels above and below the scene.
    assert not compare(images, "frame", "first").crop((0, 55, 768, 720)).getbbox()
    canvas.evaluate("""c => {
      window.loss = c.getContext('webgl2').getExtension('WEBGL_lose_context');
      loss.loseContext();
    }""")
    page.get_by_text("WebGL2 已中断", exact=False).wait_for()
    assert canvas.is_hidden() and page.locator("img").is_visible()
    page.wait_for_timeout(250)
    page.evaluate("loss.restoreContext()")
    canvas.wait_for()
    canvas.screenshot(path=images / "restored.png")
    assert not compare(images, "restored", "first").getbbox()
    missing = True
    page.reload()
    page.get_by_text("Pass.js", exact=False).wait_for()
    assert page.locator("img").is_visible() and canvas.is_hidden()
    missing = False
    page.reload()
    canvas.wait_for()
    check_reuse(page, images)
    page.add_init_script("HTMLCanvasElement.prototype.getContext = () => null")
    page.goto(ORIGIN + "index.html")
    page.get_by_text("WebGL2 不可用", exact=False).wait_for()
    assert page.locator("img").is_visible() and canvas.is_hidden()
    page.locator("a").click()
    page.wait_for_url(ORIGIN + "still.svg")
    page.locator("svg").wait_for()
    page.go_back()
    assert not errors, errors
    page.close()


def main(package, work):
    work.mkdir()
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge", headless=True,
                                            args=["--enable-gpu", "--use-angle=d3d11"])
        print(browser.version)
        for kind in ["threejs-shaders", "threejs-postprocessing"]:
            root = work / kind
            prepare(package, root, kind)
            shots = work / (kind + "-shots")
            exercise(browser, root, shots)
            final = work / (kind + "-final")
            shutil.copytree(root, final)
            path = final / "manifest.json"
            data = json.loads(path.read_text("utf-8"))
            data["parameters"].update(material=True, post=True, glaze=89, glow=72)
            path.write_bytes((json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode("utf-8"))
            finished = work / (kind + "-final-shots")
            exercise(browser, final, finished)
            assert ImageChops.difference(
                Image.open(shots / "frame.png").convert("RGB"), Image.open(finished / "frame.png").convert("RGB")
            ).getbbox()
        browser.close()


if __name__ == "__main__":
    main(*[Path(p).resolve() for p in sys.argv[1:]])
