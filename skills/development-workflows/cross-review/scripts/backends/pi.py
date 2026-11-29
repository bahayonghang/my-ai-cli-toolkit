"""Pi coding agent adapter: print mode with the JSON event stream, prompt-constrained JSON.

Pi has no native output schema. The prompt goes in on stdin; ``-p --mode json`` writes a session
header and the run's events as JSON Lines on stdout. The final answer is the text of the last
assistant ``message_end`` event. In JSON mode a provider error still exits 0, so its
``stopReason`` decides whether the reviewer failed.
"""
from __future__ import annotations

import json
import re

from backends.base import (COMMON_HINTS, AdapterError, PromptConstrainedAdapter, base_invocation,
                           model_switched, observed_provider)
from prompt_json import jsonl_events
from validation import InvalidResult

ISOLATION_FLAGS = ("--no-session", "--no-tools", "--no-extensions", "--no-mcp", "--no-skills",
                   "--no-prompt-templates", "--no-context-files", "--no-approve", "--offline")
SAFE_VALUE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,99}")

RECORD = {
    "name": "pi",
    "display_name": "Pi",
    "aliases": [],
    "executable": "pi",
    "structured_output": "prompt-constrained",
    "structured_output_detail": "提示约束 JSON：Pi 没有约束输出结构的参数，schema 内嵌在提示中；从 "
                                "`--mode json` 事件流的最终助手消息严格提取唯一 JSON 对象（多余文本、"
                                "代码围栏、多个对象或截断都令该批失败，不做修复），再经共享校验",
    "channel": "stdout",
    "prompt_via": "stdin",
    "isolation": {
        "applied": [
            "临时目录（只含 schema.json；提示经 stdin，不用消息参数或 `@文件`）",
            "print 模式单次运行，答复为 stdout 上的 JSON 事件流（`-p --mode json`）",
            "禁用全部工具，含内置、扩展、自定义与 MCP 工具（`--no-tools`）",
            "禁用扩展发现、已配置与内置扩展（`--no-extensions`），关闭内置 MCP（`--no-mcp`）",
            "禁用技能（`--no-skills`）与提示模板（`--no-prompt-templates`）",
            "不加载 AGENTS.md / CLAUDE.md 上下文文件（`--no-context-files`）",
            "忽略需信任的项目本地配置（`--no-approve`，与信任参数相反）",
            "临时会话，不保存（`--no-session`）",
            "关闭启动时的自动联网，即版本检查与模型目录刷新（`--offline`；不影响对服务商的模型请求）",
        ],
        "gaps": [
            "Pi 没有只读沙箱参数；只读依赖禁用全部工具（模型没有可调用的工具），Pi 进程本身仍以当前用户权限运行",
            "无法忽略用户级配置：settings.json 的默认提供方 / 模型 / 思考级别、models.json、SYSTEM.md 与 "
            "APPEND_SYSTEM.md 仍生效；`--agent-dir` 会同时切走 auth.json 与登录，故不使用",
        ],
    },
    "effort": {
        "supported": ["low", "medium", "high", "xhigh", "max"],
        "mapping": "`--thinking <level>`（同名级别；Pi 按模型能力钳制，CLI 输出中观测到的 effort 为实际级别；"
                   "`--thinking` 覆盖 `model=` 中的 `:<thinking>` 后缀）",
    },
    "model_flag": "`--model <pattern>`（支持 `provider/id`；未指定时沿用 Pi 配置的默认模型；指定时事件流报告的"
                  "模型名须包含所请求的名称，否则该评审者失败，宜写完整的 `provider/id`）",
    "defaults": {
        "model": None,
        "effort": "high",
        "sources": [
            {"url": "https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/cli.md",
             "claim": "`--model` 接受 provider/id；`--thinking` 接受 off / minimal / low / medium / high / "
                      "xhigh / max，覆盖 `--model` 后缀并按模型能力钳制（已对照本机 1.7.0 帮助与随包文档）"},
            {"url": "https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/settings.md",
             "claim": "未指定时启动模型取 settings 的 defaultProvider / defaultModel，思考级别默认 medium"},
        ],
        "retrieved": "2026-11-29",
        "note": "Pi 是多服务商 CLI，文档没有面向代码审查的模型或思考级别推荐：model 沿用 Pi 配置；"
                "effort 取 high，与 cross-review 规格的默认值初稿一致（需要复核的多步审查）",
    },
    "provider": "`model=` 为 `provider/id` 时取其 provider（显式指定）；否则只在 JSON 事件流的最终助手消息"
                "报告 provider 时记录（CLI 输出）；再否则为 unknown。只披露，不拦截",
    "auth": ["`pi auth login <provider>` 保存在 Pi 配置目录 auth.json 的账户或 API key，或该服务商的 "
             "API key 环境变量；适配器不改配置目录，认证沿用本机设置"],
    "login_check": "pi auth check --provider <provider>",
    "help_check": "pi --help",
    "evidence": {
        "level": "live",
        "date": "2026-11-29",
        "cli_version": "1.7.0",
        "fixture": "double-plus-two-v1",
        "model": "gpt-6.2-astra",
        "effort": "high",
        "hit_target": True,
        "note": "Windows；一步式 commit HEAD，状态 complete，命中 mathutil.py:3。未指定 model，沿用 Pi 配置；"
                "JSON 事件流报告 provider openai、model gpt-6.2-astra、thinkingLevel high，服务商记为 "
                "openai（来源：CLI 输出）；最终答复通过严格提取与共享校验。",
    },
    "unsupported": None,
}

PI_HINTS = (
    (re.compile(r"no api key (?:found )?for|no matching provider is authenticated"),
     "未登录或缺少 API key：运行 `pi auth login <provider>` 或设置该服务商的 API key 环境变量，"
     "再用 `pi auth check --provider <provider>` 确认"),
    (re.compile(r'model "[^"\n]*" (?:not found|is ambiguous)|unknown provider "'),
     COMMON_HINTS[0][1] + "；`pi --list-models` 列出本机可用模型"),
    (re.compile(r"no model selected|no models available"),
     "Pi 没有可用模型：先用 `pi auth login <provider>` 登录，或在名单中用 `model=<provider>/<id>` 指定"),
)


def is_assistant_end(record):
    message = record.get("message")
    return (record.get("type") == "message_end" and isinstance(message, dict)
            and message.get("role") == "assistant")


def final_assistant(records):
    """The last completed assistant message of a Pi event stream, or None."""
    found = None
    for record in records:
        if is_assistant_end(record):
            found = record["message"]
    return found


def scan_final(payload):
    """Lenient variant for observation and hints: skip lines that are not JSON objects."""
    records = []
    for line in (payload or "").split("\n"):
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict):
            records.append(record)
    return final_assistant(records)


def safe(value):
    return value.strip() if isinstance(value, str) and SAFE_VALUE.fullmatch(value.strip()) else None


class PiAdapter(PromptConstrainedAdapter):
    record = RECORD

    def invocation(self, exe, ctx):
        argv = [exe, "-p", "--mode", "json", *ISOLATION_FLAGS]
        if ctx.model:
            argv += ["--model", ctx.model]
        if ctx.effort:
            argv += ["--thinking", ctx.effort]
        return base_invocation(argv, ctx.prompt, self.record)

    def final_text(self, outcome, ctx):
        records = jsonl_events(outcome.payload)
        for number, record in enumerate(records, 1):
            if not isinstance(record.get("type"), str):
                raise InvalidResult(f"事件流第 {number} 条记录不是 Pi 事件（缺少 type）")
        message = final_assistant(records)
        if message is None:
            raise InvalidResult("事件流中没有最终助手消息")
        reason = message.get("stopReason")
        if reason in ("error", "aborted"):
            text = f"{message.get('errorMessage') or ''}\n{outcome.diagnostics}"
            raise AdapterError(f"{self.display} 答复报错（stopReason={reason}），{self.hint_for(text)}。")
        if reason == "length":
            raise InvalidResult("答复被截断（模型达到输出 token 上限）")
        if reason != "stop":
            raise InvalidResult(f"最终助手消息未正常结束（stopReason={reason}）")
        blocks = [block for block in message.get("content") or []
                  if isinstance(block, dict) and block.get("type") == "text"]
        if not all(isinstance(block.get("text"), str) for block in blocks):
            raise InvalidResult("最终助手消息的文本块不是字符串")
        return "\n".join(block["text"] for block in blocks)

    def observe(self, outcome):
        message = scan_final(outcome.payload)
        if message is None:
            return {}
        return {"model": safe(message.get("responseModel")) or safe(message.get("model")),
                "provider": safe(message.get("provider")),
                "effort": safe(message.get("thinkingLevel"))}

    def provider(self, ctx, model):
        if model and "/" in model:
            return {"value": model.split("/", 1)[0], "source": "explicit",
                    "note": "取自 model= 的 provider/id 前缀"}
        return {"value": "unknown", "source": "unknown",
                "note": "未显式指定提供方；Pi 按本机配置选择，事件流未报告提供方"}

    def final_provider(self, disclosure, observed):
        return observed_provider(disclosure, observed)

    def switched_model(self, requested, observed):
        return model_switched(requested, observed.get("model"))

    def hint_for(self, text):
        lowered = text.lower()
        for pattern, message in PI_HINTS:
            if pattern.search(lowered):
                return message
        return super().hint_for(text)

    def failure_hint(self, outcome):
        # The event stream echoes the prompt, so only stderr and the reported error are matched.
        message = scan_final(outcome.payload) or {}
        text = f"{outcome.diagnostics}\n{message.get('errorMessage') or ''}"
        return f"{self.display} 退出码 {outcome.returncode}，{self.hint_for(text)}。"


ADAPTER = PiAdapter()
