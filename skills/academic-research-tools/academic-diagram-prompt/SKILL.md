---
name: academic-diagram-prompt
description: >
  Compile top-venue academic architecture, method framework, mechanism, comparison,
  closed-loop system, token-flow, survey taxonomy, and graphical abstract prompts
  from structured Diagram Blueprints, with capability-aware native AI draft
  generation or web-ready copy delivery (Gemini / Nano Banana, GPT-image) in four
  modes: construct, diagnose, revise, and from-reference. Use for 学术架构图,
  方法框架图, 模型架构图, 系统框架图, 概念图, 图形摘要, 综述分类图, 架构图提示词,
  生图提示词, 参考图风格提取, 诊断提示词, 修改架构图, or 只写 prompt. Auto-selects
  empirical Visual Grammar Presets, runs zero-API deterministic lint (or manual
  checklist fallback), and applies bounded Four-Axis Veto Audit. Numeric data
  charts route to academic-figure; single-paper reading routes to
  literature-mentor; literature review with argument and BibTeX routes to
  idea-bib-review; editable .drawio/SVG/TikZ stays with downstream vector tools.
category: academic-research-tools
tags:
  - academic-diagrams
  - prompt-compiler
  - architecture-diagram
  - graphical-abstract
  - visual-grammar
  - image-generation
  - top-venue
  - dual-mode
  - veto-audit
version: 1.0.0
---

# Academic Diagram Prompt

Compile publication-grade conceptual and architecture diagram prompts grounded in empirical top-venue visual grammars, and optionally produce an audited AI draft when the host supports native image generation.

> Replace `<skill-dir>` with the loaded skill directory. Never use an unexpanded environment variable or bare relative `scripts/...` paths. In Windows PowerShell, set `$env:PYTHONUTF8 = '1'` before running Python commands, and always use `--output <path>` instead of PowerShell `>` redirection.

## 1. Mode Selection (Precedes Capability Probing)

Select one entry mode **before** probing runtime capabilities or generating any draft:

| User intent | Mode | Playbook | Side-effect boundary |
| --- | --- | --- | --- |
| Build a new diagram prompt (and optional AI draft) from paper text, method notes, or outline | **construct** | `references/modes/construct.md` | Compiles prompt; generates AI draft only when native image generation is available and user did not ask for prompt-only |
| Audit an existing diagram prompt for LaTeX leaks, negation pollution, scaffolding, or AI-slop failures | **diagnose** | `references/modes/diagnose.md` | **Strictly read-only**: zero file writes, zero image generation, stop immediately after reporting findings |
| Apply incremental edits to an existing prompt or draft while locking core nodes, edges, and layout invariants | **revise** | `references/modes/revise.md` | Verifies locked invariants via `check-delta`, emits delta summary and updated prompt; follows dual-mode image rule |
| Transfer layout, container, color, and line grammar from a user-supplied reference image without copying labels, data, or topology | **from-reference** | `references/modes/from-reference.md` | Extracts `reference-led` style grammar first, then hands off to `construct` dual-mode delivery |

**Precedence rule**: Mode selection always runs before capability probing. If the selected mode is `diagnose`, stop after read-only audit even on hosts with native image generation.

## 2. Independent Two-Axis Capability Probing

For `construct`, `revise`, and post-extraction `from-reference`, probe two axes independently:

1. **Python CLI execution axis**:
   - **Python available**: validate the Diagram Blueprint, compile the compact six-part English prompt, and lint the full output via `<skill-dir>/scripts/diagram_prompt_cli.py` before delivery.
   - **No Python execution (`no_python_exec`)**: degrade explicitly—deliver the English prompt draft clearly labelled `未运行 CLI 预检（manual checklist only）`, include a manual verification checklist (Printable Glyph Form, Positive-Negative Isolation, no Markdown headings/lists, no engineering scaffolding, no `"Figure N:"` captions, no black background), and provide the reproducible local `lint` command. Never claim CLI preflight passed.
2. **Native image generation axis**:
   - **Always first**: deliver the copyable English prompt package with recommended wide aspect ratio (defaulting to wide double-column ratios such as `16:9`, `2:1`, or `21:9`), Visual Grammar Preset summary, isolated negative-constraints block, and one-turn preset switch options.
   - **Prompt-only opt-out (`只写 prompt`)**: stop immediately after delivering the prompt package; do not invoke image generation.
   - **Native image generation available**: invoke the host's built-in image tool (zero external API keys) to produce an initial draft, then run bounded **Four-Axis Veto Audit** (Faithfulness, Conciseness, Readability, Aesthetics) with at most 2 targeted repair rounds.
   - **No native image generation (`no_native_image_gen`)**: declare graceful degradation explicitly and provide a web-ready copy package for Gemini / Nano Banana, GPT-image, or similar web tools.

## 3. Compact Workflow

1. Confirm the request is a conceptual/architecture diagram or graphical abstract (not numeric data plotting).
2. Select one mode (`construct`, `diagnose`, `revise`, or `from-reference`).
3. If `diagnose`, run read-only `lint` (when Python is available) or manual audit and stop with zero writes and zero image generation.
4. Otherwise, draft a structured **Diagram Blueprint** JSON (`archetype`, `preset`, `aspect_ratio`, `reading_order`, `regions`, `nodes`, `edges`, closed `visible_text`) using **Printable Glyph Form** and zero engineering scaffolding.
5. Run the deterministic stdlib CLI:

```bash
python "<skill-dir>/scripts/diagram_prompt_cli.py" validate blueprint.json --json
python "<skill-dir>/scripts/diagram_prompt_cli.py" check-delta previous.json revised.json --json
python "<skill-dir>/scripts/diagram_prompt_cli.py" compile blueprint.json --output compiled-prompt.txt
python "<skill-dir>/scripts/diagram_prompt_cli.py" lint compiled-prompt.txt --json
```

For zero-temp-file chat preflight, pipe directly via `-` stdin:

```bash
python "<skill-dir>/scripts/diagram_prompt_cli.py" lint - --json
```

6. Deliver the prompt package (honoring `no_python_exec` and `no_native_image_gen` degradation disclosures) and run native draft generation + bounded Four-Axis Veto Audit only when permitted.

## 4. Route Elsewhere

| Request | Route to |
| --- | --- |
| Experimental or statistical data plots (`matplotlib`, `seaborn`, `plotly`, `pubfig`, `industrytslib`) or journal export compliance | **academic-figure** (`skills/academic-research-tools/academic-figure`) |
| Deep-read or explain a single paper | **literature-mentor** (`skills/academic-research-tools/literature-mentor`) |
| Draft a literature review when the user supplies **both** an argument and BibTeX | **idea-bib-review** (`skills/academic-research-tools/idea-bib-review`) |
| General multi-paper comparison or synthesis without both argument and BibTeX | Outside this skill |
| Editable vector refinement (`.drawio`, TikZ, SVG, Illustrator) after draft approval | Downstream vector diagramming tools (not built into this skill) |

## 5. Resources

- **Overview & troubleshooting**: `README.md`
- **Mode playbooks**: `references/modes/construct.md`, `references/modes/diagnose.md`, `references/modes/revise.md`, `references/modes/from-reference.md`
- **Dual-mode delivery & Four-Axis Veto Audit**: `references/dual-mode-delivery-and-veto-audit.md`
- **Visual Grammar Presets & `reference-led` protocol**: `references/visual-grammar-presets.md`
- **7 Archetypes & Wide Aspect-Ratio Defaults**: `references/archetypes-and-layout.md`
- **Colorblind-Safe Palettes, Micro-Visuals & Never Copy**: `references/palettes-microvisuals-never-copy.md`
- **Interface contract**: `agents/interface.yaml`
- **Deterministic CLI (stdlib only)**: `scripts/diagram_prompt_cli.py`
- **Evals**: `evals/evals.json`, `evals/trigger_cases.json`
- **Evidence reports**: `reports/prior-art-research.md`, `reports/skill-ir.json`, `reports/trigger-eval.json`, `reports/creation-handoff.md`
