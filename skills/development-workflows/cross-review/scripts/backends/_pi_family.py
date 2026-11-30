"""Shared adapter for Pi and its fork OMP: print mode with the JSON event stream.

Both CLIs take the prompt on stdin with ``-p --mode json`` and write a session header and the
run's events as JSON Lines on stdout; the answer is the last assistant ``message_end`` event.
Each subclass sets ``record``, ``isolation_flags``, ``hints`` and ``event_label`` and overrides
``answer_parts`` or ``observe`` where its events differ. The leading underscore keeps the
registry from treating this module as a backend.
"""
from __future__ import annotations

import re

from backends.base import (AdapterError, PromptConstrainedAdapter, base_invocation, model_switched,
                           observed_provider)
from prompt_json import jsonl_events, loose_objects
from validation import InvalidResult

SAFE_VALUE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,99}")


def is_assistant_end(record):
    message = record.get("message")
    return (record.get("type") == "message_end" and isinstance(message, dict)
            and message.get("role") == "assistant")


def final_assistant(records):
    """The last completed assistant message of an event stream, or None."""
    found = None
    for record in records:
        if is_assistant_end(record):
            found = record["message"]
    return found


def scan_final(payload):
    """Lenient variant for observation and hints: lines that are not JSON objects are skipped."""
    return final_assistant(loose_objects(payload))


def safe(value):
    return value.strip() if isinstance(value, str) and SAFE_VALUE.fullmatch(value.strip()) else None


class PiFamilyAdapter(PromptConstrainedAdapter):
    isolation_flags: tuple = ()
    event_label = ""

    def invocation(self, exe, ctx):
        argv = [exe, "-p", "--mode", "json", *self.isolation_flags]
        if ctx.model:
            argv += ["--model", ctx.model]
        if ctx.effort:
            argv += ["--thinking", ctx.effort]
        return base_invocation(argv, ctx.prompt, self.record)

    def answer_parts(self, message):
        """Text the CLI presents as the answer, in order; Pi uses the text blocks."""
        return [block.get("text") for block in message.get("content") or []
                if isinstance(block, dict) and block.get("type") == "text"]

    def final_text(self, outcome, ctx):
        records = jsonl_events(outcome.payload)
        for number, record in enumerate(records, 1):
            if not isinstance(record.get("type"), str):
                raise InvalidResult(f"事件流第 {number} 条记录不是 {self.event_label} 事件（缺少 type）")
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
        parts = self.answer_parts(message)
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
                "note": f"未显式指定提供方；{self.display} 按本机配置选择，事件流未报告提供方"}

    def final_provider(self, disclosure, observed):
        return observed_provider(disclosure, observed)

    def switched_model(self, requested, observed):
        return model_switched(requested, observed.get("model"))

    def failure_hint(self, outcome):
        # The event stream echoes the prompt, so only stderr and the reported error are matched.
        message = scan_final(outcome.payload) or {}
        text = f"{outcome.diagnostics}\n{message.get('errorMessage') or ''}"
        return f"{self.display} 退出码 {outcome.returncode}，{self.hint_for(text)}。"
