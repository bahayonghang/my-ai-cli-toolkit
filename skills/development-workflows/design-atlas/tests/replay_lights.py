"""Optional offline Edge replay. Pass a fresh external directory."""
import json
from pathlib import Path
from runpy import run_path
import shutil
import sys

from playwright.sync_api import sync_playwright


SKILL = Path(__file__).resolve().parents[1]
# Resolve our own helper even when Python is invoked with -I.
_cli = run_path(str(SKILL / "tests/_effect_cli.py"))
effects = _cli["effects"]
capture_text = _cli["capture_text"]
OUT = Path(sys.argv[1]).resolve()
B = "1, 2, 3, " + "10, " * 20 + "42"
READY = "!document.querySelector('#receive').disabled"
SIZES = [(1280, 800), (1440, 900), (390, 844), (320, 640), (768, 1024), (864, 900), (865, 900)]
# Observe browser boundaries. Do not simulate callbacks, workers or the clock.
WATCH = """
window.proof = {spoken: [], counts: [], pulses: [], frames: 0, jobs: 0, urls: 0, lifecycle: []};
const animate = Element.prototype.animate;
Element.prototype.animate = function(...args) {
  proof.pulses.push(this.id);
  return animate.apply(this, args);
};
const request = window.requestAnimationFrame;
window.requestAnimationFrame = fn => { proof.frames++; return request(fn); };
const jobs = new Set();
window.Worker = class extends Worker {
  constructor(...args) { super(...args); jobs.add(this); proof.jobs = jobs.size; }
  terminate() { jobs.delete(this); proof.jobs = jobs.size; super.terminate(); }
};
const make = URL.createObjectURL, revoke = URL.revokeObjectURL;
URL.createObjectURL = blob => { proof.urls++; return make(blob); };
URL.revokeObjectURL = url => { proof.urls--; revoke(url); };
window.addEventListener('load', () => {
  const status = document.querySelector('[role=status]');
  if (!status) return;
  new MutationObserver(records => records.forEach(r => proof.spoken.push({
    text: r.addedNodes[0]?.textContent, focus: document.activeElement.id
  }))).observe(status, {childList:true, subtree:true, characterData:true});
  const count = document.querySelector('#count');
  new MutationObserver(() => proof.counts.push(count.textContent)).observe(count, {childList:true});
  const mark = name => proof.lifecycle.push([name, document.getAnimations().length, proof.jobs, proof.urls]);
  document.addEventListener('visibilitychange', () => mark(document.visibilityState));
  window.addEventListener('pagehide', e => mark('left:' + e.persisted));
  window.addEventListener('pageshow', e => { if (e.persisted) mark('restored'); });
});
"""


def start():
    item = json.loads(effects(OUT, "show", "ai-lights", "--format", "json"))["items"][0]
    assert item["starter_available"]
    effects(OUT, "scaffold", item["id"], "--out", "starter")
    return OUT / "starter"


def edit(work, filename, old, new):
    path = work / filename
    text = path.read_text("utf-8")
    assert text.count(old) == 1
    path.write_bytes(text.replace(old, new).encode("utf-8"))


def finish(starter):
    work = Path(shutil.copytree(starter, OUT / "amber"))
    path = work / "manifest.json"
    manifest = json.loads(path.read_text("utf-8"))
    settings = manifest["parameters"]
    edit(work, "tide.css", settings["accent"], "#ffbe76")
    edit(work, "tide.js", f'const pulseMs = {settings["pulseMs"]}', "const pulseMs = 540")
    # Turn the filled columns into the narrower stems of a tide gauge.
    edit(work, "tide.css", "inset: auto 0 0;", "inset: auto 32% 0;")
    settings.update(accent="#ffbe76", pulseMs=540, insetPercent=32)
    path.write_bytes((json.dumps(manifest, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return work


def counterexample(work):
    # A boolean busy check accepts an old packet during B. The loop never rests.
    bad = Path(shutil.copytree(work, OUT / "wrong"))
    edit(bad, "tide.js", "packet.id !== current?.id", "!current")
    with (bad / "tide.js").open("a", encoding="utf-8", newline="\n") as script:
        script.write("\nedge.animate([{opacity:0}, {opacity:1}], {duration:800, iterations:Infinity});\n")
    return bad


def scan(work):
    result = capture_text(["node", SKILL / "scripts/slop_check.mjs", work, "--json"], cwd=OUT)
    assert result.returncode == 0, result.stderr or result.stdout
    report = json.loads(result.stdout)
    assert report["summary"]["files"] > 0 and not report["findings"], report
    return report["summary"]


def at_rest(page):
    state = page.evaluate("({...proof, animations:document.getAnimations().length})")
    assert not any(state[key] for key in ("animations", "frames", "jobs", "urls")), state
    return state


def snap(page, name):
    page.screenshot(path=OUT / (name + ".png"), full_page=True)


def order(page, work, mode="normal"):
    page.goto((work / "index.html").as_uri())
    action = page.locator("#action")
    receive = page.locator("#receive")
    late = page.locator("#late")
    status = page.get_by_role("status")
    title = status.locator("h3")
    assert action.is_enabled() and receive.is_disabled() and title.inner_text() == "未开始"
    assert page.locator("#plot").inner_text().strip()
    if mode == "off":
        page.locator("#light").uncheck()
        page.add_style_tag(content="html {filter: grayscale(1)}")
    if mode == "wrong":
        assert page.evaluate("document.getAnimations().length") == 1
    else:
        at_rest(page)
    action.press("Enter")
    page.wait_for_function(READY, polling=20)
    assert title.inner_text() == "A · 待接收" and action.inner_text() == "取消 A"
    if mode == "normal":
        assert page.evaluate("document.getAnimations().length") == 1
        # One deterministic visual sample. Release before the cancellation check.
        page.evaluate("() => { const a = document.getAnimations()[0]; a.pause(); a.currentTime = a.effect.getTiming().duration * .22; }")
        snap(page, work.name + "-pulse")
        page.evaluate("document.getAnimations()[0].play()")
    action.press("Space")
    assert title.inner_text() == "A · 已取消" and action.inner_text() == "重试"
    assert action.evaluate("el => el === document.activeElement") and receive.is_disabled()
    if mode != "wrong":
        at_rest(page)
    page.locator("#series").fill(B)
    action.press("Enter")
    page.wait_for_function(READY, polling=20)
    assert title.inner_text() == "B · 待接收" and action.inner_text() == "取消 B"
    assert late.inner_text() == "补送 A" and receive.inner_text() == "接收 B"
    # Let the real finite pulse finish before delivering A. No automatic success.
    if mode != "wrong":
        page.wait_for_function("!document.getAnimations().length", polling=20)
        at_rest(page)
    late.press("Enter")
    assert late.evaluate("el => el === document.activeElement")
    if mode == "wrong":
        assert title.inner_text() == "B · 已完成" and "20 时最高 210 cm" in status.inner_text()
        assert receive.is_disabled() and page.evaluate("document.getAnimations().length") == 1
        snap(page, "wrong")
        return status.inner_text()
    assert title.inner_text() == "B · 待接收" and "迟到，已忽略" in page.locator("#history").inner_text()
    assert action.inner_text() == "取消 B" and receive.is_enabled()
    at_rest(page)
    if mode == "off":
        snap(page, "grayscale-late")
    receive.press("Space")
    assert title.inner_text() == "B · 已完成" and "23 时最高 42 cm，潮差 41 cm" in status.inner_text()
    assert action.inner_text() == "再次分析" and action.evaluate("el => el === document.activeElement")
    if mode == "normal":
        snap(page, work.name + "-result")
    late.press("Enter")
    state = at_rest(page)
    expected = ["A · 分析中", "A · 待接收", "A · 已取消", "B · 分析中", "B · 待接收", "B · 已完成"]
    assert state["spoken"] == [{"text": label, "focus": "action"} for label in expected], state
    assert state["pulses"] == (["edge", "edge"] if mode == "normal" else [])
    assert state["counts"] == [f"{n} / 24" for n in range(25)] * 2
    page.wait_for_timeout(300)  # Observe idle after completion. Never advance a request.
    assert at_rest(page) == state
    return state


def faults(page, work):
    url = (work / "index.html").as_uri()
    page.goto(url)
    field = page.locator("#series")
    action = page.locator("#action")
    status = page.get_by_role("status")
    saved = field.input_value()
    field.fill("18, 7")
    action.click()
    page.wait_for_function("document.querySelector('h3').textContent.includes('失败')", polling=20)
    assert "当前有 2 个" in status.inner_text() and action.inner_text() == "重试"
    assert action.evaluate("el => el === document.activeElement")
    at_rest(page)
    snap(page, "error")
    field.fill(saved)
    action.click()
    page.wait_for_function(READY, polling=20)
    page.locator("#receive").click()
    assert "B · 已完成" in status.inner_text() and "20 时最高 210 cm，潮差 156 cm" in status.inner_text()
    at_rest(page)
    # The packet can also arrive *after* the replacement has completed.
    action.click()
    page.wait_for_function(READY, polling=20)
    action.click()
    action.click()
    page.wait_for_function(READY, polling=20)
    page.locator("#receive").click()
    before = status.inner_text()
    events = page.evaluate("proof.spoken.length")
    page.locator("#late").click()
    assert "D · 已完成" in before and status.inner_text() == before
    assert page.evaluate("proof.spoken.length") == events
    at_rest(page)
    # Interrupt a job before the worker's first reply in the same turn.
    page.evaluate("() => { const b = document.querySelector('#action'); b.click(); b.click(); }")
    assert "E · 已取消" in status.inner_text()
    at_rest(page)
    page.evaluate("window.Worker = undefined")
    action.click()
    assert "Worker" in status.inner_text() and action.inner_text() == "重试"
    at_rest(page)
    page.goto(url)
    page.evaluate("Element.prototype.animate = undefined")
    action.click()
    page.wait_for_function(READY, polling=20)
    page.locator("#receive").click()
    assert "已完成" in status.inner_text()
    at_rest(page)


def interrupt(page, work):
    for change in ("off", "reduced_motion", "forced_colors"):
        page.goto((work / "index.html").as_uri())
        page.locator("#action").click()
        page.wait_for_function(READY, polling=20)
        assert page.evaluate("document.getAnimations().length") == 1
        if change == "off":
            page.locator("#light").uncheck()
        else:
            page.emulate_media(**{change: "reduce" if change == "reduced_motion" else "active"})
        page.wait_for_function("!document.getAnimations().length", polling=20)
        page.emulate_media(reduced_motion="no-preference", forced_colors="none")
        page.locator("#light").check()
        assert at_rest(page)["pulses"] == ["edge"]
        page.locator("#receive").click()
        assert "已完成" in page.get_by_role("status").inner_text()
        at_rest(page)


def navigation(page, work):
    # Use a locally fulfilled origin solely for real back/forward-cache events.
    def serve(route):
        file = work / route.request.url.rsplit("/", 1)[-1]
        if file.parent == work and file.name in {"index.html", "guide.html", "tide.js", "tide.css"}:
            route.fulfill(path=file)
        else:
            route.abort()

    page.route("**/*", serve)
    page.goto("https://tide.invalid/index.html")
    page.locator("#action").click()
    page.wait_for_function(READY, polling=20)
    assert page.evaluate("document.getAnimations().length") == 1
    page.get_by_role("link").click()
    page.wait_for_url("**/guide.html")
    page.go_back(wait_until="commit")
    state = at_rest(page)
    assert [row[0] for row in state["lifecycle"]] == ["left:true", "hidden", "visible", "restored"], state
    assert all(row[1:] == [0, 0, 0] for row in state["lifecycle"])
    assert "已取消" in page.get_by_role("status").inner_text()
    page.locator("#action").click()
    page.wait_for_function(READY, polling=20)
    page.locator("#receive").click()
    assert "B · 已完成" in page.get_by_role("status").inner_text()
    # Remove a live embedded page before the worker can post its first row.
    detached = page.evaluate("""async () => {
      const frame = document.createElement('iframe');
      frame.src = 'index.html';
      const loaded = new Promise(resolve => frame.onload = resolve);
      document.body.append(frame);
      await loaded;
      const child = frame.contentWindow;
      const state = child.proof;
      child.document.querySelector('#action').click();
      const active = state.jobs;
      frame.remove();
      return {active, state};
    }""")
    assert detached["active"] == 1
    assert detached["state"]["lifecycle"] == [["left:false", 0, 0, 0], ["hidden", 0, 0, 0]]
    page.unroute("**/*", serve)
    return {"cached": state["lifecycle"], "removed": detached}


def layouts(page, work):
    results = {}
    for width, height in SIZES:
        page.set_viewport_size({"width": width, "height": height})
        page.goto((work / "index.html").as_uri())
        page.evaluate("document.fonts.ready")
        metrics = page.evaluate("""() => {
          const box = id => {
            const {x, y, width, height} = document.querySelector(id).getBoundingClientRect();
            return [x, y, width, height];
          };
          const elements = [...document.querySelectorAll("body, body *")];
          return {scrollY, width: innerWidth, action:box('#action'), plot:box('#plot'), request:box('.request'),
            overflow: elements.filter(el => (el.matches('body,main,section,#plot,textarea,button') &&
              el.scrollWidth > el.clientWidth + 1) ||
              el.getBoundingClientRect().right > innerWidth + 1 || el.getBoundingClientRect().left < -1)
              .map(el => el.id || el.tagName),
            inputClip: document.querySelector('textarea').scrollHeight - document.querySelector('textarea').clientHeight};
        }""")
        assert metrics["scrollY"] == 0 and metrics["width"] == width
        assert not metrics["overflow"] and metrics["inputClip"] < 2, metrics
        if width != 320:
            assert metrics["action"][1] + metrics["action"][3] <= height, metrics
        results[width] = metrics
        snap(page, f"{work.name}-{width}")
        page.locator("#action").tap()
        page.wait_for_function(READY, polling=20)
        page.locator("#receive").tap()
        assert "已完成" in page.get_by_role("status").inner_text()
        at_rest(page)
        page.get_by_role("link").tap()
        page.wait_for_url("**/guide.html")
        assert page.title().endswith("文字说明")
        page.get_by_role("link").tap()
        page.wait_for_url("**/index.html")
        assert page.locator("#action").is_enabled()
    return results


def main():
    OUT.mkdir()
    starter = start()
    work = finish(starter)
    bad = counterexample(work)
    records = {"scans": {p.name: scan(p) for p in (starter, work, bad)}}
    with sync_playwright() as api:
        browser = api.chromium.launch(channel="msedge", headless=True, args=["--enable-gpu", "--use-angle=d3d11"],
                                      ignore_default_args=["--disable-back-forward-cache"])
        records["edge"] = browser.version
        page = browser.new_page(offline=True, has_touch=True, viewport={"width": 1280, "height": 800})
        page.set_default_timeout(5000)
        page.add_init_script(WATCH)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        for sample in (starter, work):
            print("Running", sample.name, flush=True)
            records[sample.name] = layouts(page, sample)
            page.set_viewport_size({"width": 1280, "height": 800})
            records[sample.name + "-order"] = order(page, sample)
        records["off"] = order(page, work, "off")
        page.emulate_media(reduced_motion="reduce")
        records["reduce"] = order(page, work, "reduce")
        page.emulate_media(reduced_motion="no-preference")
        faults(page, work)
        interrupt(page, work)
        records["navigation"] = navigation(page, work)
        records["wrong"] = order(page, bad, "wrong")
        assert not errors, errors
        static = browser.new_page(java_script_enabled=False, offline=True)
        static.goto((work / "index.html").as_uri())
        static.get_by_role("link").click()
        assert "已取消" in static.locator("main").inner_text() and not static.locator("button").count()
        browser.close()
    (OUT / "proof.json").write_bytes(json.dumps(records, ensure_ascii=False, indent=2).encode("utf-8"))
    print("Edge", records["edge"], "passed. Evidence in", OUT.name)


if __name__ == "__main__":
    main()
