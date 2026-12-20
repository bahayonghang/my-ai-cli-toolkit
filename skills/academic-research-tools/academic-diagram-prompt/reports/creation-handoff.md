# Creation Handoff

## Result

- **Skill**: `academic-diagram-prompt` `1.0.0` (`category: academic-research-tools`)
- **Location**: `skills/academic-research-tools/academic-diagram-prompt`
- **Job**: Compile structured **Diagram Blueprints** into compact, top-venue English rendering prompts (with wide double-column aspect-ratio defaults and isolated negative constraints), paired with capability-aware native AI draft generation + bounded **Four-Axis Veto Audit** or transparent web-copy / no-Python degradation.
- **Publication scope**: Local repository implementation on `feat/academic-diagram-prompt` for merge into local `dev`; no `git push`, GitHub Release, or remote clean install was performed.
- **Review cadence**: Re-audit whenever presets, archetypes, CLI partition rules, or `academic-figure` routing boundaries change, and at least quarterly while actively shared.

## Reference Skills Studied

1. `Azhi-ss/academic-figure-skills@fig-draw` (MIT; 256 stars, 138 skills.sh installs as of 2026-12-19; `rating evidence unavailable`): informed structured intermediate blueprint compilation, Printable Glyph Form, Positive-Negative Isolation, engineering scaffolding filtering, and multi-mode entry. Rejected multi-skill fragmentation and hidden prompts.
2. `LigphiDonk/academic-figure-generator@academic-figure-prompt` (MIT; 3,215 stars, 645 skills.sh installs as of 2026-12-19; `rating evidence unavailable`): informed Okabe-Ito palettes, micro-visual vocabulary, and web-ready copy formatting. Rejected verbose prompt bloat, `=== SECTION ===` positive headings, and single-style white-only dogma.
3. `dwzhu-pku/PaperBanana` (Apache-2.0; 8,095 stars, 28 skills.sh installs as of 2026-12-19; `rating evidence unavailable`): informed Four-Axis Veto Audit hard red lines and compact rectangular LaTeX figure framing. Rejected mandatory API keys and heavy `uv` pipelines.
4. `wanshuiyin/Auto-claude-code-research-in-sleep@paper-illustration` (MIT; 21,074 stars, 692 skills.sh installs as of 2026-12-19; `rating evidence unavailable`): informed bounded 2-round visual repair and reference-style transfer. Rejected vendor-locked orchestration.

Full candidate table, metric semantics, and public URLs live in [prior-art-research.md](prior-art-research.md).

## Absorbed, Rejected & Original Contributions

- **Keep**: structured blueprint specification, Printable Glyph Form, Positive-Negative Isolation, Okabe-Ito colorblind-safe default, scaffolding stripping, Four-Axis Veto Audit, and 2-round repair budget.
- **Adapt**: compact 6-part natural-language English rendering prompt with machine-parseable positive/negative partitions; structured 6-field `reference-led` grammar extraction isolating source labels/data/topology; bidirectional Figure Intent Pre-Routing with sibling `academic-figure`.
- **Reject**: external API keys, third-party Python/Node dependencies, built-in `.drawio`/TikZ/SVG code generators, `=== SECTION ===` positive headers, hidden prompts, and unjustified `1:1` defaults.
- **Original contributions**:
  - Clean-room empirical 4+1 **Visual Grammar Presets** (`telescoping-blueprint`, `soft-zone-pastel`, `token-flow`, `closed-loop-grid`, `reference-led`) and wide double-column aspect-ratio defaults (`80.5% >= 1.5:1`) with smart auto-selection and one-turn switching.
  - Mode-first routing + independent two-axis capability probing (`no_python_exec` explicit `manual checklist only` degradation + `no_native_image_gen` web copy degradation).
  - Zero-API stdlib Python CLI covering `validate`, `compile`, partition-scoped `lint`, and before/after locked-invariant `check-delta`.

## Advantages & Evidence Labels

- **Design advantage**: Mode selection precedes independent two-axis capability probing (`no_python_exec` and `no_native_image_gen`), guaranteeing `diagnose` never generates images or writes files while pure-text hosts degrade cleanly without silent faking.
- **Design advantage**: Figure Intent Pre-Routing in `academic-figure` prevents architecture/method framework requests with a journal target and reference image from being captured by numeric-chart `journal-spec` or `from-image` modes, while preserving numeric-chart conflict precedence zero-regression.
- **Validated advantage**: Deterministic Python stdlib CLI (`scripts/diagram_prompt_cli.py`) passes all unit and contract tests across all 35 preset × archetype combinations, all 5 palettes, positive/negative partition scoping (same forbidden token rejected in positive block, allowed in negative block, full compiled output round-trips `lint` exit `0`), UTF-8 LF `--output`, BOM `-` stdin zero-temp-file behavior, `check-delta` locked node/directed edge preservation, CLI `diagnose` zero-write workspace snapshot, and 3-layer clean-room/privacy scans.
- **Validated advantage**: Qiaomu lexical trigger smoke evaluation (`reports/trigger-eval.json`) passes 24/24 positive, negative, and near-neighbor cases with zero false positives and zero false negatives. This is lexical smoke evidence only, not live model routing accuracy.
- **Hypothesis**: Grounding prompts in empirical top-venue Visual Grammar Presets, Printable Glyph Form, Positive-Negative Isolation, and a bounded Four-Axis Veto Audit should reduce garbled formulas, AI-infographic clutter, and hallucinated modules across Gemini / Nano Banana and GPT-image generators. Actual multi-model image comparison and blinded human aesthetic preference remain `missing evidence`.

## Verification, Exporter Limitations & `missing evidence`

- **Repository gates**: `just ci` (all 8 stages: `docs-check` + VitePress build, `skills-check`, `python-check`, `python-test`, `install-projects-test`, `node-test`, `evals-check`, `git diff --check`) — pass.
- **Skill IR exporter limitation**: `reports/skill-ir.json` was generated directly via `qiaomu-meta`'s `export_skill_ir.py` without hand-editing. Its `package.version`, `owner`, `maturity_tier`, and `lifecycle_stage` fields remain `null` because `export_skill_ir.py` reads those fields exclusively from a Qiaomu `manifest.json`, and its relative `resources.*` entries retain host OS path separators produced by the exporter. Per `skills/academic-research-tools/AGENTS.md` and ADR-0007, this repository keeps `SKILL.md` frontmatter (`version: 1.0.0`) as the single version source of truth and intentionally omits `manifest.json` / `package.json`.
- **Explicit `missing evidence` items**:
  1. Live image-generation model comparison (Gemini / Nano Banana, GPT-image, etc.): `missing evidence`.
  2. Human blind aesthetic evaluation: `missing evidence`.
  3. Live LLM routing accuracy across hosts (beyond lexical `trigger_eval.py` smoke tests and static bidirectional contract checks): `missing evidence`.
  4. Live host-Agent zero-write tool-call trace in `diagnose` mode (beyond deterministic CLI workspace snapshot assertions): `missing evidence`.
  5. Line-by-line textual diff against private external literature notes (clean-room policy forbids importing private source text): `missing evidence`.
  6. Remote publication, GitHub Release, and clean remote `npx skills add` install proof: `missing evidence`.

## Trust, Permissions & Rollback

- **Trust & permissions**: Local-only stdlib Python execution, zero network calls, zero credentials/API keys, read-only `diagnose` mode, and explicit `--output` file writes only when requested.
- **Rollback**: Remove `skills/academic-research-tools/academic-diagram-prompt/`, revert the bidirectional routing additions in `academic-figure` and `skills/academic-research-tools/AGENTS.md`, and rerun `just docs-sync` to restore the prior catalog state cleanly.
