# Implement UI from DESIGN.md

Implement from the project’s `DESIGN.md`. Follow **Spec-First**: update the contract and affected mounted `@design/<mod>.md` before code. Promote `status` only as `omitted` items close and verification passes (see [design-modules.md](design-modules.md)).

### Task checks

Check what the requested control must let the user do before choosing its form.

- For a **selector**, let users choose the named object directly by keyboard. Show its distinguishing fields alongside it. A derived readout alone cannot replace a choice.
- For **archive from detail**, specify both outcomes before code. On ordinary return, keep the record visibly selected after focus moves. After removal, preserve the project's selection policy in the contract, including any requirement to clear selection. Announce why the item disappeared. Focus the next surviving filtered row in place or the preceding one if last. Keep focus fully visible. An empty list needs a recovery target. Offer Undo only with real restoration support and never move focus to it automatically. Test both paths from a scrolled row even when a summary opens the same detail. Record the focused ID before pressing Tab.
- For a **reading or booking page**, record initial bounds before interaction (44b). In your reply use the [six checks in §7](#7-final-report), including reasons for inapplicable gates. See [Web tasks](#web-tasks).

## Apply a seed palette to a project

Use the existing package lock and token conventions. The [component baseline](../assets/upstream-versions.json) records separate Tailwind v3 and v4 lines, the shadcn CLI and its theming documentation. A tooling update alone gives no reason to rewrite an existing theme. For a requested migration, preserve the old lock and CSS entry point, check generated tokens and interaction states in both modes, and restore both on regression.

Only an explicit request to **apply** the colours authorizes edits. For generation, comparison, preview or audit, leave the project unchanged. For a colour-only change follow this gate, section 1, the applicable token mapping and verification; do not rebuild the page.

1. **Verify before any project write**, even `init`. Run `python "<skill-dir>/scripts/design_catalog.py" palette --seed "#0D9488" --format json` with the requested original HEX. Require exit 0 and use the fresh JSON as the reference. For a supplied report, reject duplicate JSON keys and compare the complete parsed values and types with that export, including `kind: seed`, `schema_version`, `seed`, `notes` and `adjustments`. Never trust an empty failures list or silently substitute a different report.
2. Check **both** `colors` + `contrast` (light) and `dark.colors` + `dark.contrast`, even for a light-only product. Per mode require the same 30 roles and exact row set as the export, keyed once by `(mode, state, fg_role, bg_role)`: 39 required `pass`, 3 decorative `report_only` with `min: null`. Match each `fg` and `bg` to that mode’s final role values and check the threshold, unrounded sRGB contrast and status. A missing mode, missing or duplicate row, failure, unverified result, stale value or contradiction stops the change. Name the mismatch and request a fresh export.
3. **Show the change first**: original seed; per affected mode and role list existing → final value, where it differs from the seed and why, and the consuming token/component/state. List Keep items: other roles (even identical HEX), assets, layout, behaviour, component API, dependencies, mode coverage, default and override rules. A Colourway Dial owns its groups: never patch those values or route a seed through `apply`. Offer the existing dial choices ([design-md-format.md](design-md-format.md) §4; `ink-paper` and `air-bloom` are curated-only). To leave the style, show conflicts and wait for explicit replacement approval before using the backed-up replacement flow. No approval, no `--force` or edits.
4. **Contract first**. Record a restorable baseline. Patch only affected roles and usage rules in place. Without a contract use `init --mode capture` for existing UI or `init --mode scratch` for a new one; reconcile captured gaps, not just the fallback values. Keep existing names, e.g. `colors.primary` and `colors.primary-dark` can hold light and dark `accent-fill`. Keep the raw seed and adjustment reasons in the contract, not a parallel runtime palette. A light-only request uses light values only; dark remains reference material.
5. Run `python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>"` and resolve errors and affected warnings **before** syncing the one token layer and existing component variants. Update by mode and role, never by literal or append; a repeat must leave the same declarations. Run `validate --root "<project-root>" --check-drift` after sync and verify the rendered result below. On failure stop, name the incomplete step, affected paths and how to restore just these edits from the baseline or backup. Do not claim application succeeded.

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

### Seed roles in the existing theme

Use the same verified mode table for each stack. Map only roles the project uses. The Web names below follow [shadcn’s foreground pairs](https://ui.shadcn.com/docs/theming#token-convention); plain CSS can keep its existing `--color-*` names.

| Seed roles | Use and destination |
| --- | --- |
| `canvas`, `surface`, `surface-raised` | Page `background`, card `card`, overlay `popover`. Pair `ink` with each via `foreground`, `card-foreground`, `popover-foreground`. |
| `muted`, `control-edge`, `focus`, `border-subtle` | Secondary text `muted-foreground` (not the `muted` fill), required input edge `input`, focus `ring`, decorative `border` respectively. Check whether `input` also paints a field fill. |
| `accent-fill` + `on-accent` | Main action `primary` + `primary-foreground`. Use `accent-hover` and `accent-pressed` for its states with the same label. Do not pour the seed into shadcn `accent`. |
| `accent-wash` + `accent-text` | Selected surface and label, e.g. `accent` + `accent-foreground` if used that way. Keep a checkmark or other non-colour cue. |
| `success`, `warning`, `danger`, `info` families | For each `X`, pair `X-fill` with `on-X` on solid actions, `X-wash` with `X-text` on tinted notices. A solid destructive button and inline error text may need different tokens. Keep chart series independent; distinguish actions and risks by wording or shape as well as colour. |

Keep the existing selectors, preference owner and switch. Do not install a kit, run a framework scaffold, remove configuration, add storage or introduce another theme controller. If the stack is absent, give only the applicable mapping and report the missing runtime.

**Web** (last verified: 2026-12-26 against the linked Tailwind v4 and shadcn docs):

- Plain CSS: update the default, OS branch and explicit overrides in place. For example, `@media (prefers-color-scheme: dark)` can target `:root:not([data-theme=light])` while `:root[data-theme=dark]` works outside that query. The seed CSS export is a value reference, not a second stylesheet to cascade over the app.
- Tailwind v4: use [inline references](https://tailwindcss.com/docs/theme#referencing-other-variables), e.g. `@theme inline { --color-primary: var(--primary); --color-primary-foreground: var(--primary-foreground); }` for `bg-primary text-primary-foreground`. Match the [dark variant](https://tailwindcss.com/docs/dark-mode) to the **resolved** mode, e.g. `@custom-variant dark (&:where(.dark, .dark *));` or `@custom-variant dark (&:where([data-theme=dark], [data-theme=dark] *));`, not both. A preference of `system` is not itself a resolved dark selector. Keep media-only projects media-only.
- Trace through aliases to the consumer. Reference a complete HEX, `oklch(...)` or `hsl(...)` with `var(--primary)` directly. For bare HSL channels preserve the existing channel syntax and wrap **once**, e.g. `hsl(var(--primary))`; verify conversion against the final sRGB. Never point `--color-primary` back to itself, directly or through an alias.

## 2. Build the token layer

1. Map every frontmatter token to one variable. Keep the role name: `colors.surface-card` → `--color-surface-card`. For two-layer 4px spacing roles and default hallmark `theme:*` `--space-*` fallbacks inside this single token layer, see [spacing-gestalt.md](spacing-gestalt.md).
2. For brand `legacy` entries, copy values from the color and typography sections into the same structure. For `scene:*`, do not look for "2. Color Palette & Roles". `scene:bi` keeps color, type, spacing, and radius in the 「视觉设计系统」 tables; build the token layer from that table.
3. Load fonts: use an open font that the entry names as a substitute, or a system stack. Do not download or embed a licensed brand font (see `brand-boundary.md`). Follow [typography-system.md](typography-system.md) for density-calibrated **Modular Type Scale**, `<= 200 KB` initial Web font transfer (`WOFF2`, `preload`, `font-display: swap`, `unicode-range`), and modern CSS typography hygiene.
4. Add `prefers-reduced-motion` handling and a `:focus-visible` style in the same global file.
5. Check the contrast of each text/background pair that the entry's components use before you build components. Upstream pairs can fail WCAG AA: in `brand:claude`, white text on `primary` (#cc785c) is 3.28:1, below 4.5:1 for 14px button text. When a pair fails, change the token in `DESIGN.md` (for example, a darker button background or a larger, bolder label), record the change in `Known Gaps`, and then update the token layer.
6. Verify **Token Drift** right after writing the token layer: run `python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>" --check-drift` (use `py -3` on Windows when `python` is unavailable). Report directly matched variables separately from mappings proved at runtime. Exit 0 can include warnings; silence does not verify `:not(...)`, unquoted attributes, nested aliases or compiled utilities. Keep the actual selectors.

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

- Before creating a page, check the [first screen](routing.md#first-screen) decision in the user-visible reply. If absent, explain the order, one alternative’s cost and what carries over to a neighbouring task now.
- Point to the existing clause for the new interaction or add it to the working contract first. Colour and layout rules alone do not specify how an action works. Confirm the action and its result from the initial viewport.
- Follow the entry's Layout, Do's and Don'ts, and Responsive Behavior sections, and keep nested proximity and container-padding hierarchy consistent with [spacing-gestalt.md](spacing-gestalt.md). Rhythm rules (for example, alternating light and dark bands) are part of the design.
- For `scene:bi`, the page follows the four information-architecture layers, the chart section, the table section, the accessibility section, and the delivery order in section 12. The opening 「角色与设计目标」 note is part of the design source. It is not a second skill workflow; keep following this file and `SKILL.md`. Component states still come from `design-system-core.md`.
- For a workbench, [choose what to compare or trace](information-hierarchy.md#workbench-decisions) before composing the view. Test the return from detail as well as the first decision.
- For B-end workbenches, dashboards, and dense product views (including `scene:bi` builds without editing the catalog file), apply [information-hierarchy.md](information-hierarchy.md) for **Surface Tier** (`canvas` → `card` → `inset`), **Focal Budget**, **Metric Context**, **Explanation Chain**, row templates, and reference-faint / current-solid charts.
- When the view includes a desktop or Web workbench sidebar or translucent navigation rail, apply [sidebar-architecture.md](sidebar-architecture.md) for four-zone **Workbench Sidebar Anatomy**, **Ballast Widget** discipline, **Badge-Count Decoupling**, and translucent sidebar regimes.
- For responsive type scales (**Fluid Convergence Guard**), Measure × Leading × Size coupling, narrow-slot overflow order, and mixed CJK/Latin **Orphan-Unit Binding** (`390px` → `320px`), follow [typography-system.md](typography-system.md).
- Use real or clearly marked placeholder content. Do not invent customers, metrics, or testimonials.
- Follow the imagery rules. Omit missing images or mark a slot of the right aspect ratio if placement matters. Never draw a fake product or browser to suggest proof.
- When the request covers several pages, verify the main page's first screen first. Carry over brand cues such as type scale, colour roles, voice and column limits. Choose the order again for each task. Wait for approval only if requested.
- For host UI work, a 3D canvas, video, code animation or illustration is content. House and Reflex judgments apply to surrounding UI. Floor gates still apply to the embed element. Keep internals outside the host edit (`references/restyle.md`). Handle an explicit artwork change separately under [visual effects](effects.md).

### Web tasks

Before coding, add only the new page's necessary behaviour to the working
contract. Keep existing clauses, source materials and unrelated pages intact.
For a legacy contract without machine-readable tokens, compare the rendered
styles with the original rules and stylesheet even when drift checks are quiet.

- **Workbench with detail.** Before coding, [plan the return](information-hierarchy.md#workbench-decisions).
  Store the selected ID, filter and row offset when opening a record.
  Follow the [detail return and archive rules](#task-checks)
  above. Check the focus target in filtered order separately from selection.
  Test from a scrolled row on desktop and narrow screens. Log the pane,
  settled offsets, complete visible IDs and actions at the start and after
  scrolling. Verify the keyboard target after both return and removal.
- **Look up or read.** Start with usable entries and their lookup control.
  Keep tools beside the instructions they serve. Let readers browse without
  querying. Test a distinctive term, no matches and clearing back to the
  original order. Skip a sales pitch, signup or conversion button unless it
  serves the task. Zero filled primaries can be right.
- **Book.** Let visitors identify the offering, terms and next action before
  scrolling. Keep timing, cost and any preview limits available while they
  change quantity. Try both limits and an invalid choice. Check for missing
  terms before writing the view. If the fee is unknown, mark it pending
  beside the known terms before the first action, even in a local preview.
  Ask instead if a firm price is essential. Never imply that omission means
  free. A local preview can demonstrate selection without submitting
  anything. Disclose that boundary and never report a transaction.

On a fresh load with fonts ready, record the viewport, zero scroll offset
and entire control bounds before focus or click can scroll it into view.
Start with an empty query or closed panel. Check [44b](anti-slop.md) at
1280 × 800, then exercise the action and verify its result. Repeat at the
narrow widths in §5 with the keyboard. Report initial visibility separately
from successful operation.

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
2. Use the sequence under [Rendered evidence](#rendered-evidence). Take screenshots at a desktop width (about 1440px) and a mobile width (about 390px).
3. Compare with `DESIGN.md`: canvas and surface colors, primary action color, display and body fonts, radius, section spacing. When the entry ships a reference page (`assets/reference/<slug>/index.html` in the skill directory; `style:airy-glass`, `style:ink-paper`, `style:scandinavian`, and `style:native-glass` ship one), that page is the target picture. Open it at the same window size, put it beside the result, and compare layer by layer. The reference page shows the default colourway and placeholder content, so compare material and structure, not hue or copy. The airy-glass page carries the light group and the dark group: it follows the system appearance, and its 外观 control switches by hand. Compare the result with it once in each group (and include OLED Pure Black for `style:native-glass`).
4. Tab through the page: every control receives a visible focus indicator.
5. Check contrast for text on each surface used.
6. Check one hover, one disabled, and one error state.
7. Exercise the selected [craft-polish.md](craft-polish.md) scenarios: interruption/cancel, focus continuity, keyboard/touch, reduced motion, fallback and dynamic updates where applicable. Check 320px overflow and long content. Record a result or an unverified reason for each selected check; normal streamed-text growth is allowed.

If you cannot run the page, report each check above that did not run. Do not report the UI as verified.

### Rendered evidence

For runnable Web work start at 1280 × 800 with fonts ready and scroll at zero. Measure the task entry and complete records before focus, clicks or scrolling. Take desktop (about 1440px) and narrow (about 390px) captures, then check 320px overflow, including clipped descendants. Add a tablet check for a layout switch, a risk at intermediate widths or a user request. Record the trigger and actual width, preferably on both sides of the affected breakpoint. A rail that stacks at 800px warrants 800 and 801px. A single fluid reading column with no intermediate risk or request can skip tablet. State why.

Keep evidence outside the project. For each row record **location · input or state · observation and evidence · judgement · reason to keep or smallest correction · retest**. Separate measurements from judgement. Mark **N/A** with the reason, or **unverified** with the missing check. Identify the first task problem and a feature worth keeping. A no-change conclusion is valid. Use [like-role comparisons](spacing-gestalt.md#compare-like-roles) for structure.

| Check | What to examine |
| --- | --- |
| Corners | Same-role shape, inset edges and the selected variant. |
| Spacing | Group gaps, adjacent records and clearance around text and focus. |
| Alignment | Visible baselines, menu guides, icons and number columns. |
| Emphasis | First object, next action and what reads second. |
| Decoration | Inspect the strongest frame, then disable enhancement and locate focus and state again. |
| Density | First control bounds, complete records by ID, scroll cost and source of claims. |
| Colour | Measure the least favourable surface and check state cues without hue. |
| Responsive layout | Test wrapping, clipping, reach and return across widths. |
| Product identity | Trace distinctive choices to the brief, real content and the action they support. |

Try the next step and return. For an authorized repair repeat both with matched data, state, scroll, theme, viewport and input. Save paired captures. For Audit leave the entire input tree untouched. A screenshot supports visible observations only. Use target dimensions for static artwork and real windows for native work.

### Seed application checks

- Exercise OS light and dark with system default, then OS dark + manual light and OS light + manual dark wherever supported. Record OS, choice, resolved selector, icon, `color-scheme` and screenshots. A stale explicit branch can pass static checks even when only the media branch changed.
- At the button, input and alert compare contract → matched rule and computed foreground, background, border and ring → actual paint on the adjacent surface. For utilities record the version, source variables, build and loaded CSS artifact. Tab through controls, hover and press, and check selection. A `/80` hover fill or `/30` ring is not the exported opaque pair. Check responsive `:active` opacity too: it can fade both label and fill while computed colours still match. Measure the composite including ancestor effects. If it fails, correct the affected variant with the verified solid fill or opaque offset ring and retest.
- Judge unrounded contrast (ordinary text ≥4.5:1, evidenced large text ≥3:1; required boundaries and focus ≥3:1 against actual neighbours). Keep a readable bright yellow button with dark text even if the fill alone is below 3:1 against the page. If the control needs an edge to be recognizable, verify that edge separately; offset focus onto a tested surface. Never infer a native backdrop, OLED, reduced-transparency, high-contrast or opaque fallback result from the seed table. Preserve those paths; record source evidence and actual device checks separately.

## 6. Anti-slop check

Run after section 5, on the page files and the stylesheet they load:

```bash
node "<skill-dir>/scripts/slop_check.mjs" <page-or-src-dir> [--scope page|component|app]
```

The script finds `DESIGN.md` by walking up from the first path; pass `--design <path>` to override. Exit 0 means no open FAIL or REFLEX. Exit 2 means bad input, or that the paths hold no file the script reads (`.css`, `.html`, `.jsx`, `.tsx`, `.vue`, `.svelte`, `.astro`, `tailwind.config.*`); the mechanical gates did not run, and that is not a pass.

Apply the steps below only to authorized changes. Preserve the approved structure and Keep items. For any finding outside the original authorization, report the unresolved blocker and stop that edit. With missing evidence, request the specific observation and withhold clearance. A review never expands permission.

1. Fix in-scope FAIL findings and rerun. An open FAIL blocks delivery. Floor findings cannot be waived.
2. Resolve every REFLEX: fix it, or add one line under `## Anti-slop Waivers` in `DESIGN.md` with evidence and a reason about this page (`anti-slop.md` section 5). A rejected waiver shows up as a NOTE; the finding stays open.
3. Walk the judged checklist in `anti-slop.md` section 6 against the screenshots from section 5. Fix what fails.
4. Run the fresh-context review in `review-prompt.md`. For `fix`, repeat from step 1 after the authorized repair. For `rebuild`, return to section 4 only if the original brief permits a new composition. Stop after three review rounds and record what remains.

WARN lines are worth a look but do not block. When `DESIGN.md` still has open `omitted` entries or `status: seed` / `draft`, `slop_check.mjs` also prints non-blocking `NOTE` lines (`design-omitted`, `design-status`). Before promoting `status` to `verified` for final delivery, resolve open `omitted` items and run `python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>" --check-drift --strict`. The mechanical gates do not run in three cases: Node 20 or later is not available, the script exits 2 with `no scannable files` (such as a Rust-only GPUI or pure Rust NSH source directory), or the target is non-Web native NSH TSX (which contains `.tsx` files and must explicitly skip Web `slop_check.mjs`, running `slop_check.mjs` only on explicit Web HTML/CSS build outputs; see [implementation-nsh.md](implementation-nsh.md)). In every skipped case, write in the report that the mechanical gates did not run and why, then walk applicable gates in `anti-slop.md` section 3 by hand (paired with `nsh check/build/test` on NSH targets). Native desktop targets use the native-window variant in `review-prompt.md`.

## 7. Final report

Report the entry ID or original seed and role changes, Keep list, edits to `DESIGN.md`, changed files, token layer location, verification results with screenshot paths, the `slop_check` summary and waivers, the review verdict (marked `自检，非独立复核` when no subagent ran it) and open gaps.

For a reading or booking build, report the [task checks](#task-checks) in the user's language. Finish with one short line per ID below. Fill each line with an observed result, “N/A” plus a reason, or “unverified” plus the missing check. A generic pass omits the evidence.

- **8** — first decision and cost of changing the order
- **44b** — initial viewport, scroll position and full control bounds before activation
- **46a** — source of the displayed facts
- **58** — effect of promotional copy
- **70** — feedback after acting and limits on completion
- **F4** — filled primary controls in the same state
