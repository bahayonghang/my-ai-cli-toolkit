"""Run one named CLI against a caller's frozen evidence and result schema.

Protocol v1 reads a JSON request on stdin. The caller owns semantic validation.
On failure, exit 2 and write one JSON diagnostic to stderr, never to stdout.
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
from backends.base import AdapterError, ReviewContext, failure_type
from executor import DEFAULT_TIMEOUT, ExecTimeout, execute, positive_timeout
from external import probe_version
from pack import PackError, parse_spec
from validation import InvalidResult, parse


class _BatchParser(argparse.ArgumentParser):
    def error(self, message):
        raise PackError(message)


class _BatchError(Exception):
    def __init__(self, error_type, reason):
        self.error_type = error_type
        super().__init__(reason)


def review(spec, packet, timeout):
    if not isinstance(packet, dict) or packet.get("protocol") != 1 or timeout <= 0:
        raise PackError("unsupported protocol or timeout")
    if not isinstance(packet.get("prompt"), str) or "schema" not in packet or "evidence" not in packet:
        raise PackError("expected a prompt, schema and evidence")
    entry = parse_spec(spec, backends.names())
    if entry["backend"] == backends.INTERNAL:
        raise PackError("an external reviewer must be named")
    adapter = backends.load()[entry["backend"]]
    if adapter.record["unsupported"]:
        raise _BatchError("unavailable", adapter.record["unsupported"])
    model = adapter.resolve(entry["model"], "model")
    effort = adapter.resolve(entry["effort"], "effort", model["applied"])
    adapter.check_effort(effort["applied"], model["applied"])
    exe = shutil.which(adapter.record["executable"])
    if not exe:
        raise _BatchError("unavailable", adapter.missing_hint())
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
            raise _BatchError(failure_type(outcome), adapter.failure_hint(outcome))
        observed = adapter.observe(outcome)
        if adapter.switched_model(ctx.model, observed):
            raise AdapterError("reviewer reported a different model")
        if observed.get("effort") and ctx.effort and observed["effort"] != ctx.effort:
            raise AdapterError("reviewer reported a different effort")
        try:
            answer = adapter.extract(outcome, ctx)
        except AdapterError as exc:
            raise _BatchError("reviewer_failed", str(exc)) from exc
        return {"protocol": 1, "answer": answer, "backend": entry["backend"],
                "cli_version": version, "model": model, "effort": effort, "observed": observed,
                "provider": adapter.final_provider(adapter.provider(ctx, ctx.model), observed),
                "isolation": adapter.isolation(ctx)}


def _fail(error_type, exc, **details):
    print(json.dumps({"error_type": error_type, "reason": str(exc), **details}), file=sys.stderr)
    return 2


def main():
    parser = _BatchParser(description=__doc__)
    parser.add_argument("--reviewer", required=True)
    parser.add_argument("--timeout", type=positive_timeout, default=DEFAULT_TIMEOUT,
                        help="Seconds per batch (default: %(default)s)")
    try:
        args = parser.parse_args()
        try:
            packet = parse(sys.stdin.buffer.read().decode("utf-8"))
        except (InvalidResult, UnicodeDecodeError) as exc:
            raise PackError(str(exc)) from exc
        result = review(args.reviewer, packet, args.timeout)
        sys.stdout.buffer.write(json.dumps(result, ensure_ascii=False).encode("utf-8"))
        return 0
    except ExecTimeout as exc:
        return _fail("timeout", exc, tree_stopped=exc.tree_stopped)
    except _BatchError as exc:
        return _fail(exc.error_type, exc)
    except (AdapterError, PackError) as exc:
        return _fail("configuration", exc)
    except InvalidResult as exc:
        return _fail("invalid_result", exc)
    except (OSError, ValueError, KeyError, TypeError, OverflowError, RecursionError) as exc:
        return _fail("bridge_error", exc)


if __name__ == "__main__":
    sys.exit(main())
