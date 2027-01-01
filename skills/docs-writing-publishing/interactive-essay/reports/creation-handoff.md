# Creation Handoff: `interactive-essay` `1.0.0`

## 1. Result

- **Skill**: `interactive-essay` `1.0.0` (`maturity_tier: library`, `license: MIT`)
- **Job to be done**: Plan, build, and audit interactive or visual technical blog posts, explorable explanations, and embedded learning widgets using zero-heavy-library Web-native primitives and `IE01–IE14` engineering gates.
- **Local path**: `skills/docs-writing-publishing/interactive-essay/`
- **Publication status**: Local repository addition on branch `dev` (no `git push`, no GitHub Release; tracked by Spec `#248`).

## 2. Reference Skills & Sources Studied

- **[`gmchande/explorable-skills` (`explorable`)](https://github.com/gmchande/explorable-skills/blob/main/skills/explorable/SKILL.md)** (`sha: 14cd28570e`, MIT, `skills.sh`: N/A, repo stars: `7` on `2026-12-30`): Directly inspired by Bret Victor / Nicky Case / Sam Rose / Red Blob Games; contributed genre-ceiling honesty, zero-build vanilla SVG simplicity, and `predict-then-reveal` teaching framing (applied in `references/narrative-and-state-contract.md`).
- **[`rohitg00/ai-engineering-from-scratch` (`isometric-explainer`)](https://github.com/rohitg00/ai-engineering-from-scratch/blob/main/.claude/skills/isometric-explainer/SKILL.md)** (`sha: 5cad30e40d`, MIT, `skills.sh`: N/A, repo stars: `84,724` on `2026-12-30`): Contributed the pure, DOM-free, clock-free deterministic state model tested before visual geometry (formalized as **Widget State Contract** in `GLOSSARY.md`, `validate`, and `references/narrative-and-state-contract.md`).
- **[`harshavarma02/zero-jank-scroll-agent-skill` (`zero-jank-scroll`)](https://github.com/harshavarma02/zero-jank-scroll-agent-skill/blob/main/skills/zero-jank-scroll/SKILL.md)** (`sha: c99704ed68`, MIT, `skills.sh` installs: `34`, repo stars: `1` on `2026-12-30`): Contributed preserving native scrolling, compositor-only animation, reduced-motion flow, and refusing smoothness claims without runtime proof (`IE05`, `IE09`, `IE14`, and `references/rendering-medium-ladder.md`).
- **[`antvis/chart-visualization-skills` (`narrative-text-visualization` / `antv-g2-chart`)](https://github.com/antvis/chart-visualization-skills/blob/main/skills/antv-g2-chart/SKILL.md)** (`sha: a36c1a44e2`, MIT, `skills.sh` installs: `1,600`, repo stars: `561` on `2026-12-30`): Served as the high-adoption contrast anchor confirming why remote CDN and library-coupled workflows conflict with offline zero-dependency controllability (`IE13`).
- **Primary engineering sources**: Sam Rose's 24-tweet thread (`https://x.com/samwho/status/2138314134546440269`, `2026-12-30`), [`samwho/visualisations`](https://github.com/samwho/visualisations) (`README.md`, `sha: d3397f9560`, MIT, `383` stars), `motion.dev/magazine/web-animation-performance-tier-list`, and `kciter.so/posts/the-expensive-main-thread/en/`.

> Metrics from `skills.sh` and GitHub/SkillsMP are kept separate and are not quality scores. Platform user ratings are unavailable (`rating evidence unavailable`).

## 3. Absorbed and Rejected

- **`keep`**: Pure deterministic state model before UI; zero-build native SVG/HTML default; native scroll preservation; reduced-motion fallback; runtime-evidence discipline.
- **`adapt`**: Expanded single-file explorable output into a host-agnostic contract covering standalone HTML, Vite/TypeScript SPAs, and MDX/Astro/Next.js blogs; paired lightweight explorable narrative rules with hard `IE01–IE14` engineering gates.
- **`reject`**: CDN-loaded charting/motion libraries and remote retrieval APIs; isometric-only mechanical metaphors; scrolljacking and arbitrary `300vh` spacer hacks; treating static source inspection as runtime smoothness proof.
- **`invent`**: Zero-dependency stdlib Python CLI (`interactive_essay_cli.py`) unifying **Essay Blueprint** validation, offline `IE01–IE13` static auditing with mandatory `IE14` `runtime_missing_evidence`, and optional Playwright dual-viewport `audit-runtime`.

## 4. Advantages and Evidence

- `[design advantage]` Compared with the four inspected candidates, `interactive-essay` combines Sam Rose's 24-point practitioner checklist (`rAF`/DPR/resize/`IntersectionObserver`/`touch-action`/`setPointerCapture`/DevTools FPS caveat) with a **Widget State Contract** validator and offline `IE01–IE14` CLI inside one host-agnostic, zero-library package.
- `[validated advantage]` Passed `26/26` lexical trigger cases (`reports/trigger-eval.json`, `0 FP`, `0 FN`), `13/13` CLI unit tests (`tests/test_interactive_essay.py`, including namespace-stub degradation), `validate_skill.py` (`0` failures, `0` warnings), `release_check.py --phase local --run-tests` (`6 pass, 0 block`), and end-to-end dogfooding on `electricity-trading-learning-web` (`audit`: `15 findings [11 errors, 4 warnings] -> 0 findings`; Playwright `verify-reader.py`: `1360 light cls=0` and `390 dark cls=0`; `audit-runtime`: dual-viewport `pass`, `cls=0`).
- `[hypothesis]` Using `interactive-essay` during AI-assisted essay authoring is expected to reduce main-thread jank, blurry canvases, layout shifts, mobile scroll traps, and colour-only cues, but multi-model comparative outcome benchmarks remain `missing evidence`.

## 5. Verification and Limits

- **Static / automated checks**: `validate_skill.py`, `export_skill_ir.py`, `trigger_eval.py`, `release_check.py --phase local --run-tests`, `tests/test_interactive_essay.py`, and `just ci`.
- **Missing evidence**: Live model routing/trigger accuracy across external harnesses; platform user ratings (`rating evidence unavailable`); `accessibility.snapshot()` inside the bundled ephemeral Playwright build; DevTools Paint Flashing and colourblind/blur/low-contrast vision emulation review; human VoiceOver/NVDA walkthroughs; Safari `120 Hz` vs `60 Hz` rAF cap hardware tests; physical touch-device gesture tests.
- **Excluded permissions/actions**: No remote publishing (`git push`, Release, or catalog submission); no network access in `validate` or `audit`; no credential handling.
