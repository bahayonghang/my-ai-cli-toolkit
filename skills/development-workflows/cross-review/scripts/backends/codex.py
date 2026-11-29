"""Codex CLI adapter: native output schema, answer through the ``-o`` file."""
from __future__ import annotations

import re

from backends.base import Adapter, base_invocation

DISABLED_FEATURES = ("apps", "plugins", "hooks", "shell_tool", "multi_agent", "memories",
                     "skill_search", "browser_use", "computer_use", "in_app_browser",
                     "image_generation", "tool_suggest")
OPENAI_HOSTS = ("https://api.openai.com", "http://api.openai.com")

RECORD = {
    "name": "codex",
    "display_name": "Codex",
    "aliases": ["gpt"],
    "executable": "codex",
    "structured_output": "native-schema",
    "structured_output_detail": "原生 JSON Schema（`--output-schema`），最终答复写入 `-o` 文件",
    "channel": "file",
    "prompt_via": "stdin",
    "isolation": {
        "applied": [
            "临时目录（只含 schema，提示经 stdin）",
            "只读沙箱（`--sandbox read-only`）",
            "不请求审批（`-a never`：越出只读沙箱的操作直接失败，不是自动批准）",
            "禁用 shell 工具与 apps / plugins / hooks / 多 agent / 记忆 / 技能搜索 / 浏览器 / 电脑操作 / 生图",
            "临时会话（`--ephemeral`）",
            "忽略用户配置与 execpolicy 规则（`--ignore-user-config`、`--ignore-rules`，沿用本机登录）",
            "未开启联网搜索（不传 `--search`）",
        ],
        "gaps": [
            "0.172.0 帮助未列出关闭技能发现的开关；用户级技能目录仍可能被列出，但 shell 已禁用，技能脚本无法执行",
            "模型仍可使用 Codex 内置的只读文件查看能力，范围受只读沙箱与临时目录限制",
        ],
    },
    "effort": {
        "supported": ["low", "medium", "high", "xhigh", "max"],
        "mapping": "`-c model_reasoning_effort=<level>`（max 是否可用取决于模型）",
    },
    "model_flag": "`-m <model>`",
    "defaults": {
        "model": "gpt-6.2-sol",
        "effort": "high",
        "sources": [
            {"url": "https://learn.chatgpt.com/docs/whats-new/gpt-62-astra-sol",
             "claim": "Codex 中审 PR、按反馈修改代码选 GPT-6.2 Sol"},
            {"url": "https://learn.chatgpt.com/docs/models",
             "claim": "High / Extra High 适合多步骤、需要复核的工作"},
        ],
        "retrieved": "2026-11-29",
    },
    "provider": "OpenAI（适配器固定：`--ignore-user-config` 下只有内置 OpenAI 提供方）；"
                "设置了指向其他地址的 `OPENAI_BASE_URL` 时记为 unknown",
    "auth": ["`codex login` 保存的 ChatGPT 账户或 API key；`--ignore-user-config` 下认证仍读取 CODEX_HOME"],
    "login_check": "codex login status",
    "help_check": "codex exec --help",
    "evidence": {
        "level": "live",
        "date": "2026-11-29",
        "cli_version": "codex-cli 0.172.0",
        "fixture": "double-plus-two-v1",
        "model": "gpt-6.2-sol",
        "effort": "high",
        "hit_target": True,
        "note": "Windows；一步式 commit HEAD，状态 complete，命中 mathutil.py:3。CLI 横幅显示 "
                "model gpt-6.2-sol、provider openai、reasoning effort high，证实 `-c` 覆盖在 "
                "`--ignore-user-config` 下仍生效。",
    },
    "unsupported": None,
}

BANNER = re.compile(r"^(model|provider|reasoning effort):\s*(\S+)\s*$", re.MULTILINE)


class CodexAdapter(Adapter):
    record = RECORD

    def invocation(self, exe, ctx):
        argv = [exe, "-a", "never"]
        for feature in DISABLED_FEATURES:
            argv += ["--disable", feature]
        argv += ["exec", "--sandbox", "read-only", "--ephemeral", "--ignore-user-config",
                 "--ignore-rules", "--skip-git-repo-check", "--output-schema", "schema.json",
                 "-o", "response.json"]
        if ctx.model:
            argv += ["-m", ctx.model]
        if ctx.effort:
            # A bare value keeps the argument safe through the Windows npm shim; Codex reads it
            # as a literal string when it is not valid TOML.
            argv += ["-c", f"model_reasoning_effort={ctx.effort}"]
        argv.append("-")
        return base_invocation(argv, ctx.prompt, self.record, output_file="response.json")

    def observe(self, outcome):
        found = {key: value for key, value in BANNER.findall(outcome.banner)}
        return {"model": found.get("model"), "effort": found.get("reasoning effort"),
                "provider": found.get("provider")}

    def provider(self, ctx, model):
        base = (ctx.env.get("OPENAI_BASE_URL") or "").strip()
        if base and not base.lower().startswith(OPENAI_HOSTS):
            return {"value": "unknown", "source": "env",
                    "note": "OPENAI_BASE_URL 指向其他地址，无法核实实际服务商"}
        return {"value": "OpenAI", "source": "adapter-fixed",
                "note": "已忽略用户配置，只有内置 OpenAI 提供方"}


ADAPTER = CodexAdapter()
