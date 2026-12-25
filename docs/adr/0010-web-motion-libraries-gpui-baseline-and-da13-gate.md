---
status: accepted
---

# 0010: Web Motion Library Selection, GPUI Source Motion Baseline, and Judged Gate DA13

`design-atlas 0.18.0` adds curated open-source Web motion library selection (**Motion Library Tier**), interaction-frequency restraint (**Motion Frequency Gate**), mandatory six-step **Post-Install Token Sanitation**, read-only Web motion ecosystem signaling, an updated GPUI `v0.3.0` / `gpui-kit v1.0.0` source motion baseline with **Cross-Stack Motion Translation**, and judged gate `DA13`. We lock four architectural boundaries:

1. **Dual-track Web dependency policy & three-tier license firewall in one on-demand reference (zero catalog expansion)**:
   - New React / Next.js / Vite + Tailwind / shadcn Web builds (including adding a new standalone page or route inside an existing project via the Build path) prefer curated open-source motion libraries or zero-dependency MIT packages filtered through **Motion Library Tier** (Tier 1 pure OSI MIT first; Tier 2 end-product-free non-pure-OSI sources with explicit no-redistribution-as-competing-library boundary; Tier 3 non-commercial ML models and paid Pro/Studio blocks strictly excluded from silent adoption), **Motion Frequency Gate**, and **Post-Install Token Sanitation**.
   - Restyle of existing pages keeps a default zero-new-dependency boundary—preferring native CSS, `@starting-style`, WAAPI, View Transitions, or reusing an already-installed matching motion stack—and adds a new motion dependency only after explicit user approval. Non-React stacks (plain HTML/CSS, Vue, Svelte, Astro) stay on native CSS/WAAPI or their own framework ecosystems rather than importing React-only motion libraries.
   - All selection, frequency, sanitation, non-React fallback, and cross-stack overview rules live in one on-demand reference (`references/motion-libraries.md`) linked by 1–2 line pointers from sibling references. The offline catalog stays strictly invariant at `205` visible / `206` total entries (including superseded `style:riso`), with `assets/catalog/index.json`, all catalog entries, and all first-party overlays byte-for-byte identical to the baseline.
2. **Read-only `signals` Web motion ecosystem detection strictly through `notes`**:
   - `design_catalog.py signals` detects `components.json` and `package.json` (`dependencies` and `devDependencies`) entries for `motion`, `framer-motion`, `gsap`, `@radix-ui/*`, `@base-ui/*`, and `@base-ui-components/*` solely to emit one read-only guidance line in `notes` pointing to `references/motion-libraries.md`.
   - `collect_signals()` and no-`--prompt` `signals` CLI output strictly preserve their 9 top-level JSON keys (and non-empty `--prompt` CLI preserves its 10th `prompt` key). `DEP_HINTS` and `FRAMEWORKS` remain untouched, non-motion projects emit unchanged `notes`, and `route()` scoring and ranking suffer zero perturbation.
3. **Judged-only `DA13` gate (`Reflex` / `J`) with zero mechanical detectors and strict hard-boundary isolation**:
   - Register `DA13` in `references/anti-slop.md` (gate table and judged checklist) and as `TIERS` / `CLASSES` parity entries in `scripts/slop_check.mjs` without adding mechanical detectors—keeping `IMPLEMENTED` at `33` mechanical gates and preserving `0` / `1` / `2` exit codes.
   - Manual `DA13` Reflex waivers apply strictly to discretionary motion or interaction choices. Tier 3 non-commercial/Pro license restrictions, `ADR-0005` no-fork GPUI red lines, GPUI Track B `<= 1` idle frame / `60s` native budgets, and all existing Floor gates (`10a`, `15`, `27`, `33`, `48`) operate independently and can NEVER be bypassed by a `DA13` waiver.
4. **Official GPUI `v0.3.0` / `gpui-kit v1.0.0` source-only motion baseline and ADR-0005 / Track B guardrails**:
   - `references/implementation-gpui.md` aligns exclusively with official primary sources—`zed-industries/gpui v0.3.0` analytical springs and animation controls, and `longbridge/gpui-kit v1.0.0` `gpui_base::motion`, cross-platform automatic `reduce_motion`, `MotionTokens`, and `Shimmer`/`Skeleton`/`Spinner`—graded `source` with dated `2026-12-22` anchors and runtime status `未验证` (zero fabricated `run` claims).
   - Every GPUI motion translation enforces `ADR-0005` (no forking or patching upstream GPUI), binds motion strictly to active interaction or processing states so Track B release idle presented frames stay `<= 1` over `60s`, and blocks non-portable WebGL, SVG gooey, per-element `backdrop-filter`, and 3D CSS perspective effects.

## Considered Options

1. **Keep a blanket "never add a motion dependency" rule across both new Web builds and Restyle**: rejected because greenfield React/Tailwind/shadcn landing pages, AI interfaces, and micro-interactive products end up with brittle, non-interruptible, accessibility-broken hand-rolled animations instead of battle-tested MIT/accessible primitives.
2. **Add a new `style:motion-ui` catalog entry or expand `signals` top-level JSON keys / `DEP_HINTS`**: rejected because it would mutate the frozen `205` / `206` catalog contract, break downstream consumers expecting the 9-key `signals` payload, and distort deterministic `route()` rankings for unrelated prompts.
3. **Add static JS animation / library mechanical detectors to `slop_check.mjs`**: rejected because evaluating interaction frequency, JS root `<MotionConfig>` mounting across arbitrary bundler layouts, and license tier compliance statically produces high false positives and alters `IMPLEMENTED` (`33`) and exit-code expectations.
4. **Allow `DA13` Reflex waivers to cover Tier 3 license limits, GPUI forks, or Floor gates**: rejected because commercial license compliance, `ADR-0005`, Track B idle-frame budgets, and accessibility Floor gates are non-discretionary boundaries.

## Consequences

- Greenfield React/Tailwind/shadcn builds gain disciplined open-source motion library selection with strict license screening, frequency restraint, and 6-step post-install sanitation, while Restyle and non-React stacks preserve their zero-surprise dependency boundaries.
- `signals` surfaces existing Web motion and accessible-primitive stacks via `notes` without breaking schema contracts or `route()` determinism.
- GPUI engineers receive accurate `v0.3.0` / `v1.0.0` source-anchored motion probes and honest Web-to-GPUI translations while keeping runtime claims honestly labeled `未验证` and `ADR-0005` / Track B budgets intact.
- Audits gain judged gate `DA13` with zero regression to the `33` mechanical detectors or `0` / `1` / `2` exit codes.
