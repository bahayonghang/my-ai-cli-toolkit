"""Shared harness for cross-review CLI tests.

Each test gets a temporary Git repository and a bin directory of stand-in CLIs. PATH holds only
that bin directory plus the directories of git, Python and the OS shell, so a test can never
reach a real reviewer CLI by accident. Stand-ins record argv, stdin, working directory and the
files placed there into ``RECEIPTS/<name>.jsonl``.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).resolve().parent / "fixtures"
REAL_CLIS = ("codex", "claude", "grok", "agy", "pi", "omp", "opencode", "droid")
# Independent list of flags that would let a reviewer act without asking.
FORBIDDEN_ARGS = (
    "--dangerously-bypass-approvals-and-sandbox", "--dangerously-skip-permissions",
    "--approve-for-me", "--full-auto", "--yolo", "--auto-approve", "--skip-permissions",
    "--skip-permissions-unsafe", "--allow-all", "--allow-all-tools", "bypassPermissions",
    "danger-full-access", "--dangerously-bypass-hook-trust",
)

PRELUDE = r'''
import json, os, sys, time
from pathlib import Path
argv = sys.argv[1:]
if argv in (["--version"], ["-v"], ["version"]):
    with open(os.path.join(os.environ["RECEIPTS"], NAME + ".version.jsonl"), "a", encoding="utf-8") as handle:
        handle.write(json.dumps(argv) + "\n")
    print(VERSION)
    sys.exit(0)
STDIN = sys.stdin.read()
MODE = os.environ.get("FAKE_" + KEY + "_MODE", "ok")
receipt = {"argv": argv, "stdin": STDIN, "cwd": os.getcwd(), "files": {}}
for entry in sorted(os.listdir(".")):
    path = Path(entry)
    if path.is_file() and path.stat().st_size < 2_000_000:
        receipt["files"][entry] = path.read_text(encoding="utf-8", errors="replace")
with open(os.path.join(os.environ["RECEIPTS"], NAME + ".jsonl"), "a", encoding="utf-8") as handle:
    handle.write(json.dumps(receipt) + "\n")


def payload():
    path = os.environ.get("FAKE_" + KEY + "_PAYLOAD")
    return Path(path).read_text(encoding="utf-8") if path else '{"findings": [], "limits": []}'


def prompt_text():
    return STDIN or "".join(receipt["files"].values())


def evidence():
    marker = "Return the requested JSON structure.\n"
    text = prompt_text()
    return json.loads(text.split(marker, 1)[1].strip().split("\n", 1)[0])["evidence"]


if MODE == "fail":
    sys.stderr.write(os.environ.get("FAKE_" + KEY + "_STDERR", "fixture failure\n"))
    sys.exit(int(os.environ.get("FAKE_" + KEY + "_EXIT", "8")))
if MODE == "slow":
    time.sleep(30)
'''

CODEX_BODY = r'''
out = argv[argv.index("-o") + 1]
model = argv[argv.index("-m") + 1] if "-m" in argv else "fixture-default"
effort = next((a.split("=", 1)[1] for a in argv if a.startswith("model_reasoning_effort=")), "medium")
sys.stderr.write(f"model: {model}\nprovider: openai\nreasoning effort: {effort}\n")
if MODE == "bad":
    Path(out).write_text("bad", encoding="utf-8")
elif MODE != "missing":
    Path(out).write_text(payload(), encoding="utf-8")
'''


# Stand-in for `claude -p --output-format json`, shared by the Claude Code and panel tests.
CLAUDE_VERSION = "2.1.332 (Claude Code)"
CLAUDE_BODY = r'''
def flag(name, default=None):
    return argv[argv.index(name) + 1] if name in argv else default


with open(os.path.join(os.environ["RECEIPTS"], NAME + ".env.jsonl"), "a", encoding="utf-8") as handle:
    handle.write(json.dumps({"CLAUDE_CODE_EFFORT_LEVEL": os.environ.get("CLAUDE_CODE_EFFORT_LEVEL")}) + "\n")
calls = len(Path(os.environ["RECEIPTS"], NAME + ".jsonl").read_text(encoding="utf-8").splitlines())
model = flag("--model", "fixture-default")
served = {"opus": "claude-opus-5-5"}.get(model, model)
usage = '"modelUsage":{"' + served + '":{"inputTokens":10,"outputTokens":5}}'
head = '{"type":"result","subtype":"success","num_turns":2,"session_id":"fixture",' + usage
message = os.environ.get("FAKE_CLAUDE_RESULT", "Not logged in · Please run /login")
if MODE == "bad" or (MODE == "bad-first" and calls == 1):
    print("this is not a JSON envelope")
elif MODE == "missing":
    print(head + ',"is_error":false,"result":"I would rather not answer."}')
elif MODE == "retries":
    print('{"type":"result","subtype":"error_max_structured_output_retries","is_error":true,'
          '"errors":["schema validation failed 5 times"],' + usage + '}')
elif MODE in ("envelope-error", "error0"):
    print(head + ',"is_error":true,"result":' + json.dumps(message) + '}')
    sys.exit(0 if MODE == "error0" else int(os.environ.get("FAKE_CLAUDE_EXIT", "1")))
else:
    print(head + ',"is_error":false,"result":"done","structured_output":' + payload() + '}')
'''


def minimal_path(bin_dir):
    dirs = [str(bin_dir)]
    for tool in ("git", "python"):
        found = shutil.which(tool)
        if found:
            dirs.append(str(Path(found).parent))
    dirs.append(str(Path(sys.executable).parent))
    if os.name == "nt":
        root = os.environ.get("SystemRoot", r"C:\Windows")
        dirs += [os.path.join(root, "System32"), root]
    else:
        dirs += ["/usr/bin", "/bin"]
    return os.pathsep.join(dict.fromkeys(dirs))


def isolated_env(bin_dir, receipts):
    """Environment for stand-in runs: PATH is ``bin_dir`` plus git, Python and the OS shell, and
    no FAKE_ knobs or provider credentials and endpoints (OPENAI_, ANTHROPIC_, CLAUDE_CODE_) are
    inherited from the caller. Fails when a real reviewer CLI is still reachable."""
    path = minimal_path(bin_dir)
    outside = os.pathsep.join(part for part in path.split(os.pathsep) if part != str(bin_dir))
    leaked = [name for name in REAL_CLIS if shutil.which(name, path=outside)]
    if leaked:
        raise AssertionError(f"real reviewer CLIs reachable from the test PATH: {leaked}")
    env = {key: value for key, value in os.environ.items()
           if not key.startswith(("FAKE_", "OPENAI_", "ANTHROPIC_", "CLAUDE_CODE_"))}
    env.update(PATH=path, PYTHONIOENCODING="utf-8", RECEIPTS=str(receipts),
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull)
    return env


REPO_CONFIG = "[user]\n\temail = fixture@example.test\n\tname = Fixture\n[commit]\n\tgpgsign = false\n"


def init_repo(repo, env):
    """``git init -b main`` plus fixture identity. The config is appended directly: three
    ``git config`` calls cost a process each, and every test pays for them in setUp."""
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=repo, env=env, capture_output=True, check=True)
    with open(Path(repo, ".git", "config"), "a", encoding="utf-8", newline="\n") as handle:
        handle.write(REPO_CONFIG)


class Harness(unittest.TestCase):
    script = SKILL / "scripts" / "review.py"

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.repo = self.root / "working copy"
        self.bin = self.root / "bin"
        self.receipts_dir = self.root / "receipts"
        for folder in (self.repo, self.bin, self.receipts_dir):
            folder.mkdir()
        self.env = isolated_env(self.bin, self.receipts_dir)
        init_repo(self.repo, self.env)

    # -- stand-in CLIs -------------------------------------------------------------------
    def fake(self, name, body, version=None):
        source = self.bin / (name + ".py")
        header = (f"NAME = {name!r}\nKEY = {name.upper().replace('-', '_')!r}\n"
                  f"VERSION = {version or name + ' fixture 1.0.0'!r}\n")
        source.write_text(header + PRELUDE + body, encoding="utf-8")
        if os.name == "nt":
            (self.bin / (name + ".cmd")).write_text(f'@"{sys.executable}" "{source}" %*\n')
        else:
            entry = self.bin / name
            entry.write_text("#!/bin/sh\nexec " + shlex.quote(sys.executable) + " " +
                             shlex.quote(str(source)) + ' "$@"\n')
            entry.chmod(0o755)

    def install_codex(self, version="codex-cli 0.172.0"):
        self.fake("codex", CODEX_BODY, version)

    def receipts(self, name):
        path = self.receipts_dir / f"{name}.jsonl"
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]

    def calls(self, name):
        """Every invocation of a stand-in, version probes included."""
        versions = self.receipts_dir / f"{name}.version.jsonl"
        probes = versions.read_text(encoding="utf-8").splitlines() if versions.exists() else []
        return len(self.receipts(name)) + len(probes)

    def payload(self, name, value):
        path = self.root / f"{name}-payload.json"
        path.write_text(value if isinstance(value, str) else json.dumps(value), encoding="utf-8")
        self.env[f"FAKE_{name.upper()}_PAYLOAD"] = str(path)

    # -- repository ----------------------------------------------------------------------
    def git(self, *args):
        return subprocess.run(["git", *args], cwd=self.repo, env=self.env, capture_output=True,
                              text=True, check=True).stdout.strip()

    def write(self, name, text):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")

    def commit(self, message="fixture"):
        self.git("add", ".")
        self.git("commit", "-qm", message)
        return self.git("rev-parse", "HEAD")

    # -- command line --------------------------------------------------------------------
    def cli(self, *args, code=None, stdin=None):
        result = subprocess.run([sys.executable, str(self.script), "--repo", str(self.repo), *args],
                                env=self.env, capture_output=True, encoding="utf-8", input=stdin)
        if code is not None:
            self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return result

    def prepare(self, *args, code=0):
        result = self.cli("prepare", *args, code=code)
        info = {}
        for line in result.stdout.splitlines():
            key, sep, value = line.partition(": ")
            if sep:
                info.setdefault(key, []).append(value)
        return {key: values[0] if len(values) == 1 else values for key, values in info.items()}

    def finalize(self, run_id, code=0):
        result = self.cli("finalize", run_id, code=code)
        path = Path(result.stdout.strip())
        self.assertEqual(path.parent, self.repo / "reports" / "cross-review")
        return path.read_text(encoding="utf-8")

    def one_step(self, *args, code=0):
        result = self.cli(*args, code=code)
        path = Path(result.stdout.strip())
        self.assertEqual(path.parent, self.repo / "reports" / "cross-review")
        return path.read_text(encoding="utf-8")

    def pack_dir(self, run_id):
        return self.repo / "reports" / "cross-review" / ".runs" / run_id

    def assert_clean_argv(self, receipt, *texts):
        joined = "\n".join(receipt["argv"])
        for flag in FORBIDDEN_ARGS:
            self.assertNotIn(flag, receipt["argv"])
        for text in texts:
            self.assertNotIn(text, joined)


def load_samples():
    return json.loads((FIXTURES / "validation-samples.json").read_text(encoding="utf-8"))
