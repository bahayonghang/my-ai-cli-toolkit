# Web Open-Source Motion Libraries, Sanitation & Cross-Stack Translation

Use this on-demand reference when deciding whether to adopt an open-source Web motion component library, screening library licenses (**Motion Library Tier**), gating animation restraint (**Motion Frequency Gate**), cleaning installed third-party component code (**Post-Install Token Sanitation**), or mapping Web motion patterns to native GPUI (**Cross-Stack Motion Translation**).

> All CLI examples below use `<skill-dir>` as a placeholder for the literal skill directory announced when `design-atlas` loads. On Windows, substitute `py -3` if `python` is unavailable.

## 1. Dual-Track Dependency Policy & Non-React Fallback

Choose the dependency track by **workflow path** and **technology stack** before installing any package or copying source components:

| Track / Stack | Default dependency rule | When motion libraries apply |
| --- | --- | --- |
| **New React / Next.js / Vite + Tailwind / shadcn Web build** (including building a brand-new standalone page or route inside an existing project via the Build path) | **Prefer curated open-source motion libraries or zero-dependency MIT packages** over hand-rolling fragile springs, morphing overlays, or AI waiting effects. | Filter first by page mode (`Operate/Workbench` vs `AI-Native` vs `Persuade/Showcase`) and **Motion Frequency Gate** (Section 3), then pick from **Motion Library Tier** (Section 2) and run **Post-Install Token Sanitation** (Section 4). |
| **Restyle of an existing page or component** ([restyle.md](restyle.md), [craft-polish.md](craft-polish.md)) | **Default zero new dependencies.** Use native CSS transitions, `@starting-style`, WAAPI, View Transitions, or **reuse an already-installed matching motion stack** (`motion`, `framer-motion`, `gsap`, `@radix-ui/*`, `@base-ui/*`, `@base-ui-components/*` reported in `signals` `notes`). | Install a new motion library during Restyle **only after explicit user approval**; once approved, apply Sections 2–4 strictly. |
| **Non-React Web stacks** (plain HTML/CSS, Vue, Svelte, Astro) | **Never shoehorn React-only motion libraries** (`Motion Primitives`, `Animate UI`, `React Bits`, `Aceternity UI`, `Libraries.dev` React packages). | Fall back to native CSS transitions/keyframes, `@starting-style`, WAAPI (`element.animate()`), View Transitions API, or the target framework's native ecosystem (for example Vue `<Transition>` or Svelte `svelte/transition`) under the same frequency and reduced-motion rules. |

### Page-mode restraint calibration

- **`Operate/Workbench` (B-end consoles, tables, forms, dense workflows)**: Keep core navigation and `100+/day` actions instantaneous (`0ms`). Prefer `Animate UI` / `Motion Primitives` strictly for `occasional` overlays, disclosures, or state-change continuity while preserving keyboard focus and ARIA semantics.
- **`AI-Native` (chat, voice, generative status, tool-call progress)**: Prefer `Libraries.dev` MIT UI packages and `Motion Primitives` for explicit thinking, streaming, and voice-ring states while capping views to at most `1` focal animated surface (**Focal Budget**).
- **`Persuade/Showcase` (marketing landing pages, launch microsites, product demos)**: May draw one focal expressive treatment from `Cult UI`, `React Bits`, or `Aceternity UI` (free tier) subject to **Focal Budget** (`<= 1` focal animated surface per view) and complete **Post-Install Token Sanitation**.

- **Do:** On a greenfield Next.js + Tailwind + shadcn AI workspace, inspect `python "<skill-dir>/scripts/design_catalog.py" signals --root "<project-root>"` (`py -3` on Windows), adopt a Tier 1 `Motion Primitives` or `Libraries.dev` MIT component for an `AI-waiting` thinking state, and sanitize all tokens; on a Restyle or plain HTML/Vue/Svelte/Astro project, stick to native CSS/`@starting-style`/WAAPI/View Transitions or reuse an existing installed motion stack unless the user explicitly approves a new dependency.
- **Don't:** Hand-roll an uninterruptible JS spring dialog from scratch on a greenfield React/shadcn build, silently install `motion` or `gsap` during an unapproved Restyle, or force React motion libraries into an Astro, Svelte, Vue, or static HTML page.

## 2. Motion Library Tier (Three-Tier License × Scenario Matrix)

Verify license obligations **before** adding a package or copying source components. Never confuse "free to browse on a showcase site" with pure OSI open source:

| Tier | Source & primary-source license anchor | Primary strength & target scenarios | Mandatory legal & technical constraints |
| --- | --- | --- | --- |
| **Tier 1 — Pure OSI MIT (Preferred first choice)** | **Motion Primitives** ([`ibelick/motion-primitives`][src-motion-primitives], MIT) | Restrained product micro-interactions and primitives: disclosures/accordions, morphing dialogs, animated numbers, text shimmer, transition panels. | Cleanest baseline for `Operate/Workbench`, `AI-Native`, and `Persuade/Showcase`; still requires full 6-step **Post-Install Token Sanitation**. |
| **Tier 1 — Pure OSI MIT (Preferred first choice)** | **Cult UI** free component tier ([`nolly-studio/cult-ui`][src-cult-ui], MIT) | 150+ shadcn-compatible creative interactive components for `Persuade/Showcase` and rich product surfaces. | Use MIT free components only; paid Pro blocks belong to **Tier 3** and are excluded. |
| **Tier 1 — Pure OSI MIT (Preferred first choice)** | **Libraries.dev** 9 React UI npm packages ([`Jakubantalik/Libraries.dev`][src-libraries-dev], MIT) | AI-native and sensory feedback: `border-beam`, `thinking-orbs`, `liquid-gooey`, `voice-glow`, `voice-ring`, `distortion-waves`, `bot-avatars`, `metal-fx`, `img-fx`. | Check React 18+ peers. `img-fx` also requires `three` >=0.149.0. `Beam` and `Orb` also provide SwiftUI and React Native variants. Strictly exclude the 3 non-commercial ML models in **Tier 3**. |
| **Tier 1 — Pure OSI MIT (interaction rebuild required)** | **Dinggao UI**, 12 pinned components ([`VaneAi888/dinggao-ui`][src-dinggao], MIT text with a scope notice, reported as `NOASSERTION`) | Single-file HTML canvas and WebGL2 studies of dials, segments, capsules and lenses. Not tied to React. | Reference only by default. The files lack reduced-motion, keyboard and semantic control handling. Start from the task cards in [motion-patterns.md](motion-patterns.md). The 11 other free components on the site need a dated [terms][src-dinggao-terms] check before copying. |
| **Tier 2 — End-product free, non-pure-OSI (Opt-in with redistribution notice)** | **Animate UI** ([`imskyleen/animate-ui`][src-animate-ui], MIT + Commons Clause) | Accessible animated primitives built on Radix UI, Base UI, Headless UI, and shadcn; first choice when adding motion to interactive B-end primitives without losing keyboard/focus/ARIA. | Permitted in end-product websites and applications; **prohibited from repackaging or redistributing as a competing UI/component library**. |
| **Tier 2 — End-product free, non-pure-OSI (Opt-in with redistribution notice)** | **React Bits** ([`DavidHDev/react-bits`][src-react-bits], MIT + Commons Clause v1.0) | Creative typography, backgrounds, and interactive showcase effects (`Persuade/Showcase` single-focal accent). | Permitted in end-product websites and applications; **prohibited from repackaging/redistributing as a competing component library**. Paid Pro tier belongs to **Tier 3**. |
| **Tier 2 — End-product free, non-pure-OSI (Opt-in with redistribution notice)** | **Aceternity UI** free tier ([`ui.aceternity.com`][src-aceternity], custom end-product free terms + `@aceternity` shadcn registry) | High-drama marketing/showcase hero focal effects (`Persuade/Showcase` only). | End-product free tier only; **prohibited from redistributing as a competing template/library**. Default snippets carry dark slate/indigo/purple glows—require aggressive **Post-Install Token Sanitation**. Paid Pro tier belongs to **Tier 3**. |
| **Tier 3 — Explicit Commercial Red Line (NEVER silently introduce)** | **Libraries.dev** 3 on-device ML models (`magnetic`, `voice-position`, `mood-recognition`, [upstream docs][src-libraries-dev]) & paid **Pro / Studio** blocks (`Cult UI`, `Libraries.dev`, `React Bits`, `Aceternity UI`) | Upstream restricts the 3 ML models to personal/non-commercial free use and gates Pro/Studio sections behind commercial licenses. | **Hard exclusion.** Never silently install, vendor, or copy Tier 3 items. Never bypass this boundary with a `DA13` waiver. |
| **Tier 3 — Explicit Commercial Red Line (NEVER silently introduce)** | **Dinggao Pro**, 544 components and rebuild packs ([terms][src-dinggao-terms]) | Paid licence. The terms forbid redistribution, public mirrors and competing kits. | **Hard exclusion.** Browsing the public gallery grants no right to copy. Solve the same task with an independent implementation. |

Use the [component baseline](../assets/upstream-versions.json) after reading project locks. “gooey”, “voice”, “metal” and “image” are labels. Resolve the package names above and check the npm release separately from the source directory. The old `@base-ui-components/react` package is deprecated. Review wrappers, imports, keyboard behavior and focus before an approved move to `@base-ui/react`. Keep current locks when those checks are missing.

Last verified: 2026-12-27 against [ibelick/motion-primitives][src-motion-primitives], [nolly-studio/cult-ui][src-cult-ui], [Jakubantalik/Libraries.dev][src-libraries-dev], [imskyleen/animate-ui][src-animate-ui], [DavidHDev/react-bits][src-react-bits], and [ui.aceternity.com][src-aceternity] (**source**, rendering `未验证`). Dinggao was checked separately on 2026-12-30 (**source**, with three demos observed in a browser). Check exact terms for the selected item. Keep paid material and component redistribution out of scope.

- **Do:** Pick Tier 1 MIT (`Motion Primitives`, `Cult UI` free tier, or the 9 `Libraries.dev` MIT packages—noting `three` only for `image`) first; adopt Tier 2 (`Animate UI` for Radix UI / Base UI / shadcn accessible primitives, `React Bits`, or `Aceternity UI` free tier) only for end-product sites/apps while recording the no-competing-library redistribution boundary; reject Tier 3 (`magnetic`, `voice-position`, `mood-recognition`, and Pro/Studio tiers) outright unless the user holds an explicit commercial license.
- **Don't:** Silently pull `Libraries.dev`'s `magnetic`, `voice-position`, or `mood-recognition` models into a commercial app, copy paid Pro/Studio blocks, or bundle Commons Clause Tier 2 code into a reusable commercial component kit.

## 3. Motion Frequency Gate (Frequency × Purpose Filter)

Evaluate interaction frequency **before** adding any animated component, and record planned interactive transitions in the opt-in `@design/motion.md` **Motion Inventory** table ([design-modules.md](design-modules.md)) before coding. Every motion MUST declare at least one concrete purpose: **feedback**, **spatial continuity**, **state indication**, **preventing jarring jumps**, **onboarding guidance**, or **rare-path delight**.

| Frequency tier | Concrete UI examples | Motion budget & timing anchor | Allowed library usage |
| --- | --- | --- | --- |
| **`100+/day` (High-frequency power actions)** | Keyboard shortcuts (`Cmd+K`), command palette open/switch, primary tab flips, inline filter toggles, table row focus | **`0ms` instantaneous zero motion** (immediate state change, zero delay, zero overshoot). | **Disallowed.** Do not wrap `100+/day` triggers in spring enter/exit choreography. |
| **`tens/day` (Frequent everyday controls)** | Hover state, list row selection, sidebar item switch, subtle press feedback | **Ultra-restrained micro-feedback** (`<= 120–150ms`, `transform` / `opacity` only, exponential ease-out, zero bounce). | Prefer native CSS or subtle `Animate UI` / `Motion Primitives` micro-primitives; never run decorative loops. |
| **`occasional` (Periodic overlays & containers)** | Dialogs, drawers, popovers, toasts, accordions, expandable details | **Standard interruptible transition** (`150–260ms`, critically damped spring or exponential ease-out, reversible mid-flight). | `Animate UI` (Radix/Base UI/shadcn accessible primitives) or `Motion Primitives`. |
| **`rare / AI-waiting` (Low-frequency moments & active waiting)** | First-run onboarding, empty state reveal, AI thinking/streaming/voice-active waiting indicator | **Expressive purposeful motion** capped at `<= 1` focal animated surface per view (**Focal Budget**); stops immediately when waiting completes. | `Libraries.dev` 9 MIT UI packages (`thinking-orbs`, `border-beam`, `voice-ring`, etc.), `Motion Primitives` shimmer, or single-focal `Cult UI` / `React Bits` / `Aceternity UI` free component. |

- **Do:** Keep `Cmd+K` command palettes and `100+/day` workbench tab switches at `0ms`, reserve `150–260ms` interruptible transitions for `occasional` dialogs/drawers, and constrain `AI-waiting` `thinking-orbs` or `border-beam` to `<= 1` active focal surface that stops cleanly when generation finishes.
- **Don't:** Add a `350ms` bouncing spring entrance to a `100+/day` command palette, animate every table row on every filter keystroke, or run unmotivated ambient effects with no named purpose.

### Desktop replay

For a command palette, list or drawer, pair the two paths below in the same tool. Apply DA6 to purpose, DA13 to frequency and interruption, DA15 to desktop behavior. Start closed. Note the trigger, input order and intended last object. Compare actual content, selection and keyboard focus separately.

- **Frequent commands.** Open → switch quickly → dismiss → reopen → switch again. At each key check the active object, displayed content and focus immediately (`0ms`). Never await an animation event or stagger results. Dismissal restores the invoker.
- **Occasional change.** Name what the existing transition explains, such as where a detail pane belongs. Open it, start dismissal, observe an intermediate frame and reverse by reopening before exit completes. Check again past the old completion time. Check for one active layer, no duplicate content and no stale focus or dismissal callbacks. Close it, check focus return and operate the control underneath. If no transition qualifies, keep it instant and mark reversal inapplicable.
- **Reduce Motion.** Repeat without travel or delay. Keep the same selected object, expanded state and explicit status (busy, error or complete where applicable). For glass, repeat the [material decision](desktop-materials.md#material-decision) independently.

Record expected vs observed at the failing step and after recovery. Use the actual stack. A desktop-size Web run cannot verify native behavior. Use the window and keyboard checks for the affected adapter ([GPUI](implementation-gpui.md), [Tauri](implementation-tauri.md), [AppKit](implementation-macos.md) or [Native Shell](implementation-nsh.md)). Run Web scans only on Web output.

## 4. Pre-Install Overwrite Guard & 6-Step Post-Install Token Sanitation

### Pre-install overwrite guard

Before running `shadcn` CLI (`npx shadcn@latest add ...`) or `jsrepo`, check whether the target component path (such as `components/ui/dialog.tsx`, `components/ui/tabs.tsx`, or project equivalents) already contains project customizations. Never overwrite customized business primitives in place—inspect the diff or manually extract and merge only the minimal motion wrapper while keeping existing props, accessibility attributes, and tokens intact.

### Mandatory 6-step Post-Install Token Sanitation

Third-party snippets ship with showcase defaults that directly trip [anti-slop.md](anti-slop.md) gates. Run all six steps immediately after installing any external motion component:

1. **Rebind raw hex literals & Tailwind stock palettes to `DESIGN.md` tokens (Floor Gate `48` & Reflex Gate `74`)**: Strip every raw hex literal (`bg-[#121212]`, `#6366f1`) and framework stock palette utility (`bg-slate-900`, `text-indigo-500`, `border-zinc-800`, `from-violet-600`) and replace them 1:1 with semantic CSS custom properties or Tailwind theme tokens declared in `DESIGN.md`.
2. **Strip duplicated hardcoded `dark:` colour overrides**: Remove hardcoded `dark:bg-neutral-900` / `dark:text-slate-100` overrides that bypass the project's single token layer; let light/dark mode switch through semantic tokens (`--color-surface`, `--color-ink`, etc.).
3. **Enforce the Two-Layer Reduced-Motion Guard (CSS/Tailwind Floor Gate `27` + JS `DA13` — non-interchangeable)**:
   - **Layer A — CSS / Tailwind reduced-motion fallback (unwaivable Floor Gate `27`)**: Keep or add `@media (prefers-reduced-motion: reduce)` or Tailwind `motion-reduce:` / `motion-safe:` fallbacks for every CSS `@keyframes` rule and `transition-*` / `animate-*` utility.
     - *Gate `27` counter-example*: Wrapping an app in `<MotionConfig reducedMotion="user">` while leaving a third-party component's CSS `@keyframes border-beam` or Tailwind `animate-pulse` / `transition-transform` without `@media (prefers-reduced-motion: reduce)` or `motion-reduce:` **still fails unwaivable Floor Gate `27`**.
   - **Layer B — JS spring / gesture reduced-motion guard (judged `DA13`)**: When a component uses `motion` / `framer-motion`, mount a root `<MotionConfig reducedMotion="user">`; when using `gsap` or custom `requestAnimationFrame` loops, gate execution with `window.matchMedia('(prefers-reduced-motion: reduce)')` so JS-driven springs and transforms snap immediately to their functional end state.
     - *`DA13` counter-example*: Shipping `@media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }` in global CSS while leaving `motion`'s JS `useSpring` or `<motion.div animate={{ y: 0 }}>` without `<MotionConfig reducedMotion="user">` **still keeps inline JS transforms moving and fails `DA13`**.
   - *Scanner boundary*: This two-layer contract does **not** add JS detectors to `scripts/slop_check.mjs`, which keeps its `33` mechanical gates (`IMPLEMENTED = 33`) and `0` / `1` / `2` exit codes unchanged.
4. **Eliminate layout-property animations, `transition-all`, and unauthorized bounce (Floor Gate `10a`, Reflex Gate `10b`, Reflex Gate `12`)**: Replace `transition-all` / `transition: all` and any animation on `width`, `height`, `top`, `left`, `right`, `bottom`, or `inset` (Floor Gate `10a`) as well as `margin` / `padding` animations (Reflex Gate `10b`) with GPU-composited `transform` and `opacity` (keeping `overflow` / layout changes discrete). Converge bounce/overshoot spring presets on standard UI states to exponential ease-out or critically damped curves unless explicitly waived in `DESIGN.md` (Reflex Gate `12`).
5. **Preserve immediate focus rings, decorative `aria-hidden`, and primitive semantics (Floor Gate `15` & Floor Gate `33`)**: Keep `:focus-visible` outlines appearing immediately with zero transition delay (Floor Gate `15`), mark every purely decorative `<canvas>` and `<svg>` with `aria-hidden="true"` (Floor Gate `33`), and preserve full Radix UI / Base UI / shadcn keyboard navigation, focus traps, and ARIA roles.
6. **Strip undeclared showcase gradients, glow orbs, and uniform card hover lifts (House Gate `2a`, Reflex Gate `2b`, Reflex Gate `29`, Reflex Gate `11`)**: Remove undeclared purple-to-blue / purple-to-pink or dark-page cyan banned gradients (House Gate `2a`), gradient-filled text in other hues (Reflex Gate `2b`), blurred ambient glow orbs/halos behind dark content (Reflex Gate `29`), and uniform scale/lift hover choreography copied across every card (Reflex Gate `11`, plus `DA6` idle-loop/stagger restraint).

- **Do:** Check `components/ui/*` before running `shadcn` CLI or `jsrepo`, rebind every `bg-slate-900`/`text-indigo-500`/`bg-[#...]` and `dark:` override to `DESIGN.md` tokens, wire **both** CSS `prefers-reduced-motion`/`motion-reduce:` (Gate `27`) **and** root `<MotionConfig reducedMotion="user">` or JS `matchMedia` (`DA13`), keep animations on `transform`/`opacity` with immediate `:focus-visible` and `aria-hidden="true"` on decorative `<canvas>`/`<svg>`, and strip undeclared `2a`/`2b`/`29`/`11` showcase effects.
- **Don't:** Blindly overwrite customized `components/ui/*` primitives, paste raw Tailwind stock colors or `transition-all` into production code, assume CSS `prefers-reduced-motion` halts `motion` JS springs, or assume `<MotionConfig>` satisfies CSS Floor Gate `27`.

## 5. Cross-Stack Motion Translation Overview (Web ↔ GPUI)

When translating Web motion ideas into native Rust GPUI (`zed-industries/gpui v0.3.0` + `longbridge/gpui-kit v1.1.0`), map intent honestly to native engine primitives—never fake browser CSS or GPU shaders. Full upstream source probes, dated `source` anchors, and Rust verification steps live in [implementation-gpui.md](implementation-gpui.md).

| Web motion pattern | Honest GPUI native translation (`v0.3.0` / `v1.1.0`, `source` / runtime `未验证`) | Independent hard constraints |
| --- | --- | --- |
| Interruptible springs & sliding active indicators | `zed-industries/gpui v0.3.0` `SpringConfig` / `step_ramp` + `AnimationExt::with_spring`, calibrated with `gpui-kit v1.1.0` `MotionTokens`. | Must stop cleanly at rest; check OS `reduce_motion` (`gpui_base::reduce_motion` auto-sync or upstream `cx.set_reduce_motion`). |
| Enter / exit dialogs, drawers, popovers, staggered lists | `gpui-kit v1.1.0` `Presence` / `PresencePhase`, `MotionReveal`, `Sequence`, `Stagger`, `Keyframes`. | Keep `100+/day` command triggers instantaneous; never stagger entire tables on reload. |
| Text shimmer & AI waiting / loading states | `gpui-kit v1.1.0` `Shimmer`, `Skeleton`, `Spinner`, or bounded `canvas()` + `with_max_fps` active only while awaiting response. | **Track B hard budget**: stop immediately when processing ends so release idle presented frames stay `<= 1` over `60s`. |
| One-shot click ripples or active-only border sweeps | Self-terminating `canvas()` + `with_animation` triggered strictly on real interaction or active processing. | Zero idle ambient loops; zero upstream GPUI forks (**ADR-0005**). |
| **Non-portable red lines (DO NOT direct-port)** | **WebGL / Three.js shader backgrounds, SVG `feColorMatrix` Gooey filters, per-element CSS `backdrop-filter` liquid refraction ripples, and 3D CSS perspective card flips.** | Keep `Div` free of assumed arbitrary 2D/3D CSS transforms; use clean solid/surface/opacity state changes or [desktop-materials.md](desktop-materials.md) OS **System Backdrop** instead. |

- **Do:** Translate Web springs, overlays, and AI waiting cues to GPUI `with_spring`, `Presence`, `MotionTokens`, `Shimmer`/`Skeleton`/`Spinner`, or bounded `canvas()` + `with_max_fps` per [implementation-gpui.md](implementation-gpui.md), enforcing Track B `<= 1` idle frame / `60s` and `ADR-0005` no-fork bounds while labeling `v0.3.0`/`v1.1.0` runtime behavior `未验证`.
- **Don't:** Attempt to port WebGL shaders, SVG `feColorMatrix` gooey filters, element-level `backdrop-filter` ripples, or 3D CSS flips into GPUI, run idle ambient animation loops, fork upstream GPUI, or waive Track B / `ADR-0005` under `DA13`.

## 6. Never Copy (Showcase Motion Anti-Patterns)

Curated motion showcases optimize for 5-second social clips, not daily software ergonomics. Never copy these showcase habits into product UI:

- **Springing or bouncing `100+/day` command palettes, tab bars, or keyboard focus jumps**: Adds latency to power-user flows (violates **Motion Frequency Gate** and Gate `12`).
- **Stacking concurrent `border-beam`, particle `<canvas>`, and blurred color orbs on one screen**: Shatters **Focal Budget** (`<= 1` focal surface), collides with Gate `29` and `DA6`, and drains battery.
- **Pasting raw Aceternity / React Bits dark purple-slate/indigo defaults verbatim**: Leaks hardcoded `#...` and `bg-slate-900`/`text-indigo-500` classes plus undeclared purple-blue gradients (violates Floor Gate `48`, Reflex Gate `74`, and House Gate `2a`).
- **Silently importing Tier 3 non-commercial ML models (`magnetic`, `voice-position`, `mood-recognition`) or paid Pro blocks**: Creates direct commercial license exposure that cannot be waived.
- **Assuming CSS `prefers-reduced-motion` covers JS spring libraries (or vice versa)**: Leaves one half of the motion stack animating for vestibular-sensitive users (violates Floor Gate `27` or `DA13`).

- **Do:** Keep product screens calm at rest with at most `1` purposeful focal motion, complete 6-step token and reduced-motion sanitation, and strict Tier 1/Tier 2 license screening.
- **Don't:** Combine simultaneous glowing beams, floating orbs, raw showcase slate/indigo snippets, bouncing `Cmd+K` panels, or unvetted Tier 3 ML models on one page.

## 7. Ownership Boundaries, Clean-Room Attribution & Evidence Limits

### Ownership boundaries (`ADR-0010`)

- **[anti-slop.md](anti-slop.md)**: Sole owner of all gate IDs, tiers, waivers, and judged checklist items—keeping `IMPLEMENTED` at `33` mechanical gates (`0` / `1` / `2` exit codes unchanged) and preserving existing gate ownership (`2a`, `2b`, `10a`, `10b`, `11`, `12`, `15`, `27`, `29`, `33`, `48`, `74`, `DA6`) alongside judged gate `DA13` (`Reflex` / `J`, whose waiver never overrides Tier 3 licenses, `ADR-0005`, Track B idle-frame budgets, or Floor gates).
- **[implementation.md](implementation.md)**, **[restyle.md](restyle.md)**, **[craft-polish.md](craft-polish.md)**, **[design-modules.md](design-modules.md)**, and **[design-system-core.md](design-system-core.md)**: Link here via lightweight pointers instead of duplicating library matrices or sanitation lists.
- **[implementation-gpui.md](implementation-gpui.md)**: Sole owner of GPUI `v0.3.0` and `gpui-kit v1.1.0` symbol probes, dated `source` links, and Rust verification steps. For the Native Shell source baseline, multi-target motion and verification rules, see [implementation-nsh.md](implementation-nsh.md).
- **Catalog byte-invariance (`ADR-0010`)**: Zero catalog entries are added or edited; all `205` visible / `206` total offline catalog entries (including superseded `style:riso`) and first-party overlays remain byte-for-byte identical to baseline (inspect entries via `python "<skill-dir>/scripts/design_catalog.py" show <id>`; `py -3` on Windows).

### Clean-room attribution & `qiaomu-meta` precedent ledger

- **Clean-room discovery leads**: `@jackluos3lpo` post (2026-12-21) served solely as a discovery lead to six Web UI/motion ecosystems; all license tiers, package inventories, and engineering rules were checked first-hand against the pinned primary upstream repositories/docs linked below (**source**, `Last verified: 2026-12-22`), with zero copied post text or third-party component source code.
- **Precedent ledger (`rating evidence unavailable`; Last verified: 2026-12-22 against linked upstream repositories)**:
  - [`emilkowalski/skills@find-animation-opportunities` & `animation-performance`][prec-emil] (skills.sh 337.2K / 398.3K+ installs, repo 67.4k stars, MIT): adopted interaction-frequency filtering (`100+/day` zero motion) × explicit purpose and composited-property frame discipline; omitted read-only audit-only scope restriction.
  - [`TryGhost/Ghost@shade-shadcn-install`][prec-ghost] (repo 56.1k stars, MIT): adopted `shadcn` CLI pre-install overwrite guard and post-install raw-color stripping back to semantic tokens; omitted repo-specific `pnpm` and path hardcoding.
  - [`pbakaus/impeccable`][prec-impeccable] (repo 129.6k stars, Apache-2.0): adopted page-mode restraint calibration (`Persuade` vs `Operate`); omitted standalone launcher CLI architecture.
  - [`freshtechbro/claudedesignskills@animated-component-libraries`][prec-animated-libs] (skills.sh 3.6K installs, repo 1.6k stars, MIT): rejected encyclopedic showcase library dumps that bloat root prompts and encourage gate-breaking flourishes.
  - [`philotheephilix/reactbits.dev-skill@react-bits`][prec-reactbits-skill] (skills.sh 1.3K installs, repo `NOASSERTION`): rejected outright due to unclear license; zero rules or prose adopted.
- **Honest evidence boundary (`missing evidence`)**: Static contract tests, local link checks, `signals` unit tests, waiver fixtures, and `evals.json` schema validation verify structural invariants, registry parity, and signal detection only. Live LLM end-to-end rendering comparisons, blind human interaction-feel evaluations, and real-host GPUI `v0.3.0`/`v1.1.0` runtime frame measurements remain `missing evidence` / `未验证` until executed and recorded.

[src-motion-primitives]: https://github.com/ibelick/motion-primitives
[src-cult-ui]: https://github.com/nolly-studio/cult-ui
[src-libraries-dev]: https://github.com/Jakubantalik/Libraries.dev
[src-animate-ui]: https://github.com/imskyleen/animate-ui
[src-react-bits]: https://github.com/DavidHDev/react-bits
[src-aceternity]: https://ui.aceternity.com/
[src-dinggao]: https://github.com/VaneAi888/dinggao-ui/tree/9c8e931787a60596e11a808d68cb1f3bc689f6de
[src-dinggao-terms]: https://dinggao.design/terms
[prec-emil]: https://github.com/emilkowalski/skills
[prec-ghost]: https://github.com/TryGhost/Ghost
[prec-impeccable]: https://github.com/pbakaus/impeccable
[prec-animated-libs]: https://github.com/freshtechbro/claudedesignskills
[prec-reactbits-skill]: https://github.com/philotheephilix/reactbits.dev-skill
