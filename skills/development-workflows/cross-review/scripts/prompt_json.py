"""Prompt-constrained JSON: structured output for reviewer CLIs without a native JSON Schema.

The reviewer prompt embeds the published result schema and asks for exactly one JSON object.
The answer is then taken strictly: the final answer text must be that one JSON value and nothing
else. Prose before or after it, a Markdown fence, a second value, truncated JSON, duplicate keys
or NaN fail the batch with ``InvalidResult``; nothing is repaired or guessed. The extracted value
then goes through the shared ``validation.validate`` exactly like native-schema answers and
internal submissions, so the same samples classify it as invalid, unlocated or valid.

Reuse (``backends.base.PromptConstrainedAdapter`` wires the first two into an adapter):

- ``compose(prompt, schema_text, batch_text)`` builds the prompt. The batch JSON stays on the
  line right after the shared prompt's closing marker; the contract and schema follow it.
- ``extract_object(text)`` returns the single JSON value of a final answer text.
- ``jsonl_events(text)`` strictly splits a JSON Lines event stream into objects (LF only).
"""
from __future__ import annotations

import json

from validation import InvalidResult, parse

FENCE = "```"
CONTRACT = """
Output contract: this reviewer has no native schema enforcement, so the result schema is part of
this prompt. Reply with exactly one JSON object that conforms to the JSON Schema below and nothing
else: no text before or after it, no Markdown code fences, no second object. Every property the
schema lists is required and no other property is allowed. With no evidenced findings reply
{"findings": [], "limits": []}. A reply that breaks this contract is discarded, not repaired.
Result JSON Schema:
"""


def compose(prompt, schema_text, batch_text):
    """Return the reviewer prompt with the batch JSON, the output contract and the schema."""
    return f"{prompt}{batch_text}\n{CONTRACT}{schema_text.strip()}\n"


def _shape(body):
    """Name what surrounds or breaks the single JSON value, or return None when it stands alone."""
    if body[0] not in "{[":
        return "JSON 之前有多余文本" if "{" in body else "最终答复不含 JSON 对象"
    try:
        _, end = json.JSONDecoder().raw_decode(body)
    except json.JSONDecodeError as exc:
        return f"JSON 不完整或无效（第 {exc.lineno} 行第 {exc.colno} 列），不做修复"
    rest = body[end:].strip()
    if not rest:
        return None
    return "最终答复含多个 JSON 值" if rest[0] in "{[" else "JSON 之后有多余文本"


def extract_object(text):
    """Strictly take the one JSON value that must make up the whole final answer text."""
    body = text.strip() if isinstance(text, str) else ""
    if not body:
        problem = "最终答复为空"
    elif body.startswith(FENCE) or body.endswith(FENCE):
        problem = "最终答复带 Markdown 代码围栏（只接受一个裸 JSON 对象），不做修复"
    else:
        problem = _shape(body)
    if problem:
        raise InvalidResult(f"提示约束提取失败：{problem}")
    return parse(body)


def loose_objects(text):
    """Every line of ``text`` that parses as a JSON object, skipping all other lines.

    Lenient on purpose: for observation and failure hints only, never for the answer itself
    (``jsonl_events`` is the strict reader).
    """
    for line in (text or "").split("\n"):
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict):
            yield record


def jsonl_events(text):
    """Return every record of a JSON Lines stream; each non-blank LF-separated line is an object.

    Only LF separates records (a trailing CR is dropped), so Unicode line separators inside JSON
    strings never split a record. A partial or foreign line fails the batch.
    """
    if not isinstance(text, str) or not text.strip():
        raise InvalidResult("没有输出事件流")
    records = []
    for number, line in enumerate(text.split("\n"), 1):
        line = line.removesuffix("\r")
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except ValueError:
            raise InvalidResult(f"事件流第 {number} 行不是完整的 JSON 记录（输出被截断或混入其他文本）") from None
        if not isinstance(record, dict):
            raise InvalidResult(f"事件流第 {number} 行不是 JSON 对象")
        records.append(record)
    return records
