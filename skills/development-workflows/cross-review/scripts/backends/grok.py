"""Grok Build adapter: headless single turn, prompt file, native JSON schema, stdout JSON object."""
from __future__ import annotations

import json
import re
from urllib.parse import urlsplit

from backends.base import Adapter, AdapterError, base_invocation
from validation import InvalidResult, parse

PROMPT_FILE = "prompt.md"
# Built-in tool allowlist and removals use the tool ids documented for 1.0.94 (shell route ids
# and daemon route names). A name the active route does not know only prints a warning.
ALLOWED_TOOLS = ("read_file", "grep", "list_dir")
REMOVED_TOOLS = ("run_terminal_cmd", "write", "search_replace", "web_search", "web_fetch", "task",
                 "Agent", "workflow", "image_gen", "Shell", "Execute", "StrReplace", "EditNotebook",
                 "Delete", "CallMcpTool", "GenerateImage", "GenerateVideo", "XSearch", "SendFeedback")
DENY_RULES = ("Bash", "Edit", "Write", "Read", "Grep", "WebFetch", "WebSearch", "MCPTool")
# --json-schema only takes schema text. The minified schema must stay free of whitespace and
# shell metacharacters so the fixed argv survives Windows .cmd shims.
SAFE_SCHEMA = re.compile(r'[A-Za-z0-9_{}\[\]":,.+\-/#$]+')
FENCE = re.compile(r"```json[ \t]*\n(.*?)\n?```", re.DOTALL)
XAI_HOSTS = ("x.ai", "grok.com")
URL_VARS = ("GROK_MODELS_BASE_URL", "GROK_MODELS_LIST_URL", "GROK_CLI_CHAT_PROXY_BASE_URL",
            "GROK_XAI_API_BASE_URL")
FALLBACK = ("falling back to current default", "falling back to the default model")
GROK_HINTS = (
    (("402", "out of credits", "run out of credits", "credit limit", "spending limit", "weekly limit",
      "free usage limit", "usage limit", "payment required", "insufficient_quota", "quota"),
     "额度用尽（如 HTTP 402 或套餐用量上限），这是可用性失败，不会自动换用更弱的模型；"
     "用 `grok usage` 查看额度，补充或等待重置后重跑该评审者"),
    (("not signed in", "not authenticated", "authentication required", "authentication failed",
      "session has expired", "invalid or expired", "requires a grok.com session", "not logged in",
      "unauthorized", "401"),
     "未登录或登录失效：运行 `grok login`（无浏览器时 `grok login --device-auth`）后重跑该评审者"),
)

RECORD = {
    "name": "grok",
    "display_name": "Grok Build",
    "aliases": [],
    "executable": "grok",
    "structured_output": "native-schema",
    "structured_output_detail": "原生 JSON Schema（`--json-schema`；1.0.94 只接受 schema 文本，适配器传入压缩后的"
                                "固定 schema，不含空格与 shell 元字符），答复取自 stdout 上 `--output-format json` "
                                "对象的 `structured_output`，缺失时取 `text` 中唯一的 JSON",
    "channel": "stdout",
    "prompt_via": "file",
    "isolation": {
        "applied": [
            "临时目录（只含 schema 与提示文件，提示经 `--prompt-file prompt.md` 传入），单轮 headless，每次新会话",
            "工具白名单只留只读文件工具（`--tools read_file,grep,list_dir`），并移除 shell / 写入 / 编辑 / 删除 / "
            "联网 / 子代理 / MCP 调用 / 生图等内置工具（`--disallowed-tools`）",
            "deny 规则拒绝 Bash、Edit、Write、Read、Grep、WebFetch、WebSearch、MCPTool 调用（`--deny`）",
            "权限模式 `--permission-mode dontAsk`：未预先批准的调用直接拒绝（不是自动批准）",
            "关闭子代理（`--no-subagents`）、跨会话记忆（`--no-memory`）、联网搜索与抓取（`--disable-web-search`）、"
            "计划模式（`--no-plan`）",
            "沙箱配置 `--sandbox strict`：Linux / macOS 由内核把读写限制在临时目录与 Grok 自身目录；请求非 off "
            "配置时 grok 在进程内运行，不连接共享 leader",
        ],
        "gaps": [
            "1.0.94 帮助未列出忽略用户配置或停用 MCP 服务器 / 插件 / hooks / 技能的开关：`~/.grok/config.toml` 与 "
            "`~/.claude/settings.json` 中的 MCP 服务器、插件和 hooks 仍会加载（MCP 调用已被 deny 规则拒绝），技能仍可被列出",
            "帮助未列出不保存会话的开关：本次会话转录仍写入 `~/.grok/sessions`",
            "Windows 上没有 grok 沙箱机制（同版本文档只列 Linux Landlock 与 macOS Seatbelt）：`--sandbox strict` "
            "在 Windows 不限制文件与网络访问，只读边界依赖工具白名单、deny 规则与 dontAsk",
            "组织下发的 requirements.toml 或托管配置可覆盖以上参数",
        ],
    },
    "effort": {
        "supported": ["low", "medium", "high", "xhigh"],
        "mapping": "`--reasoning-effort <level>`（别名 `--effort`）；grok-4.7 只接受 low / medium / high / xhigh，不支持 max",
    },
    "model_flag": "`-m <model>`",
    "defaults": {
        "model": "grok-4.7",
        "effort": "high",
        "sources": [
            {"url": "https://docs.x.ai/developers/grok-4-7",
             "claim": "Grok 4.7 是 Grok Build 编码 agent 的默认模型；推理档位 low / medium / high（默认）/ xhigh"},
            {"url": "https://docs.x.ai/developers/model-capabilities/text/reasoning",
             "claim": "grok-4.7 未指定 reasoning_effort 时默认 high，high 用于多步逻辑等高难度问题"},
        ],
        "retrieved": "2026-11-29",
        "note": "1.0.94 随附的用户指南仍写新会话默认 grok-4.5；按 xAI 在线文档取 grok-4.7",
    },
    "provider": "xAI（适配器固定：Grok 自带的 `grok-*` 模型由 xAI 托管）；model= 指定非 `grok-*` 模型（可能是 "
                "config.toml 中的 BYOK 模型）时记为 unknown，CLI 输出不含服务端点；`GROK_MODELS_BASE_URL`、"
                "`GROK_MODELS_LIST_URL`、`GROK_CLI_CHAT_PROXY_BASE_URL`、`GROK_XAI_API_BASE_URL` 指向非 xAI 地址，"
                "或 `GROK_CONFIG` 覆盖模型与端点时记为 unknown；适配器不读取 config.toml，无法发现对同名模型的端点覆盖",
    "auth": ["`grok login` 保存在 `~/.grok/auth.json` 的 grok.com 会话（无浏览器时 `grok login --device-auth`）；"
             "或 `XAI_API_KEY`（CLI 报错文本显示 headless 可能要求 grok.com 会话）"],
    "login_check": "grok models",
    "help_check": "grok --help",
    "evidence": {
        "level": "live",
        "date": "2026-11-29",
        "cli_version": "grok 1.0.94 (49fbe53cca3a)",
        "fixture": "double-plus-two-v1",
        "model": "grok-4.7",
        "effort": "high",
        "hit_target": True,
        "note": "Windows；一步式 commit HEAD，状态 complete，命中 mathutil.py:3。stdout JSON 对象的 modelUsage "
                "报告 grok-4.7；effort 无法从 CLI 输出核实。stderr 出现 sandbox could not be applied，"
                "证实 Windows 上 `--sandbox strict` 不生效。",
    },
    "unsupported": None,
}


def xai_host(url):
    host = (urlsplit(url).hostname or "").lower()
    return any(host == name or host.endswith("." + name) for name in XAI_HOSTS)


def load_envelope(payload):
    """Strictly parse the single ``--output-format json`` object Grok prints on stdout."""
    if payload is None or not payload.strip():
        raise InvalidResult("Grok Build 未在 stdout 输出 JSON 结果")
    envelope = parse(payload.strip())
    if not isinstance(envelope, dict):
        raise InvalidResult("stdout 不是 JSON 对象")
    return envelope


def models_used(envelope):
    usage = envelope.get("modelUsage") if isinstance(envelope, dict) else None
    return sorted(usage) if isinstance(usage, dict) else []


class GrokAdapter(Adapter):
    record = RECORD

    def invocation(self, exe, ctx):
        schema = json.dumps(json.loads((ctx.temp / "schema.json").read_text(encoding="utf-8")),
                            separators=(",", ":"), ensure_ascii=True)
        if not SAFE_SCHEMA.fullmatch(schema):
            raise AdapterError("结果 schema 含无法安全放入 argv 的字符（空白或 shell 元字符），未调用 Grok Build。")
        argv = [exe, "--prompt-file", PROMPT_FILE, "--output-format", "json", "--json-schema", schema,
                "--permission-mode", "dontAsk", "--sandbox", "strict",
                "--tools", ",".join(ALLOWED_TOOLS), "--disallowed-tools", ",".join(REMOVED_TOOLS)]
        for rule in DENY_RULES:
            argv += ["--deny", rule]
        argv += ["--no-subagents", "--no-memory", "--disable-web-search", "--no-plan"]
        if ctx.model:
            argv += ["-m", ctx.model]
        if ctx.effort:
            argv += ["--reasoning-effort", ctx.effort]
        return base_invocation(argv, ctx.prompt, self.record, prompt_file=PROMPT_FILE)

    def observe(self, outcome):
        found = {}
        try:
            used = models_used(json.loads(outcome.payload or ""))
        except ValueError:
            used = []
        if used:
            found["model"] = ",".join(used)
        if "sandbox could not be applied" in outcome.diagnostics.lower():
            found["sandbox"] = "not-enforced"
        return found

    def check_model(self, outcome, envelope, ctx):
        """Grok can fall back to its default model; never accept an answer from another model."""
        used = models_used(envelope)
        wanted = (ctx.model or "").lower()
        matched = not used or not wanted or any(
            name.lower() == wanted or name.lower().startswith(wanted + "-") for name in used)
        warned = any(term in outcome.diagnostics.lower() for term in FALLBACK)
        if warned or not matched:
            reported = "、".join(used) or "默认模型"
            raise AdapterError(f"模型被拒：Grok Build 没有使用请求的模型 `{ctx.model}`（CLI 改用 {reported}）；"
                               "用名单中的 model= 指定 `grok models` 列出的模型，或更新后端记录中的默认值；"
                               "不会自动换用其他模型。")

    def extract(self, outcome, ctx):
        if any(term in outcome.diagnostics.lower() for term in FALLBACK):
            self.check_model(outcome, None, ctx)
        envelope = load_envelope(outcome.payload)
        if envelope.get("type") == "error":
            raise InvalidResult(f"Grok Build 返回错误对象：{envelope.get('message') or '未给出原因'}")
        self.check_model(outcome, envelope, ctx)
        stop = envelope.get("stopReason")
        if stop is not None and stop != "end_turn":
            raise InvalidResult(f"回合未正常结束（stopReason={stop}）")
        if envelope.get("structured_output") is not None:
            return envelope["structured_output"]
        text = envelope.get("text")
        text = text.strip() if isinstance(text, str) else ""
        if text.startswith("{"):
            return parse(text)
        blocks = FENCE.findall(text)
        if len(blocks) == 1 and text.endswith("```"):
            return parse(blocks[0])
        raise InvalidResult("没有结构化结果（无 structured_output，text 也不是单个 JSON）")

    def provider(self, ctx, model):
        for var in URL_VARS:
            value = (ctx.env.get(var) or "").strip()
            if value and not xai_host(value):
                return {"value": "unknown", "source": "env",
                        "note": f"{var} 指向非 xAI 地址，无法核实实际服务商"}
        overlay = ctx.env.get("GROK_CONFIG") or ""
        if any(term in overlay for term in ("base_url", "endpoints", "models_base_url", '"model"')):
            return {"value": "unknown", "source": "env",
                    "note": "GROK_CONFIG 覆盖了模型或端点配置，无法核实实际服务商"}
        if not model:
            return {"value": "unknown", "source": "unknown",
                    "note": "未指定 model，沿用 CLI 配置的默认模型，无法核实服务商"}
        if not model.lower().startswith("grok"):
            return {"value": "unknown", "source": "explicit",
                    "note": f"model={model} 不是 Grok 自带的 grok-* 模型（可能是 config.toml 中的 BYOK 模型），"
                            "CLI 输出不含服务端点"}
        return {"value": "xAI", "source": "adapter-fixed",
                "note": "Grok 自带的 grok-* 模型由 xAI 托管；未检查 config.toml 对同名模型的端点覆盖"}

    def failure_hint(self, outcome):
        text = (outcome.diagnostics + "\n" + (outcome.payload or "")[-4096:]).lower()
        for terms, message in GROK_HINTS:
            if any(term in text for term in terms):
                return f"{self.display} 退出码 {outcome.returncode}，{message}。"
        return super().failure_hint(outcome)


ADAPTER = GrokAdapter()
