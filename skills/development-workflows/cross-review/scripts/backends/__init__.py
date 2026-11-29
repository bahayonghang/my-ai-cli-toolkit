"""Backend registry.

Every module in this package except ``base`` and names starting with ``_`` must expose
``ADAPTER``: an object whose ``record`` dict is the backend's static record. A new backend is
added by dropping one module here; no other file lists adapters. ``backends`` and the docs
generator read the same records through ``records()`` and the same definitions through
``definitions()``.
"""
from __future__ import annotations

import importlib
import pkgutil

INTERNAL = "internal"

# The one set of definitions shared by the records, ``backends``, the docs generator and the
# delivery record. Availability is probed at runtime and never stored in a record; the evidence
# level is static and stored in each record.
AVAILABILITY = {
    "not-installed": {
        "zh": "PATH 中找不到该后端的可执行文件",
        "en": "the backend's executable is not on PATH",
    },
    "installed": {
        "zh": "PATH 中找到可执行文件，版本由 `--version` 探测，不代表已登录或额度可用",
        "en": "the executable is on PATH and its version is probed with `--version`; "
              "this does not mean it is logged in or has quota",
    },
    "unsupported": {
        "zh": "已安装，但后端记录写明该 CLI 无法无人值守评审，并给出原因",
        "en": "installed, but the backend record states a reason why this CLI cannot review unattended",
    },
}
EVIDENCE = {
    "live": {
        "zh": "用共享回归夹具真实运行并取得有效答复，记录日期、CLI 版本、夹具标识、model、effort 与是否命中目标行",
        "en": "a real run on the shared regression fixture returned a valid answer; the record keeps "
              "the date, CLI version, fixture id, model, effort and whether the target line was hit",
    },
    "help-only": {
        "zh": "参数只依据 CLI 帮助与厂商文档核对，没有取得有效的真实运行，并写明原因，帮助探测不会把级别提升为 live",
        "en": "flags were checked against the CLI help and vendor docs only, with the reason no valid "
              "real run exists; probing the help never raises the level to live",
    },
    "none": {
        "zh": "既没有真实运行，也没有帮助核对，并写明原因",
        "en": "neither a real run nor a help check exists; the record states why",
    },
}
STRUCTURED_OUTPUT = {
    "native-schema": {
        "zh": "CLI 按结果 JSON Schema 约束最终答复，再经共享校验",
        "en": "the CLI constrains the final answer with the result JSON Schema; shared validation follows",
    },
    "prompt-constrained": {
        "zh": "schema 内嵌在提示中，从答复严格提取唯一 JSON 对象（不做修复），再经共享校验",
        "en": "the schema is embedded in the prompt; exactly one JSON object is strictly extracted from "
              "the answer (no repair), then shared validation runs",
    },
}
PROVIDER = {
    "disclose-only": {
        "zh": "报告写明每名评审者的证据发往哪个服务商及来源（适配器固定、显式指定、环境变量或 CLI 输出）；"
              "后端名不等于服务商，服务商只披露，不拦截发送",
        "en": "each reviewer section states the provider the evidence went to and where that value came "
              "from (adapter-fixed, explicit, environment or CLI output); a backend name is not a "
              "provider, and the provider is disclosed, never used to block sending",
    },
    "unknown": {
        "zh": "适配器规则、显式 model、环境变量与 CLI 输出都无法核实服务商；用户已点名该后端，unknown 不阻止发送",
        "en": "neither the adapter rule, an explicit model, the environment nor the CLI output verifies "
              "the provider; the user named this backend, so unknown does not block sending",
    },
}
DEFAULTS = {
    "precedence": {
        "zh": "名单中用户指定的值 > 后端记录中按厂商文档检索的默认值（带来源与检索日期）> CLI 自身默认",
        "en": "the user's roster value > the record default retrieved from vendor docs (with sources "
              "and retrieval date) > the CLI's own default",
    },
    "stale": {
        "zh": "厂商更新模型后默认值会过时：打开记录中的来源链接复核声明，过时则用名单的 `model=` / `effort=` "
              "覆盖，并更新后端记录的默认值、来源与检索日期；CLI 拒绝模型时该评审者失败，不会换用其他模型",
        "en": "defaults go stale when vendors update their models: open the record's source links to "
              "re-check the claims, override with `model=` / `effort=` in the roster and update the "
              "record's defaults, sources and retrieval date; a model the CLI rejects fails that "
              "reviewer instead of switching models",
    },
}


def definitions():
    """Shared definitions in ``zh`` and ``en``: availability, evidence level, structured output,
    provider disclosure and default model / effort."""
    return {"availability": AVAILABILITY, "evidence": EVIDENCE, "structured_output": STRUCTURED_OUTPUT,
            "provider": PROVIDER, "defaults": DEFAULTS}


def load():
    """Return ``{name: adapter}`` for every registered backend, in name order."""
    found = {}
    for info in sorted(pkgutil.iter_modules(__path__), key=lambda item: item.name):
        if info.name == "base" or info.name.startswith("_"):
            continue
        module = importlib.import_module(f"{__name__}.{info.name}")
        adapter = module.ADAPTER
        name = adapter.record["name"]
        if name in found or name == INTERNAL:
            raise RuntimeError(f"duplicate backend name {name}")
        found[name] = adapter
    return found


def records():
    """Static records only; installation state and CLI versions are probed at runtime."""
    return [adapter.record for adapter in load().values()]


def names():
    """Map every accepted backend name and alias (lower case) to its canonical name."""
    table = {INTERNAL: INTERNAL}
    for name, adapter in load().items():
        table[name] = name
        for alias in adapter.record.get("aliases", ()):
            table[alias.lower()] = name
    return table
