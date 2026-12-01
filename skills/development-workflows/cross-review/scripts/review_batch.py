"""Run one named CLI against a caller's frozen evidence and result schema.

Protocol v1 reads a JSON request on stdin. The caller owns semantic validation.
This entry point never collects Git evidence or selects a default reviewer.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

import backends
from backends.base import AdapterError, ReviewContext
from executor import ExecTimeout, execute
from external import probe_version
from pack import PackError, parse_spec
from validation import InvalidResult, parse


def review(spec, packet, timeout):
    if packet["protocol"] != 1 or timeout <= 0:
        raise ValueError("unsupported protocol or timeout")
    entry = parse_spec(spec, backends.names())
    if entry["backend"] == backends.INTERNAL:
        raise ValueError("an external reviewer must be named")
    adapter = backends.load()[entry["backend"]]
    if adapter.record["unsupported"]:
        raise AdapterError(adapter.record["unsupported"])
    model = adapter.resolve(entry["model"], "model")
    effort = adapter.resolve(entry["effort"], "effort", model["applied"])
    adapter.check_effort(effort["applied"], model["applied"])
    exe = shutil.which(adapter.record["executable"])
    if not exe:
        raise AdapterError(adapter.missing_hint())
    with tempfile.TemporaryDirectory(prefix="review-batch-") as directory:
        temp = Path(directory)
        schema = json.dumps(packet["schema"], ensure_ascii=True)
        (temp / "schema.json").write_text(schema, encoding="utf-8")
        ctx = ReviewContext(temp, model["applied"], effort["applied"], env=dict(os.environ))
        evidence = json.dumps(packet["evidence"], ensure_ascii=False)
        ctx.prompt = adapter.compose_prompt(packet["prompt"] + "\n", schema, evidence)
        version = probe_version(adapter, exe, temp)
        outcome = execute(adapter.invocation(exe, ctx), temp, timeout, adapter.display)
        if outcome.returncode:
            raise AdapterError(adapter.failure_hint(outcome))
        observed = adapter.observe(outcome)
        if adapter.switched_model(ctx.model, observed):
            raise AdapterError("reviewer reported a different model")
        if observed.get("effort") and ctx.effort and observed["effort"] != ctx.effort:
            raise AdapterError("reviewer reported a different effort")
        answer = adapter.extract(outcome, ctx)
        return {"protocol": 1, "answer": answer, "backend": entry["backend"],
                "cli_version": version, "model": model, "effort": effort, "observed": observed,
                "provider": adapter.final_provider(adapter.provider(ctx, ctx.model), observed),
                "isolation": adapter.isolation(ctx)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewer", required=True)
    parser.add_argument("--timeout", type=int, default=240)
    args = parser.parse_args()
    try:
        result = review(args.reviewer, parse(sys.stdin.buffer.read().decode("utf-8")), args.timeout)
    except (AdapterError, PackError, ExecTimeout, InvalidResult, OSError, ValueError,
            KeyError, TypeError) as exc:
        print(str(exc), file=sys.stderr)
        return 2
    sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
