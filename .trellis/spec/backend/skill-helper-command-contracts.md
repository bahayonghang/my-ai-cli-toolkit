# Skill Helper Command Contracts

## Scenario: Environment-backed argv templates

### 1. Scope / Trigger

Apply this contract when a skill-local helper accepts an environment variable that represents an executable command or command template. The concrete reference is `IMAGE2_COMMAND` in `skills/developer-tools-integrations/image-to-ui-skill/scripts/image2_asset.py`.

This prevents user values such as prompts and Windows paths from being reparsed as shell syntax, and prevents dry-run diagnostics from mutating the workspace or claiming unavailable channels succeeded.

### 2. Signatures

```text
IMAGE2_COMMAND=<POSIX shell-word command or complete argv template>

python "<skill-dir>/scripts/image2_asset.py" generate \
  --prompt <text> --output <path> [--size <size>] [--quality <quality>] \
  [--output-format <format>] [--prefer auto|image2|fallback] [--dry-run]
```

Windows PowerShell may use `py -3` instead of `python`. `<skill-dir>` is a literal path supplied by the skill loader, not an environment variable.

### 3. Contracts

- Parse the command template into argv tokens before injecting user values.
- Supported `IMAGE2_COMMAND` placeholders are `{prompt}`, `{output}`, `{size}`, `{quality}`, and `{output_format}`.
- A command containing any supported placeholder is a complete template. A command without placeholders is a base command to which the helper appends its standard action and options.
- User values remain one argv token even when they contain whitespace, braces, or Windows backslashes.
- Literal braces in the command template use the normal escaped formatter form (`{{` and `}}`).
- Dry-run prints a platform-appropriate command representation and uses `planned-channel=...`; it does not create directories or output files.
- Fallback dry-run reports every missing prerequisite. It may still return `0` because it validates construction rather than execution.

### 4. Validation & Error Matrix

| Condition | Behavior |
| --- | --- |
| Unknown or malformed placeholder | stderr names the invalid template; exit `2`; no traceback |
| `--prefer image2` with no native command | stderr explains the missing command; exit `2` |
| Real fallback with missing CLI and/or credential | stderr lists all missing prerequisites; exit `3` |
| Fallback dry-run with missing prerequisites | stderr uses `fallback not ready`; exit `0`; no filesystem writes |
| Native or fallback dry-run | stdout uses `planned-channel`; no filesystem writes |
| Executed child command returns nonzero | propagate the child code for native execution, then follow the documented auto-fallback policy |

### 5. Good/Base/Bad Cases

- Good: `IMAGE2_COMMAND='mytool --prompt {prompt} --out {output}'` preserves `hello world` and `out\\x.png` as two complete values.
- Base: `IMAGE2_COMMAND='image2'` receives the helper's standard `generate/edit` arguments.
- Bad: formatting the template string before splitting it, which turns prompt whitespace into new argv tokens and consumes Windows backslashes under POSIX shell parsing.
- Bad: creating `output.parent` before checking `--dry-run` or channel readiness.

### 6. Tests Required

- Execute a capture helper and assert the exact argv array for whitespace, backslash, size, quality, and output format values.
- Cover a command with no placeholders and commands whose only placeholder is `{quality}` or `{output_format}`.
- Assert unknown placeholders fail without a traceback.
- Assert native and fallback dry-runs leave the target parent directory absent.
- Assert fallback diagnostics report both a missing CLI and missing credentials.
- Assert documented exit codes `2` and `3` remain distinct.
- Assert every SKILL.md invocation uses `<skill-dir>` and documents the Windows `py -3` fallback.

### 7. Wrong vs Correct

#### Wrong

```python
return shlex.split(template.format(**values))
```

#### Correct

```python
tokens = shlex.split(template)
return [token.format(**values) for token in tokens]
```

The correct order gives the command template shell-word semantics while keeping injected values opaque to the parser.

## Scenario: Opt-in Chromium demo validation

### 1. Scope / Trigger

Apply this contract when a skill ships browser-backed demo validation but the repository's default test command must remain browser-independent. The reference implementation is `scripts/validate_demo.mjs` in `image-to-ui-skill`.

### 2. Signatures

```text
node <demo-dir>/validate.mjs
IMAGE2_SKILL_BROWSER_TESTS=1 just node-test
CHROME_PATH=<absolute Chromium executable>
```

The runner targets plain Node 20 and uses Chromium `--remote-debugging-pipe` over child fds 3/4.

### 3. Contracts

- Default Node tests always run deterministic structure, server, discovery, and CDP framing tests; only real browser smoke tests skip.
- Explicit opt-in is fail-closed: browser absence, unsupported capability, unexecuted demos, and nonzero demo exits fail the test.
- An explicit `CHROME_PATH` is authoritative. An invalid path returns exit `2` without falling back to auto-discovery.
- CDP messages are NUL-delimited JSON; pending requests are rejected on timeout, pipe close, process exit, or spawn error.
- stdout ends with one JSON result line. Human diagnostics use stderr.
- Temporary browser profiles are removed only after the child exits, with Windows retry handling.

### 4. Validation & Error Matrix

| Condition | Behavior |
| --- | --- |
| Browser unavailable or invalid explicit path | exit `2` |
| Runtime/Chromium capability unsupported | exit `3` |
| Server, process, pipe, timeout, or CDP failure | exit `4` |
| Demo assertion failure | exit `1` with failed step |
| Default test without opt-in | browser subtests skip visibly; core tests pass |
| Explicit opt-in with any missing prerequisite | test fails; never converts the failure to skip |

### 5. Good/Base/Bad Cases

- Good: CI sets `IMAGE2_SKILL_BROWSER_TESTS=1` and both demos return `ok=true` with desktop/mobile screenshots.
- Base: local `just node-test` runs all deterministic checks and reports exactly two browser skips.
- Bad: treating exit `2` or `3` as skip after the user or CI explicitly enabled browser tests.
- Bad: deleting a legacy validator before a recorded old/new parity matrix is green.

### 6. Tests Required

- Browser discovery tests for Windows, macOS, Linux, and invalid explicit override.
- Static server tests for MIME, 404, plain traversal, and percent-encoded traversal.
- CDP tests for split frames, session ids, error responses, timeout, and spawn failure.
- Direct demo tests for exit code, final JSON, assertion results, and screenshot size.
- A default full-suite run with visible skips and an opt-in full-suite run with zero skips.
- Asset and tracked screenshot diff checks before completion.

### 7. Wrong vs Correct

#### Wrong

```js
if (result.status === 2 || result.status === 3) test.skip('browser unavailable');
```

#### Correct

```js
const enabled = process.env.IMAGE2_SKILL_BROWSER_TESTS === '1';
test('browser smoke', { skip: !enabled }, () => {
  assert.equal(result.status, 0, result.stderr);
});
```

The skip decision belongs only to the absence of explicit opt-in, never to the result of an enabled validation run.

## Scenario: Resolve npm CLI shims before shell-free execution on Windows

### 1. Scope / Trigger

Apply this contract when a Python skill helper launches a CLI that may be installed by npm and must keep `shell=False`. On Windows, npm commonly exposes `tool.cmd`; `subprocess.run(["tool", ...], shell=False)` does not apply `PATHEXT` lookup and can raise `FileNotFoundError` even when PowerShell and `where.exe` find the command.

### 2. Signatures

```python
executable = shutil.which("codex")
subprocess.run([executable, *args], shell=False, check=False)
```

The executable name is fixed by the helper. User-controlled values may populate later argv elements but never the executable name or a shell command string.

### 3. Contracts

- Resolve the fixed executable with `shutil.which()` immediately before execution.
- Treat a missing result as an expected CLI error; print a concise stderr message and return the helper's documented not-found code.
- Pass the resolved absolute executable and all arguments as a list with `shell=False`.
- Preserve user paths, model names, and configuration values as individual argv elements.
- Record the actual resolved argv when the helper persists execution provenance.
- A dry run may display the resolved argv but must not execute the child or mutate runtime files.
- Do not use `shell=True`, `cmd /c`, or PowerShell command strings merely to make an npm shim discoverable.

### 4. Validation & Error Matrix

| Condition | Behavior |
| --- | --- |
| Native executable or npm `.cmd` is found | Execute the resolved absolute path with the original argv list |
| Executable is absent from `PATH` | stderr names the missing CLI; return the documented not-found code; no traceback |
| Child returns nonzero | Preserve the child exit/status evidence under the helper contract |
| Project path contains spaces or non-ASCII text | Keep the path as one argv element; execution behavior is unchanged |
| Dry run requested | Print the planned argv; do not execute or write state |

### 5. Good/Base/Bad Cases

- Good: Windows resolves `codex.cmd`, runs it with `shell=False`, and records the `.cmd` path as argv element zero.
- Base: Linux/macOS resolves a native executable or executable shim and uses the same list contract.
- Bad: `subprocess.run(["codex", ...], shell=False)` assumes Windows performs `PATHEXT` resolution.
- Bad: changing to `shell=True` makes project paths and model/config values part of shell parsing.

### 6. Tests Required

- Prepend a temporary fake-bin directory to `PATH` and install a `tool.cmd` fixture on Windows plus an executable shim on POSIX.
- Run the helper against a project path containing spaces and non-ASCII characters.
- Assert success provenance records an argv array and, on Windows, argv element zero ends in `.cmd`.
- Assert a missing executable fails without a traceback and leaves no false success status.
- Assert dry run is side-effect free.

### 7. Wrong vs Correct

#### Wrong

```python
subprocess.run(["codex", "exec", "--cd", str(project)], shell=False)
```

#### Correct

```python
executable = shutil.which("codex")
if executable is None:
    print("ERROR: codex executable was not found on PATH", file=sys.stderr)
    return 127
subprocess.run([executable, "exec", "--cd", str(project)], shell=False)
```

## Scenario: UTF-8 native command capture on Windows

### 1. Scope / Trigger

Apply this contract when a skill-local Python helper captures text from a native CLI whose output contract is UTF-8, including `gh` JSON, GraphQL, and Actions logs. Windows Python may otherwise decode `text=True` pipes with the active legacy code page (commonly GBK), causing a background `UnicodeDecodeError` and leaving `stdout` as `None`.

### 2. Signatures

```text
subprocess.run(argv, capture_output=True, text=True,
               encoding="utf-8", errors="replace")
```

Use a binary subprocess contract instead when the command intentionally returns archives, images, or other bytes; decode only the text error channel explicitly.

### 3. Contracts

- Pass argv as a list and capture stdout/stderr without a shell.
- Set `encoding="utf-8"` and `errors="replace"` on every text subprocess boundary whose CLI contract is UTF-8.
- Treat replacement characters as degraded evidence, not as a reason to crash the helper.
- Keep binary payloads in bytes. Decode stderr with UTF-8 and `errors="replace"` when reporting failures.
- Normalize a defensively typed text result with `result.stdout or ""` before calling text methods when an injected or mocked runner can return `None`.

### 4. Validation & Error Matrix

| Condition | Behavior |
| --- | --- |
| UTF-8 output contains characters outside the active Windows code page | Decode successfully with UTF-8; no reader-thread exception |
| Output contains malformed UTF-8 bytes | Replace invalid sequences; preserve the rest of the evidence |
| Native command returns nonzero | Report decoded stderr/stdout under the helper's documented exit-code contract |
| Command returns a binary success payload | Keep stdout as bytes; never enable `text=True` |
| Captured text is unexpectedly `None` in a test double | Normalize to empty text or fail with a specific contract error, never an unrelated `AttributeError` |

### 5. Good/Base/Bad Cases

- Good: an Actions log containing Chinese or arbitrary Unicode is captured and summarized on Windows.
- Base: ASCII JSON behaves identically across Windows, macOS, and Linux.
- Bad: `subprocess.run(..., text=True)` relies on the locale and fails inside Python's pipe-reader thread before application error handling can run.
- Bad: enabling text mode for a job-log archive corrupts or rejects the binary payload.

### 6. Tests Required

- Mock `subprocess.run` and assert `encoding="utf-8"` plus `errors="replace"` for text CLI wrappers.
- Include a non-ASCII stdout fixture and assert it survives unchanged.
- Cover nonzero exit handling with non-ASCII stderr.
- Keep a separate binary-wrapper test when the helper downloads bytes.
- When practical, run one read-only live smoke test against the actual CLI on Windows; unit tests cannot reproduce Python's background pipe-reader failure with a prebuilt string.

### 7. Wrong vs Correct

#### Wrong

```python
process = subprocess.run(argv, capture_output=True, text=True)
```

#### Correct

```python
process = subprocess.run(
    argv,
    capture_output=True,
    text=True,
    encoding="utf-8",
    errors="replace",
)
```

The explicit encoding makes the native command's output contract authoritative instead of the host console code page.

## Scenario: Lint chat payloads without creating files

### 1. Scope / Trigger

Apply when a skill promises chat-only output but requires its generated command
to pass a bundled linter. The reference is goal-meta-skill's
`scripts/lint_goal_command.py` and `tests/lint-goal-command.test.mjs`.

### 2. Signatures

```text
python "<skill-dir>/scripts/lint_goal_command.py" --platform codex -
python "<skill-dir>/scripts/lint_goal_command.py" --contract --expected-path GOAL.md -
```

Pass the candidate on stdin; existing UTF-8 file arguments remain available.

### 3. Contracts

- Decode stdin bytes as UTF-8 with optional BOM. A candidate contract must not
  silently replace invalid bytes or require a temporary file to be linted.
- Validate each copied `/goal` payload separately. Wrapper prose and another
  command cannot supply missing fields or a platform's positive completion proof.
- Raw commands end at an empty line or the next `/goal`; fenced commands end
  at their closing fence or the next `/goal`. Retain fenced blank lines for
  explicit rejection instead of accepting a truncated prefix.
- Measure only the extracted objective, excluding `/goal` and Markdown fences.
- Keep envelope layout and whole-output forbidden-command checks at their
  existing layer. Persisted contracts keep their separate section parser;
  short launchers are not full inline contracts.

### 4. Validation & Error Matrix

| Input | Result |
| --- | --- |
| Valid UTF-8/BOM through a file or stdin | Same validation outcome; no candidate output file |
| Invalid UTF-8 or repeated `-` | Nonzero exit with an input/argument error |
| Incomplete command plus complete wrapper or adjacent command | Nonzero exit identifying the incomplete Goal |
| Fenced command with an internal blank line | Nonzero exit; no silent truncation |
| Objective at the existing budget, raw or fenced | Same length result; no wrapper characters counted |

### 5. Good/Base/Bad Cases

Good: lint the reviewed Chinese candidate through stdin before presenting it.
Base: lint an existing file through the same validation path.
Bad: let the English mirror supply fields missing from the Chinese command.

### 6. Tests Required

Cover stdin/file parity, BOM, invalid UTF-8, duplicate stdin arguments, no
candidate output files, wrapper borrowing, a malformed second Goal, exact
length and length-plus-one, and fenced blank lines. Keep writer and optional
profile regressions passing; these tests do not prove provider behavior.

### 7. Wrong vs Correct

Wrong: validate required fields against the entire presentation packet and
count characters until a blank line, including the closing fence.

Correct: extract each command once for local validation and length accounting;
validate the presentation envelope separately without lending it to a command.

## Scenario: design-atlas colourway dial (`apply --palette`, `palette`)

### 1. Scope / Trigger

- Trigger: `skills/development-workflows/design-atlas/scripts/design_catalog.py`
  gained a flag and a subcommand that rewrite an entry's colours per project.
  Applies when adding a dial to another entry, changing preset data, or
  touching the token reader in `collect_signals`.

### 2. Signatures

```text
design_catalog.py apply <id> [--root DIR] [--force] [--palette auto|<preset>|hue:<0-359>] [--prompt TEXT]
design_catalog.py palette <id> [--root DIR] [--prompt TEXT] [--palette ...] [--format text|json|css]
design_catalog.py palette --seed '#0D9488' [--format text|json|css]
```

- `scripts/palette.py`: `load_palettes()`, `model_of(spec)`, `gates(colors, fixed, theme="light", model="airy-glass")`
  (`theme` is `light` or `dark`), `failed_gates(colors, dark, fixed, model="airy-glass")`,
  `derive(hue, spec)`, `choose(spec, *, signal, prompt, project, override)`,
  `replacements(choice)`, `format_css(entry_id, choice, spec)`,
  `render(template, choice, spec)`. Pure functions; no project writes.
- Multi-engine models (design-atlas 0.9.0 `bahayonghang/my-ai-cli-toolkit#93`; extended in 0.12.0 via `bahayonghang/my-ai-cli-toolkit#119`):
  - `airy-glass` (default when `model` is omitted): two 9-role translucent-field groups (`style:airy-glass`), supporting both presets and `hue:<0-359>` derivation.
  - `semantic-ink`: two 33-role opaque paper-and-ink groups (`style:ink-paper`), curated-only (`derive` / `parse_override` reject `hue:<0-359>` with `ValueError` → exit `2`).
  - `native-glass`: 17 canonical token roles (`window-bg`, `content-bg`, `tile-bg`, `card-bg`, `bar-bg`, `hover`, `pressed`, `selection`, `border`, `divider`, `control-edge`, `ink`, `muted`, `accent`, `accent-text`, `on-accent`, `danger`) across 6 gated groups (`{light, dark, oled} × {translucent-reference, opaque-fallback}`, composited over `#F3F3F3` / `#202020` / `#000000`), supporting 6 curated presets (`fluent-blue` default, `terracotta`, `emerald`, `violet`, `rose`, `graphite`) plus `hue:<0-359>` accent derivation shaded separately for light and dark/OLED grounds. JSON emits `colors`, `contrast`, `dark`, `oled`, and `opaque.{light,dark,oled}`; CSS emits `:root`, `@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]):not([data-theme="black"]) { ... } }`, `:root[data-theme="dark"]`, `:root[data-theme="black"]`, `:root[data-surface="opaque"]`, and `:root[data-theme="dark"][data-surface="opaque"]` (keeping `#000000` / `#FFFFFF` out of `[data-surface="opaque"]` blocks); `DESIGN.md` rewrites frontmatter by `(mode, role)` and validates all 8 managed blocks (`colourway`, `colourway-dark`, `colourway-oled`, `colourway-opaque`, `contrast`, `contrast-dark`, `contrast-oled`, `contrast-opaque`). Both `apply` and `palette` fail closed across all 6 groups (including `alpha == 1.0` on opaque/OLED), with strictly empty stdout on CSS export failure.
- Data: `assets/catalog/overlays/palettes.json`, keyed by entry id (`style:airy-glass`, `style:ink-paper`, `style:native-glass`).

### 3. Contracts

- `palettes.json` per entry: `default`, `match_degrees`, `min_accent_chroma`,
  `min_accent_lightness`, `output_offsets`, `reserved_hues` (a band with
  lo > hi wraps through 0), `fixed`, and `presets.<name>` with `anchor`,
  `label.{zh,en}`, nine role hex values (`field-start`, `field-end`,
  `blob-start`, `blob-end`, `blob-mid`, `input`, `input-wash`, `output`,
  `output-wash`), `dark` with the same nine roles, and `keywords_en` /
  `keywords_zh`.
- `fixed` (design-atlas 0.7.0): `ink`, `muted`, `sheet-alpha` (0.62),
  `overlay-alpha` (0.82), `blob-alpha` (0.7), `well-alpha` (0.04), and
  `control-edge` as `{color, alpha}` (`#24303A`, 0.54). The entry frontmatter
  repeats these as `rgba()` tokens; `tests/test_palette.py` keeps them equal.
- `fixed.dark`: `ink` (`#E7EDF3`), `muted` (`#A3AFBD`), and six
  `{color, alpha}` layers: `sheet` (`#1C2530`, 0.6), `overlay` (`#1E2834`,
  0.84), `sheet-edge` (white, 0.08), `sheet-highlight` (white, 0.06),
  `overlay-highlight` (white, 0.08), `control-edge` (white, 0.36). Dark paper
  is its own colour at an alpha, never white at an alpha. `blob-alpha` and
  `well-alpha` are shared by both groups. The entry repeats the dark values as
  `-dark` keys in `colors:` and `elevation:`.
- `derive` adds the three blobs at fixed OKLCH lightness and chroma: the input
  hue, the output hue, and the hue halfway between on the shorter arc. The six
  colours derived before 0.7.0 do not change. A colourway that fails a gate is
  refused; lower the blob chroma or `blob-alpha`, never raise `sheet-alpha`.
- `derive` builds the dark group from the same three hues, each role at a
  fixed OKLCH lightness and chroma. A hue whose light or dark group fails a
  gate is refused with `ValueError`; a failed dark gate is named
  `dark <id>`.
- Selection order for `auto`: explicit `--palette`; first accent-named CSS
  token that clears both chroma and lightness floors (nearest preset within
  `match_degrees`, else derived from its hue); preset keywords in prompt
  (weight 1) and project text (weight 0.5); `default`.
- `signals.palette` keeps `band`, `paper_var`, `L`, `accent_var`,
  `accent_hue`, and adds `accent_C`, `accent_hex`, `accents[]`. When an accent
  exists and no paper token does, it is an object whose `band`, `paper_var`,
  and `L` are null. Consumers test `band` for truthiness.
- `signals.frameworks` (design-atlas 0.7.0, extended in 0.10.0 via
  `bahayonghang/my-ai-cli-toolkit#100`) lists npm frameworks in `FRAMEWORKS`
  order, then Cargo frameworks read from the root `Cargo.toml` only:
  `[dependencies]`, `[workspace.dependencies]`, and every
  `[target.<cfg>.dependencies]`. A dependency whose key or `package` field is
  `gpui` adds `gpui`; `gpui-component` or `gpui-kit` adds `gpui` and
  `gpui-kit`. Other published names of the same crates go in the same
  `CARGO_FRAMEWORKS` table and in the test (`gpui-pre`, `gpui-ce`: checked
  against crates.io and `gpui-ce/gpui-ce` on 2026-11-16).
  - With `gpui` reported and no CSS token layer, the note
    `no CSS token layer found` is replaced by one saying the tokens are in
    Rust source, which the script does not read, and that the colourway comes
    from `--palette` or `--prompt`.
  - With `gpui` reported, `notes` also carries exactly one line that names
    `references/implementation-gpui.md` (`GPUI_SPEC`), with or without a CSS
    token layer (`bahayonghang/my-ai-cli-toolkit#52`). The path is relative
    to the skill directory and must exist; `tests/test_gpui_contract.py`
    checks it. Neither child/member hints nor the extra `gpui-kit` /
    vendored-GPUI notes may repeat `implementation-gpui.md`.
  - With `gpui-kit` reported (`gpui-kit` or `gpui-component` in root
    `Cargo.toml`), `notes` appends one single-source component theme mapping
    hint pointing to the `gpui-kit` section of the GPUI reference without
    repeating the literal reference file path.
  - When the root manifest already reports `gpui` (including via
    `[workspace.dependencies]`), subdirectories and workspace members are not
    scanned and no `--root` hint is emitted.
  - When the root manifest does not report `gpui` (including when no root
    `Cargo.toml` exists), `signals` scans the deduplicated union of resolved
    `[workspace] members` (explicit nested paths and glob patterns, respecting
    `[workspace] exclude`, `SKIP_DIRS`, and root containment with no path
    escape) and one-level child directories (also filtered by
    `workspace.exclude` and `SKIP_DIRS`), sorted deterministically by POSIX
    relative path. Each GPUI hit adds a note naming `<rel>/Cargo.toml` and
    `--root "<root>/<rel>"`, while unreadable manifests emit
    `<rel>/Cargo.toml skipped: ...`; `frameworks` does not change.
  - Vendored / patched GPUI warning (extended in 0.15.0 via
    `bahayonghang/my-ai-cli-toolkit#139` / `#140`): checked on the root
    `Cargo.toml` directly and, when running on a GPUI-dependent member crate
    whose own `Cargo.toml` does not declare `[workspace]`, by walking upward
    from `root.resolve()` to the nearest ancestor `Cargo.toml` with
    `[workspace]` whose resolved `members` (respecting `exclude`) cover
    `root.resolve()` (stopping at the first `[workspace]` boundary and never
    reading `.cargo/config.toml`). Triggered when any `[patch.*]` table (any
    source: `path`, `git`, or registry) in the root or enclosing workspace
    `Cargo.toml` references a recognized `CARGO_FRAMEWORKS` package or a split
    platform/renderer/macro crate in `GPUI_PATCH_PACKAGES` (`gpui_platform`,
    `gpui_platform_windows`, `gpui_platform_macos`, `gpui_platform_linux`,
    `gpui_platform_apple`, `gpui_platform_web`, `gpui_renderer_d3d11`,
    `gpui_renderer_metal`, `gpui_renderer_wgpu`, `gpui-fast-platform`,
    `gpui-fast-web`, `gpui-pre-macros`, including renamed `package =`), or when
    an ordinary dependency table (`[dependencies]`, `[workspace.dependencies]`,
    `[target.<cfg>.dependencies]` at root; `[workspace.dependencies]` in an
    enclosing workspace) specifies a local `path =` for one. `GPUI_PATCH_PACKAGES`
    is consulted strictly for vendored/patched warnings and never adds `"gpui"`
    to `frameworks` (only `CARGO_FRAMEWORKS` populates `frameworks`, where
    `gpui-kit 1.0.0+` defaults to official `gpui 0.3.0`). `TAURI_CARGO_PACKAGES`
    remains strictly disjoint from both `CARGO_FRAMEWORKS` and
    `GPUI_PATCH_PACKAGES`. Ordinary registry versions, `git` dependencies,
    `[dev-dependencies]`, `.cargo/config.toml`, and non-GPUI sibling members do
    not trigger the warning. When triggered, `notes` appends one warning
    instructing `cargo metadata` inspection of the resolved crate source
    instead of assuming standard upstream GPUI APIs.
  - **Tauri & native macOS Swift/AppKit detection** (extended in 0.12.0 via
    `bahayonghang/my-ai-cli-toolkit#123`):
    - **Tauri (`tauri`) & explicit `src-tauri` exception**: `signals` adds
      `"tauri"` (deduplicated) to `frameworks` and appends one guidance note
      referencing `references/implementation-tauri.md` (`TAURI_SPEC`) when ANY
      of the following hold: (a) any npm dependency in `package.json` starts
      with `"@tauri-apps/"`, (b) root `Cargo.toml` declares `"tauri"` (by key
      or `package = "tauri"`) in `_cargo_dep_tables`, (c) root
      `tauri.conf.json` exists, or (d) the explicit `src-tauri` exception
      matches (`src-tauri/tauri.conf.json` exists, or `src-tauri/Cargo.toml`
      exists and declares `"tauri"` in its `_cargo_dep_tables`; TOML/OS errors
      in `src-tauri/Cargo.toml` are recorded as `src-tauri/Cargo.toml skipped: ...`
      without duplicating the note). `TAURI_CARGO_PACKAGES` is strictly
      isolated from `CARGO_FRAMEWORKS` and `_is_gpui_package`, so Tauri
      `[patch.*]` or `path =` entries never trigger vendored/patched GPUI
      warnings. Generic non-Tauri nested Cargo sub-crates keep their hint-only
      behavior unchanged.
    - **Native macOS Swift/AppKit (`swift-appkit`)**: `signals` adds
      `"swift-appkit"` (deduplicated) to `frameworks` and appends one guidance
      note referencing `references/implementation-macos.md` (`MACOS_SPEC`) ONLY
      when root `Package.swift` matches `\.macOS\s*\(` (excluding iOS-only
      `.iOS(` and Linux/server Swift packages) or a sorted root
      `*.xcodeproj/project.pbxproj` matches `\bSDKROOT\s*=\s*macosx\b`
      (excluding `iphoneos` / iOS-only targets). When no CSS token layer is
      found, `"gpui"` is absent from Cargo frameworks, and `"tauri"` is absent
      from `frameworks`, `"no CSS token layer found"` is replaced by
      `"Swift/AppKit project: tokens live in Swift source, which this script does not read; choose the colourway with --palette or --prompt"`.
  - The 9 keys of the `signals` object do not change, `signals` stays
    read-only, and `route` scoring does not read Cargo dependencies.
  - Inference, not confirmed by the original 0.7.0 ticket: `gpui-fast` is in
    the table; `[dev-dependencies]` and `[build-dependencies]` are not read;
    the one-level child check also runs when the root has no `Cargo.toml`.
- The entry file is the render template. The default hex values of both
  groups are replaced in one regex pass; the `<!-- palette:begin NAME -->` /
  `<!-- palette:end NAME -->` blocks are rewritten whole. There are four:
  `colourway`, `colourway-dark`, `contrast`, `contrast-dark`. A block name is
  lowercase words joined by single hyphens (`[a-z]+(?:-[a-z]+)*`); a
  well-formed name outside the four, or a missing one, is `ValueError`.
  `apply` appends `<!-- palette: <name>; reason: ... -->` under the provenance
  comment and prints `palette: <name> (<reason>)` after `wrote:`.
- The swap is hex for hex. The 18 default values are distinct, and no preset
  or derived colourway may use a default hex in a different role, or a second
  render of the same file swaps the wrong role.
- `palette --format json`: `entry`, `palette`, `reason`, `notes`, `colors`,
  `contrast[]` of `{id, fg, bg, ratio, min, pass}`, and `dark`. A reported row
  has `min: null` and `pass: null`. The six keys before `dark` are the light
  group and keep the meaning they had before the dark group.
  - `dark` (0.7.0) is `{colors, contrast[]}`: `colors` holds the nine dark
    role hex values, and `contrast[]` rows have the same six keys, in the dark
    gate order below.
- `palette` text output: `colors:` and `contrast:` for the light group, then
  `dark colors:` and `dark contrast:`. The light lines are the ones printed
  before the dark group existed.
- Contrast: each layer is mixed over the one below per sRGB channel and
  rounded to 8 bits, then WCAG 2.x luminance. The field has eight backgrounds:
  the two ends, and each blob at `blob-alpha` over each end. Paper is white at
  `sheet-alpha` over one of them; the neutral well is `ink` at `well-alpha`
  over that paper. A `-worst` row uses the background with the lowest ratio
  for that pair.
- Dark contrast uses the same eight-background rule with the dark values:
  paper is `fixed.dark.sheet` over one of them, an overlay is
  `fixed.dark.overlay` over one of them, and the neutral well is the dark
  `ink` at `well-alpha` over that paper. The paper-to-field ratio stays
  reported only.
- Gate rows, in order. Minimum 4.5 unless stated: `ink-white`,
  `ink-sheet-start`, `ink-sheet-end`, `muted-sheet-start`, `muted-sheet-end`,
  `ink-sheet-worst`, `muted-sheet-worst`, `muted-well-worst`,
  `ink-field-worst`, `muted-field-worst` (reported), `control-edge-sheet`
  (3.0), `input-wash`, `input-sheet-worst`, `input-white`, `output-wash`,
  `output-sheet-worst`, `output-white`, `edge-field` (reported), `sheet-field`
  (reported; the smallest paper-to-field ratio, which is about 1.07 by design).
- Dark gate rows, in order: the 19 rows above with `ink-solid`,
  `input-solid` and `output-solid` in place of the three `-white` rows, then
  `ink-overlay-worst`, `muted-overlay-worst`, `control-edge-overlay` (3.0),
  `input-overlay-worst`, `output-overlay-worst`. 24 rows, 21 gated.
- Inference, not confirmed by the ticket: the rows `muted-well-worst`,
  `input-sheet-worst`, `output-sheet-worst` and `sheet-field`, the
  `well-alpha` of 0.04, and the blob lightness and chroma template.
- Inference, not confirmed by `bahayonghang/my-ai-cli-toolkit#51`:
  - the five dark overlay rows. A dark overlay is lighter than dark paper, so
    it is the weaker surface for light text; a light overlay is whiter than
    light paper, so the light group has no overlay rows;
  - the `-solid` rows measure the opaque paper colour (`#1C2530`), which is
    also the dark opaque fallback for overlays and the label on an input fill
    (`on-input-dark`);
  - the dark `edge-field` row is `sheet-edge` over paper against the field
    start;
  - the block names, the key name `dark` and its shape, and the text section
    names;
  - the dark derivation template, the dark accents of `mint`, and the two
    `mint` dark washes, which are hand values chosen so that no derived hue
    reuses them in another role.

- Dual-engine `semantic-ink` contract (design-atlas 0.9.0, `bahayonghang/my-ai-cli-toolkit#93`, `#94`–`#98`):
  - Roles: 33 per mode (9 neutral: `canvas`, `surface`, `surface-raised`, `border-subtle`, `subtle`, `control-edge`, `muted`, `ink`, `on-accent`; plus 8 families `accent`, `danger`, `warning`, `success`, `info`, `code`, `syntax`, `series` × 3 subroles `-fill`, `-text`, `-wash`), written as 66 YAML keys in `colors:` (`<role>` + `<role>-dark`).
  - Gates: evaluated strictly with unrounded WCAG 2.x ratios across all three opaque grounds (`canvas`, `surface`, `surface-raised`). Each mode has 73 gated rows + 6 reported-only rows (146 gated + 12 reported across light and dark): `ink` / `muted` / all 8 `<family>-text` on all 3 grounds (`>= 4.5`), each `<family>-text` on its `<family>-wash` (`>= 4.5`), `on-accent` on all 8 `<family>-fill` (`>= 4.5`), `control-edge` and all 8 `<family>-fill` on all 3 grounds (`>= 3.0`), and reported-only `subtle` & `border-subtle` on all 3 grounds (`min: null`, `pass: null`).
  - Curated-only selection (`model == "semantic-ink"`): `--palette hue:<0-359>` fails with exit `2` and writes nothing; under `--palette auto`, a chromatic brand token outside `match_degrees` (`20°`) is noted and falls through to domain keywords in `--prompt`/project text, then `default` (`flexoki`).
  - Rendering by `(mode, role)` without hex cross-contamination: `_render_semantic_ink` rewrites frontmatter `colors:` strictly by YAML key name (never global hex substitution, so roles sharing a hex in light or dark split cleanly into distinct target hexes on switch) and regenerates all 6 managed blocks: `colourway`, `colourway-dark`, `tokens-css`, `replacements`, `contrast`, `contrast-dark`.
  - Two-model × three-format output & failure contract (`text`, `json`, `css`):
    - `palette --format text` / `--format json`: on gate failure, still prints the report to stdout, lists failed gate IDs on stderr (`dark <id>` for dark failures), and exits `1`.
    - `palette --format css`: works for both `airy-glass` (no AI-slop replacement comment) and `semantic-ink` (includes preset source + 10-item AI-slop replacement comment) with `:root`, `@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { ... } }`, and `:root[data-theme="dark"]`. On any gate failure, **stdout is strictly empty**, stderr prints full diagnostics (gate IDs with `dark ` prefix, fg/bg, ratio, min), and exit code is `1` so shell redirection never overwrites a CSS file with broken tokens.
  - Per-preset provenance & license archive: every preset records `source` (`kind`, `repo`, `commit`, `palette_file`, `license`, `license_file`, `adoption`, plus `upstream_roles` / `adapted_roles` when adapted). Upstream MIT licenses are archived verbatim under `assets/catalog/LICENSES/<name>.LICENSE` and verified by tests.

- Fourth dial engine `air-bloom` contract (design-atlas 0.19.0, `ADR-0011`):
  - Roles: 15 per mode (`canvas`, `bloom-start`, `bloom-mid`, `bloom-core`, `surface`, `surface-solid`, `surface-muted`, `border-subtle`, `control-edge`, `ink`, `muted`, `on-accent`, `accent-fill`, `accent-text`, `accent-wash`), written as 30 YAML keys in `colors:` (`<role>` + `<role>-dark`) and rewritten strictly by `(mode, role)` key name.
  - Presets & curated-only selection (`model == "air-bloom"`): 10 curated soft-mist presets (`glacier-mist` default, `peach-cloud`, `sakura-silk`, `citrus-sun`, `wisteria-air`, `matcha-dew`, `coral-dawn`, `honey-champagne`, `lagoon-breeze`, `rose-quartz`) with representative hue anchors separated by `>= 15° > match_degrees (12°)`. `--palette hue:<0-359>` exits `2` with zero writes; under `--palette auto`, a chromatic brand accent outside `12°` falls through to bilingual domain keywords, then `glacier-mist`.
  - Gates: 17 unrounded WCAG 2.2 AA gated pairs + 2 reported pairs per mode (`34` gated + `4` reported across Light and Dark) compositing `surface` over `{canvas, bloom-start, bloom-mid, bloom-core}` and `surface-muted` over those sheets, plus opaque `surface-solid` and `accent-wash` checks; `ink-bloom-worst` and `border-subtle-surface` are reported only.
  - Managed blocks & fail-closed `--format css`: `_render_air_bloom` regenerates 5 managed blocks (`colourway`, `colourway-dark`, `tokens-css`, `contrast`, `contrast-dark`); `palette style:air-bloom --palette <preset> --format css` emits Light/Dark custom properties, `--bg-air-bloom`, and reduced-transparency/high-contrast opaque fallbacks (strictly empty stdout + stderr diagnostics + exit `1` on any gate failure).
  - Clean-room provenance & Gate `2a` parity: every preset records `source` (`kind: "first-party"`, `license: "MIT"`, `adoption: "color-stops-only"`). Declaring `gradient` / `柔雾渐变` and all stop hexes in frontmatter `colors:` triggers `slop_check.mjs` `DECLARED['2a']` automatically without altering `slop_check.mjs`.

### 4. Validation & Error Matrix

| Input | Result |
| --- | --- |
| `--palette` not `auto`, a preset name, or `hue:0`–`hue:359` | exit 2, nothing written |
| `--palette hue:<0-359>` on curated-only `semantic-ink` entry (`style:ink-paper`) or `air-bloom` entry (`style:air-bloom`) | exit 2, nothing written |
| `--palette` or `--prompt` on an entry with no dial | exit 2, nothing written |
| Chosen colourway fails a gate in either group, or a `palette:` marker is missing | exit 1, nothing written. stderr names each failed gate; a dark one as `dark <id>` |
| `palette --format text\|json` on a colourway that fails a gate in either group | The report is still printed; exit 1, with the same names on stderr |
| `palette --format css` on a colourway that fails a gate in either group | **stdout is strictly empty**; stderr names each failed gate (`dark <id>` for dark), fg/bg, ratio, min; exit 1 |
| Any failure together with `--force` | Existing `DESIGN.md` is not renamed |
| Accent below `min_accent_chroma` or `min_accent_lightness` (or outside `match_degrees` on curated-only) | Skipped with a note; next candidate / keyword match tried |
| Entry without a dial, no palette flags | Output byte-identical to before |

### 5. Good/Base/Bad Cases

- Good: `--color-primary: #2563EB` picks `sky` and the reason names the token.
- Base: no CSS tokens and no domain keyword falls back to `mint`, labelled as
  a fallback.
- Bad: a README `## Community` heading, or shadcn's near-black `--primary`
  (`#0F172A`), selecting a preset.

### 6. Tests Required

`tests/test_palette.py` must keep asserting:

- the mint rows that do not depend on paper reproduce 13.47 / 4.79 / 5.31 /
  5.08 / 5.79 / 1.11; paper over the bare field ends gives 12.97 / 12.56
  (ink) and 5.29 / 5.13 (muted);
- the mint worst-background rows are 12.16 (`ink-sheet-worst`), 4.96
  (`muted-sheet-worst`), 10.19 (`ink-field-worst`), 4.16
  (`muted-field-worst`), 3.17 (`control-edge-sheet`) and 1.07 (`sheet-field`).
  3.17 is this entry's ink; 3.29 in the parent issue needs SkillPort's ink
  `#1F2A37`, and the test asserts both;
- every preset and all 360 derived hues pass every gate, field chroma stays
  at or below 0.03, and the output hue is outside the reserved bands;
- the mint dark worst-background rows are 13.04 (`ink-sheet-worst`), 6.90
  (`muted-sheet-worst`), 12.86 (`ink-field-worst`), 6.81
  (`muted-field-worst`), 3.24 (`control-edge-sheet`) and 1.01 (`sheet-field`),
  the dark column of the parent issue's table; the other 18 mint dark rows are
  fixed as literals too;
- the dark group of every preset and of all 360 derived hues passes every dark
  gate, and a colourway whose dark group alone fails is refused by `derive`,
  `apply` and `palette`;
- no preset or derived colourway uses a default hex of either group in a
  different role;
- `hue:202` still derives the six colours it derived at 0.6.0;
- the entry names `backdrop-filter` only in overlay rules and overlay CSS, and
  `styles/airy-glass.md` equals `first-party/airy-glass.md` byte for byte;
- `assets/reference/airy-glass/index.html` has the mint `:root` values, blurs
  only `.overlay`, makes no external request, and passes `slop_check` next to
  the `apply` output. Its two dark token blocks (system appearance, and
  `data-theme="dark"`) are equal to each other, to `presets.mint.dark` and to
  `fixed.dark`. `slop_check` reads one value per token, last declaration
  wins, so the test runs it on the page as shipped (dark values) and on the
  page without the dark blocks (light values);
- rendering a rendered file again with the same choice changes nothing, and
  no default hex that the chosen colourway does not use is left in the output;
- every exit-2 and exit-1 path leaves the project directory unchanged;
- for every other entry, `show` prints the catalog file and `apply` writes it
  plus provenance only, with or without project signals;
- `tests/fixtures/slop/airy-glass-field/DESIGN.md` equals current `apply` output.

`tests/test_routing.py` (`CargoSignalTests`) must keep one fixture for each
`signals.frameworks` case above — including `gpui = "=0.3.0"` / `gpui-kit = "1.0.0"`,
`[workspace] members` (explicit + glob) unioned with one-level child scanning,
`workspace.exclude` / `SKIP_DIRS` / path-escape filtering, `gpui-kit`
single-source theme note without repeating `GPUI_SPEC`, root and member
upward-lookup vendored/patched GPUI warnings across both `CARGO_FRAMEWORKS` and
all 12 `GPUI_PATCH_PACKAGES` split crates (without polluting non-GPUI
`frameworks`, plus non-triggering registry/`git`/`dev-dependencies`/`.cargo/config.toml`/non-GPUI
sibling cases) — and `SignalTests` must keep `frameworks == ["next"]` for the
npm fixture. `tests/test_desktop_signals_stacks.py` must cover all five Tauri
detection fixtures (root `@tauri-apps/*`, root `Cargo.toml`, root
`tauri.conf.json`, nested `src-tauri/Cargo.toml`, nested
`src-tauri/tauri.conf.json`), Tauri `[patch.*]` / `path =` isolation from
vendored GPUI warnings (including `TAURI_CARGO_PACKAGES.isdisjoint(GPUI_PATCH_PACKAGES)`),
unchanged generic nested Cargo scanning, positive and negative Swift/AppKit
fixtures plus Swift-only token note replacement, 9-key read-only CLI
invariance, and contract checks on `references/implementation-tauri.md` and
`references/implementation-macos.md`.

`tests/test_semantic_ink_engine.py` and `tests/test_ink_paper.py` must keep asserting:

- unrounded WCAG 2.x comparison (`4.496` fails `4.5`, `2.996` fails `3.0`) and every failure category across all 146 gated pairs (`surface-raised`, `on-accent`, `wash`, `control-edge`, `fill`, dark prefix);
- same-hex role split anti-cross-contamination on both `render()` and CLI `apply` / `palette --format css` across all 6 `style:ink-paper` presets;
- curated-only `hue:<0-359>` rejection with exit `2` and zero filesystem writes;
- two-model × three-format pass/fail contract, specifically empty stdout + full stderr diagnostics + exit `1` on `--format css` gate failure;
- all 6 `style:ink-paper` presets (876 gated pairs total), disjoint domain keywords, anchor separation `> match_degrees`, all 5 upstream MIT license files in `assets/catalog/LICENSES/`, exact 6×2=396 CSS token parity in `assets/reference/ink-paper/index.html`, and `slop_check.mjs` exit `0` next to `apply style:ink-paper`.

### 7. Wrong vs Correct

#### Wrong

```python
# First accent-named token wins, and the renamed backup happens first.
accent = _pick_prop(props, ACCENT_NAMES)
backup_existing(root)
colors = choose(...)          # may fail after the rename
```

A gray `--accent` hides a chromatic `--primary`, and a failed run loses the
user's `DESIGN.md` name.

#### Correct

```python
for candidate in accents:     # skip gray and near-black, note each skip
    ...
choice = choose(...)          # validate and gate first
if failed_gates(choice["colors"], choice["dark"], fixed):   # both groups
    return 1
backup_existing(root)         # only after every check passed
```

> **Warning**: keyword lists must name an industry or product domain. Words
> that appear in any README (`community`, `security`, `enterprise`, `cloud`,
> `health`) select a preset from a heading alone.

> **Warning**: the CSS token reader accepts a last declaration with no
> trailing semicolon. Strip comments before reading, or
> `/* --brand: #f00 */` is read as a token.

## Scenario: design-atlas visual references and standalone starters

[#229](../../../skills/development-workflows/design-atlas/reports/229.md) and
[#230](../../../skills/development-workflows/design-atlas/reports/230.md) share one offline
command group. Substitute the loaded skill directory for `<skill-dir>`.

```text
python "<skill-dir>/scripts/design_catalog.py" effects list [--format text|json]
python "<skill-dir>/scripts/design_catalog.py" effects search <term> [--format text|json]
python "<skill-dir>/scripts/design_catalog.py" effects show <id-or-name> [--format text|json]
python "<skill-dir>/scripts/design_catalog.py" effects scaffold <id> --out <new-directory>
```

- Lookup preserves publication order and keeps the host tree unchanged. JSON has
  `items` and `message`. Exact IDs take precedence over aliases. Ambiguous
  `show icons` exits 1. For a symptom such as `偏色`, use `search` to compare
  material and postprocessing. Design languages, `scene:bi`, system references
  and Companion Modules retain separate namespaces.
- `starter_available` requires a valid local per-ID manifest and its files.
  Scaffolding takes the exact ID and a new directory under an existing parent.
  Validate the complete bundle, shared assets and destination before writing.
  Reject traversal, redirected paths and case collisions. Preserve conflicting
  targets and clean up a partial write. No downloads, installation, template
  execution, theme selection or host contract change.
- Success exits 0. No match, ambiguity or unavailable starter exits 1. Invalid
  usage, a malformed index, an unsafe path or a write failure exits 2.
  Check the entire index before returning a match or creating a directory.
  Target conflict exits 3.
  The receipt identifies editable source, preview, required runtime, libraries,
  fallback and next step. Rendering and delivery require separate checks.
- [Regression](../../../skills/development-workflows/design-atlas/tests/test_delivery_246.py)
  checks all 16 published IDs and cross-command failures. See the
  [delivery index](../../../skills/development-workflows/design-atlas/reports/246.md)
  for per-ID runtime evidence and missing coverage.

## Scenario: design-atlas Design Contract CLI (init, validate, slop_check NOTE)

Source: `design-atlas` 0.13.0 (`#127`–`#131`), extended in 0.14.0 (`#135`–`#138`), 0.16.0 (`#144`–`#147`, ADR-0006), 0.17.0 (`#154`–`#157`, ADR-0008), 0.18.0 (`#166`–`#170`, ADR-0010), 0.20.0 (`#171`–`#175`, ADR-0012), and 0.21.0 (`#176`–`#181`, ADR-0013). Pure-stdlib contract engine in
`skills/development-workflows/design-atlas/scripts/design_doc.py`, wired through
`scripts/design_catalog.py`, plus non-blocking contract metadata `NOTE`s in
`scripts/slop_check.mjs`.

### 1. Scope / Trigger

Apply when creating or extending a project-root `DESIGN.md` (and optional 1+8 Companion
Modules under `design/`), statically validating `DESIGN.md` and CSS token drift,
or reading `DESIGN.md` lifecycle metadata (`omitted` / `status`) in
`slop_check.mjs`.

### 2. Signatures

```bash
python "<skill-dir>/scripts/design_catalog.py" init \
  --mode scratch|adapt|capture \
  --root "<project-root>" \
  [--name "<title>"] \
  [--source "<entry-id-or-description>"] \
  [--modules routes,components,icons,motion,interaction,effects,shaders,scenes] \
  [--force]

python "<skill-dir>/scripts/design_catalog.py" init \
  --root "<project-root>" --add-modules effects,shaders,scenes

python "<skill-dir>/scripts/design_catalog.py" validate \
  [--design <DESIGN.md> | --root "<project-root>"] \
  [--check-color-roles] [--check-drift] [--check-visual-modules] [--strict] [--format text|json]

node "<skill-dir>/scripts/slop_check.mjs" <file-or-dir ...> \
  [--design <DESIGN.md>] [--scope page|component|app] [--json]
```

### 3. Contracts

- **Seed Palette and Colour Role Coverage** (0.22.0, #183–#189):
  `palette --seed` takes one six-digit sRGB HEX instead of a catalog ID.
  Reject `--palette` or `--prompt` with it (exit 2); never infer a seed, scan
  the project or write files. The default is text. A failed gate exits 1
  and withholds CSS. Keep catalog auto-pick, four dials and `apply` separate.
  JSON exposes `colors` / `contrast` and their `dark` counterparts: per mode,
  30 roles, 39 required pairs and 3 decorative `report_only` pairs. Identity
  is (mode, state, foreground role, background role), not HEX or array order.
  Measure final sRGB values before rounding the ratio.
- Only `validate --check-color-roles` adds `color_roles`. Check applicable
  declared pairs, not an assumed complete palette. Separate failures from
  unverified pairs. No measurable required pair means zero coverage: emit
  one WARN (exit 0), ERROR under `--strict` (exit 1), without duplicating
  an existing same-cause diagnostic or weakening structural failures.
  `--check-drift` independently compares CSS tokens. Neither command
  can confirm painted colours, interaction states or mode overrides.
- Only `validate --check-visual-modules` (#232) reports `visual_modules`.
  Read only canonical visual mounts in the main contract and report scope,
  checked module and record counts, zero coverage and field diagnostics.
  Resolve references by module and ID without following cycles. Validate
  declarations and safe paths without fetching sources, reading asset bytes
  or executing generators. Empty `items` warns, `--strict` escalates it.
  Invalid records, unsafe paths and unresolved targets fail in both modes.
  See [the repair example](../../../skills/development-workflows/design-atlas/references/design-modules.md#check-and-repair-a-visual-reference).
- **Shared read-only CSS token scanner & `signals` invariance**:
  `design_catalog.py` exposes `scan_css_tokens(root)` (reusing `token_blocks`,
  `dark_token_blocks`, `strip_css_comments`, and `resolve_var`) so `signals`,
  `validate --check-drift`, and `init --mode capture` share one read-only scan
  path. `signals --root <dir>` keeps its exact 9 top-level keys unchanged.
- **In-memory pre-validation before disk writes (`init`)**: validate `--root`,
  `--mode`, `--modules`, target directory conflicts, and render `DESIGN.md` plus
  all requested `design/<mod>.md` stubs completely in memory before backing up
  or writing any UTF-8 LF file (zero trailing whitespace). With `--force`,
  conflicts are renamed to `<name>.bak-<YYYYMMDD-HHMMSS>` only after rendering
  succeeds.
- **Scope firewall (`init`)**:
  - `--mode reproduce` exits `2` with an explicit redirect to
    `image-to-ui-skill`.
  - ADR-0015 (#231) extends the original five names after 1.0.0. Creation
    accepts `routes`, `components`, `icons`, `motion`, `interaction`, `effects`,
    `shaders`, `scenes`, deduplicated in input order. Unknown names, paths,
    `3d`, `scene`, `shader` and `@scenes/*` remain invalid even in mixed lists.
  - `--add-modules` accepts only the three visual names and an optional
    `--root`. Require a nonempty, valid UTF-8 main document. Keep previous
    bytes and files, append only missing visible mounts and create only
    missing files. Addition preflight and appending use the same visible
    visual mounts as `--check-visual-modules`. Count nested list entries,
    excluding quoted fences and code indented relative to the list item.
    Check paths during addition and leave record validation opt-in.
    Back up a changed main file with a microsecond suffix.
    Keep the spelling of a unique case-insensitive main filename.
    Repeating an unchanged request creates no backup. Accept one list
    per invocation. Reject repeated list options, ambiguous paths,
    links and backup collisions before writing. Stage complete files in
    the same directory, check identity and bytes before publication and
    prefer exclusive hard links for new files and backups. On filesystems
    without hard links use a no-replace rename if available. That path
    temporarily moves the original to the backup name. Roll back owned
    writes on I/O failure. Preserve another writer's changes and any
    needed recovery copy. The caller must still pause other writers.
    See [creation and conflict tests](../../../skills/development-workflows/design-atlas/tests/test_design_init.py).
  - See [Visual contract v1](../../../skills/development-workflows/design-atlas/references/design-modules.md#visual-contract-v1)
    for the single JSON section, typed references, parameters, resource
    sources and per-module fallback fields. Existing custom mounts keep
    the original validation rules.
- **Anti-raw-dump capture caps (`init --mode capture`)**: `capture_tokens_from_project`
  deduplicates scanned CSS custom properties with semantic priority ordering and
  enforces hard caps (`CAPTURE_MAX_COLORS=24`, `CAPTURE_MAX_DARK_COLORS=16`,
  `CAPTURE_MAX_TYPOGRAPHY=8`, `CAPTURE_MAX_ROUNDED=8`, `CAPTURE_MAX_SPACING=10`),
  recording excess categories and missing states in `omitted:` and writing
  `status: draft` plus `<!-- captured from existing UI: ... -->`.
- **Pure-stdlib validation (`validate`)**:
  - Parses `stitch`, `theme`, and `legacy` `DESIGN.md` files without third-party
    YAML dependencies; masks Markdown fenced code blocks, inline code spans, and
    HTML comments while preserving exact 1-based line numbers.
  - `ERROR` rules: `yaml-syntax`, `yaml-root-type`, `invalid-status` (outside
    `seed|draft|verified`), `invalid-omitted` (must be list of non-empty
    strings), `dangling-token-ref`, `invalid-module-mount` (missing file,
    absolute path, `..` traversal, or symlink escaping `<project-root>`), and
    `missing-adaptation-boundary` (for `mode: adapt`, requiring structured
    coverage of `Keep`/`保留`, `Replace`/`替换`, `Never Copy`/`禁止照搬`).
  - `WARN` rules (escalated to `ERROR` under `--strict`): `lifecycle-status`
    (`seed`/`draft`), `omitted-items`, `unresolved-placeholder`,
    `unanchored-subjective-adjective` (subjective phrase without a concrete
    number, color literal, `{group.token}`, or `--css-var` anchor on the same
    line), `raw-style-dump` (`> 65536` bytes, `> 80` frontmatter colors, or
    `> 30` undeclared body color literals), `contrast-below-aa`, `token-drift`
    (with `--check-drift`), `upstream-token-ref`, `spacing-off-grid`, and
    `spacing-hierarchy-inversion`.
  - **4px spacing grid & Gestalt hierarchy checks (`0.14.0`)**:
    - `spacing-off-grid` (`WARN`; `ERROR` under `--strict`) checks numeric `px`
      and `rem` (`1rem = 16px`) entries under `spacing:` that are `> 2px` and
      not multiples of `4px`. Exemptions: `0`, `1px`, `2px`, non-numeric
      metadata such as `sourceScale`, and values matching a declared upstream
      catalog entry's own `spacing:` (so all 205 offline catalog entries,
      including `brand:apple` `17px`, pass default `validate` with 0 `ERROR`).
    - `spacing-hierarchy-inversion` (`WARN`; `ERROR` under `--strict`) flags
      non-monotonic step ladders or inverted semantic spacing ordering.
  - **4px Gestalt `init` skeleton & verbatim `capture` reminders (`0.14.0`)**:
    - `init --mode scratch|adapt` emits a 4px spacing ladder preserving `md: 16px`
      plus a `## Layout` Gestalt role table and the `intra-group < sibling-group < section`
      and `inner-gap <= container-padding < outer-gap` invariants.
    - `init --mode capture` preserves captured non-4px CSS spacing variables
      verbatim for `validate --check-drift` parity and appends a `spacing-grid:`
      reminder to both `notes` and `omitted`.
  - **Non-blocking typography structure checks & `<bdi>` tolerance (`0.20.0`, `ADR-0012`)**:
    - `design_catalog.py validate` (via `design_doc.validate_design_file()`) adds
      three non-blocking `WARN` rules (escalated to `ERROR` only under `--strict`)
      over structured `typography` `fontSize`/`font-size` and `lineHeight`/`line-height`
      tokens (supporting `{group.key}` resolution; skipping plain font-family maps
      and non-evaluable expressions such as `clamp()`, `calc()`, `em`, `%`, `vw`):
      `typography-fixed-line-height` (explicit length/`%` line-height; unitless and
      `normal` pass), `typography-scale-inversion` (inverted static `px`/`rem` scale
      using Web `1rem = 16px` across `display`/`hero` > `h1`–`h4` > `body`/`body-md`/`base`/`text-base`),
      and `typography-body-floor` (body aliases `< 14px`; `14px`/`0.875rem` pass).
    - Per-token baseline exemption against the provenance-matched catalog entry keeps
      all `207` catalog entries (`206` visible + superseded `style:riso`) at `0 ERROR`
      and `0 WARN` across the three new typography rules while preserving existing
      legitimate warnings on `brand:mistral.ai` and `brand:claude`; tampering a single
      upstream token immediately revokes its exemption.
    - `HTML_TAGS` in `scripts/design_doc.py` includes `"bdi"` so bare `<bdi>` / `</bdi>`
      in `DESIGN.md` prose produces zero `unresolved-placeholder` warnings.
  - **Non-blocking translucent worst-alpha WCAG 2.1 & ambiguous hex-alpha checks + companion stub upgrades (`0.21.0`, `ADR-0013`)**:
    - `design_doc.validate_design_file()` (via `design_catalog.py validate`) removes the `bg_alpha < 1.0` skip in `_check_contrast` and adds `translucent-contrast-below-aa` (`WARN` default, `ERROR` under `--strict`): for every `CONTRAST_PAIRS` pair with `0 <= bg_alpha < 1.0`, composite the background over `#FFFFFF` and `#000000` (applying foreground alpha over each composite when present), compare the unrounded worst ratio against `4.5:1`, and scan the deterministic `0.01` grid from `ceil(bg_alpha * 100) / 100` through `1.00` backwards from `1.00` (no binary search) to report `min_safe_alpha` (safe suffix `a*` where `[a*, 1.00]` all pass, or `null` when `1.00` fails, surfacing any interior `feasible_alpha_bands` such as `rgba(255, 255, 255, 0.459)` on `rgba(0, 0, 51, a)`).
    - `ambiguous-hex-alpha` (`WARN` default, `ERROR` under `--strict`) flags 4-digit `#RGBA` and 8-digit `#RRGGBBAA` literals in frontmatter `colors:`, advising explicit `rgba(r, g, b, a)`.
    - Paired `(fg_value, bg_value)` baseline exemption matches provenance-validated catalog entries and rendered colourway presets (including all 10 `style:air-bloom` presets) so all `207` entries and presets stay at `0 ERROR` and `0` new-rule `WARN`, while tampering either foreground or background or forging/invalidating provenance/palette revokes exemption immediately.
    - `design_catalog.py init --mode scratch --modules components,motion` keeps root `DESIGN.md` frontmatter lightweight while upgrading `design/components.md` (`## UI Layer Boundary`) and `design/motion.md` (`## Motion Inventory`).
  - **Strict read-only `nsh` signaling & `DA15` judged-only parity (`0.21.0`, `ADR-0013`)**:
    - `design_catalog.py signals` adds `NSH_SPEC = "references/implementation-nsh.md"` and `NSH_CARGO_PACKAGES = frozenset({"nsh", "nsh-core", "nsh-base", "nsh-longbridge"})` (strictly disjoint from `GPUI_PATCH_PACKAGES`, `CARGO_FRAMEWORKS`, and `TAURI_CARGO_PACKAGES`, with explicit Cargo `package` field overriding alias keys) plus strict root `nsh.json` JSON-object validation (malformed/empty/non-object files record `nsh.json skipped: ...` without reporting `"nsh"`), keeping 9/10 top-level keys, shared CSS scanner, non-NSH `notes`, and `route()` unchanged.
    - `DA15` (`Reflex` / `J`) is registered solely in `references/anti-slop.md` and `scripts/slop_check.mjs` `TIERS` / `CLASSES` (`IMPLEMENTED = 33`, exit codes `0`/`1`/`2` unchanged; `da15-waiver` locks valid `DA15` acceptance paired with Floor `26a`/`40` rejection), while `references/review-prompt.md` splits Native Q7/Q9 across GPUI, Tauri, Swift/AppKit, and NSH, and pure Rust / non-Web native NSH TSX skips Web `slop_check.mjs`.
  - **Unrounded WCAG 2.x reuse**: `_check_contrast` reuses `palette.over`,
    `palette.contrast`, and `palette.TEXT_MIN` (`4.5`) with unrounded comparison
    over light and `-dark` foreground/background pairs (opaque pairs emit
    `contrast-below-aa`, while translucent backgrounds `0 <= bg_alpha < 1.0`
    route to `translucent-contrast-below-aa` against `#FFFFFF` and `#000000`).
  - **General upstream prose-typo downgrade**: when a `DESIGN.md` carries a
    `<!-- design-atlas: entry=<id>; source=... -->` provenance comment matching
    an offline catalog entry, any dangling `{group.token}` body reference that
    already exists verbatim in that catalog entry is downgraded to
    `upstream-token-ref` (`WARN`) so all 205 catalog entries pass `validate`
    with exit `0`, while user-introduced dangling references remain
    `dangling-token-ref` (`ERROR`).
- **`slop_check.mjs` non-blocking `NOTE` & `DA9`/`DA10`/`DA11`/`DA12`/`DA13` registration contract**:
  `readContractNotes(design)` inspects parsed `DESIGN.md` frontmatter and emits
  `NOTE` findings (`gate: "contract"`, `tier: "note"`, `grade: "NOTE"`) with
  `rule: "design-omitted"` for non-empty `omitted` lists and
  `rule: "design-status"` for `status` in `seed` / `draft`. These `NOTE`s never
  affect Floor/House/Reflex counts or change `slop_check.mjs` exit codes
  (`0` / `1` / `2`), and structural validation remains exclusively in
  `design_catalog.py validate`. In `0.14.0`, `DA9` is registered strictly in
  `TIERS` (`"reflex"`) and `CLASSES` (`"J"`) with zero mechanical CSS
  `margin`/`padding`/`gap` detector, accepting valid manual Reflex waivers
  without altering exit codes. In `0.16.0` (`ADR-0006`), `DA10` (**Focal Budget**)
  and `DA11` (**Metric Context**) follow the identical judged-only contract:
  registered strictly in `TIERS` (`"reflex"`) and `CLASSES` (`"J"`) with zero
  mechanical detectors (keeping `IMPLEMENTED` at 33 mechanical gates), accepting
  valid manual Reflex waivers without altering exit codes (`0` / `1` / `2`),
  linking missing `DA11` baselines to marked slots under unwaivable Floor gate
  `46a`, and adding no `validate` radius rule. In `0.17.0` (`ADR-0008`), `DA12`
  (**Workbench Sidebar Anatomy** & translucent rail readability) extends this
  exact judged-only parity contract: registered strictly in `TIERS` (`"reflex"`)
  and `CLASSES` (`"J"`) with zero mechanical detectors (`IMPLEMENTED` stays at
  33 mechanical gates; exit codes `0` / `1` / `2` unchanged; no new `validate`
  sidebar rule), validated by `tests/fixtures/slop/da12-waiver/` (clean HTML +
  `DESIGN.md` with `<= 3` waivers accepting `DA12` and rejecting Floor `40` and
  `46a` with exactly 2 `waiver-rejected` `NOTE`s). In `0.18.0` (`ADR-0010`),
  `DA13` (third-party motion-library integration hygiene, **Motion Frequency
  Gate**, and JS reduced-motion guard) extends the identical judged-only parity
  contract: registered strictly in `TIERS` (`"reflex"`) and `CLASSES` (`"J"`)
  with zero mechanical detectors (`IMPLEMENTED` stays at 33 mechanical gates;
  exit codes `0` / `1` / `2` unchanged), explicitly scoping manual `DA13`
  waivers to discretionary motion choices while keeping Tier 3 non-commercial /
  Pro license limits, `ADR-0005` no-fork GPUI, Track B `<= 1` idle frame / `60s`
  budgets, and all Floor gates (`10a`, `15`, `27`, `33`, `48`) non-waivable and
  independently enforced, validated by `tests/fixtures/slop/da13-waiver/` (clean
  HTML + `DESIGN.md` with `<= 3` waivers accepting `DA13` and rejecting Floor
  `27` and `48` with exactly 2 `waiver-rejected` `NOTE`s). In `0.18.0`,
  `design_catalog.py signals` also emits one read-only `notes` hint pointing to
  `references/motion-libraries.md` (`MOTION_LIBRARIES_SPEC`) when
  `components.json` or `package.json` (`dependencies`/`devDependencies`)
  declares `motion`, `framer-motion`, `gsap`, `@radix-ui/*`, `@base-ui/*`, or
  `@base-ui-components/*`, while strictly preserving the 9 top-level keys of
  `collect_signals()` and no-`--prompt` CLI (plus the 10th `prompt` key when
  `--prompt` is non-empty), keeping non-motion `notes` identical, and leaving
  `DEP_HINTS`, `FRAMEWORKS`, and `route()` scoring untouched. In `0.20.0`
  (`ADR-0012`), `DA14` (typography system, mixed-script **Orphan-Unit Binding**,
  and `<= 200 KB` Web font hygiene) extends the identical judged-only parity
  contract: registered strictly in `TIERS` (`"reflex"`) and `CLASSES` (`"J"`)
  with zero mechanical detectors (`IMPLEMENTED` stays at 33 mechanical gates;
  exit codes `0` / `1` / `2` unchanged), explicitly scoping manual `DA14` waivers
  and `references/review-prompt.md` contract-declaration allowance rules away
  from commercial Webfont licensing/clean-room red lines, Windows GPUI
  DirectWrite two-weight constraints (`400`/`600` only, keeping `DA11` metrics
  at `400`), Tier 3/`ADR-0005`/Track B, and all Floor gates, validated by
  `tests/fixtures/slop/da14-waiver/` (accepting valid `DA14` while rejecting
  Floor `48` and `55a` with 2 `waiver-rejected` `NOTE`s). Also in `0.20.0`,
  `design_catalog.py signals` runs an isolated bounded read-only Web font /
  typography probe (`TYPOGRAPHY_SYSTEM_SPEC = "references/typography-system.md"`
  covering `@fontsource/*`, `@fontsource-variable/*`, `@tailwindcss/typography`,
  comment-stripped `@font-face` in scanned CSS, and a separate 24-file / 128 KB
  comment-stripped Web template scan for `next/font` and external font hosts)
  emitting through `notes` only without altering the shared CSS scanner budget,
  9/10 top-level keys, or `route()` scoring.

### 4. Exit-Code Matrix

| Command | Exit `0` | Exit `1` | Exit `2` | Exit `3` |
| :--- | :--- | :--- | :--- | :--- |
| `design_catalog.py init` | Created or extended the contract, including unchanged additions | — | Invalid mode, module, option combination or path, invalid existing contract for additions, backup collision or I/O failure | Creation would overwrite files without `--force` |
| `design_catalog.py validate` | 0 `ERROR` findings (`WARN` allowed unless `--strict`) | >= 1 `ERROR` finding (or >= 1 `WARN` under `--strict`) | Missing `DESIGN.md`, unreadable file, or invalid `--root` / `--design` | — |
| `slop_check.mjs` | 0 open FAIL and 0 open REFLEX (`NOTE` allowed) | >= 1 open FAIL or REFLEX | Bad arguments or `no scannable files` (stdout empty) | — |

### 5. Tests Required

- `tests/test_seed_palette.py`, `tests/test_color_roles.py`, `tests/palette-preview.test.mjs` and `tests/test_release_0220_contract.py`: independent ratios, real JSON round trips, mode-specific damage, drift and opt-in diagnostics, preview tampering, CLI examples and release compatibility.

- `tests/test_design_validate.py`: YAML parser edge cases, Markdown code/comment
  masking with exact line numbers, `@` mount security (`..`, absolute paths,
  symlinks), `mode: adapt` boundary checks, unrounded WCAG 2.x contrast,
  CSS light/dark drift scanning, `--strict` escalation, `--format json`, and
  all 205 offline catalog entries passing `validate` with exit `0`.
- `tests/test_visual_modules.py` covers #231 examples, creation, additions,
  parser and path failures, typed references, strict and read-only checks.
- `tests/test_design_init.py`: `scratch` / `adapt` / `capture` modes, 1+8
  companion stubs, idempotent incremental mounts, conflict and partial-write
  recovery, anti-dump capture caps, `reproduce` and `3d` exit-`2` rejections,
  overwrite protection (exit `3`) and `--force` backup, and every
  generated `DESIGN.md` passing `validate` with exit `0` (`capture` also passing
  `validate --check-drift` with 0 `token-drift`).
- `tests/slop_check.test.mjs`: `design-omitted` and `design-status` non-blocking
  `NOTE` findings in text and `--json` output with exit `0` preserved, plus
  `DA9`, `DA10`, `DA11`, `DA12`, and `DA13` `TIERS`/`CLASSES` parity, zero new
  detectors (`IMPLEMENTED` stays 33), `tests/fixtures/slop/da10-da11-waiver/`,
  `tests/fixtures/slop/da12-waiver/`, and `tests/fixtures/slop/da13-waiver/`
  Reflex waiver acceptance paired with unwaivable Floor `27`/`40`/`46a`/`48`
  rejection, and inline waiver edge cases.
- `tests/test_design_modules_contract.py`, `tests/test_spacing_gestalt_contract.py`,
  `tests/test_information_hierarchy_contract.py`,
  `tests/test_sidebar_architecture_contract.py`,
  `tests/test_motion_libraries_contract.py`, `tests/test_gpui_motion_contract.py`,
  `tests/test_da13_contract.py`,
  `tests/test_release_0130_contract.py`, `tests/test_release_0140_contract.py`,
  `tests/test_release_0150_contract.py`, `tests/test_release_0160_contract.py`,
  `tests/test_release_0170_contract.py`, & `tests/test_release_0180_contract.py`:
  1+5, spacing-gestalt, information-hierarchy, sidebar-architecture,
  motion-libraries, GPUI `v0.3.0`/`v1.0.0` row-bound motion probe, and `DA13`
  contracts, `SKILL.md` / `README.md` / `agents/interface.yaml` /
  `evals.json` (`1..112`, canonical baseline `1..104` digest + ID `37` verbatim)
  release locks, and clean-room scan.
- `tests/test_air_bloom_palette.py` and `tests/test_release_0190_contract.py`:
  all 10 `style:air-bloom` presets (`340` gated pairs across Light/Dark), exact original 3-stop hex preservation, anchor circular separation `> match_degrees (12°)`, disjoint non-generic bilingual keywords, curated-only `hue:<0-359>` exit `2` with zero writes, fail-closed `--format css` empty stdout on gate failure, `apply` / `render` round-trip and `validate --strict` 0-error pass across all 10 presets, `slop_check.mjs` `DECLARED['2a']` auto-waiver on `wisteria-air` / `rose-quartz` paired with undeclared purple-blue failure, exact `10 x 2 x 15 = 300` token parity + `slop_check.mjs` exit `0` on `assets/reference/air-bloom/index.html`, and `0.19.0` entrypoint/evals (`1..112` digest + `113..118`)/`ADR-0011`/clean-room release locks.
- `tests/test_typography_system_contract.py`, `tests/test_typography_cross_stack_contract.py`, `tests/test_da14_contract.py`, `tests/test_design_validate.py` (`0.20.0` CLI typography rules, `<bdi>`, all `207` catalog entries), `tests/slop_check.test.mjs` (`DA14` + `da14-waiver`), and `tests/test_release_0200_contract.py`:
  `ADR-0012` & 4 glossary terms, single-source `references/typography-system.md` & 5 sibling pointers + Restyle order, isolated `signals` Web font probe (`TYPOGRAPHY_SYSTEM_SPEC`) with zero shared-CSS/route perturbation, real CLI `design_catalog.py validate` 3 typography `WARN`/`--strict` rules + `<bdi>` + `207`-entry baseline exemption + tampered-token revocation, GPUI/Windows GPUI (`400`/`600` & `DA11` `400`)/Tauri/macOS cross-stack alignment, `DA14` judged-only parity (`IMPLEMENTED = 33`), narrowed `review-prompt.md` + `Unverified` slot + Native Q7/Q9 sync, `da14-waiver`, relaxed `0.18.0`/`0.19.0` release locks, and `0.20.0` entrypoint/README `## 命令` (`206`/`207`)/evals (`1..118` digest + `119..126`)/`206`/`207` catalog byte-invariance/clean-room locks.
- `tests/test_nsh_and_governance_contract.py`, `tests/test_design_validate.py` & `tests/test_design_init.py` (`0.21.0` translucent worst-alpha WCAG 2.1 + `0.01`-grid safe-suffix / non-monotonic反例 + `ambiguous-hex-alpha` + paired `(fg, bg)` `207`/10-preset exemption + `UI Layer Boundary`/`Motion Inventory` stubs), `tests/test_gpui_contract.py` / `tests/test_gpui_motion_contract.py` / `tests/test_desktop_materials.py` / `tests/test_desktop_signals_stacks.py` (`gpui-kit v1.1.0`, `window-vibrancy v0.9.0`, Wayland optional extension note, universal Tauri `WKWebView` pitfalls), `tests/test_da13_contract.py` / `tests/test_da14_contract.py` / `tests/test_da15_contract.py` / `tests/slop_check.test.mjs` (`DA15`, tightened checklist slicing + negative `DA14` deletion test, `da15-waiver`, 4-stack Native Q7/Q9 split), and `tests/test_release_0210_contract.py`:
  `ADR-0013` & 4 glossary terms, relaxed `0.15.0`/`0.20.0` locks, `0.21.0` entrypoint (`description <= 1024`, universal Tauri entry relaxation, NSH `slop_check.mjs` split), `README.md` `qiaomu-meta` 6-precedent ledger, evals `1..126` canonical digest + `127..136`, `206`/`207` byte-invariance, and full in-skill + out-of-skill tracked-file hygiene & clean-room scans.
