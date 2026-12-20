---
status: accepted
---

# 0007: Academic Diagram Prompting Lives as a Dedicated Peer Skill with a Zero-API Deterministic Compiler and Dual-Mode Delivery

`academic-diagram-prompt` adds top-venue conceptual and architecture figure prompting plus optional AI draft generation under `skills/academic-research-tools/`, informed by an empirical audit of 1,413 literature notes (1,339 architecture-figure entries, 596 drawing-technique critiques, 482 vector reconstructions, and 10 representative top-venue originals across ICLR, ICML, NeurIPS, KDD, ACL, and IEEE journals) alongside open-source prior art. We lock three architectural boundaries:

- **Dedicated peer skill with bidirectional routing**: `academic-diagram-prompt` owns AI-driven conceptual, architecture, mechanism, comparison, closed-loop systems, token-flow, survey-taxonomy, and graphical-abstract diagrams. Pure numeric/data plotting (`matplotlib`, `seaborn`, `plotly`, `pubfig`, `industrytslib`) remains solely in `academic-figure`, whose route-away table points back to `academic-diagram-prompt`. Keeping them separate avoids conflating vector-submission data QA with generative image prompting and preserves each skill's 1024-character `description` budget.
- **Zero-API deterministic compiler + capability-aware dual-mode delivery**: The bundled Python helper validates a **Diagram Blueprint**, compiles a compact English rendering prompt, and lints standalone prompts using Python stdlib only—requiring no `OPENROUTER_API_KEY`, `GOOGLE_API_KEY`, third-party packages, or built-in `.drawio`/SVG/TikZ code-generation backend. Python CLI execution capability and native image generation are probed independently; when a host lacks Python execution, it degrades gracefully by delivering an explicitly marked unlinted draft (`manual checklist only`), a manual verification checklist, and the reproducible local `lint` command. Every `construct` or `revise` run (plus `from-reference` after style extraction) always emits a copyable web-ready English prompt with aspect ratio and preset summary; when the host Agent exposes native image generation and the user has not requested prompt-only output, the skill invokes it to produce an initial draft and runs a bounded **Four-Axis Veto Audit** (at most two targeted repair rounds); otherwise it declares graceful degradation for web image tools. Editable vector refinement after draft approval stays with downstream vector tools.
- **Printable Glyph Form, Positive-Negative Isolation, and single version source**: Static preflight rejects raw LaTeX commands, Markdown headings/lists inside the compiled positive prompt, unstripped engineering scaffolding (`DataLoader`, `Logger`, `ConfigParser`, etc.), and negated style tokens leaking into the positive prompt. Following `skills/academic-research-tools/AGENTS.md`, `SKILL.md` frontmatter is the single version source of truth (no redundant `manifest.json` or `package.json`).

## Considered Options

1. **Add a 5th mode inside `academic-figure`**: rejected because `academic-figure` already carries four data-plotting modes near the 1024-character description cap, and mixing matplotlib/journal-compliance contracts with AI image-generation prompting invites routing confusion and silent contract drift.
2. **Bundle vendor image-generation API clients or a built-in `.drawio`/SVG/TikZ renderer**: rejected because external API keys break zero-credential portability across Agent hosts, while a dual AI+vector backend would dilute focus and overlap with dedicated diagramming tools.
3. **Allow raw LaTeX and long Markdown-section prompts (`=== SECTION ===`)**: rejected based on audited prior-art failures and top-venue visual checks where image models render literal backslashes, underscores, and section delimiters as visual noise.

## Consequences

- `skills/academic-research-tools/` gains a clean two-skill visual division: `academic-figure` for data charts and `academic-diagram-prompt` for conceptual/architecture diagram prompts and AI drafts.
- Users on any Agent host—with or without built-in image generation—receive immediately usable, lint-verified prompts grounded in empirical top-venue visual grammars (80.5% wide/ultra-wide double-column aspect ratios, 4 **Visual Grammar Presets**, 7 diagram archetypes, and real-paper Never Copy guardrails).
- Live image-generation quality and human blind aesthetic evaluation cannot be proven by deterministic CLI tests and must stay explicitly marked `missing evidence` in package reports and README until executed.
