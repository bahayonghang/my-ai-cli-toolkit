"""Shared adapter behaviour. Concrete adapters override ``invocation`` and, when needed, the
answer extraction, observation, provider and hint hooks. CLIs without a native JSON Schema
derive from ``PromptConstrainedAdapter`` (see ``prompt_json``).

Static record fields (one dict per adapter, read by ``backends`` and the docs generator):

- ``name``, ``display_name``, ``aliases``, ``executable``
- ``structured_output`` (``native-schema`` or ``prompt-constrained``) and its detail text
- ``channel`` (``file`` or ``stdout``) and ``prompt_via`` (``stdin`` or ``file``)
- ``isolation``: ``applied`` and ``gaps`` lists
- ``effort``: ``supported`` canonical levels and the ``mapping`` text
- ``model_flag``: how ``model=`` reaches the CLI
- ``defaults``: ``model`` / ``effort`` (``None`` keeps the CLI default), ``sources`` (url + claim),
  ``retrieved`` date and an optional ``note``
- ``provider``: the disclosure rule
- ``auth``, ``login_check``, ``help_check``
- ``evidence``: ``level`` (live / help-only / none) with ``date``, ``cli_version``, ``fixture``,
  ``model``, ``effort``, ``hit_target`` for live, or ``reason`` otherwise; help-only also carries
  ``date`` and, when a fixture run was attempted, ``cli_version`` and ``fixture``
- ``unsupported``: ``None`` or the reason this CLI cannot review unattended
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import prompt_json
from executor import Invocation
from validation import InvalidResult, parse

SOURCE_LABELS = {
    "user": "用户指定",
    "skill-default": "技能默认",
    "cli-default": "CLI 默认",
    "observed": "CLI 输出",
    "adapter-fixed": "适配器固定",
    "explicit": "显式指定",
    "env": "环境变量",
    "unknown": "无法核实",
}
MODEL_REJECTED = "模型被拒：用名单中的 model= 指定该 CLI 可用的模型，或更新后端记录中的默认值；不会自动换用其他模型"


def phrases(*terms):
    """One pattern matching any of the literal, lower-case ``terms`` (hint tables match lowered text)."""
    return re.compile("|".join(re.escape(term) for term in terms))


def match_hint(hints, text):
    """The message of the first ``(pattern, message)`` whose pattern occurs in lowered ``text``."""
    lowered = text.lower()
    return next((message for pattern, message in hints if pattern.search(lowered)), None)


QUOTA = phrases("insufficient_quota", "quota", "402", "payment required", "out of credits")
RATE_LIMIT = phrases("rate limit", "429", "too many requests")
AUTH = phrases("unauthorized", "401", "not logged in", "authentication required", "please log in",
               "login required")


def failure_type(outcome):
    """Only exact standalone transport codes can authorize an explicit network retry."""
    diagnostic = outcome.diagnostics.strip()
    if diagnostic in ("ECONNRESET", "EAI_AGAIN", "ETIMEDOUT") and outcome.banner == outcome.diagnostics:
        return "network"
    # The first line is the diagnostic; model-selection errors can append a model list.
    headline = diagnostic.partition("\n")[0].strip().lower().removeprefix("error:").strip()
    code = headline.partition(":")[0].strip()
    if AUTH.fullmatch(code):
        return "auth"
    if code == "resource_exhausted" or QUOTA.fullmatch(code) or RATE_LIMIT.fullmatch(code):
        return "quota"
    if re.fullmatch(r"invalid (?:model selection|effort)(?: \([^\r\n]*\))?(?::.*)?", headline):
        return "configuration"
    return "reviewer_failed"


# Hint tables are ``(compiled pattern, message)`` pairs searched in lower-cased CLI text. An
# adapter's own ``hints`` are tried before these.
COMMON_HINTS = (
    (phrases("model_not_found", "model not found", "unknown model", "does not exist", "invalid model",
             "unsupported model", "model is not supported", "not a valid model"), MODEL_REJECTED),
    (QUOTA, "额度用尽或需要付费，补充额度后重跑该评审者"),
    (RATE_LIMIT, "达到用量限制，稍后重跑该评审者"),
    (AUTH, "登录失效或未登录"),
    (phrases("unexpected argument", "unknown option", "unrecognized option", "unknown flag",
             "unknown feature flag"), "CLI 不支持所需参数，检查版本与帮助"),
    (phrases("context window", "context length", "maximum context"), "超过上下文窗口"),
)


class AdapterError(Exception):
    """A reviewer-level failure with an actionable hint (missing CLI, bad effort, CLI error)."""


@dataclass
class ReviewContext:
    temp: Path
    model: str | None
    effort: str | None
    prompt: str = ""
    env: dict = field(default_factory=dict)


class Adapter:
    record: dict = {}
    hints: tuple = ()  # adapter-specific ``(pattern, message)`` pairs, tried before COMMON_HINTS

    @property
    def name(self):
        return self.record["name"]

    @property
    def display(self):
        return self.record["display_name"]

    def supported_efforts(self):
        return tuple(self.record["effort"]["supported"])

    def version_argv(self, exe):
        return [exe, "--version"]

    def compose_prompt(self, prompt, schema_text, batch_text):
        return prompt + batch_text

    def invocation(self, exe, ctx):  # pragma: no cover - every adapter overrides it
        raise NotImplementedError

    def extract(self, outcome, ctx):
        """Return the parsed answer object; raise ``InvalidResult`` for a bad answer."""
        if outcome.payload is None:
            raise InvalidResult(f"{self.display} 未生成最终答复")
        return parse(outcome.payload)

    def observe(self, outcome):
        """Values the CLI reported about itself: ``{"model", "effort", "provider"}`` or empty."""
        return {}

    def provider(self, ctx, model):
        return {"value": "unknown", "source": "unknown"}

    def switched_model(self, requested, observed):
        """The model the CLI reports answering with when it is not ``requested``, else ``None``.

        The caller fails the reviewer instead of reporting a model that did not run. The default
        never reports a switch: adapters whose CLI output names the answering model opt in (see
        ``model_switched``), and adapters that detect a fallback themselves raise in ``extract``.
        """
        return None

    def final_provider(self, disclosure, observed):
        """Disclosure to keep once the batches ran; ``observed`` merges every ``observe`` result.

        The default keeps the pre-run disclosure. Adapters whose provider is only verifiable from
        CLI output return ``observed_provider(disclosure, observed)``.
        """
        return disclosure

    def isolation(self, ctx):
        return {"applied": list(self.record["isolation"]["applied"]),
                "gaps": list(self.record["isolation"]["gaps"])}

    def resolve(self, requested, kind, model=None):
        """Pick the applied value: roster value > record default > CLI default.

        ``model`` is the already-resolved applied model, passed when ``kind`` is ``effort``.
        """
        defaults = self.record["defaults"]
        if requested:
            return {"requested": requested, "applied": requested, "source": "user"}
        if defaults.get(kind):
            return {"requested": None, "applied": defaults[kind], "source": "skill-default",
                    "retrieved": defaults.get("retrieved")}
        return {"requested": None, "applied": None, "source": "cli-default"}

    def check_effort(self, effort, model=None):
        """Refuse an effort (or, for some CLIs, an effort/model pair) before any CLI call."""
        if effort and effort not in self.supported_efforts():
            choices = "、".join(self.supported_efforts()) or "无（该 CLI 不接受 effort）"
            raise AdapterError(f"{self.display} 不支持 effort={effort}；可选级别：{choices}。"
                               "未调用 CLI。")

    def hint_for(self, text):
        """Map CLI error text to an actionable hint: ``hints``, then COMMON_HINTS, then the checks."""
        return match_hint(self.hints, text) or match_hint(COMMON_HINTS, text) or self.default_hint()

    def default_hint(self):
        return f"检查 {self.record['login_check']} 和 {self.record['help_check']}"

    def failure_hint(self, outcome):
        text = outcome.diagnostics + "\n" + (outcome.payload or "")[-4096:]
        return f"{self.display} 退出码 {outcome.returncode}，{self.hint_for(text)}。"

    def missing_hint(self):
        exe = self.record["executable"]
        return (f"PATH 中找不到本地 {exe}。安装后在同一终端运行 `{exe} --version` 确认，"
                f"再用 `{self.record['login_check']}` 检查登录，然后重跑该评审者。")


class PromptConstrainedAdapter(Adapter):
    """Base for CLIs without native schema output (``structured_output: prompt-constrained``).

    ``compose_prompt`` embeds the result schema and the one-object contract after the batch, and
    ``extract`` strictly takes the single JSON value from ``final_text``; the caller then runs the
    shared ``validation.validate``. Override ``final_text`` to unwrap the CLI's envelope or event
    stream: raise ``InvalidResult`` for a bad answer (that batch fails) and ``AdapterError`` for an
    error the CLI reported in its output (the reviewer stops). The default reads plain text.
    """

    def compose_prompt(self, prompt, schema_text, batch_text):
        return prompt_json.compose(prompt, schema_text, batch_text)

    def final_text(self, outcome, ctx):
        if outcome.payload is None:
            raise InvalidResult(f"{self.display} 未生成最终答复")
        return outcome.payload

    def extract(self, outcome, ctx):
        return prompt_json.extract_object(self.final_text(outcome, ctx))


def observed_provider(disclosure, observed):
    """Disclose the provider the CLI output reported: it replaces ``unknown`` (source observed),
    and a different value is noted beside an explicit or fixed one. Disclosure never blocks."""
    reported = observed.get("provider")
    if not reported:
        return disclosure
    if disclosure.get("source") == "unknown":
        return {"value": reported, "source": "observed", "note": "CLI 输出报告的实际提供方"}
    if str(disclosure.get("value", "")).lower() != str(reported).lower():
        note = f"CLI 输出报告的提供方为 `{reported}`，与该值不一致"
        return {**disclosure, "note": "；".join(filter(None, (disclosure.get("note"), note)))}
    return disclosure


def model_switched(requested, reported):
    """The reported model name when it does not contain the requested one, else ``None``.

    ``requested`` may carry a ``provider/`` prefix or a ``:thinking`` suffix; an alias the CLI
    expands (``sonnet`` reported as ``claude-sonnet-…``) still matches. Glob patterns are not checked.
    """
    if not requested or not reported:
        return None
    wanted = requested.rsplit("/", 1)[-1].split(":", 1)[0].strip().lower()
    if not wanted or any(char in wanted for char in "*?["):
        return None
    return None if wanted in reported.lower() else reported


def inline_schema(text, safe, refusal):
    """Minify a JSON schema for an argv value; refuse text a Windows ``.cmd`` shim could alter.

    ``safe`` is the adapter's allowed-character pattern and ``refusal`` its error message.
    """
    compact = json.dumps(json.loads(text), separators=(",", ":"), ensure_ascii=True)
    if not safe.fullmatch(compact):
        raise AdapterError(refusal)
    return compact


def host_in(url, domains):
    """True when the hostname of ``url`` is one of ``domains`` or a subdomain of one.

    A prefix match on the URL text would accept ``https://api.openai.com.example``; only the
    parsed hostname counts. A value without a scheme or with a malformed host is never a match.
    """
    try:
        host = (urlsplit(url).hostname or "").lower()
    except ValueError:
        return False
    return any(host == name or host.endswith("." + name) for name in domains)


def base_invocation(argv, prompt, record, **extra):
    return Invocation(argv=argv, prompt=prompt, prompt_via=record["prompt_via"],
                      channel=record["channel"], **extra)
