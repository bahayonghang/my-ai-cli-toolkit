"""Original, deliberately wide diagnostic glyphs. MIT, same terms as this project."""
from contextlib import contextmanager
from functools import cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from random import sample
import re
from threading import Event, Thread

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

DEMO = Path(__file__).resolve().parents[1] / "assets/reference/font-loading"
# Seven rows, five bits per row. No input font, system file or external service.
ROWS = {
    "1": [4, 12, 4, 4, 4, 4, 14], ":": [0, 4, 4, 0, 4, 4, 0], " ": [],
    "E": [31, 16, 16, 30, 16, 16, 31], "A": [14, 17, 17, 31, 17, 17, 17],
    "S": [15, 16, 16, 14, 1, 1, 30], "T": [31, 4, 4, 4, 4, 4, 4],
    "中": [4, 31, 21, 21, 31, 4, 4],
}


@cache
def woff2(name, text):
    glyphs = {".notdef": TTGlyphPen(None).glyph()}
    cmap = {}
    for char in text:
        pen = TTGlyphPen(None)
        for row, bits in enumerate(ROWS[char]):
            for col in range(5):
                if bits & (16 >> col):
                    x, y = 80 + col * 100, 600 - row * 100
                    pen.moveTo((x, y))
                    pen.lineTo((x, y + 100))
                    pen.lineTo((x + 100, y + 100))
                    pen.lineTo((x + 100, y))
                    pen.closePath()
        cmap[ord(char)] = f"uni{ord(char):04X}"
        glyphs[cmap[ord(char)]] = pen.glyph()
    builder = FontBuilder(1000, isTTF=True)
    builder.setupGlyphOrder(list(glyphs))
    builder.setupCharacterMap(cmap)
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics({key: (660, getattr(glyph, "xMin", 0))
                                    for key, glyph in glyphs.items()})
    builder.setupHorizontalHeader(ascent=800, descent=-200)
    builder.setupNameTable({"familyName": name, "styleName": "Regular", "psName": name})
    builder.setupOS2(sTypoAscender=800, sTypoDescender=-200, usWinAscent=800, usWinDescent=200)
    builder.setupPost()
    builder.font["head"].created = builder.font["head"].modified = 3800000000
    builder.font.recalcTimestamp = False
    builder.font.flavor = "woff2"
    data = BytesIO()
    builder.save(data)
    return data.getvalue()


def document(variant):
    html = (DEMO / "index.html").read_text("utf-8")
    html = html.replace('<html lang="en">', '<html lang="en" data-live>')
    html = re.sub(r'<p id="mode">.*?</p>', '<p id="mode">Local HTTP replay</p>', html)
    html = re.sub(r"<form>.*?</form>", "", html, flags=re.S)
    html = re.sub(r"<p>Compare .*?</p>", "", html)
    if variant == "zh":
        html = (html.replace('html lang="en"', 'html lang="zh"')
                .replace("Did the button move?", "按钮移动了吗？")
                .replace("Local HTTP replay", "本地 HTTP 回放")
                .replace("Language · Chinese", "语言 · 简体")
                .replace('id="mark"></span>', 'id="mark"></span>文')
                .replace("Language preview only. The booking stays in English.", "仅预览语言选项。")
                .replace("Platform 11", "11 号站台"))
    else:
        html = html.replace('id="stop" lang="zh">站', 'id="stop" lang="en">Stop')
    if variant in {"en-han", "en-system", "zh"}:
        html = html.replace('id="mark">', 'id="mark">中')
    switcher = "system-ui" if variant == "en-system" else "Han"
    if variant == "en-reserve":
        html = html.replace('id="slot"', 'id="slot" class="reserved"')
    first = "bad.woff2" if variant in {"en-failed", "en-retry"} else "time.woff2"
    sources = f"url({first})"
    if variant == "en-retry":
        sources += ", url(time.woff2)"
    css = f"""
    <link rel="preload" href="{first}" as="font" type="font/woff2" crossorigin>
    <style>
    @font-face {{ font-family: Clock; src: {sources}; font-display: swap;
        unicode-range: U+20,U+31,U+3A,U+41,U+45,U+53-54 }}
    #departure {{ font-family: Clock, Arial, sans-serif }}
    @font-face {{ font-family: Han; src: url(han.woff2); font-display: swap; unicode-range: U+4E2D }}
    #mark {{ font-family: {switcher}, sans-serif }}
    #stop {{ font-family: Han, Arial, sans-serif }}
    </style>"""
    return html.replace("<!-- Web font replay -->", css).encode()


@contextmanager
def serve(variant):
    gate = Event()
    files = {
        "/": ("text/html; charset=utf-8", document(variant)),
        "/demo.css": ("text/css", (DEMO / "demo.css").read_bytes()),
        "/demo.js": ("text/javascript", (DEMO / "demo.js").read_bytes()),
        "/time.woff2": ("font/woff2", woff2("AtlasClock", "1: EAST")),
        "/han.woff2": ("font/woff2", woff2("AtlasHan", "中")),
        "/bad.woff2": ("font/woff2", b"deliberately invalid WOFF2"),
    }
    sent = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in files:
                self.send_error(404)
                return
            mime, body = files[self.path]
            if mime == "font/woff2" and not gate.wait(20):
                self.send_error(504)
                return
            header = (f"HTTP/1.0 200 OK\r\nContent-Type: {mime}\r\nContent-Length: {len(body)}\r\n"
                      "Cache-Control: no-store\r\nConnection: close\r\n\r\n").encode()
            if mime == "font/woff2":
                sent.append((self.path, len(header) + len(body)))
            self.wfile.write(header + body)

        def log_message(self, *args):
            pass

    # Port 0 can return a browser-blocked low port on Windows.
    for port in sample(range(49152, 65536), 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    else:
        raise OSError("No available loopback port for font replay")
    with server:
        thread = Thread(target=server.serve_forever, args=(.05,))
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/", gate, sent
        finally:
            gate.set()
            server.shutdown()
            thread.join()
