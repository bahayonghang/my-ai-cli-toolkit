"""Opt-in offline replay for one real scaffold and an optional official npm archive."""

import argparse
import base64
import hashlib
import io
import json
from pathlib import Path
import shutil
import tarfile

from browser_replay import browser_replay, log

NAMES = {"lighthouse": "灯塔", "buoy": "救生圈", "anchor": "船锚", "compass": "罗盘"}
INTEGRITY = "WGIJcwMcOXYH0M5zpqwqtae+rbCq469ZfM697Pt7sEfZQyrDUZyR9H77sxpGPnmB+GMSqR1zcR1HP6ogn+1MGQ=="


def finish(work, target):
    manifest = json.loads((work / "manifest.json").read_text(encoding="utf-8"))
    edition = manifest["id"]
    if edition == "kubai-icons":
        icon, brief = "lighthouse", "灯塔两侧各加一道灯光"
        before, after = "</svg>", '  <path d="M2.5 9h2.25M19.25 9h2.25"/>\n</svg>'
    else:
        assert edition == "icon-set-generator"
        icon, brief = "compass", "罗盘指针改向西北和东南"
        before, after = "M16 8l-2 6-6 2 2-6z", "M8 8l6 2 2 6-6-2z"
    target.mkdir()
    for name in ("index.html", "sheet.css", "README.md", *(f"{key}.svg" for key in NAMES)):
        shutil.copyfile(work / name, target / name)
    path = target / f"{icon}.svg"
    source = path.read_text(encoding="utf-8")
    assert source.count(before) == 1
    path.write_text(source.replace(before, after), encoding="utf-8")
    manifest["parameters"].update(edition=2, change=brief)
    (target / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8",
    )
    return icon


def inspect_sizes(row, theme):
    from PIL import Image, ImageChops

    margins = []
    for size, image in zip((16, 20, 24), row.locator("img").all(), strict=True):
        box = image.bounding_box()
        assert box["width"] == box["height"] == size
        # Fractional grid positions can include an extra pixel in locator screenshots.
        clip = {field: round(value) for field, value in box.items()}
        raster = Image.open(io.BytesIO(row.page.screenshot(clip=clip))).convert("L")
        assert raster.size == (size, size)
        background = Image.new("L", raster.size, raster.getpixel((0, 0)))
        difference = ImageChops.difference(raster, background)
        left, top, right, bottom = difference.point(lambda x: 255 if x > 50 else 0).getbbox()
        edges = (left, top, size - right, size - bottom)
        assert min(edges) >= 1, (theme, size, edges)
        assert abs(left - edges[2]) <= 1 and abs(top - edges[3]) <= 1, edges
        margins.append(edges)
    return margins


def sheet(page, path, output, theme):
    page.goto((path / "index.html").resolve().as_uri())
    metrics = []
    for width in (1280, 1440, 390, 320, 768, 761, 760):
        page.set_viewport_size({"width": width, "height": 800})
        page.evaluate("document.fonts.ready")
        data = page.evaluate("""() => {
          const box = el => el.getBoundingClientRect();
          const rows = [...document.querySelectorAll("label")].map(box);
          return {width: innerWidth, height: innerHeight, scroll: scrollY,
            overflow: document.documentElement.scrollWidth - innerWidth,
            first: [rows[0].top, rows[0].bottom],
            visible: rows.filter(r => r.top >= 0 && r.bottom <= innerHeight).length,
            heightMin: Math.min(...rows.map(r => r.height))};
        }""")
        assert data["scroll"] == data["overflow"] == 0 and data["visible"] == 4, data
        assert data["heightMin"] >= 44, data
        metrics.append(data)
        page.screenshot(path=output / f"{theme}-{width}.png")

    page.set_viewport_size({"width": 1280, "height": 800})
    page.keyboard.press("Tab")
    images = {}
    margins = {}
    for i, (key, name) in enumerate(NAMES.items()):
        chosen = page.get_by_role("radio", name=name)
        assert chosen.is_checked() and chosen.evaluate("el => el === document.activeElement")
        assert page.get_by_role("heading", name=name, exact=True).is_visible()
        row = page.locator("label").nth(i)
        assert row.evaluate("el => getComputedStyle(el).outlineWidth") == "3px"
        margins[key] = inspect_sizes(row, theme)
        enlarged = page.locator("figure:visible img")
        assert enlarged.bounding_box()["width"] == 144
        images[key] = enlarged.screenshot(path=output / f"{theme}-{key}.png")
        assert page.get_by_role("link", name=f"打开{name} SVG").get_attribute("href") == f"{key}.svg"
        page.keyboard.press("ArrowDown")
    assert len(set(images.values())) == 4
    assert page.get_by_role("radio", name="灯塔").is_checked()
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    page.wait_for_url("**/lighthouse.svg")
    page.go_back()
    page.set_viewport_size({"width": 390, "height": 800})
    for key, name in NAMES.items():
        page.get_by_role("radio", name=name).tap()
        assert page.get_by_role("radio", name=name).is_checked()
        assert page.get_by_role("heading", name=name, exact=True).is_visible()
        if key == "compass":
            page.screenshot(path=output / f"{theme}-390-compass.png")
        page.get_by_role("link", name=f"打开{name} SVG").tap()
        page.wait_for_url(f"**/{key}.svg")
        assert page.locator("svg").get_attribute("viewBox") == "0 0 24 24"
        page.locator("svg").screenshot(path=output / f"{theme}-{key}-static.png")
        page.go_back()
        assert page.get_by_role("radio", name=name).is_checked()
    (output / f"{theme}.json").write_text(json.dumps({"views": metrics, "margins": margins}), encoding="utf-8")
    return images


def library_case(archive, target):
    # Read only known files from the locally supplied, pinned release.
    data = archive.read_bytes()
    assert hashlib.sha512(data).digest() == base64.b64decode(INTEGRITY), "Unexpected Kubai archive"
    target.mkdir()
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as package:
        for file in ("LICENSE", "THIRD-PARTY-NOTICES.txt", "svg-line/eye.svg"):
            (target / Path(file).name).write_bytes(package.extractfile("package/" + file).read())
    shutil.copyfile(Path(__file__).parent / "fixtures/visual-effects/233/web.html", target / "index.html")


def compare_actions(page, folder, theme, motion):
    page.goto((folder / "index.html").resolve().as_uri())
    actions = page.get_by_role("button", name="预览", exact=True)
    assert actions.count() == 2 and page.get_by_role("img").count() == 0
    for i, size in enumerate((20, 16)):
        button = actions.nth(i)
        icon = button.locator("img")
        icon.evaluate("img => img.decode()")
        box = icon.bounding_box()
        assert box["width"] == box["height"] == size
        hit = button.bounding_box()
        assert hit["height"] >= 44 and hit["width"] >= 44
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    assert page.locator("article").is_visible()
    assert page.get_by_role("button", pressed=True).count() == 2
    assert actions.first.evaluate("el => el === document.activeElement && el.matches(':focus-visible')")
    page.screenshot(path=folder / f"{theme}-{motion}-on.png")
    page.keyboard.press("Tab")
    page.keyboard.press("Enter")
    assert actions.count() == 1 and page.locator("article").is_visible()
    page.keyboard.press("Enter")
    page.keyboard.press("Tab")
    page.keyboard.press("Space")
    assert page.locator("article").is_hidden()
    assert page.get_by_role("button", pressed=False).count() == 2
    assert actions.last.evaluate("el => el === document.activeElement && el.matches(':focus-visible')")
    page.screenshot(path=folder / f"{theme}-{motion}-off.png")
    page.set_viewport_size({"width": 390, "height": 800})
    actions.last.tap()
    assert page.locator("article").is_visible()
    actions.first.tap()
    assert page.locator("article").is_hidden()
    assert page.evaluate("document.getAnimations().length") == 0


def run(browser, args):
    out = args.evidence
    out.mkdir()
    changed = finish(args.work, out / "final")
    if args.kubai:
        library_case(args.kubai, out / "web")
    for version in ("before", "after"):
        (out / version).mkdir()
    for theme in ("light", "dark"):
        requests = []
        for variant, path in (("before", args.work), ("after", out / "final")):
            page = browser.new_page(offline=True, java_script_enabled=False, has_touch=True,
                                    color_scheme=theme, reduced_motion="reduce")
            page.on("request", lambda r: requests.append(r.url))
            pixels = sheet(page, path, out / variant, theme)
            page.close()
            if variant == "before":
                initial = pixels
            else:
                assert [key for key in NAMES if initial[key] != pixels[key]] == [changed]
        if args.kubai:
            for motion in ("no-preference", "reduce"):
                page = browser.new_page(offline=True, has_touch=True, color_scheme=theme,
                                        reduced_motion=motion, viewport={"width": 1280, "height": 800})
                page.on("request", lambda r: requests.append(r.url))
                compare_actions(page, out / "web", theme, motion)
                page.close()
        assert requests and all(url.startswith("file:") for url in requests)
        log(browser.version, theme, changed, "before and after", "Kubai Web" if args.kubai else "original only")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path)
    parser.add_argument("evidence", type=Path)
    parser.add_argument("--kubai", type=Path)
    args = parser.parse_args()
    with browser_replay("icons-233", channel="msedge") as options:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True, **options)
            try:
                run(browser, args)
            finally:
                browser.close()
