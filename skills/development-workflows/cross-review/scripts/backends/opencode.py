"""OpenCode adapter: ``opencode run`` with a server private to this run, prompt-constrained JSON.

OpenCode 2.4.2 has no native output schema and no read-only flag. Each batch runs
``opencode run --standalone --format json --agent plan`` in the temp dir. ``--standalone`` starts a
server that belongs to this run alone, so the user's background service and any ``--server`` URL
are never contacted; that server is a child of the run and ends with it. The prompt goes in on
stdin (``run`` reads a redirected stdin in full when no message argument is given), and stdout
carries JSON Lines events: ``step_start`` / ``step_finish`` (with the finish reason), ``text``,
``tool_use``, ``retry``, ``background_wait`` and ``error``. The final answer is the text of the
last assistant message, i.e. the ``messageID`` of the last step or text event.

Read-only behaviour comes from a project config written into the temp dir only for this run
(``.opencode/opencode.json``): every permission is denied for all agents and for ``plan``, and
policies hard-deny tool use and remove MCP servers, skills and web search. ``run`` takes its
working directory from ``PWD`` before the real cwd, so ``PWD`` is pinned to the temp dir.
"""
from __future__ import annotations

import json
import re

from backends.base import COMMON_HINTS, AdapterError, PromptConstrainedAdapter, base_invocation
from prompt_json import jsonl_events
from validation import InvalidResult

DENY_ALL = {"action": "*", "resource": "*", "effect": "deny"}
# Session-only project config; it lives in the temp dir and never touches the user's config.
RUN_CONFIG = {
    "$schema": "https://opencode.ai/config.json",
    "permissions": [DENY_ALL],
    "agents": {"plan": {"permissions": [DENY_ALL]}},
    "policies": [
        {"action": "tool.use", "resource": "*", "effect": "deny"},
        {"action": "mcp.use", "resource": "*", "effect": "deny"},
        {"action": "skill.use", "resource": "*", "effect": "deny"},
        {"action": "websearch.use", "resource": "*", "effect": "deny"},
    ],
    "snapshots": False,
}
ISOLATION_ARGS = ("run", "--standalone", "--format", "json", "--agent", "plan", "--archived",
                  "--title", "cross-review")
# Model selectors are ``provider/model`` with an optional ``#variant`` (provider has no / or #).
MODEL_REF = re.compile(r"[^/#]+/[^#]+(?:#[^#]+)?")
STEP_EVENTS = ("step_start", "step_finish", "text")
NO_MODEL_NOTE = "未施加（需指定模型）：OpenCode 的 effort 只能以 `#variant` 附在显式 model= 上"

RECORD = {
    "name": "opencode",
    "display_name": "OpenCode",
    "aliases": [],
    "executable": "opencode",
    "structured_output": "prompt-constrained",
    "structured_output_detail": "提示约束 JSON：OpenCode 没有约束输出结构的参数，schema 内嵌在提示中；从 "
                                "`--format json` 事件流最后一条助手消息的文本严格提取唯一 JSON 对象（多余文本、"
                                "代码围栏、多个对象、截断或非 stop 结束都令该批失败，不做修复），再经共享校验",
    "channel": "stdout",
    "prompt_via": "stdin",
    "isolation": {
        "applied": [
            "临时目录（只含 schema.json 与本次运行的 `.opencode/opencode.json`；提示经 stdin，不用消息参数或 "
            "`--file`），并把 `PWD` 设为该目录（2.4.2 的 `run` 先按 `PWD` 定位工作目录），不进入目标仓库",
            "`run` 单次运行，私有服务（`--standalone`：本次运行私有的服务进程，随 run 退出），不连接默认后台服务，"
            "不传 `--server`",
            "`--format json`：答复取自 stdout 的 JSON 事件流",
            "内置 plan agent（`--agent plan`，不编辑普通项目文件）",
            "仅对本次运行生效的项目配置（临时目录 `.opencode/opencode.json`，不改用户配置）：全局与 plan agent "
            "的权限 deny 全部动作（读取、编辑、shell、子代理、技能、网页、外部目录、MCP 工具）；policies 硬拒 "
            "`tool.use`，并移除 MCP 服务器（`mcp.use`）、技能（`skill.use`）与网页搜索（`websearch.use`）；"
            "关闭快照（`snapshots: false`）",
            "无人值守：不传 `--auto`；`run` 自动拒绝权限请求、取消问题与输入请求，不会停下等待审批",
            "会话以归档方式创建（`--archived`，标题 `cross-review`），不续接已有会话（不传 `--continue`、"
            "`--session`、`--fork`、`--worktree`）",
        ],
        "gaps": [
            "OpenCode 没有只读沙箱或移除工具的参数：只读依赖上述 deny 与 policy 规则，模型可能仍看到工具清单"
            "（调用被拒），OpenCode 进程以当前用户权限运行",
            "无法忽略用户级配置：系统与全局 `~/.config/opencode` 配置、上级目录与 `~/.opencode` 中的配置、"
            "用户级 AGENTS.md 等指令文件、`~/.claude` / `~/.agents` 目录内容与插件仍会加载；插件代码不受 policy "
            "沙箱约束（未用 `plugin.use` 拒绝，以免停用内置服务商插件）；更高权威配置中显式的 allow 策略可解除本次的 deny",
            "会话无法设为临时：每批在 OpenCode 数据库保存一个归档会话（`opencode session list` 仍会列出，可用 "
            "`opencode session delete <id>` 删除）",
            "单批超时由公共执行器停止本次 run 的进程树（含私有服务）；已发往服务商的请求无法撤回，超时提示不区分卡住原因",
        ],
    },
    "effort": {
        "supported": ["low", "medium", "high", "xhigh", "max"],
        "mapping": "以 `#<level>` 附在显式模型上（`-m <provider/model>#<level>`）；未指定 model 时不施加。"
                   "variant 名取自该模型目录，并非每个模型都有全部级别；未知 variant 由 OpenCode 报模型解析错误，"
                   "按“模型被拒”提示，不换用其他 variant",
    },
    "model_flag": "`-m <provider/model>`（须含 provider 前缀；未指定时沿用 OpenCode 配置的默认模型，"
                  "未配置时取最新可用模型）",
    "defaults": {
        "model": None,
        "effort": None,
        "sources": [
            {"url": "https://opencode.ai/docs/models/",
             "claim": "`opencode run --model provider/model` 只改本次运行；未指定时用配置的 `model`，否则回落到最新可用"
                      "模型；variant 以 `#variant` 附在模型上，名称取自模型目录，low / high / max 并非每个模型都有，"
                      "未知 variant 产生模型解析错误（已对照本机 2.4.2 帮助：`--model provider/model#variant`）"},
            {"url": "https://opencode.ai/docs/cli/commands",
             "claim": "`run` 支持 `--standalone` 私有服务、`--format json` 换行分隔 JSON、`--agent`、`--archived`"
                      "（会话仍保存，`opencode session list` 可见）"},
        ],
        "retrieved": "2026-11-29",
        "note": "OpenCode 是多服务商 CLI，文档没有面向代码审查的模型推荐：model 沿用 OpenCode 配置；effort 只能以 "
                "`#variant` 附在显式模型上且可用 variant 随模型而异，故默认不施加（与 cross-review 规格的默认值初稿一致）",
    },
    "provider": "`model=` 为 `provider/model` 时取第一个 `/` 之前的 provider（显式指定）；未指定 model 时为 "
                "unknown：OpenCode 按其配置选择模型，2.4.2 的 `--format json` 事件不报告实际模型或提供方。只披露，不拦截",
    "auth": ["`opencode auth login <provider>` 保存的凭据，或该服务商的 API key 环境变量（私有服务读取本次运行的"
             "环境）；适配器不改用户配置，认证沿用本机设置"],
    "login_check": "opencode auth list",
    "help_check": "opencode run --help",
    "evidence": {
        "level": "help-only",
        "date": "2026-11-29",
        "cli_version": "opencode v2.4.2",
        "fixture": "double-plus-two-v1",
        "reason": "2026-11-29 用共享夹具 double-plus-two-v1 实测一次（Windows，opencode v2.4.2，未指定 model / "
                  "effort，沿用 OpenCode 配置）：参数、私有服务与临时项目配置均被接受，提示经 stdin 送达，但 CLI 以退出码 1 "
                  "报告 OpenCode 免费额度已用尽（Free usage limit reached），本机未连接其他服务商，没有答复，不能计为 live。"
                  "运行后用户已有的后台服务（`opencode serve --service`）仍在运行，未残留本次的私有服务进程；"
                  "这次运行以额度错误结束而不是超时，单批超时停止本次 run 只在替身 CLI 上验证，真实 CLI 的超时取消未观测；"
                  "参数依据 2.4.2 帮助与源码",
    },
    "unsupported": None,
}

LOGIN_HINT = ("登录失效或未登录：用 `opencode auth login <provider>` 登录或设置该服务商的 API key 环境变量，"
              "再用 `opencode auth list` 确认")
OPENCODE_HINTS = (
    (re.compile(r"model unavailable: "), COMMON_HINTS[0][1] + "；`opencode models` 列出本机可用模型"),
    (re.compile(r"variant unavailable for "),
     "模型被拒：该模型没有 effort= 对应的 `#variant`，换用该模型支持的级别或去掉 effort=；不会自动换用其他模型或 variant"),
    (re.compile(r"no model is available for session"),
     "OpenCode 没有可用模型：先用 `opencode auth login <provider>` 连接服务商，或在名单中用 "
     "`model=<provider>/<model>` 指定"),
    (re.compile(r"usage limit reached|subscribe to opencode go"),
     "额度用尽：OpenCode 免费额度已用完；用 `opencode auth login <provider>` 连接服务商并以 "
     "`model=<provider>/<model>` 指定，或订阅 OpenCode Go 后重跑该评审者"),
    (re.compile(r"\b401\b|unauthorized|not logged in|authentication required|invalid api key|invalid x-api-key"),
     LOGIN_HINT),
)


def scan_errors(payload):
    """Messages of ``error`` events on stdout; lenient, for hints after a non-zero exit."""
    messages = []
    for line in (payload or "").split("\n"):
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict) and record.get("type") == "error":
            messages.append(error_message(record))
    return messages


def error_message(record):
    error = record.get("error")
    if isinstance(error, dict) and isinstance(error.get("message"), str):
        return error["message"]
    return str(error or record.get("message") or "")


def excerpt(messages):
    text = " ".join(" ".join(messages).split())
    return text[:200] + ("…" if len(text) > 200 else "")


def message_of(record):
    part = record.get("part")
    if record["type"] in STEP_EVENTS and isinstance(part, dict) and isinstance(part.get("messageID"), str):
        return part["messageID"]
    return None


class OpenCodeAdapter(PromptConstrainedAdapter):
    record = RECORD
    # external.run_external resolves model before effort; the effort exists only as a model variant.
    _model = None

    def resolve(self, requested, kind):
        value = super().resolve(requested, kind)
        if kind == "model":
            self._model = value["applied"]
        elif value["applied"]:
            if not self._model:
                value = {**value, "applied": None, "source": "cli-default", "note": NO_MODEL_NOTE}
            elif "#" not in self._model:
                value["note"] = f"以 `#{value['applied']}` 附在模型上（`-m {self._model}#{value['applied']}`）"
        return value

    def check_effort(self, effort):
        super().check_effort(effort)
        model = self._model
        if model and not MODEL_REF.fullmatch(model):
            raise AdapterError(f"OpenCode 的 model= 须为 `provider/model`（可选 `#variant`），收到 `{model}`；"
                               "`opencode models` 列出可用模型。未调用 CLI。")
        if effort and model and "#" in model:
            raise AdapterError("model= 已带 `#variant`，不能再用 effort= 指定 variant；二者保留其一后重跑。未调用 CLI。")

    def invocation(self, exe, ctx):
        folder = ctx.temp / ".opencode"
        folder.mkdir(exist_ok=True)
        (folder / "opencode.json").write_text(json.dumps(RUN_CONFIG, indent=2) + "\n", encoding="utf-8",
                                              newline="\n")
        argv = [exe, *ISOLATION_ARGS]
        if ctx.model:
            argv += ["-m", f"{ctx.model}#{ctx.effort}" if ctx.effort else ctx.model]
        return base_invocation(argv, ctx.prompt, self.record, env={"PWD": str(ctx.temp)})

    def final_text(self, outcome, ctx):
        records = jsonl_events(outcome.payload)
        for number, record in enumerate(records, 1):
            if not isinstance(record.get("type"), str):
                raise InvalidResult(f"事件流第 {number} 条记录不是 OpenCode 事件（缺少 type）")
        errors = [error_message(record) for record in records if record["type"] == "error"]
        if errors:
            hint = self.hint_for("\n".join(errors) + "\n" + outcome.diagnostics)
            raise AdapterError(f"{self.display} 输出报告错误，{hint}；CLI 报告：{excerpt(errors)}。")
        final = None
        for record in records:
            final = message_of(record) or final
        if final is None:
            raise InvalidResult("事件流中没有助手消息")
        parts = [record["part"] for record in records if message_of(record) == final]
        finished = [part for part in parts if part.get("type") == "step-finish"]
        if finished:
            reason = finished[-1].get("reason")
            if reason == "length":
                raise InvalidResult("答复被截断（模型达到输出 token 上限）")
            if reason != "stop":
                raise InvalidResult(f"最终助手消息未正常结束（reason={reason}）")
        texts = [part for part in parts if part.get("type") == "text"]
        if not texts:
            raise InvalidResult("最终助手消息没有文本")
        if not all(isinstance(part.get("text"), str) for part in texts):
            raise InvalidResult("最终助手消息的文本不是字符串")
        # Live text and the post-run reconcile of the same part arrive as consecutive slices.
        return "".join(part["text"] for part in texts)

    def provider(self, ctx, model):
        if model and "/" in model:
            return {"value": model.split("/", 1)[0], "source": "explicit",
                    "note": "取自 model= 的 provider/model 前缀"}
        return {"value": "unknown", "source": "unknown",
                "note": "未指定 model=：OpenCode 按其配置选择模型，`--format json` 事件不报告实际模型或提供方"}

    def hint_for(self, text):
        lowered = text.lower()
        for pattern, message in OPENCODE_HINTS:
            if pattern.search(lowered):
                return message
        return super().hint_for(text)

    def failure_hint(self, outcome):
        # Model text may repeat evidence words; only stderr and reported error events are matched.
        errors = scan_errors(outcome.payload)
        hint = self.hint_for(outcome.diagnostics + "\n" + "\n".join(errors))
        detail = f"；CLI 报告：{excerpt(errors)}" if errors else ""
        return f"{self.display} 退出码 {outcome.returncode}，{hint}{detail}。"


ADAPTER = OpenCodeAdapter()
