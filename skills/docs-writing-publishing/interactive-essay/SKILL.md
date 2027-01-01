---
name: interactive-essay
description: >
  Plan, build, and audit interactive or visual technical blog posts,
  explorable explanations, and embedded learning widgets in three modes: plan,
  build, and audit. Use for 交互式博客, 可视化文章, 交互教程, 探索式解释,
  embedded interactive widgets, Essay Blueprint, Widget State Contract,
  Rendering Medium Ladder, Zero-Shift Control Floor, or IE01-IE14 web
  performance, Canvas DPR/resize, touch-action, setPointerCapture,
  colorblind/accessibility-tree, and paint-flashing audits. Defaults to
  zero-heavy-library Web-native primitives (HTML/CSS, persistent inline SVG +
  CSS/WAAPI, on-demand HiDPI Canvas, Web Workers/OffscreenCanvas) across
  standalone HTML, Vite/TS SPAs, and MDX/Astro/Next.js hosts. Excludes offline
  review reports or BI dashboards (html-artifact), product UI design contracts
  and standalone artwork/3D scenes (design-atlas), programmatic video exports
  (code-video), Typst slides (touying), statistical plots (academic-figure),
  and pure prose rewriting (renhua).
category: docs-writing-publishing
tags:
  - interactive-essay
  - explorable-explanation
  - web-performance
  - svg
  - canvas
  - accessibility
  - zero-library
version: 1.0.0
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# Interactive Essay

Plan, build, and audit interactive or visual technical essays, explorable explanations, and embedded teaching widgets using Web-native primitives and deterministic engineering gates (`IE01–IE14`).

> Replace `<skill-dir>` with this skill's loaded directory. Never leave unexpanded variables or bare relative `scripts/...` paths. On Windows PowerShell, set `$env:PYTHONUTF8 = '1'` before running Python (`python` or `py -3`), and pass `--output <path>` instead of PowerShell `>` redirection.

## 1. Mode Selection (Precedes Tool Probing)

Select exactly one mode before inspecting target files or running checks:

| User intent | Mode | Side-effect boundary |
| --- | --- | --- |
| Scope an essay's teaching hook, widgets, **Essay Blueprint**, **Widget State Contract**, and **Rendering Medium Ladder** | **plan** | **Strictly read-only**: zero writes; deliver validated blueprint draft and stop |
| Implement or refactor essay widgets across standalone HTML, Vite/TS SPA, or MDX/Astro/Next.js hosts | **build** | Validate **Essay Blueprint** first (`validate`), test pure state model before UI, enforce `IE01–IE14`, run `audit` + optional `audit-runtime` |
| Diagnose an existing interactive article, tutorial site, or widget bundle for performance, mobile, or a11y defects | **audit** | **Read-only by default**: run `audit` (and optional `audit-runtime`), label unrun live checks `missing evidence`, report `file:line` fixes and stop |

## 2. Engineering Gates (`IE01–IE14`)

| Gate | Requirement | Check Layer | Reference |
| --- | --- | --- | --- |
| `IE01` | Avoid `requestAnimationFrame` for non-canvas DOM/SVG motion; use CSS/WAAPI compositor properties | Static | `references/rendering-medium-ladder.md` |
| `IE02` | Never rebuild DOM/SVG subtrees via `innerHTML` inside frame loops or animation containers | Static | `references/rendering-medium-ladder.md` |
| `IE03` | Synchronously redraw `<canvas>` right after setting `.width`/`.height` (avoid resize flicker) | Static | `references/canvas-and-workers.md` |
| `IE04` | Scale `<canvas>` by `window.devicePixelRatio` and listen for dynamic DPR changes via `matchMedia` | Static | `references/canvas-and-workers.md` |
| `IE05` | Pause offscreen animations via `IntersectionObserver` + `visibilitychange`; offload heavy compute to Web Workers / `OffscreenCanvas` | Static + Runtime | `references/rendering-medium-ladder.md`, `references/canvas-and-workers.md` |
| `IE06` | Reserve widget geometry (`aspect-ratio` or `min-height`) and use `tabular-nums` on dynamic readouts | Static + Runtime | `references/controls-touch-and-cls.md` |
| `IE07` | Place controls directly below visuals; keep variable-height explanations below controls | Static + Runtime | `references/controls-touch-and-cls.md` |
| `IE08` | User-paced controls (no on-rails autoplay); frame 0 and preset switches show complete meaningful states | Static | `references/controls-touch-and-cls.md` |
| `IE09` | Set `touch-action: manipulation` on buttons, preserve vertical scroll (`pan-y`), avoid fixed wide SVG traps on `390px` mobile | Static + Runtime | `references/controls-touch-and-cls.md` |
| `IE10` | Lock drag interactions with `setPointerCapture` on a persistent host plus keyboard stepping equivalents | Static + Runtime | `references/controls-touch-and-cls.md` |
| `IE11` | Never encode status by colour alone; pair with shapes, strokes, patterns, symbols, or text | Static + Runtime | `references/accessibility-and-devtools.md` |
| `IE12` | Provide `prefers-reduced-motion` static fallback and SVG `<title>` / `role="img"` / `aria-label` | Static + Runtime | `references/accessibility-and-devtools.md` |
| `IE13` | Default to zero heavy charting/motion libraries; require per-dependency `waiver_reason` (`ie-allow: IE13`) | Static | `references/narrative-and-state-contract.md` |
| `IE14` | Report live browser checks honestly (CLS, Paint Flashing, colourblind/blur/low-contrast vision emulation, accessibility tree, screen reader, DevTools FPS caveat) | Runtime only | `references/accessibility-and-devtools.md` |

Inline waivers require a concise reason beside the code line, e.g. `/* ie-allow: IE01 — custom physics step */` or `// ie-allow: IE13 — 1M-point scatter approved`. Never claim `IE14` passed from static code inspection alone.

## 3. CLI & Two-Axis Capability Degradation

```bash
# Windows PowerShell: $env:PYTHONUTF8 = '1' (or substitute `py -3` for `python`)
python "<skill-dir>/scripts/interactive_essay_cli.py" validate blueprint.json --json
python "<skill-dir>/scripts/interactive_essay_cli.py" validate - --json
python "<skill-dir>/scripts/interactive_essay_cli.py" audit ./src --json --output audit-report.json
python "<skill-dir>/scripts/interactive_essay_cli.py" audit ./src --format markdown --output audit-report.md
python "<skill-dir>/scripts/interactive_essay_cli.py" audit-runtime http://127.0.0.1:4173/#/labs/demo --viewports 1360x864,390x864 --json --output runtime-report.json
```

Evaluate two capability axes independently:

1. **Python CLI axis**: If Python cannot run (`no_python_exec`), degrade explicitly to `manual checklist only` covering `IE01–IE14` plus exact local CLI commands. Never fake automated audit results.
2. **Playwright runtime axis**: If Playwright is missing (`no_playwright`), `audit-runtime` emits structured `status: "missing_evidence"` with reproducible local + Chrome DevTools verification steps (pass `--strict-runtime` only when runtime verification is mandatory).

## 4. Core Workflow

- **plan**: Draft the narrative hook, list widgets capped to one focused concept each, pick the lightest **Rendering Medium Ladder** tier, define the **Widget State Contract** (pure DOM-free function), validate the **Essay Blueprint** JSON with `validate`, and stop read-only.
- **build**: Confirm host conventions (`references/host-integration.md`), implement and unit-test the **Widget State Contract** first, build persistent DOM/SVG or HiDPI Canvas widgets upholding the **Zero-Shift Control Floor** and **Dual-Channel Accessibility Audit**, run `audit`, resolve all `error` findings, then verify live with `audit-runtime` or DevTools checklist.
- **audit**: Run `audit` across target source files, inspect real findings (ignore waived exceptions only when reasoned), optionally run `audit-runtime`, list `IE14` gaps as `missing evidence`, and stop read-only until fixes are approved.

## 5. Route Elsewhere

| Request | Route to |
| --- | --- |
| Offline review reports, architecture audits, BI dashboards, or mini decks | **html-artifact** (`skills/development-workflows/html-artifact`) |
| Product UI `DESIGN.md` contracts, design-system audits, or standalone artwork / shaders / 3D scenes | **design-atlas** (`skills/development-workflows/design-atlas`) |
| Deterministic frame-seeked animations exported as MP4 video | **code-video** (`skills/docs-writing-publishing/code-video`) |
| Typst slide decks (`.typ`, `#slide`, `#pause`) | **touying** (`skills/docs-writing-publishing/touying`) |
| Static statistical plots (`matplotlib`, `seaborn`, `plotly`) | **academic-figure** (`skills/academic-research-tools/academic-figure`) |
| Plain prose rewriting or de-AI polishing without interactive widgets | **renhua** (`skills/docs-writing-publishing/renhua`) |

## 6. Resources (Load On Demand)

- **Rendering Medium Ladder, animation tiers & main-thread budgets**: `references/rendering-medium-ladder.md`
- **Canvas resize redraw, dynamic DPR listeners & Web Workers / `OffscreenCanvas`**: `references/canvas-and-workers.md`
- **Zero-Shift Control Floor, mobile touch hygiene & `setPointerCapture`**: `references/controls-touch-and-cls.md`
- **Dual-Channel Accessibility Audit & Chrome DevTools diagnostics**: `references/accessibility-and-devtools.md`
- **Widget State Contract, explorable narrative & library waivers**: `references/narrative-and-state-contract.md`
- **Host integration (standalone HTML, Vite/TS SPA, MDX/Astro/Next.js)**: `references/host-integration.md`
- **Platform-neutral contract & degradation rules**: `agents/interface.yaml`
- **Product overview & troubleshooting**: `README.md`
- **Zero-dependency stdlib CLI**: `scripts/interactive_essay_cli.py`
- **Evaluations & Library reports**: `evals/evals.json`, `evals/trigger_cases.json`, `reports/prior-art-research.md`, `reports/skill-ir.json`, `reports/trigger-eval.json`, `reports/creation-handoff.md`
