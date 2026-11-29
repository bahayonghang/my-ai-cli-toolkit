"""Run one external reviewer from the roster against every frozen batch of a pack."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

from backends import INTERNAL
from backends.base import AdapterError, ReviewContext
from executor import ExecTimeout, execute
from pack import PackError
from validation import InvalidResult, validate


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def probe_version(adapter, exe, cwd):
    try:
        result = subprocess.run(adapter.version_argv(exe), cwd=cwd, stdin=subprocess.DEVNULL,
                                capture_output=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return None
    if result.returncode:
        return None
    text = result.stdout.decode("utf-8", "replace").strip() or result.stderr.decode("utf-8", "replace").strip()
    return text.splitlines()[0].strip() if text else None


def run_external(pack, key, timeout, adapters, names):
    """Review every batch with one roster entry; return the saved reviewer metadata."""
    entry = pack.entry(key, names)
    if entry["backend"] == INTERNAL:
        raise PackError("内部评审者由当前 agent 用 submit 逐批提交，不能用 run。")
    pack.require_intact("外发")
    adapter = adapters[entry["backend"]]
    key = entry["key"]
    pack.clear_results(key)
    record = adapter.record
    model = adapter.resolve(entry["model"], "model")
    meta = {"reviewer": key, "backend": entry["backend"], "label": entry["label"], "kind": "external",
            "started": now(), "cli_version": None, "attempted": 0, "error": None,
            "model": model,
            "effort": adapter.resolve(entry["effort"], "effort", model["applied"]),
            "provider": None, "observed": {}, "isolation": None,
            "structured_output": record["structured_output"]}
    if pack.total == 0:
        meta["note"] = "零批次，未调用 CLI"
        meta["finished"] = now()
        pack.save_meta(key, meta)
        return meta
    env = dict(os.environ)
    try:
        adapter.check_effort(meta["effort"]["applied"], model["applied"])
        exe = shutil.which(record["executable"])
        if not exe:
            raise AdapterError(adapter.missing_hint())
        with tempfile.TemporaryDirectory(prefix="cross-review-") as directory:
            temp = Path(directory)
            (temp / "schema.json").write_text(pack.schema_text(), encoding="utf-8", newline="\n")
            meta["cli_version"] = probe_version(adapter, exe, temp) or "未知（--version 未返回版本）"
            ctx = ReviewContext(temp, meta["model"]["applied"], meta["effort"]["applied"], env=env)
            meta["provider"] = adapter.provider(ctx, ctx.model)
            meta["isolation"] = adapter.isolation(ctx)
            prompt, schema = pack.prompt(), pack.schema_text()
            for number in range(1, pack.total + 1):
                print(f"{key} {number}/{pack.total}", file=sys.stderr, flush=True)
                meta["attempted"] = number
                text = pack.checked_batch_text(number)
                ctx.prompt = adapter.compose_prompt(prompt, schema, text)
                try:
                    outcome = execute(adapter.invocation(exe, ctx), temp, timeout, adapter.display)
                except ExecTimeout as exc:
                    pack.save_batch(key, number, {"status": "error", "error": str(exc)})
                    raise AdapterError(str(exc)) from None
                observed = {k: v for k, v in adapter.observe(outcome).items() if v}
                meta["observed"].update(observed)
                if outcome.returncode:
                    message = adapter.failure_hint(outcome)
                    pack.save_batch(key, number, {"status": "error", "error": message})
                    raise AdapterError(message)
                switched = adapter.switched_model(ctx.model, observed)
                if switched:
                    message = (f"模型被拒：{adapter.display} 没有使用请求的模型 `{ctx.model}`（CLI 输出报告 "
                               f"`{switched}`）；用名单中的 model= 指定该 CLI 可用的模型，或更新后端记录中的"
                               "默认值；不会自动换用其他模型。")
                    pack.save_batch(key, number, {"status": "error", "error": message})
                    raise AdapterError(message)
                try:
                    result = validate(adapter.extract(outcome, ctx), pack.batch(number))
                    result["status"] = "valid"
                except InvalidResult as exc:
                    result = {"status": "invalid",
                              "error": f"{adapter.display} 答复不符合结果 schema，丢弃该批：{exc}"}
                pack.save_batch(key, number, result)
    except AdapterError as exc:
        meta["error"] = str(exc)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        meta["error"] = f"{type(exc).__name__}：请检查 CLI、输入和最终答复。"
    if meta["provider"]:
        meta["provider"] = adapter.final_provider(meta["provider"], meta["observed"])
    meta["finished"] = now()
    pack.save_meta(key, meta)
    return meta
