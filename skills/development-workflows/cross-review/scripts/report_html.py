"""Read the generator's Markdown blocks and render a self-contained, escaped HTML view."""
from __future__ import annotations

import re
from dataclasses import dataclass
from html import escape

from evidence import ReviewError
from pack import RUN_ID, finding_prefix, sha256


STYLES = """
:root { color-scheme: light; font-family: system-ui, sans-serif; color: #202d31; background: #fafaf7; }
* { box-sizing: border-box; }
body { margin: 0; line-height: 1.6; overflow-wrap: anywhere; }
.wrap { max-width: 76rem; margin: auto; padding: 2.5rem clamp(1rem, 4vw, 4rem); }
h1, h2, h3, nav strong { line-height: 1.35; }
h1 { margin: 0 0 1.75rem; font-size: clamp(1.7rem, 4vw, 2.6rem); }
h2 { border-top: 1px solid #bac7c6; padding-top: 1rem; margin: 2rem 0 .75rem; }
h3 { margin: 1.5rem 0 .5rem; font-size: 1.05rem; }
.layout { display: grid; grid-template-columns: minmax(12rem, 16rem) minmax(0, 1fr); gap: 2.5rem; }
nav { position: sticky; top: 1rem; align-self: start; max-height: calc(100vh - 2rem); overflow: auto;
      background: #edf2ef; border-radius: .5rem; padding: 1rem; }
nav ul { list-style: none; padding: 0; margin: .4rem 0 0; }
nav a { display: block; padding: .25rem .45rem; }
nav .sub { padding-left: 1.15rem; font-size: .92rem; }
main { min-width: 0; }
main ul { padding-inline-start: 1.35rem; margin: .5rem 0; }
li, p, h3 { white-space: pre-wrap; }
p { margin: .5rem 0; }
a { color: #075c60; text-underline-offset: .18em; }
:focus-visible, :target { outline: 2px solid #007177; outline-offset: 2px; }
[id] { scroll-margin-top: 1rem; }
.severity { font: bold .85em ui-monospace, monospace; color: #744314; background: #fbefd8;
            padding: .15em .35em; border-radius: .2em; }
.skip { position: absolute; left: .5rem; top: -10rem; }
.skip:focus { top: .5rem; background: white; }
@media (max-width: 48rem) {
  .wrap { padding: 1.25rem 1rem; }
  .layout { display: block; }
  nav { position: static; max-height: none; margin-bottom: 1.5rem; }
}
"""
SECTIONS = {"交叉对照": "cross-reference", "覆盖与限制": "coverage", "复核记录": "review-notes"}
REVIEWER = re.compile(r"评审者 `([a-z0-9:_-]+)`")
FINDING = re.compile(r"([a-z0-9_-]+-\d{3,}) \[(P[0-3])\] `(.*)`", re.S)
FINDING_ID = re.compile(r"(?<![a-zA-Z0-9_-])[a-z][a-z0-9_-]*-\d{3,}(?![a-zA-Z0-9_-])")
PAIR_LINK = re.compile(r"\[离线 HTML\]\((" + RUN_ID.pattern + r"(?:\.\d+)?\.html)\)")
LEGACY_MULTILINE = re.compile(r"<!-- cross-review lines: (\d{1,10}) -->")


def markdown_lines(lines):
    """Keep raw multiline values readable without letting them create Markdown sections."""
    blocks = []
    for line in lines:
        line = line.replace("\r\n", "\n").replace("\r", "\n")
        if "\n" in line:
            longest = max((len(run) for run in re.findall(r"~+", line)), default=0)
            fence = "~" * max(3, longest + 1)
            blocks.extend((fence, line, fence))
        else:
            blocks.append(line)
    return "\n".join(blocks)


@dataclass
class ReportSource:
    title: str
    page_name: str
    blocks: list
    notes: str
    signature: str


def read_report(markdown):
    lines = markdown.split("\n")
    link = PAIR_LINK.fullmatch(lines[2]) if len(lines) >= 4 else None
    if not link or not lines[0].startswith("# Cross Review 代码审查 · "):
        raise ReviewError("请选择含离线 HTML 链接的 Cross Review Markdown 报告。")
    blocks = []
    i = 3
    while i < len(lines):
        line = lines[i]
        if line == "## 复核记录":
            digest = sha256("\n".join(lines[:i]))
            signature = f"<!doctype html>\n<!-- cross-review {digest} -->\n"
            return ReportSource(lines[0][2:], link[1], blocks, "\n".join(lines[i + 1:]).strip("\n"), signature)
        i += 1
        marker = LEGACY_MULTILINE.fullmatch(line)
        if re.fullmatch(r"~{3,}", line):
            try:
                end = lines.index(line, i)
            except ValueError:
                raise ReviewError("报告的多行字段不完整。") from None
            line = "\n".join(lines[i:end])
            i = end + 1
        elif marker:
            count = int(marker[1])
            if count < 2 or i + count > len(lines):
                raise ReviewError("报告的多行字段不完整。")
            line = "\n".join(lines[i:i + count])
            i += count
        if line:
            blocks.append(line)
    raise ReviewError("报告中缺少复核记录。")


def link_findings(text, findings):
    parts = []
    start = 0
    for match in FINDING_ID.finditer(text):
        ident = match.group()
        if ident in findings:
            parts.extend((escape(text[start:match.start()]), f'<a href="#{ident}">{ident}</a>'))
            start = match.end()
    parts.append(escape(text[start:]))
    return "".join(parts)


def render_html(report):
    title = escape(report.title)
    content, index = [], []
    findings = set()
    in_list = False
    cross = False
    for block in report.blocks:
        bullet = block.startswith("- ")
        if bullet != in_list:
            content.append("<ul>" if bullet else "</ul>")
            in_list = bullet
        if bullet:
            value = link_findings(block[2:], findings) if cross else escape(block[2:])
            content.append(f"<li>{value}</li>")
        elif block.startswith(("## ", "### ")):
            hashes, label = block.split(" ", 1)
            level = len(hashes)
            anchor = SECTIONS.get(label)
            text = escape(label)
            nav_text = text
            reviewer = REVIEWER.fullmatch(label)
            finding = FINDING.fullmatch(label)
            if reviewer:
                key = reviewer[1]
                anchor = "reviewer-" + finding_prefix(key)
                text = "评审者 " + key
                nav_text = key
            elif finding:
                anchor, severity, location = finding.groups()
                findings.add(anchor)
                nav_text = f"{anchor} [{severity}]"
                text = f'{anchor} <span class="severity">[{severity}]</span> {escape(location)}'
            if level == 2:
                cross = anchor == "cross-reference"
            attrs = ""
            if anchor:
                attrs = f' id="{anchor}" tabindex="-1"'
                indent = ' class="sub"' if finding else ""
                index.append(f'<li><a{indent} href="#{anchor}">{nav_text}</a></li>')
            content.append(f"<h{level}{attrs}>{text}</h{level}>")
        else:
            content.append(f"<p>{escape(block)}</p>")
    if in_list:
        content.append("</ul>")
    index.append('<li><a href="#review-notes">复核记录</a></li>')
    content.append('<h2 id="review-notes" tabindex="-1">复核记录</h2>')
    content.append(f"<p>{link_findings(report.notes, findings)}</p>")
    return f"""{report.signature}<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><style>{STYLES}</style></head>
<body><a class="skip" href="#report">跳到报告正文</a><div class="wrap"><h1>{title}</h1>
<div class="layout"><nav aria-label="报告目录"><strong>报告目录</strong><ul>
{''.join(index)}</ul></nav><main id="report" tabindex="-1">
{chr(10).join(content)}
</main></div></div></body></html>
"""
