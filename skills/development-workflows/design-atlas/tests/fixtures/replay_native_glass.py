"""Run the local native-glass page in an offline, temporary Chrome profile."""

import argparse
import json
import re
from io import BytesIO
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

FIXTURES = Path(__file__).resolve().parent
PREVIEW = FIXTURES.parents[1] / "assets/reference/native-glass/index.html"


def check_material(page, expected):
    actual = page.locator("html").evaluate("""root => ({
        preference: root.dataset.preference,
        effective: root.dataset.material,
        ground: root.dataset.ground,
        reason: root.dataset.reason || null,
        capture: root.dataset.simulatedCapture === 'true',
    })""")
    assert actual == expected, (actual, expected)
    assert page.locator("[data-set-material][aria-pressed=true]").get_attribute(
        "data-set-material") == expected["preference"]
    assert page.locator("#backdropSelect").input_value() == expected["preference"]
    assert page.locator("#materialStatus").is_visible()
    reason = page.locator("#materialReason").inner_text()
    assert reason and "undefined" not in reason
    locked = expected["reason"] in {"high-contrast", "system-reduce", "app-reduce", "oled"}
    assert page.locator("#backdropSelect").is_disabled() == locked
    assert page.locator("[data-set-material][aria-pressed=true]").is_disabled() == locked
    label = page.locator("#effective").inner_text()
    assert label and label == page.locator("#activeMaterialReadout").inner_text()
    assert page.locator("#preference").inner_text()
    assert page.locator("#backdropSummary").inner_text() == label
    for selector in ("#hyperglassSection", "#resetHyperGlassTopBtn", "#hg_surface", "#hgFreezeSwitch"):
        assert page.locator(selector).is_visible() == expected["capture"], selector
        if selector != "#hyperglassSection":
            assert page.locator(selector).is_enabled() == expected["capture"]
    return (actual["effective"], actual["reason"] or "—", "on" if actual["capture"] else "off",
            "locked" if locked else "open")


def invalid_capabilities(page, inputs):
    for patch, effective, reason in (
        ({"materials": "no-hyperglass"}, "solid", "unsupported"),
        ({"capture_permission": "false"}, "mica", "permission"),
    ):
        host = {**inputs["host"], **patch}
        page.evaluate("args => window.simulateMaterial(args)", {**inputs, "host": host})
        check_material(page, {"preference": "hyperglass", "effective": effective, "reason": reason,
                              "ground": "theme", "capture": False})
        if reason == "permission":
            assert page.locator("#captureState").input_value() == "permission"


def matrix(page):
    for row in json.loads((FIXTURES / "material-decisions.json").read_text(encoding="utf-8")):
        inputs = {key: row[key] for key in ("request", "contract", "host", "settings")}
        if row["id"] == "explicit-hyperglass":
            invalid_capabilities(page, inputs)
        page.evaluate("args => window.simulateMaterial(args)", inputs)
        before = check_material(page, row["expected"])
        page.evaluate("patch => window.restoreMaterial(patch)", row["restore"]["host"])
        after = {k: v for k, v in row["restore"].items() if k != "host"}
        preference = row["expected"]["preference"]
        restored = check_material(page, {"preference": preference, **after})
        print("|", " | ".join([row["id"], preference, *before, *restored]), "|")


def contrast(a, b):
    def luminance(rgb):
        def channel(c):
            v = c / 255
            return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
        return sum(channel(c) * weight for c, weight in zip(rgb, (0.2126, 0.7152, 0.0722)))
    low, high = sorted(map(luminance, [a, b]))
    return (high + 0.05) / (low + 0.05)


def readability(page, out):
    page.locator("#sceneSelect").select_option("texture")
    for theme in ["light", "dark"]:
        page.locator(f'[data-set-theme="{theme}"]').click()
        for preset in page.locator("[data-set-preset]").all():
            preset.click()
            assert preset.get_attribute("aria-pressed") == "true"
        page.locator('[data-set-preset="fluent-blue"]').click()
        for edge in ["Home", "End"]:
            for control in ("hg_frost", "hg_tint", "hg_surface"):
                page.locator("#" + control).press(edge)
            page.locator("#crumbCurrentBtn").press("Tab")
            focus = page.locator("#jumpClosedExpanderBtn:focus-visible")
            assert focus.is_visible()
            page.evaluate("window.scrollTo(0, 0)")
            photo = page.screenshot(path=out / f"{theme}-{edge}.png", animations="disabled")
            image = Image.open(BytesIO(photo)).convert("RGB")
            # Actual outline, edge and adjacent bar pixels at the button's left midpoint.
            box = focus.bounding_box()
            x, y = round(box["x"]), round(box["y"] + box["height"] / 2)
            def at(offset):
                return image.getpixel((x + offset, y))
            ratios = [contrast(at(-3), at(-6)), contrast(at(0), at(-1))]
            selectors = ["#crumbLeafLabel", "#contrastTarget", "#contrastError"]
            elements = [page.locator(selector) for selector in selectors]
            colors = [el.evaluate("el => getComputedStyle(el).color") for el in elements]
            # Sample composited backgrounds without glyph antialiasing.
            mask = page.add_style_tag(content=", ".join(selectors) + " {visibility: hidden}")
            backgrounds = Image.open(BytesIO(page.screenshot())).convert("RGB")
            mask.evaluate("node => node.remove()")
            for el, color in zip(elements, colors):
                rect = el.bounding_box()
                rgb = tuple(map(int, re.findall(r"\d+", color)))
                left, top, width, height = map(round, (rect[k] for k in ("x", "y", "width", "height")))
                area = backgrounds.crop((left, top, left + width, top + height))
                ratios.append(min(contrast(rgb, bg) for _, bg in area.getcolors(area.width * area.height)))
            print(theme, edge, *[round(r, 2) for r in ratios])
            assert min(ratios[:2]) >= 3 and min(ratios[2:]) >= 4.5


def interaction(page, out):
    def snapshot(name):
        page.screenshot(path=out / (name + ".png"), animations="disabled")

    def press(selector, key="Space"):
        page.locator(selector).press(key)

    def state(material, reason=None):
        root = page.locator("html")
        assert root.get_attribute("data-material") == material
        assert root.get_attribute("data-reason") == (reason or "")
        assert page.locator("#hyperglassSection").is_visible() == (material == "hyperglass")
        if material == "solid":
            assert page.evaluate("""() => {
              const shell = getComputedStyle(document.querySelector('.app-shell'));
              return shell.backgroundColor.startsWith('rgb(')
                && !document.querySelector('.backdrop-canvas').getClientRects().length
                && !document.querySelector('.backdrop-tint').getClientRects().length
                && !document.getAnimations().length;
            }"""), reason

    page.locator('[data-set-material="synthetic"]').click()
    state("synthetic")
    snapshot("synthetic")
    page.locator('[data-set-material="hyperglass"]').click()
    state("hyperglass")
    snapshot("advanced")
    press("#hg_surface", "Home")
    page.evaluate("window.scrollTo(0, 0)")
    press("#opaqueToggleBtn")
    state("solid", "app-reduce")
    assert page.locator("#backdropSelect").is_disabled()
    assert page.locator("#backdropSelect").get_attribute("aria-describedby") == "materialStatus"
    assert "应用要求减透明" in page.locator("#materialStatus").inner_text()
    page.locator("#settingsSearch").fill("hg_surface")
    assert page.locator("#searchResults").is_hidden()
    page.locator("#settingsSearch").fill("")
    snapshot("reduced")
    press("#opaqueToggleBtn")
    state("hyperglass")
    assert page.locator("#hg_surface").input_value() == "0"
    snapshot("restored")
    press("#resetHyperGlassTopBtn", "Enter")
    assert page.locator("#hg_surface").input_value() == "50"
    page.locator("#captureState").select_option("failed")
    state("mica", "capture-failed")
    page.locator("#backdropFailure").check()
    state("solid", "backdrop-failed")
    snapshot("both-failed")
    page.locator("#backdropFailure").uncheck()
    page.locator("#captureState").select_option("revoked")
    state("mica", "revoked")
    press("#systemReduce")
    press("#systemReduce")
    state("mica", "revoked")
    page.locator("#captureState").select_option("ok")
    press('[data-set-theme="black"]')
    state("solid", "oled")
    snapshot("oled")
    press("#systemReduce")
    state("solid", "system-reduce")
    press("#highContrast")
    state("solid", "high-contrast")
    snapshot("contrast")
    press("#highContrast")
    press("#systemReduce")
    press('[data-set-theme="light"]')
    state("hyperglass")
    page.locator("#sceneSelect").select_option("unknown")
    state("solid", "unreadable")
    page.locator("#sceneSelect").select_option("normal")
    state("hyperglass")
    page.emulate_media(forced_colors="active")
    page.wait_for_selector('html[data-reason="high-contrast"]')
    state("solid", "high-contrast")
    assert page.locator("#highContrast").is_disabled()
    page.emulate_media(forced_colors="none", reduced_motion="reduce")
    page.wait_for_selector('html[data-material="hyperglass"]')
    state("hyperglass")


def replay(browser, out):
    page = browser.new_page(viewport={"width": 1360, "height": 900}, offline=True)
    page.set_default_timeout(5000)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("request", lambda req: errors.append(req.url) if req.url != PREVIEW.as_uri() else None)
    page.goto(PREVIEW.as_uri())
    initial = page.locator("#activeMaterialReadout").inner_text()
    page.screenshot(path=out / "initial.png")
    print(browser.version, "initial", initial)
    assert initial == "Mica"
    assert "浏览器模拟" in page.locator("header").inner_text()
    assert not page.locator("#hyperglassSection").is_visible()
    interaction(page, out)
    readability(page, out)
    page.emulate_media(reduced_motion="no-preference")
    page.reload()
    matrix(page)
    page.set_viewport_size({"width": 920, "height": 768})
    page.locator('[data-set-material="hyperglass"]').click()
    assert page.locator("header").evaluate("el => el.scrollWidth <= el.clientWidth")
    page.screenshot(path=out / "narrow.png", animations="disabled")
    assert not errors, errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path, help="screenshot directory outside the repository")
    output = parser.parse_args().out
    output.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as pw:
        with pw.chromium.launch(channel="chrome", headless=True) as chrome:
            replay(chrome, output)
