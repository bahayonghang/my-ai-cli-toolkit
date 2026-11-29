"""OMP (Oh My Pi) adapter: print mode with the JSON event stream, prompt-constrained JSON.

OMP is a Pi fork with its own flags and event format, verified separately against ``omp --help``
(19.0.1) and the upstream source. The prompt goes in on stdin; ``-p --mode json`` writes the
session header and the run's events as JSON Lines on stdout. The final answer is the last
assistant ``message_end``: its text blocks plus the narration thinking blocks OMP itself shows as
answer text. Unlike Pi, a turn-fatal error exits non-zero in JSON mode too, and the assistant
message reports ``provider`` and ``model`` but no thinking level.
"""
from __future__ import annotations

import json
import re

from backends.base import (COMMON_HINTS, AdapterError, PromptConstrainedAdapter, base_invocation,
                           model_switched, observed_provider)
from prompt_json import jsonl_events
from validation import InvalidResult

ISOLATION_FLAGS = ("--no-session", "--no-tools", "--no-extensions", "--no-skills", "--no-rules",
                   "--no-context-files", "--no-lsp", "--no-title", "--offline")
SAFE_VALUE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,99}")
COST_CAP_EXIT = 3


def profile_gap(env):
    """Say which OMP profile, and so which login and settings, the run used."""
    name = (env.get("OMP_PROFILE") or "").strip()
    if not name:
        return ("未使用 profile（不传 `--profile`，未设 OMP_PROFILE）：沿用默认 profile 的登录与设置；"
                "`--profile` 的空隔离 profile 会同时隔离认证、断开现有登录，故不默认切换")
    shown = f"`{name}`" if SAFE_VALUE.fullmatch(name) else "（名称含特殊字符，未显示）"
    return (f"未传 `--profile`，但环境变量 OMP_PROFILE 选定 profile {shown}：认证、设置与缓存取自该 "
            "profile；适配器不改动它，也不切换到空的隔离 profile（会断开现有登录）")


RECORD = {
    "name": "omp",
    "display_name": "OMP",
    "aliases": [],
    "executable": "omp",
    "structured_output": "prompt-constrained",
    "structured_output_detail": "提示约束 JSON：OMP 没有约束输出结构的参数，schema 内嵌在提示中；从 "
                                "`--mode json` 事件流的最终助手消息（文本块及 OMP 作为答复显示的旁白块）"
                                "严格提取唯一 JSON 对象（多余文本、代码围栏、多个对象或截断都令该批失败，"
                                "不做修复），再经共享校验",
    "channel": "stdout",
    "prompt_via": "stdin",
    "isolation": {
        "applied": [
            "临时目录（只含 schema.json；提示经 stdin，不用消息参数或 `@文件`，stdin 内容不会被当作斜杠命令）",
            "print 模式单次运行，答复为 stdout 上的 JSON 事件流（`-p --mode json`）",
            "禁用全部内置工具（`--no-tools`）",
            "禁用扩展发现（`--no-extensions`；不传 `-e` / `--hook`，不加载任何扩展）",
            "禁用技能发现与加载（`--no-skills`）与规则（`--no-rules`）",
            "不加载 AGENTS.md / CLAUDE.md 等上下文文件（`--no-context-files`）",
            "关闭 LSP 工具、格式化与诊断（`--no-lsp`）",
            "关闭会话标题自动生成（`--no-title`）",
            "临时会话，不保存（`--no-session`）",
            "辅助服务限制到活动模型的提供方（`--offline`；帮助注明这不是网络防火墙）",
        ],
        "gaps": [
            profile_gap({}),
            "OMP 没有只读沙箱参数；只读依赖禁用工具，OMP 进程本身仍以当前用户权限运行",
            "帮助没有禁用 MCP 的参数：本机 19.0.1 的 `--no-tools` 只禁内置工具，用户配置（含 OMP 从其他 "
            "agent 配置中发现）的 MCP 服务器仍会启动，其工具可能对模型可用；`--offline` 也不拦 MCP 外连"
            "（上游 CHANGELOG 记载 19.2.0 起 `--no-tools` 同时停用 MCP）",
            "无法用参数忽略用户设置：默认模型、`retry.fallbackChains`（默认为空，配置后可能在报错时换用其他模型）、"
            "advisor 与记忆后端等仍按用户设置生效；实际 model / provider 按事件流最终助手消息记录（来源：CLI 输出）；"
            "名单指定 model= 而事件流报告的模型名不含所请求的模型时，该评审者失败（模型被拒），不采用回落模型的答复",
        ],
    },
    "effort": {
        "supported": ["low", "medium", "high", "xhigh", "max"],
        "mapping": "`--thinking <level>`（同名级别；OMP 按模型能力调整不支持的级别，CLI 输出不报告实际级别；"
                   "`--thinking` 覆盖 `model=` 中的 `:<level>` 后缀）",
    },
    "model_flag": "`--model <pattern>`（模糊匹配，或 `provider/id` 精确匹配；未指定时沿用 OMP 配置的默认模型；"
                  "指定时事件流报告的模型名须包含所请求的名称，否则该评审者失败，宜写完整的 `provider/id`）",
    "defaults": {
        "model": None,
        "effort": "high",
        "sources": [
            {"url": "https://github.com/can1357/oh-my-pi/blob/main/docs/cli-reference.md",
             "claim": "`--model` 接受模糊匹配或 `provider/id` 精确匹配；`--thinking` 接受 off / minimal / low / "
                      "medium / high / xhigh / max / auto（已对照本机 `omp --help`，omp/19.0.1）"},
            {"url": "https://github.com/can1357/oh-my-pi/blob/main/docs/models.md",
             "claim": "未传 `--model` 时依次取已配置的 default 角色或已保存的默认模型、已知提供方默认模型、首个可用模型"},
            {"url": "https://github.com/can1357/oh-my-pi/blob/main/docs/settings.md",
             "claim": "`defaultThinkingLevel` 默认 high，可用 `--thinking` 逐次覆盖"},
        ],
        "retrieved": "2026-11-29",
        "note": "OMP 是多服务商 CLI，帮助与文档没有面向代码审查的模型推荐：model 沿用 OMP 配置；effort 取 high，"
                "与规格默认值初稿及 OMP 自身默认思考级别一致（来源：本机帮助，2026-11-29），并显式传入，"
                "不受用户改过的默认级别影响",
    },
    "provider": "`model=` 为 `provider/id` 时取其 provider（显式指定）；否则只在 JSON 事件流的最终助手消息"
                "报告 provider 时记录（CLI 输出）；再否则为 unknown。只披露，不拦截",
    "auth": ["`omp login <provider>` 保存的 OAuth 登录或已存的 API key（当前 profile 的凭据），或该服务商的 "
             "API key 环境变量；适配器不传 `--profile`，认证沿用当前 profile（含 OMP_PROFILE 选定的 profile）"],
    "login_check": "omp models",
    "help_check": "omp --help",
    "evidence": {
        "level": "live",
        "date": "2026-11-29",
        "cli_version": "omp/19.0.1",
        "fixture": "double-plus-two-v1",
        "model": "grok-4.7",
        "effort": "high",
        "hit_target": True,
        "note": "Windows；一步式 commit HEAD，状态 complete，命中 mathutil.py:3。未指定 model，沿用 OMP 配置；"
                "JSON 事件流的最终助手消息报告 provider cursor、model grok-4.7，服务商记为 cursor（来源：CLI 输出）；"
                "effort 按技能默认传 `--thinking high`，事件流不报告实际级别；最终答复通过严格提取与共享校验。",
    },
    "unsupported": None,
}

OMP_HINTS = (
    (re.compile(r"no api key found for"),
     "未登录或缺少 API key：运行 `omp login <provider>` 或设置该服务商的 API key 环境变量，"
     "再用 `omp models` 确认可用模型"),
    (re.compile(r'model "[^"\n]*" not found|model [^\s"]+/[^\s"]+ not found'),
     COMMON_HINTS[0][1] + "；`omp models` 列出本机可用模型"),
    (re.compile(r"no models? (?:available|selected)"),
     "OMP 没有可用模型：先用 `omp login <provider>` 登录，或在名单中用 `model=<provider>/<id>` 指定"),
)


def is_assistant_end(record):
    message = record.get("message")
    return (record.get("type") == "message_end" and isinstance(message, dict)
            and message.get("role") == "assistant")


def final_assistant(records):
    """The last completed assistant message of an OMP event stream, or None."""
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


def answer_blocks(message):
    """Text OMP presents as the answer: text blocks and narration thinking blocks, in order."""
    for block in message.get("content") or []:
        if not isinstance(block, dict):
            continue
        if block.get("type") == "text":
            yield block.get("text")
        elif block.get("type") == "thinking" and block.get("narration") is True:
            yield block.get("thinking")


def safe(value):
    return value.strip() if isinstance(value, str) and SAFE_VALUE.fullmatch(value.strip()) else None


class OmpAdapter(PromptConstrainedAdapter):
    record = RECORD

    def invocation(self, exe, ctx):
        argv = [exe, "-p", "--mode", "json", *ISOLATION_FLAGS]
        if ctx.model:
            argv += ["--model", ctx.model]
        if ctx.effort:
            argv += ["--thinking", ctx.effort]
        return base_invocation(argv, ctx.prompt, self.record)

    def isolation(self, ctx):
        isolation = super().isolation(ctx)
        isolation["gaps"][0] = profile_gap(ctx.env)
        return isolation

    def final_text(self, outcome, ctx):
        records = jsonl_events(outcome.payload)
        for number, record in enumerate(records, 1):
            if not isinstance(record.get("type"), str):
                raise InvalidResult(f"事件流第 {number} 条记录不是 OMP 事件（缺少 type）")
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
        parts = list(answer_blocks(message))
        if not all(isinstance(part, str) for part in parts):
            raise InvalidResult("最终助手消息的文本块不是字符串")
        return "\n".join(parts)

    def observe(self, outcome):
        message = scan_final(outcome.payload)
        if message is None:
            return {}
        return {"model": safe(message.get("model")), "provider": safe(message.get("provider"))}

    def provider(self, ctx, model):
        if model and "/" in model:
            return {"value": model.split("/", 1)[0], "source": "explicit",
                    "note": "取自 model= 的 provider/id 前缀"}
        return {"value": "unknown", "source": "unknown",
                "note": "未显式指定提供方；OMP 按本机配置选择，事件流未报告提供方"}

    def final_provider(self, disclosure, observed):
        return observed_provider(disclosure, observed)

    def switched_model(self, requested, observed):
        return model_switched(requested, observed.get("model"))

    def hint_for(self, text):
        lowered = text.lower()
        for pattern, message in OMP_HINTS:
            if pattern.search(lowered):
                return message
        return super().hint_for(text)

    def failure_hint(self, outcome):
        if outcome.returncode == COST_CAP_EXIT:
            return (f"{self.display} 退出码 {COST_CAP_EXIT}，达到 OMP 的花费上限（`--max-cost` / "
                    "`session.maxCost` 设置），调整上限后重跑该评审者。")
        # The event stream echoes the prompt, so only stderr and the reported error are matched.
        message = scan_final(outcome.payload) or {}
        text = f"{outcome.diagnostics}\n{message.get('errorMessage') or ''}"
        return f"{self.display} 退出码 {outcome.returncode}，{self.hint_for(text)}。"


ADAPTER = OmpAdapter()
