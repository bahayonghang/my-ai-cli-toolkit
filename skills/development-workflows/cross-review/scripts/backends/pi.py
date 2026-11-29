"""Pi coding agent adapter: print mode with the JSON event stream, prompt-constrained JSON.

Pi has no native output schema. The prompt goes in on stdin; ``-p --mode json`` writes a session
header and the run's events as JSON Lines on stdout. The final answer is the text of the last
assistant ``message_end`` event. In JSON mode a provider error still exits 0, so its
``stopReason`` decides whether the reviewer failed.
"""
from __future__ import annotations

import re

from backends._pi_family import PiFamilyAdapter, safe, scan_final
from backends.base import MODEL_REJECTED

ISOLATION_FLAGS = ("--no-session", "--no-tools", "--no-extensions", "--no-mcp", "--no-skills",
                   "--no-prompt-templates", "--no-context-files", "--no-approve", "--offline")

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
     MODEL_REJECTED + "；`pi --list-models` 列出本机可用模型"),
    (re.compile(r"no model selected|no models available"),
     "Pi 没有可用模型：先用 `pi auth login <provider>` 登录，或在名单中用 `model=<provider>/<id>` 指定"),
)


class PiAdapter(PiFamilyAdapter):
    record = RECORD
    isolation_flags = ISOLATION_FLAGS
    hints = PI_HINTS
    event_label = "Pi"

    def observe(self, outcome):
        message = scan_final(outcome.payload)
        if message is None:
            return {}
        return {"model": safe(message.get("responseModel")) or safe(message.get("model")),
                "provider": safe(message.get("provider")),
                "effort": safe(message.get("thinkingLevel"))}


ADAPTER = PiAdapter()
