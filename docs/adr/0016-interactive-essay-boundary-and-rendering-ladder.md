---
status: accepted
---

# 0016. Interactive essay four-way boundary, zero-library default, and rendering medium ladder

Accepted on 2026-12-30 for [Spec #248](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/248).

## Context

AI coding agents increasingly produce interactive technical blog posts, explorable explanations, and embedded learning sandboxes. Without explicit engineering guardrails, generated pages routinely fall into predictable browser failures: driving ordinary DOM or SVG motion through `requestAnimationFrame` on the main thread, rebuilding entire SVG subtrees via `innerHTML` every frame, ignoring `window.devicePixelRatio` and dynamic DPR changes on `<canvas>`, clearing resized canvases without synchronously redrawing, leaving offscreen animations running, letting variable-height prose push buttons around, omitting mobile `touch-action` protections, losing drags outside narrow targets, encoding state by colour alone, and pulling in heavy third-party chart or motion libraries.

Existing skills in this repository do not own that job:

- `html-artifact` produces offline single-file or split-bundle review reports, dashboards, and architecture audits.
- `design-atlas` governs product UI **Design Contract**s, design systems, audits, and **Standalone Artwork** (including posters, icons, shaders, and interactive 3D web scenes).
- `code-video` produces deterministic frame-seeked programmatic videos exported to MP4.

## Decision

1. **Four-way routing boundary**: Add `interactive-essay` under `skills/docs-writing-publishing/interactive-essay/` as the single owner for interactive/visual technical essays, explorable explanations, and embedded learning widgets across standalone HTML, Vite/TypeScript SPAs, and MDX/Astro/Next.js hosts. Route offline review reports/dashboards to `html-artifact`, product UI contracts and standalone artwork/3D scenes to `design-atlas`, and exported video animations to `code-video`.
2. **Zero-library Web-native default**: Interactive essay widgets default to native Web primitives (semantic HTML/CSS, persistent inline SVG with CSS/WAAPI transitions, on-demand HiDPI `<canvas>`, Web Workers/`OffscreenCanvas`). External charting or animation libraries (such as Chart.js, ECharts, Plotly, Highcharts, ApexCharts, GSAP, Framer Motion, or D3) are forbidden by default unless explicitly authorized with a per-dependency `waiver_reason` (for example, million-point plots or dedicated 3D scenes).
3. **Widget State Contract before UI wiring**: Every interactive widget derives rendered graphics, numeric readouts, and explanatory text from one pure, deterministic, DOM-free and clock-free state model validated before wiring visual controls.
4. **Rendering Medium Ladder and Zero-Shift Control Floor**: Choose the lightest rendering medium in order (`HTML/CSS` -> `Persistent Inline SVG + CSS/WAAPI` -> `HiDPI Canvas 2D` -> `Web Worker / OffscreenCanvas`), forbid `requestAnimationFrame` DOM/SVG teardown loops, pause offscreen work with `IntersectionObserver` plus `visibilitychange`, reserve widget geometry (`aspect-ratio` or minimum height) with `tabular-nums`, place controls directly beneath the visual above variable-height explanations, show meaningful complete frames on load and preset changes, apply `touch-action: manipulation` on buttons without hijacking page scrolling, and lock direct drags with `setPointerCapture` plus keyboard stepping equivalents.
5. **Static-vs-runtime evidence honesty**: Implement one zero-dependency Python 3 standard-library CLI (`validate`, `audit`, and optional Playwright-backed `audit-runtime`). Static source checks (`IE01–IE13`) never substitute for live browser verification (`IE14`); absent Playwright environments report structured `missing_evidence` with manual Chrome DevTools instructions (including the caveat that leaving DevTools open distorts DOM-heavy frame-rate statistics).

## Consequences

- Authors gain deterministic pre-implementation Blueprint validation and offline `IE01–IE14` source auditing across HTML, CSS, JS, TS, MDX, Vue, and Svelte without installing npm dependencies.
- `interactive-essay` remains decoupled from `html-artifact`, `design-atlas`, and `code-video`; no sibling skill behavior is altered.
- Live runtime proof (CLS, paint flashing, colourblind vision emulation, accessibility tree, VoiceOver/NVDA, live offscreen pause) must be captured separately or remain labeled `missing evidence`.
