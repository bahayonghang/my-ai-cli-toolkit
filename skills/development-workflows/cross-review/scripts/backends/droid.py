"""Droid (Factory) adapter: `droid exec` at the default read-only autonomy, prompt-constrained JSON.

Droid has no native output schema. The prompt goes in through a temp file (`exec -f prompt.md`);
`-o json` prints one result object on stdout (type, subtype, is_error, duration_ms, num_turns,
result, session_id, usage). Its ``result`` text must be the single JSON answer. The object names
no model, so the provider is disclosed from the requested model ID.
"""
from __future__ import annotations

import json
import re
from urllib.parse import urlsplit

from backends.base import COMMON_HINTS, AdapterError, PromptConstrainedAdapter, base_invocation
from validation import InvalidResult, parse

PROMPT_FILE = "prompt.md"
SETTINGS_FILE = "droid-settings.json"
# Runtime settings merged for this process only (`droid --settings`): no user hooks, no cloud sync.
SETTINGS = {"hooks": {"hooksDisabled": True}, "cloudSessionSync": False}
# Tool names (llmIds) of 0.101.0 that a reviewer with the evidence in its prompt never needs. Each
# is registered unconditionally; an unknown name would fail the whole run before it starts.
DISABLED_TOOLS = ("Read", "LS", "Grep", "Glob", "Execute", "WebSearch", "FetchUrl", "Skill",
                  "TodoWrite", "GenerateDroid", "Edit", "Create", "ApplyPatch")
FACTORY_HOSTS = ("factory.ai", "factory.com")
FALLBACK = ("falling back", "fell back", "fall back to")
HELP = "droid exec --help"
MODEL_HINT = COMMON_HINTS[0][1] + "；`droid exec --help` 列出本机可用的模型 ID，BYOK 自定义模型用其中的 `custom:` ID"
DROID_HINTS = (
    (("unsupported reasoning effort",),
     "该模型不支持所请求的 effort：`droid exec --help` 的 Model details 列出各模型可选级别；"
     "用名单中的 effort= 改选，不会自动改用其他级别"),
    (("unknown tool identifier",),
     "该 droid 版本不认识适配器停用的某个工具 ID（`--disabled-tools`）：用 `droid --version` 与 "
     "`droid exec --help` 核对版本后更新后端记录"),
    (("unknown option", "unexpected argument", "unknown command", "missing value for --settings",
      "invalid runtime settings"),
     "CLI 不支持所需参数（`--settings`、`exec -f`、`-o json` 或 `--disabled-tools`）：用 `droid --version` "
     "与 `droid exec --help` 核对版本与参数"),
    (("authentication failed", "please log in", "factory_api_key", "not logged in", "unauthorized",
      "error authenticating", "401"),
     "未登录或登录失效：在终端运行 `droid` 并用 /login 登录，或设置 FACTORY_API_KEY"
     "（在 https://app.factory.ai/settings/api-keys 创建）后重跑该评审者"),
    (("invalid model", "model not found", "not available due to your organization",
      "not allowed by your organization policy"), MODEL_HINT),
    (("insufficient credits", "out of credits", "credits", "quota", "402", "payment required", "billing"),
     "Factory 额度用尽或需要付费：补充额度或等待重置后重跑该评审者；不会自动换用其他模型"),
)

RECORD = {
    "name": "droid",
    "display_name": "Droid",
    "aliases": [],
    "executable": "droid",
    "structured_output": "prompt-constrained",
    "structured_output_detail": "提示约束 JSON：Droid 没有约束输出结构的参数，schema 内嵌在提示中；从 `-o json` "
                                "结果对象的 `result` 严格提取唯一 JSON 对象（多余文本、代码围栏、多个对象或截断都令该批"
                                "失败，不做修复），再经共享校验",
    "channel": "stdout",
    "prompt_via": "file",
    "isolation": {
        "applied": [
            "临时目录（只含 schema.json、prompt.md 与 droid-settings.json；提示经 `exec -f prompt.md` 读取，"
            "不作为参数），单次非交互运行，每次新会话（不传 `-s/--session-id`、`--fork`）",
            "保持 `droid exec` 默认只读自治级别：不传 `--auto`、`--skip-permissions-unsafe`、`--mission`、"
            "`--use-spec`",
            "停用评审不需要的工具（`--disabled-tools Read,LS,Grep,Glob,Execute,WebSearch,FetchUrl,Skill,"
            "TodoWrite,GenerateDroid,Edit,Create,ApplyPatch`）：没有 shell、文件读取、联网、技能调用与写入",
            "本进程运行时设置（`droid --settings droid-settings.json`，只叠加于本次进程）：停用 hooks"
            "（`hooksDisabled`），关闭云端会话同步（`cloudSessionSync: false`）",
            "不传 `--cwd`、`-w/--worktree`、`--append-system-prompt*`、`--tag`，不进入目标仓库",
        ],
        "gaps": [
            "厂商文档列出的 `--disable-builtin-skills`、`--only-tools`（及 `--add-tools` / `--remove-tools`）"
            "不在本机 0.101.0 帮助中，未采用；只能用 `--disabled-tools` 停用 Skill 工具，内置技能本身未被移除",
            "Task 子代理工具只在配置了自定义 droid 时注册，而 `--disabled-tools` 遇到未注册的工具名会令整次运行失败，"
            "故未停用；本机有自定义 droid 时评审者仍可能派出子代理",
            "帮助没有忽略用户配置的参数：`~/.factory/settings.json`（默认模型、customModels、权限规则）、自定义 droid、"
            "用户技能与 `mcp.json` 中的 MCP 服务器仍会加载（MCP 工具未逐一停用）；`--settings` 只叠加不替换",
            "帮助没有不保存会话的参数：2026-11-29 实测，即使运行以认证失败结束，droid exec 也在 "
            "`~/.factory/sessions/<按临时目录路径命名的子目录>/` 写入会话 jsonl 与 settings.json，临时目录删除后仍保留；"
            "`cloudSessionSync: false` 是否生效无法从 `-o json` 输出核实",
            "没有操作系统级只读沙箱：只读依赖默认自治级别与停用工具，droid 进程以当前用户权限运行",
            "组织托管设置（最高自治级别、托管 hooks、模型策略）可覆盖以上控制",
        ],
    },
    "effort": {
        "supported": ["low", "medium", "high", "xhigh", "max"],
        "mapping": "`-r <level>`（`--reasoning-effort`，同名级别）；各模型可选级别不同（`droid exec --help` 的 Model "
                   "details），模型不接受时该评审者失败；BYOK 自定义模型不使用 `-r`（Factory 文档）",
    },
    "model_flag": "`-m <id>`（Factory 托管模型 ID，或 settings.json customModels 的 `custom:` ID）",
    "defaults": {
        "model": None,
        "effort": "medium",
        "sources": [
            {"url": "https://docs.factory.com/automations/code-review-ci",
             "claim": "Factory 代码审查的默认预设 deep 使用模型别名 `openai-latest-balanced`，推理强度 medium；"
                      "Factory 会随厂商更新别名背后的模型"},
            {"url": "https://docs.factory.com/droid-exec/overview",
             "claim": "`droid exec` 默认只读；`-m` 选模型、`-r` 调推理强度，可选级别取决于模型；"
                      "`-o json` 在运行结束时输出一个结果对象"},
        ],
        "retrieved": "2026-11-29",
        "note": "文档 deep 预设的别名 `openai-latest-balanced` 不在本机 0.101.0 帮助的模型列表中，2026-11-29 用共享夹具"
                "实测时 `droid exec -m openai-latest-balanced` 在认证之前即以模型被拒退出（退出码 1），故默认模型改为 CLI 默认"
                "（0.101.0 帮助为 claude-opus-4-6，可被 Factory 设置覆盖）；effort 仍取该预设的 medium",
    },
    "provider": "Factory 托管推理时记为 `Factory（模型：<ID>）`（适配器固定加模型 ID）；`custom:` BYOK 自定义模型、"
                "未指定模型（`-o json` 不报告实际模型）或 `FACTORY_API_BASE_URL` 指向非 Factory 地址时记为 unknown。"
                "只披露，不拦截",
    "auth": ["在终端运行 `droid` 用 /login 登录（凭据由 droid 保存），或设置 `FACTORY_API_KEY`（在 "
             "https://app.factory.ai/settings/api-keys 创建）；BYOK 自定义模型另用 customModels 中配置的 key"],
    "login_check": "droid",
    "help_check": HELP,
    "evidence": {
        "level": "help-only",
        "reason": "本机 droid 未登录：2026-11-29 在 Windows 上用共享夹具 double-plus-two-v1 实跑 0.101.0 两次，"
                  "默认别名 openai-latest-balanced 被拒（退出码 1）；改用 CLI 默认模型后以认证失败退出（退出码 1，"
                  "未登录且未设置 FACTORY_API_KEY），没有取得评审答复。参数依据 `droid --help` / `droid exec --help`，"
                  "`-o json` 结果对象字段与停用的工具名依据 Factory 文档与 0.101.0 程序内文本核对，未经实跑验证",
    },
    "unsupported": None,
}


def factory_host(url):
    host = (urlsplit(url).hostname or "").lower()
    return any(host == name or host.endswith("." + name) for name in FACTORY_HOSTS)


def is_custom(model):
    return bool(model) and model.lower().startswith("custom:")


def envelope_of(payload):
    """Strictly parse the single `-o json` result object Droid prints on stdout."""
    if payload is None or not payload.strip():
        raise InvalidResult("Droid 未在 stdout 输出 `-o json` 结果对象")
    try:
        envelope = parse(payload.strip())
    except InvalidResult:
        raise InvalidResult("stdout 不是 droid `-o json` 结果对象（应为单个 JSON 对象）") from None
    if not isinstance(envelope, dict):
        raise InvalidResult("stdout 不是 droid `-o json` 结果对象（应为单个 JSON 对象）")
    return envelope


def loose_message(payload):
    """The ``result`` text of a parseable result object, for hints only."""
    try:
        envelope = json.loads((payload or "").strip())
    except ValueError:
        return ""
    message = envelope.get("result") if isinstance(envelope, dict) else None
    return message if isinstance(message, str) else ""


class DroidAdapter(PromptConstrainedAdapter):
    record = RECORD

    def invocation(self, exe, ctx):
        (ctx.temp / SETTINGS_FILE).write_text(json.dumps(SETTINGS), encoding="utf-8", newline="\n")
        argv = [exe, "--settings", SETTINGS_FILE, "exec", "-f", PROMPT_FILE, "-o", "json",
                "--disabled-tools", ",".join(DISABLED_TOOLS)]
        if ctx.model:
            argv += ["-m", ctx.model]
        if ctx.effort:
            argv += ["-r", ctx.effort]
        return base_invocation(argv, ctx.prompt, self.record, prompt_file=PROMPT_FILE)

    def final_text(self, outcome, ctx):
        lowered = outcome.diagnostics.lower()
        if ctx.model and any(term in lowered for term in FALLBACK):
            raise AdapterError(f"模型被拒：Droid 没有使用请求的模型 `{ctx.model}`（stderr 报告改用其他模型）；"
                               "用名单中的 model= 指定 `droid exec --help` 列出的模型 ID，或更新后端记录中的默认值；"
                               "不会自动换用其他模型。")
        envelope = envelope_of(outcome.payload)
        if envelope.get("type") != "result":
            raise InvalidResult(f"stdout 不是 droid `-o json` 结果对象（type={envelope.get('type')}）")
        message = envelope.get("result")
        if envelope.get("is_error") or envelope.get("subtype") != "success":
            text = f"{message if isinstance(message, str) else ''}\n{outcome.diagnostics}"
            raise AdapterError(f"{self.display} 退出码 0 但报告错误（subtype={envelope.get('subtype')}），"
                               f"{self.hint_for(text)}。")
        if not isinstance(message, str):
            raise InvalidResult("`-o json` 结果对象的 result 不是字符串")
        return message

    def provider(self, ctx, model):
        base = (ctx.env.get("FACTORY_API_BASE_URL") or "").strip()
        if base and not factory_host(base):
            return {"value": "unknown", "source": "env",
                    "note": "FACTORY_API_BASE_URL 指向非 Factory 地址，无法核实实际服务商"}
        if is_custom(model):
            return {"value": "unknown", "source": "explicit",
                    "note": f"BYOK 自定义模型 `{model}` 由本机 customModels 指向自配端点，适配器不读取该配置；"
                            "`-r` 对自定义模型不生效"}
        if not model:
            return {"value": "unknown", "source": "unknown",
                    "note": "未指定 model，沿用 droid 默认模型；`-o json` 不报告实际模型，无法排除 BYOK 自定义模型"}
        return {"value": f"Factory（模型：{model}）", "source": "adapter-fixed",
                "note": "Factory 托管推理，由 Factory 路由到模型厂商"}

    def hint_for(self, text):
        lowered = text.lower()
        for terms, message in DROID_HINTS:
            if any(term in lowered for term in terms):
                return message
        hint = super().hint_for(text)
        if hint.startswith("检查 "):
            return f"检查登录（在终端运行 `droid` 后用 /login，或设置 FACTORY_API_KEY）和 `{HELP}`"
        return hint

    def failure_hint(self, outcome):
        text = f"{outcome.diagnostics}\n{loose_message(outcome.payload)}"
        return f"{self.display} 退出码 {outcome.returncode}，{self.hint_for(text)}。"

    def missing_hint(self):
        return (f"{super().missing_hint()}可用性按当前调用环境的 PATH 探测：另一个 shell 能找到 droid 不代表"
                "本环境能找到，需把 droid 所在目录加入当前调用环境的 PATH。")


ADAPTER = DroidAdapter()
