# Implement UI from DESIGN.md

Use this file after the project root has a `DESIGN.md`. The goal is code whose tokens, components, and layout match that file, verified in a running page. Follow **Spec-First** sync discipline: every visual, token, layout, or interaction change updates `DESIGN.md` (and any mounted `@design/<mod>.md`) first before syncing code, advancing `status` toward `verified` as open `omitted` items close (see [design-modules.md](design-modules.md)).

## 1. Detect the stack

Read the project before you write code:

| Signal                                                           | Token layer to use                                                                     |
| ---------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| `tailwind.config.*` (Tailwind v3)                                | `theme.extend.colors`, `fontFamily`, `fontSize`, `borderRadius`, `spacing`             |
| CSS file with `@import "tailwindcss"` and `@theme` (Tailwind v4) | `@theme { --color-*: …; --font-*: …; --radius-*: …; --spacing-*: … }`                  |
| CSS Modules, plain CSS, Sass                                     | `:root { --… }` custom properties in one global file                                   |
| CSS-in-JS (styled-components, Emotion, MUI, Chakra)              | the library's theme object                                                             |
| Component library with its own tokens (shadcn/ui, Ant Design)    | map DESIGN.md roles onto the library's token names; do not run two parallel token sets |
| GPUI (`signals` reports `gpui` in `frameworks`)                  | one Rust token module; follow [implementation-gpui.md](implementation-gpui.md)         |
| Tauri / WebView (`signals` reports `tauri` in `frameworks`)      | keep the web CSS/Tailwind token layer above; load [implementation-tauri.md](implementation-tauri.md) before implementation for universal `WKWebView`/`WebView2` host pitfalls (and on demand for native window backdrop; skip `implementation-gpui.md`) |
| macOS Swift / AppKit (`signals` reports `swift-appkit`)           | AppKit/SwiftUI native token layer; follow [implementation-macos.md](implementation-macos.md) |
| Native Shell / NSH (`signals` reports `nsh` in `frameworks`)     | single semantic token module / `src/ui/` narrow layer; follow [implementation-nsh.md](implementation-nsh.md) (skip `implementation-gpui.md`) |
| Other native or UI frameworks                                    | the platform's theme or style resource file                                            |

If the project already has a token layer, extend or replace it. Do not add a second one.

A GPUI project reads [implementation-gpui.md](implementation-gpui.md) in place of sections 2 and 5 of this file. Its project root is the crate directory that declares the GPUI dependency. No other stack reads that file.

## 2. Build the token layer

1. Map every frontmatter token to one variable. Keep the role name: `colors.surface-card` → `--color-surface-card`. For two-layer 4px spacing roles and default hallmark `theme:*` `--space-*` fallbacks inside this single token layer, see [spacing-gestalt.md](spacing-gestalt.md).
2. For brand `legacy` entries, copy values from the color and typography sections into the same structure. For `scene:*`, do not look for "2. Color Palette & Roles". `scene:bi` keeps color, type, spacing, and radius in the 「视觉设计系统」 tables; build the token layer from that table.
3. Load fonts: use an open font that the entry names as a substitute, or a system stack. Do not download or embed a licensed brand font (see `brand-boundary.md`). Follow [typography-system.md](typography-system.md) for density-calibrated **Modular Type Scale**, `<= 200 KB` initial Web font transfer (`WOFF2`, `preload`, `font-display: swap`, `unicode-range`), and modern CSS typography hygiene.
4. Add `prefers-reduced-motion` handling and a `:focus-visible` style in the same global file.
5. Check the contrast of each text/background pair that the entry's components use before you build components. Upstream pairs can fail WCAG AA: in `brand:claude`, white text on `primary` (#cc785c) is 3.28:1, below 4.5:1 for 14px button text. When a pair fails, change the token in `DESIGN.md` (for example, a darker button background or a larger, bolder label), record the change in `Known Gaps`, and then update the token layer.
6. Verify **Token Drift** right after writing the token layer: run `python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>" --check-drift` (use `py -3` on Windows when `python` is unavailable) so CSS/Tailwind custom properties stay aligned 1:1 with `DESIGN.md` frontmatter.

Example (plain CSS):

```css
:root {
  --color-primary: #cc785c;
  --color-on-primary: #ffffff;
  --color-canvas: #faf9f5;
  --font-display: "Cormorant Garamond", Georgia, serif;
  --font-body: Inter, system-ui, sans-serif;
  --radius-md: 8px;
  --space-section: 96px;
}
:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation: none !important;
    transition: none !important;
  }
}
```

## 3. Build components

1. Start with the components the requested page needs. For brand entries, use the `## Components` section; keep the same component keys as class or component names where practical.
2. For style entries (no component section), derive buttons, inputs, cards, navigation, and badges from the tokens and `design-system-core.md` section 4.
3. Implement every state in `design-system-core.md` section 4, even when the entry documents only default and active.
4. Use only token variables in component styles.
5. Extend existing components through their variants/tokens; preserve their API/props and semantics. Do not duplicate a component or add a dependency for polish on existing pages; for new React/Tailwind/shadcn Web builds (including new standalone pages/routes on the Build path), see [motion-libraries.md](motion-libraries.md) for curated open-source motion library selection and **Post-Install Token Sanitation**. Select applicable details with the sheet in [craft-polish.md](craft-polish.md), rather than applying a new effect style.

## 4. Compose pages

- Follow the entry's Layout, Do's and Don'ts, and Responsive Behavior sections, and keep nested proximity and container-padding hierarchy consistent with [spacing-gestalt.md](spacing-gestalt.md). Rhythm rules (for example, alternating light and dark bands) are part of the design.
- For `scene:bi`, the page follows the four information-architecture layers, the chart section, the table section, the accessibility section, and the delivery order in section 12. The opening 「角色与设计目标」 note is part of the design source. It is not a second skill workflow; keep following this file and `SKILL.md`. Component states still come from `design-system-core.md`.
- For B-end workbenches, dashboards, and dense product views (including `scene:bi` builds without editing the catalog file), apply [information-hierarchy.md](information-hierarchy.md) for **Surface Tier** (`canvas` → `card` → `inset`), **Focal Budget**, **Metric Context**, **Explanation Chain**, row templates, and reference-faint / current-solid charts.
- When the view includes a desktop or Web workbench sidebar or translucent navigation rail, apply [sidebar-architecture.md](sidebar-architecture.md) for four-zone **Workbench Sidebar Anatomy**, **Ballast Widget** discipline, **Badge-Count Decoupling**, and translucent sidebar regimes.
- For responsive type scales (**Fluid Convergence Guard**), Measure × Leading × Size coupling, narrow-slot overflow order, and mixed CJK/Latin **Orphan-Unit Binding** (`390px` → `320px`), follow [typography-system.md](typography-system.md).
- Use real or clearly marked placeholder content. Do not invent customers, metrics, or testimonials.
- Use the entry's imagery rules. Without real images, use neutral placeholders with correct aspect ratios.
- When the request covers more than one page, build and verify the main page's first screen before spreading the same treatment. Do not wait for approval of that screen unless the user asked to review it first.
- A 3D canvas, video, code animation, or illustration on the page is content: House and Reflex judgements apply to the UI around it, Floor gates still apply to the embed element, and modelling, lighting, and drawing inside the embed stay out of scope (`references/restyle.md`).

### Motion spec

Write each motion down before coding it: trigger, object, property or path, entry/exit/reposition role, duration and easing token, end state, repeat, interruption/cancel behavior, keyboard/focus and touch alternatives, and the `prefers-reduced-motion: reduce` result. Keep focus indicators immediate. Use the state-motion recipe in [craft-polish.md](craft-polish.md) for retargeting and cancellation. Scroll-triggered motion plays once after a threshold and then stays in its end state. Scroll-linked motion follows scroll progress from a defined start to a defined end, and it has a resting state when scrolling stops. State the narrow-viewport behavior for both. On existing-page Restyle work, keep zero new dependencies by default (use CSS/`@starting-style`/WAAPI or reuse an already-installed motion stack; add a new motion library only after explicit user approval); on new React/Tailwind/shadcn Web builds (including standalone new pages on the Build path), select curated open-source motion libraries through **Motion Library Tier**, **Motion Frequency Gate**, and **Post-Install Token Sanitation** in [motion-libraries.md](motion-libraries.md) (non-React stacks stay on native CSS/WAAPI/View Transitions or their own framework ecosystem). Do not claim the result is faster or smoother without a measurement.

### Anti-slop build rules

Build to `anti-slop.md` from the first line, not only at the end. The rules most often broken while composing:

- Every colour and font family lives in the token layer; components reference tokens. No pure `#fff` or `#000` in component styles.
- Name transitioned properties; animate `transform` and `opacity` only; add a `prefers-reduced-motion: reduce` block whenever anything moves.
- Every interactive element gets a visible `:focus-visible` ring, plus `:active` and disabled styles. Never remove an outline without a replacement.
- `overflow-x: clip` on `html` and `body`, never `hidden`; image grid tracks use `minmax(0, 1fr)`.
- No eyebrow line over a heading, no tracked-capital labels, no monospace labels, no middle-dot meta strings, no arrows glued to link labels, unless `DESIGN.md` declares that material (`anti-slop.md` section 4).
- No emoji icons, no drawn browser or phone chrome, no gradient text, no cards nested in cards.
- Copy names the real product, people and numbers, or a marked slot. Never invent them (`anti-slop.md` section 7).

## 5. Verify at runtime

Compile success is not visual verification. Follow the 4-layer verification order in [design-modules.md](design-modules.md) section 6: (1) document structure & contract gates (`python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>"`), (2) asset & token alignment (`--check-drift`), (3) multi-viewport layout & component states below, and (4) interaction & anti-AI-slop gates in section 6. A GPUI project has no browser page: follow the Verify section of [implementation-gpui.md](implementation-gpui.md) (section 9) in place of the browser steps below, then continue with section 6. Every other project does these checks in a running page:

1. Start the dev server or open the HTML file in a browser.
2. Take screenshots at a desktop width (about 1440px) and a mobile width (about 390px).
3. Compare with `DESIGN.md`: canvas and surface colors, primary action color, display and body fonts, radius, section spacing. When the entry ships a reference page (`assets/reference/<slug>/index.html` in the skill directory; `style:airy-glass`, `style:ink-paper`, `style:scandinavian`, and `style:native-glass` ship one), that page is the target picture. Open it at the same window size, put it beside the result, and compare layer by layer. The reference page shows the default colourway and placeholder content, so compare material and structure, not hue or copy. The airy-glass page carries the light group and the dark group: it follows the system appearance, and its 外观 control switches by hand. Compare the result with it once in each group (and include OLED Pure Black for `style:native-glass`).
4. Tab through the page: every control receives a visible focus indicator.
5. Check contrast for text on each surface used.
6. Check one hover, one disabled, and one error state.
7. Exercise the selected [craft-polish.md](craft-polish.md) scenarios: interruption/cancel, focus continuity, keyboard/touch, reduced motion, fallback and dynamic updates where applicable. Check 320px overflow and long content. Record a result or an unverified reason for each selected check; normal streamed-text growth is allowed.

If you cannot run the page, report each check above that did not run. Do not report the UI as verified.

## 6. Anti-slop check

Run after section 5, on the page files and the stylesheet they load:

```bash
node "<skill-dir>/scripts/slop_check.mjs" <page-or-src-dir> [--scope page|component|app]
```

The script finds `DESIGN.md` by walking up from the first path; pass `--design <path>` to override. Exit 0 means no open FAIL or REFLEX. Exit 2 means bad input, or that the paths hold no file the script reads (`.css`, `.html`, `.jsx`, `.tsx`, `.vue`, `.svelte`, `.astro`, `tailwind.config.*`); the mechanical gates did not run, and that is not a pass.

1. Fix every FAIL and rerun until the count is 0. Floor findings cannot be waived.
2. Resolve every REFLEX: fix it, or add one line under `## Anti-slop Waivers` in `DESIGN.md` with evidence and a reason about this page (`anti-slop.md` section 5). A rejected waiver shows up as a NOTE; the finding stays open.
3. Walk the judged checklist in `anti-slop.md` section 6 against the screenshots from section 5. Fix what fails.
4. Run the fresh-context review in `review-prompt.md`. On `fix`, apply the fixes and repeat from step 1; on `rebuild`, return to section 4.

WARN lines are worth a look but do not block. When `DESIGN.md` still has open `omitted` entries or `status: seed` / `draft`, `slop_check.mjs` also prints non-blocking `NOTE` lines (`design-omitted`, `design-status`). Before promoting `status` to `verified` for final delivery, resolve open `omitted` items and run `python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>" --check-drift --strict`. The mechanical gates do not run in three cases: Node 20 or later is not available, the script exits 2 with `no scannable files` (such as a Rust-only GPUI or pure Rust NSH source directory), or the target is non-Web native NSH TSX (which contains `.tsx` files and must explicitly skip Web `slop_check.mjs`, running `slop_check.mjs` only on explicit Web HTML/CSS build outputs; see [implementation-nsh.md](implementation-nsh.md)). In every skipped case, write in the report that the mechanical gates did not run and why, then walk applicable gates in `anti-slop.md` section 3 by hand (paired with `nsh check/build/test` on NSH targets). Native desktop targets use the native-window variant in `review-prompt.md`.

## 7. Final report

Give: the entry id, customizations made to `DESIGN.md`, files changed, token layer location, verification results with screenshot paths, the `slop_check` summary line and any waivers, the review verdict (marked `自检，非独立复核` when no subagent ran it), and open gaps.
