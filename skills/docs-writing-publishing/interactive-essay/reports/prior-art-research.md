# Prior-Art Research: `interactive-essay`

- Researched at: 2026-12-30
- Queries: `interactive blog post`, `explorable explanation`, `interactive visualization article`, `scrollytelling`
- Catalogs: `skills.sh`, `SkillsMP` (196 deduplicated candidate families across both catalogs; zero catalog failures)
- Rating evidence: `rating evidence unavailable` (neither catalog exposes verified user ratings; `skills.sh` installs measure adoption telemetry and `SkillsMP` stars belong to the source repository—metrics are kept strictly separate and never summed or averaged)

| Candidate | Relevance | skills.sh installs | SkillsMP repo stars | Quality/trust evidence | Adopt | Reject | License |
|---|---|---:|---:|---|---|---|---|
| [`gmchande/explorable-skills` (`explorable`)](https://github.com/gmchande/explorable-skills/blob/main/skills/explorable/SKILL.md) (`sha: 14cd28570e`) | Direct: long markdown to interactive explorable HTML referencing Bret Victor, Nicky Case, Sam Rose, Red Blob Games | N/A (not listed) | 7 | Source-inspected `SKILL.md` (`18,872` chars); zero-build vanilla CSS/JS/SVG; `pushed_at: 2026-05-08` | Predict-then-reveal pedagogy, genre ceiling honesty, zero-build vanilla SVG default | Single-file-only output constraint; missing modern Canvas DPR/resize, `touch-action`, `IntersectionObserver`, and DevTools runtime gates | MIT |
| [`rohitg00/ai-engineering-from-scratch` (`isometric-explainer`)](https://github.com/rohitg00/ai-engineering-from-scratch/blob/main/.claude/skills/isometric-explainer/SKILL.md) (`sha: 5cad30e40d`) | High: deterministic state model driving interactive visual figure, readouts, and copy | N/A (not listed) | 84,724 | Source-inspected `SKILL.md` (`8,945` chars); `pushed_at: 2026-12-30` | Pure, DOM-free, clock-free deterministic state model tested before geometry (`model.mjs` pattern -> **Widget State Contract**) | Isometric machine metaphor & 40–150 part ceiling; not tailored to general essay widgets or multi-host articles | MIT |
| [`harshavarma02/zero-jank-scroll-agent-skill` (`zero-jank-scroll`)](https://github.com/harshavarma02/zero-jank-scroll-agent-skill/blob/main/skills/zero-jank-scroll/SKILL.md) (`sha: c99704ed68`) | High: smooth, accessible scroll-driven UI with runtime-evidence discipline | 34 | 1 | Source-inspected `SKILL.md` (`12,442` chars); `pushed_at: 2026-07-02` | Preserve native scrolling, no per-frame layout reads/writes, `transform`/`opacity` default, reduced-motion flow, "no smoothness claim without runtime evidence" | Scrollytelling-only framing; lacks Canvas DPR/resize, `setPointerCapture`, colourblind dual-channel, and zero-library Blueprint CLI | MIT |
| [`antvis/chart-visualization-skills` (`narrative-text-visualization` / `antv-g2-chart`)](https://github.com/antvis/chart-visualization-skills/blob/main/skills/antv-g2-chart/SKILL.md) (`sha: a36c1a44e2`) | Adjacent: narrative visualization / chart skill family (high install anchor in query) | 1,600 (`narrative-text-visualization`) | 561 | Source-inspected repo (`antv-g2-chart/SKILL.md`, `10,130` chars); `pushed_at: 2026-12-04` | Clear distinction between narrative prose and structured visual encodings | Remote CDN (`unpkg.com`), remote retrieval API (`sive.antv.antgroup.com`), heavy library coupling—conflicts with zero-library offline-controllable essays | MIT |

> Note: No candidate scripts were executed during inspection. `skills.sh` install counts and GitHub repository stars reflect observations captured on `2026-12-30` and are not quality scores.

## Primary Engineering & Explorable References Studied

- **Sam Rose (`@samwho`) interactive-post engineering thread** (`https://x.com/samwho/status/2138314134546440269`, 24 core tweets, `2026-12-30`): avoid `requestAnimationFrame` for non-canvas motion (compositor offloading + Safari 60fps cap), avoid `<canvas>` when possible, synchronous redraw on canvas resize, `devicePixelRatio` + `matchMedia` dynamic DPR listener, `IntersectionObserver` offscreen pause, `aspect-ratio` layout stability, controls below visuals, user-paced interaction (no on-rails autoplay), `touch-action` scroll protection and `touch-action: manipulation` on buttons, `setPointerCapture` drag locking, Web Workers / `OffscreenCanvas`, Chrome DevTools colourblind/low-contrast/blur emulation + accessibility tree + VoiceOver, Paint Flashing, FPS-stat caveat when DevTools is open, and zero heavy chart libraries.
- **[`samwho/visualisations`](https://github.com/samwho/visualisations)** (`README.md`, `sha: d3397f9560`, MIT, 383 stars, `pushed_at: 2026-10-26`): lean custom TypeScript + Lit visualizations powering *Load Balancing*, *Memory Allocation*, *Hashing*, *Bloom Filters*, *Turing Machines*, *Reservoir Sampling*, and *Big O*.
- **Animation Performance Tier List** (`https://motion.dev/magazine/web-animation-performance-tier-list`): S-tier compositor-only properties (`transform`, `opacity`, `clip-path`, `filter`, `ScrollTimeline`) down to F-tier interleaved layout reads/writes and `:root` variable animation.
- **The Browser's Main Thread Is Expensive** (`https://kciter.so/posts/the-expensive-main-thread/en/`): ~10 ms frame work budget / 50 ms long-task cliff, splitting/batching/deferring (`IntersectionObserver`) and offloading (compositor thread + Web Workers).
- **Classic explorable literature**: Bret Victor (*Explorable Explanations* — ladder of abstraction, active environments), Nicky Case (*Do/Show/Tell* and incremental complexity), Bartosz Ciechanowski (deep bottom-up visual models), Amit Patel / Red Blob Games (hybrid Canvas + HTML/SVG overlay architecture), Josh W. Comeau (direct manipulation, forgiving bounded inputs, reset controls, mobile touch resilience), and open-source essay ecosystems (Distill.pub, Observable Framework, Idyll, Parametric Press).

## Contribution Ledger (`keep / adapt / reject / invent`)

- `keep`:
  - Pure, deterministic, DOM-free state model validated before geometry (`isometric-explainer`).
  - Zero-build native Web / inline SVG preference and honest genre ceiling (`explorable`).
  - Native scrolling preservation, compositor-only properties, reduced-motion fallback, and runtime-evidence rule (`zero-jank-scroll`).
- `adapt`:
  - Broaden `explorable`'s single-file-only focus into a host-agnostic contract covering standalone HTML, Vite/TypeScript SPAs, and MDX/Astro/Next.js blogs.
  - Pair classic explorable narrative minimalism (hook -> frame 0 -> bounded controls -> payoff) with hard `IE01–IE14` engineering gates derived from Sam Rose's practitioner checklist and browser render-pipeline sources.
- `reject`:
  - Heavy CDN-backed charting/animation libraries and remote retrieval APIs (`antvis/chart-visualization-skills`).
  - Restricting essays strictly to isometric 40–150-part mechanical metaphors (`isometric-explainer`).
  - Scrolljacking, arbitrary `300vh–400vh` spacer hacks, or full-framework starter scaffolding.
  - Treating static source audits as proof of live FPS, CLS, colourblind legibility, or screen-reader usability.
- `invent`:
  - One zero-dependency Python 3 standard-library CLI (`interactive_essay_cli.py`) unifying **Essay Blueprint** `validate`, deterministic `IE01–IE13` static `audit` with mandatory `IE14` `runtime_missing_evidence`, and optional Playwright `audit-runtime` dual-viewport verification.
  - Explicit `Zero-Shift Control Floor` coupling `controls-below-visual`, `explanation-below-controls`, preset frame-1 retention, `touch-action: manipulation`, and persistent-host `setPointerCapture`.
  - Cross-repo dogfooding against `electricity-trading-learning-web` with measurable before/after static findings and real Playwright checks.

## What We Learned From Each Candidate

- `gmchande/explorable-skills`: Learned genre-ceiling honesty, hand-written SVG simplicity, and `predict-then-reveal` teaching framing → applied in `references/narrative-and-state-contract.md` and `plan` mode.
- `rohitg00/ai-engineering-from-scratch` (`isometric-explainer`): Learned separating a pure, tested state simulation from visual rendering so numbers, visuals, and copy stay consistent → codified as **Widget State Contract** in `GLOSSARY.md`, `validate`, and `references/narrative-and-state-contract.md`.
- `harshavarma02/zero-jank-scroll-agent-skill`: Learned refusing to claim smoothness without runtime proof and keeping real semantic scroll flow → codified in `IE05`, `IE09`, `IE14`, and `references/rendering-medium-ladder.md`.
- `antvis/chart-visualization-skills`: Confirmed why popular library-coupled visualization skills fail offline zero-dependency controllability → drove explicit `IE13` zero-library default with per-dependency waiver enforcement.

## Created Skill Advantages

- **Design advantage**: Unifies Sam Rose's 24-point interactive essay checklist, **Widget State Contract**, **Rendering Medium Ladder**, **Zero-Shift Control Floor**, and **Dual-Channel Accessibility Audit** inside one host-agnostic, zero-dependency skill with a stdlib Python CLI covering `IE01–IE14`.
- **Validated advantage**: Passed `26/26` lexical trigger cases (`reports/trigger-eval.json`, `0 FP`, `0 FN`), `13/13` stdlib CLI unit tests (`tests/test_interactive_essay.py`, including namespace-stub degradation), `validate_skill.py` (`0` failures, `0` warnings), `release_check.py --phase local --run-tests` (`6 pass, 0 block`), and cross-repo dogfooding on `electricity-trading-learning-web` (`audit`: `15 findings [11 errors, 4 warnings] -> 0 findings`; Playwright `verify-reader.py`: `1360 light cls=0`, `390 dark cls=0`; `audit-runtime`: dual-viewport `pass`, `cls=0`).
- **Hypothesis**: Enforcing `IE01–IE14` during authoring should reduce AI-generated interactive essay bugs (rAF DOM thrashing, blurry canvases, jumping buttons, mobile scroll traps, colour-only indicators), but comparative multi-model outcome benchmarks remain `missing evidence`.

## Missing Evidence

- Live model routing/trigger accuracy across Claude/GPT/Gemini harnesses (only lexical smoke evaluation will be executed in this repo).
- Platform user ratings (`rating evidence unavailable` on `skills.sh` and `SkillsMP`).
- Real human screen-reader sessions (VoiceOver/NVDA), Safari high-refresh-rate (`120 Hz` vs `60 Hz` rAF cap) hardware measurements, and physical mobile touch-device testing.
