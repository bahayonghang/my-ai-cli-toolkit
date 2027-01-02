# Domain Glossary

Shared domain vocabulary for catalogued design languages, colourway dials, cross-platform desktop glass materials, academic diagram prompting, programmatic video creation, interactive visual essay authoring, and evidence grading in this repository.

## Language

### Catalog & Colourways

**Design Language Entry**:
A catalogued visual system in `design-atlas` identified by kind and slug (`brand:*`, `style:*`, `theme:*`, or `scene:*`) that can be routed and applied as a project's `DESIGN.md`.
_Avoid_: template, preset, boilerplate

**Design System Reference**:
A source-linked record of a published platform, product, brand or public-service guideline, including its scope and evidence limits. It can inform a design decision and point to a related **Design Language Entry** without granting permission to apply a design or use brand assets.
_Avoid_: official theme, brand alias, certified implementation

**Opt-in Style**:
A **Design Language Entry** that is applied only when a request names it or the user picks it after a comparison. Automatic selection may list it as an alternative but never chooses it.
_Avoid_: hidden entry, default style, experimental theme

**Visual Effect Reference**:
A record of a visual technique, its purpose, requirements, alternatives and failure conditions. Several references can inform a single work. Selecting a technique does not select a **Design Language Entry**.
_Avoid_: theme, installable skill, preset

**Standalone Artwork**:
An independently editable visual work delivered in its own right, such as an icon set, a poster or an interactive 3D web scene. Placing it in a product introduces a separate decision about integration with the product’s **Design Contract**.
_Avoid_: page restyle, catalog entry, scene theme

**Colourway Dial**:
A deterministic palette-switching mechanism attached to a **Design Language Entry** that selects or derives light and dark (and optionally OLED black) colour groups gated by automated WCAG contrast checks.
_Avoid_: skin, theme pack, swatch list

**Seed Palette**:
One standalone light/dark set of semantic colours generated from an explicit six-digit brand HEX, retaining the original, role adjustments and contrast evidence without selecting a **Design Language Entry**.
_Avoid_: Colourway Dial, catalog preset, contract lifecycle status

**Colour Role Coverage**:
The measured, failed, unverified and report-only foreground/background combinations for declared roles by mode, surface and state. A **Design Contract** can have zero coverage even when it has no **Token Drift**.
_Avoid_: palette quality score, rendered accessibility certification

**Air Bloom**:
The curated-only soft-mist multi-stop gradient **Colourway Dial** model (`style:air-bloom`) pairing an **Atmospheric Bloom Layer** with a **Protective Sheet Floor** and hue-calibrated WCAG 2.2 AA accents across Light and Dark modes.
_Avoid_: neon mesh, raw gradient background, pastel theme pack

**Atmospheric Bloom Layer**:
The background multi-blob radial gradient plane composed strictly from declared `canvas` and three bloom stops (`bloom-start`, `bloom-mid`, `bloom-core`) that carries visual atmosphere as the view's sole chromatic **Focal Budget** surface.
_Avoid_: decorative backdrop, random gradient fill

**Protective Sheet Floor**:
The translucent or opaque-fallback content surface (`0.78` alpha upgrading to `1.0` solid under reduced transparency or high contrast) composited over an **Atmospheric Bloom Layer** so body text, secondary copy, and form control edges maintain worst-case WCAG 2.2 AA contrast even over high-chroma bloom cores.
_Avoid_: glass card, white overlay hack

### Desktop Surfaces & Materials

**System Backdrop**:
An operating-system-composited window surface behind the application frame—such as Windows 11 Mica, Mica Alt, or Acrylic, Windows 10 blur-behind, or macOS `NSVisualEffectView` / `NSGlassEffectView`—owned by the OS compositor rather than drawn by the UI toolkit.
_Avoid_: CSS glass, background blur, transparency hack

**Synthesized Glass**:
An application-painted translucent surface built from a tinted gradient field and radial blobs (exemplified by `style:airy-glass`) that requires no **System Backdrop**.
_Avoid_: native glass, frosted window, blur glass

**HyperGlass**:
An opt-in, real-time frosted and refractive window layer composited behind the UI scene from live screen capture with user-tunable optical parameters (frost, tint, refraction, saturation, and **Surface Wash**).
_Avoid_: Mica, Acrylic, CSS backdrop-filter

**Surface Wash**:
An application-painted translucent veil layered over a **System Backdrop** or **HyperGlass** so foreground text and controls maintain readable contrast regardless of what lies behind the window.
_Avoid_: tint, background opacity, dimming layer

**Optical Lens**:
A clear, sharp refractive pill rendered on the **HyperGlass** layer behind an active navigation row, tab, or button that glides smoothly when selection changes.
_Avoid_: highlight bar, active pill background

**Liquid Control**:
An interactive switch, slider, or dropdown control rendered over glass whose thumb or surface morphs into a refractive capsule while pressed or dragged.
_Avoid_: glassmorphism button, glossy widget

### Evidence & Governance

**Evidence Anchor**:
A provenance grade (`run`, `source`, or `未验证`) attached to a technical claim naming the exact execution build or pinned primary source that backs it.
_Avoid_: verified (without anchor), proven, tested

### Design Contract & Modular Specs

**Design Contract**:
The project-root `DESIGN.md` acting as the single source of truth for visual tokens, layout rules, interaction states, and verification criteria—optionally carrying `status` (`seed`, `draft`, or `verified`) and machine-readable `omitted` items—where every design change updates the file before syncing code (Spec-First).
_Avoid_: style notes, prompt snippet, spec dump

**Companion Module**:
An opt-in, project-scoped sub-specification mounted from the root **Design Contract** via `@design/<domain>.md`. The original domains (`routes`, `components`, `icons`, `motion`, `interaction`) retain their formats. Three visual domains (`effects`, `shaders`, `scenes`) add versioned records for authorized project integration under [ADR-0015](docs/adr/0015-standalone-artwork-and-visual-modules.md). Companion Modules never redefine catalog `theme:*` entries.
_Avoid_: sub-template, partial, scene template

**Adaptation Boundary**:
The structured `Keep / Replace / Never Copy` table inside an `adapt`-mode **Design Contract** that separates borrowed visual structure and mechanics from product copy, business logic, and brand-protected assets.
_Avoid_: clone checklist, style copy list

**Token Drift**:
Any mismatch between semantic token values declared in the **Design Contract** frontmatter and the live values defined in the project's CSS or Tailwind token layer.
_Avoid_: style bug, CSS mismatch

### Spatial Cadence & Gestalt Spacing

**4px Spacing Scale**:
A global spacing token ladder built on integer multiples of `4px` (with narrow micro-exceptions for `0`, `1px` hairlines, and `2px` optical nudges, while respecting declared legacy brand scales) that maps primitive steps onto semantic relational roles.
_Avoid_: magic spacing, arbitrary px, spacing dump

**Gestalt Spacing Hierarchy**:
Logical spacing assignment governed by Gestalt proximity, common region, and similarity—enforcing monotonic separation (`intra-group < sibling-group < section`) and nested containment (`inner-gap <= container-padding < outer-gap`) so layout affinity is carried by distance rather than redundant boxes.
_Avoid_: even padding, visual feel, box-first grouping

**Spacing-First Triage**:
A pre-polish diagnostic pass run before color, shadow, or micro-motion tweaks whenever a UI feels visually off, checking 4px token snapping, proximity ratios, nested containment monotonicity, and box-vs-whitespace grouping first.
_Avoid_: polish pass, aesthetic tweak, pixel nudging

### Information Hierarchy & Surfaces

**AI Design Slop**:
A design choice that follows a generic pattern without support from the product's content, user task or brand. A familiar pattern can be appropriate when it serves one of those purposes.
_Avoid_: AI authorship, forbidden style, aesthetic score

**Surface Tier**:
One of at most three stacked lightness layers in a product view (`canvas` → `card` → `inset`) that separate regions by tone and radius instead of borders or shadows; an `inset` region carries no border, shadow, or own header actions, so it is not a nested card.
_Avoid_: layer, panel style, card-in-card

**Focal Budget**:
The rule that a view spends saturated or gradient emphasis on at most one focal surface, keeps the primary-action hue distinct from the risk hue, and leaves default items in dense views desaturated so state and the next action stand out.
_Avoid_: accent sprinkle, colour pop, highlight everything

**Metric Context**:
The minimum frame a headline metric needs to be read on its own: label, value scaled by size rather than weight, period or unit, comparison baseline, and a one-line interpretation, with a marked slot instead of an invented baseline when data is missing.
_Avoid_: big number, KPI tile, vanity metric

**Explanation Chain**:
A presentation pattern that decomposes a result into its starting point and contributing parts (`baseline or target → itemised drivers → result`) and ends with a one-sentence conclusion, used for gaps, forecasts, and validation outcomes.
_Avoid_: breakdown chart, waterfall (as a chart type only), drill-down

**Dashboard Purpose**:
The one thing a dashboard's reader comes to do, which decides what the first screen leads with: watch status, review a goal, work a queue, compare peers or trace a problem.
_Avoid_: dashboard type, layout template, KPI page

**Value Inventory**:
The list of figures, dates, statuses, identifiers, counts and actions a page shows before a restyle, each tied to the record it belongs to. Afterwards every item is accounted for as kept, rewritten in another form or removed with a reason.
_Avoid_: keep list, snapshot, test fixture

### Workbench Sidebars & Translucent Rails

**Workbench Sidebar Anatomy**:
The cross-stack four-zone sidebar layout—fixed top identity with `0` or `1` domain-tailored primary anchor (visually distinct from active navigation rows), a compact `3–6`-item single-level primary navigation list, an independently scrollable (`overflow-y: auto; min-height: 0`) workspace context region sharing one left icon/text alignment rail (with chevrons and `1px` tree guides for nested items), and a pinned bottom footer with `0` or `1` **Ballast Widget**—preserving full access at `720–900px` laptop viewports.
_Avoid_: nav column, left menu, sidebar box

**Ballast Widget**:
A single (`0` or `1`) bottom-anchored sidebar status card exposing one real runtime state (such as sync/index status, active model/quota, or workspace storage) to give sparse sidebars visual anchor and operational utility without fabricating fake data (strictly bound by Gate `46a`).
_Avoid_: filler card, promo widget, fake status card

**Badge-Count Decoupling**:
The rule separating ordinary inventory totals (rendered as borderless right-aligned `tabular-nums` numerals) from unread, pending, or alert badges (rendered as filled rounded pills), while keeping cross-region totals arithmetically consistent.
_Avoid_: pill counter, badge everything, bubble count

**Translucent Rail Wash**:
The minimum semi-opaque surface veil applied to a general CSS `backdrop-filter` translucent sidebar (`0.76–0.84` alpha in light mode, `0.76–0.86` alpha in dark mode, paired with moderate `blur(20–28px) saturate(130–160%)` and opaque fallbacks under reduced transparency or high contrast) so text, tree guides, and selection cues remain readable over arbitrary backgrounds.
_Avoid_: raw blur, naked glass, frosted opacity

### Motion Libraries & Cross-Stack Translation

**Motion Library Tier**:
The three-level license and risk classification governing third-party Web motion libraries—Tier 1 pure OSI MIT sources preferred first, Tier 2 end-product-free non-pure-OSI sources permitted for final sites and apps but never repackaged as competing libraries, and Tier 3 non-commercial ML models or paid Pro blocks explicitly excluded from silent adoption.
_Avoid_: animation pack list, free component directory, open-source bundle

**Motion Frequency Gate**:
An interaction-frequency filter evaluated before adding any UI motion (`100+/day` instantaneous zero motion, `tens/day` ultra-restrained micro-feedback, `occasional` standard transitions, and `rare / AI-waiting` expressive purposeful motion) requiring every animated element to name an explicit functional purpose.
_Avoid_: animation speed preference, motion vibe, flourish rule

**Post-Install Token Sanitation**:
The mandatory six-step cleanup executed immediately after installing a third-party motion component—stripping raw hex values, framework stock palettes, and duplicated dark-mode overrides back onto the project's **Design Contract** tokens, enforcing paired CSS and JS reduced-motion guards, eliminating layout-property and `transition-all` animations, preserving immediate focus rings and accessible names, and removing undeclared showcase glows or gradients.
_Avoid_: quick theme tweak, CSS cleanup, restyle pass

**Cross-Stack Motion Translation**:
The honest mapping of Web interaction motion patterns onto native desktop engine primitives (such as GPUI analytical springs, lifecycle presence wrappers, and bounded canvas animations) paired with explicit non-portable boundaries for WebGL shaders, SVG gooey filters, element-level backdrop blur, and 3D CSS perspective transforms.
_Avoid_: 1:1 animation port, web effect clone, shader rewrite

### Typography Systems & Mixed-Script Readability

**Modular Type Scale**:
A density-calibrated typographic size ratio ladder (`1.067–1.414`, such as `1.067–1.125` for dense data workbenches, `1.200` for standard product UI, and `1.250–1.333` for editorial or marketing views) that bundles each semantic text role into one coherent `(size, line-height, weight)` decision instead of ad-hoc sizes.
_Avoid_: arbitrary font sizes, type dump, magic type scale

**Measured-vs-Preferred Typography**:
The triage separation between objective, verifiable typographic violations (such as fixed-unit line-height, cramped multi-line leading, thin weights below `18px`, mobile `< 16px` input auto-zoom, missing real font faces, or raw low-level CSS font-tag overrides) and subjective aesthetic preferences (such as pairing, ratio choice, or tracking), which are reported only when contradicting the project's **Design Contract** and never used to turn an audit into a redesign.
_Avoid_: font taste, typography score, blanket redesign

**Fluid Convergence Guard**:
The responsive sizing invariant restricting fluid `clamp()` expressions (always anchored with a `rem` base term to preserve user text zoom) to top-level display or hero headings while holding body copy and adjacent small tiers at fixed sizes so intermediate viewports never converge or invert adjacent type steps.
_Avoid_: fluid everything, raw vw sizing, uniform clamp

**Orphan-Unit Binding**:
Localized non-breaking binding between numerals and their immediately attached short units, currencies, or status suffixes (such as `299 元` or `10 kg`) in mixed CJK/Latin layouts so narrow viewports (`390px → 320px`) keep numeral and unit together without resorting to global `word-break: keep-all`, hardcoded line breaks, or manual inter-script spaces.
_Avoid_: global keep-all, manual spacing hack, hard line break

### Cross-Engine UI Governance & Translucent Hygiene

**UI Layer Boundary**:
The structural separation between an unstyled behavioral primitive base and an application-owned visual wrapper layer that exposes only semantic variants, sizes, states, and slots, preventing feature views from importing unstyled base primitives directly or fabricating clickable containers for standard controls.
_Avoid_: raw primitive imports, inline component styling, clickable div

**Translucent Contrast Floor**:
The worst-case WCAG 2.1 contrast check that composites a translucent surface against both pure white and pure black wallpapers so body and secondary copy remain legible over any desktop backdrop, paired with a deterministic safe-suffix minimum opacity when one exists.
_Avoid_: average wallpaper contrast, assumed dark backdrop, visual opacity guess

**Motion Inventory**:
An opt-in pre-coding ledger of animated controls and views—recording trigger state, geometric or optical transition, duration or spring token, engine primitive, and reduced-motion fallback—authored before implementation so motion stays bounded by frequency and degradation discipline.
_Avoid_: ad-hoc animation notes, afterthought transitions, motion wishlist

**Context Economy**:
Bilingual microcopy discipline that uses nouns for destinations and objects, specific action verbs in place of vague confirmations (`Delete` / `删除` instead of `OK` / `确定`), strips redundant sidebar wrapper words (`Management` / `管理`, `Module` / `模块`) and empty table `Operation` / `操作` column headers, and enforces one shared product lexicon across toolbars, menus, and dialogs.
_Avoid_: generic OK button, redundant sidebar labels, inconsistent UI terminology

### Academic Diagram Prompting

**Diagram Blueprint**:
A structured intermediate specification of an academic figure—capturing diagram archetype, canvas aspect ratio, reading order, regions, semantic nodes, typed connections, closed visible-text list, and **Visual Grammar Preset**—compiled into an image-generation prompt without inventing new scientific claims.
_Avoid_: raw prompt draft, JSON dump, outline

**Visual Grammar Preset**:
One of the empirically grounded top-venue aesthetic systems (`telescoping-blueprint`, `soft-zone-pastel`, `token-flow`, `closed-loop-grid`, or `reference-led` extraction) that governs container fills, strokes, typography, and connector style independently of scientific content.
_Avoid_: theme, skin, journal template

**Printable Glyph Form**:
The canvas-rendered representation of mathematical symbols and tensor dimensions written in natural typographic prose or canonical Unicode (such as `italic F with subscript θ` or `ℝ^(N×D)`) rather than raw LaTeX markup (`F_{\theta}`), preventing image generators from rendering literal backslashes or underscores.
_Avoid_: LaTeX formula, raw TeX string, equation text

**Positive-Negative Isolation**:
The compilation invariant that keeps forbidden styles, anti-patterns, and stripped engineering scaffolding strictly out of the positive rendering prompt—placing exclusions in a separate negative-constraints block—so image models do not attend to negated tokens and draw them.
_Avoid_: negative prompt mixing, inline ban list

**Four-Axis Veto Audit**:
The pass/fail visual review over an AI-generated diagram draft checking Faithfulness, Conciseness, Readability, and Aesthetics against hard red-line veto rules (such as hallucinated modules, >15-word prose boxes, in-image `"Figure 1:"` captions, black backgrounds, or mixed arrow styles) within a bounded repair budget.
_Avoid_: subjective polish, aesthetic score, vibe check

### Programmatic Video Creation

**Video Blueprint**:
A structured intermediate specification for a code-driven video—capturing track selection, target OS backend, **Model Execution Profile**, **Pure-Code Contract**, resolution and frame rate, continuous **Beat Sheet**, decoupled audio plan, and declared render scratch directory—validated before coding or prompt compilation.
_Avoid_: video script, prompt template, config dump

**Beat Sheet**:
An ordered, gapless sequence of timed narrative beats inside a **Video Blueprint**, where each beat specifies start and duration, a single visual focus, camera motion, on-screen copy, and sound cue summing cleanly to the total video duration.
_Avoid_: rough outline, shot notes, timeline hack

**Pure-Code Contract**:
The asset and rendering invariant distinguishing style or storyboard reference inputs from final programmatic rendering—forbidding silent static-image pasting or unauthorized calls to external image or video generation models unless an explicit `hybrid` asset allowlist is declared.
_Avoid_: no-AI rule, raw coding mode, anti-cheating prompt

**Deterministic Seek Contract**:
The stateless rendering interface (`seek(t)` or paused timeline) requiring every video frame to be a pure function of time `t` with seeded randomness, pre-baked stateful simulations, and zero wall-clock or animation-timer drift across random frame seeks.
_Avoid_: frame loop, realtime animation, screen capture hack

**Model Execution Profile**:
A base-model-tailored execution and iteration strategy (`astra`, `neon`, `opus`, or `generic`) layered over the shared video contracts to match each model's long-horizon autonomy, multimodal context inspection, and stage-gate convergence strengths without locking the skill to one vendor.
_Avoid_: model prompt, vendor preset, hardcoded model

**Contact Sheet Gate**:
A low-cost pre-delivery visual inspection sampling `6–12` key frames into a single grid—paired with an interactive pose-preview page for procedural characters—to catch proportion defects, clipped copy, or privacy leaks before full high-resolution rendering or delivery.
_Avoid_: quick glance, final watch, full rerender

### Interactive Essay Authoring

**Essay Blueprint**:
A structured intermediate specification for an interactive or visual technical essay—declaring target host, narrative hook, widget inventory, rendering medium, **Widget State Contract**, controls placement, self-explanatory first frame, geometry reservation, reduced-motion fallback, secondary colourblind channel, and any waived library dependencies—validated before implementing widget code.
_Avoid_: article outline, widget wishlist, prompt draft

**Widget State Contract**:
The pure, deterministic, DOM-free and clock-free state interface driving an embedded interactive visual—ensuring rendered geometry, numeric readouts, and explanatory copy derive from one unit-testable source of truth.
_Avoid_: inline handler logic, duplicated calculation, animation guess

**Rendering Medium Ladder**:
The ordered selection discipline choosing the lightest browser medium capable of expressing a visual honestly: semantic HTML/CSS first, persistent inline SVG with CSS/WAAPI transitions second, HiDPI `<canvas>` only for dense pixels or high-count primitives, and Web Workers/`OffscreenCanvas` for heavy compute—avoiding main-thread `requestAnimationFrame` DOM teardown loops.
_Avoid_: canvas-first, library-default, rAF-everything

**Zero-Shift Control Floor**:
The layout and input stability baseline for interactive essay widgets: reserved geometry (`aspect-ratio` or minimum height) with `tabular-nums`, controls anchored directly beneath the visual above variable-height explanations, self-explanatory first frames and preset switches, `touch-action: manipulation` on buttons without scroll hijacking, and `setPointerCapture` drag locking paired with keyboard equivalents.
_Avoid_: desktop-only polish, jumping buttons, on-rails autoplay

**Dual-Channel Accessibility Audit**:
The verification pass ensuring every interactive figure conveys state through at least one non-colour secondary channel (shape, stroke, pattern, symbol, or text), exposes accessible names/`<title>`/roles, provides a static `prefers-reduced-motion` fallback, and distinguishes offline static checks from browser runtime evidence (`missing evidence` when unrun, noting DevTools FPS distortion).
_Avoid_: colour-only status, visual glance, unverified a11y claim
