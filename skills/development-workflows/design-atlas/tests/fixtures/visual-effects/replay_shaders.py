"""Opt-in hardware replay. Two new scaffold folders in, two edited works + receipts out."""

from io import BytesIO
import json
from pathlib import Path
import shutil
import sys
from urllib.parse import urlsplit

from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright


# Observe public WebGL calls even on the final pagehide, with no production test hooks.
AUDIT = """
window.counts = {};
const api = WebGL2RenderingContext.prototype;
for (const key of ['createShader','deleteShader','createProgram','deleteProgram',
                   'createTexture','deleteTexture','texImage2D','drawArrays']) {
  const original = api[key];
  api[key] = function(...args) {
    counts[key] = (counts[key] || 0)+1;
    return original.apply(this,args);
  };
}
"""
SIZE = {"width": 1280, "height": 800}
# Rebuilding a font mask in a fresh context changed 290/512960 samples in one replay.
# Keep same-context reset comparisons exact. This bound is mean RGB levels out of 255.
RECREATED = .01


def delta(left, right):
    diff = ImageChops.difference(left.convert("RGB"), right.convert("RGB"))
    return round(sum(ImageStat.Stat(diff).mean) / 3, 3)


def balanced(counts):
    for kind in ("Shader", "Program", "Texture"):
        assert counts.get("create" + kind, 0) == counts.get("delete" + kind, 0), counts


def personalize(starter, folder, metal):
    # Keep the starter intact. Recolour the selected edition including the separate fallback.
    folder = shutil.copytree(starter, folder)
    if metal:
        edits = {
            "index.html": [("涌金", "流光"), ("GILT", "LUSTRE")],
            "studio.js": [('"gilt"', '"lustre"')],
            "study.css": [("#efcf82", "#b7dffe"), ("#ffda8a", "#d5e5f6")],
            "README.md": [("涌金", "流光")],
            "work.js": [("涌金", "流光"), ("Gilt", "Lustre"), (".69,.39,.125", ".57,.53,.48"),
                        ("1.,.905,.605", ".91,.96,1."), (".93,.73,.37", ".77,.89,.99")],
            "still.svg": [("涌金", "流光"), ("金色标题", "银色标题"), ("#e1a948", "#9abbda"),
                          ("#fff2ba", "#eef6ff"), ("#fffcdd", "#ffffff"), ("#c79042", "#8ca5bd"),
                          ("#fff7c7", "#ffffff"), ("#f1b956", "#c7d6e4")],
        }
    else:
        edits = {
            "work.js": [(".08,.46,.65", ".22,.70,.47"), (".023,.076,.203", ".008,.14,.15"),
                        (".022,.082,.165", ".023,.089,.094"), (".061,.157,.291", ".07,.18,.14")],
            "still.svg": [("#0b1a3c", "#022423"), ("#318eae", "#39ad80"), ("#142e55", "#103824"),
                          ("#07162e", "#061719"), ("#60abbc", "#51da86"), ("#4c8fb1", "#469d76"),
                          ("蓝色", "青绿色")],
            "index.html": [("蓝色", "青绿色")],
        }
    for path, pairs in edits.items():
        source = (folder / path).read_text(encoding="utf-8")
        for old, new in pairs:
            assert old in source, old
            source = source.replace(old, new)
        (folder / path).write_text(source, encoding="utf-8")
    manifest = folder / "manifest.json"
    data = json.loads(manifest.read_text(encoding="utf-8"))
    data["parameters"]["edition"] = 2
    if metal:
        data["parameters"]["title"] = "流光"
        data["source"] = data["source"].replace("涌金", "流光")
    manifest.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return folder


def replay(browser, starter, output, metal):
    output.mkdir()
    params = json.loads((starter / "manifest.json").read_text(encoding="utf-8"))["parameters"]
    errors, requests = [], set()
    context = browser.new_context(offline=True, viewport=SIZE)
    context.add_init_script(AUDIT)
    def record(request):
        url = urlsplit(request.url)
        requests.add(url.scheme + ("://" + url.netloc if url.netloc else ""))
    context.on("request", record)
    page = context.new_page()
    page.set_default_timeout(6000)
    page.on("pageerror", lambda error: errors.append(str(error)))
    stage = page.locator("#stage")
    time, amount, play = [page.locator("#" + key) for key in ("time", "amount", "play")]

    def open_work(query="", folder=starter):
        page.goto((folder / "index.html").as_uri() + query)
        page.evaluate("document.fonts.ready")

    def ready():
        page.locator("#stage.ready canvas").wait_for()
        assert page.locator("canvas").count() == 1

    def pixels():
        ready()
        return Image.open(BytesIO(stage.screenshot())).convert("RGB")

    def check_alpha():
        violations = page.locator("canvas").evaluate("""canvas => {
          const gl = canvas.getContext("webgl2");
          // Redraw and sample before the browser discards the drawing buffer.
          document.querySelector("#amount").dispatchEvent(new Event("input"));
          const rgba = new Uint8Array(canvas.width * canvas.height * 4);
          gl.readPixels(0, 0, canvas.width, canvas.height, gl.RGBA, gl.UNSIGNED_BYTE, rgba);
          let count = 0;
          for (let i = 0; i < rgba.length; i += 4)
            if (Math.max(rgba[i], rgba[i+1], rgba[i+2]) > rgba[i+3]) count++;
          return count;
        }""")
        assert violations == 0, violations

    def layout(name):
        for width in (1280, 1440, 951, 950, 768, 561, 560, 390, 320):
            page.set_viewport_size({"width": width, "height": 800})
            page.evaluate("document.fonts.ready")
            page.wait_for_function("Math.abs(document.querySelector('canvas').width - "
                                   "document.querySelector('#stage').clientWidth)<1")
            row = page.evaluate("""() => ({
              width:innerWidth, height:innerHeight, scroll:scrollY,
              overflow:document.documentElement.scrollWidth-innerWidth,
              stage:document.querySelector('#stage').getBoundingClientRect(),
              save:document.querySelector('#save').getBoundingClientRect()
            })""")
            assert row["scroll"] == row["overflow"] == 0, row
            print(name, json.dumps(row))
            page.screenshot(path=output / f"{name}-{width}.png")
        page.set_viewport_size(SIZE)

    open_work()
    ready()
    renderer = page.locator("canvas").evaluate("""canvas => {
      const gl = canvas.getContext('webgl2');
      return [gl.getParameter(gl.VERSION),
        gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL)];
    }""")
    print(starter.name, browser.version, renderer)
    assert "Direct3D11" in renderer[1] and any(
        vendor in renderer[1] for vendor in ("NVIDIA", "AMD", "Intel")), renderer
    assert not any(word in renderer[1] for word in ("SwiftShader", "WARP", "Basic Render"))
    first = pixels()
    assert ImageStat.Stat(first).stddev[0] > 20
    layout("base")
    assert delta(first, pixels()) < RECREATED
    first = pixels()
    assert float(time.input_value()) == params["time"] and int(amount.input_value()) == params["amount"]
    uploads = page.evaluate("counts.texImage2D || 0")
    if metal:
        check_alpha()
    amount.press("Home")
    low = pixels()
    if metal:
        check_alpha()
    amount.press("End")
    high = pixels()
    if metal:
        check_alpha()
    low.save(output / "minimum.png")
    high.save(output / "maximum.png")
    if not metal:
        sun = (578, 110, 630, 150)
        ridges = (0, 290, 1120, 435)
        shift = delta(low.crop(ridges), high.crop(ridges))
        print("disc and foreground delta", delta(low.crop(sun), high.crop(sun)), shift)
        assert delta(low.crop(sun), high.crop(sun)) == 0 and shift > 10
    assert amount.input_value() == "100"
    time.press("End")
    last = pixels()
    time.press("Home")
    print("mean RGB delta (0 vs 100, 2s vs 12s, 0s vs 12s)",
          delta(low, high), delta(high, last), delta(pixels(), last))
    assert delta(low, high) > 1 and delta(high, last) > 1 and delta(pixels(), last) < 0.1
    assert page.evaluate("counts.texImage2D || 0") == uploads
    page.click("#reset")
    assert delta(first, pixels()) == 0
    page.click("#inspect")
    check = pixels()
    check.save(output / "inspect.png")
    if metal:
        background = check.getpixel((1, 1))
        mask = check.get_flattened_data()
        outside = [pt == background for pt in mask]
        assert first.getpixel((1, 1)) == background == (11, 36, 34)
        for image in [first, low, high]:
            assert all(pt == background for pt, out in zip(image.get_flattened_data(), outside) if out)
        solid = [pt for pt, coverage in zip(high.get_flattened_data(), mask) if coverage[0] == 255]
        print("covered, outside, green range", len(solid), sum(outside),
              min(p[1] for p in solid), max(p[1] for p in solid))
        assert min(p[1] for p in solid) < 130 and max(p[1] for p in solid) > 240
        low_green = [pt[1] for pt, coverage in zip(low.get_flattened_data(), mask) if coverage[0] == 255]
        print("green at minimum strength", min(low_green), max(low_green))
        assert max(low_green) - min(low_green) < 70
    else:
        assert check.getpixel((10, 10))[1] > 230 and check.getpixel((10, 10))[0] < 10
        assert check.getpixel((1000, 300))[0] > 200 and check.getpixel((1000, 300))[1] < 100
    page.click("#inspect")
    assert delta(first, pixels()) == 0
    play.press("Space")
    page.wait_for_function("document.getElementById('time').valueAsNumber > 2.05")
    play.click()
    paused = pixels()
    assert delta(first, paused) > 0
    page.wait_for_timeout(200)
    assert delta(paused, pixels()) == 0
    play.click()
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_function("document.querySelector('#play').disabled")
    paused = pixels()
    page.wait_for_timeout(250)
    assert delta(paused, pixels()) == 0
    time.press("Home")
    assert delta(paused, pixels()) > 0
    page.emulate_media(reduced_motion="no-preference")
    play.click()
    page.set_viewport_size({"width": 390, "height": 240})
    page.evaluate("scrollTo(0,document.body.scrollHeight)")
    page.locator("canvas").wait_for(state="detached")
    balanced(page.evaluate("counts"))
    page.evaluate("scrollTo(0,0)")
    page.set_viewport_size(SIZE)
    ready()
    assert play.inner_text() == "播放"
    page.click("#reset")
    restored = pixels()
    restored.save(output / "returned.png")
    first.save(output / "first.png")
    print("offscreen restore delta", delta(first, restored), page.evaluate("counts"))
    assert delta(first, restored) < RECREATED
    play.click()
    stage.evaluate("el=>el.style.display='none'")
    page.locator("canvas").wait_for(state="detached")
    hidden = page.evaluate("counts")
    balanced(hidden)
    page.wait_for_timeout(180)
    assert hidden == page.evaluate("counts")
    stage.evaluate("el=>el.style.display=''")
    ready()
    assert play.inner_text() == "播放"
    page.click("#reset")
    print("display restore delta", delta(first, pixels()))
    assert delta(first, pixels()) < RECREATED

    page.evaluate("""() => {
      window.loss = document.querySelector('canvas').getContext('webgl2')
        .getExtension('WEBGL_lose_context');
      loss.loseContext();
    }""")
    page.get_by_text("上下文丢失", exact=False).wait_for()
    fallback = Image.open(BytesIO(stage.screenshot())).convert("RGB")
    fallback.save(output / "context-lost.png")
    assert delta(fallback, first) > 1
    page.evaluate("loss.restoreContext()")
    assert delta(first, pixels()) < RECREATED

    if metal:
        h1 = page.get_by_role("heading", name="涌金")
        h1.wait_for()
        page.add_style_tag(content='#stage h1 {font-family: LateInk, "Microsoft YaHei", sans-serif}')
        before = page.evaluate("counts.texImage2D")
        page.evaluate("""async () => {
          const font = new FontFace('LateInk', 'local("SimSun")', {weight:'900'});
          document.fonts.add(font);
          await document.fonts.load('900 32px LateInk','涌金');
        }""")
        page.wait_for_function("n=>counts.texImage2D>n", arg=before)
        late = pixels()
        late.save(output / "late.png")
        print("late font delta", delta(first, late))
        assert delta(first, late) > 2
        for bad in ("3.25%", "这是一段不适用的正文"):
            page.locator("h1").evaluate("(el,t)=>el.textContent=t", bad)
            page.get_by_text("材质不适用", exact=False).wait_for()
            assert page.get_by_role("heading", name=bad).is_visible()
            assert not page.locator("canvas").count()
        page.locator("h1").evaluate("el=>el.textContent='涌金'")
        assert delta(late, pixels()) < RECREATED

    for query, message in (("?fault=context", "不可用"), ("?fault=compile", "编译失败"),
                           ("?amount=101", "输入错误"), ("?time=NaN", "输入错误")):
        open_work(query)
        page.get_by_text(message, exact=False).wait_for()
        assert not page.locator("canvas").count()
        balanced(page.evaluate("counts"))
        still = Image.open(BytesIO(stage.screenshot())).convert("RGB")
        still.save(output / (message + ".png"))
        print(query, "fallback delta", delta(fallback, still))
        assert delta(fallback, still) < .05
        if "compile" in query:
            assert "ERROR" in page.locator("#status").inner_text()
            page.screenshot(path=output / "compile.png")
        page.click("#reset" if "输入" in message else "#retry")
        assert delta(first, pixels()) < RECREATED

    open_work("?static=1")
    assert not page.locator("canvas").count()
    static = Image.open(BytesIO(stage.screenshot()))
    static.save(output / "disabled.png")
    print("static delta", delta(fallback, static))
    assert delta(fallback, static) < .05
    plain = browser.new_page(viewport=SIZE, offline=True, java_script_enabled=False)
    plain.goto((starter / "index.html").as_uri())
    no_js = Image.open(BytesIO(plain.locator("#stage").screenshot()))
    print("no-js delta", delta(fallback, no_js))
    assert delta(fallback, no_js) < .05
    plain.screenshot(path=output / "no-js.png")
    plain.close()

    open_work("?embed=1&time=2&amount=72")
    ready()
    assert not play.is_visible() and amount.input_value() == "72"
    assert stage.bounding_box() == {"x": 0, "y": 0, **SIZE}
    open_work("?embed=1&fault=compile")
    assert not page.locator("canvas").count()
    assert page.locator("#stage h1" if metal else "#stage img").is_visible()

    # The next document cannot read its predecessor's console reliably.
    # Keep a local parent alive to count GL deletes at real iframe removal.
    open_work("?static=1")
    page.evaluate("""() => {
      window.addEventListener("message", e => { window.exited = e.data.released; });
      const frame = document.createElement("iframe");
      frame.src = "index.html?embed=1";
      document.body.prepend(frame);
    }""")
    page.frame_locator("iframe").locator("#stage.ready").wait_for()
    page.frames[-1].evaluate("""window.addEventListener('pagehide',
       () => parent.postMessage({released:counts}, '*'))""")
    page.locator("iframe").evaluate("el=>el.remove()")
    page.wait_for_function("window.exited?.drawArrays > 0")
    exited = page.evaluate("window.exited")
    print("pagehide", exited)
    balanced(exited)
    assert exited["createProgram"] == 1 and exited.get("texImage2D", 0) == int(metal)

    final = personalize(starter, output / "edition-2", metal)
    open_work(folder=final)
    ready()
    layout("final")
    print("edition delta", delta(first, pixels()))
    assert delta(first, pixels()) > 1
    if metal:
        assert page.get_by_role("heading", name="流光").is_visible()
        check_alpha()
    finished = pixels()
    amount.press("End")
    assert delta(finished, pixels()) > 1
    play.click()
    page.wait_for_function("document.getElementById('time').valueAsNumber > 2.05")
    page.emulate_media(reduced_motion="reduce")
    page.wait_for_function("document.querySelector('#play').disabled")
    paused = pixels()
    page.wait_for_timeout(180)
    assert delta(paused, pixels()) == 0
    page.emulate_media(reduced_motion="no-preference")
    page.click("#reset")
    assert delta(finished, pixels()) == 0
    open_work("?fault=compile", final)
    page.get_by_text("编译失败", exact=False).wait_for()
    balanced(page.evaluate("counts"))
    page.click("#retry")
    assert delta(finished, pixels()) < RECREATED
    # A fresh navigation to ?fault=compile deliberately injects the fault again.
    open_work(folder=final)
    assert delta(finished, pixels()) < RECREATED
    with page.expect_download() as download:
        page.click("#save")
    path = output / download.value.suggested_filename
    download.value.save_as(path)
    frame = Image.open(path)
    assert frame.size == (1120, 457) and ImageStat.Stat(frame).stddev[0] > 20
    if metal:
        assert frame.getchannel("A").getextrema() == (0, 255)
    reopened = context.new_page()
    reopened.goto(path.as_uri())
    assert reopened.locator("img").evaluate("el=>el.naturalWidth") == frame.width
    reopened.close()
    page.click("footer a")
    page.wait_for_url("**/still.svg")
    page.screenshot(path=output / "still.png")
    page.go_back()
    ready()
    assert delta(finished, pixels()) < RECREATED
    assert not errors, errors
    assert not requests - {"file", "data", "edge://downloads-hub", "edge://fileicon",
                            "edge://resources"}, requests
    print("PASS", sorted(requests))
    context.close()


if __name__ == "__main__":
    shader, metal, destination = (Path(arg).resolve() for arg in sys.argv[1:])
    destination.mkdir()
    with sync_playwright() as p:
        edge = p.chromium.launch(channel="msedge", headless=True,
                                 args=["--enable-gpu", "--use-angle=d3d11"])
        try:
            replay(edge, shader, destination / "shader-dev", False)
            replay(edge, metal, destination / "liquid-metal", True)
        finally:
            edge.close()
