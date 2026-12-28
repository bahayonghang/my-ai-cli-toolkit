# Skill Authoring Conventions (this repo)

> Executable contracts distilled from the windows-dev-process-cleanup overhauls
> (2026-07-07 and 2026-07-22) and the md-improver twin-skill optimization
> (2026-07-08).
> Follow these when creating or refactoring anything under `skills/`.

## Plotting layout defaults (academic-figure 1.2.0)

Distilled from the academic-figure layout-defaults task (2026-08-20). Apply
when a skill both *creates* figures and *reproduces* catalog originals.

- Put canvas ratio, axis headroom, and type-size-vs-plot-box numbers in **one**
  reference file. Recipes, QA checklists, and visual-review items point there.
  Do not copy the numbers into `SKILL.md`.
- A publication-default change does **not** rewrite catalog reproduction
  scripts (`from-data` / `from-image`). Those scripts keep the source figure's
  `figsize` and `ylim`.
- Machine layout checks that catch a tight axis or a crowded plot box stay
  `WARN`. Missing glyphs stay `FAIL`.

## Script references in SKILL.md

- Every command in SKILL.md that runs a bundled script must use the literal
  placeholder path form: `pwsh -NoLogo -File "<skill-dir>/scripts/foo.ps1"` /
  `python "<skill-dir>/scripts/foo.py"`.
- Bare relative `scripts/...` breaks at runtime: the agent's CWD is the project,
  not the skill directory, and `$SKILL_DIR` is NOT set as an env var.
- Reference implementations: `gh-pr-release`, `academic-figure`, `archive-planning`,
  `windows-dev-process-cleanup` (the latter enforces it with a lint test).

## Frontmatter contract

- Required top-level keys: `name`, `description`, `category`, `tags`, `version`.
- `scripts/check.py` hard-fails on: missing name/description, angle brackets in
  description, description > 1024 chars, category not matching the directory.
  Missing category/tags is only a warning — treat warnings as failures anyway.
- Descriptions for user-facing skills should carry both English and Chinese
  trigger phrases and cover every functional half of the skill.

## Agent interface files

- The per-skill agent interface lives at `agents/interface.yaml`
  (keys: `display_name`, `short_description`, `default_prompt`).
  Do not introduce variant filenames (`openai.yaml` was the one outlier; renamed).

## Testing PowerShell-backed skills

- Put tests in `<skill>/tests/*.mjs`; `just node-test` auto-discovers anything
  matching `skills/**/tests/*.mjs` and runs it with `node --test`.
- Gate on environment, never fail for missing platform:
  `skip: process.platform !== 'win32' ? 'requires Windows' : pwshAvailable() ? false : 'requires pwsh'`.
- Force UTF-8 before parsing pwsh stdout as JSON:
  prepend `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; ` to `-Command`.
- Unit-test pure functions without paying for a script's top-level side effects
  by AST extraction: `[Parser]::ParseFile(...)` → `FindAll(FunctionDefinitionAst,
name)` → `Invoke-Expression $fn.Extent.Text` (see `audit-scripts.test.mjs`).
- Make destructive paths injectable (e.g. a `[scriptblock]$KillAction` parameter)
  so tests can shim the side effect and assert what would have been executed.
- PowerShell trap that motivated all this: a plain (non-advanced) function called
  with a wrong parameter name does NOT error — the argument falls into `$args`
  and the declared parameter stays null. Cleanup ran as a silent no-op while
  reporting success. Always cover the destructive path with a shim test.

## Windows helper scan traps (storage-analyzer 0.1.0)

- Validate `--output` (absolute path, argparse errors) **before** walking disks. A relative `--output` that is checked after `scandir` will still scan the real home directory in tests.
- Do not probe `A:\\`–`Z:\\` with `os.path.exists`. Missing floppy/optical letters can stall for tens of seconds. Use `GetLogicalDrives` and only call `disk_usage` on bits that are set.
- `ProgramFiles` vs `PROGRAMFILES` can both appear in a Node `spawnSync` env block; Windows keeps one case. Tests that must not walk `C:\Program Files` should pass an explicit `--program-files` absolute override.
- Treat directory junctions as links (`os.path.isjunction` and `FILE_ATTRIBUTE_REPARSE_POINT`), not only `os.path.islink`.

## Verification traps in this repo

- `git status` looks clean while untracked files exist: the repo sets
  `status.showUntrackedFiles = no`. Use `git status --porcelain -uall` or
  `git ls-files --others --exclude-standard` before trusting "clean".
- After changing any SKILL.md frontmatter, run `just docs-sync` and commit the
  regenerated `docs/` catalog pages, or `just ci` fails at step 1 (`docs-check`).
- Generated catalog pages are LF (`docs/**` rules in `.gitattributes`). On
  Windows with `core.autocrlf=true`, rewriting those pages as CRLF (or running
  an old `docs-sync` that always overwrote files) makes Git show empty diffs.
  The generator skips a write when the UTF-8 bytes already match.
- The post-edit formatter hook rewrites markdown tables/fences. A markdown
  example block that itself contains ``` fences must use a 4-backtick outer
  fence, or the formatter's auto-closing produces swallowed sections (bit both
  `update-guidelines.md` files in the md-improver skills).

## Compact workflow must name every surface

> Distilled from herdr-orchestra 0.2.0 (2026-09-08).

- Operators follow the root `SKILL.md` numbered Compact Workflow first. A
  pane-vs-agent (or CLI-vs-TUI) exception that lives only in a reference will
  not run.
- If a reference allows more than one execution surface, the compact steps
  must choose that surface before the default start command. Keep the long
  rule in one reference; the root file only names the decision and points.

Wrong: Compact step 3 always `agent start`, while `delegation.md` says one-shot
jobs use `pane run`.

Correct: Compact step 3 selects pane or agent; `delegation.md` owns the
criteria.

## Wait needles must not be in the sent command

> Distilled from herdr-orchestra 0.2.0 (2026-09-08).

- `herdr pane wait-output --match TEXT` (and similar terminal wait matchers)
  search the buffer immediately. If `TEXT` is a substring of the command just
  sent, the wait returns before the process finishes.
- Put the pane id in the position the live `herdr pane` help lists (currently
  the first positional). Construct the end marker so the wait needle is not a
  contiguous substring of the `pane run` text (runtime concatenation, or wait
  for a line that is not the command itself).

## Governed PowerShell trust evidence

### 1. Scope / Trigger

Apply this contract when a Governed skill ships one or more `.ps1` files and
uses yao-meta to generate its `trust report`.

### 2. Signatures

```powershell
python "<yao-meta-dir>/scripts/trust_check.py" "<skill-dir>" `
  --output-json "<skill-dir>/reports/security_trust_report.json" `
  --output-md "<skill-dir>/reports/security_trust_report.md"
```

### 3. Contracts

- The generated trust inventory scans supported Python script surfaces; it does
  not automatically inspect PowerShell source.
- When `.ps1` files exist, `Scripts: 0` is an inventory limitation, not a safety
  pass. Append a literal `missing evidence` boundary to the generated Markdown.
- Name the manually inventoried `.ps1` files and pair them with deterministic
  parse, fixture, injected-side-effect, and audit/`-WhatIf` evidence.
- Keep host-local absolute paths out of committed JSON reports.

### 4. Validation & Error Matrix

- `.ps1` exists and generated script count is `0` -> keep the report, add the
  PowerShell `missing evidence` boundary, and require manual/test evidence.
- Any real termination, registry write, or other irreversible action in a test
  -> fail the gate; replace it with an injected shim.
- Provider execution, human adjudication, or telemetry was not run -> record
  each item as `missing evidence`; fixture success cannot substitute for it.

### 5. Good / Base / Bad Cases

- Good: two `.ps1` files are manually inventoried, fixture-backed tests pass,
  live checks use audit or `-WhatIf`, and the report discloses the scan gap.
- Base: no PowerShell files exist; interpret the generated script count using
  the tool's normal supported-language contract.
- Bad: publish `Scripts: 0` as proof that a PowerShell package has no executable
  risk.

## design-atlas first-party catalog entries

`skills/development-workflows/design-atlas/scripts/build_catalog.py` (formerly `design-md`) rebuilds
`assets/catalog/brands/*.md`, `assets/catalog/styles/*.md`, and `index.json`
from the two upstream checkouts. It then deletes any `brands/*.md`,
`styles/*.md`, or `scenes/**/*.md` file that is not in that output. It does
not delete `first-party/` or `LICENSES/`.

- Put an original style in `assets/catalog/first-party/<slug>.md`. Put a scene
  entry at `assets/catalog/scenes/<category>/<slug>.md` and keep the same bytes
  in `assets/catalog/first-party/<slug>.md`.
- `assets/catalog/first-party/manifest.json` may be one entry object or an
  array of entry objects. `style:airy-glass` stays a first-party style entry.
- Set `source` to `first-party`. Do not add it to `index.json` `sources`, and
  do not add the slug to the upstream list in `categories.json`.
- `build_catalog.py` copies each first-party markdown to the entry `path`.
  A style is inserted in style-slug order. A scene uses
  `scenes/<category>/<slug>.md`. The merge runs only when the manifest exists.
- `design_catalog.py` provenance for `source == "first-party"` must not cite
  the VoltAgent or Bergside commits.
- Keep the two markdown copies byte-identical, UTF-8, LF, no trailing
  whitespace. A hand edit that touches only `styles/<slug>.md` or
  `scenes/<category>/<slug>.md` is overwritten on the next rebuild.

### Hallmark themes, overlays, and slop_check (design-atlas 0.3.0)

> Distilled from the design-atlas upgrade (2026-10-29).

- `theme:*` files under `assets/catalog/themes/` are build output from the
  hallmark checkout. Change a theme by changing the converter in
  `build_catalog.py`, then rerun
  `build_catalog.py --themes-only --hallmark <checkout> --out <catalog>`.
  `--themes-only` keeps brand, style and scene entries byte-identical, so a
  theme refresh never needs the VoltAgent or Bergside checkouts.
- `assets/catalog/overlays/dedup.json` and `overlays/routing.json` are
  first-party and never cleaned by a rebuild. A new upstream theme slug fails
  the build until `dedup.json` has a verdict for it. `routing.json` must cover
  every routable entry (non-superseded style, scene, theme); the overlay
  validation test in `tests/test_routing.py` enforces coverage and cluster
  consistency with `dedup.json`.
- A superseded entry keeps its id and file. It is hidden from `list`,
  `search` and `route` by default, and `show`/`apply` still work with a stderr
  note, so existing project `DESIGN.md` provenance stays valid.
- The theme converter fails the build on any `*.md` reference outside the
  allow-list (`texture.md`, `anti-slop.md`, `design-system-core.md`). Theme
  bodies cite hallmark gate numbers; `references/anti-slop.md` keeps those
  numbers, and lists unadopted ones in its appendix so no citation dangles.
- `scripts/slop_check.mjs` keeps its gate→tier map in sync with the gate
  table in `references/anti-slop.md`; `tests/slop_check.test.mjs` parses the
  table and fails on drift. Change both together.
- Do not vendor hallmark `sloplint.mjs`: it hard-fails any page without a
  Hallmark CSS stamp and reads fixed token names (`--color-paper`,
  `--space-*`). Port single gates with token-name-agnostic detection instead.
- Running `slop_check.mjs` on the whole skill directory exits 1 by design,
  because `tests/fixtures/slop/` holds deliberately failing pages.
- `slop_check.mjs` exit codes: 0 no open FAIL or REFLEX, 1 open findings,
  2 bad input. When the paths resolve and `collectFiles` returns no file
  (it keeps `.css`, `.html`, `.jsx`, `.tsx`, `.vue`, `.svelte`, `.astro` and
  `tailwind.config.*`), `run()` returns 2 through `fail()`: stderr carries
  `no scannable files`, the input paths, the file types read, and that the
  mechanical gates did not run; stdout is empty, with or without `--json`.
  A run that read nothing must not exit 0. Do not add a flag that allows an
  empty scan. Paths that hold at least one scannable file behave as before.
  (design-atlas 0.7.0)

### Restyle branch and judged DA gates (design-atlas 0.4.0)

- `DA1`–`DA8` are design-atlas-owned ids, class `J`. Register each one in
  `TIERS`, `CLASSES`, and the `references/anti-slop.md` gate table, and do not
  add a detector. They must not change `slop_check` exit codes. Floor gates
  `DA2` and `DA7` reject `waive` with a NOTE; a Reflex `DA*` waiver is
  accepted. Lock both outcomes in `tests/fixtures/slop/da-waiver/`.
- Gate 19 Chinese hits fail at House, same as the English hits, and stay
  waivable. Do not use a bare substring when the token sits inside an ordinary
  word (`天赋能力`, `天衣无缝`, `重新定义函数`, `全方位检查`). Lock one slogan
  hit and one ordinary miss. Do not add `打造`, `助力`, `智能`, or `高效`.
- Restyle rules live in `references/restyle.md` and must be listed in the
  SKILL.md References table. Do not copy text from
  LearnPrompt/vibecoding-humanizer; that checkout ships no license.

### Colourway dial (design-atlas 0.5.0)

- `assets/catalog/overlays/palettes.json` is first-party and kept across
  rebuilds. It is keyed by entry id; an entry without a key has no dial and
  its `apply` output must not change.
- An entry with a dial is a render template. Keep colour names out of its
  prose (use role tokens such as `{colors.input}`), and keep per-colourway
  text inside the `palette:begin` / `palette:end` blocks.
- Preset hex values are fixed by hand and proven by tests; derivation is the
  fallback for a brand hue far from every preset. Do not regenerate presets
  from `derive` in a rebuild.
- Material model (0.7.0): `style:airy-glass` holds with no blur. Field, paper
  and wells never blur; `backdrop-filter` appears only in overlay rules and
  overlay CSS. Each preset carries three blob hex values, and `fixed` carries
  the alphas and `control-edge`. Gates use the worst background (each blob
  over each field end, then paper). When a colourway fails, lower the blob
  chroma or opacity; do not make paper more opaque.
- The 3:1 boundary applies to inputs, checkboxes, radios and switches. Buttons,
  tags and segmented items with a text label and a fill get no outline.
- `assets/reference/airy-glass/index.html` is the target picture for stacks
  without CSS. Its `:root` values equal the mint preset and the `fixed`
  values, and its two dark token blocks equal `presets.mint.dark` and
  `fixed.dark`; change them together.
- Dark group (0.7.0, `bahayonghang/my-ai-cli-toolkit#51`): a colourway is a
  light group and a dark group with the same nine roles, and `apply` always
  writes both. Dark paper is its own colour at an alpha (`fixed.dark.sheet`),
  never white at an alpha. The entry carries the dark values as `-dark` keys
  in `colors:` and `elevation:` and states the rules in `## Dark Group`.
  There is no high-contrast palette: under high contrast only paper and
  overlays turn opaque.
- `render` swaps hex for hex across both groups. Keep the 18 default values
  distinct, and keep every preset and derived colourway from using a default
  hex in another role (`tests/test_palette.py` checks all 360 hues).
- Command contract, selection order, and required tests:
  `.trellis/spec/backend/skill-helper-command-contracts.md`.

### Dual-engine semantic-ink dial & `style:ink-paper` (design-atlas 0.9.0)

Source: `bahayonghang/my-ai-cli-toolkit#93` (`#94`–`#98`).

- Two models coexist inside `scripts/palette.py` and `assets/catalog/overlays/palettes.json`: `airy-glass` (default when `model` is omitted, translucent field + `hue:N` derivation) and `semantic-ink` (opaque 3-surface paper-and-ink + 8 semantic ink families, curated-only, 146 gated AA pairs across `canvas` / `surface` / `surface-raised` and `on-accent`, `--palette hue:N` exits `2`).
- `style:ink-paper` is a first-party style entry (`assets/catalog/first-party/ink-paper.md` byte-identical to `assets/catalog/styles/ink-paper.md`, UTF-8 LF, no `## Components`, colourway-neutral prose). Its contract keeps `muted` for enabled placeholders, `control-edge` for enabled form borders, `subtle` strictly for disabled controls paired with `disabled`/`aria-disabled="true"` plus non-color cues, `border-subtle` decorative-only, and `surface-raised` as a first-class AA content ground.
- `semantic-ink` rendering rewrites frontmatter `colors:` strictly by `(mode, role)` key name and regenerates 6 managed blocks (`colourway`, `colourway-dark`, `tokens-css`, `replacements`, `contrast`, `contrast-dark`) so shared hexes across roles never cross-contaminate on preset switch.
- `palette --format css` supports both models and leaves **stdout strictly empty** on any contrast gate failure (exit `1`, diagnostics on stderr) so output redirection cannot corrupt stylesheets.
- Upstream colourway presets (`flexoki`, `rose-pine`, `everforest`, `kanagawa`, `nord-slate`) record pinned `kind`/`repo`/`commit`/`palette_file`/`license`/`license_file`/`adoption` provenance in `palettes.json` and keep verbatim MIT license files under `assets/catalog/LICENSES/<name>.LICENSE` (retained across `build_catalog.py` rebuilds).
- `assets/reference/ink-paper/index.html` is a zero-external-request reference page locking all `6 x 2 x 33 = 396` CSS variables verbatim to `palettes.json`. It uses `:root[data-color-preset="<name>"]` so `slop_check.mjs` Gate 48 recognizes preset blocks as token-layer rules without modifying `slop_check.mjs`.
- Entrypoint hygiene: keep `SKILL.md` `description <= 1024` characters (`just skills-check`), keep `agents/interface.yaml` strictly to its three keys (`display_name`, `short_description`, `default_prompt`), and run `just docs-sync` after metadata or file-count changes.

### Craft recipe ownership (design-atlas 0.6.0)

- `references/craft-polish.md` owns applicability, recipes and per-state
  evidence. Root/build/restyle/core guidance links there instead of copying
  the recipes. `tests/test_craft_contract.py` checks reachability, local links
  and existing gate ownership; it does not score visual quality.
- Keep DA4/DA5/DA6/DA8 and the detector registry as the existing owners. A
  recipe adds no gate, waiver, exit code, catalog entry or palette behavior.
- Preserve the component API/props, semantics, dependencies and selected
  design. Reduced motion must reach the functional state immediately; focus
  rings must not wait for a transition. Ordinary streamed content may grow.
- Distinguish schema/static checks, hand-authored fixture runtime, actual
  baseline/candidate model outputs and human blind review. Pending output or
  runtime cases remain `missing evidence` with no inferred winner.

### GPUI implementation reference (design-atlas 0.7.0, expanded in 0.10.0 and 0.11.0)

> Updated in `design-atlas 0.15.0`: current upstream `**source**` anchors are `zed-industries/gpui` `v0.3.0` (`531fd5df`) and `longbridge/gpui-kit` `v1.0.0`, `references/gpui-windows.md` has six numbered sections, and `ADR-0005` amends external DirectComposition mounting; see `### GPUI v0.3.0 & GPUI Kit v1.0.0 source baseline and ADR-0005 boundary (design-atlas 0.15.0)` below. Historical 0.7.0–0.11.0 baseline facts remain below for provenance.

Source: `bahayonghang/my-ai-cli-toolkit#52`, parent `#47` (D3, D4, D10); updated by `#99` (`#100`–`#103`); 0.11.0 by a user-approved handoff (2026-12-06) carrying first-party MIT evidence from a stock `gpui-pre =0.3.15` desktop console, implemented via handoff (PR #117) and closing #112 (#113–#116).

- Two-layer on-demand routing. General GPUI guidance lives in
  `references/implementation-gpui.md` (read only when `signals` reports `gpui`),
  and Windows-specific GPUI guidance (the R1 material table, DWM dark-mode
  sync, the runtime `Mica -> Opaque` switch, Snap Layouts, CJK fallbacks and
  the two-weight rule, documented Win32/WinRT queries, dual-track native
  verification, and upstream engine limitations) lives in `references/gpui-windows.md` (read
  on demand only for Windows GPUI targets). `references/implementation.md`
  routes only to `references/implementation-gpui.md` from the stack table and
  section 5 and does not copy GPUI recipes or link `gpui-windows.md`.
  `SKILL.md` (References table and workflow steps 6–7),
  `references/implementation-gpui.md`, and `references/review-prompt.md` (Native
  window variant) route on demand to `references/gpui-windows.md`. There is no
  generic native stack layer, and no other native framework has a reference.
- Capabilities are probed against pinned anchors. `references/implementation-gpui.md`
  tells the agent to find the GPUI source the project resolves to
  (`cargo metadata`) and grep it for each symbol, with separate capability
  probe tables for upstream GPUI (`zed-industries/zed` `322cd509`) and
  `gpui-kit` (`longbridge/gpui-kit` `v0.12.0`, pinning `gpui-pre =0.3.15`). A
  symbol that was not found in source is written as 「未验证」, never as a
  remembered API name.
- Three-tier evidence labels and dated sources.
  - **run**: rendered and measured on Windows on one of two MIT anchors, and
    valid only for that anchor's engine, build type, and Windows build.
    `devsweep#5` (upstream `gpui` 0.2.2 at `322cd509`, debug, 2026-11-16) is
    cited by its conclusions-table letter, as in `(B, **run**)`, and appears
    only in `references/implementation-gpui.md`. `stock gpui-pre 0.3.15`
    (unpatched `gpui-pre =0.3.15` + `gpui-kit` `v0.12.0`, release, Windows 11
    Build 26300 at 125% DPI, 2026-12-06) is local evidence with no public link:
    every such claim is written `**run** (stock gpui-pre 0.3.15)` and its
    `Last verified` line cites the public source of the mechanism. It is the
    only run anchor `references/gpui-windows.md` may use, and its results stay
    「未验证」 on upstream `322cd509` until reproduced there.
  - **source**: API/symbol contracts read first-hand from pinned upstream
    source (`zed-industries/zed` `322cd509`, `longbridge/gpui-kit` `v0.12.0`)
    or official Microsoft Learn documentation, each carrying
    `Last verified: <date> against [label]` and an `https://` reference link.
  - **未验证**: unexecuted recipes, undocumented fallbacks (such as registry
    keys `AppsUseLightTheme` / `EnableTransparency`, which must never cite
    Microsoft Learn), and runtime observations from third-party apps using
    patched `gpui-pre` (explicitly attributed as not reproduced on upstream
    GPUI).
- Platform status is stated. Windows is verified only for rows marked **run**,
  per anchor, with the date and the GPUI version. Section 11 lists the nine OS
  switches the stock run did not change (all 「未验证」); macOS and Linux remain
  「未验证」.
- Desktop glass goes through a decision gate (section 4). A GPUI desktop
  workbench that asks for glass, frosted, translucent, Mica, or Fluent material
  takes the system backdrop (`### System-backdrop Fluent/Mica surfaces`, the R1
  opaque fallback, a `RootPlugin` root, shadow-free surfaces). The synthesized
  `style:airy-glass` field is used only when it is named or already in
  `DESIGN.md`, with its four GPUI trade-offs stated. This is a GPUI adapter,
  not a catalog entry; the catalog stays at 204 entries.
- Strict clean-room firewall. Never read or copy text, code, shaders, or config
  from AGPL-3.0 third-party repositories (including local gitignored checkouts)
  or from `longbridge/gpui-kit` skills (`NOASSERTION`). Never list or recommend
  private vendor patch APIs as standard upstream GPUI calls. The forbidden
  source paths and private patch API names never appear literally under the
  skill directory, test files included.
- When `collect_signals` reports `gpui` for the root, `notes` carries one line
  that names `references/implementation-gpui.md` (`GPUI_SPEC` in
  `scripts/design_catalog.py`). When the root manifest does not declare `gpui`,
  `signals` checks the union of `[workspace] members` and 1-level child
  directories for `--root` hints.
- `tests/test_gpui_contract.py` checks reachability of
  `references/implementation-gpui.md` and `references/gpui-windows.md`
  (including `SKILL.md` -> `references/gpui-windows.md`), local links, section
  structures, external reference links and dated stamps, clean-room/anti-hallucination
  boundaries, the `signals` note path, the `slop_check.mjs` exit-2 contract on
  Rust-only directories, the 0.10.0 entrypoint/eval release contract
  (`DesignAtlasRelease0100ContractTests`, version `>= 0.10.0`), and the 0.11.0
  contract (`DesignAtlasRelease0110ContractTests`: anchored run claims, the
  original six runtime pitfalls kept unrun, the system-backdrop subsection,
  the R1 table, the two-weight rule, dual-track verification, evals 62–64, and
  a whole-directory scan for forbidden sources and local user paths). It does
  not check that a recipe renders.
- The skill ships no Rust mechanical gate. On Rust-only source `slop_check.mjs`
  exits 2 with empty stdout and `no scannable files` on stderr, and the report
  says the mechanical gates did not run. The GPUI reference asks the project
  for its own `cargo test` gates (`tests/style_guard.rs`, two-chain contrast
  tests, an idle frame budget); they do not turn exit 2 into a pass.

Choices the ticket did not confirm (inference):

- Both GPUI reference files are written in English like the other references:
  `references/implementation-gpui.md` keeps eleven numbered sections and
  `references/gpui-windows.md` uses five numbered sections; the contract tests
  lock their titles and order.
- `Last verified` lines link the source through reference-style links defined
  at the end of each file, and the tests require every label to be defined,
  used, and `https://`.
- The three status labels are **run**, **source**, and 「未验证」.
- An overlay without backdrop blur takes `sheet-solid` (for `style:airy-glass`)
  or an opaque raised surface token, following the entry's Responsive Behavior
  table, although the spike drew its overlay with the `overlay` token.
- The note is added whenever `gpui` is in `frameworks`, including when a CSS
  token layer is also present.
- The native review is a variant section in `references/review-prompt.md`
  that lists replacements for the web prompt, not a second full prompt.
- 0.11.0: the contract test assembles its clean-room blacklist from string
  fragments so the directory scan finds no literal hit; the original six
  runtime pitfalls are identified by table position (rows 1–6).

### Task-aware visual judgments (design-atlas 0.8.0)

- Pair a failing page with a working control for the same task. A lookup may
  work with zero primary buttons, and an aligned directory may need more than
  80 visible words. Judge the actual action, content and ownership on screen.
- For a visual comparison, reuse the same input, viewport and state. Record the
  settled scroll offset inside the affected pane. Count each distinct view once,
  listing whole record IDs and their operable actions. Exercise an action to
  check which record it changes.
- For read-only audits and conditional restyles, keep evidence outside the
  project and compare its file list and bytes. Link the actual response and
  rendered observation separately from scanner and schema results.

### Design Contract scaffolding, validation, and 1+5 modules (design-atlas 0.13.0)

Source: `design-atlas` 0.13.0 (`#127`–`#131`).

- **Code-span, fenced-block, and HTML-comment masking self-tests**: static
  Markdown validators (`design_doc.py`) must mask fenced code blocks, inline
  code spans, and HTML comments while preserving exact 1-based line numbers
  before scanning for `{group.token}` refs, `@<path>.md` mounts, `<placeholder>`
  tokens, or subjective adjectives. Always self-test masked examples so rule
  documentation and code snippets inside `DESIGN.md` never trigger false
  positives.
- **Strict `reproduce` and 3D scope firewall**: keep `reproduce` website or
  screenshot cloning routed to `image-to-ui-skill` (`init --mode reproduce`
  exits `2` with zero disk writes) and reject out-of-scope 3D/scene modules
  (`3d`, `scenes`, `shader`, `lighting`, `@scenes/*`, exit `2`). Companion
  modules stay strictly within the 1+5 whitelist (`routes`, `components`,
  `icons`, `motion`, `interaction` under `design/*.md`), while any 3D canvas on
  a page remains embedded content.
- **`theme:*` material invariance**: modular project contracts extend root
  `DESIGN.md` only and never rewrite or turn catalog `theme:*` entries into page
  outlines; catalog `theme:*` entries remain material definitions.
- **Version and eval backward-compatibility in release contract tests**: older
  release test classes (`test_gpui_contract.py`, `test_release_0120_contract.py`)
  must assert `skill_version >= (0, X, 0)` and `set(range(1, N)).issubset(by_id)`
  (with duplicate-ID checks) rather than exact equality, while only the latest
  release test (`test_release_0130_contract.py`) locks the exact current version
  `(0, 13, 0)` and full ID set `1..78` (preserving ID `37` verbatim).
- **Clean-room attribution**: conceptual inspirations (Google `design.md`,
  Vercel `design.md`, `@tanglele0318`) are credited in `README.md` and
  `references/design-modules.md` as methodology inspiration only, with zero
  copied external text or code and clean-room forbidden-token scans assembled
  from string fragments so test files never contain literal forbidden tokens.

### 4px Gestalt spacing, non-breaking validate rules, and DA9 parity (design-atlas 0.14.0)

Source: `design-atlas` 0.14.0 (`#135`–`#138`, ADR 0004).

- **Single-source spacing reference (`references/spacing-gestalt.md`)**: keep the
  4px Spacing Scale, 5 semantic spacing roles (`tight` / `related` / `inset` /
  `group` / `section`), Gestalt Spacing Hierarchy (`intra-group < sibling-group < section`
  and `inner-gap <= container-padding < outer-gap`), default 4px `--space-*`
  fallback table, and 4-step **Spacing-First Triage** in one on-demand file.
  Root `SKILL.md` and sibling references only carry lightweight pointers and
  never split spacing into a new Skill or add a new catalog `style:*` entry
  (preserving the 205-entry catalog count).
- **`theme:*` material invariance**: never edit files under
  `assets/catalog/themes/` to inject spacing scales. Projects implementing
  hallmark `theme:*` entries paste the default 4px `--space-*` fallback into
  their own `:root` token layer to resolve `Known Gaps`.
- **Non-breaking `validate` spacing rules**: `spacing-off-grid` and
  `spacing-hierarchy-inversion` emit `WARN` by default and escalate to `ERROR`
  only under `--strict`, exempting `0`, `1px`, `2px`, `sourceScale`, and
  upstream catalog brand scales so all 205 catalog entries stay at 0 `ERROR`.
- **`DA9` registration and `da-waiver` lock**: `DA9` (`Reflex`, `J`) is owned
  by `references/anti-slop.md` and registered in `slop_check.mjs` `TIERS` /
  `CLASSES` without adding mechanical CSS spacing detectors. Keep `DA4`
  (concentric radii / optical icon alignment) and Gates `3`, `4`, `9` unchanged,
  and lock manual Reflex waiver acceptance in `tests/fixtures/slop/da-waiver/`.
- **Backward-compatible release contract tests**: relax
  `test_release_0130_contract.py` to `skill_version >= (0, 13, 0)` and
  `set(range(1, 79)).issubset(by_id)` while locking exact `(0, 14, 0)` and full
  eval ID set `1..84` (ID `37` verbatim) in `test_release_0140_contract.py`.
- **Evidence boundary (`missing evidence`)**: deterministic package/CLI tests
  and `evals.json` schema validation verify structural and command contracts
  only; live model comparison runs and human blind aesthetic review remain
  `missing evidence` until executed and recorded.

### GPUI v0.3.0 & GPUI Kit v1.0.0 source baseline and ADR-0005 boundary (design-atlas 0.15.0)

Source: `design-atlas` 0.15.0 (`#139`–`#143`, ADR-0005).

- **Path A source-only baseline without laundering historical `**run**` anchors**:
  upgrade upstream `**source**` anchors to `zed-industries/gpui` `v0.3.0`
  (`531fd5df`, split crates `gpui_platform_windows` and `gpui_renderer_d3d11`)
  and `longbridge/gpui-kit` `v1.0.0` (`Last verified: 2026-12-16`). Keep both
  existing MIT run anchors (`devsweep#5` on `322cd509` debug and
  `stock gpui-pre 0.3.15` on `v0.12.0` release) explicitly scoped as historical
  baselines graded `未验证` on `gpui v0.3.0` / `gpui-kit v1.0.0` until a real
  target-host verification run reproduces them.
- **ADR-0005 DirectComposition `topmost = false` boundary**: record the
  upstream change in `gpui_renderer_d3d11/src/directx_renderer.rs:1085`
  (`CreateTargetForHwnd(hwnd, false)` replacing historical `322cd509`
  `CreateTargetForHwnd(hwnd, true)`), which conflicts with binding a second
  `topmost = false` external **HyperGlass** target on the same `HWND`
  (`DCOMPOSITION_ERROR_WINDOW_ALREADY_COMPOSED`). Preserve ADR-0002's
  **System Backdrop** default and no-fork GPUI red line; require probing the
  resolved `directx_renderer.rs` via `cargo metadata` and failing closed to
  `MicaBackdrop` or `Opaque` when no fork-free alternative is verified.
- **`gpui-kit v1.0.0` UI & verification boundaries**: document official
  `gpui = "=0.3.0"` default backend, async `open_window` (`Task` + `'static`),
  `Colorize::mix` (`Hsla::mix`) 4-channel `other` weight convention, `IconName`
  `#[non_exhaustive]` & `gpui-kit-assets` `bundled` feature, 13 built-in
  locales, `longbridge/gpui-kit#3598` `closed as not planned` (`2026-11-27`),
  and `gpui_kit::driver` (`--features driver` + `debug_assertions` +
  `GPUI_KIT_DRIVER`, offscreen screenshots on macOS Metal / Linux WGPU only so
  Windows retains Track A / Track B dual-track native verification).
- **Backward-compatible release contract tests**: relax
  `test_release_0140_contract.py` to `skill_version >= (0, 14, 0)` and
  `set(range(1, 85)).issubset(by_id)` while locking exact `(0, 15, 0)` and full
  eval ID set `1..88` (ID `37` verbatim) in `test_release_0150_contract.py`.
- **Evidence boundary (`missing evidence`)**: deterministic package/CLI tests
  and `evals.json` schema validation verify structural and command contracts
  only; live `gpui v0.3.0` / `gpui-kit v1.0.0` visual runs, model comparisons,
  and human blind review remain `未验证` / `missing evidence` until executed
  and recorded.

### Information hierarchy reference, judged DA10/DA11 parity, and ADR-0006 boundaries (design-atlas 0.16.0)

Source: `design-atlas` 0.16.0 (`#144`–`#147`, ADR-0006).

- **Single on-demand reference (`references/information-hierarchy.md`) & 205-entry invariance**:
  keep **Surface Tier** (`canvas` → `card` → `inset`, `2%–5%` OKLCH `L`, borderless/shadowless default, `inset` boundary vs. Gate `4`, spacing-first relationship to `DA9`), radius ladder (`frame > card > inset > control`, concentric ownership stays in `DA4`, no `validate` radius rule), **Focal Budget**, **Metric Context**, **Explanation Chain**, three row templates (`>= 4.5:1` per Gate `40`), reference-faint / current-solid charts (`scene:bi` byte-unchanged), page-type optional patterns, and **Never Copy** rules in one on-demand file, linked by 1–2 line pointers from 6 sibling references (`design-system-core.md`, `implementation.md`, `restyle.md`, `review-prompt.md`, `spacing-gestalt.md`, `craft-polish.md`). All 205 visible / 206 total catalog files, including `scene:bi`, stay byte-identical with zero new catalog entries.
- **`DA10` & `DA11` judged-only registration & `da10-da11-waiver` fixture**:
  register `DA10` (**Focal Budget**) and `DA11` (**Metric Context**) as `Reflex` / `J` in `references/anti-slop.md` (gate table and judged checklist) and in `scripts/slop_check.mjs` (`TIERS` / `CLASSES` only, zero mechanical detectors, keeping `IMPLEMENTED` at 33 mechanical gates and exit codes `0` / `1` / `2` unchanged). Link missing `DA11` baselines strictly to marked slots under unwaivable Floor gate `46a` (`anti-slop.md` section 7). Because `slop_check.mjs` emits a `> 3 waivers` house-style `NOTE`, keep `tests/fixtures/slop/da-waiver/` untouched and lock `DA10` / `DA11` manual Reflex waivers paired with Floor `46a` rejection in `tests/fixtures/slop/da10-da11-waiver/`.
- **Backward-compatible release contract tests**:
  relax `test_release_0150_contract.py` to `skill_version >= (0, 15, 0)` and `set(range(1, 89)).issubset(by_id)` while locking exact `(0, 16, 0)` and full eval ID set `1..96` (ID `37` verbatim) in `test_release_0160_contract.py`. Keep `README.md`'s 0.14.0 section retaining the historical `DA1`–`DA9` note while updating active sections to `DA1`–`DA11`.
- **Clean-room attribution & evidence boundary (`missing evidence`)**:
  record the 12 cross-industry B-end showcase mockups strictly as clean-room observation material (zero copied images/copy/code, showcase styling in `Never Copy`), record precedent dispositions (`rating evidence unavailable`; `pbakaus/impeccable@arrange` `missing evidence`), and keep real model comparisons and human blind aesthetic review explicitly labeled `missing evidence`.

### Workbench sidebar architecture, judged DA12 parity, and ADR-0008 boundaries (design-atlas 0.17.0)

Source: `design-atlas` 0.17.0 (`#154`–`#157`, ADR-0008).

- **Single on-demand reference (`references/sidebar-architecture.md`) & 205/206 catalog byte-invariance**:
  keep four-zone **Workbench Sidebar Anatomy** (`0` or `1` domain primary anchor distinct from active nav rows, `3–6` single-line primary nav items, independent Zone 3 scroll `overflow-y: auto; min-height: 0` with aligned icon/text rail, chevrons, and `1px` tree guides, pinned Zone 4 footer + `0` or `1` real **Ballast Widget**), sparse-sidebar elevation rules (`46a`), **Badge-Count Decoupling** with cross-region closure, three translucent sidebar regimes (native **System Backdrop** `style:native-glass` docked pane coexisting with `232px` / `<= 760px` two-pane Settings; floating-island geometry decoupled from macOS 26+ `NSGlassEffectView` vs. opt-in **HyperGlass**; Web **Synthesized Glass** `style:airy-glass` unblurred `.sheet` & general CSS `backdrop-filter` **Translucent Rail Wash**), five translucent failure fixes (native `3px` left accent pill layered with **Optical Lens**, `0.85–1.0` protective backing plates, unified degradation precedence aligned with `desktop-materials.md` and `ADR-0005`), domain-optional patterns, and Gate `64`/`67`-compliant **Never Copy** rules in one on-demand file, linked by 1–2 line pointers from 8 sibling references (`desktop-shell-settings.md`, `desktop-materials.md`, `information-hierarchy.md`, `spacing-gestalt.md`, `design-system-core.md`, `implementation.md`, `restyle.md`, `review-prompt.md`). All `205` visible / `206` total catalog files (including superseded `style:riso` and first-party overlays) stay byte-for-byte identical with zero new catalog entries.
- **`DA12` judged-only registration & `da12-waiver` fixture**:
  register `DA12` as `Reflex` / `J` in `references/anti-slop.md` (gate table and judged checklist) and in `scripts/slop_check.mjs` (`TIERS` / `CLASSES` only, zero mechanical detectors, keeping `IMPLEMENTED` at `33` mechanical gates and exit codes `0` / `1` / `2` unchanged). Lock `DA12` manual Reflex waiver acceptance paired with Floor `40` and `46a` rejection (`<= 3` total waivers, clean HTML page included) in `tests/fixtures/slop/da12-waiver/` and `tests/slop_check.test.mjs`, and update `references/review-prompt.md` question 9.
- **Backward-compatible release contract tests**:
  relax `test_release_0160_contract.py` to `skill_version >= (0, 16, 0)`, `set(range(1, 97)).issubset(by_id)`, and forward-compatible `DA1`–`DA>=11` lower-bound assertions across README full text and `## 限制` (preserving `DA10` and `DA11` semantic assertions), while locking exact `(0, 17, 0)`, `DA1`–`DA12`, and full eval ID set `1..104` (ID `37` verbatim) in `test_release_0170_contract.py`.
- **Clean-room attribution & evidence boundary (`missing evidence`)**:
  record `@LawrenceW_Zen` / `Selun` and `@dobroslav_dev` 10 vertical-tool concept mockups strictly as clean-room observation material with single-designer generalization downgrade, record `qiaomu-meta` precedent dispositions (`rating evidence unavailable`; `thedaviddias/ux-patterns-for-developers@sidebar` `NOASSERTION` rejected), and keep real model end-to-end comparisons and blind human aesthetic evaluations explicitly labeled `missing evidence`.

### Web motion library selection, GPUI motion source baseline, judged DA13 parity, and ADR-0010 boundaries (design-atlas 0.18.0)

Source: `design-atlas` 0.18.0 (`#166`–`#170`, ADR-0010).

- **Single on-demand reference (`references/motion-libraries.md`) & 205/206 catalog byte-invariance**:
  keep dual-track Web dependency policy (new React/Tailwind/shadcn Web builds and standalone new pages/routes on the Build path prefer curated open-source motion libraries; Restyle of existing pages keeps zero new dependencies by default—preferring CSS/`@starting-style`/WAAPI or reusing an already-installed matching motion stack, requiring explicit user approval before adding a new library; non-React stacks stay on native CSS/WAAPI or framework ecosystems), three-tier **Motion Library Tier** license matrix (Tier 1 pure MIT `Motion Primitives` / `Cult UI` free tier / `Libraries.dev` 9 UI packages; Tier 2 end-product-free non-pure-OSI `Animate UI` / `React Bits` / `Aceternity UI` free tier with no-competing-library redistribution boundary; Tier 3 hard exclusion of `Libraries.dev` non-commercial ML models `magnetic`/`voice-position`/`mood-recognition` & paid Pro/Studio blocks), four-tier **Motion Frequency Gate** (`100+/day` instantaneous `0ms`), pre-install overwrite guard, 6-step **Post-Install Token Sanitation** (non-interchangeable CSS/Tailwind Floor Gate `27` + JS root `<MotionConfig reducedMotion="user">` / `matchMedia` `DA13` with independent counter-examples; exact `2a`/`2b`/`10a`/`10b`/`11`/`12`/`15`/`27`/`29`/`33`/`48`/`74` ownership), **Cross-Stack Motion Translation** overview, and Never Copy rules in one on-demand file linked by lightweight pointers from 5 sibling Web references (including `restyle.md` §§5–6). All `205` visible / `206` total catalog files (including superseded `style:riso` and first-party overlays) stay byte-for-byte identical with zero vendored component code.
- **Read-only `signals` Web motion ecosystem detection (`notes`-only)**:
  detect `components.json` and `package.json` (`dependencies`/`devDependencies`) for `motion`, `framer-motion`, `gsap`, `@radix-ui/*`, `@base-ui/*`, and `@base-ui-components/*` solely to emit one read-only `notes` pointer to `references/motion-libraries.md` (`MOTION_LIBRARIES_SPEC`). Keep `collect_signals()` and no-`--prompt` CLI strictly at 9 top-level keys (preserving the 10th `prompt` key on non-empty `--prompt`), keep non-motion `notes` unchanged, and leave `DEP_HINTS`, `FRAMEWORKS`, and `route()` scoring untouched.
- **GPUI `v0.3.0` / `gpui-kit v1.0.0` source motion baseline & cross-stack translation**:
  preserve the 11-section layout, all reference-style links defined & used, and historical `2026-12-16` / `run` anchors in `references/implementation-gpui.md` while adding row-bound `2026-12-22` dated `source` probes for `zed-industries/gpui v0.3.0` (`spring.rs`, `SpringConfig`/`step_ramp`, `with_spring`, `with_animations`, `with_max_fps`, `canvas()`) and `longbridge/gpui-kit v1.0.0` (`gpui_base::motion`, auto OS `gpui_base::reduce_motion`, `MotionTokens`, `Shimmer`/`Skeleton`/`Spinner`), linked bidirectionally with `references/motion-libraries.md` with explicit non-portable red lines (WebGL, SVG `feColorMatrix` Gooey, element `backdrop-filter`, 3D CSS flips), Track B `<= 1` idle frame / `60s`, `ADR-0005` no-fork, and runtime status `未验证`.
- **`DA13` judged-only registration, hard-boundary isolation, stack-split review Q9, & `da13-waiver` fixture**:
  register `DA13` (`Reflex` / `J`) in `references/anti-slop.md` and `scripts/slop_check.mjs` (`TIERS` / `CLASSES` only, zero mechanical detectors, `IMPLEMENTED = 33`, exit codes `0`/`1`/`2` unchanged). Restrict manual `DA13` waivers strictly to discretionary motion choices—Tier 3 license red lines, `ADR-0005` no-fork, Track B idle-frame budgets, and Floor gates (`10a`/`15`/`27`/`33`/`48`) remain independently enforced and non-waivable. Keep `references/review-prompt.md` question numbering intact with stack-split Web vs. Native/GPUI checks in Q9 (marking missing root config/frequency/Track B evidence `unverified`), and lock `da13-waiver` (valid `DA13` + Floor `27`/`48` rejection) in `tests/fixtures/slop/da13-waiver/` and `tests/slop_check.test.mjs`.
- **Backward-compatible release contract tests & evidence boundary (`missing evidence`)**:
  smoothly relax `test_release_0170_contract.py` (`skill_version >= (0, 17, 0)`, evals `1..104` subset, and all three `DA1`–`DA12` range locks in README full text / `## Anti-AI-slop` / `## 限制`) while locking exact `(0, 18, 0)`, `description <= 1024` preserving all `0.12.0`–`0.17.0` + new bilingual motion triggers, `DA1`–`DA13` across both active README sections, canonical baseline `1..104` digest + ID `37` + new `105..112` in `test_release_0180_contract.py`.

### Air Bloom soft-mist gradient colourways & fourth dial engine (design-atlas 0.19.0)

Source: `design-atlas` 0.19.0 (`ADR-0011`).

- **First-party catalog expansion (`205 -> 206` visible / `206 -> 207` total)**:
  add first-party style entry `style:air-bloom` (`assets/catalog/first-party/air-bloom.md` byte-identical to `assets/catalog/styles/air-bloom.md`, UTF-8 LF, `category: style-tactile-depth`, `source: first-party`, `format: stitch`, colourway-neutral prose, 5 managed `palette:begin/end` blocks), updating `assets/catalog/first-party/manifest.json`, `assets/catalog/index.json` (in slug order immediately before `style:airy-glass`), and `assets/catalog/overlays/routing.json` (independent cluster `air-bloom`). Keep all prior `205` visible catalog entries byte-unchanged.
- **Fourth palette engine model `air-bloom` (curated-only, 10 dual-mode presets)**:
  extend `scripts/palette.py` and `assets/catalog/overlays/palettes.json` with `MODEL_AIR_BLOOM = "air-bloom"` carrying 15 canonical roles per mode (30 YAML frontmatter color keys rewritten strictly by `(mode, role)` key name) and 10 curated presets (`glacier-mist` default, `peach-cloud`, `sakura-silk`, `citrus-sun`, `wisteria-air`, `matcha-dew`, `coral-dawn`, `honey-champagne`, `lagoon-breeze`, `rose-quartz`) with non-overlapping representative hue anchors (minimum circular gap `15° > match_degrees 12°`). Reject `--palette hue:<0-359>` with exit `2`. Separate the **Atmospheric Bloom Layer** from the **Protective Sheet Floor** (`rgba(255,255,255,0.78)` light / `rgba(22,28,38,0.78)` dark upgrading to opaque `surface-solid` under reduced transparency or high contrast) and gate 17 unrounded WCAG 2.2 AA pairs per mode (34 total) over the worst composited sheet, opaque fallback, and accent wash, while reporting `ink-bloom-worst` and `border-subtle-surface`. Keep `palette --format css` fail-closed (empty stdout, stderr diagnostics, exit `1` on any gate failure) and emit `--bg-air-bloom` plus reduced-transparency fallbacks for cross-style Restyle adoption.
- **Zero modifications to `slop_check.mjs` & offline specimen parity**:
  keep `scripts/slop_check.mjs` untouched (`33` mechanical gates, `DA1`–`DA13`, exit codes `0` / `1` / `2`). Declaring `gradient` / `柔雾渐变` and all stop hexes in frontmatter `colors:` automatically activates `DECLARED['2a']` for pink-lilac presets (`wisteria-air`, `rose-quartz`) while undeclared purple-blue gradients still fail Gate `2a`. Ship zero-external-request `assets/reference/air-bloom/index.html` locking all `10 x 2 x 15 = 300` CSS tokens verbatim to `palettes.json` and passing `slop_check.mjs` with `0` findings.
- **Clean-room attribution, backward-compatible lock migration, & `missing evidence`**:
  adopt only non-copyrightable 3-stop light hexes (`adoption: color-stops-only`) inspired by `@guanmo_ai` post `2135919388473913687` with zero copied images, brand marks, or verbatim card captions; migrate legacy exact `205` / `70` and `0.17.0`–`0.18.0` exact-manifest locks to forward-compatible lower bounds while locking `(0, 19, 0)`, `206` visible / `207` total, and evals `1..112` canonical digest + `113..118` in `test_release_0190_contract.py`. Keep live LLM comparison, human blind aesthetic review, and non-Web native rendering explicitly marked `missing evidence` / `未验证`. Record `@jackluos3lpo` discovery leads and `qiaomu-meta` precedents (`rating evidence unavailable`; `NOASSERTION` rejected), keeping live LLM end-to-end rendering comparisons, human blind interaction reviews, and real-host GPUI `v0.3.0`/`v1.0.0` frame measurements explicitly labeled `missing evidence` / `未验证`.

### Modular typography system, CJK orphan-unit binding, non-blocking validate rules, and judged DA14 parity (design-atlas 0.20.0)

Source: `design-atlas` 0.20.0 (`#171`–`#175`, `ADR-0012`).

- **Single on-demand reference (`references/typography-system.md`), scope firewall, & `206`/`207` catalog byte-invariance**:
  consolidate density-calibrated **Modular Type Scale**, **Measured-vs-Preferred Typography** (Audit ≠ Redesign), **Fluid Convergence Guard** (top-level `rem`-anchored `clamp()` only), Measure × Leading × Size (`>= 1.4` for body & `>= 3`-line descriptions with WCAG 1.4.12 `1.5` headroom vs. `1.1–1.25` headings + `55a` `>= 1.0`), modern CSS hygiene, slot overflow three-step boundaries (deferring to core column-reduction & Keep list + `DA2` identifier/explanation isolation), CJK mixed-script **Orphan-Unit Binding** (`390px` → `320px`), `<= 200 KB` (`1 KB = 1024 B`) initial Web font budget & commercial licensing, cross-rule zero-conflict bridges (Gates `19`/`54`/`67` three independent triggers + `DECLARED['67']`, Windows GPUI DirectWrite `400`/`600` keeping `DA11` metrics at `NORMAL (400)`), signal-driven 10-dimension audit routing, and 4 anti-false-positive iron laws into `references/typography-system.md`, linked by 5 sibling Web references (setting Restyle order `spacing -> information-hierarchy -> sidebar -> typography -> craft-polish`) and 4 cross-stack desktop references. Keep `206` visible / `207` total offline catalog entries byte-identical to `0.19.0` and explicitly exclude `make-font` font-creation pipelines and `kinetic-typography` single-effect templates.
- **Isolated `signals` Web font probe, non-blocking `validate` rules, & `<bdi>` compatibility**:
  detect Web font/typography ecosystems strictly via isolated bounded read-only probes emitting through `signals` `notes` (`TYPOGRAPHY_SYSTEM_SPEC`) without touching `_walk_css`/`scan_css_tokens` budgets, 9/10 top-level keys, or `route()` scoring; add `typography-fixed-line-height`, `typography-scale-inversion`, and `typography-body-floor` (`WARN` default, `--strict` `ERROR`, Web `1rem = 16px`, safe skip on `clamp()`/`calc()`/`em`/`%`/`vw`, per-token baseline exemption keeping all `207` entries at `0 ERROR` and `0` new-rule `WARN`) plus `"bdi"` in `HTML_TAGS` inside `scripts/design_doc.py`.
- **`DA14` judged-only parity, narrowed `review-prompt.md`, & `da14-waiver`**:
  register `DA14` (`Reflex` / `J`) in `references/anti-slop.md` and `scripts/slop_check.mjs` (`TIERS`/`CLASSES` only, `IMPLEMENTED = 33`, exit codes `0`/`1`/`2` unchanged), lock `da14-waiver` (valid `DA14` + Floor `48`/`55a` rejection), and narrow `references/review-prompt.md`'s opening contract-declaration allowance rule while preserving exact `1..10` / `Add question 11:`, adding optional `320px`/mid-viewport/font-loading inputs and a dedicated optional `Unverified:` recording line, and syncing Native variant Q7/Q9.
- **Backward-compatible release contract tests & evidence boundary (`missing evidence`)**:
  smoothly relax `test_release_0180_contract.py` (all three `DA1`–`DA13` README locks) and `test_release_0190_contract.py` (version `>= (0, 19, 0)` and evals `1..118` subset), while locking exact `(0, 20, 0)`, `description <= 1024` preserving all `0.12.0`–`0.20.0` triggers, README `## 命令` `206`/`207` calibration + `DA1`–`DA14`, evals `1..118` canonical digest + `119..126`, `ADR-0012`, `qiaomu-meta` 6-precedent ledger (`rating evidence unavailable`), and `missing evidence` / `未验证` boundaries in `test_release_0200_contract.py`.

### NSH v0.11.0 adapter, translucent worst-alpha WCAG 2.1 validation, cross-engine governance, and judged DA15 parity (design-atlas 0.21.0)

Source: `design-atlas` 0.21.0 (`#176`–`#181`, `ADR-0013`).

- **Fourth native stack on-demand adapter (`references/implementation-nsh.md`), strict `signals` `nsh` detection, & `206`/`207` catalog byte-invariance**:
  keep all 22 existing reference paths intact and `206` visible / `207` total offline catalog entries byte-identical to `0.19.0`/`0.20.0`. Add `references/implementation-nsh.md` strictly on demand (`longbridge/nsh v0.11.0`, Apache-2.0 `source`, runtime `未验证`) isolating NSH one-time signal execution (never destructure TSX `props`, pass reactive Rust closures), explicit `<Text>` wrapping, `nsh/base` -> `src/ui/` **UI Layer Boundary**, `window.backdrop` / `glassEffect` 8-target rules & Android 13+ ~128-sample budget, `.style_when` `PointerEvents::None` pitfall, `nsh check/build/test/run`, headless `unverified`, and pure-native vs. Web-output `slop_check.mjs` split. In `scripts/design_catalog.py`, detect `"nsh"` strictly from valid JSON-object root `nsh.json` or exact 4-package whitelist `NSH_CARGO_PACKAGES` (explicit `package` field precedence, disjoint from `GPUI_PATCH_PACKAGES`) with zero perturbation to 9/10 top-level keys, shared CSS scanner, non-NSH `notes`, or `route()`.
- **Non-blocking translucent worst-alpha WCAG 2.1 (`0.01` safe-suffix) & `#RGBA`/`#RRGGBBAA` validation + lightweight root frontmatter**:
  in `scripts/design_doc.py`, replace `bg_alpha < 1.0` skip with `translucent-contrast-below-aa` (compositing over `#FFFFFF` and `#000000`, scanning the deterministic `0.01` grid backwards from `1.00` without binary search to emit safe suffix `a*` or `min_safe_alpha = null` + interior feasible bands on non-monotonic translucent foregrounds) and `ambiguous-hex-alpha`, both default `WARN` (`--strict` `ERROR`), with paired `(fg_value, bg_value)` baseline exemption across all `207` entries and rendered colourway presets (including all 10 `style:air-bloom` presets). Keep root `DESIGN.md` frontmatter lightweight and place `## UI Layer Boundary` in `@design/components.md` and `## Motion Inventory` in `@design/motion.md`.
- **Upstream `gpui-kit v1.1.0` & `window-vibrancy v0.9.0` refresh + universal Tauri `WKWebView` entry**:
  refresh GPUI references to `gpui-kit v1.1.0` (`gpui = "=0.3.0"`, `gpui-fast = "0.1.24"`, multi-selection, `TabBar` drag/bottom Dock, `accessibility_id`, 14 locales, IME blur commit; keeping `ADR-0005` and `gpui_kit::driver` non-Windows), refresh Tauri & `desktop-materials.md` to `window-vibrancy v0.9.0` (`LiquidGlassOptions`, `clipsToBounds`, macOS 27+ `.interactive(true)`, `DwmSetWindowAttribute` error propagation, Windows dark refresh, keeping Linux `Opaque` cross-stack baseline while noting Wayland `ext-background-effect-v1` strictly as an upstream Tauri host optional extension), and load `references/implementation-tauri.md` universal `WKWebView`/`WebView2` host pitfalls (MIT `joeseesun/qiaomu-macos-dev`) on **all** Tauri apps before implementation.
- **`DA15` judged-only parity, tightened checklist slicing, 4-stack review split, & full-deliverable `0.21.0` release locks**:
  register `DA15` (`Reflex` / `J`) strictly in `references/anti-slop.md` and `scripts/slop_check.mjs` `TIERS`/`CLASSES` (`IMPLEMENTED = 33`, exit codes `0`/`1`/`2` unchanged; `da15-waiver` fixture locking `DA15` + Floor `26a`/`40` rejection), split `references/review-prompt.md` Native Q7/Q9 across GPUI/Tauri/Swift/NSH, tighten `DA13`/`DA14`/`DA15` checklist slicing with negative deletion tests, smoothly relax `test_release_0150_contract.py` and `test_release_0200_contract.py`, and lock `(0, 21, 0)`, `description <= 1024`, `evals 1..126` digest + `127..136`, `qiaomu-meta` 6-precedent ledger, both in-skill and out-of-skill tracked-file hygiene, mechanical clean-room/anti-doxxing vs. source-review zero-copy boundaries, and `missing evidence` / `未验证` limits in `test_release_0210_contract.py`.

### Standalone brand palettes and read-only colour audits (design-atlas 0.22.0)

- #183–#189: classify the action before auto-pick. Generate from an explicit
  seed or load the JSON into `assets/palette-preview.html` without changing
  the project. A named Colourway Dial stays on its existing path. See the
  [CLI contract](../backend/skill-helper-command-contracts.md) for role checks.
- Page audit follows `references/color-audit.md` with or without a contract.
  Compare the entire file tree and bytes, keep evidence outside the project,
  and distinguish measured pairs from DA10/DA15 judgement and unobserved states.
  A contract-only request stops at static evidence.
- Only explicit approval to apply a seed allows project writes. Follow
  `references/implementation.md`: verify the complete export first, update
  the contract before the existing token layer and test system and manual
  overrides in the running app. Keep layout, stack, switcher and unrelated
  same-value roles intact. No new catalog entry or mechanical Web gate.
- Preserve evals 1–136. Separate bilingual route trials (137–160) and
  output probes (161–166) from schema checks, browser evidence and human
  judgement. Mark unrun models, blind reviews and devices `missing evidence`.

### Problem-led entry, desktop glass and upstream checks (design-atlas 1.0.0)

The 1.0.0 acceptance record is in `reports/205.md`. Separate browser
results, source checks and foreground GPUI measurements.

- Use one discoverable `design-atlas`. Route through
  `references/problem-index.md` to the smallest relevant section. Keep
  examples out of the design catalog. The current entry test owns the
  version and interface assertions. Earlier release suites cover their
  historical behaviors and digests. For #218 preserve cases 1–202, including the earlier
  digests. Append continuous numeric IDs, unique by ticket and scenario,
  after that frozen prefix. The protected anti-slop research describes the
  planning baseline. The guides and replays for #219–#226 are implemented.
  Use [#227](../../../skills/development-workflows/design-atlas/reports/227.md)
  for the current acceptance status, isolated inputs and observed results.
- Check existing Design Contract and user choice first. An ordinary desktop
  glass request prefers a supported system backdrop. Explicit or contracted
  airy glass retains the synthesized route. HyperGlass needs affirmative
  choice and compatible host, permission and capture state. Apply the same
  `tests/fixtures/material-decisions.json` rows to the resolver and offline
  preview. High contrast and reduced transparency override transmission.
  Preserve OLED black where compatible. Reduced motion alone is independent.
- ADR-0005 retains the same-window composition restriction. For Windows
  follow both tracks in `references/gpui-windows.md`. Hidden event replay
  can demonstrate geometry and state. Visible pixels and actual fallback
  require an unobstructed foreground window. Use an isolated desktop by
  default. Using the current desktop requires explicit authorization for that run.
  Preserve the idle budget when native motion applies. ADR-0008, 0010 and
  0013 retain the sidebar, motion, adapter and contrast owners. The 33
  mechanical checks and DA1–DA15 keep separate evidence.
- `assets/upstream-versions.json` identifies packages, releases, source
  revisions and documents. Check stable compatibility and license before
  recommending a change. Only explicit `scripts/check_upstreams.py --live`
  and the separate maintenance workflow use live upstream queries. A
  partial report keeps trusted values and returns 1. Invalid arguments or
  manifest return 2. Ordinary Atlas use and CI remain offline.
- Keep raw screenshots and session logs outside the package. Record
  independent reproductions, the two combined tasks, paired natural
  sessions and platform gaps separately in `reports/`. Verify the exported
  IR against installed resources and the trigger samples. Retain the raw
  exporter defaults where a package manifest is absent. Verify release
  metadata and ownership against their repository sources.

### 6. Tests Required

- Parse every bundled `.ps1` file with the PowerShell AST parser.
- Load pure functions without running top-level code and test file-backed
  fixtures through injected command/process shims.
- Prove destructive branches make zero real side-effect calls in CI.
- Run only audit and `-WhatIf` smoke commands against the live host.

### 7. Wrong vs Correct

Wrong: "The trust report found zero scripts, so the package passed script
review."

Correct: "The generated report found zero supported scripts; PowerShell
automated trust coverage is `missing evidence`, supplemented by the named
manual inventory and deterministic safety tests."

## Script output files: pin encoding and newline

- A bundled script whose output feeds another tool (`git commit -F`, a JSON
  parser) must write the file itself with `encoding="utf-8", newline="\n"`
  (Python `write_text`) — never rely on the caller capturing stdout with `>`:
  - Windows PowerShell 5.1 `>` writes UTF-16LE, so `git commit -F` reads a
    Chinese/emoji message as mojibake.
  - Python `write_text(...)` without `newline=` rewrites `\n` as CRLF on
    Windows, so file bytes diverge from the stdout path and break byte-level
    test assertions (bit git-commit 2026-07-13: design said "no script change
    needed for --output", but the CRLF rewrite failed the single-`\n` test).
- The SKILL.md must direct the agent to the script's own file-writing flag and
  explicitly forbid PowerShell `>` capture (pattern: git-commit SKILL.md §5.3).

## Adaptive docs need overridable validators

- Contradiction class (bit git-commit v1.10.0, fixed in 1.11.0): SKILL.md
  declared repo config authoritative (commitlint length rules / type-enum),
  but the bundled composer hard-coded 72 columns and a type whitelist with no
  override flag — while SKILL.md also banned hand-rolling the message. Agent
  deadlock on any repo allowing 100-char headers (the
  `@commitlint/config-conventional` default) or custom types like `hotfix`.
- Rule: every limit a bundled script enforces (length, enum, format) that the
  SKILL.md says repo/user config may override MUST have a corresponding script
  flag (e.g. `--max-header-width`, free-form `--type` guarded by a syntax
  regex). When adding an "X is authoritative" sentence to a SKILL.md, grep the
  bundled scripts for hard-coded enforcement of X in the same change.

## Adding a new skill category

- Creating `skills/<new-category>/` alone is NOT enough; four places must move
  together (discovered 2026-07-09 adding `academic-research-tools`):
  1. `scripts/check.py` — add the slug to `CANONICAL_CATEGORY_SLUGS`;
     `just skills-check` hard-fails otherwise ("category must be one of: ...").
  2. `docs/scripts/sync_docs_catalog.py` — add the slug to both
     `CATEGORY_LABELS_ZH` and `CATEGORY_LABELS_EN`. A Title-Case fallback keeps
     `docs-sync` from crashing, but the ZH catalog silently shows an English
     fallback title until the label is added.
  3. `skills/code_map.md` — insert the category line in Internal Routing
     (alphabetical order).
  4. `skills/<new-category>/AGENTS.md` — category house rules; pattern on
     `skills/research-learning-knowledge/AGENTS.md` (`<skill-dir>` rule,
     frontmatter contract, evals schema, docs-sync reminder).

## allowed-tools reachability

- `allowed-tools: Bash(<cmd> *)` entries must be executable in Git Bash (POSIX)
  — Claude Code's Bash tool is never PowerShell. `Bash(Get-ChildItem *)` style
  entries are dead: the command fails in bash, and `powershell -Command ...`
  is not covered by them. Either keep POSIX-only commands or explicitly allow
  `Bash(powershell *)` and show `powershell -Command "..."` examples.
- Discovery/example commands in the SKILL.md body must stay within what
  `allowed-tools` grants.

## Read-only CLI grants must whitelist subcommands

- A read-only skill must not grant a whole CLI family when that family also
  contains mutating commands. Allow only the read-only command shapes the
  workflow actually uses, such as `codex mcp list *`, `codex plugin list *`,
  `codex doctor *`, `codex features list *`, and read-only `git` inspection.
- Add a contract test that rejects broad grants such as `Bash(codex *)` and
  `Bash(git *)`, plus any explicitly mutating subcommand used by that CLI.
  Reachability is necessary but does not prove that a permission remains
  read-only.

## Recorded output fixtures prove deterministic contracts only

- Label replayed output as deterministic `recorded_fixture` evidence. It does
  not prove provider/model execution, human blind-review agreement, or live
  telemetry; unavailable evidence stays `missing evidence`.
- Each output assertion should combine multiple short semantic anchors with a
  forbidden material behavior, such as requiring evidence and rollback terms
  while rejecting an unauthorized write. Do not require reproduction of a
  long sentence, and do not let one keyword prove the whole behavior.

## Path links are not host discovery

- A path in `SKILL.md`, `AGENTS.md`, an installer dest map, or `hooks.json` is
  a repo contract. Path links are not host discovery. A live Claude Code,
  Codex, Grok Build, Kimi Code CLI, or OMP session must still prove load.
- Fixtures are not provider behavior. Local unittest and recorded fixtures
  prove a deterministic package contract. Client registration, new-session
  skill discovery, and hosted matrices stay `UNVERIFIED` until a named run
  records them. Five-host load facts live in
  [`docs/harnesses.md`](../../../docs/harnesses.md); do not copy that matrix
  into a skill.

## Prompt compilers need a review-before-activation boundary

- Apply when a skill generates a command, Goal, prompt, runbook, or other text
  that the current host could also execute through a native tool or slash
  command. Imperatives inside the requested artifact are **payload**, not
  authority to execute that artifact.
- Keep the state machine explicit: compile → validate → present → stop. A later
  approval may mark the text approved, but activation remains a separate user
  action outside the compiler skill unless another reviewed contract owns it.
  File-persistence authority is not execution authority.
- Put the invariant in the root `SKILL.md` and the host-facing
  `agents/interface.yaml`; keep detailed output shapes in one reference. A
  fenced command is inert delivery text, not a command for the current turn.
- When a generated prompt has an execution-strategy switch (for example,
  subagents preferred by default), put the state in the first **semantic
  sentence**. Missing or ambiguous user input keeps the documented default;
  only an explicit opt-out changes the preference. A platform/workflow
  limitation is a separately labelled technical fallback with its evidence,
  not a fabricated user opt-out.
- A linter for one-line prompts must split semantic sentence boundaries before
  checking the first-sentence contract. Returning the whole physical `/goal`
  line lets a required switch buried in a later sentence pass. Test both
  inline `/goal` text and persisted-contract Objective text with a deliberately
  buried second-sentence marker.
- For generated Trellis implementation prompts, make pre-archive ownership
  explicit: current-task product changes and current-task planning artifacts
  enter version history first; unrelated task directories and out-of-scope
  dirt remain excluded; then a concrete `task.py archive
  .trellis/tasks/<task>` command owns a separate archive commit.
- Cover both sides: a behavior fixture where the payload says “implement until
  complete” must still stop at review, and a deterministic package test must
  fail if the root/interface boundary or forbidden execution capability is
  removed. Existing management-command fixtures must also be display-only.
- Local fixtures and static tests prove the package contract only. Post-change
  provider compliance, human review, and telemetry remain `missing evidence`
  until run and recorded.

Good: the skill labels draft/approved text, displays the fenced artifact, and
stops. Base: ordinary non-executable prose needs no activation state machine.
Bad: the skill generates a command and immediately submits it because the
payload itself said “execute”.

## Trigger/boundary changes: two eval systems, not one

> Distilled from the code-auditor project-audit upgrade (2026-07-17).

- The repo's own `skills/<skill>/evals/evals.json` (schema: `id` / `prompt` /
  `expected_output` / `assertions`) is a **behavior/output regression fixture,
  reviewed by hand — `just ci` does NOT execute it.** Do not expect CI to catch
  routing regressions.
- yao-meta's `trigger_eval.py` is a **separate, incompatible** gate. It needs
  `should_trigger` / `should_not_trigger` / `near_neighbor` cases plus a
  domain-specific `semantic_config.json`. The yao-meta default
  `evals/semantic_config.json` targets skill-*creation* routing and scores every
  code-audit prompt wrong — author a skill-specific config or all recall is 0.
- Keep both: extend `evals.json` for the behavior contract, and store the
  trigger cases + semantic config under the task dir (`research/`) so the route
  gate is reproducible. Run it as
  `python "$USERPROFILE/.claude/skills/yao-meta/scripts/trigger_eval.py"
  --cases … --semantic-config … --description-file <SKILL.md>`.
- When redefining a boundary, enumerate ALL near neighbors, not just one. This
  repo had two (`code-quality-review` for maintainability-only, plus the
  user-global `fuck-my-shit-mountain` for non-code health reports); the positive
  wording must dodge both — "全维度/full-spectrum audit", never "架构和质量"
  which collides with `code-quality-review`'s own description.
- qiaomu-meta's `trigger_eval.py` needs no separate `semantic_config.json`: the
  cases JSON itself may embed `positive_concepts`, `negative_patterns`,
  `recommended_threshold`, and `description_required_concepts`. Score model:
  `|prompt-hits ∩ description-hits| / max(3, min(5, |description-hits|))` ≥
  threshold (default 0.34) with a negative-pattern veto — so with 5+ description
  concepts, a prompt needs ≥2 concept-family hits to trigger. Author the domain
  concept table in the cases file (pattern: academic-figure task
  `research/trigger-cases.json`, 2026-08-16, 24/24).
- Pass both `--cases` and `--output` as **absolute** paths when they live
  outside the skill directory. `trigger_eval.py` resolves relative `--cases` and
  `--output` paths from the skill dir, not the repo root (a relative `--output`
  writes the report inside the skill package; independent-diff-review-boundary,
  2026-08-21).
- Chinese trigger phrases are literal substrings. `全维度代码审计` does not
  match `全维度的代码审计`. If evals or users insert 的, put both forms in the
  description and in the concept table.
- qiaomu-meta's `validate_skill.py` hard-fails on missing per-skill `README.md`
  and `manifest.json`. Those are qiaomu-package conventions, not this repo's
  (authoritative gates: `scripts/check.py` + docs-sync catalog pages). Record
  the two failures as an intentional schema deviation; do not add the files.
- The current qiaomu `export_skill_ir.py` reads `package.version`, ownership,
  and maturity from `manifest.json` only. Without that file, preserve the raw
  null/empty fields and explain the exporter limitation in the handoff; the
  package version remains the `SKILL.md` frontmatter value. Do not hand-edit
  generated IR or add a manifest to manufacture complete metadata.

## resource_boundary_check default budget vs reality

- yao-meta `resource_boundary_check.py` defaults to a 1000-token initial-load
  budget. Many existing catalog SKILL.md bodies already exceed it (code-auditor
  0.2.0 was ~1533). A route/section addition will fail the default gate without
  the failure being your regression.
- Correct handling (do NOT fake a pass): record the default failure as
  `missing evidence`, then rerun with `--max-initial-tokens <ceiling>` to prove
  every resource dir is still reachable/connected under an explicit compatibility
  ceiling. Bringing the body under 1000 is a separate entrypoint-refactor task.
- A non-empty optional directory reported as unreferenced is a connectivity
  failure even when the explicit ceiling exits successfully. Reference it from
  the SKILL.md resource map or declare it in manifest factory components, then
  rerun until the ceiling result has zero unused-resource warnings.


- When two skills maintain the same output file (e.g. `codex-context-improver` and
  `claude-context-improver` both own `code_map.md` templates), the shared template
  wording must be byte-identical in both skills, each templates file must carry
  a symmetric "shared with <sibling>; edit both together" note, and each
  SKILL.md needs a coexistence rule (never remove the other tool's mention).
- External-behavior claims (other tools' loading rules, limits, version-gated
  features) go in a reference file with a `Last verified: <date> against <url>`
  line; verify against official docs before repeating a number (the `@import`
  depth was 4, not the 5 both files claimed).

## Marker scanners must exclude their own documentation

> Distilled from the trellis-plan-review precheck script (2026-08-20).

- A bundled script that scans documents for template markers (`TBD`,
  `_example`, `[PLACEHOLDER]`, `TODO`, `待补`) will flag the very docs that
  document the marker list. The skill's own `design.md` listed its blocking set
  and self-reported 10 blocking items on the first self-test.
- Rules for any marker/placeholder scanner:
  1. In Markdown, strip inline code spans (`` `[^`]*` ``) before matching. An
     occurrence inside backticks is a discussion of the marker, not a surviving
     marker.
  2. Detect structured markers structurally, not by substring. A `.jsonl`
     template line is `json.loads(line)` plus an `_example` key test, never
     `"_example" in line`.
  3. Whitelist the files to scan (the contract artifacts). Do not `rglob` the
     whole directory: note/research subtrees are not templates and produce
     false positives.
  4. Split the marker set into blocking and note tiers. `TBD` / `_example` are
     unreplaced template text; a bare `TODO` can legitimately appear in prose
     that discusses an existing code comment.
- Always self-test a scanner against the skill's own artifacts before shipping.
  The self-test is the cheapest case where the scanner's input contains its own
  rule text.

## Walking up to `.trellis` is not enough

> Distilled from the trellis-plan-review report writer (2026-08-25).

- `Path.parents` can reach a `.trellis` directory in the user home, so a helper
  that only calls "nearest ancestor with `.trellis/`" will treat a temp folder
  as a project and write into `~\.trellis\`.
- If the write target belongs to a Trellis task, also require the task path to
  sit under that repo's `.trellis/tasks/` (including `archive/`) before creating
  any sibling such as `.trellis/reviews/`.
- Cover this with a test that passes `--repo-root` for one repo and a task
  directory outside it; the helper must refuse and leave the destination absent.

## Repo-wide filename search needs a worktree exclusion

- `rglob` over the repository root reaches `.claude/worktrees/<name>/...`, so a
  filename search returns each hit twice (once real, once inside a worktree
  copy) and an "ambiguous match" heuristic misfires. Add `worktrees` to the
  skip-directory set alongside `node_modules`, `target`, `dist`, and
  `__pycache__`.

## qiaomu-meta prior-art runner on Windows

> Distilled from the job-application-kit task (2026-08-26).

- `research_prior_art.py` fails on Windows: `subprocess.run(["npx", ...])`
  cannot resolve `npx.cmd` (`FileNotFoundError [WinError 2]`). Do not patch the
  user-global skill; run the underlying catalog calls directly in bash:
  `npx --yes skills find "<query>"` works from Git Bash.
- The SkillsMP helper (`search_skillsmp.py`) timed out after ~60s in the same
  session. Record the catalog as `missing evidence`, keep skills.sh results,
  and lower the affected claims — per qiaomu rules, do not retry past a
  provider outage inside one task.


## Vendored catalogs inside a skill

> Distilled from design-md 0.1.0 (2026-10-14).

- No file under a skill may be named `SKILL.md` except the skill root entrypoint.
  `docs/scripts/sync_docs_catalog.py` (`discover_skills()`) and `scripts/check.py`
  collect every `SKILL.md` under `skills/` recursively. Store vendored entries as
  `<slug>.md`, and generate upstream-shaped test fixtures in a temp directory
  instead of committing them.
- Normalize vendored text at build time: CRLF to LF, strip trailing whitespace,
  end with one `\n`. Upstream Markdown often carries trailing spaces, and
  `git diff --check` in `just ci` rejects them.
- Keep the build step in a maintainer script that reads the upstream checkout
  (for example under the ignored `ref/`), records the upstream commit, and fails
  without writing when an entry has no category. The skill runtime reads only the
  committed catalog.

## Partition-scoped prompt linters & two-axis capability probing (academic-diagram-prompt 1.0.0)

- When a prompt compiler enforces **Positive-Negative Isolation**, emit explicit
  machine-parseable partition markers (`[POSITIVE_PROMPT_START]`..`[POSITIVE_PROMPT_END]`
  and `[NEGATIVE_CONSTRAINTS_START]`..`[NEGATIVE_CONSTRAINTS_END]`) so `lint`
  scans forbidden style tokens only inside the positive block (treating unmarked
  plain-text input as positive by default) and allows full compiled packages to
  round-trip cleanly without false-flagging legal negative exclusions.
- Probe Python CLI execution (`no_python_exec`) and native image generation
  (`no_native_image_gen`) independently, strictly **after** mode selection so a
  read-only `diagnose` mode never triggers file writes or image generation.
- Never conflate single-prompt lexical `lint` with semantic topology preservation
  or live host side-effect audits: compare locked blueprint nodes/edges via
  `check-delta` for `revise`, test CLI zero-write snapshots separately, and keep
  unexecuted live image/model/host-trace claims labelled `missing evidence`.
- In `academic-research-tools`, run Figure Intent Pre-Routing (data charts →
  `academic-figure` vs conceptual/architecture diagrams & graphical abstracts →
  `academic-diagram-prompt`) **before** `academic-figure`'s journal/reference-image
  conflict rules.
