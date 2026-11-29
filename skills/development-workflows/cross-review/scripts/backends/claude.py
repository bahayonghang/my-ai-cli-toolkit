"""Claude Code adapter: headless ``-p`` run, native ``--json-schema``, answer in the stdout JSON envelope."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re

from backends.base import COMMON_HINTS, AdapterError, Adapter, base_invocation, host_in
from validation import InvalidResult, parse

# ``--json-schema`` takes inline JSON only (2.1.332 help). The minified schema may hold letters,
# digits and JSON punctuation: its double quotes reach the CLI through Python's argument quoting
# and a Windows npm ``.cmd`` shim, while cmd metacharacters (% ^ & | < > !) and whitespace never
# appear.
SAFE_SCHEMA = re.compile(r'[A-Za-z0-9{}\[\]":,._-]+')
TRUTHY = ("1", "true", "yes", "on")
ANTHROPIC_HOSTS = ("api.anthropic.com",)
# Provider toggle, disclosed name, endpoint override that may point at a gateway (or None).
THIRD_PARTY = (
    ("CLAUDE_CODE_USE_BEDROCK", "Amazon Bedrock", "ANTHROPIC_BEDROCK_BASE_URL"),
    ("CLAUDE_CODE_USE_MANTLE", "Amazon Bedrock（Mantle）", "ANTHROPIC_BEDROCK_MANTLE_BASE_URL"),
    ("CLAUDE_CODE_USE_VERTEX", "Google Cloud Agent Platform（Vertex AI）", "ANTHROPIC_VERTEX_BASE_URL"),
    ("CLAUDE_CODE_USE_FOUNDRY", "Microsoft Foundry", None),
    ("CLAUDE_CODE_USE_ANTHROPIC_AWS", "Claude Platform on AWS", "ANTHROPIC_AWS_BASE_URL"),
    ("CLAUDE_CODE_USE_ANTHROPIC_GOOGLE_CLOUD", "Claude Models on Google Cloud（Anthropic 托管）",
     "ANTHROPIC_GOOGLE_CLOUD_BASE_URL"),
)
SETTINGS_ENV = "用户 settings.json 的 env"
PROVIDER_KEYS = ("ANTHROPIC_BASE_URL",) + tuple(
    name for toggle, _, endpoint in THIRD_PARTY for name in (toggle, endpoint) if name)
EFFORT_NOTE = "请求值，CLI 可能降级（模型不支持或受 maxEffortLevel / 组织上限约束时降到可用的最高级别；JSON 输出不报告实际级别）"
LOGIN_HINT = ("未登录或登录失效：运行 `claude auth status --text` 检查；用 `claude auth login` 登录，"
              "或设置 ANTHROPIC_API_KEY，第三方提供方检查其自身凭据")
MODEL_HINT = COMMON_HINTS[0][1]
# Credentials that outrank the saved OAuth login (authentication precedence in the Claude Code docs).
ENV_CREDENTIALS = (
    ("ANTHROPIC_AUTH_TOKEN", "；调用方环境设置了 ANTHROPIC_AUTH_TOKEN，它优先于本机登录（从 Claude Code "
                             "宿主内调用时多为宿主托管的令牌），可在未设置该变量的终端重跑"),
    ("ANTHROPIC_API_KEY", "；调用方环境设置了 ANTHROPIC_API_KEY，它优先于本机登录，确认该 key 有效"),
)
# Wording from the Claude Code error reference (https://code.claude.com/docs/en/errors).
CLAUDE_HINTS = (
    ((r"issue with the selected model", r"not a recognized model", r"model '[^']*' not found",
      r"restricted by your organization", r"organization restricts model selection"), MODEL_HINT),
    ((r"does not support this model",), "Claude Code 版本过低，运行 `claude update` 后重跑；不会自动换用其他模型"),
    ((r"you've hit your", r"spend limit", r"credit balance", r"usage credits required"),
     "额度用尽或达到用量上限，等待重置或补充额度后重跑该评审者"),
    ((r"not logged in", r"please run /login", r"login expired", r"oauth token", r"invalid api key",
      r"failed to authenticate", r"authentication method", r"authentication_failed",
      r"authentication failed", r"authentication required"), LOGIN_HINT),
)

RECORD = {
    "name": "claude",
    "display_name": "Claude Code",
    "aliases": ["claude-code"],
    "executable": "claude",
    "structured_output": "native-schema",
    "structured_output_detail": "原生 JSON Schema（`--json-schema`，压缩为单行内联 JSON），结果取自 stdout 上 "
                                "`--output-format json` 信封的 `structured_output`",
    "channel": "stdout",
    "prompt_via": "stdin",
    "isolation": {
        "applied": [
            "临时目录（只含 schema.json，提示经 stdin），不进入目标仓库",
            "安全模式（`--safe-mode`：停用 CLAUDE.md、技能、已装插件、hooks、MCP、自定义命令与 agent、"
            "输出样式与自动记忆，保留认证）",
            "禁用全部内置工具（`--tools \"\"`）",
            "禁用斜杠命令与技能（`--disable-slash-commands`）",
            "只用显式 MCP 配置（`--strict-mcp-config`，不传 `--mcp-config`，因此不连接任何 MCP 服务器）",
            "不持久化会话（`--no-session-persistence`）",
            "不传 `--bare`（它不读取 OAuth 与 keychain，且技能仍可按名解析）、`--fallback-model` 或任何跳过权限参数",
        ],
        "gaps": [
            "管理员托管（policy）设置与受管插件的 hooks 在 `--safe-mode` 下仍会生效",
            "用户 settings.json 仍会加载（认证、env、权限、模型设置），未用 `--restricted` / `--setting-sources`，"
            "以免丢失其中的认证与提供方配置，服务商检测只读其 env 块且只报告变量名，管理员托管设置与项目设置的 env "
            "不在检测范围内",
            "结构化输出依赖 Claude Code 自动加入的 StructuredOutput 工具，`--tools \"\"` 不移除它",
            "安全分类器触发或管理员模型限制时，CLI 可能自行改用其他模型，以 CLI 输出中观测到的 model 为准",
            "子进程继承调用方环境（含 ANTHROPIC_* / CLAUDE_CODE_* 网关、认证与宿主会话变量），适配器不清除",
        ],
    },
    "effort": {
        "supported": ["low", "medium", "high", "xhigh", "max"],
        "mapping": "`--effort <level>`，并在子进程环境设 `CLAUDE_CODE_EFFORT_LEVEL=<level>`（该变量优先于 "
                   "`--effort`）；模型不支持的级别由 CLI 降到可用的最高级别",
    },
    "model_flag": "`--model <model>`（别名或完整模型名）",
    "defaults": {
        "model": "opus",
        "effort": "high",
        "sources": [
            {"url": "https://code.claude.com/docs/en/model-config#model-aliases",
             "claim": "`opus` 别名用于复杂推理任务，在 Anthropic API 上解析为 Opus 5.5"},
            {"url": "https://code.claude.com/docs/en/model-config#choose-an-effort-level",
             "claim": "high 适合需要验证、易出现边界情况的工作；Opus 5.5 自身默认 medium"},
        ],
        "retrieved": "2026-11-29",
    },
    "provider": "Anthropic（适配器固定）；进程环境或用户 settings.json（CLAUDE_CONFIG_DIR 或 ~/.claude）的 env 块中"
                "开启 CLAUDE_CODE_USE_BEDROCK / VERTEX / FOUNDRY 等第三方开关时记为对应提供方（环境变量）；"
                "ANTHROPIC_BASE_URL 等端点指向其他地址、多个开关并存、两处取值不同或宿主托管路由时记为 unknown；"
                "settings 只读取不改写，报告只写变量名",
    "auth": [
        "已登录的 Claude 账户（`claude auth login` 的 OAuth 凭据，存于 keychain 或凭据文件；`--safe-mode` 保留认证）",
        "API key：ANTHROPIC_API_KEY、设置中的 apiKeyHelper，或 `claude setup-token` 生成的 CLAUDE_CODE_OAUTH_TOKEN",
        "第三方提供方自身凭据：Amazon Bedrock、Google Cloud Agent Platform、Microsoft Foundry（由 CLAUDE_CODE_USE_* 开启）",
        "优先级：第三方提供方 > ANTHROPIC_AUTH_TOKEN > ANTHROPIC_API_KEY > apiKeyHelper > CLAUDE_CODE_OAUTH_TOKEN > 已登录账户；"
        "调用方环境里的令牌会盖过本机登录",
    ],
    "login_check": "claude auth status --text",
    "help_check": "claude --help",
    "evidence": {
        "level": "help-only",
        "date": "2026-11-29",
        "cli_version": "2.1.332 (Claude Code)",
        "fixture": "double-plus-two-v1",
        "reason": "2026-11-29 用共享夹具 double-plus-two-v1 实测两次（Windows，2.1.332，opus / high），"
                  "两次 CLI 都未报参数错误并发出了请求，但都没有答复：一次在 Claude Code 桌面宿主内运行，子进程"
                  "继承宿主的 ANTHROPIC_AUTH_TOKEN 被拒（401 Invalid bearer token）；一次去掉宿主注入的 "
                  "ANTHROPIC_* / CLAUDE* 变量后重跑，用户 settings.json 中配置的网关返回 HTTP 429（服务不可用）。"
                  "不能计为 live；参数依据 2.1.332 帮助",
    },
    "unsupported": None,
}


def inline_schema(text):
    """Minify the result schema for ``--json-schema``; refuse text a ``.cmd`` shim could alter."""
    compact = json.dumps(json.loads(text), separators=(",", ":"), ensure_ascii=True)
    if not SAFE_SCHEMA.fullmatch(compact):
        raise AdapterError("结果 schema 含空白或 cmd 元字符，无法经 `--json-schema` 安全传入 Claude Code；未调用 CLI。")
    return compact


def truthy(value):
    return (value or "").strip().lower() in TRUTHY


def user_settings_env(env):
    """Read (never write) the string entries of the user settings ``env`` block; ``{}`` when unreadable."""
    folder = (env.get("CLAUDE_CONFIG_DIR") or "").strip()
    if folder:
        path = Path(folder) / "settings.json"
    else:
        order = ("USERPROFILE", "HOME") if os.name == "nt" else ("HOME", "USERPROFILE")
        home = next((env[key].strip() for key in order if (env.get(key) or "").strip()), None)
        if not home:
            return {}
        path = Path(home) / ".claude" / "settings.json"
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return {}
    block = data.get("env") if isinstance(data, dict) else None
    if not isinstance(block, dict):
        return {}
    return {key: value for key, value in block.items() if isinstance(key, str) and isinstance(value, str)}


def envelope_of(payload):
    """Strictly parse the stdout envelope; tolerate stray lines before the JSON object."""
    text = (payload or "").strip()
    try:
        return parse(text)
    except InvalidResult:
        lines = [line.strip() for line in text.splitlines() if line.strip().startswith("{")]
        if lines and lines[-1] != text:
            return parse(lines[-1])
        raise


def loose_envelope(payload):
    try:
        data = envelope_of(payload)
    except InvalidResult:
        return {}
    return data if isinstance(data, dict) else {}


def message_of(envelope):
    parts = []
    if isinstance(envelope.get("result"), str):
        parts.append(envelope["result"])
    if isinstance(envelope.get("errors"), list):
        parts += [str(item) for item in envelope["errors"]]
    return " ".join(" ".join(parts).split())[:300]


def known_hint(text):
    """Claude-specific hint for CLI output; a login hint names credentials that outrank the login."""
    text = text.lower()
    hint = next((hint for patterns, hint in CLAUDE_HINTS if any(re.search(p, text) for p in patterns)), None)
    if hint == LOGIN_HINT:
        hint += "".join(note for name, note in ENV_CREDENTIALS if (os.environ.get(name) or "").strip())
    return hint


class ClaudeAdapter(Adapter):
    record = RECORD

    def resolve(self, requested, kind):
        value = super().resolve(requested, kind)
        if kind == "effort" and value["applied"]:
            value["note"] = EFFORT_NOTE
        return value

    def invocation(self, exe, ctx):
        schema = inline_schema((ctx.temp / "schema.json").read_text(encoding="utf-8"))
        # ``--tools`` is variadic, so a fixed option always follows its empty value.
        argv = [exe, "-p", "--output-format", "json", "--json-schema", schema, "--safe-mode",
                "--tools", "", "--disable-slash-commands", "--strict-mcp-config",
                "--no-session-persistence"]
        env = {}
        if ctx.model:
            argv += ["--model", ctx.model]
        if ctx.effort:
            argv += ["--effort", ctx.effort]
            env["CLAUDE_CODE_EFFORT_LEVEL"] = ctx.effort
        return base_invocation(argv, ctx.prompt, self.record, env=env)

    def extract(self, outcome, ctx):
        if outcome.payload is None:
            raise InvalidResult(f"{self.display} 未生成最终答复")
        envelope = envelope_of(outcome.payload)
        if not isinstance(envelope, dict) or envelope.get("type") != "result":
            raise InvalidResult("stdout 不是 Claude Code 的 JSON 结果信封")
        subtype = envelope.get("subtype")
        message = message_of(envelope)
        if envelope.get("is_error"):
            hint = known_hint(message)
            if hint:
                raise AdapterError(f"{self.display} 退出码 0 但报告错误，{hint}；CLI 输出：{message}。")
            raise InvalidResult(f"Claude Code 报告错误（{subtype}）：{message or '无说明'}")
        if subtype != "success":
            raise InvalidResult(f"Claude Code 未完成结构化输出（{subtype}）：{message or '无说明'}")
        if envelope.get("structured_output") is None:
            raise InvalidResult("JSON 信封中没有 structured_output（模型可能拒答或未完成结构化输出）")
        return envelope["structured_output"]

    def observe(self, outcome):
        usage = loose_envelope(outcome.payload).get("modelUsage")
        models = sorted(usage) if isinstance(usage, dict) else []
        return {"model": "+".join(models) or None}

    def failure_hint(self, outcome):
        message = message_of(loose_envelope(outcome.payload))
        hint = known_hint("\n".join((outcome.diagnostics, message)))
        detail = f"；CLI 输出：{message}" if message else ""
        if hint is None:
            return super().failure_hint(outcome)[:-1] + detail + "。"
        return f"{self.display} 退出码 {outcome.returncode}，{hint}{detail}。"

    def provider(self, ctx, model):
        process = ctx.env
        if truthy(process.get("CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST")):
            return {"value": "unknown", "source": "env",
                    "note": "CLAUDE_CODE_PROVIDER_MANAGED_BY_HOST：服务商由宿主平台路由，无法核实"}
        settings = user_settings_env(process)
        clashes = [name for name in PROVIDER_KEYS if name in settings and name in process
                   and settings[name].strip() != process[name].strip()]
        if clashes:
            return {"value": "unknown", "source": "env",
                    "note": f"进程环境与{SETTINGS_ENV} 对 {'、'.join(clashes)} 取值不同，无法核实实际服务商"}
        env = {**process, **settings}

        def where(name):
            return f"{name}（{SETTINGS_ENV}）" if name in settings else f"{name} "

        active = [(toggle, name, endpoint) for toggle, name, endpoint in THIRD_PARTY if truthy(env.get(toggle))]
        if len(active) > 1:
            return {"value": "unknown", "source": "env",
                    "note": "同时设置了 " + "、".join(where(item[0]).strip() for item in active) + "，无法判断实际提供方"}
        if active:
            toggle, name, endpoint = active[0]
            if endpoint and (env.get(endpoint) or "").strip():
                return {"value": "unknown", "source": "env",
                        "note": f"{where(toggle)}已开启，但 {where(endpoint)}指向自定义端点或网关，无法核实实际服务商"}
            return {"value": name, "source": "env", "note": f"{where(toggle)}已开启"}
        base = (env.get("ANTHROPIC_BASE_URL") or "").strip()
        if base and not host_in(base, ANTHROPIC_HOSTS):
            return {"value": "unknown", "source": "env",
                    "note": f"{where('ANTHROPIC_BASE_URL')}指向其他地址，无法核实实际服务商"}
        return {"value": "Anthropic", "source": "adapter-fixed",
                "note": f"进程环境与{SETTINGS_ENV} 中未发现第三方提供方、网关或宿主托管变量"}


ADAPTER = ClaudeAdapter()
