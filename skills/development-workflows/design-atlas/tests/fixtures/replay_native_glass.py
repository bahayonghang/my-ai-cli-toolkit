"""Run the local native-glass page in an offline, temporary Chrome profile."""

import argparse
import json
import re
from io import BytesIO
from itertools import product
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
    mica = expected["effective"] in {"mica", "mica_alt"}
    for selector in ("#micaReveal", "#micaWash", "#resetMica"):
        assert page.locator(selector).is_visible() == mica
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


def rgb(value):
    return tuple(map(int, re.findall(r"\d+", value)))


def text_ratios(page, roles):
    selectors = ", ".join(roles.values())
    backgrounds = Image.open(BytesIO(page.screenshot(
        animations="disabled",
        style=selectors + " { -webkit-text-fill-color: transparent !important }"))).convert("RGB")
    ratios = {}
    for role, selector in roles.items():
        element = page.locator(selector).first
        color = rgb(element.evaluate("el => getComputedStyle(el).color"))
        left, top, width, height = map(round, element.bounding_box().values())
        assert 0 <= top < top + height <= backgrounds.height
        patch = backgrounds.crop((left, top, left + width, top + height))
        ratios[role] = min(contrast(color, bg) for _, bg in patch.getcolors(width * height))
    return ratios


def mica_nested_cards(page, out):
    page.reload()
    page.locator('[data-set-theme="dark"]').press("Space")
    page.locator("#sceneSelect").select_option("white")
    for material in ("mica", "mica_alt"):
        page.locator(f'[data-set-material="{material}"]').press("Space")
        page.locator("#micaReveal").press("End")
        page.locator("#micaWash").press("Home")
        ratios = {}
        for name, selector in (("expander", "#expander-backdrop .expander-toggle"),
                               ("setup", ".onboarding-step")):
            if name == "setup":
                page.locator('[data-pane="home"]').press("Space")
            target = page.locator(selector).first
            target.scroll_into_view_if_needed()
            label = selector + " .row-desc"
            ratios.update(text_ratios(page, {name: label}))
            target.hover()
            page.screenshot(path=out / f"{material}-{name}-hover.png", animations="disabled")
            ratios.update(text_ratios(page, {name + "-hover": label}))
            page.mouse.move(0, 0)
        print(material, "dark white 100/0", {k: round(v, 3) for k, v in ratios.items()})
        assert min(ratios.values()) >= 4.5, ratios
        page.locator('[data-pane="appearance"]').press("Space")


def layer_samples(page, image=None):
    # Same empty areas: title strip centre and top insets above navigation and copy.
    points = page.evaluate("""() => ['.chrome-tabs', '.settings-rail', '.settings-detail'].map(
      (selector, i) => {
        const {x, y, width, height} = document.querySelector(selector).getBoundingClientRect();
        return [Math.floor(x + width / 2), Math.floor(y + (i ? 6 : height / 2))];
      })""")
    if image is None:
        image = Image.open(BytesIO(page.screenshot())).convert("RGB")
    return [image.getpixel(tuple(point)) for point in points]


def mica_layers(theme, scene, samples):
    covered, exposed, protected, sealed = samples
    assert exposed[0] == protected[0] and covered[0] == sealed[0], samples
    # Fully protected surfaces no longer transmit the root.
    assert sealed[1:] == protected[1:], samples
    # On a matching wallpaper even a large change can round to the same pixel.
    if scene == ("white" if theme == "light" else "black"):
        return
    sign = 1 if theme == "light" else -1
    assert all(sign * (sum(a) - sum(b)) > 0 for a, b in zip(covered, exposed)), samples
    assert all(sign * (sum(a) - sum(b)) > 0 for a, b in zip(protected[1:], exposed[1:])), samples


def mica_reset(page, out):
    def material(name):
        page.locator(f'[data-set-material="{name}"]').press("Space")
        assert page.locator("#backdropSelect").input_value() == name

    reveal = page.get_by_role("slider", name="底材显露度")
    wash = page.get_by_role("slider", name="表面保护度")
    reset = page.get_by_role("button", name="重置 Mica 调节")

    def values():
        return reveal.input_value(), wash.input_value()

    # Compare reset to defaults observed before making any overrides.
    page.reload()
    defaults = values()
    page.locator('[data-set-theme="dark"]').press("Space")
    material("mica_alt")
    target = values()
    assert target != defaults
    others = {}
    for choice in ["acrylic", "synthetic", "solid", "hyperglass"]:
        material(choice)
        others[choice] = layer_samples(page)
    material("mica")
    reveal.press("End")
    wash.press("Home")
    wash.press("ArrowRight")
    for choice, samples in others.items():
        material(choice)
        assert reveal.is_hidden() and wash.is_hidden() and reset.is_hidden()
        assert layer_samples(page) == samples, choice
    page.locator("#hg_surface").press("Home")
    material("mica_alt")
    assert values() == ("100", "1")
    assert reset.is_visible()
    reset.press("Enter")
    assert values() == target
    assert page.locator("#themeSelect").input_value() == "dark"
    assert page.locator("#backdropSelect").input_value() == "mica_alt"
    assert page.locator("#hg_surface").input_value() == "0"
    page.screenshot(path=out / "mica-reset.png")
    reveal.press("Home")
    wash.press("End")
    page.reload()
    assert values() == defaults


def mica_contrast(page, out, name):
    page.locator("#jumpClosedExpanderBtn").press("Tab")
    search = page.locator("#settingsSearch:focus-visible")
    assert search.is_visible()
    search.fill("查找未归档文件")
    search.press("Control+a")
    assert search.evaluate("el => el.selectionStart === 0 && el.selectionEnd === el.value.length")
    page.evaluate("window.scrollTo(0, 0)")
    photo = Image.open(BytesIO(page.screenshot(path=out / (name + ".png")))).convert("RGB")
    x, y, w, h = map(round, search.bounding_box().values())

    # Full straight sections of both vertical edges, excluding corner antialiasing.
    ratios = {}
    for kind, offset, neighbors in [("focus", -3, [-5, -1]), ("edge", 0, [-1, 1])]:
        samples = []
        for side, inward in [(x, 1), (x + w - 1, -1)]:
            for row in range(y + 8, y + h - 8):
                line = [photo.getpixel((side + d * inward, row)) for d in [offset, *neighbors]]
                samples.extend(contrast(line[0], other) for other in line[1:])
        ratios[kind] = min(samples)

    selected = search.evaluate("el => getComputedStyle(el, '::selection').color")
    # Interior of the selected string, away from the icon and the clear affordance.
    highlight = photo.crop((x + 36, y + 11, x + 104, y + 21))
    _, backing = max(highlight.getcolors(highlight.width * highlight.height))
    assert backing != photo.getpixel((x + w - 28, y + 16))
    ratios["selection"] = contrast(rgb(selected), backing)

    roles = {
        "title": ".shell-title", "tab": ".tab-pill[aria-selected=false]",
        "nav": ".nav-item[aria-current=page] .nav-text", "heading": ".detail-heading",
        "body": "#setting-theme .row-title",
        "secondary": ".detail-lead", "note": "#setting-theme .row-desc",
        "bar": "#contrastTarget",
    }
    ratios.update(text_ratios(page, roles))
    assert min(ratios["focus"], ratios["edge"]) >= 3, (name, ratios)
    assert all(value >= 4.5 for key, value in ratios.items() if key not in ("focus", "edge")), (name, ratios)
    return photo, {key: round(value, 3) for key, value in ratios.items()}


def mica_effects(page, inputs):
    actual = page.evaluate("""() => {
      const nodes = q => Array.from(document.querySelectorAll(q));
      const layers = nodes('.app-shell, .settings-rail, .settings-detail');
      const fixed = nodes('.backdrop-scene, [aria-current=page] .row-icon, .detail-lead, .shell-title');
      return {
        readouts: nodes('#micaControls output').map(el => Number(el.value)),
        percent: nodes('#micaControls p span').map(el => parseFloat(el.textContent)),
        paints: layers.map(el => getComputedStyle(el).backgroundColor),
        fixed: [...layers, ...fixed].map(el => {
          const {color, opacity, filter} = getComputedStyle(el);
          return [el.getBoundingClientRect(), color, opacity, filter];
        })
      };
    }""")
    assert actual["readouts"] == inputs
    for percent, paint in zip(actual["percent"], actual["paints"], strict=True):
        alpha = float(paint.split(" / ")[1][:-1]) if " / " in paint else 1
        assert abs(percent - alpha * 100) < 0.1, (percent, paint)
    return actual


def mica_matrix(page, out):
    reveal = page.get_by_role("slider", name="底材显露度")
    wash = page.get_by_role("slider", name="表面保护度")
    # One keyboard operation per transition. The other value must stay put.
    steps = [(reveal, "Home", [0, 0]), (reveal, "End", [100, 0]),
             (wash, "End", [100, 100]), (reveal, "Home", [0, 100])]
    records = []
    for theme, material, scene in product(("light", "dark"), ("mica", "mica_alt"),
                                           ("black", "white", "texture")):
        page.locator(f'[data-set-theme="{theme}"]').press("Space")
        page.locator(f'[data-set-material="{material}"]').press("Space")
        page.locator("#sceneSelect").select_option(scene)
        samples = []
        wash.press("Home")
        for axis, key, inputs in steps:
            axis.press(key)
            assert [int(reveal.input_value()), int(wash.input_value())] == inputs
            name = f"{material}-{theme}-{scene}-{inputs[0]}-{inputs[1]}"
            photo, ratios = mica_contrast(page, out, name)
            actual = mica_effects(page, inputs)
            fixed = actual.pop("fixed")
            if not samples:
                baseline = fixed
            assert fixed == baseline, name
            samples.append(layer_samples(page, photo))
            if scene == "texture" and inputs == [100, 0]:
                # Busy wallpaper should still vary after the fixed material filter.
                x, y, w, h = map(round, page.locator(".chrome-tabs").bounding_box().values())
                strip = photo.crop((x + w // 2, y + 8, x + w - 100, y + h - 8))
                low, high = strip.convert("L").getextrema()
                assert high - low >= 10, (low, high)
            records.append(dict(file=name + ".png", theme=theme, material=material, scene=scene,
                                inputs=inputs, **actual, samples=samples[-1], ratios=ratios))
        mica_layers(theme, scene, samples)
    (out / "mica.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
    print("Mica", len(records), "samples", {key: min(r["ratios"][key] for r in records) for key in ratios})


def mica_recovery(page, out):
    page.reload()
    page.locator('[data-set-material="mica_alt"]').press("Space")
    page.locator("#micaReveal").press("End")
    page.locator("#micaWash").press("Home")
    root = page.locator("html")
    scene = page.locator("#sceneSelect")

    def state(reason="", focus=None):
        assert root.get_attribute("data-preference") == "mica_alt"
        assert root.get_attribute("data-reason") == reason
        assert root.get_attribute("data-material") == ("solid" if reason else "mica_alt")
        assert page.locator("#materialReason").inner_text()
        if focus:
            assert page.locator(focus + ":focus-visible").is_visible(), (reason, focus)
        for selector in ("#micaReveal", "#micaWash", "#resetMica"):
            assert page.locator(selector).is_visible() == (not reason)
        if not reason:
            assert page.locator("#micaReveal").input_value() == "100"
            assert page.locator("#micaWash").input_value() == "0"

    def invariant(reason):
        # Compare the whole stable upper shell, not the changed wallpaper picker.
        images = []
        for wallpaper in ("black", "white"):
            scene.select_option(wallpaper)
            state(reason)
            box = page.locator(".app-shell").bounding_box()
            images.append(page.screenshot(clip={**box, "height": 360},
                                          path=out / f"solid-{reason}-{wallpaper}.png"))
        assert images[0] == images[1], reason

    page.emulate_media(forced_colors="active")
    page.wait_for_selector('html[data-reason="high-contrast"]')
    state("high-contrast", "#materialStatus")
    page.emulate_media(forced_colors="none")
    page.wait_for_selector('html[data-material="mica_alt"]')
    state("", "#materialStatus")

    app, system = "#opaqueToggleBtn", "#systemReduce"
    for first, second, remaining in [(app, system, "system-reduce"), (system, app, "app-reduce")]:
        page.locator(first).press("Space")
        state("app-reduce" if first == app else "system-reduce", first)
        page.locator(second).press("Space")
        state("system-reduce", second)
        page.locator(first).press("Space")
        state(remaining, first)
        invariant(remaining)
        scene.select_option("texture")
        print("solid", remaining, mica_contrast(page, out, "solid-" + remaining)[1])
        page.locator(second).press("Space")
        state("", second)
        print("restored", remaining, mica_contrast(page, out, "restored-" + remaining)[1])

    for switch, reason, release in [
        ("#highContrast", "high-contrast", "#highContrast"),
        ('[data-set-theme="black"]', "oled", '[data-set-theme="light"]'),
        ("#backdropFailure", "backdrop-failed", "#backdropFailure"),
    ]:
        page.locator(switch).press("Space")
        state(reason, switch)
        invariant(reason)
        page.locator(release).press("Space")
        state("", release)

    scene.select_option("unknown")
    state("unreadable")
    scene.select_option("normal")
    state()

    rows = json.loads((FIXTURES / "material-decisions.json").read_text(encoding="utf-8"))
    row = next(row for row in rows if row["id"] == "windows-mica-alt")
    inputs = {key: row[key] for key in ("request", "contract", "host", "settings")}
    page.locator("#resetMica").press("Shift+Tab")
    host = {**inputs["host"], "materials": []}
    page.evaluate("args => window.simulateMaterial(args)", {**inputs, "host": host})
    state("unsupported", "#materialStatus")
    page.locator(app).press("Space")
    state("app-reduce", app)
    page.locator(app).press("Space")
    state("unsupported", app)
    invariant("unsupported")
    page.evaluate("args => window.restoreMaterial(args)", inputs["host"])
    state()


def opaque_menu(page, out):
    search = page.locator("#settingsSearch")
    menu = page.get_by_role("listbox", name="设置搜索结果")
    for theme in ("light", "dark"):
        page.locator(f'[data-set-theme="{theme}"]').press("Space")
        search.fill("text_size")
        icon = page.locator(".search-icon").bounding_box()
        assert icon["y"] + icon["height"] <= menu.bounding_box()["y"]
        samples = []
        for scene in ("white", "black"):
            page.locator("#sceneSelect").select_option(scene)
            assert menu.get_by_role("option").first.is_visible()
            x, y, w, h = map(round, menu.bounding_box().values())
            frame = page.screenshot(path=out / f"menu-{theme}-{scene}.png")
            samples.append(Image.open(BytesIO(frame)).crop((x + 6, y + 6, x + w - 6, y + h - 6)))
        assert samples[0] == samples[1], theme
        assert menu.evaluate("el => getComputedStyle(el).backgroundColor.startsWith('rgb(')")
        search.press("Escape")
        assert menu.is_hidden()


def mica_tracks(page, out):
    for theme in ("light", "dark"):
        page.locator(f'[data-set-theme="{theme}"]').press("Space")
        slider = page.get_by_role("slider", name="底材显露度")
        slider.press("Home")
        x, y, w, h = map(round, slider.bounding_box().values())
        image = Image.open(BytesIO(page.screenshot(path=out / f"track-{theme}.png")))
        column = [image.getpixel((x + w // 2, row)) for row in range(y, y + h)]
        background = column[1]
        track = min(contrast(column[row], background) for row in (h // 2 - 1, h // 2))
        focus = contrast(image.getpixel((x + w // 2, y - 3)), background)
        assert min(track, focus) >= 3

        # Unselected tabs sit directly on the exposed root. Check for a clipped ring.
        page.locator("#sceneSelect").select_option("black" if theme == "light" else "white")
        slider.press("End")
        page.locator("#resetMica").press("Tab")
        page.keyboard.press("Tab")
        tab = page.locator('[role="tab"][aria-selected="false"]:focus-visible')
        x, y, w, _ = map(round, tab.bounding_box().values())
        frame = Image.open(BytesIO(page.screenshot(path=out / f"tab-{theme}.png")))
        backing = frame.getpixel((x + w // 2, y + 3))
        ring = min(max(contrast(frame.getpixel((col, row)), backing) for row in range(y - 4, y + 2))
                   for col in range(x + 10, x + w - 10))
        print(theme, "range", round(track, 2), "focus", round(focus, 2), "tab focus", round(ring, 2))
        assert ring >= 3
        tab.hover()
        hover = Image.open(BytesIO(page.screenshot(path=out / f"tab-hover-{theme}.png")))
        ink = rgb(tab.evaluate("el => getComputedStyle(el).color"))
        hover_ratio = contrast(hover.getpixel((x + 8, y + 12)), ink)
        assert hover_ratio >= 4.5, (theme, hover_ratio)
        print(theme, "hover", round(hover_ratio, 2))
        page.mouse.move(0, 0)


def mica_widths(page, out):
    page.reload()
    for width in (320, 375, 760, 761, 920, 1280):
        page.set_viewport_size({"width": width, "height": 640 if width < 760 else 800})
        page.evaluate("window.scrollTo(0, 0)")
        page.locator("#sceneSelect").press("Tab")
        for name in ("底材显露度", "表面保护度", "重置 Mica 调节"):
            focus = page.locator(":focus-visible")
            assert name in focus.aria_snapshot()
            assert focus.evaluate("""el => {
                const {left, right, top, bottom} = el.getBoundingClientRect();
                return left >= 4 && right <= innerWidth - 4 && top >= 4 && bottom <= innerHeight - 4;
            }"""), (name, width)
            if name == "表面保护度":
                page.screenshot(path=out / f"mica-{width}.png", full_page=True)
            page.keyboard.press("Tab")
        assert page.locator("header").evaluate("""header =>
          [header, ...header.querySelectorAll('#materialStatus, #micaControls, label, button, input, select')]
            .filter(el => el.getClientRects().length)
            .every(el => el.getBoundingClientRect().right <= innerWidth && el.scrollWidth <= el.clientWidth)
        """), width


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
                ink = rgb(color)
                left, top, width, height = map(round, (rect[k] for k in ("x", "y", "width", "height")))
                area = backgrounds.crop((left, top, left + width, top + height))
                ratios.append(min(contrast(ink, bg) for _, bg in area.getcolors(area.width * area.height)))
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
    mica_reset(page, out)
    mica_matrix(page, out)
    mica_recovery(page, out)
    opaque_menu(page, out)
    mica_tracks(page, out)
    mica_nested_cards(page, out)
    mica_widths(page, out)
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
