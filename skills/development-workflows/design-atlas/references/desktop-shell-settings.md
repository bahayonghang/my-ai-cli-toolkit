# Desktop Shell & Two-Pane Settings Layout Reference

Read this file when building or reviewing desktop applications using `style:native-glass` (or any cross-stack desktop workbench over native materials across Web/Tauri, GPUI, or native AppKit/WinUI). Pair it with `references/desktop-materials.md` (cross-platform capability stratification and **HyperGlass** architecture) and `GLOSSARY.md` (shared terminology). For general four-zone **Workbench Sidebar Anatomy**, sparse-sidebar elevation, **Badge-Count Decoupling**, and translucent sidebar adaptation (coexisting with the fixed `232px` / `<= 760px` two-pane Settings rail below), see [sidebar-architecture.md](sidebar-architecture.md).

Clean-room attribution: desktop shell chrome metrics, joined left-edge selection indicators, two-pane Settings navigation, whole-row expander cards, closed-expander search jump-and-highlight, and **HyperGlass** appearance controls in this specification are synthesized clean-room from MIT-licensed `rustyfiles` desktop layout architecture and `design-atlas` first-party contracts (`ADR 0001`, `ADR 0002`). No text, code, shaders, or rules in this file come from AGPL-3.0 repositories or `NOASSERTION` third-party skill packages.

## 1. Window Chrome & Surface Layering

Native desktop glass derives visual hierarchy from neutral translucent **Surface Wash** steps and crisp `1 px` hairlines layered over the host **System Backdrop** (or opt-in **HyperGlass**), never from synthesized gradient blobs or heavy drop shadows.

### Surface Stack (Bottom to Top)

1. **Layer 0 — Active Material / Backing (`window-bg`)**:
   - Translucent mode: OS-owned **System Backdrop** (Windows 11 Mica, Mica Alt, Acrylic; Windows 10 main-window Acrylic; macOS 26+ `NSGlassEffectView` or macOS 13–15 `NSVisualEffectView`) or opt-in **HyperGlass** external composition layer.
   - Opaque fallback / inactive / OLED Pure Black (`theme = "black"`): solid `#F3F3F3` (Light), `#202020` (Dark), or `#000000` (OLED Pure Black), with all 17 canonical tokens resolved to `alpha == 1.0`.
2. **Layer 1 — Transparent Chrome Strips (`bar-bg`)**:
   - Title/tab strip, address/breadcrumb row, and command bar sit directly over the active material with a transparent fill or neutral `bar-bg` **Surface Wash** so foreground icons and labels maintain `>= 4.5:1` contrast.
3. **Layer 2 — Navigation Sidebar & Scrollable Canvas (`content-bg`)**:
   - The docked navigation rail can expose the window material while text and controls remain legible. The primary scrollable detail/content canvas uses `content-bg` bounded by a `1 px` `divider` or `border` hairline. If a panel covers content or its menu has the wrong colours, follow [docked and overlay themes](sidebar-architecture.md#docked-and-overlay-themes).
4. **Layer 3 — Tiles & Setting Cards (`tile-bg`, `card-bg`)**:
   - Home Quick Access tiles use `tile-bg`; `64 px` setting cards and expanders use `card-bg` with `1 px solid border`.
   - Interactive form boundaries (text inputs, unchecked checkboxes, radios, switch tracks) use `control-edge` (`>= 3.0:1`), kept strictly distinct from decorative `border` and `divider` hairlines.
5. **Layer 4 — Popups, Menus & Tooltips**:
   - Always paint menus, dropdowns, tooltips, and notifications opaque (`alpha == 1.0`) with a `1 px` border and no outer halo shadow on translucent windows (mandatory on Windows 10 `build < 22621`, High Contrast, Reduce Transparency, Linux, and OLED Pure Black).

### Chrome Strip Geometry

| Region | Standard Density | Compact Density | Notes |
| --- | --- | --- | --- |
| Transparent title / tab strip | `40 px` | `32 px` | Preserve a continuous drag region and native caption hit-test targets (Snap Layouts on Windows 11). |
| Address / breadcrumb row | `48 px` | `40 px` | Hosts back/forward/up controls, interactive path breadcrumbs, and scoped search input. |
| Command bar | `44 px` | `38 px` | Primary workspace actions; degrade progressively (full label -> compact label -> icon + tooltip -> overflow menu) by measured pane width. |
| Sidebar rail | `232 px` | `52 px`–`56 px` (collapsed) | Transparent over active material; collapses cleanly on narrow panes. |
| Content canvas | Flexible (`min-width: 0`) | Flexible (`min-width: 0`) | Scrolls vertically inside its pane; never triggers page-level horizontal scroll (`overflow-x: clip`). |

### Corner Radius Scale

- **Cards, expanders, tiles, and containers**: `8 px` (`--radius-card`)
- **Small controls, buttons, inputs, and navigation rows**: `6 px` (`--radius-control`)
- **Checkboxes and micro badges**: `4 px` (`--radius-check`)
- **Capsules, **Optical Lens** pills, and **Liquid Control** switches**: `999 px` (`--radius-pill`)

### 3 px Left-Edge Joined Accent Selection Pill

Every selected navigation row, sidebar entry, or selectable list row displays a `3 px` wide vertical accent pill flush along its inner left edge (`background: var(--color-accent)`):

- **Single selection**: `8 px` top outer inset and `8 px` bottom outer inset (`inset-block: 8px`), rounded capsule ends (`999 px`).
- **Contiguous multi-selection** (e.g., Shift-click range in file lists, Quick Access, or batch settings):
  - **First selected item**: `8 px` top outer inset, `1 px` bottom joined inset; top corners rounded, bottom corners flush (`2 px` or square join).
  - **Middle selected items**: `1 px` top joined inset, `1 px` bottom joined inset; square or `1 px` ends so adjacent rows read as one continuous rail.
  - **Last selected item**: `1 px` top joined inset, `8 px` bottom outer inset; bottom corners rounded.
- **Over HyperGlass**: pair the active navigation row with an **Optical Lens** — a clear, sharp refractive pill on the **HyperGlass** layer that glides smoothly along the Y axis via `transform: translateY(...)` when selection changes (never animating `top`/`height`, and jumping immediately when reduced motion is active).

## 2. Two-Pane Settings Architecture

Settings use a dedicated master-detail split layout that remains navigable across full desktop windows and narrow half-screen panes.

### Left Navigation Rail (`232 px`)

1. **Heading**: Top-level Settings title (`15 px`–`20 px`, `600` weight, `ink`) anchored at the top of the rail.
2. **Live Search Input**: Full-width text input (`control-edge` `>= 3.0:1`, `6 px` radius) directly beneath the heading. Typing filters settings in real time across every category and every closed expander without leaving the current pane.
3. **Categorized Icon List**: Vertical list of category buttons (`Home` / `General` / `Appearance` / `Navigation` / `Privacy` / `Advanced`), each pairing an `18 px` monochrome SVG icon with a sentence-case label, `6 px` radius, `hover` / `pressed` / `selection` states, and the `3 px` left-edge accent pill (plus **Optical Lens** when **HyperGlass** is active).

### Narrow-Pane Automatic Collapse

- When the Settings viewport width falls below the narrow-pane threshold (`<= 760 px`), the `232 px` left rail must collapse automatically into a compact icon-only strip (`52 px`–`56 px` wide):
  - Hide text labels visually while preserving accessible names (`aria-label` and visible tooltip on hover/focus).
  - Collapse the inline search input into an icon trigger that expands an anchored search popover or focuses the inline search bar on activation.
  - Retain the `3 px` left-edge accent pill on the active category icon.

### Right Detail Pane (`980 px` max-width)

- Scrolls independently inside the right column (`min-width: 0`) with content constrained to `max-width: 980px` so lines and setting rows stay scannable on ultrawide displays.
- **Breadcrumb Back-Row & Sub-Page Heading**:
  - When drilling into a nested sub-page (for example, opening **HyperGlass** tuning or custom theme folder details from Appearance), render a compact breadcrumb back-row (`< Category`, e.g., `< Appearance`) immediately above the sub-page heading (`24 px`, `600` weight, `display` face).
  - Clicking `< Category` or pressing `Alt+Left` / `Escape` returns cleanly to the parent category and restores focus to the launching row.

## 3. Setting Card, Expander & Live Search Grammar

### Standard Setting Card (`64 px` min-height)

- **Container**: `min-height: 64px`, `8 px` radius, `1 px solid var(--color-border)`, `background: var(--color-card-bg)`, horizontal padding `16 px`, vertical padding `12 px`.
- **Internal Structure (3 columns)**:
  1. **Leading Icon**: `18 px` (`18 × 18`) monochrome SVG icon (`stroke="currentColor"`, `stroke-width="1.5"`, `aria-hidden="true"`), vertically centred.
  2. **Label Stack**: primary setting title (`13 px`–`14 px`, `600` weight, `ink`) over secondary explanatory description (`12 px`, `400` weight, `muted`).
  3. **Trailing Control**: right-aligned **Liquid Control** switch, dropdown select, segmented button group, swatch row, slider, or secondary action button.
- **Responsive Wrapping (`< 120 px` remaining label width)**:
  - Whenever the remaining width available to the label stack would fall below `120 px` (due to a narrow pane, high UI scale, or a wide slider/swatch control), the trailing control must wrap cleanly onto its own row underneath the label stack, aligned with the text start (`padding-inline-start` matching the icon offset or full width on compact screens).
  - Never truncate a setting title down to 2–3 characters just to keep a single horizontal line.
- **No Nested Cards**: Keep one containment layer. Never place a rounded bordered card inside another card.

### Whole-Row Clickable Expander Card

- **Header Row**: Shares the `64 px` min-height card geometry and `18 px` leading icon + label stack. The **entire header row** is the interactive toggle target (`<button type="button" aria-expanded="true|false">`) with a trailing disclosure chevron (`16 px` SVG rotating `180deg` via `transform` only). If the header also carries a primary summary control (such as a master switch or dropdown), keep that control clickable without double-toggling the disclosure state.
- **Divider**: When expanded, separate the header from the child container with a `1 px solid var(--color-divider)` horizontal rule.
- **Indented Child Rows (`56 px` indent, `48 px` min-height)**:
  - Each child row sits inside the same outer card container (no nested card border), indented `56 px` from the card's left edge (`padding-inline-start: 56px`) to align cleanly beneath the header's label column.
  - Minimum height: `48 px` (`min-height: 48px`), separated from sibling child rows by `1 px solid var(--color-divider)`.
  - Child rows follow the same `< 120 px` remaining-label-width wrapping rule for trailing controls.

### Live Search Indexing Inside Closed Expanders

- **Index Coverage**: Every setting card, every child row inside closed expanders, and canonical config key names (`theme`, `backdrop`, `solid_cleartype`, `hg_frost`, `hg_freeze_behind`, etc.) must be indexed by the Settings search box.
- **Result Selection Flow**:
  1. Switch the right detail pane to the category owning the matched setting.
  2. If the matched row lives inside a collapsed expander, open that owning expander automatically (`aria-expanded="true"`).
  3. Scroll the matched row into the centre of the scrolling detail pane (`scrollIntoView({ block: "center" })`, respecting reduced motion).
  4. Apply a temporary accent highlight (`selection` fill + `2 px` `accent` ring) for ~`1.8 s` so the user's eye lands directly on the exact row, and announce the jump to assistive technologies via a polite live region.

## 4. Appearance Panel Schema & Canonical Config Keys

All desktop stacks sharing `style:native-glass` map their Appearance panel to one canonical configuration schema while stratifying visible options honestly per host OS (`ADR 0001`, `ADR 0002`). Never render non-functional placeholder sliders on platforms that cannot honour them.

| Group | Canonical Key | Control Type & Options | Conditional / Platform Rules |
| --- | --- | --- | --- |
| Theme mode | `theme` | Segmented / dropdown: `system`, `light`, `dark`, `black` (OLED Pure Black) | `black` forces all 17 tokens to `alpha == 1.0`. Preserve `window-bg: #000000` where the High Contrast palette allows it. |
| Icon theme | `icon_theme` | Dropdown: `system`, `fluent`, `monochrome` | Keep one uniform stroke width per active set. |
| Window material | `backdrop` | Dropdown stratified by OS: Win11 (`mica`, `mica_alt`, `acrylic`, `solid`, `hyperglass`); Win10 (`solid`, `acrylic`, `hyperglass`); macOS 26+ (`liquid_glass`, `vibrancy`, `solid`); macOS 13–15 (`vibrancy`, `solid`); Linux (`solid`) | Display inline capability/failure notes directly inside the backdrop expander (e.g., Win10 popups forced opaque; DXGI `WDA_EXCLUDEFROMCAPTURE` disclosure; High Contrast / Reduce Transparency / OLED override active). |
| Solid ClearType | `solid_cleartype` | Child toggle (`48 px` indented sub-row under `backdrop`) | Conditional: visible only when `backdrop == "solid"` (or effective opaque mode on Windows) to enable ClearType subpixel text rendering on solid surfaces. |
| Popup / menu material | `menu_material` | Dropdown: `automatic`, `mica`, `mica_alt`, `acrylic`, `solid`, `hyperglass` (default `automatic`; stratified by host OS) | Forced to `solid` (`alpha == 1.0`) on Windows 10 (`build < 22621`), High Contrast, Reduce Transparency, Linux, and OLED Pure Black. |
| Accent colour | `accent_preset`, `accent_follow_os`, `accent_custom` | 6 curated **Colourway Dial** swatches (`fluent-blue`, `terracotta`, `emerald`, `violet`, `rose`, `graphite`), OS accent toggle, and custom hex / `hue:<0-359>` input | Every OS or custom accent must pass full-surface WCAG AA contrast gates (`>= 4.5:1` for `on-accent` and `accent-text`, `>= 3.0:1` for focus/fill) before applying. |
| Background | `background_color`, `background_image` | Colour picker + local image picker with Reset | Always enforce **Surface Wash** readability floors above custom images. |
| Theme folder | `theme_folder` | Read-only path display + Open / Choose folder button | Never hardcode OS user-profile paths in docs or defaults; resolve dynamically at runtime. |
| Typography & scale | `font_family`, `text_size`, `ui_scale` | Font family dropdown, text size stepper (`12 px`–`18 px`), UI scale selector (`80%`–`150%`) | Enable tabular numerals (`tnum`) on counters and readouts; on Windows stock DirectWrite use weights `400` and `600` only (never `500`). |

### Conditional HyperGlass Optical Parameters Card

Displayed **only** when `backdrop == "hyperglass"` and the effective material is **HyperGlass** (`ADR 0002`). On macOS 26+ / 13–15, replace the 5-slider cluster with a single native **Surface Wash** slider (`ADR 0001`).

| Canonical Key | Default | Range | Optical Effect |
| --- | --- | --- | --- |
| `hg_frost` | `52` | `0`–`100` | Multi-pass blur diffusion behind the window frame. |
| `hg_tint` | `50` | `0`–`100` | Neutral tint density blended over the blurred backdrop. |
| `hg_refraction` | `67` | `0`–`100` | Edge optical refraction displacement on glass surfaces and **Optical Lens** pills. |
| `hg_saturation` | `62` | `0`–`100` | Chroma boost or attenuation of the behind-window capture. |
| `hg_surface` | `50` | `0`–`100` | **Surface Wash** veil opacity ensuring foreground `ink` and `muted` stay `>= 4.5:1`. |

- **Reset Action**: Dedicated `Reset optical parameters` button inside the **HyperGlass** card restores all five sliders to `52 / 50 / 67 / 62 / 50` in one step.
- **Freeze Behind (`hg_freeze_behind`)**: Dedicated setting card / child toggle (`role="switch"`) that freezes the captured behind-window frame when desktop windows are static, cutting idle GPU capture overhead while retaining the current frosted backdrop.

## 5. Home Onboarding: Quick Setup & Quick Access

### Dismissible 2-Column Quick Setup Card

- **Header**: Concise heading (`Quick Setup` / `快速配置`), live completion readout in `completed / total` format (`font-variant-numeric: tabular-nums`, e.g., `2 / 4`), and an explicit `Dismiss` button.
- **Checklist Layout**: 2-column CSS grid (`grid-template-columns: repeat(2, minmax(0, 1fr))`) of opt-in setup tasks (e.g., choose theme mode, confirm backdrop material, pick accent colourway, set default workspace folder). Collapses cleanly to 1 column below `680 px`.
- **Opt-In & Reversible**:
  - Every step is optional and never blocks access to the application.
  - Dismissing the card hides it cleanly (`quick_setup_dismissed = true`) without losing completed step states, and a persistent reversible `Show Quick Setup on Home` switch in Settings restores it at any time.

### Quick Access Tile Grid

- **Surface & Geometry**: Responsive auto-fill grid (`repeat(auto-fill, minmax(180px, 1fr))`) of `tile-bg` tiles (`8 px` radius, `1 px solid border`, `min-height: 64px`).
- **Content**: `18 px` leading icon, concise title (`ink`, `600` weight), and one-line metadata (`muted`, `12 px`, tabular numerals for item counts).
- **Interaction**: Supports `hover`, `pressed`, single selection, and contiguous multi-selection with the `3 px` left-edge joined accent pill.

## 6. Keyboard Navigation, Motion & Accessibility Contract

- **Focus Indicators**: Every interactive element (`button`, `input`, `select`, `a`, `[role="switch"]`, sliders, expander headers, tiles) must show an instant `:focus-visible` ring (`2 px solid var(--color-accent)`, `outline-offset: 2px`, `>= 3.0:1`, zero transition delay). Never remove outlines without a compliant replacement.
- **Keyboard Operability**:
  - **Left Rail**: `Tab` enters the active nav item; `ArrowUp` / `ArrowDown` / `Home` / `End` move across categories; `Enter` or `Space` activates (`aria-current="page"`).
  - **Live Search**: `/` or `Ctrl+F` focuses the Settings search box; `ArrowDown` / `ArrowUp` traverses matched items; `Enter` jumps to the setting (opening any closed owning expander and highlighting the row); `Escape` clears the filter and restores focus.
  - **Expanders**: Whole-row `<button aria-expanded>` toggles on `Enter` / `Space`; child rows sit immediately after the header in DOM and Tab order when open and are `hidden` when closed.
  - **Liquid Controls**: Switches expose `role="switch"` and `aria-checked`; sliders expose native `<input type="range">` semantics (`min`, `max`, `value`, `aria-valuetext`); disabled states set both `disabled` and `cursor: not-allowed` with lowered emphasis.
- **Reduced Motion**: Under `@media (prefers-reduced-motion: reduce)` (or Windows `SPI_GETCLIENTAREAANIMATION == FALSE` / macOS Reduce Motion), disable **Optical Lens** glide transitions, **Liquid Control** capsule morph animations, chevron rotation, and smooth scrolling — jumping immediately to the target state.
- **Override Precedence** follows the [material decision](desktop-materials.md#material-decision). Show saved preference, actual material and reason together. A capture-only failure may leave a permitted system backing. A system backing failure requires opaque `Solid` (`alpha == 1.0`). Restore from the saved choice after rechecking constraints.
- **Motion Discipline**: Transition only GPU-friendly properties (`transform`, `opacity`, `background-color`, `border-color`, `color`, `box-shadow`). Never use `transition: all` or animate layout properties (`width`, `height`, `top`, `left`), and never use overshoot spring curves on UI controls.
- **Desktop Anti-Web-Inertia & Optical Surface Discipline**:
  - **Cursor & control semantics**: in-app desktop command actions use `Button` with the default arrow cursor (`cursor: default`); reserve `cursor: pointer` strictly for external `Link` URLs and `mailto:` triggers.
  - **Root scroll & overlay stack**: WebView roots set `overscroll-behavior: none` to block whole-page rubber-band bounce. On every desktop host, pressing `Escape` dismisses only the topmost overlay/popover/dialog one layer at a time and returns focus cleanly to the triggering element. Submenus cascade laterally rather than expanding in place.
  - **DA15 focus replay**: Open a panel from the toolbar and its menu from a row. Switch appearance and reduce transparency without reopening the menu. Check the focused command, then record the focus target after each Escape: row button, then toolbar opener. If a target vanished or became disabled, use its available equivalent. Check that neither a blur handler nor a parent shortcut dismissed both layers. Redock and reopen the menu to check for a stale override.
  - **Iconography & spatial discipline**: use one consistent SVG or native icon family (never Unicode text characters such as `▾` or `✕` as GUI icons), pass the **Accent-Masked Hierarchy Check** (primary task, active selection, and next action remain clear without accent hue), and enforce **No Double Padding** (never nest full card padding inside a pane that already has outer padding).
  - **Optical blur hygiene**: never overlay a transparent `backdrop_blur` veil to fabricate per-element blur, and never stack nested real-time refraction/blur passes in the same region.
