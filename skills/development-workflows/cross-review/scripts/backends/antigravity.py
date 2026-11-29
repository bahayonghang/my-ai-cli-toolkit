"""Antigravity CLI (``agy``) adapter: print mode over stream-json, native JSON schema on stdout.

agy 1.5.20 takes a ``-p`` prompt only as an argv value, so the prompt travels the documented
stdin path instead: ``--input-format stream-json`` reads one NDJSON ``user`` message per line and
requires ``--output-format stream-json``. stdout then carries ``init``, ``step_update`` and one
final ``result`` event whose ``structured_output`` holds the schema-enforced answer; diagnostics
go to stderr. The per-batch timeout stays with the cross-review executor, which stops the process
tree; ``--print-timeout`` is not passed because the adapter never sees the batch timeout.
"""
from __future__ import annotations

import json
import re
from urllib.parse import urlsplit

from backends.base import COMMON_HINTS, Adapter, base_invocation
from validation import InvalidResult, parse

# Session-only settings (``--settings``); never written to the user's settings.json.
SESSION_SETTINGS = {
    "agentMode": "plan",
    "toolPermission": "strict",
    "enableTerminalSandbox": True,
    "allowNonWorkspaceAccess": False,
    "disableSlashCommands": True,
    "permissions": {
        "deny": ["read_file(*)", "write_file(*)", "command(*)", "mcp(*)", "read_url(*)",
                 "execute_url(*)"],
    },
}
PARTNER_MODELS = ("claude", "gpt")
NO_EFFORT = re.compile(r'has no "([a-z]+)" effort')

RECORD = {
    "name": "antigravity",
    "display_name": "Antigravity",
    "aliases": ["agy"],
    "executable": "agy",
    "structured_output": "native-schema",
    "structured_output_detail": "原生 JSON Schema（`--json-schema` 指向临时 schema 文件），"
                                "答复取自 stdout 中 stream-json 最终 result 事件的 `structured_output`",
    "channel": "stdout",
    "prompt_via": "stdin",
    "isolation": {
        "applied": [
            "临时目录（只含 schema 与会话设置文件，提示经 stdin），不进入目标仓库",
            "print 模式从 stdin 读取提示（`--input-format stream-json` 的一条 user 消息，"
            "`--output-format stream-json`），证据不进 argv",
            "plan 模式（`--mode plan`）",
            "终端沙箱（`--sandbox`，会话设置 `enableTerminalSandbox`）",
            "禁用斜杠命令与技能展开（`--disable-slash-commands`，会话设置 `disableSlashCommands`）",
            "仅本次会话生效的设置（`--settings settings.json`，不写入用户 settings.json）："
            "`toolPermission: strict` 使每次工具调用都需审批、headless 下被拒，"
            "deny `read_file(*)`、`write_file(*)`、`command(*)`、`mcp(*)`、`read_url(*)`、`execute_url(*)`，"
            "`allowNonWorkspaceAccess: false`",
            "不传 `--dangerously-skip-permissions`，不用远程 agent（`--remote-agent`、`--remote-control`），"
            "不新建或绑定项目（`--new-project`、`--project`），不续接已有会话",
        ],
        "gaps": [
            "1.5.20 帮助未列出临时会话开关：每次运行都会以 conversation_id 保存在本机会话记录中"
            "（可用 `agy conversations clean` 清理），CLI 日志写入用户目录",
            "帮助未列出关闭用户级 MCP 服务器、插件、hooks 与全局规则的开关：它们仍会加载，"
            "MCP 调用被 deny 规则拦截，hooks 脚本仍可能运行",
            "帮助未列出移除内置工具的开关：模型仍能看到工具清单，调用由 strict 与 deny 规则拒绝",
            "`--sandbox` 在本机不支持终端沙箱时不生效（官方参考：v1.4.4+ 无沙箱时无效果）",
        ],
    },
    "effort": {
        "supported": ["low", "medium", "high", "xhigh", "max"],
        "mapping": "`--effort <level>`（可用级别取决于模型：多数模型只有 low–high，"
                   "Orchestrator 等固定预算模型不可调；CLI 拒绝时该评审者失败，不降级）",
    },
    "model_flag": "`--model <slug>`（取值见 `agy models`）",
    "defaults": {
        "model": None,
        "effort": "high",
        "sources": [
            {"url": "https://antigravity.google/docs/cli/headless/",
             "claim": "headless 模式用 `--effort` 为单次运行设定推理强度（low / medium / high / xhigh / max，取决于模型）"},
            {"url": "https://antigravity.google/docs/cli/commands/effort/",
             "claim": "high 用于复杂架构、细微缺陷排查与多文件重构等需要更深推理的工作"},
            {"url": "https://antigravity.google/docs/models/",
             "claim": "默认模型随账户计划变化；未给出针对代码审查的模型推荐"},
        ],
        "retrieved": "2026-11-29",
        "note": "默认 model 为 None（沿用 CLI 默认）：官方文档没有针对代码审查的模型推荐，"
                "模型页推荐的日常开发默认 Orchestrator 使用固定推理预算、不接受 effort，"
                "且默认模型随账户计划不同。",
    },
    "provider": "Google（适配器固定：Antigravity 账户登录、Google Cloud ADC 与 Gemini API key 均由 Google "
                "提供服务；选用 Claude / GPT-OSS 等合作方模型时注明）；`GOOGLE_GEMINI_BASE_URL` 指向非 "
                "Google 地址时记为 unknown",
    "auth": ["交互式 `agy` 登录后缓存的 Google 账户凭据；headless 只用缓存凭据，未登录时以 "
             "authentication required 退出",
             "或 settings.json 中 `modelProvider: gemini` 加 `GEMINI_API_KEY`，或 `AGY_ADC_AUTH=true` 的 "
             "Google Cloud ADC"],
    "login_check": "agy（交互式启动，确认已登录）",
    "help_check": "agy --help",
    "evidence": {
        "level": "live",
        "date": "2026-11-29",
        "cli_version": "1.5.20",
        "fixture": "double-plus-two-v1",
        "model": None,
        "effort": "high",
        "hit_target": True,
        "note": "Windows；一步式 commit HEAD，状态 complete，命中 mathutil.py:3。未传 `--model`，沿用 CLI "
                "默认模型（init 事件只在显式指定时报告 model，实际模型未观测）；init 事件 "
                "permission_mode=strict，证实 `--settings` 会话设置生效；stream-json 输入、plan 模式与 "
                "`--disable-slash-commands` 同时使用时正常返回 structured_output。",
    },
    "unsupported": None,
}


def _events(payload):
    """Yield ``(line, event)`` for every JSON object line on stdout; other lines are skipped."""
    for line in (payload or "").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict):
            yield line, event


def _google_host(url):
    host = (urlsplit(url).hostname or "").lower()
    return host == "googleapis.com" or host.endswith(".googleapis.com")


class AntigravityAdapter(Adapter):
    record = RECORD

    def invocation(self, exe, ctx):
        (ctx.temp / "settings.json").write_text(json.dumps(SESSION_SETTINGS, indent=2) + "\n",
                                               encoding="utf-8", newline="\n")
        argv = [exe, "--input-format", "stream-json", "--output-format", "stream-json",
                "--json-schema", "schema.json", "--mode", "plan", "--sandbox",
                "--disable-slash-commands", "--settings", "settings.json"]
        if ctx.model:
            argv += ["--model", ctx.model]
        if ctx.effort:
            argv += ["--effort", ctx.effort]
        message = json.dumps({"event": "user", "message": {"content": ctx.prompt}}) + "\n"
        return base_invocation(argv, message, self.record)

    def extract(self, outcome, ctx):
        if not (outcome.payload or "").strip():
            raise InvalidResult(f"{self.display} 未生成最终答复")
        line = None
        for text, event in _events(outcome.payload):
            if event.get("event") == "result":
                line = text
        if line is None:
            raise InvalidResult("stdout 中未找到 result 事件")
        result = parse(line).get("result")
        if not isinstance(result, dict):
            raise InvalidResult("result 事件缺少 result 对象")
        status = result.get("status")
        if status != "SUCCESS":
            raise InvalidResult(f"result 事件状态 {status}：{result.get('error') or '无错误说明'}")
        if "structured_output" not in result:
            raise InvalidResult("result 事件未返回 structured_output（schema 未生效）")
        return result["structured_output"]

    def observe(self, outcome):
        for _, event in _events(outcome.payload):
            init = event.get("init") if event.get("event") == "init" else None
            if isinstance(init, dict):
                return {key: init[key] for key in ("model", "permission_mode")
                        if isinstance(init.get(key), str)}
        return {}

    def provider(self, ctx, model):
        base = (ctx.env.get("GOOGLE_GEMINI_BASE_URL") or "").strip()
        if base and not _google_host(base):
            return {"value": "unknown", "source": "env",
                    "note": "GOOGLE_GEMINI_BASE_URL 指向非 Google 地址；使用 Gemini API key 时请求发往该地址，"
                            "无法核实实际服务商"}
        note = "Antigravity 的账户登录、ADC 与 Gemini API key 均由 Google 提供服务"
        if model and model.lower().startswith(PARTNER_MODELS):
            note += "；所选为合作方模型（如 Anthropic Claude、OpenAI GPT-OSS），经 Antigravity 服务提供"
        return {"value": "Google", "source": "adapter-fixed", "note": note}

    def failure_hint(self, outcome):
        text = (outcome.diagnostics + "\n" + (outcome.payload or "")[-4096:]).lower()
        hint = None
        if "authentication required" in text:
            hint = ("未登录：Antigravity headless 只使用缓存凭据，先在交互式 `agy` 会话中完成登录"
                    "（或配置 Gemini API key / ADC），再重跑该评审者")
        elif NO_EFFORT.search(text) or "isn't adjustable" in text or "invalid effort" in text:
            found = NO_EFFORT.search(text)
            level = f" effort={found.group(1)}" if found else "所请求的 effort"
            hint = (f"所选模型不提供{level}：按 CLI 列出的可选级别改用 effort=，或用 model= 换用支持该级别的"
                    "模型（固定预算模型去掉 effort=）；不会自动降级")
        elif "not recognized as a known model" in text or "invalid model selection" in text:
            hint = COMMON_HINTS[0][1] + "；可用模型见 `agy models`"
        elif "resource_exhausted" in text or "exhausted your" in text:
            hint = "额度用尽或达到用量上限，补充额度或等待重置后重跑该评审者"
        if hint is None:
            return super().failure_hint(outcome)
        return f"{self.display} 退出码 {outcome.returncode}，{hint}。"

    def missing_hint(self):
        return ("PATH 中找不到本地 agy。安装 Antigravity CLI 后在同一终端运行 `agy --version` 确认，"
                "再启动交互式 `agy` 完成登录（headless 只用缓存凭据），然后重跑该评审者。")


ADAPTER = AntigravityAdapter()
