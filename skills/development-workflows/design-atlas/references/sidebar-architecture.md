# Workbench Sidebar Architecture & Translucent Rail Adaptation

Use this on-demand reference when designing, building, restyling, or auditing desktop or Web workbench sidebars and translucent/frosted navigation rails. Run this pass **after** **Spacing-First Triage** in [spacing-gestalt.md](spacing-gestalt.md) and **Information Hierarchy** in [information-hierarchy.md](information-hierarchy.md), and **before** colour, shadow, or micro-interaction tuning. For native desktop chrome and OS backdrop capability matrices, pair it with [desktop-shell-settings.md](desktop-shell-settings.md) and [desktop-materials.md](desktop-materials.md).

> All CLI examples below use `<skill-dir>` as a placeholder for the literal skill directory announced when `design-atlas` loads. On Windows, substitute `py -3` if `python` is unavailable.

## Sidebar geometry

Collapse the rail over real content. Locate the first obscured cell, displaced tool or lost selection. Keep the project's routes, order, visual language, four zone roles and badge arithmetic below. Reuse the existing identity once. Never fill a gap with invented destinations or repeat the brand in a drawer.

| Content and symptom | Smallest change and invariant | When to skip |
| --- | --- | --- |
| A table needs its first column visible while browsing. | Split peers on one plane. Hide labels toward the divider, keep each icon centre fixed and let columns use the released space. | A spatial editor would move the point under the pointer. |
| A canvas must keep the mark under the tool. | Float the rail above an unchanged viewport. Fold it toward its own edge. Keep pan, zoom and the target's screen coordinates fixed. | If that covers required edge controls, reserve a permanent tool strip or offer an explicit hide action. |
| List and detail share a workspace and the page owns the selection. | Inset the detail page in the shell. Retract the list behind its edge, keeping the page frame, selected ID and reading anchor still. | When both lists must remain visible for comparison, use a split. A short standalone page can stay single-column. |

Test in solid colour first. Geometry requires no material. Use [desktop shell](desktop-shell-settings.md) for native chrome and [materials](desktop-materials.md) only for a separate surface decision.

## Docked and overlay themes

For a panel that changes colour, loses selection contrast or opens a mismatched menu, answer in the user's task order. Name the actual controls and what happens on each Escape. Keep the existing geometry, commands and selected item.

1. **Docked.** Inherit the host window's current theme. A readable Settings rail beside its detail pane needs no change. Stop there if it never covers content.
2. **Over content.** Check what now sits behind the selected row. A video can cut from night to glare. A scan can put paper, ink and a stamp under one note. Compare the same selection on those backgrounds. Strengthen only the panel's **Surface Wash** first. Keep text, icons and the focus ring at full strength. If needed, pick a matching light or dark role set for this overlay alone. Use a solid local surface if contrast cannot be guaranteed. Avoid per-frame theme flips and fixed player colours, dimensions or alpha.
3. **Open the menu.** The trigger owns its theme even if the menu paints at the window root. Resolve foreground, selection, hover and focus from the trigger's current scope on the menu's **own opaque fill** (`alpha == 1.0`). Never inherit panel transparency. With the menu still open, switch light/dark and toggle Reduce Transparency. Reapply the [material decision](desktop-materials.md#material-decision) to the host, recompute the panel over its actual content, then refresh the open menu from that panel. System restrictions win at every step. Keep focus and selection, not stale colours.
4. **Dismiss the menu.** Consume the first Escape at the top menu and focus its button in the panel. Leave the panel open.
5. **Return to the host.** The next Escape closes the overlay and focuses the visible, enabled host opener or its equivalent. On close or redock, discard the local scope. A docked panel and any surviving menu resolve against the host again. Check that the override never reached adjacent regions, another window or saved appearance preferences.

**Replay (DA12, DA15).** On the native target test light and dark themes, opposing wallpapers and busy light/dark content. Repeat with transparency forced off everywhere and after rechecking that restoration is allowed. At each stage select text and a row, hover a menu item and move keyboard focus independently. Check the worst final composites, including selection fills: body, secondary and selected text `>= 4.5:1`, focus against adjacent colours and essential control edges `>= 3:1`. Describe the checks in the answer. Mark native results **未验证** without a run.

## Narrow navigation

1. Measure the smallest usable main task with real labels, zoom and essential actions. Subtract primary navigation, insets and dividers from available width. Dock a requested second pane only if the remainder fits **both** its usable width and the task minimum. Otherwise auto-collapse and expose a named opener. Overlay on demand or use an existing full-page route when even a drawer will not fit. Keep the Settings contract in §4.
2. Store only explicit show/hide choices in the existing workspace preferences. Derive temporary layout from available space. Resizing and dismissing an overlay never write the choice or push history. Resolve it before first paint, keep the same content mounted and cancel obsolete transitions. Reduced motion switches immediately with identical state and focus.
3. Separate global navigation, page list and local outline. Let the outline scroll independently, mark the current section and reveal it without scrolling the article. Offset headings for fixed bars. Link onward at the end. Keep object ID, section plus offset and focus target per history entry. Restore after reflow on Back or reload. Honour a fresh deep link. Skip an outline for a short page.
4. Keep full accessible names on icons and clipped single-line labels. Reveal long names on focus and touch. Mirror inline edges for RTL, preserving logical order. For a modal drawer, [contain focus and support Escape](craft-polish.md#choose-an-overlay-by-its-content-and-task). Dismiss to the opener or its visible equivalent. A deliberate navigation moves focus to the destination heading. If a focused pane disappears, focus its opener.
5. Keep a visible tap target and pressed feedback. Reserve the toolbar and safe areas around drawers, bottom navigation and the final action. On mobile Web test dynamic viewport changes, keyboard, rotation and fast or slow scrolling. Check PWA launch and system bar behaviour only for a relevant mobile Web host. Do not introduce an app for this fix. In a WebView verify host insets too. In native shells use host focus, safe areas and window bounds.

**Replay** · Start mid-page. Hide the second pane, narrow, open, press Esc, widen and reload. Repeat with an explicit show choice. Compare the same object, heading offset, focus and fixed geometry throughout. Toggle ten times while watching for a flash or stale final state. Repeat with touch, long names, RTL and reduced motion. Check deep link, document end, Back and a single-column control. See [browser evidence](../reports/200.md).

## 1. Four-Zone Workbench Sidebar Anatomy

Structure every workbench sidebar as four explicit zones inside a full-height flex column (`height: 100%; display: flex; flex-direction: column;`) so the header and footer stay anchored while workspace context scrolls independently:

| Zone | Flex contract | Content & numerical anchor | Hard invariants |
| --- | --- | --- | --- |
| **Zone 1 — Fixed top identity & primary anchor** | `flex: 0 0 auto` | Workspace/app identity row plus **`0` or `1`** domain-tailored primary anchor (inverted solid CTA button, recessed quick-search input, or 3-segment view switcher). | Reading/lookup workbenches may legitimately carry `0` primary action buttons (consistent with `F4`). When `1` anchor is present, its fill, border, and visual weight MUST differ unambiguously from the active navigation row. |
| **Zone 2 — Compact primary navigation** | `flex: 0 0 auto` | `3–6` single-level primary destinations, `min-height: 36px–40px` (`>= 44px` on touch targets per `design-system-core.md`), single-line labels (`white-space: nowrap`, Gate `49a`), uniform icon set (`DA8`). | Share one left alignment rail (`16px–18px` icon column + `8px–12px` text start). Never wrap primary nav labels across two lines. |
| **Zone 3 — Independently scrollable workspace context** | `flex: 1 1 auto; min-height: 0; overflow-y: auto` | Projects, folders, saved views, channels, or filters grouped under calm section headers. | Dedicated vertical scroll container ensures `720–900px` laptop viewports never clip Zone 4. Shares the exact left icon/text alignment rail with Zone 2. Nested parent/child items MUST show a disclosure chevron (`14px–16px`) and a crisp `1px` vertical tree guide aligned to the parent icon centre. |
| **Zone 4 — Pinned bottom footer & Ballast Widget** | `flex: 0 0 auto` | Account/workspace switcher or utility triggers plus **`0` or `1`** **Ballast Widget** reporting one real runtime state. | Pinned below Zone 3 so scrolling never pushes utilities off-screen. Never fabricate a status card when no real runtime metric exists (Gate `46a`). |

### Section headers & Gate `64`/`67` non-conflict

- **Default section header rule**: Set sidebar group headers in the body face (`--font-body`), one step smaller (`12px–13px`), sentence case, zero extra letter-spacing, and `>= 4.5:1` secondary ink (`--color-ink-muted`), optionally paired with a single right-aligned micro-action (such as a `+` create icon with `aria-label`).
- **Gate `64`/`67` non-conflict**: Never default to `10–11px` uppercase wide-tracked monospace section headers. That styling directly triggers Gates `64` and `67` in [anti-slop.md](anti-slop.md) and belongs in **Never Copy** (Section 7); it is permissible only when the project's `DESIGN.md` explicitly declares monospace/uppercase material per `anti-slop.md` section 4.

```css
.sidebar {
  display: flex;
  flex-direction: column;
  height: 100%;
  min-width: 0;
}
.sidebar__header,
.sidebar__primary-nav,
.sidebar__footer {
  flex: 0 0 auto;
}
.sidebar__context {
  flex: 1 1 auto;
  min-height: 0;
  overflow-y: auto;
}
```

- **Do:** Give Zone 1 `0` primary CTA on a read-only log viewer or `1` inverted solid CTA on a creation workbench (distinct from the tinted/accented active nav row), share one left icon/text rail across Zones 2–3 with `1px` tree guides and chevrons on nested items, isolate scrolling to `.sidebar__context` (`min-height: 0; overflow-y: auto`), and use `12px–13px` sentence-case body-face section headers at `>= 4.5:1`.
- **Don't:** Render the top CTA and the active navigation row as identical dark-gray outlined boxes, let nested folders drift off the primary icon rail without chevrons or `1px` tree guides, scroll the entire sidebar so the footer clips at `720–900px` height, or set default section headers in `10–11px` uppercase tracked monospace (`64`/`67`).

## 2. Sparse Sidebar Elevation Rules (Zero Fabrication)

Early-stage or focused tools (for example the real desktop client `Selun`, carrying ~`20` interactive items) often look unfinished not because they lack features, but because hierarchy, rhythm, and real runtime anchoring are flat. Elevate a sparse sidebar through five structural adjustments instead of inventing filler:

1. **Break CTA vs. active-row collision**: Make the primary anchor (`1` at most, if the task needs one) a solid high-contrast surface or recessed search input, while the active navigation item uses a lighter tint or platform selection cue.
2. **Widen Gestalt spacing step-ups**: Enforce `intra-group (4px–8px) < sibling-group (16px–24px) < zone separation` per [spacing-gestalt.md](spacing-gestalt.md) so sparse groups read as deliberate clusters rather than an evenly spaced list.
3. **Lock one left alignment rail**: Align every leading icon (`16px–18px`) and label start vertically across primary nav, workspace items, and footer controls (`DA4` optical alignment, `DA8` uniform icon strokes).
4. **Surface at most `1` real Ballast Widget**: Anchor one compact status card above the footer displaying genuine live application state (such as local index progress, connected server/workspace, active model, or measured storage usage).
5. **Respect breathing room & Gate `46a`**: When no real runtime state exists, leave calm vertical whitespace (`flex: 1` above Zone 4) or place an explicit marked slot per Gate `46a` in [anti-slop.md](anti-slop.md) section 7. **Never fabricate fake telemetry, promotional upgrade banners, dummy counters, or synthetic workspace activity.**

- **Do:** Improve a sparse 12-item sidebar by separating the solid top CTA from the subtle active nav row, stepping sibling-group gaps to `20px–24px` (`intra-group 4px–8px`), aligning all icons to one rail, and surfacing `1` real local-sync **Ballast Widget** (or leaving clean breathing space when no real metric exists).
- **Don't:** Fill the lower half of a sparse sidebar with invented "Storage 74% used", fake team avatars, or unrequested upgrade banners (direct violation of Gate `46a`).

## 3. Badge-Count Decoupling & Cross-Region Closure

Keep passive inventory counts visually distinct from actionable attention signals (**Badge-Count Decoupling**):

| Signal class | Examples | Visual representation | Contrast & semantics |
| --- | --- | --- | --- |
| **Inventory totals** | Total events, total deals, total drawings, archived docs, folder item counts | Right-aligned plain borderless numerals (`font-variant-numeric: tabular-nums`, `12px`, `--color-ink-muted`, no pill background) | `>= 4.5:1` on painted rail background (Gate `40`); never competes with active states |
| **Actionable / alert badges** | Unread messages, overdue approvals, low-stock alerts, failed jobs, pending reviews | Filled rounded capsule pill (`border-radius: 999px`, `padding: 0 6px`, `min-width: 20px`, `tabular-nums`) | High-contrast paired on-color ink (`>= 4.5:1`, Gate `41`); risk/alert hue stays distinct from primary-action hue (`DA10`) |

- **Cross-region arithmetic closure**: Any aggregate count shown on a parent group, `"All"` inbox row, or summary badge MUST equal the sum of its visible child rows (or state its exact filter scope explicitly, e.g. `12 open / 48 total`; when live counts are not yet wired, render a visible `46a` marked slot instead of mismatched numbers).

- **Do:** Render `Deals` with right-aligned plain `tabular-nums` `128`, render `Needs Review` with a filled `999px` pill `3` using the alert token, and verify that `Inbox (5)` equals `Assigned (3) + Mentions (2)`.
- **Don't:** Wrap every folder's total item count in a saturated filled pill identical to unread error badges, or display `All Tasks 14` while its child categories sum to `9` with no filter explanation.

## 4. Three Translucent / Frosted Sidebar Regimes

Match the sidebar's translucent architecture to the active platform and material system instead of slapping `backdrop-filter` onto an opaque layout:

### Regime A — Native System Backdrop (`style:native-glass` Docked Pane)

- **Shell geometry**: Full-height docked pane over the host **System Backdrop** (Windows 11 Mica / Mica Alt / Acrylic, macOS `NSVisualEffectView` / `NSGlassEffectView`), keeping one single light or dark window polarity across the entire window. Keep the primary content canvas calm and high-opacity (`content-bg`), separated from the rail by a crisp `1px` hairline divider (`--color-divider`).
- **Coexistence with two-pane Settings (`desktop-shell-settings.md`)**: Two-pane Settings keeps its locked **`232px`** fixed rail width and collapses automatically at **`<= 760px`** into a **`52–56px`** icon-only rail (preserving `aria-label`, hover/focus tooltip, collapsed icon search trigger, and the **`3px`** left-edge joined accent selection pill).
- **General workbench docked sidebars**: Default rail width is **`232–264px`** with an explicitly declared collapse breakpoint. Desktop narrow windows default to **`<= 760px`** collapsing into a **`52–56px`** icon rail (preserving `aria-label`, tooltip, search trigger, and the `3px` left-edge joined accent pill); Web workbenches declare their collapse breakpoint or off-canvas drawer in `DESIGN.md`.
- **Testable examples across the breakpoint**:
  - At `960px` viewport width (`> 760px`): docked workbench rail renders expanded at `240px` (`232px` for two-pane Settings) with `18px` icons, single-line labels (`49a`), and a `1px` right hairline separating the calm `content-bg` pane (`0px` horizontal overflow).
  - At `720px` viewport width (`<= 760px`): rail collapses automatically to `52–56px` icon-only width; text labels hide visually while retaining `aria-label` and hover/focus tooltips, inline search collapses to a focusable icon trigger, and the active icon keeps its `3px` left-edge joined accent pill (`0px` horizontal overflow, Gate `34`).

- **Do:** Keep `style:native-glass` sidebars as single-polarity full-height docked panes (`232px` in two-pane Settings, `232–264px` in general workbenches) with a `1px` divider beside a calm `content-bg` pane, collapsing cleanly at `<= 760px` to `52–56px` icons with `aria-label`, tooltip, and the `3px` left-edge accent pill.
- **Don't:** Change two-pane Settings away from `232px` / `<= 760px`, let a `264px` sidebar squeeze content into horizontal scroll at `720px`, or drop `aria-label` and the `3px` selection indicator when collapsed.

### Regime B — Floating-Island Geometry vs. Platform Rendering Capabilities

Separate **floating-island layout geometry** from **platform rendering capabilities** so macOS native glass and opt-in **HyperGlass** never inherit each other's constraints:

- **Geometry contract (platform-agnostic)**: Suspended inset on all four edges with outer margin **`8–12px`** and outer radius **`16–20px`**. Inner selected rows and widgets follow `DA4` concentric corner radii (`inner-radius = outer-radius - gap`, e.g., `16px` island with `8px` inner padding -> `8px` row radius).
- **macOS 26+ native floating island**: Renders with AppKit **`NSGlassEffectView` (`hasShadow = false`)**, the asymmetric **Surface Wash** curve (`hg_surface`: light chrome floor `0.40`, dark chrome floor `0.12` per [desktop-materials.md](desktop-materials.md)), and **Liquid Control** styling. It does **not** require **Optical Lens** or the `Rest → Moving → Settling` stand-in state machine.
- **Opt-in HyperGlass rendering path only**: When opt-in **HyperGlass** is actively enabled on a supported host ([desktop-materials.md](desktop-materials.md) sections 3 & 5), pair the active item with an **Optical Lens** (row capsule radius clamped to `<= 14px`, `MAX_LENSES = 8`) and the **`140ms` / `70ms`** **`Rest` → `Moving` → `Settling`** scroll/resize stand-in phase machine, while preserving the **`0.40–0.70`** Windows/light chrome **Surface Wash** floor (or **`0.12`** macOS dark chrome floor). Under **`reduce_motion`** (`prefers-reduced-motion: reduce`, Windows `SPI_GETCLIENTAREAANIMATION == FALSE`, macOS `accessibilityDisplayShouldReduceMotion`), disable spring glide and the `70ms` settling cross-fade and snap directly to settled states.

- **Do:** Give a floating-island sidebar `8–12px` outer margin, `16–20px` outer radius, and `DA4` concentric inner radii; render macOS 26+ native islands with `NSGlassEffectView` (`hasShadow = false`) + asymmetric **Surface Wash** + **Liquid Control**, and scope **Optical Lens** (`<= 14px`) + `140ms`/`70ms` `Rest -> Moving -> Settling` stand-in transitions strictly to active opt-in **HyperGlass** (snapping immediately under `reduce_motion`).
- **Don't:** Mandate GPU **Optical Lens** shaders or the `140ms`/`70ms` stand-in phase machine on stock macOS 26+ `NSGlassEffectView` or non-HyperGlass web shells, or keep `70ms` cross-fades running when `reduce_motion` is active.

### Regime C — Web Synthesized Glass (`style:airy-glass`) & General CSS `backdrop-filter`

- **`style:airy-glass` (Synthesized Glass)**: The sidebar is one of **`>= 2`** non-blurred `.sheet` paper surfaces resting directly on the gradient + blob `.field`, with **`>= 16px`** gap between sheets and from the window edge. Never apply `backdrop-filter` blur to the sidebar `.sheet` body itself. Reserve blur (`blur(20px) saturate(1.15)`) strictly for sticky/floating `.overlay` layers with content scrolling underneath, capped at **`<= 6`** blurred overlays per viewport. Under `prefers-reduced-transparency: reduce` or `prefers-contrast: more`, use `backdrop-filter: none` and pre-compose `.sheet` and `.overlay` onto an opaque theme fill. The ordinary `sheet-solid` recipe (`0.96`) still transmits. Require final `alpha == 1.0`. (Inspect via `python "<skill-dir>/scripts/design_catalog.py" show style:airy-glass`; `assets/catalog/styles/airy-glass.md` stays byte-unchanged.)
- **General CSS `backdrop-filter` glass sidebars**: Apply the **Translucent Rail Wash** minimum opacity floor — **`0.76–0.84`** alpha in light mode and **`0.76–0.86`** alpha in dark mode — paired with `backdrop-filter: blur(20px–28px) saturate(130%–160%)` (for example `blur(24px) saturate(145%)`), and always include `@supports not (backdrop-filter: blur(1px))` plus `@media (prefers-reduced-transparency: reduce), (prefers-contrast: more)` fallbacks to opaque `Solid (alpha == 1.0)`.

```css
.rail-glass {
  background: var(--rail-wash-light); /* rgba(248, 250, 252, 0.80) within 0.76–0.84 */
  backdrop-filter: blur(24px) saturate(145%);
  border-inline-end: 1px solid var(--rail-hairline);
}
:root[data-theme="dark"] .rail-glass {
  background: var(--rail-wash-dark); /* rgba(24, 28, 34, 0.82) within 0.76–0.86 */
}
@supports not (backdrop-filter: blur(1px)) {
  .rail-glass {
    background: var(--rail-solid); /* alpha == 1.0 */
  }
}
@media (prefers-reduced-transparency: reduce), (prefers-contrast: more) {
  .rail-glass {
    background: var(--rail-solid); /* alpha == 1.0 */
    backdrop-filter: none;
  }
}
```

- **Do:** Keep `style:airy-glass` sidebars as unblurred `.sheet` papers (`>= 2` papers, `>= 16px` field gap, `<= 6` blurred overlays); for general CSS `backdrop-filter` sidebars, enforce **Translucent Rail Wash** (`0.76–0.84` light / `0.76–0.86` dark, `blur(20px–28px) saturate(130%–160%)`) with opaque fallbacks for reduced transparency and high contrast.
- **Don't:** Add `backdrop-filter` blur to `.sheet` in `style:airy-glass`, drop general CSS glass sidebar fills below `0.76` alpha over busy photography, or omit `prefers-reduced-transparency` and `prefers-contrast` solid fallbacks.

## 5. Five Translucent Failure Fixes & Unified Degradation Precedence

Every translucent or frosted sidebar MUST defend against five recurring failure modes:

| # | Failure mode | Mandatory fix & measurable anchor |
| --- | --- | --- |
| 1 | **Frosted soup** (nested semi-transparent boxes collapsing into muddy grey) | Cap internal surfaces at **`<= 2`** translucent layers total (the translucent rail base + at most `1` active selection pill or widget layer). Flatten multi-card stacks inside the sidebar into compact rows separated by `1px` translucent hairlines or one consolidated container. |
| 2 | **Selection pill camouflage & CTA collision** (dim warm-gray/charcoal pills vanishing over tinted wallpapers) | Keep Zone 1 primary CTA as an **opaque high-contrast solid anchor** (`alpha == 1.0`). Split active navigation selection by platform: **native desktop shells (`style:native-glass`)** ALWAYS retain the **`3px` left-edge joined accent selection pill** (including in the collapsed `52–56px` narrow-window icon rail), and when opt-in **HyperGlass** is enabled, **layer** the **Optical Lens** together with that `3px` accent pill; **Web translucent / CSS `backdrop-filter` sidebars** use an achromatic alpha wash plus a `1px` top specular inner highlight (`box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.28)` light / `rgba(255, 255, 255, 0.12)` dark). |
| 3 | **Sub-AA text & disappearing `1px` tree guides** | Measure all text (section headers, secondary metadata, timestamps, counts) against the **worst-case composited background** to meet WCAG 2.2 AA **`>= 4.5:1`** (Gate `40`). Boost `1px` tree guide lines and progress ring tracks to **`>= 0.20–0.28`** alpha, and keep input/switch boundaries on **`control-edge` (`>= 3.0:1`)**. |
| 4 | **Micro-chart, thumbnail & brand-mark bleed-through** | Place a local high-opacity or solid protective backing plate (**`alpha 0.85–1.0`**, e.g. `alpha 0.90` on translucent rails, rising to `alpha == 1.0` under opaque overrides) behind **Ballast Widget** micro-charts, thumbnails, and third-party brand marks. Simplify dense heatmaps or fine CAD wireframes into a single KPI with a clean trend line or solid-backed progress bar. |
| 5 | **Bipolar black/white split & broken degradation chain** | Keep one coherent light or dark window polarity across the docked sidebar and main content pane. For a panel covering the task, follow [docked and overlay themes](#docked-and-overlay-themes). Enforce the **unified two-tier degradation precedence** below aligned with [desktop-materials.md](desktop-materials.md) and **ADR-0005**. |

### Unified Two-Tier Degradation Precedence (Aligned with `desktop-materials.md` & `ADR-0005`)

1. **Tier 1 — protection.** Apply the [material decision](desktop-materials.md#material-decision) to the rail, content, popups and widgets together. Translate `prefers-contrast: more` and `prefers-reduced-transparency: reduce` as well as native flags. Test `Solid (alpha == 1.0)` over opposing wallpapers. Keep OLED `#000000` wherever the contrast palette permits.
2. **Tier 2 — isolated advanced failure.** On Windows 11 (`build >= 22621`), a HyperGlass capture failure or same-window `topmost = false` conflict (ADR-0005) may leave Mica only when permitted and working. Stop capture and hide its controls. A failed backing leaves Solid.

- **Do:** Limit translucent stacking to `<= 2` layers, pair native `3px` left-edge accent pills with **Optical Lens** when **HyperGlass** is active (or use achromatic wash + `inset 0 1px 0` on Web glass), hold worst-case text at `>= 4.5:1`, tree guides at `0.20–0.28` alpha, `control-edge` at `>= 3.0:1`, back micro-charts and thumbnails with `alpha 0.85–1.0` (e.g. `alpha 0.90` on glass, `alpha == 1.0` under opaque overrides), and follow Tier 1 (`Solid`) vs. Tier 2 (Win11 **HyperGlass** -> `Mica` -> `Solid`).
- **Don't:** Stack three translucent nested panels inside a frosted sidebar, replace the native `3px` left accent pill with a dim warm-gray pill that disappears over wallpaper, leave `1px` tree lines at `0.06` alpha, render tiny heatmaps directly over raw blur without a `0.85–1.0` backing plate, or drop to `Mica` when High Contrast, Reduce Transparency, or OLED `#000000` is active.

## 6. Domain-Optional Patterns (Opt-In Only)

These patterns recur in specific vertical tools but are **not** universal sidebar defaults; adopt them only when the domain task calls for them and record width/collapse contracts in `DESIGN.md`:

1. **Dual-rail dark chrome**: Outer narrow `48–56px` workspace/app switcher rail beside an inner `200–240px` context tree rail — appropriate for multi-workspace chat suites, IDEs, or multi-org asset tools, with explicit collapse order on narrow panes.
2. **Top `16:9` project cover thumbnail**: Appropriate for visual media, architecture, or property-management switchers when real project imagery exists (never fake stock images, Gate `76`/`80`; backed with `alpha 0.85–1.0` on translucent rails).
3. **Embedded mini month calendar**: Appropriate only for scheduling, booking, clinic, or calendar-led workbenches where date picking drives the main canvas.
4. **Live model / agent toggle list**: Appropriate only for AI/multi-model workbenches where toggling items changes active runtime routing (never decorative fake switches, Gates `46a`/`47c`).

- **Do:** Enable a `16:9` project cover only when real project media exists, or a mini month calendar only in a schedule-driven workbench, declaring total rail width and collapse behavior in `DESIGN.md`.
- **Don't:** Paste a dual-rail chrome, mini calendar, or decorative model-switch list into an ordinary CRUD admin sidebar where it serves no real user task.

## 7. Never Copy (Single-Designer Exhibition Anti-Patterns)

Presentation mockups designed by one author often carry showcase habits that break production usability or conflict with `design-atlas` gates. Never copy these as defaults:

- **`10–11px` uppercase wide-tracked monospace section headers**: Directly collides with Gates `64` and `67` in [anti-slop.md](anti-slop.md). Use body-face `12px–13px` sentence-case headers unless `DESIGN.md` explicitly declares monospace/uppercase material.
- **Bipolar black/white hard split inside one translucent glass window**: Pairing an opaque pitch-black sidebar beside a bright frosted light pane fractures window material unity.
- **Non-scrollable `1:3` tall exhibition canvases**: Over-tall showcase sidebars without independent Zone 3 scroll (`overflow-y: auto; min-height: 0`) clip Zone 4 on `720–900px` laptop screens.
- **Halftone dot showcase backdrops & right-edge hard-cropped artboards**: Exhibition presentation framing that does not exist in a real resizable application shell (`47a`/`47b`).
- **Unbacked placeholder avatars or broken portrait circles**: Missing avatars must use crisp initials or aspect-matched neutral placeholders (`68`/`76`).
- **Unbacked dense heatmaps or hairline CAD wireframes directly over translucent blur**: Bleed colour and lose legibility without an `0.85–1.0` protective backing plate or KPI simplification.

- **Do:** Keep operational sidebars inside real resizable window chrome with sentence-case body headers, consistent window polarity, independent Zone 3 scrolling, and `0.85–1.0` backed micro-visuals.
- **Don't:** Copy `10–11px` uppercase tracked monospace section headers (`64`/`67`), bipolar black/white splits in translucent windows, non-scrollable `1:3` mockups, halftone backdrops, right-edge cropped artboards, or unbacked micro-heatmaps.

## 8. Ownership Boundaries, Clean-Room Sources & Evidence Limits

### Ownership boundaries

- **[anti-slop.md](anti-slop.md)**: Sole owner of all gate IDs, tiers, waivers, and judged checklist items — registering `DA12` (`Reflex` / `J`, zero mechanical scanner, keeping `IMPLEMENTED` at `33` mechanical gates) while keeping existing owners untouched: Gate `4` (nested cards), Gate `40` (WCAG AA contrast), Gate `46a` (no fabricated metrics/slots), Gate `49a` (single-line nav/button labels), Gates `64`/`67` (mono and tracked-caps labels), `F4` (at most one filled primary button), `DA4` (concentric nested radii and optical icon alignment), `DA8` (uniform icon set drawing), `DA9` (Gestalt spacing), and `DA10` (**Focal Budget** and action-vs-risk separation).
- **[desktop-shell-settings.md](desktop-shell-settings.md)**: Sole owner of desktop window chrome metrics, two-pane Settings (`232px` rail, `<= 760px` collapse to `52–56px`, `980px` detail canvas, expander cards, live search), and the `3px` left-edge joined accent selection pill specification.
- **[desktop-materials.md](desktop-materials.md)**: Sole owner of cross-platform OS backdrop stratification (`ADR-0001`), opt-in **HyperGlass** architecture (`ADR-0002`), `gpui v0.3.0` `CreateTargetForHwnd(hwnd, false)` `topmost = false` conflict boundary (`ADR-0005`), **Optical Lens**, and **Liquid Control**.
- **[spacing-gestalt.md](spacing-gestalt.md)** & **[information-hierarchy.md](information-hierarchy.md)**: Remain sole owners of the **4px Spacing Scale**, **Gestalt Spacing Hierarchy** / **Spacing-First Triage**, **Surface Tier**, **Focal Budget**, **Metric Context**, and **Explanation Chain**.
- **`ADR-0008` & catalog invariance**: No new catalog entry is added; all `205` visible / `206` total catalog entries (including superseded `style:riso`, `style:airy-glass`, `style:native-glass`, `scene:bi`, and first-party overlays) remain byte-for-byte unchanged (inspect via `python "<skill-dir>/scripts/design_catalog.py" show style:native-glass` or `show style:airy-glass`; `py -3` on Windows). Borrowing named sidebar attributes stays in `design-atlas` under an `Adaptation Boundary`; faithful recreation of an entire sidebar screenshot routes to `image-to-ui-skill`.

### Clean-room sources & `qiaomu-meta` precedent ledger

- **Observation material (clean-room)**: Distilled from `@LawrenceW_Zen` posts (2026-12-18/19, including real desktop client `Selun` screenshot and developer notes) and cited `@dobroslav_dev` 10 vertical-tool Sidebar concept mockups (2026-12-18: `Quire`, `Voxwell`, `Splice`, `Roster`, `Pulse`, `Criterion`, `Accord`, `Parcel`, `Atrium`, `Tempo`). Used strictly as observation material with zero copied images, copy, code, or brand assets; original copyrights remain with their authors. Because all 10 concept mockups share a single designer, the `qiaomu-meta` generalization threshold was applied: recurring cross-domain mechanisms became rules, domain-specific widgets stay opt-in (Section 6), and personal exhibition habits (including `10–11px` tracked uppercase monospace headers conflicting with Gates `64`/`67`) stay in **Never Copy** (Section 7).
- **Precedent ledger (read-only checked 2026-12-20; `rating evidence unavailable`)**:
  - `github/awesome-copilot@macos-golden-gate-design` (repo 42.2K stars, MIT): adopted "sidebar is a Pane, not a Card", glass focused on navigation/command chrome with a calm content pane, non-pill default rows, and fake-container stripping; omitted macOS 27-specific API lock-in.
  - `dembrandt/dembrandt-skills@app-shell` (skills.sh 772 installs, MIT): adopted shell vs. content separation, collapsible sidebar, and footer ownership; omitted heavy multi-app enterprise navigation bar assumptions.
  - `MengTo/Skills@glass-dark-ui` (repo 10.6K stars, MIT): adopted dark-glass `inset 0 1px 0` top specular inner highlight; omitted exaggerated `24px` radii and pseudo-element purple-blue neon gradient strokes (conflicting with Gates `2a` / `29`).
  - `fengshao1227/ccg-workflow@liquid-glass` (repo 6.0K stars, MIT): rejected default blur on all cards, hover lift, and bounce spring curves (conflicting with `style:airy-glass`, [desktop-materials.md](desktop-materials.md), and Gates `11` / `12`).
  - `thedaviddias/ux-patterns-for-developers@sidebar` (skills.sh 34 installs, `NOASSERTION`): rejected outright due to unclear license; zero rules or prose adopted.
- **Evidence boundary (`missing evidence`)**: Static contract tests, link checks, waiver fixtures, and `evals.json` schema validation verify structural reachability, rule invariants, and registry parity only. Live model end-to-end generation comparisons and blind human aesthetic evaluations remain `missing evidence` until executed and recorded.
