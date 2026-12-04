"""Status rules, Markdown rendering and paired report publication."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from itertools import count
import json
import os
from os.path import lexists

from backends import INTERNAL
from backends.base import SOURCE_LABELS
from evidence import ReviewError
from pack import finding_prefix, report_folder, write_bytes
from report_html import markdown_lines, read_report, render_html
from validation import unlocated_note

HEADINGS = {"complete": "已完成", "partial": "部分完成", "failed": "失败", "empty": "范围为空"}
OUTPUT_LABELS = {"native-schema": "原生 JSON Schema", "prompt-constrained": "提示约束 JSON（schema 内嵌在提示中，结果经严格提取与共享校验）",
                 "internal-submit": "内部提交（stdin JSON，经共享校验）"}
ROLE_LABELS = {"host": "宿主自身", "subagent": "子代理"}
PUBLICATION_LOCK = ".cross-review.lock"


def reviewer_status(total, outcomes):
    valid = [outcome for outcome in outcomes.values() if outcome.get("status") == "valid"]
    if not valid:
        return "failed"
    if len(valid) == total and not any(outcome["unlocated"] for outcome in valid):
        return "complete"
    return "partial"


def overall_status(pack, statuses):
    if pack["batches"] == 0:
        return "partial" if pack["skipped"] else "empty"
    values = list(statuses.values())
    if values and all(value == "complete" for value in values) and not pack["skipped"]:
        return "complete"
    if values and all(value == "failed" for value in values):
        return "failed"
    return "partial"


def describe(value, adapter=None):
    """Render a requested/applied/source triple for model or effort."""
    if not value:
        return "未记录"
    source = SOURCE_LABELS.get(value.get("source"), value.get("source"))
    applied = f"`{value['applied']}`" if value.get("applied") else "未施加（沿用 CLI 自身默认）"
    if value.get("source") == "skill-default" and adapter is not None:
        refs = "；".join(item["url"] for item in adapter.record["defaults"].get("sources", []))
        source += f"，检索 {value.get('retrieved')}" + (f"，依据 {refs}" if refs else "")
    requested = f"`{value['requested']}`" if value.get("requested") else "未指定"
    text = f"实际施加 {applied}（来源：{source}）；请求 {requested}"
    if value.get("note"):
        text += f"；{value['note']}"
    return text


def describe_internal(entry, outcomes, kind):
    """Requested roster value against what each submit recorded (host model is recorded as is)."""
    requested = entry.get(kind)
    wanted = f"请求 `{requested}`" if requested else "请求 未指定"
    groups = {}
    for number, outcome in sorted(outcomes.items()):
        record = outcome.get("submitted") or {}
        groups.setdefault((record.get(kind), record.get("by", "host")), []).append(number)
    if not groups:
        return f"未提交任何批次，无实际值；{wanted}"
    parts = []
    for (value, by), numbers in groups.items():
        where = "全部已提交批次" if len(groups) == 1 else "批次 " + "、".join(map(str, numbers))
        if value:
            shown = f"`{value}`"
        else:
            shown = "子代理未能指定或未报告" if by == "subagent" else "未记录（宿主未报告）"
        parts.append(f"{where}：{shown}（{ROLE_LABELS.get(by, by)}）")
    text = "实际（submit 记录）" + "；".join(parts) + f"；{wanted}"
    missed = {by for value, by in groups if value != requested} if requested else set()
    if missed:
        reasons = [reason for by, reason in (("host", "宿主自身的值无法按名单更换"),
                                             ("subagent", "宿主无法为子代理指定或子代理未报告"))
                   if by in missed]
        text += f"；未按请求施加（{'；'.join(reasons)}），按实际记录"
    return text


def internal_lines(entry, outcomes, status, valid, total):
    hosts = sorted({(o.get("submitted") or {}).get("host") for o in outcomes.values()} - {None})
    reason = ""
    if status == "failed":
        reason = "；原因：未提交" if not outcomes else "；原因：已提交批次均未通过校验"
    return [f"- 宿主：{'、'.join(hosts) if hosts else '未记录（submit 未带 --host）'}",
            f"- 状态：{status}（{HEADINGS[status]}{reason}）",
            f"- 已提交批次：{len(outcomes)} / {total}",
            f"- 完成批次：{valid} / {total}",
            f"- model：{describe_internal(entry, outcomes, 'model')}",
            f"- effort：{describe_internal(entry, outcomes, 'effort')}",
            "- 服务商：unknown（来源：无法核实；证据由宿主会话处理，本技能不调用外部 CLI）",
            f"- 结构化输出：{OUTPUT_LABELS['internal-submit']}", ""]


def roster_line(entry):
    extras = [f"{key}={entry[key]}" for key in ("model", "effort") if entry.get(key)]
    return f"`{entry['key']}`" + (f"（{'，'.join(extras)}）" if extras else "")


class Rendered:
    def __init__(self, text, status):
        self.text = text
        self.status = status


def render(pack, adapters, frozen_files):
    data = pack.data
    statuses, sections, all_ids = {}, [], []
    for entry in data["roster"]:
        meta, outcomes = pack.load_results(entry["key"])
        status = reviewer_status(data["batches"], outcomes) if data["batches"] else None
        if status:
            statuses[entry["key"]] = status
        sections.append((entry, meta, outcomes, status))
    status = overall_status(data, statuses)
    scope = data["scope"]
    lines = [f"# Cross Review 代码审查 · {scope['mode']}", "",
             f"- 运行 ID：`{data['run_id']}`",
             f"- 运行状态：{status}（{HEADINGS[status]}）",
             f"- UTC：{datetime.now(timezone.utc).isoformat(timespec='seconds')}",
             f"- 范围：{scope['mode']} {scope['target'] or ''}".rstrip(),
             f"- 重点：{data['focus'] or '未指定'}",
             f"- 证据 SHA-256：`{data['fingerprint']}`",
             f"- 完整性校验：通过（{frozen_files} 个冻结文件；关注点、名单均与清单一致）"]
    lines += [f"- {key}：`{value}`" for key, value in data["metadata"].items()]
    lines.append("- 评审者名单：" + "、".join(roster_line(entry) for entry in data["roster"]))
    lines.append("")
    if data["batches"] == 0:
        reason = "全部候选均被跳过" if data["skipped"] else "范围内没有可送审的改动"
        lines += [f"{reason}，未调用任何评审者。", ""]
    for entry, meta, outcomes, reviewer in sections:
        adapter = adapters.get(entry["backend"])
        lines += render_reviewer(entry, meta, outcomes, reviewer, data["batches"], adapter, all_ids)
    if len(data["roster"]) > 1:
        lines += cross_lines(data["batches"], data["roster"], statuses, all_ids)
    lines += ["## 覆盖与限制", ""]
    lines += [f"- {warning}" for warning in data["warnings"]]
    if data["batches"] > 1:
        lines.append("- 各批独立审查，跨批文件之间的行为需要结合调用链复核。")
    lines.append("- 依据静态源码或差异；运行时行为、视觉与动效需要实测。")
    for path, layer, reason in data["skipped"]:
        lines.append(f"- 跳过 `{path}`（{layer}）：{reason}")
    lines += ["", "### 输入清单", ""]
    for number, layer, path, first in data["inventory"]:
        lines.append(f"- 批次 {number} · {layer} · `{path}`（输入起始行 {first}）")
    if not data["inventory"]:
        lines.append("无可送审文本。")
    lines += ["", "## 复核记录", "", "待接手 agent 按发现 ID 记录已确认、已排除或待实测，并附证据。", ""]
    return Rendered(markdown_lines(lines), status)


def cross_lines(total, roster, statuses, hits):
    """List every exact ``path:line`` that two or more reviewers hit; never merge or reorder findings."""
    lines = ["## 交叉对照", ""]
    if total == 0:
        return lines + ["- 零批次，未调用任何评审者，没有可对照的发现。", ""]
    lines += ["只按精确 `path:line` 对照两名及以上评审者的发现，不做语义去重、合并或重排；"
              "结论以各评审者一节为准，证据层不同时分别复核。", ""]
    places = {}
    for hit in hits:
        places.setdefault((hit["path"], hit["line"]), []).append(hit)
    shared = 0
    for (path, line), group in sorted(places.items()):
        reviewers = len({hit["reviewer"] for hit in group})
        if reviewers < 2:
            continue
        shared += 1
        ids = "、".join(f"{hit['id']}（{hit['priority']}，{hit['layer']}）" for hit in group)
        lines.append(f"- `{path}:{line}`（{reviewers} 名评审者）：{ids}")
    if not shared:
        lines.append("- 没有被两名及以上评审者命中的同一位置。")
    absent = [entry["key"] for entry in roster if statuses.get(entry["key"]) == "failed"]
    if absent:
        lines.append("- 未参与对照（没有有效批次）：" + "、".join(f"`{key}`" for key in absent))
    return lines + [""]


def render_reviewer(entry, meta, outcomes, status, total, adapter, all_ids):
    key = entry["key"]
    internal = entry["backend"] == INTERNAL
    lines = [f"## 评审者 `{key}`", ""]
    if internal:
        lines.append("- 后端：internal（当前 agent，必要时分批交给子代理）")
    else:
        name = adapter.display if adapter else entry["backend"]
        lines.append(f"- 后端：{entry['backend']}（{name} CLI）")
    if entry.get("label"):
        lines.append(f"- 标签：{entry['label']}")
    if total == 0:
        lines += ["- 状态：未调用（零批次）", ""]
        return lines
    valid = sum(1 for outcome in outcomes.values() if outcome.get("status") == "valid")
    if internal:
        lines += internal_lines(entry, outcomes, status, valid, total)
    else:
        lines += external_lines(entry, meta, status, valid, total, adapter)
    lines += findings_lines(key, outcomes, valid, all_ids)
    notes = []
    if meta.get("error"):
        notes.append(f"运行错误：{meta['error']}")
    if internal and not outcomes:
        notes.append("未提交任何批次（原因：未提交）。")
    elif not meta and not internal:
        notes.append("名单中已声明，但从未运行。")
    for number in range(1, total + 1):
        outcome = outcomes.get(number)
        if outcome is None:
            continue
        if outcome.get("status") != "valid":
            notes.append(f"批次 {number} 失败：{outcome.get('error', '未知原因')}")
            continue
        notes += [f"批次 {number}：{note}" for note in outcome["limits"]]
        notes += [unlocated_note(item) for item in outcome["unlocated"]]
    missing = [number for number in range(1, total + 1) if number not in outcomes]
    if missing and internal and outcomes:
        notes.append("未提交批次：" + "、".join(map(str, missing)))
    elif missing and meta and not internal:
        notes.append(f"自第 {missing[0]} 批起未完成审查。" if missing == list(range(missing[0], total + 1))
                     else "未完成批次：" + "、".join(map(str, missing)))
    if notes:
        lines += [f"### `{key}` 的待定位与限制", ""] + [f"- {note}" for note in notes] + [""]
    return lines


def external_lines(entry, meta, status, valid, total, adapter):
    lines = [f"- CLI 版本：{meta.get('cli_version') or '未调用'}"]
    reason = "；原因：从未运行" if not meta else ""
    lines.append(f"- 状态：{status}（{HEADINGS[status]}{reason}）")
    lines.append(f"- 完成批次：{valid} / {total}")
    for kind in ("model", "effort"):
        if meta:
            lines.append(f"- {kind}：{describe(meta.get(kind), adapter)}")
        else:
            requested = f"`{entry[kind]}`" if entry.get(kind) else "未指定"
            lines.append(f"- {kind}：未运行，未施加；请求 {requested}")
    observed = meta.get("observed") or {}
    if observed:
        lines.append("- CLI 输出中观测到：" + "，".join(f"{k}=`{v}`" for k, v in sorted(observed.items())))
    provider = meta.get("provider")
    if provider:
        note = f"；{provider['note']}" if provider.get("note") else ""
        lines.append(f"- 服务商：{provider['value']}（来源：{SOURCE_LABELS.get(provider['source'], provider['source'])}{note}）")
    else:
        lines.append("- 服务商：unknown（未调用 CLI）")
    output = meta.get("structured_output") or (adapter.record["structured_output"] if adapter else None)
    if output:
        detail = adapter.record.get("structured_output_detail") if adapter and output == adapter.record["structured_output"] else None
        lines.append(f"- 结构化输出：{detail or OUTPUT_LABELS.get(output, output)}")
    isolation = meta.get("isolation")
    if isolation:
        lines.append("- 已施加的隔离控制：" + "；".join(isolation["applied"]))
        lines.append("- 隔离缺口：" + ("；".join(isolation["gaps"]) or "无"))
    lines.append("")
    return lines


def findings_lines(key, outcomes, valid, all_ids):
    lines = []
    findings = [(item, number) for number, outcome in sorted(outcomes.items())
                if outcome.get("status") == "valid" for item in outcome["findings"]]
    prefix = finding_prefix(key)
    if findings:
        ordered = sorted(findings, key=lambda pair: pair[0]["priority"])
        for index, (item, number) in enumerate(ordered, 1):
            ident = f"{prefix}-{index:03d}"
            all_ids.append({"id": ident, "reviewer": key, "path": item["path"], "line": item["line"],
                            "layer": item["layer"], "priority": item["priority"]})
            location = f"{item['path']}:{item['line']}"
            multiline = "\n" in location or "\r" in location
            heading = json.dumps(location, ensure_ascii=False) if multiline else location
            lines += [f"### {ident} [{item['priority']}] `{heading}`", ""]
            if multiline:
                lines += [f"位置：{location}", ""]
            lines += [f"问题：{item['problem']}", "", f"复核（{item['layer']}，批次 {number}）：{item['verify']}", ""]
    elif valid:
        lines += ["已评审批次中无可定位发现。", ""]
    else:
        lines += ["该评审者没有可用的审查结论。", ""]
    return lines


@contextmanager
def publication_lock(folder):
    """All writers lock the same inode. Closing the handle (including on exit) releases it."""
    lock = folder / PUBLICATION_LOCK
    if lexists(lock) and (lock.is_symlink() or not lock.is_file()):
        raise ReviewError(f"报告锁不是普通文件：{lock}")
    with lock.open("a+b") as handle:
        if os.name == "nt":
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_LOCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def save(repo, run_id, text):
    folder = report_folder(repo)
    folder.mkdir(parents=True, exist_ok=True)
    with publication_lock(folder):
        for version in count(1):
            stem = run_id if version == 1 else f"{run_id}.{version}"
            markdown = folder / f"{stem}.md"
            page = folder / f"{stem}.html"
            pending = folder / f".{stem}.md.pending"
            if lexists(markdown):
                continue
            recovering = lexists(pending)
            if recovering:
                if pending.is_symlink() or not pending.is_file():
                    continue
                try:
                    report = read_report(pending.read_text(encoding="utf-8"))
                except (ReviewError, UnicodeError):
                    continue
                if report.page_name != page.name:
                    continue
            else:
                if lexists(page):
                    continue
                title, body = text.split("\n", 1)
                source = f"{title}\n\n[离线 HTML]({page.name})\n{body}"
                report = read_report(source)
                write_bytes(pending, source.encode("utf-8"))
            html = render_html(report).encode("utf-8")
            if lexists(page):
                if page.is_symlink() or not page.is_file() or page.read_bytes() != html:
                    continue
            else:
                write_bytes(page, html)
            pending.replace(markdown)
            if not recovering:
                return markdown


def refresh_html(markdown):
    if markdown.suffix.lower() != ".md" or markdown.is_symlink():
        raise ReviewError("请选择生成的 Markdown 报告。")
    markdown = markdown.absolute()
    if not lexists(markdown.parent / PUBLICATION_LOCK):
        # Validate a standalone copy before leaving any lock file in its directory.
        read_report(markdown.read_text(encoding="utf-8-sig"))
    with publication_lock(markdown.parent):
        source = read_report(markdown.read_text(encoding="utf-8-sig"))
        page = markdown.with_name(source.page_name)
        original = page.with_suffix(".md")
        if markdown != original and lexists(original):
            raise ReviewError(f"此目录已有原版报告 {original.name}；请将副本复制到单独目录后刷新。")
        if lexists(page):
            if page.is_symlink() or not page.is_file():
                raise ReviewError(f"HTML 目标不是普通文件：{page}")
            with page.open(encoding="utf-8-sig") as handle:
                if handle.read(len(source.signature)) != source.signature:
                    raise ReviewError(f"同名 HTML 与本版报告不匹配：{page}")
        write_bytes(page, render_html(source).encode("utf-8"))
    return page


def render_failed(mode, target, focus, roster, error, run_id):
    lines = [f"# Cross Review 代码审查 · {mode}", "",
             f"- 运行 ID：`{run_id}`",
             "- 运行状态：failed（失败）",
             f"- UTC：{datetime.now(timezone.utc).isoformat(timespec='seconds')}",
             f"- 范围：{mode} {target or ''}".rstrip(),
             f"- 重点：{focus or '未指定'}",
             "- 评审者名单：" + "、".join(roster_line(entry) for entry in roster), "",
             "取证失败，未调用任何评审者。", "",
             "## 覆盖与限制", "", f"- 运行错误：{error}", "",
             "## 复核记录", "", "取证失败，没有可复核的发现。", ""]
    return markdown_lines(lines)
