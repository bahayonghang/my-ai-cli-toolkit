# Implement UI from DESIGN.md in a GPUI project

Read this file only when `signals` reports `gpui` in `frameworks`. It replaces the web-specific parts of [implementation.md](implementation.md): the token layer (section 2 there), the browser checks (section 5 there), and the way the anti-slop check is reported (section 6 there). Composition rules, the motion spec, and the final report in that file still apply. Material rules come from the entry in `DESIGN.md`; this file only says how to write them in GPUI.

Three labels mark how far each statement was checked:

- **run**: rendered on Windows and measured. Every **run** names one of two MIT run anchors, `devsweep#5` or `stock gpui-pre 0.3.15`:
  - `devsweep#5`: the `bahayonghang/devsweep` material spike ([devsweep#5][spike]) on upstream `gpui` 0.2.2 at `zed-industries/zed` `322cd509`, debug build, Windows 10.0.26300 at 125%, 2026-11-16, measured from screenshots. A letter (A–F) names the row of its conclusions table, as in `(B, **run**)`.
  - `stock gpui-pre 0.3.15`: the first-party MIT project `quanergy_client_rs` (its GPUI desktop console) on unpatched `gpui-pre =0.3.15` + `gpui-base =0.12.0` + `gpui-component =0.12.0` (the `gpui-kit` `v0.12.0` line), release build, Windows 11 Build 26300 at 125% DPI, 2026-12-06, measured from native captures, DWM read-back, UI Automation, and PresentMon. This is local evidence with no public link: such rows are written `**run** (stock gpui-pre 0.3.15)`, and their `Last verified` line cites the public source of the mechanism instead.
- **source**: read first-hand from the current pinned upstream source baseline (`zed-industries/gpui` `v0.3.0` / `531fd5df` or `longbridge/gpui-kit` `v1.1.0`, released 2026-12-21, superseding `v1.0.0`) or official Microsoft Learn documentation. Nothing was run.
- **未验证**: neither proven by a local run nor verified as an API contract in pinned upstream source or official documentation. Behaviours observed only in a third-party app using patched `gpui-pre` (and not reproduced on upstream GPUI) stay **未验证** with that provenance stated explicitly. Treat every **未验证** recipe as a starting point, run it, and report what happened.

A **run** holds only for its anchor's engine, build type, and Windows build. A `stock gpui-pre 0.3.15` result is 未验证 on upstream `322cd509` until it is reproduced there; both historical run anchors (`devsweep#5` and `stock gpui-pre 0.3.15`) are 未验证 on official `gpui v0.3.0` and `gpui-kit v1.1.0` until reproduced there, and every result is 未验证 on macOS and Linux.

`Last verified: <date> against <link>` gives the day a statement was checked against that source. A statement about another GPUI or `gpui-kit` version is 未验证 until you probe it (section 2).

## 1. Scope and project root

- This file applies when `frameworks` contains `gpui`. It covers upstream GPUI primitives (and `gpui-kit` in section 10). It does not cover other native toolkits.
- The project root is the directory of the crate whose `Cargo.toml` declares the GPUI dependency. Pass that directory as `--root` to `signals`, `route`, `apply`, and `palette`. `DESIGN.md` is written there.
- When the root `Cargo.toml` already reports `gpui` (including through `[workspace.dependencies]`), use that directory as `--root` directly. When the root manifest does not declare GPUI, `signals` checks the union of `[workspace] members` (explicit paths and globs, respecting `workspace.exclude` and skipped build or vendor directories) and direct 1-level child directories, and prints a note naming each candidate `--root`. Rerun with the UI crate's `--root`.
- If `signals` warns that the crate manifest or its enclosing workspace root uses `[patch.*]` or a local `path =` dependency for `gpui*`, do not assume upstream GPUI APIs match—run `cargo metadata` (section 2) and probe the resolved source first.
- A `design.md` in the repository root that is not a design contract (for example a product plan) is not this project's `DESIGN.md`. The UI crate directory is the root, so that file is out of scope.
- `signals` does not read Rust source, so it cannot see an accent token in `.rs` files. For entries with a colourway dial (`style:native-glass`, `style:airy-glass`, or `style:ink-paper`), choose a colourway with `--prompt` or `--palette` (`style:ink-paper` is curated-only and rejects `hue:N`; `style:native-glass` ships 6 curated accents plus `hue:<0-359>` shaded separately across Light, Dark, and OLED Pure Black).

## 2. Probe capabilities

Compare the resolved lock with the [component baseline](../assets/upstream-versions.json). Keep the GPUI split crates at v0.3.0 together for this Kit baseline, including the selected platform, renderer and `gpui_sum_tree`. The default [Kit feature](https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/kit/Cargo.toml) named `gpui-pre` selects official GPUI. The older published `gpui-pre` crate belongs to a historical run. To evaluate Fast, disable Kit defaults and select `gpui-fast` with the matching platform and Web crates. Cargo allows patches below 0.2.0 for those three. Keep the exact `gpui-pre-macros` alias even if another macro version appears.

GPUI versions differ, and forks add primitives that upstream lacks. Find the source the project resolves to, then grep it. Do not write a call from memory.

```bash
# Run in the project root. Prints the source directory of every resolved gpui* package.
cargo metadata --format-version 1 --locked \
  | python -c "import json,sys,os; [print(p['name'], p['version'], os.path.dirname(p['manifest_path'])) for p in json.load(sys.stdin)['packages'] if p['name'].startswith('gpui')]"

# Then, for each symbol in the tables below (search gpui_platform_windows, gpui_renderer_d3d11, gpui_macros, gpui-component, and gpui-base too):
grep -rnE "<symbol>" "<gpui-dir>/src" "<gpui_macros-dir>/src" "<gpui_platform_windows-dir>/src" "<gpui_renderer_d3d11-dir>/src"
```

Many style methods (`shadow`, `shadow_none`, `overflow_hidden`, `border_1`, `rounded`, `cursor_pointer`) are generated by the `gpui_macros` crate, so a grep of `gpui/src` alone misses them.

### Upstream GPUI (`v0.3.0` / `531fd5df`)

The "At `v0.3.0`" column is the result on the pinned standalone `zed-industries/gpui` `v0.3.0` tag (commit `531fd5df2f7fb9c6f8406f885c5254dfa5755ba9`, where Windows platform code lives in `gpui_platform_windows` and D3D11 rendering in `gpui_renderer_d3d11`). It is an example of a probe result, not a promise about your version.

| Capability | Grep for | At `v0.3.0` | When the symbol is missing | Last verified |
| --- | --- | --- | --- | --- |
| Element backdrop blur | `backdrop_blur`, `backdrop_filter` | Not found. `fn blur` in `window.rs` removes keyboard focus; it is not a visual blur. | Overlays use the opaque fill (section 4). | Last verified: 2026-12-16 against [window.rs][g-window] |
| Radial gradient | `radial_gradient` | Not found. `color.rs` has `linear_gradient` (two stops), `pattern_slash`, `checkerboard`. | Draw blobs with `img()` and an in-memory SVG (section 4). | Last verified: 2026-12-16 against [color.rs][g-color] |
| Inner shadow | `pub inset: bool` in `pub struct BoxShadow` | Found, with `color`, `offset`, `blur_radius`, `spread_radius`. | Draw the top highlight as a 1px child, and the focus ring as a border. 未验证. | Last verified: 2026-12-16 against [style.rs][g-style] |
| Explicit shadow list | `fn shadow(mut self, shadows` | Found in `gpui_macros/src/styles.rs`. | Use the named presets (`shadow_sm` and so on); they cannot express a negative spread. 未验证. | Last verified: 2026-12-16 against [styles.rs][g-macros] |
| Clear box shadow | `fn shadow_none` | Found in `gpui_macros/src/styles.rs` (sets `box_shadow = Some(Default::default())`). | Pass `.shadow(vec![])`. | Last verified: 2026-12-16 against [styles.rs][g-macros] |
| Embedded fonts | `pub fn add_fonts` | Found in `text_system.rs`; returns `Result`. | Use the system UI font and record it in `Known Gaps`. | Last verified: 2026-12-16 against [text_system.rs][g-text] |
| Font fallbacks and lookup | `pub struct FontFallbacks`, `fn resolve_font`, `fn get_font_for_id` | Found (`FontFallbacks::from_fonts` in `text_system/font_fallbacks.rs`, `font_fallbacks` on `Styled` in `styled.rs`, `resolve_font` and `get_font_for_id` in `text_system.rs`). | Rely on the OS fallback stack and record CJK font choices in `Known Gaps`. | Last verified: 2026-12-16 against [font_fallbacks.rs][g-fontfallbacks], [styled.rs][g-styled] and [text_system.rs][g-text] |
| Font features | `pub struct FontFeatures`, `fn font_features` | Found. | Drop tabular figures and record it. | Last verified: 2026-12-16 against [styled.rs][g-styled] and [font_features.rs][g-fontfeatures] |
| Animation | `fn with_animation` | Found in `elements/animation.rs` (trait `AnimationExt`). | Change state without animation. | Last verified: 2026-12-16 against [animation.rs][g-anim] |
| Reduced motion | `pub fn reduce_motion`, `pub fn set_reduce_motion` | Found in `app.rs`. The flag starts `false`. No `gpui*` crate at this tag sets it from the system; the application must sync it from OS settings. | Branch on your own flag before every `with_animation`. | Last verified: 2026-12-16 against [app.rs][g-app] |
| Window background | `pub enum WindowBackgroundAppearance` | `Opaque` (default), `Transparent`, `Blurred`, `MicaBackdrop`, `MicaAltBackdrop`. | Keep the window opaque (section 8). | Last verified: 2026-12-16 against [platform.rs][g-platform] |
| Switch window background | `pub window_background`, `fn set_background_appearance` | Found: a `WindowOptions` field and a `Window` method. Neither returns a result. | Keep the window opaque. | Last verified: 2026-12-16 against [window.rs][g-window] |
| Window control areas | `pub enum WindowControlArea` | Found in `window.rs`: `Drag`, `Close`, `Max`, `Min`. On Windows, `gpui_platform_windows/src/events.rs` maps them in `WM_NCHITTEST` to `HTCAPTION`, `HTCLOSE`, `HTMAXBUTTON`, `HTMINBUTTON` (gated by movable/resizable/minimizable flags). | Keep the OS-native title bar. | Last verified: 2026-12-16 against [window.rs][g-window] and [events.rs][g-win-events] |
| Minimum window size | `pub window_min_size` | Found in `WindowOptions`. | Handle a narrow window in layout only. | Last verified: 2026-12-16 against [platform.rs][g-platform] |
| State styles | `fn hover`, `fn active`, `fn focus_visible`, `fn track_focus`, `fn tab_index` | Found in `elements/div.rs`. `active` is on `StatefulInteractiveElement`, so the element needs `.id(...)`. | Compute the style from your own state with `.when(...)`. | Last verified: 2026-12-16 against [div.rs][g-div] |
| Scroll viewport bounds | `pub struct ScrollHandle`, `ScrollHandle::bounds` (`pub fn bounds(&self)`) | Found in `elements/div.rs` (`bounds()` returns the painted viewport `Bounds<Pixels>`, `max_offset()` returns the scroll limit). | Measure an ancestor outside the scroll container instead of inserting an `inset_0()` child. | Last verified: 2026-12-16 against [div.rs][g-div] |
| Images and icons | `pub fn img(`, `pub fn svg()`, `Svg,` in `pub enum ImageFormat`, `pub fn from_bytes` | Found (`img` in `elements/img.rs`, `svg` in `elements/svg.rs`, `Image::from_bytes` in `platform.rs`). | Blobs fall back to PNG files; icons to glyphs from an icon font. 未验证. | Last verified: 2026-12-16 against [img.rs][g-img], [svg.rs][g-svg] and [platform.rs][g-platform] |
| System appearance | `pub enum WindowAppearance`, `fn observe_window_appearance` | Found: `Light`, `VibrantLight`, `Dark`, `VibrantDark`. | Offer a manual theme switch only. | Last verified: 2026-12-16 against [platform.rs][g-platform] |
| High contrast, transparency setting | `high_contrast`, `reduce_transparency` | Not found in `gpui/src`. | Query the operating system yourself (section 8). | Last verified: 2026-12-16 against [platform.rs][g-platform] |
| Deferred and anchored overlays | `pub fn deferred`, `pub fn anchored` | Found. The spike drew its overlay as an absolutely positioned child instead, so these two are 未验证. | Use an absolutely positioned child. | Last verified: 2026-12-16 against [deferred.rs][g-deferred] and [anchored.rs][g-anchored] |
| Analytical spring physics | `SpringConfig`, `SpringState`, `step`, `step_ramp` | Found at `v0.3.0` in `crates/gpui/src/spring.rs`: analytical damped harmonic oscillator (`SpringConfig`, `SpringState`) with `step` and velocity-preserving retargeting via `step_ramp` (**source**; runtime 未验证). Raw upstream GPUI does not auto-sync OS `reduce_motion`; applications must still call `cx.set_reduce_motion(...)`. | Use `with_animation` with an exponential ease-out curve or snap directly to the end state. | Last verified: 2026-12-22 against [spring.rs][g-spring] |
| Spring element animation | `AnimationExt::with_spring`, `with_spring<T>` | Found at `v0.3.0` in `elements/animation.rs` (`AnimationExt::with_spring<T>`): drives interruptible spring-interpolated element states and honours `App::reduce_motion()`, which raw upstream GPUI still requires the application to sync manually via `cx.set_reduce_motion` (**source**; runtime 未验证). | Fall back to `with_animation` with a short ease-out duration, or update state immediately without animation. | Last verified: 2026-12-22 against [animation.rs][g-anim] and [spring.rs][g-spring] |
| Chained animation sequences | `with_animations` | Found at `v0.3.0` in `elements/animation.rs` (`AnimationExt::with_animations`): runs a sequential chain of `Animation` phases on one element while respecting `App::reduce_motion()` (**source**; runtime 未验证). | Chain discrete state transitions manually or keep a single `with_animation` phase. | Last verified: 2026-12-22 against [animation.rs][g-anim] |
| Animation frame pacing, stepping, sync & easing | `Animation::with_max_fps`, `with_steps`, `repeat_synced`, `ease_out_quint`, `pulsating_between` | Found at `v0.3.0` in `elements/animation.rs`: `Animation::with_max_fps` caps redraw cadence, `with_steps` quantizes progress, `repeat_synced` phase-aligns active loops, and built-in easing helpers include `ease_out_quint` and `pulsating_between` (**source**; runtime 未验证). Bound repeating animations strictly to active interaction or async work so idle frames stay `<= 1` / `60s`. | Use `Animation::new(duration)` with explicit easing closures and stop repeating loops when work finishes. | Last verified: 2026-12-22 against [animation.rs][g-anim] |
| Custom active-state canvas drawing | `pub fn canvas(` | Found at `v0.3.0` in `elements/canvas.rs` (`canvas()`): custom prepaint/paint hook for bounded one-shot ripples, active-only border sweeps, or AI waiting cues when paired with `with_animation` / `with_max_fps` (**source**; runtime 未验证). | Express state changes with solid fills, borders, or `svg()` indicators instead of custom painting. | Last verified: 2026-12-22 against [canvas.rs][g-canvas] |

### gpui-kit (`v1.1.0`)

Probe this table separately when `frameworks` also includes `gpui-kit`. At tag `v1.1.0` (released 2026-12-21, superseding `v1.0.0`), `longbridge/gpui-kit` publishes `gpui-kit 1.1.0`, `gpui-component 1.1.0`, and `gpui-base 1.1.0` pinned to official `gpui = "=0.3.0"` and `gpui_platform = "=0.3.0"` (alongside `gpui_platform_apple = "=0.3.0"`, `gpui_platform_web = "=0.3.0"`, default `gpui-pre` feature or optional `gpui-fast = "0.1.24"` backend, and `gpui_macros = { package = "gpui-pre-macros", version = "=0.3.16" }`). Do not assume these symbols exist on older `gpui-kit` releases or raw upstream `gpui`; grep the resolved `gpui-kit`, `gpui-component`, and `gpui-base` crates.

| Capability | Grep for | At `v1.1.0` | When the symbol is missing | Last verified |
| --- | --- | --- | --- | --- |
| Workspace & engine pin | `gpui`, `gpui_platform`, `gpui-pre`, `gpui-fast`, `gpui-pre-macros` | Workspace pins `gpui = "=0.3.0"`, `gpui_platform = "=0.3.0"`, `gpui_platform_apple = "=0.3.0"`, `gpui_platform_web = "=0.3.0"`, default `gpui-pre` feature or optional `gpui-fast = "0.1.24"` (`gpui-fast-platform`, `gpui-fast-web`), and `gpui_macros = { package = "gpui-pre-macros", version = "=0.3.16" }`; `gpui_kit::*` re-exports GPUI including `#[gpui_kit::test]` (**source**; runtime 未验证). | Inspect `cargo metadata` for the exact resolved GPUI and component crate versions. | Last verified: 2026-12-24 against [Cargo.toml][kit-cargo] and [kit/lib.rs][kit-lib] |
| Theme write path & sync | `Theme::update`, `Theme::sync_base`, `Theme::change`, `Theme::sync_system_appearance` | Found in `crates/component/src/theme/mod.rs`. `Theme::update` reconciles `colors` and `tokens`, calls `Theme::sync_base`, and refreshes all windows; raw `Theme::global_mut` skips `tokens` and Base projection until `Theme::sync_base` (**source**; runtime 未验证). | Mutate `Theme::global_mut` and refresh windows explicitly; check for a base sync helper. | Last verified: 2026-12-24 against [theme/mod.rs][kit-theme] |
| Semantic token bridge | `SemanticThemeTokens`, `apply_semantic_tokens`, `ThemeConfig` | `SemanticThemeTokens` (`ColorTokens`, `RadiusTokens`, `SpacingTokens`, `TypographyTokens`, `ShadowTokens`) lives in `gpui_base`; `Theme::apply_semantic_tokens` projects it onto `Theme.colors`, `Theme.tokens`, radii, and typography; `ThemeConfig` loads JSON themes (**source**; runtime 未验证). | Map `DESIGN.md` roles directly onto `ThemeColor` fields. | Last verified: 2026-12-24 against [theme_tokens.rs][kit-base-tokens], [theme/mod.rs][kit-theme] and [schema.rs][kit-theme-schema] |
| Component colour overrides | `pub struct ThemeColor` (`table`, `title_bar`, `popover`, `overlay`) | Found in `crates/component/src/theme/theme_color.rs` alongside semantic roles (`background`, `foreground`, `primary`, `secondary`, `muted`, `border`, `input`, `ring`, `danger`, `warning`, `success`, `info`) (**source**; runtime 未验证). | Override per-component styles only where the theme struct lacks the slot. | Last verified: 2026-12-24 against [theme_color.rs][kit-theme-color] |
| Root surface & rem sync | `pub struct Root`, `impl Styled for Root`, `set_rem_size` | `gpui_base::Root` (re-exported as `gpui_component::Root`) implements `Styled`; `component/src/root.rs` runs `window.set_rem_size(cx.theme().font_size)` and refines the surface with `font_family`, `bg`, and `text_color` (not `font_fallbacks`, `tnum`, or desktop `line_height`) (**source**; runtime 未验证). | Apply base `FontFallbacks`, `tnum`, and `line_height` on your top-level window view. | Last verified: 2026-12-24 against [base/root.rs][kit-base-root] and [component/root.rs][kit-comp-root] |
| Layout direction | `pub enum LayoutDirection`, `set_global` | Found in `gpui_base::LayoutDirection` (`Ltr`, `Rtl`; not re-exported at `gpui_component` root). `gpui_base::init` derives it from the system locale via `LayoutDirection::system()` (**source**; runtime 未验证). | Check whether logical helpers mirror automatically; use physical helpers if no global switch exists. | Last verified: 2026-12-24 against [layout_direction.rs][kit-direction] |
| Built-in locales | `pub fn set_locale`, `pub fn locale` | Found in `crates/component/src/lib.rs` (`rust_i18n`, fallback `"en"`). `locales/ui.yml` ships 14 locales: `ar`, `da`, `en`, `es`, `fr`, `it`, `ja`, `ko`, `pt-BR`, `ru`, `uk`, `zh-CN`, `zh-HK`, `zh-TW` (adding Korean `ko` and completing Traditional Chinese, French, and Brazilian Portuguese in `v1.1.0`; **source**; runtime 未验证). | Pass explicit localized copy through component props for other locales. | Last verified: 2026-12-24 against [component/lib.rs][kit-comp-lib] and [ui.yml][kit-locales] |
| Async window opening | `pub fn open_window` | Found in `crates/kit/src/lib.rs`: returns `Task<Result<(AnyWindowHandle, Entity<V>)>>` with `build: ... + 'static`; dropping the pending `Task` cancels window creation (**source**; runtime 未验证). | Open windows synchronously through `cx.open_window(...)` on raw GPUI. | Last verified: 2026-12-24 against [kit/lib.rs][kit-lib] |
| UI automation driver | `pub mod driver`, `gpui_kit::driver`, `deny_input` | Found in `crates/kit/src/driver.rs`, gated behind `--features driver`, `debug_assertions`, and `GPUI_KIT_DRIVER=stdin\|socket:<path>`; offscreen screenshots/recordings support macOS Metal and Linux WGPU only (no Windows offscreen renderer) (**source**; runtime 未验证). | Use native OS capture and UI Automation tooling (section 9). | Last verified: 2026-12-24 against [driver.rs][kit-driver] |
| Multi-selection (Table / List / Tree) | `pub fn multiple`, `selected_rows`, `selected_indices`, `set_selected_rows`, `set_selected_indices` | Found at `v1.1.0` across `TableState` (`crates/component/src/table/state.rs`), `ListState` (`crates/component/src/list/list.rs`), and `TreeState` (`crates/base/src/tree.rs`) (`multiple(true)`, `selected_rows` / `selected_indices`, `set_selected_rows` / `set_selected_indices`) (**source**; runtime 未验证). | Track multi-selection index sets in application state and highlight selected rows explicitly. | Last verified: 2026-12-24 against [table/state.rs][kit-table-state], [list/list.rs][kit-list] and [base/tree.rs][kit-base-tree] |
| `TabBar` drag-and-drop reorder & optional bottom Dock | `pub fn on_reorder`, `DockPlacement`, `set_collapsed_tab_bar_visible` | Found at `v1.1.0`: `TabBar::on_reorder` (`crates/component/src/tab/tab_bar.rs`) enables browser-style drag-and-drop tab reordering; `DockArea` / `DockSkin` (`crates/component/src/dock/mod.rs`) supports an optional collapsible bottom `Dock` (`DockPlacement::Bottom`, `set_collapsed_tab_bar_visible`) (**source**; runtime 未验证). | Provide explicit keyboard/button tab-move controls and manage collapsible bottom panes in layout state. | Last verified: 2026-12-24 against [tab_bar.rs][kit-tab-bar] and [dock/mod.rs][kit-dock] |
| Explicit `accessibility_id` on labeled components | `pub fn accessibility_id`, `with_accessibility_id` | Found at `v1.1.0` across labeled interactive components (`Button`, `Input`, `Switch`, and siblings), binding deterministic automation IDs into AccessKit trees for Windows Track A `UIAutomationClient` audits ([gpui-windows.md](gpui-windows.md) section 4) (**source**; runtime 未验证). | Assign stable `.id(...)` keys and explicit accessible labels, then inspect with `UIAutomationClient`. | Last verified: 2026-12-24 against [button.rs][kit-button], [input.rs][kit-input] and [switch.rs][kit-switch] |
| `Input` IME blur commit & priority line-wrap refresh | `ime_marked_range`, `unmark_text`, `wrap_for_frame`, `WRAP_BUDGET` | Found at `v1.1.0`: `crates/base/src/input/base/state.rs` commits active IME composition (`ime_marked_range` -> `unmark_text`) inside `on_blur`, and `crates/base/src/input/base/element.rs` `wrap_for_frame` prioritizes visible viewport lines immediately on width changes while budgeting off-screen lines (`WRAP_BUDGET`) (**source**; runtime 未验证). | Flush active composition explicitly on blur if supported and invalidate text layout on width changes. | Last verified: 2026-12-24 against [input/base/state.rs][kit-input-state] and [input/base/element.rs][kit-input-element] |
| Motion primitives & lifecycle | `gpui_base::motion`, `Presence`, `PresencePhase`, `MotionReveal`, `Sequence`, `Stagger`, `StaggerOrigin`, `Keyframes`, `Easing::cubic_bezier`, `MotionTransform`, `Interpolate` | Found at `v1.1.0` (introduced in `v1.0.0`) in `crates/base/src/motion.rs` (`gpui_base::motion`): enter/exit mount lifecycle (`Presence`, `PresencePhase`), `MotionReveal`, `Sequence`, `Stagger` / `StaggerOrigin`, `Keyframes`, `Easing::cubic_bezier`, `MotionTransform`, and `Interpolate` (**source**; runtime 未验证). Always probe the resolved `gpui-base` source via `cargo metadata` before assuming these APIs exist on older releases. | Drive transitions with upstream `with_spring` / `with_animation` and track mount/unmount phases in your own entity. | Last verified: 2026-12-24 against [motion.rs][kit-base-motion] and [STYLING-AND-MOTION.md][kit-motion-docs] |
| Automatic OS reduced-motion sync | `gpui_base::reduce_motion`, `set_reduce_motion_preference`, `gpui_base::init`, `gpui_component::init` | Found at `v1.1.0` (introduced in `v1.0.0`) in `crates/base/src/reduce_motion.rs` (`gpui_base::reduce_motion`): `gpui_base::init` / `gpui_component::init` automatically sync OS reduced-motion settings from macOS `NSWorkspace`, Windows `SPI_GETCLIENTAREAANIMATION`, and Linux XDG Desktop Portal `org.freedesktop.appearance` `reduced-motion`, and expose `set_reduce_motion_preference` (unlike raw upstream GPUI, which still requires manual `cx.set_reduce_motion`) (**source**; runtime 未验证). | Query the OS animation preference yourself and call `cx.set_reduce_motion(...)` manually (see [gpui-windows.md](gpui-windows.md) section 3). | Last verified: 2026-12-24 against [reduce_motion.rs][kit-base-reduce-motion] and [STYLING-AND-MOTION.md][kit-motion-docs] |
| Theme motion tokens | `gpui_component::theme::motion::MotionTokens`, `MotionTokens` | Found at `v1.1.0` (introduced in `v1.0.0`) in `crates/component/src/theme/motion.rs` (`gpui_component::theme::motion::MotionTokens`): unifies semantic duration, easing, control/displacement spring presets, and travel-distance tokens on the theme (**source**; runtime 未验证). | Keep duration, easing, and `SpringConfig` constants in your single `src/theme.rs` token module (section 3). | Last verified: 2026-12-24 against [theme/motion.rs][kit-theme-motion] and [STYLING-AND-MOTION.md][kit-motion-docs] |
| Built-in active waiting components | `Shimmer`, `ShimmerStyle`, `Skeleton`, `Spinner` | Found at `v1.1.0` (introduced in `v1.0.0`) in `crates/component/src/{shimmer,skeleton,spinner}.rs`: `Shimmer` (`ShimmerStyle`), `Skeleton`, and `Spinner` for bounded AI waiting and loading states (**source**; runtime 未验证). Unmount or stop immediately when work finishes so idle frames stay `<= 1` / `60s`. | Build an active-only `with_animation` indicator or bounded `canvas()` + `with_max_fps` cue that stops cleanly at rest. | Last verified: 2026-12-24 against [shimmer.rs][kit-shimmer], [skeleton.rs][kit-skeleton] and [spinner.rs][kit-spinner] |

Record the probe in the final report: the GPUI package name, version or commit, and each row as found or missing.

## 3. Token layer

For an authorized seed change, follow the [application gate and role table](implementation.md#apply-a-seed-palette-to-a-project) first. Map each supported mode to its existing constructor: `canvas` → window, `surface` → card, `surface-raised` → popup, `accent-fill` / `on-accent` → button and label, `control-edge` / `focus` → field edge and offset ring. Keep separate hover, pressed and notice pairs. With gpui-kit use section 10 instead of installing another theme. Preserve `Tint`, OLED and opaque constructors. In section 9 compare resolved tokens with native draws after switching appearance; exercise Tab, pointer states and fallback surfaces. A Rust token test is not a capture of the compositor.

1. Put every token in one Rust module (for example `src/theme.rs`). It holds one struct with `light()` and `dark()` constructors (plus `oled()` and `opaque()` for `style:native-glass`, or one constructor for a single-mode `DESIGN.md`). Field names follow the `DESIGN.md` role names: `colors.sheet-edge` becomes `sheet_edge`, `colors.content-bg` becomes `content_bg`, and `colors.surface-raised` becomes `surface_raised`. The dark constructor takes its values from the `-dark` tokens (and OLED Pure Black from `-oled`). Fonts, radii, spacing, and motion values are constants in the same module.
2. A translucent token (such as a `native-glass` surface wash or an `airy-glass` sheet or scrim) is a colour plus an alpha. Keep them together in one type (`Tint`), so a fill and its alpha cannot drift apart. Opaque entries (such as `style:ink-paper`, `style:native-glass` OLED Pure Black, and pre-composited `opaque()` sets) store solid colours directly.
3. Components take `&Tokens` (or read the mapped `gpui-kit` theme in section 10). No other file contains a colour literal.
4. Switching theme swaps the token struct and calls `cx.notify()` (or updates the mapped `gpui-kit` theme, which refreshes windows). Follow the system appearance, and let an explicit user choice win. Following the system appearance through `observe_window_appearance` is 未验证; the spike switched with a key.
5. Read dial-enabled colourways from `palette --format json`, not from memory, and read dial-free entries directly from `DESIGN.md`:
   - **`native-glass` model** (`style:native-glass`): `model` is `"native-glass"`. Defines 17 canonical roles across six gated colour groups: translucent-reference `colors` (Light over `#F3F3F3`) and `dark.colors` (Dark over `#202020`), opaque `oled.colors` (OLED Pure Black `#000000`, `alpha == 1.0`), and pre-composited opaque fallbacks `opaque.{light,dark,oled}` (every surface `alpha == 1.0`). Measured WCAG 2.2 AA 6-group contrast gates live in `contrast`, `dark.contrast`, `oled.contrast`, and `opaque` contrast tables (see [desktop-materials.md](desktop-materials.md) and [desktop-shell-settings.md](desktop-shell-settings.md)).
   - **`airy-glass` model** (`style:airy-glass`): top-level `colors` is the light group (`field-start`, `field-end`, `blob-*`, `input`, `input-wash`, `output`, `output-wash`) and `dark.colors` is the dark group; translucent alphas come from `DESIGN.md`.
   - **`semantic-ink` model** (`style:ink-paper`): `model` is `"semantic-ink"`. Both `colors` (light) and `dark.colors` (dark) carry 33 opaque roles: three stepped surface tiers (`canvas`, `surface`, `surface-raised`), six neutral/boundary roles (`border-subtle`, `subtle`, `control-edge`, `muted`, `ink`, `on-accent`), and eight semantic ink families (`accent`, `danger`, `warning`, `success`, `info`, `code`, `syntax`, `series`), each with `-fill`, `-text`, and `-wash` roles. Measured WCAG 2.2 AA tables live in `contrast` and `dark.contrast`.
   - **Dial-free entries**: map every colour, typography, radius, and spacing token from `DESIGN.md` frontmatter (or tables for `scene:*`) into the same single Rust token module.

**Panel scope (recipe, 未验证).** For [docked and overlay themes](sidebar-architecture.md#docked-and-overlay-themes), derive the panel's roles from the existing token module at render time. Keep the owner window, panel and trigger identity with a detached menu, not a copy of the opening colours. On a mode, appearance or transparency change, invalidate both the panel and its menu layer so each resolves current roles even when painted outside the parent. Drop the binding when the owner disappears. In Kit, `Theme::update` refreshes all windows (section 2, **source**). Reserve it for app theme changes, never a temporary panel override. If a control only reads the global theme, adapt the affected surface in the existing UI wrapper.

When migrating or implementing `style:native-glass` on top of the `0.11.0` run-anchored Fluent/Mica surface grammar (section 4), map the 17 canonical `style:native-glass` roles onto the `0.11.0` Fluent roles once in the single token module:

| `style:native-glass` canonical role | `0.11.0` run-anchored Fluent role | GPUI surface and opaque-fallback mapping |
| --- | --- | --- |
| `window-bg` | `window-bg` | Opaque backing reference (`#F3F3F3` Light, `#202020` Dark, `#000000` OLED); root paints `transparent_black()` over active glass and solid `window-bg` under `Opaque`. |
| `content-bg` | `sheet` | Primary scrollable canvas / main surface wash over the active backdrop; pre-composites into `opaque.{light,dark,oled}` when opaque. |
| `tile-bg` | `well`, `control-face` | Quick Access tiles, recessed wells, and neutral secondary control faces. |
| `card-bg` | `layer-strong`, `sheet-solid` | Elevated `64 px` setting cards and expanders (`layer-strong`); use opaque `sheet-solid` (`alpha == 1.0`) for chart plot areas in both translucent and opaque modes. |
| `bar-bg` | `flyout` (opaque popups) / chrome wash | Transparent title/address/command strip wash (enforcing the `0.40–0.70` bar wash floor under **HyperGlass**); menus, dropdowns, and tooltips paint opaque `flyout` (`alpha == 1.0`, `.shadow_none()`). |
| `hover` | `hover` | Neutral pointer-hover wash on navigation rows, tiles, and secondary controls. |
| `pressed` | `press` | Active / pointer-pressed wash on navigation rows, tiles, and secondary controls. |
| `selection` | *(accent selection wash)* | Selected navigation/list row tint paired with the `3 px` left-edge joined accent pill ([desktop-shell-settings.md](desktop-shell-settings.md) section 1). |
| `border` | `sheet-edge`, `stroke-strong` | Decorative `1 px` card/tile hairline (`sheet-edge`, exempt from `3:1`); menus and popovers use `stroke-strong`. |
| `divider` | `sheet-edge` | Decorative `1 px` section, list, and expander separator (exempt from `3:1`). |
| `control-edge` | `control-edge` | Enabled inputs, unchecked checkboxes, radios, and switch tracks (`>= 3:1`, Fluent `ControlStrongStroke` equivalent). Never substitute `border` or `divider`. |
| `ink` | `ink` | Primary readable text and primary monochrome icons (`>= 4.5:1`). |
| `muted` | `muted` | Secondary descriptions and metadata (`>= 4.5:1`; no unreadable `ink-3`). |
| `accent` | *(accent fill)* | Primary action fills, focus rings (`>= 3:1`), and the `3 px` left-edge joined selection pill. |
| `accent-text` | *(accent text)* | Inline links and accent-coloured text gated `>= 4.5:1` across all 6 colour groups. |
| `on-accent` | *(foreground on accent)* | Text and icons over `accent` fills (`>= 4.5:1`). |
| `danger` | *(destructive ink)* | Destructive actions and error states paired with text or an icon (`>= 4.5:1` / `>= 3:1`). |

Check that no colour literal lives outside the token module:

```bash
grep -rnE '0x[0-9A-Fa-f]{6,8}\b|#[0-9A-Fa-f]{6,8}\b|hsla\( *[0-9]|\b(white|black|red|green|blue|yellow|transparent_black|transparent_white)\(\)|\bopaque_grey\(' src --include='*.rs' \
  | grep -v 'src/theme.rs'
```

It finds hex literals, `hsla(` with numeric arguments, and GPUI's named colour functions. Every remaining line is a defect or a hex constant that is not a colour. Explain each one that stays. This grep is a manual check; it is not a mechanical gate (section 9). The command was run on the devsweep `desktop-gpui/src` tree, where it lists the files that hold colour literals.

Last verified: 2026-12-16 against [color.rs][g-color] (`rgb(hex: u32)`, `rgba(hex: u32)`, `hsla(h, s, l, a)`, and `white()`, `black()`, `red()`, `green()`, `blue()`, `yellow()`, `transparent_black()`, `transparent_white()`, `opaque_grey(lightness, opacity)` are the colour constructors; **source**).

## 4. Material translation

Choose the subsection through the decision gate below. Use `### System-backdrop Fluent/Mica surfaces (Windows 11 Mica / OS-native glass)` for desktop glass by default, `### Opt-in HyperGlass (external DirectComposition, Optical Lens & Liquid Control)` only when the user explicitly opts into real-time frosted/refractive **HyperGlass** without forking GPUI, `### style:airy-glass` only for the explicitly chosen translucent four-layer glass, and `### General GPUI surfaces (opaque and semantic-ink)` for opaque multi-surface workbenches such as `style:ink-paper` and other catalog entries.

### Desktop glass decision gate

GPUI has no element-level `backdrop-filter` (section 2), so a CSS glass recipe cannot be moved into GPUI as written. Pick the track before writing a surface:

| Request or project state | Track | Subsection |
| --- | --- | --- |
| A desktop workbench, console, or tool asks for 毛玻璃, frosted glass, translucent, Mica, Fluent, `style:native-glass`, or a native Windows feel, and `DESIGN.md` does not name `style:airy-glass` | System backdrop (default) | System-backdrop Fluent/Mica surfaces |
| The user explicitly opts into real-time behind-window frosted/refractive glass (**HyperGlass**, **Optical Lens**, or **Liquid Control**) over `style:native-glass` | Opt-in HyperGlass | Opt-in HyperGlass (external DirectComposition, Optical Lens & Liquid Control) |
| The user names `style:airy-glass` / 轻盈毛玻璃 (the tinted blob field), or `DESIGN.md` already holds an `airy-glass` entry | Synthesized glass | `style:airy-glass` |
| `style:ink-paper` or any other opaque entry | Opaque | General GPUI surfaces |

On the synthesized track, state the four GPUI trade-offs in one line in the Picks block or the report, measured when the stock project dropped that recipe (**run** (stock gpui-pre 0.3.15)):

1. `overlay-blur` has no GPUI equivalent, so a card over the field is a flat alpha blend of a static gradient, not frosted glass.
2. The paper edge (`sheet-edge` plus highlight) is decorative: composited, it measured `1.62:1` (light) and `1.80:1` (dark). Enabled controls take `control-edge` (`>= 3:1`), never the paper edge.
3. 16–20 px radii and `ground_shadow` cost space in a dense workbench, and outer shadows on translucent overlays drew bright halos under DirectComposition.
4. A tinted field competes with data, status, and identity colours.

Off Windows, or on Windows below build 22621, the system-backdrop track resolves to its opaque fallback (section 8).

### System-backdrop Fluent/Mica surfaces (Windows 11 Mica / OS-native glass)

The operating system owns the material: on Windows 11 build `>= 22621`, `MicaBackdrop` samples the wallpaper and tints it. The application paints no gradient field, no blobs, and no card shadows. Hierarchy comes from very light neutral layers, 1 px hairlines, and small radii. The Windows rules (the R1 material table, dark-mode sync, the runtime `Mica -> Opaque` switch) live in [gpui-windows.md](gpui-windows.md) section 1; this subsection names the surfaces.

| Surface or role | GPUI recipe | Status |
| --- | --- | --- |
| Window and root | `window_background: MicaBackdrop` when the R1 table resolves Mica, else `Opaque`. A `gpui-kit` `Root` paints the opaque theme background, which hides Mica: register a `RootPlugin` right after `gpui_component::init(cx)` that paints `transparent_black()` under Mica and the solid `window-bg` token under `Opaque` (section 10). | **run** (stock gpui-pre 0.3.15) |
| Neutral layers | Roles `window-bg` (opaque reference `#F3F3F3` light, `#202020` dark), `sheet` (white at 0.50 light, white at 0.035 dark), `layer-strong` (white 0.78 / 0.06), `well` (black 0.04 / white 0.045), `control-face`, `hover`, `press`. Hierarchy is `window-bg → sheet → layer-strong / well / control-face`. No `ink-3`: readable text is `ink` or `muted`, both `>= 4.5:1`. | **run** (stock gpui-pre 0.3.15) |
| Edges | Decorative hairlines (`sheet-edge`, `stroke-strong`) are exempt from `3:1`. Inputs, unchecked checkboxes, radios, and switch tracks use `control-edge`, the Fluent `ControlStrongStroke` (black at 0.4458 light, white at 0.5442 dark), gated `>= 3:1`. A double hairline is never a control boundary. | **run** (stock gpui-pre 0.3.15) |
| Radius and elevation | 4 px controls and tooltips, 6 px wells and segmented tracks, 8 px cards, menus, and dialogs, `rounded_full()` for pills. Cards, menus, tooltips, and notices carry no shadow (`theme.shadow = false` under `gpui-kit`); only a modal dialog keeps a flyout shadow over an opaque `scrim`. | **run** (stock gpui-pre 0.3.15) |
| Menus, tooltips, notices | Opaque `flyout` or `tip` fill (`alpha == 1.0`), 1 px `stroke-strong` (menus) or `sheet-edge` (tooltips), `.shadow_none()`. Library menus and tooltips that hard-code a shadow need the replacements in the section 7 pitfalls. | **run** (stock gpui-pre 0.3.15) |
| Charts and dense data | The plot area is opaque `sheet-solid` (`alpha == 1.0`) under Mica and `Opaque` alike, so neither the wallpaper nor a `scrim` shows behind data. | **run** (stock gpui-pre 0.3.15) |
| Colour | Keep hue for the accent, status, identity, and chart series. The window, cards, rules, navigation, and secondary buttons stay neutral. An OS accent replaces the default only after the full-surface guard in [gpui-windows.md](gpui-windows.md) section 3. | **run** (stock gpui-pre 0.3.15) |
| macOS and Linux | Architecture reference only: macOS `WindowBackgroundAppearance::Blurred` (an `NSVisualEffectView` vibrancy) with the same transparent root and neutral layers, falling back to `Opaque` under Reduce Transparency or Increase Contrast; Linux (Wayland or X11) keeps `Opaque` with the same neutral layers, because compositors share no blur protocol. | 未验证 |

The values are the stock project's Fluent reference. Map them once to the project's own `DESIGN.md` roles in the token module (section 3). Because the wallpaper behind Mica is unknown at build time, gate text and edges on both token chains in section 9 rather than on one screenshot.

Last verified: 2026-12-16 against [platform.rs][g-platform] (`MicaBackdrop`), [base/root.rs][kit-base-root] (`RootPlugin`, `register_plugin`), and [styles.rs][g-macros] (`shadow_none`) (**source**); the run rows in that table use the `stock gpui-pre 0.3.15` anchor.

For cross-platform OS stratification (`style:native-glass`), the 17-role mapping in section 3 pairs directly with [desktop-materials.md](desktop-materials.md) and [desktop-shell-settings.md](desktop-shell-settings.md).

### Opt-in HyperGlass (external DirectComposition, Optical Lens & Liquid Control)

**HyperGlass** is strictly opt-in and never the default. Keep the full shader pipeline, piecewise slider mappings, capture fallback details, and power governance in [desktop-materials.md](desktop-materials.md), and keep the Settings schema and inline disclosures in [desktop-shell-settings.md](desktop-shell-settings.md); this subsection covers only how to wire them into stock GPUI without forking the engine:

- **External `DirectComposition` mounting (`ADR-0005` `v0.3.0` `topmost = false` conflict boundary)**: historical `zed-industries/zed@322cd509` (`crates/gpui_windows/src/directx_renderer.rs:1017`) called `CreateTargetForHwnd(hwnd, true)` (`topmost = true`), which motivated binding a sibling `IDCompositionDevice::CreateTargetForHwnd(hwnd, FALSE)` (`topmost = false`, **source**) target behind it. At `zed-industries/gpui@v0.3.0` (`531fd5df`), `crates/gpui_renderer_d3d11/src/directx_renderer.rs:1085` creates GPUI's `CreateSwapChainForComposition` target with `CreateTargetForHwnd(hwnd, false)` (`topmost = false`, **source**). Because a single `HWND` permits only one `topmost = false` target, binding a second external `CreateTargetForHwnd(hwnd, false)` target on the same `HWND` directly conflicts (`DCOMPOSITION_ERROR_WINDOW_ALREADY_COMPOSED`). Per **ADR-0005**, probe your resolved `directx_renderer.rs` via `cargo metadata` first and never vendor or patch `gpui` / `gpui_platform_windows` / `gpui_renderer_d3d11`; when same-`HWND` `topmost = false` conflicts and no fork-free alternative is verified, fail closed and fall back automatically to `MicaBackdrop` (Win11 `>= 22621`) or `Opaque` (`opaque()` tokens). Mounting an external `DirectComposition` target behind stock GPUI without modifying GPUI remains **未验证** (`observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI`).
- **Startup placeholder and automatic failure fallback**: open the window on `MicaBackdrop` (Windows 11 `>= 22621`) or `Opaque` (Windows 10 / fallback) during `Initializing`; switch to `WindowBackgroundAppearance::Transparent` with a transparent `RootPlugin` only after the first composited frame transitions the external backend to `Running`. On any startup, capture, or `DXGI_ERROR_DEVICE_REMOVED` failure, automatically fall back to `MicaBackdrop` (when allowed) or `Opaque` with `opaque()` tokens and surface the error in settings (**未验证**).
- **Canonical `hg_*` appearance schema**: bind the conditional HyperGlass settings card to the canonical keys defined in [desktop-materials.md](desktop-materials.md) section 1 and [desktop-shell-settings.md](desktop-shell-settings.md) section 4 — `hg_frost` (`52`), `hg_tint` (`50`), `hg_refraction` (`67`), `hg_saturation` (`62`), `hg_surface` (`50`), one-click Reset, and `hg_freeze_behind` — visible only when `backdrop == "hyperglass"` on Windows (**未验证**).
- **Optical Lens boxes via GPUI `canvas` probes**: report up to `MAX_LENSES = 8` active row capsules, tabs, and circle buttons to the external `PSGlass` constant buffer by reading painted element bounds from GPUI `canvas` probes (without patching GPUI's scene graph). To hide 1-frame scroll or resize drift between GPUI and the external target, drive the 3-state stand-in phase machine (`Rest` -> `Moving` UI-layer stand-in pill with `140 ms` quiet timer -> `Settling` `70 ms` overlap cross-fade -> `Rest`) (**未验证**; `observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI`).
- **Liquid Control switches, sliders, and dropdowns**: enable refractive **Liquid Control** capsule morphing (`46×20` switch with `1.3×` press/drag thumb expansion, refractive slider thumb, bevel-lifted dropdown trigger) **only** when glass is active (`HyperGlass` or macOS native glass) and `App::reduce_motion()` is `false`. Under `Opaque`, High Contrast, Reduce Transparency, or OLED Pure Black (`theme = "black"`), render flat opaque controls; under reduced motion, snap immediately to steady states (**未验证**).

For Windows-specific R1 priority ordering, Win11 24H2 WGC experimental COM vs DXGI fallback, Win10 `< 22621` layered fallback, independent `menu_material`, light-Acrylic `0.8` popup veils, `DWMWCP_DEFAULT` corner restoration, and `solid_cleartype`, read [gpui-windows.md](gpui-windows.md) sections 1 and 6.

Last verified: 2026-12-16 against [CreateTargetForHwnd][ms-dcomp-target] and [directx_renderer.rs][g-win-dx] (**source** for DComp/swap-chain APIs and `v0.3.0` `CreateTargetForHwnd(hwnd, false)`; GPUI external composition, **Optical Lens**, and **Liquid Control** are **未验证**).

### style:airy-glass

The four layers are defined by the entry (`style:airy-glass`: field, paper, wells, overlays). Each row below names the row of the [devsweep#5][spike] conclusions table it comes from. Measurements there were taken on Windows 10.0.26300 at 125% scaling with the DirectX renderer, in a debug build.

| Item | GPUI recipe | devsweep#5 | Status |
| --- | --- | --- | --- |
| Field gradient | A full-size absolute `div` with `overflow_hidden()` and `bg(linear_gradient(160.0, start, end))`. This version has two stops only. A slanted gradient follows the box aspect ratio, so it does not match the CSS corner-to-corner line pixel for pixel. The gradient is dithered: expect ±2/255 on a flat sample. | A, notes | run |
| Blobs | Recommended recipe A(2): `img()` drawing an in-memory SVG `radialGradient` whose stops are the blob colour at `blob-opacity` and the same colour at alpha 0 at `blob-fade`. Each blob is a child of the field, anchored at its centre by percentage, with a fixed pixel radius. Code below. | A, recipe (2) | run |
| Blobs, fallback | Recipe A(3): one PNG per colour per theme. Use it only when the SVG path fails; a colour change then needs new files. A large blurred `BoxShadow` (A(1)) gives a stadium shape with a Gaussian falloff, and four linear gradients (A(4)) give a diamond with seams. Do not use A(4). | A, recipes (1) (3) (4) | run |
| Paper fill and edge | `bg(sheet)`, `border_1()`, `border_color(sheet_edge)`. The edge is exactly one physical pixel at 125%. | B, rows 1–2 | run |
| Top inner highlight | `shadow(vec![BoxShadow { inset: true, offset: point(px(0.), px(1.)), blur_radius: px(0.), spread_radius: px(0.), color }])`. It lands on the border row, not under it. To put it under the border, draw a 1px child instead (that variant is 未验证). | B, row 3 | run |
| Negative-spread soft shadow | Do not put the outer shadow on the paper itself. Draw it as a child that keeps only the part below the paper's bottom edge (`ground_shadow` below). Pass half the CSS blur as `blur_radius`. Three differences from CSS are listed under the code. | B, row 4 and the three differences | run |
| Wells | A flat `bg()` with the token fill and `rounded(px(well))`. No border. Compositing is per-channel sRGB source-over, within 1/255 of the computed value, so the contrast table from `palette` holds. Text contrast is computed on the composited colour. | C | run |
| Overlay, no blur | The default. Fill `sheet-solid` (the entry's rule for a stack without backdrop blur), `border_1()` with `sheet_edge`, the overlay highlight, and the overlay shadow through `ground_shadow` with `0 24px 64px -24px`. The shadow recipe is B. The spike drew its overlay with the `overlay` token at 0.82 and 0.84, not with `sheet-solid`; the composited colour of a `sheet-solid` overlay was not sampled. | B (shadow), C (compositing) | Shadow and compositing: run. `sheet-solid` fill on an overlay: 未验证 |
| Overlay, with blur | Only when section 2 finds `backdrop_blur`, and only for an overlay that content scrolls beneath: fill `overlay`, then the blur call that the probed source defines. Write the call from that source; this file gives none. At most `backdrop-max` such overlays per window. | "没有验证的项": gpui-ce `backdrop_blur` | 未验证 |
| Radius | `rounded(px(token))`: 20 for paper, 16 for wells and menus, 12 for controls, `rounded_full()` for pills. The radius of an outer shadow does not follow `spread_radius`. | B, notes (shadow radius only) | 未验证. The spike draws 20, 16, 12 and the pill, but no radius was measured; `rounded.check` (4) was not drawn |
| Focus ring | An inset ring, so nothing paints outside the control: `BoxShadow { inset: true, spread_radius: px(2.), blur_radius: px(0.), offset: point(px(0.), px(0.)), color: input }` plus `border_color(input)`. The spike drew it on the input from its own `is_focused` state. The inset primitive is B row 3; the ring itself was not sampled. The entry's 2px offset is not reproduced: the ring sits inside the control. | B, row 3 (primitive only) | 未验证 |

Last verified: 2026-11-18 against [devsweep#5][spike] (every row above).

Blob (A(2)). Build each `Arc<Image>` once and keep it: the cache key is a content hash, so rebuilding it per frame hashes per frame. Images decode on a background thread, so the first frame has no blobs; wait one frame before a screenshot.

```rust
fn blob_svg(tint: Tint, edge: f32) -> Arc<Image> {
    let svg = format!(
        concat!(
            r##"<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256">"##,
            r##"<defs><radialGradient id="g">"##,
            r##"<stop offset="0" stop-color="#{rgb:06X}" stop-opacity="{alpha}"/>"##,
            r##"<stop offset="{edge}" stop-color="#{rgb:06X}" stop-opacity="0"/>"##,
            r##"</radialGradient></defs>"##,
            r##"<rect width="256" height="256" fill="url(#g)"/></svg>"##,
        ),
        rgb = tint.rgb, alpha = tint.alpha, edge = edge,
    );
    Arc::new(Image::from_bytes(ImageFormat::Svg, svg.into_bytes()))
}

// A zero-size anchor at the blob centre; the field positions and clips it.
div().absolute().size(px(0.0)).left(relative(x)).top(relative(y)).child(
    img(image.clone())
        .absolute().left(px(-rx)).top(px(-ry))
        .w(px(2.0 * rx)).h(px(2.0 * ry))
        .object_fit(ObjectFit::Fill),
)
```

Paper (B). `Tint` is the colour-plus-alpha type from section 3.

```rust
/// CSS `0 <y>px <blur>px <spread>px <colour>`. GPUI's blur_radius is the Gaussian sigma.
fn soft_shadow(color: Tint, y: f32, css_blur: f32, spread: f32) -> BoxShadow {
    BoxShadow {
        color: color.color().into(),
        offset: point(px(0.0), px(y)),
        blur_radius: px(css_blur / 2.0),
        spread_radius: px(spread),
        inset: false,
    }
}

/// CSS `inset 0 1px 0 <colour>`.
fn top_highlight(color: Tint) -> BoxShadow {
    BoxShadow {
        color: color.color().into(),
        offset: point(px(0.0), px(1.0)),
        blur_radius: px(0.0),
        spread_radius: px(0.0),
        inset: true,
    }
}

/// The part of an outer shadow that falls below the element's bottom edge.
fn ground_shadow(shadow: BoxShadow, radius: f32) -> Div {
    let reach = f32::from(shadow.offset.y) + 3.0 * f32::from(shadow.blur_radius);
    let drop = (1.0 - f32::from(shadow.offset.y) - f32::from(shadow.spread_radius)).max(0.0);
    div()
        .absolute().left(px(-reach - 1.0)).right(px(-reach - 1.0))
        .top(relative(1.0)).mt(px(1.0)).h(px(reach))
        .overflow_hidden()
        .child(
            div()
                .absolute().left(px(reach)).right(px(reach))
                .top(px(drop - 2.0 * reach)).h(px(2.0 * reach))
                .rounded(px(radius))
                .shadow(vec![shadow]),
        )
}

fn paper(t: &Tokens) -> Div {
    div()
        .rounded(px(SHEET_RADIUS))
        .bg(t.sheet.color())
        .border_1()
        .border_color(t.sheet_edge.color())
        .shadow(vec![top_highlight(t.sheet_highlight)])
        .child(ground_shadow(soft_shadow(t.sheet_shadow, 12.0, 40.0, -16.0), SHEET_RADIUS))
}
```

What differs from CSS (B, all **run**):

1. `blur_radius` is the Gaussian sigma. CSS `blur 40px` is sigma 20, so pass half.
2. An outer shadow is painted under the whole element, not only outside its box. Paper is translucent, so a shadow set on the paper darkens the paper (light: `#F6FCFA` became `#EFF6F5` on a small sample; larger paper darkens more).
3. When the unblurred shadow rectangle does not intersect the clip region, GPUI draws none of the shadow. `ground_shadow` therefore places the caster 5px lower than CSS for the paper shadow and 1px lower for the overlay shadow.

Also: paper must not use `overflow_hidden()`, or the shadow hanging below it is clipped; wrap the content in an inner element when it needs clipping. `ground_shadow` suits a shadow with a negative spread only. In the dark group the shadow is weak (3–7 levels per channel below the field), so paper is told from the field by its fill and edge (F).

Last verified: 2026-11-18 against [devsweep#5][spike] (rows B and F).

### General GPUI surfaces (opaque and semantic-ink)

Opaque multi-surface workbenches — including `style:ink-paper` (`semantic-ink` model) and standard opaque desktop tools (for Windows 11 Mica or OS-native glass, use the `System-backdrop Fluent/Mica surfaces` subsection above) — do not draw a blob field or `ground_shadow`. They express hierarchy through stepped opaque fills, 1px hairline rules, and typography.

| Surface or role | GPUI recipe | Status |
| --- | --- | --- |
| Stepped opaque grounds (`canvas`, `surface`, `surface-raised`) | Paint the window root with `bg(t.canvas)` on `WindowBackgroundAppearance::Opaque`; paint sidebars, cards, callouts, and headers with `bg(t.surface)` plus optional `border_1().border_color(t.border_subtle)`; paint hovered rows, active nav items, popovers, and elevated panels with `bg(t.surface_raised)`. | **source** (`bg`, `border_1`, `border_color` in `gpui_macros`); composition 未验证 |
| Semantic ink families (`-fill`, `-text`, `-wash`) | Pair filled actions `bg(t.<fam>_fill)` with `text_color(t.on_accent)`. Use `text_color(t.<fam>_text)` on `canvas`, `surface`, `surface-raised`, or `bg(t.<fam>_wash)` badges. Keep `-fill` (`>= 3:1`) and `-text` (`>= 4.5:1`) distinct as gated by `semantic-ink`. | 未验证 |
| Form control boundaries vs dividers | Use `border_1().border_color(t.control_edge)` on enabled inputs, checkboxes, radios, and switches (`>= 3:1`). Reserve `border_subtle` for decorative dividers and `subtle` for disabled cues paired with non-colour indicators. | 未验证 |
| Overlays, menus, and tooltips (opaque) | Paint overlays with an opaque fill (`t.surface_raised` or the entry's surface token) and `border_1().border_color(t.border_subtle)` instead of backdrop blur. Clear default outer shadows with `.shadow_none()` when avoiding shadow halo artifacts (for Mica or translucent windows, follow `System-backdrop Fluent/Mica surfaces` above). | **source** (`shadow_none` in `gpui_macros`); visual composition 未验证 |
| Focus ring (opaque controls) | Draw a 2px inset `BoxShadow` or tinted border in `t.accent_fill` (or the entry's focus colour) inside `.focus_visible(...)` (section 5), keeping the indicator immediate and unclipped. | **source** (`focus_visible` in `div.rs`, `BoxShadow` in `style.rs`); 未验证 |

Last verified: 2026-12-16 against [styles.rs][g-macros], [style.rs][g-style] and [div.rs][g-div] (**source**; opaque and `semantic-ink` GPUI surfaces have not been verified in a local visual spike).

## 5. Component states and motion

Build every state that [design-system-core.md](design-system-core.md) section 4 lists: default, hover, focus-visible, active, disabled, loading, error.

| State | GPUI | Status |
| --- | --- | --- |
| Hover | `.hover(\|style\| style.bg(...))`. Change the fill, not the size. | **source**. The spike's secondary button uses it; the hover state was not captured as evidence. |
| Active / pressed | `.active(\|style\| ...)` on an element that has `.id(...)`. `Div` has no scale transform at `v0.3.0` (`Transformation` exists for `svg()` only), so the entry's `press-scale` becomes a fill change. | **source**; 未验证 at runtime |
| Focus-visible | `.track_focus(&handle)` and a tab stop (`.tab_index(0)`), then `.focus_visible(\|style\| ...)` with the ring from section 4. It applies only while the user navigates by keyboard. | **source**; 未验证 at runtime. The spike drew its ring with `.when(handle.is_focused(window), ...)`. |
| Disabled | No built-in disabled state on `div`. Keep a `disabled` flag: attach no click handler, skip the hover style, lower the emphasis with tokens, use `cursor_not_allowed()`, and keep the control out of the tab order. | 未验证 |
| Loading | Keep the component size. A spinner uses `with_animation`, under the reduced-motion rule below. | 未验证 |
| Error | Colour plus text or an icon. Colour alone is not an error signal. | 未验证 |

Last verified: 2026-12-16 against [div.rs][g-div] (`hover`, `focus`, `in_focus`, `focus_visible` on `InteractiveElement`; `active` on `StatefulInteractiveElement`).

Motion:

- Wrap an element with `.with_animation(id, Animation::new(duration).with_easing(...), |element, delta| ...)`. Write the motion spec from [implementation.md](implementation.md) first.
- `with_animation` reads `App::reduce_motion()` itself: when the flag is set, a one-shot animation renders its end state, a repeating one renders its start state, and no frames are scheduled.
- The flag defaults to `false`, and GPUI does not set it from the operating system at `v0.3.0`. Read the system setting at startup and when it changes, then call `cx.set_reduce_motion(...)`. Until the application does this, "respects reduced motion" is false. On Windows, see [gpui-windows.md](gpui-windows.md) section 3 for documented Win32/WinRT system queries; other operating systems are outside GPUI and 未验证 here.
- Focus indicators never animate. Keyboard state changes do not animate.

Last verified: 2026-12-16 against [animation.rs][g-anim] and [app.rs][g-app] (**source**; no animation was run in the spike).

### Upstream `v0.3.0` springs and `gpui-kit v1.1.0` motion

Always run the `cargo metadata` source probe (section 2) before calling any motion primitive below; do not assume symbols exist on older `gpui` or `gpui-kit` releases.

- **Upstream `zed-industries/gpui` `v0.3.0` springs & pacing**: `crates/gpui/src/spring.rs` adds analytical damped harmonic springs (`SpringConfig`, `SpringState`, `step`, and velocity-preserving retargeting via `step_ramp`). `elements/animation.rs` extends `AnimationExt` with `with_spring<T>` and chained `with_animations`, plus `Animation::with_max_fps`, `with_steps`, `repeat_synced`, and built-in easing helpers (`ease_out_quint`, `pulsating_between`). Custom active-state indicators can paint inside `canvas()` (`elements/canvas.rs`). Raw upstream GPUI still does **not** auto-sync OS reduced motion—applications without `gpui-kit` must read the OS preference and call `cx.set_reduce_motion(...)` themselves (**source**; runtime 未验证).
- **`longbridge/gpui-kit` `v1.1.0` motion & auto OS `reduce_motion`**: `gpui_base::motion` (introduced in `v1.0.0`, retained at `v1.1.0`) provides `Presence` / `PresencePhase` (enter/exit mount lifecycle), `MotionReveal`, `Sequence`, `Stagger` / `StaggerOrigin`, `Keyframes`, `Easing::cubic_bezier`, `MotionTransform`, and `Interpolate`. `gpui_base::reduce_motion` automatically synchronizes OS reduced-motion preferences during `gpui_base::init` / `gpui_component::init` (macOS `NSWorkspace`, Windows `SPI_GETCLIENTAREAANIMATION`, Linux XDG Desktop Portal `org.freedesktop.appearance` `reduced-motion`) and exposes `set_reduce_motion_preference` for in-app overrides. `gpui_component::theme::motion::MotionTokens` centralizes duration, easing, control/displacement spring presets, and travel distances on the theme, alongside built-in waiting components `Shimmer` (`ShimmerStyle`), `Skeleton`, and `Spinner` (**source**; runtime 未验证).

Last verified: 2026-12-24 against [spring.rs][g-spring], [animation.rs][g-anim], [canvas.rs][g-canvas], [motion.rs][kit-base-motion], [reduce_motion.rs][kit-base-reduce-motion], [theme/motion.rs][kit-theme-motion], [shimmer.rs][kit-shimmer], [skeleton.rs][kit-skeleton], [spinner.rs][kit-spinner] and [STYLING-AND-MOTION.md][kit-motion-docs] (**source**; all `v0.3.0` and `v1.1.0` motion APIs are 未验证 at runtime on Windows, macOS, and Linux).

### Cross-Stack Motion Translation (Web ↔ GPUI)

When adapting Web motion patterns documented in [motion-libraries.md](motion-libraries.md) (including its **Motion Frequency Gate** and single-focal restraint) to a GPUI desktop app, translate intent honestly onto native `v0.3.0` / `v1.1.0` primitives instead of faking browser CSS or shaders:

| Web motion pattern | Honest GPUI native translation (`v0.3.0` / `v1.1.0`) | Status |
| --- | --- | --- |
| Interruptible springs & sliding active indicators | `AnimationExt::with_spring<T>` backed by `SpringConfig` / `SpringConfig::step_ramp` (velocity-preserving retargeting), calibrated with `gpui_component::theme::motion::MotionTokens`. Keep `100+/day` shortcuts and tab flips instantaneous (`0ms`). | **source**; runtime 未验证 |
| Enter / exit panels, dialogs, drawers & staggered reveals | `gpui_base::motion::Presence` (`PresencePhase`), `MotionReveal`, `Sequence`, `Stagger` (`StaggerOrigin`), and `Keyframes`. Never stagger dense data tables on reload. | **source**; runtime 未验证 |
| Text shimmer & AI waiting / loading states | `gpui-kit` `Shimmer` (`ShimmerStyle`), `Skeleton`, `Spinner`, or bounded `canvas()` + `Animation::with_max_fps` active only while awaiting completion. | **source**; runtime 未验证 |
| One-shot click ripples or active-only border sweeps | Self-terminating `canvas()` + `with_animation` triggered strictly on real user interaction or active processing and stopping immediately when complete. | **source**; runtime 未验证 |
| Animated numbers / metric counters | Tabular figures (`tabular-nums` via `tnum` `FontFeatures`, section 6) paired with `gpui_base::motion::Interpolate` or `with_spring` so digit columns never jitter. | **source**; runtime 未验证 |

- **Non-portable GPUI red lines (do NOT direct-port from Web)**:
  - **WebGL / Three.js shader backgrounds and custom GPU fragment effects**: GPUI has no browser WebGL pipeline; use opaque stepped surfaces or OS **System Backdrop** ([desktop-materials.md](desktop-materials.md)) instead.
  - **SVG `feColorMatrix` Gooey metaball filters**: GPUI's SVG path does not run browser filter-graph compositing.
  - **Per-element CSS `backdrop-filter` liquid refraction ripples**: GPUI lacks element-level `backdrop_blur` / `backdrop_filter` (section 2); never fake element blur on translucent cards.
  - **3D CSS perspective card flips**: GPUI has no 3D CSS perspective transform pipeline.
  - **General 2D CSS transforms on `Div`**: at `v0.3.0`, `Div` has no general 2D scale or rotate transform (`Transformation` exists for `svg()` only); treat `gpui_base::motion::MotionTransform` as a probe-required `gpui-kit` capability (`cargo metadata`, section 2) rather than an assumed upstream `Div` primitive.
- **Independent hard constraints & evidence boundaries**:
  - **Active-only lifecycle & Track B idle-frame budget**: bind every GPUI animation strictly to real user interaction or active async processing and stop immediately upon completion; zero idle ambient loops so release builds stay within the **Track B** `<= 1` idle presented frame per `60s` budget (section 9).
  - **No upstream GPUI forks (`ADR-0005`)**: never fork, vendor, or privately patch upstream GPUI (`gpui`, `gpui_platform_windows`, `gpui_renderer_d3d11`) to replicate Web effects.
  - **Never waivable via `DA13`**: both the Track B `<= 1` idle frame / `60s` budget and the `ADR-0005` no-fork boundary are independent native hard constraints and can **never** be waived or bypassed via a `DA13` Reflex waiver in `DESIGN.md`.
  - **Honest native review status (`unverified`)**: when Track B idle-frame measurement evidence is missing during native-window verification or fresh-context review, record the motion check as `unverified` (never pass from source inspection alone).

Last verified: 2026-12-24 against [spring.rs][g-spring], [animation.rs][g-anim], [canvas.rs][g-canvas], [svg.rs][g-svg], [motion.rs][kit-base-motion] and [STYLING-AND-MOTION.md][kit-motion-docs] (**source**; cross-stack GPUI motion recipes are 未验证 at runtime).

## 6. Fonts and icons

- Embed the open font that the entry names. Load it once at startup: `cx.text_system().add_fonts(vec![Cow::Borrowed(include_bytes!(...))])?`. Handle the `Err`: fall back to the system UI font, and say so in the report. Then use `.font_family("<family name>")`. (D, **run**: Figtree registers under the family name `Figtree`.)
- Ship the font's licence text beside the font file, and add the font to the project's third-party notices. Do not embed a licensed brand font ([brand-boundary.md](brand-boundary.md)).
- Variable font weights snap to named instances. With the Figtree variable font, 400, 600, and 700 each render on their own, and 650 renders exactly as 700. Write the entry's 650 title role as 600, and record that in `Known Gaps`. (D, **run**)
- Tabular figures: `.font_features(FontFeatures(Arc::new(vec![("tnum".into(), 1)])))`. (D, **run**)
- Chinese text: do not embed a CJK font for this. On Windows, when a font lists fallbacks, `gpui_platform_windows` maps those families first and then appends the system font fallback (`GetSystemFontFallback`), so glyphs missing from the Latin face come from a system font. This is **source** only. The spike window rendered Chinese labels under `Figtree`, but which face they used was not recorded, so the result is 未验证. Name preferred CJK families explicitly with `FontFallbacks::from_fonts(...)`, and attach the same fallbacks to a user-chosen custom family as to the default one.
- Probe a family before you rely on it. `TextSystem::resolve_font` does not report a missing family; it resolves to some other face. Treat a family as installed only when the face it resolves to carries that family name, and cache the answer once per process (**source** for the signatures; **run** (stock gpui-pre 0.3.15) for the silent fallback):

  ```rust
  fn family_installed(name: &str, cx: &App) -> bool {
      let system = cx.text_system();
      let id = system.resolve_font(&font(name.to_owned()));
      system.get_font_for_id(id).is_some_and(|face| face.family.as_ref() == name)
  }
  ```

- Weights on stock DirectWrite: use `FontWeight::NORMAL` (400) and `FontWeight::SEMIBOLD` (600) only, and never `FontWeight::MEDIUM` (500). Without a variable-`wght` DirectWrite patch, 500 on `Microsoft YaHei UI` and on single-weight CJK faces collapses to 400 or jumps unpredictably. Carry hierarchy with size steps and `ink` / `muted` instead (**run** (stock gpui-pre 0.3.15)). The older advice to prefer 500 over 600 for mixed Latin/CJK came from a third-party app on patched `gpui-pre`; it stays 未验证 and applies only to such a patched engine, which you find by probing (section 2).
- Cross-stack typography, dark-mode halation, and `DA11` boundary: read [typography-system.md](typography-system.md) on demand for **Modular Type Scale**, CJK mixed-script **Orphan-Unit Binding**, and Measured-vs-Preferred typography hygiene. Note the stack split on dark-background halation compensation: while Web or macOS CoreText may bump subdued text to `500` on a real medium face, stock Windows DirectWrite bans `FontWeight::MEDIUM` (500). Under Windows DirectWrite's two-weight rule, **headline metric / KPI values governed by `DA11` (weight ceiling `<= 500`, `>= 2.5x` body size, `tabular-nums` via `FontFeatures` `tnum`) MUST stay at `FontWeight::NORMAL` (400)**—compensate dark-ground halation via scale (`>= 2.5x`) and higher ink luminance rather than bumping to `600`. Reserve `FontWeight::SEMIBOLD` (600) strictly for text roles with no stricter role weight cap (section headings, emphasized labels, primary actions). Pair Locale-grouped `FontFallbacks`, `FontFeatures` (`tnum`), and `gpui-kit` root `window.set_rem_size(cx.theme().font_size)` (section 10; runtime desktop rem scaling does not change Web `1rem = 16px` static `DESIGN.md` validation). API primitives (`FontFallbacks`, `FontFeatures`, `set_rem_size`) are **source**-verified; cross-stack `DA11` dark-mode compensation and CJK orphan-unit wrapping remain **未验证** at runtime.
- A single-weight custom family (one that ships one weight, such as a CJK face named `… Medium`) cannot render bold: GPUI's DirectWrite path does not synthesize it. Two adjacent levels in one container must then differ by a size ratio `>= 1.25`, by `ink` versus `muted`, or by at least 2 px plus owning their own first line; weight only reinforces (**run** (stock gpui-pre 0.3.15)).
- For the Windows family chain, CJK fallback order, the `tnum` and `line_height` baseline, and documented Win32/WinRT queries, read [gpui-windows.md](gpui-windows.md) section 3 on demand.
- Icons: `svg().path("<asset path>")` or `svg().data(bytes)`, sized with `.size(px(...))` and coloured with `.text_color(...)`, so a monochrome icon follows the text colour as `currentColor` does. One set, one stroke width ([design-system-core.md](design-system-core.md), Icons). An icon-only control needs an accessible name. `svg()` was not run in the spike: 未验证.

Last verified: 2026-11-18 against [devsweep#5][spike] (row D). Last verified: 2026-12-16 against [text_system.rs][g-text], [direct_write.rs][g-dwrite], [svg.rs][g-svg], and [font_fallbacks.rs][g-fontfallbacks] (`FontFallbacks::from_fonts`, `resolve_font(&self, font: &Font) -> FontId`, `get_font_for_id(&self, id: FontId) -> Option<Font>`).

## 7. Layout

- In `style:airy-glass`, the field is the window's first child and fills it; papers are its siblings on top, with a gap of at least `spacing.md` between papers and between a paper and the window edge, at least two papers sitting directly on the field, and wells grouping content inside each paper without nesting papers. In opaque multi-surface entries such as `style:ink-paper`, the window root paints `canvas` directly and structures panes with `surface`, `surface-raised`, and `border-subtle` dividers (未验证).
- Set a default size and a minimum size in `WindowOptions` (`window_bounds`, `window_min_size`). The spike used 1280×1040 logical pixels by default and a 960×600 minimum; these are its choices, not tokens.
- GPUI lengths are logical pixels. At 125% scaling a 1px border is one physical pixel (B, **run**). Other scale factors are 未验证.
- Blob centres are percentages and blob radii are fixed pixels. When the window widens from 960 to 1600, the blobs stay in their corners and the middle shows the plain gradient; nothing shifts or clips (A, **run**, measured after the resize; a continuous drag was not observed).
- Desktop workbenches using `style:native-glass` follow the chrome geometry (`40 px` / `32 px` title strip, `232 px` sidebar collapsing below `760 px`), `3 px` left-edge joined accent selection pill, `64 px` setting cards, and whole-row expanders in [desktop-shell-settings.md](desktop-shell-settings.md), paired with the cross-platform material matrix in [desktop-materials.md](desktop-materials.md) (**未验证**).
- Narrow window: below the width at which two papers no longer fit, stack the papers in one column and keep the gaps, so the field still shows. Choose the layout from the window's width in `render`. Set `window_min_size` no smaller than the narrowest width you have checked. The one-column layout in GPUI is 未验证.

Last verified: 2026-11-18 against [devsweep#5][spike] (rows A and B). Last verified: 2026-12-16 against [platform.rs][g-platform] (`window_min_size`).

### Runtime pitfalls

| Pitfall | Mechanism | Mitigation | Status |
| --- | --- | --- | --- |
| Duplicate `.hover()` panics in debug builds | `InteractiveElement::hover` asserts `debug_assert!(self.interactivity().hover_style.is_none(), "hover style already set")`. Calling `.hover(...)` at a call site on top of a helper that already sets hover panics in debug builds. | Pass hover tokens or styles into shared builders as parameters instead of chaining a second `.hover(...)`. | **source**; Last verified: 2026-12-16 against [div.rs][g-div] |
| `img()` percentage sizing interacts with automatic aspect-ratio fallback | In `img.rs`, `Img::request_layout` assigns `style.aspect_ratio` from the decoded image dimensions whenever unset, and computes an `Auto` axis from the opposite axis only when that axis is `DefiniteLength::Absolute`—otherwise it falls back to the raw decoded pixel size. Percentage sizing inside fixed-height containers can expand beyond the container along the source aspect ratio. | Give `img()` explicit logical pixel sizes (`w(px(...)).h(px(...))`) paired with `object_fit(...)`. | **source** for `img.rs` sizing logic (Last verified: 2026-12-16 against [img.rs][g-img]); fixed-height container overflow symptom 未验证 (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI) |
| `absolute().inset_0()` probe inside `overflow_y_scroll()` creates phantom scroll | A scrollable `Div` computes `content_size` from the min/max bounds of all children and then adds container `padding_size` onto `content_size` before subtracting `bounds.size` (`padded_content_size - bounds.size`). An `absolute().inset_0()` child matches `bounds.size`, turning container padding into phantom scroll overflow. | Read the viewport rectangle from `ScrollHandle::bounds()` (or measure an ancestor outside the scroll container) instead of placing an `inset_0()` probe inside it. | **source**; Last verified: 2026-12-16 against [div.rs][g-div] |
| `WindowKind::PopUp` 7 px invisible border on Windows | On Windows, popup windows can carry a 7 px invisible non-client border on all four sides, throwing off outer-rect alignment. At `v0.3.0`, `gpui_platform_windows/src/window.rs` creates `WindowKind::PopUp` with `WS_EX_TOOLWINDOW \| WS_EX_TOPMOST` and `WINDOW_STYLE(0x0)` and computes `WindowBorderOffset` dynamically from `GetWindowRect - GetClientRect`, so the 7 px figure is not confirmed by upstream source. | Position and size popups relative to client-area bounds and probe your resolved `gpui_platform_windows` implementation rather than assuming zero border offset. | 未验证 (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI; `gpui_platform_windows` popup creation checked — Last verified: 2026-12-16 against [window.rs][g-win-window]) |
| `use super::*;` in test modules shadows `#[test]` with `gpui::test` | `crates/gpui/src/gpui.rs` exports `gpui_macros::test` at the crate root, and `gpui-kit` preserves `#[gpui_kit::test]` through its wildcard facade. When a parent module has `use gpui::*;` (or `use gpui_kit::*;`), `use super::*;` inside `#[cfg(test)] mod tests` imports `test` and shadows Rust's standard `#[test]` attribute. | Import items explicitly in test modules instead of `use super::*;`, or write `#[core::prelude::v1::test]` vs `#[gpui::test]` explicitly. | **source**; Last verified: 2026-12-16 against [gpui.rs][g-gpui] and [kit/lib.rs][kit-lib] |
| Uncached parent `cx.notify()` does not repaint a `.cached(...)` child view | `ViewElement` (`Entity::cached` / `AnyView::cached`) reuses the previous frame's prepaint whenever `bounds`, `content_mask`, and `text_style` match, `!window.dirty_views.contains(&entity_id)`, and `!window.refreshing`. Calling `cx.notify()` on an uncached parent sets neither `window.refreshing` nor the child's dirty flag. | Notify the cached child entity explicitly when shared state (theme, selection, data) changes, reflect the state in its cache key, or call `window.refresh()`. | **source**; Last verified: 2026-12-16 against [view.rs][g-view] |
| A custom title bar inside `.cached(...)` loses caption hit-testing | `Window::reuse_prepaint` and `Window::reuse_paint` replay hitboxes, tooltips, element states, listeners, tab stops, and the scene, but never re-push `window_control_hitboxes`, which only a painting element adds. A cached title bar therefore stops answering `WM_NCHITTEST` with its `WindowControlArea` codes, which breaks dragging and Snap Layouts. | Never wrap the title-bar view in `.cached(...)`. | **source** (same reuse code at `v0.3.0` and in `gpui-pre` 0.3.15); uncached title bar **run** (stock gpui-pre 0.3.15): 5/5 `WM_NCHITTEST` probes and double-click maximize/restore. Last verified: 2026-12-16 against [window.rs][g-window] |
| A cached page host drops its accessibility subtree | The same reuse path has no accessibility step, so a frame that reuses a cached host (same bounds, for example after a dock folds) leaves that host's AccessKit nodes out of the UI Automation tree until it paints again. | When shell layout changes while a cached host keeps its size, `cx.notify()` the host as well. Verify with a UI Automation snapshot (section 9). | **source**; **run** (stock gpui-pre 0.3.15): a nine-page UI Automation snapshot compare reported `unexpected = 0` after the fix. Last verified: 2026-12-16 against [window.rs][g-window] |
| `gpui-component` `Label::new` IDs collide in shared helpers | `Label::new` is `#[track_caller]` and defaults its id to `ElementId::CodeLocation(*Location::caller())`. Every label a shared row helper builds from one call site gets the same id, and the duplicates silently drop UI Automation `Text` nodes. | Chain `.id(key)` with a stable key; prefix keys with a page scope when several pages share one host, so focus handles do not leak between pages. | **source**; **run** (stock gpui-pre 0.3.15). Last verified: 2026-12-16 against [label.rs][kit-label] |
| `gpui-component` `Button` already sets its hover | `Button::render` calls `.hover(...)` on its own element, and `Button` implements `InteractiveElement`, so a `.hover(...)` chained onto a `Button` from outside collides with it (see the first row). | Put hover, press, and disabled fills in one shared button constructor or in theme slots. For a secondary button's stronger bottom edge, use a zero-blur inset `BoxShadow` with `offset: point(px(0.), px(-1.))` inside the button's own clip; do not add a second hover. | **source**; **run** (stock gpui-pre 0.3.15). Last verified: 2026-12-16 against [button.rs][kit-button] |
| `.dropdown_menu(...)` menus carry a shadow you cannot remove | `gpui-component` `PopupMenu` styles its container with `popover_style(cx)`, which applies `popover_shadow`. A `.shadow_none()` on the trigger or wrapper does not reach it, and over dark Mica the shadow drew bright halos. | Draw menus on `Popover::new(...).shadow_none()` with an opaque `flyout` fill, 1 px `stroke-strong`, 8 px radius, `Role::Menu` / `Role::MenuItem`, and ↑ ↓ Enter Space Escape with focus returning to the trigger. Because `gpui-component` `popover_style` draws no border of its own (its 1 px hairline ring comes from `popover_shadow`), calling `.shadow_none()` on a popover-styled surface requires adding an explicit `border_1().border_color(...)` (whereas `Tooltip` already ships `border_1()`). Ban `.dropdown_menu(` in the style guard (section 9). | **source**; **run** (stock gpui-pre 0.3.15): seven menus replaced, no halo in light or dark Mica. Last verified: 2026-12-16 against [dropdown_button.rs][kit-dropdown], [popup_menu.rs][kit-popup] and [styled.rs][kit-styled] |
| `Button::tooltip("...")` injects `shadow_md()` | The string shortcut builds `Tooltip::new(...)` inside `Button`, and `Tooltip` renders with `.shadow_md()`, so per-call styling never sees it. | Keep one shared flat-tooltip helper (`Tooltip::new(text).shadow_none()`, opaque `tip`, 1 px `sheet-edge`, 4 px radius) mounted on an outer wrapper; the wrapper also lets a disabled button show why it is disabled. Allow `Tooltip::new(` only in that helper. | **source**; **run** (stock gpui-pre 0.3.15). Last verified: 2026-12-16 against [button.rs][kit-button] and [tooltip.rs][kit-tooltip] |
| Nested scroll axes fight over the wheel | A vertical page scroll and a horizontal table scroll both react to the wheel, so a narrow viewport hijacks one with the other; `.min_w_0()` chained after an outer cell's `.min_w(...)` cancels the table's minimum width. | Give both scroll containers `.restrict_scroll_to_axis()`. Keep `.min_w(...)` on outer table cells and do not chain `.min_w_0()` after it. | **source** (`restrict_scroll_to_axis` in `div.rs`); **run** (stock gpui-pre 0.3.15). Last verified: 2026-12-16 against [div.rs][g-div] |
| Translucent chart canvas under Mica or a `scrim` | A plot area with a translucent fill lets the wallpaper (Mica) or a modal `scrim` show behind curves and grid lines. | Paint every plot area with opaque `sheet-solid` (`alpha == 1.0`) in both material modes and gate it in the token tests (section 9). | **run** (stock gpui-pre 0.3.15): 95.8% of sampled plot pixels matched `sheet-solid` exactly. |
| `gpui_kit::open_window` is async and cancels when its `Task` is dropped | At `v1.1.0`, `gpui_kit::open_window` returns `Task<Result<(AnyWindowHandle, Entity<V>)>>` with a `build: ... + 'static` bound. Dropping the pending `Task` before completion cancels window creation, and borrowed startup state fails the `'static` bound. | Move owned or `Arc`-wrapped state into the `'static` builder and `.await`, store, or `.detach_and_log_err(cx)` the returned `Task`. | **source**; runtime 未验证. Last verified: 2026-12-24 against [kit/lib.rs][kit-lib] |
| `Colorize::mix` weights `other` while `mix_oklab` weights `self` | In `crates/component/src/theme/color.rs`, `Colorize::mix` (via `Hsla::mix`) weights `other` by `factor` across all four H/S/L/A channels (`0.0` = `self`, `1.0` = `other`), whereas `mix_oklab` weights `self` by `factor`. Mixing up the two argument conventions inverts derived washes and hover tints. | Keep explicit weight conventions per helper and unit-test derived token fills whenever calling `Colorize::mix`, `Hsla::mix`, or `mix_oklab`. | **source**; runtime 未验证. Last verified: 2026-12-24 against [color.rs][kit-color] |

## 8. Window material

The default depends on the track chosen in section 4:

- **System-backdrop track (desktop glass default)**: the window requests `MicaBackdrop` only when the R1 table in [gpui-windows.md](gpui-windows.md) section 1 resolves Mica (Windows 11 build `>= 22621`, no high contrast, transparency allowed). Everywhere else it is `Opaque`, the root paints the solid `window-bg`, and every translucent token is pre-composited onto its parent so each surface has `alpha == 1.0` (an `opaque()` token set). Under Mica the root is transparent and the neutral layers sit on the system material. (**run** (stock gpui-pre 0.3.15): foreground Mica in light and dark, and a flat opaque fallback with a zero-pixel background difference.)
- **Opt-in HyperGlass track**: follows the cross-platform capability and override rules in [desktop-materials.md](desktop-materials.md) and appearance settings schema in [desktop-shell-settings.md](desktop-shell-settings.md), plus the 9-row Windows R1 table and Win10 layered fallback in [gpui-windows.md](gpui-windows.md) sections 1 and 6. Per **ADR-0005**, probe your resolved `directx_renderer.rs` via `cargo metadata` first: at `gpui v0.3.0`, `gpui_renderer_d3d11/src/directx_renderer.rs:1085` uses `CreateTargetForHwnd(hwnd, false)` (`topmost = false`), which conflicts with mounting a second `topmost = false` external `DirectComposition` target on the same `HWND`; never fork GPUI, and fail closed to `MicaBackdrop` or `Opaque` when fork-free mounting is unavailable. On viable targets, starts on a safe `MicaBackdrop` or `Opaque` placeholder until `Running` (**未验证**; `observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI`), and unconditionally yields to `Opaque` under High Contrast, Reduce Transparency, OLED Pure Black (`theme = "black"`), or capture failure.
- **Synthesized `style:airy-glass` track**: the window is `WindowBackgroundAppearance::Opaque`, and the application paints an opaque field. That material does not depend on the system backdrop: with the field at alpha 1, none of the values below changes the interface. (E, **run**) The system backdrop is not where this look comes from; do not use it to make paper look frosted.
- Use only the public API: `WindowOptions { window_background, .. }` and `window.set_background_appearance(...)`. Do not vendor or patch a platform crate for looks.
- The public API returns nothing, so the application cannot tell whether the material took effect. Decide from conditions you can read: the OS build, the system transparency setting, high contrast, an in-app reduce-transparency choice, and a composited swap chain.
- Switching `Mica -> Opaque` at runtime: the `Opaque` arm of `set_background_appearance` on Windows only calls `set_window_composition_attribute(hwnd, build_number, None, 0)` at `v0.3.0` (and the 3-argument `set_window_composition_attribute(hwnd, None, 0)` at historical `322cd509` / `gpui-pre-windows` 0.3.15); neither resets `DWMWA_SYSTEMBACKDROP_TYPE` (**source**), so the DWM attribute still reads back `2` after the switch (**run** (stock gpui-pre 0.3.15)). Make the switch visible without a restart by repainting the root solid (`RootPlugin`, section 10) and swapping in the `opaque()` token set together. Do not read the stale attribute as a failed switch. Writing `DWMSBT_NONE` through `DwmSetWindowAttribute` yourself is documented but was not run (未验证).
- Luminance check before shipping a translucent synthesized field over a backdrop: put a black surface and then a white surface behind the window and read the same field pixel on both. If the backdrop can darken the field below the contract's lightness, use `Opaque`. In the spike, `Blurred` with the light field at alpha 0.9 measured a relative luminance of 0.7184 and 0.6992 over black, against the devsweep project's own 0.70 floor. That is no margin.
- macOS and Linux (architecture reference, 未验证): macOS can use `Blurred` (an `NSVisualEffectView` vibrancy) with the same transparent root and neutral layers, falling back to `Opaque` under Reduce Transparency or Increase Contrast; Linux keeps `Opaque` with the same neutral layers, since Wayland and X11 compositors share no blur protocol.

Measured on Windows (E, **run**):

| Value | Result |
| --- | --- |
| `Opaque` | The field is exactly as painted. |
| `Transparent` | Plain alpha: black behind the window shows as black. |
| `Blurred` | The backdrop shows through the client area, blurred, with no tint. Still shows when the window loses focus. |
| `MicaBackdrop`, `MicaAltBackdrop` | Samples the wallpaper, not the content behind the window. Follows the system app mode, not the application's theme. Turns into a flat colour when the window loses focus. |
| `Blurred` or Mica with DirectComposition disabled | No effect: transparent areas are black. |

Apply the [material decision](desktop-materials.md#material-decision) to both tracks. When forced `Opaque`, use `opaque()` for system-backed surfaces. Flatten airy `sheet-solid` (ordinary alpha `0.96`) against an opaque parent for paper and overlays. Require final `alpha == 1.0` on both tracks. GPUI has no API for either setting at `v0.3.0`; query the operating system. An in-app reduce-transparency switch ran (**run** (stock gpui-pre 0.3.15)). The system transparency effects switch turned off and Windows high contrast turned on were not run: 未验证. On Windows, read [gpui-windows.md](gpui-windows.md) section 1 (the R1 material table, the build `>= 22621` guard, four-moment `DWMWA_USE_IMMERSIVE_DARK_MODE` sync, shadow-free overlays) and section 3 (documented Win32/WinRT queries) on demand.

Last verified: 2026-11-18 against [devsweep#5][spike] (row E). Last verified: 2026-12-16 against [platform.rs][g-platform] and [window.rs][g-win-window] (`set_background_appearance`, `Opaque` arm).

## 9. Verify

These steps replace the browser steps in [implementation.md](implementation.md) section 5. Compile success is not visual verification.

1. Build and run the application.
2. Take native screenshots at the default window size and at the minimum width, once in the light group and once in the dark group: four screenshots (or two screenshots for a single-mode `DESIGN.md`). Wait one frame after launch, because images decode in the background. On Windows, follow the dual-track protocol in [gpui-windows.md](gpui-windows.md) section 4: Track A (non-activating `HWND_BOTTOM | SWP_NOACTIVATE`, isolated app data, WGC/`PrintWindow` capture, `UIAutomationClient` audit) for opaque colours, layout, and the accessibility tree; Track B (foreground, unobstructed, a `PER_MONITOR_AWARE_V2` capture host, DWM read-back, title-bar tint sampling) for any Mica screenshot and for frame counts. An inactive Mica window shows a flat colour by design, so a Track A capture never proves Mica.
   - **Optional `gpui_kit::driver` offscreen capture (macOS / Linux only)**: in `gpui-kit` `v1.1.0`, `gpui_kit::driver` (`--features driver` under `debug_assertions`, activated by `GPUI_KIT_DRIVER=stdin|socket:<path>`, with `deny_input(window)` for input isolation) supports scripted automation and offscreen screenshots/recordings on macOS (**Metal**) and Linux (**WGPU**) only. Windows has **no offscreen renderer** in `gpui_kit::driver`, so Windows verification must keep the Track A / Track B dual-track native desktop protocol (pair `v1.1.0` `accessibility_id` on labeled components with Track A `UIAutomationClient` snapshot comparisons) (**source**; runtime **未验证**. Last verified: 2026-12-24 against [driver.rs][kit-driver], [button.rs][kit-button] and [input.rs][kit-input]).
3. When the entry ships a reference page (`assets/reference/<slug>/index.html` in the skill directory; `style:native-glass`, `style:airy-glass`, and `style:ink-paper` ship one, as does `style:scandinavian`), open it in a browser at the same sizes and take the same screenshots. Put each pair side by side and walk the entry's checklist:
   - For `style:native-glass` (`native-glass` model):
     - Does hierarchy come from neutral translucent washes (`content-bg`, `tile-bg`, `card-bg`, `bar-bg`) and crisp `1 px` hairlines rather than gradient blobs or card shadows?
     - Do enabled form controls use `control-edge` (`>= 3:1`) while `border` and `divider` stay decorative, and do selected navigation/list rows render the `3 px` left-edge joined accent pill?
     - Are menus, popups, tooltips, and chart plot areas opaque (`alpha == 1.0`) under overrides, Windows 10, and OLED Pure Black (`theme = "black"`), and does OLED Pure Black resolve `#000000` with zero translucency?
     - When opt-in **HyperGlass** is enabled, does the startup placeholder transition cleanly to `Running`, do **Optical Lens** stand-ins (`Rest` / `Moving` / `Settling`) avoid 1-frame scroll drift, and does failure fall back automatically?
   - For `style:airy-glass`:
     - Is the field visible between the papers and at the window edge?
     - Are the blobs soft, with no hard edge, seam, or diamond shape?
     - Does each paper show its edge and its top highlight?
     - Are wells told apart by fill, with no gray outline?
     - Do inputs, checkboxes, radios, and switches have a visible boundary, and do labelled buttons have none?
     - Does text sit on paper or a well, with only `ink` on the field?
     - Does every item above hold in the dark group?
   - For `style:ink-paper` (`semantic-ink`) and other opaque entries with a reference page:
     - Are the three opaque surface tiers (`canvas`, `surface`, `surface-raised`) clearly stepped without translucent halos or stock gray outlines?
     - Do enabled form controls use `control-edge` while `border-subtle` stays decorative and `subtle` stays restricted to disabled cues?
     - Do semantic `-fill` (with `on-accent`), `-text`, and `-wash` roles keep their gated separation in both light and dark groups?
   - For entries without a reference page: compare the native screenshots directly against `DESIGN.md` (surface fills, accents, typography scale, radii, spacing rhythm, and mode parity).
   - For the system-backdrop track (section 4), with no reference page:
     - Under Mica (a track B capture), does the wallpaper tint show through the root and title bar, and does the `opaque()` fallback show one flat `window-bg` instead?
     - Are cards, menus, tooltips, and notices shadow-free, with 1 px hairlines and 4 / 6 / 8 px radii?
     - Do inputs, checkboxes, radios, and switch tracks use `control-edge`, and is every chart plot area opaque?

   The reference page shows the default colourway and placeholder content. Compare material and structure, not hue or copy.
4. Contrast: for dial-enabled entries (`native-glass`, `airy-glass`, and `semantic-ink` models), take the measured tables from `palette --format json` (`contrast` and `dark.contrast`, plus `oled.contrast` and `opaque` 6-group contrast gates for `style:native-glass`) and check that every colour in the token module equals the value in `colors` and `dark.colors` (plus `oled.colors` and `opaque.{light,dark,oled}` for `style:native-glass`)—a token that differs has no measured contrast. For dial-free `DESIGN.md` entries, verify every text-on-surface (`>= 4.5:1`) and control-edge (`>= 3.0:1`) pair used in the app against `DESIGN.md`.
5. Walk the focus order with the keyboard: every control is reached and shows the ring. Look at one hover, one disabled, and one error state.
6. Turn on the system's reduced-motion setting and look once. Turn on high contrast and look once.
7. Run `slop_check.mjs` on the source directory. On a Rust-only directory it exits 2 and prints `no scannable files` on stderr. Write 「机械门禁未运行」 in the report with that reason, then walk every gate in [anti-slop.md](anti-slop.md) section 3 by hand. Exit 2 is not a pass. The judged checklist in section 6 of that file and the native-window review in [review-prompt.md](review-prompt.md) still run.
8. Run the project's own Rust gates with `cargo test`. They replace no step above, and `slop_check.mjs` does not run them. Add the three gates when the project lacks them:
   - **Style guard (`tests/style_guard.rs`)**: walk `src/**/*.rs`, skip test files and code after `#[cfg(test)]`, and fail on `text_size(` outside the typography module; font-family literals outside the typography and font modules; `FontWeight::MEDIUM` anywhere; `.dropdown_menu(` anywhere; `Tooltip::new(` outside the one flat-tooltip helper; colour literals outside the token module (the grep in section 3). Keep project-specific bans (record id formats, domain terms) in the project, not in this list.
   - **Two-chain contrast tests**: run one suite over `{light, dark} × {Mica reference, opaque}` (and extend to all 6 groups with `Tokens::oled()` and `Tokens::oled().opaque()` for `style:native-glass`). The Mica reference composes the translucent layers over the opaque `window-bg` (`window-bg → sheet → well / control-face`, and `window-bg → sheet → scrim → flyout → chart / tooltip` for modal content). Readable text, placeholders, disabled labels, selected navigation, and the primary action need `>= 4.5:1`; control edges and focus rings need `>= 3:1`; decorative hairlines are exempt. Also assert that `opaque()` leaves every surface at `alpha == 1.0` and that the chart canvas is opaque in both modes.

     ```rust
     #[test]
     fn contrast_across_light_dark_mica_reference_and_opaque_chains() {
         for t in [Tokens::light(), Tokens::dark(), Tokens::light().opaque(), Tokens::dark().opaque()] {
             check_contrast_suite(t);
         }
     }
     ```

   - **Idle frame budget**: in a release build, after 5 s of warm-up, 60 s with no input presents `<= 1` frame. Count presents as [gpui-windows.md](gpui-windows.md) section 4 track B describes. This budget is a **Track B native desktop gate** (requiring an interactive foreground, unobstructed desktop session) and **not a headless CI gate**; when no interactive desktop session is available, report 「没运行」 with the reason. (**run** (stock gpui-pre 0.3.15): 0 idle frames on Mica, and 117 frames under load against a project budget of 600.)
9. For each of steps 1–8 write 「运行了」 with the evidence path, or 「没运行」 with the reason. Do not report the UI as verified when a step did not run.

## 10. gpui-kit

When `frameworks` also contains `gpui-kit` (triggered by `gpui-kit` or `gpui-component` in `Cargo.toml`), the project already has a theme with its own token names. Map `DESIGN.md` roles into that theme once, where the application installs or switches its theme—do not keep a second parallel token set beside it, and do not restyle components ad hoc. Probe the project's resolved `gpui-kit` / `gpui-component` crates—along with their underlying `gpui-base` workspace crate (probed via `cargo metadata`, not a `signals` trigger by itself)—first (section 2); the symbols below come from `longbridge/gpui-kit` `v1.1.0` (released 2026-12-21; `gpui = "=0.3.0"`, `gpui_platform = "=0.3.0"`, default `gpui-pre` feature or optional `gpui-fast = "0.1.24"` backend, and `gpui_macros = { package = "gpui-pre-macros", version = "=0.3.16" }`). The historical **run** (stock gpui-pre 0.3.15) items below were measured on `v0.12.0` and remain **未验证** on `v1.1.0` until reproduced there.

- **Single-source theme mapping (`DESIGN.md` -> semantic tokens -> component overrides -> Base sync)**:
  - Build a `gpui_base::SemanticThemeTokens` value (or `ThemeConfig`) from your single `DESIGN.md` token module (`colors`, `radius`, `spacing`, `typography`, `shadow`) and install it inside **`Theme::update(cx, |theme| { ... })`** by calling `theme.apply_semantic_tokens(&tokens)`. Write the `DESIGN.md` role -> library token mapping table in the token module. (**source**: `Theme::update`, `Theme::apply_semantic_tokens`, and `SemanticThemeTokens`.)
  - Apply only necessary component-specific overrides on `theme.colors` (`ThemeColor` fields such as `table`, `table_head`, `title_bar`, `title_bar_border`, `popover`, `popover_foreground`, `overlay`, `info`, `warning`, `success`) inside the same `Theme::update` closure—for example matching `table` and `title_bar` to the workbench ground or keeping `popover` opaque so popup surfaces do not self-darken over translucent windows. (**source** for `ThemeColor` fields; visual override recipes are **未验证**.)
  - Apply app-wide theme edits through `Theme::update` (or call `Theme::sync_base(cx)` after `Theme::global_mut`) so `Theme::tokens` and the `gpui_base::Theme` projection for scrollbars and resize handles stay in sync and windows refresh. Because `Theme::change` reloads the mode's registered theme config, switch mode first and apply custom token overrides afterward. For panel-local roles see section 3. (**source**: `Theme::update`, `Theme::sync_base`, `Theme::change`.)
  - Keep any `DESIGN.md` role with no library slot in your own token module under the `DESIGN.md` role name. Where a library component cannot express the entry's material, draw that surface directly with section 4. (**未验证**.)
  - On the system-backdrop track, the install sequence that ran was: start from `theme.semantic_tokens()`, overwrite the colour roles from the token module, call `theme.apply_semantic_tokens(&sem)`, set `theme.shadow = false`, `radius` 4 px and `radius_lg` 8 px, then call `Theme::sync_base(cx)` (**run** (stock gpui-pre 0.3.15)). `semantic_tokens` and the `shadow` field are **source** at `v1.1.0`.
- **Global root surface (`RootPlugin`)**:
  - `gpui_base::Root` (re-exported as `gpui_component::Root`) implements `Styled`. Its component plugin sets `window.set_rem_size(cx.theme().font_size)` (default `16px`) and refines the root surface with `font_family`, `bg`, and `text_color`, but does not configure `FontFallbacks`, tabular figures (`tnum`), or a tighter desktop `line_height` (GPUI's `TextStyle::default()` sets `line_height: phi()` ≈ 1.618). (**source**: `base/root.rs`, `component/root.rs`, `style.rs`.)
  - `gpui_base` exposes `pub trait RootPlugin: Render + Sized` with `fn style(&self, surface: &mut Stateful<Div>, window, cx)`, registered through `Root::register_plugin` (**source**). Register one plugin immediately after `gpui_component::init(cx)` (or `gpui_kit::init(cx)`) and set, in `style`: `text_style().font_fallbacks` (the locale-grouped chain), `text_style().font_features` (`tnum`), `text_style().line_height` (`line_height = 1.4` via `relative(1.4)` for a desktop rem), and the root `bg`: `transparent_black()` under Mica, the solid `window-bg` under `Opaque` (read from a global the material code updates). Drive `rem` from `DESIGN.md` via `theme.font_size` (13 px in the stock project; runtime desktop `set_rem_size` stays distinct from Web `1rem = 16px` static contract validation in [typography-system.md](typography-system.md), whose cross-stack adaptation on `v1.1.0` remains **未验证**). (**run** (stock gpui-pre 0.3.15).)
- **Library shadows on menus and tooltips**: `PopupMenu` (behind `.dropdown_menu(...)`) and `Button::tooltip("...")` hard-code shadows that an outer style cannot clear. Replace them with a self-drawn `Popover::new(...).shadow_none()` menu and one flat-tooltip helper, as the section 7 pitfalls describe. (**source**; **run** (stock gpui-pre 0.3.15).)
- **Cache derived palettes for high-frequency paint paths**:
  - In custom canvases, charts, or dense tables that derive extra shades or stroke colours from the active theme, cache a derived palette struct keyed on the theme mode and key semantic colours (`background`, `foreground`, `primary`, `border`) instead of recomputing blends every frame. (**未验证**.)
- **Supply explicit copy for missing built-in locales**:
  - `gpui_component::set_locale` and `locale` wrap `rust_i18n` with fallback `"en"`; at `v1.1.0`, `crates/component/locales/ui.yml` ships **14 locales**: `ar`, `da`, `en`, `es`, `fr`, `it`, `ja`, `ko`, `pt-BR`, `ru`, `uk`, `zh-CN`, `zh-HK`, and `zh-TW` (adding Korean `ko` and completing Traditional Chinese, French, and Brazilian Portuguese). (**source**: `component/lib.rs`, `ui.yml`; runtime **未验证**.)
  - For any other UI language, pass explicit localized labels, empty states, and placeholders into component props so English fallbacks do not leak into the interface. (**未验证**.)
- **`v1.1.0` UI, accessibility, and IME deltas (all `source`; runtime `未验证`)**:
  - **Table / List / Tree multi-selection**: `TableState::multiple(true)` (`selected_rows` / `set_selected_rows`), `ListState::multiple(true)` (`selected_indices` / `set_selected_indices`), and `TreeState::multiple(true)` (`selected_indices` / `set_selected_indices`) provide native multi-selection state without ad-hoc selection sets. (**source**; runtime **未验证**.)
  - **`TabBar` drag-and-drop reorder & optional bottom Dock**: `TabBar::on_reorder` enables browser-style tab drag reordering; `DockArea` / `DockSkin` supports an optional collapsible bottom Dock (`DockPlacement::Bottom`, `set_collapsed_tab_bar_visible`). (**source**; runtime **未验证**.)
  - **Explicit `accessibility_id` on labeled components**: labeled interactive components (`Button`, `Input`, `Switch`, and siblings) expose `.accessibility_id(...)` so AccessKit nodes carry deterministic automation IDs—connecting directly to Windows Track A `UIAutomationClient` tree verification ([gpui-windows.md](gpui-windows.md) section 4). (**source**; runtime **未验证**.)
  - **`Input` IME blur commit & priority line-wrap refresh**: `crates/base/src/input/base/state.rs` commits active IME composition (`ime_marked_range` -> `unmark_text`) inside `on_blur`, and `crates/base/src/input/base/element.rs` `wrap_for_frame` prioritizes visible viewport lines immediately when wrap width changes while budgeting off-screen lines (`WRAP_BUDGET`). (**source**; runtime **未验证**.)
- **`IconName` extensibility and `gpui-kit-assets` `bundled` feature**:
  - `IconName` is generated as `#[non_exhaustive]` in `crates/assets/build.rs`, so downstream `match` blocks must include a wildcard arm. `gpui-kit-assets` sets `default = ["gpui-pre", "bundled"]`; turning off default features without re-enabling `bundled` provides only `IconName` and `IconNamed` with no bundled SVG icon data. (**source**; runtime **未验证**. Last verified: 2026-12-24 against [assets/Cargo.toml][kit-assets-cargo], [assets/build.rs][kit-assets-build], and [icon.rs][kit-icon].)
- **Built-in automation driver (`gpui_kit::driver`)**:
  - `crates/kit/src/driver.rs` gates an IPC UI driver behind `--features driver`, `debug_assertions`, and `GPUI_KIT_DRIVER=stdin|socket:<path>` (with `deny_input(window)` to block stray input). Offscreen screenshots/recordings support macOS Metal and Linux WGPU only; Windows has no offscreen renderer and keeps the Track A / Track B protocol in section 9. (**source**; runtime **未验证**. Last verified: 2026-12-24 against [driver.rs][kit-driver].)
- **Lock layout direction explicitly in non-RTL apps**:
  - `gpui_base::init` derives `gpui_base::LayoutDirection` from the OS preferred locale (`LayoutDirection::system()`), mirroring logical helpers and right-aligning text on the root surface when an RTL OS locale is active. (**source**: `layout_direction.rs`, `component/root.rs`.)
  - Unless the application intentionally supports RTL, call `gpui_base::LayoutDirection::Ltr.set_global(cx)` explicitly after `gpui_component::init(cx)` (or `gpui_kit::init(cx)`). (**source** for `set_global`; runtime check **未验证**.)
- **`v1.1.0` motion subsystem (`gpui_base::motion`, auto `reduce_motion`, `MotionTokens`, waiting components)**:
  - `gpui_base::motion` (`crates/base/src/motion.rs`, introduced in `v1.0.0`, retained at `v1.1.0`) exposes `Presence` / `PresencePhase`, `MotionReveal`, `Sequence`, `Stagger` / `StaggerOrigin`, `Keyframes`, `Easing::cubic_bezier`, `MotionTransform`, and `Interpolate`; probe resolved crate sources via `cargo metadata` (section 2) rather than assuming availability on older releases. (**source**; runtime **未验证**.)
  - `gpui_base::reduce_motion` (`crates/base/src/reduce_motion.rs`) automatically syncs OS reduced-motion preferences during `gpui_base::init` / `gpui_component::init` (macOS `NSWorkspace`, Windows `SPI_GETCLIENTAREAANIMATION`, Linux XDG Desktop Portal `org.freedesktop.appearance` `reduced-motion`) and offers `set_reduce_motion_preference` for explicit overrides—unlike raw upstream GPUI, which still requires manual `cx.set_reduce_motion(...)`. (**source**; runtime **未验证**.)
  - `gpui_component::theme::motion::MotionTokens` (`crates/component/src/theme/motion.rs`) centralizes duration, easing, spring, and displacement tokens on the theme, while `Shimmer` (`ShimmerStyle`), `Skeleton`, and `Spinner` cover bounded AI waiting and loading states (stop immediately on completion to honour the Track B `<= 1` idle frame / `60s` budget and `ADR-0005` no-fork rule; see section 5). (**source**; runtime **未验证**. Last verified: 2026-12-24 against [motion.rs][kit-base-motion], [reduce_motion.rs][kit-base-reduce-motion], [theme/motion.rs][kit-theme-motion], [shimmer.rs][kit-shimmer], [skeleton.rs][kit-skeleton], [spinner.rs][kit-spinner], and [STYLING-AND-MOTION.md][kit-motion-docs].)
- **Backdrop blur port caveat**:
  - The backdrop-blur port issue (`longbridge/gpui-kit#3598`, which scoped Metal and wgpu rather than DirectX) was closed as not planned on 2026-11-27; do not rely on a built-in `gpui-kit` backdrop blur primitive. Last verified: 2026-12-24 against [gpui-kit#3598][kit-blur]

API symbols and defaults in this section are **source**-verified at `longbridge/gpui-kit` `v1.1.0` (Last verified: 2026-12-24 against [Cargo.toml][kit-cargo], [theme/mod.rs][kit-theme], [theme_color.rs][kit-theme-color], [theme_tokens.rs][kit-base-tokens], [base/root.rs][kit-base-root], [component/root.rs][kit-comp-root], [layout_direction.rs][kit-direction], [component/lib.rs][kit-comp-lib], [ui.yml][kit-locales], [table/state.rs][kit-table-state], [list/list.rs][kit-list], [base/tree.rs][kit-base-tree], [tab_bar.rs][kit-tab-bar], [dock/mod.rs][kit-dock], [button.rs][kit-button], [input.rs][kit-input], [switch.rs][kit-switch], [input/base/state.rs][kit-input-state], [input/base/element.rs][kit-input-element], [icon.rs][kit-icon], [assets/Cargo.toml][kit-assets-cargo], [assets/build.rs][kit-assets-build], [driver.rs][kit-driver], [motion.rs][kit-base-motion], [reduce_motion.rs][kit-base-reduce-motion], [theme/motion.rs][kit-theme-motion], [shimmer.rs][kit-shimmer], [skeleton.rs][kit-skeleton], [spinner.rs][kit-spinner], [STYLING-AND-MOTION.md][kit-motion-docs], and [style.rs][g-style]). Only the items marked **run** (stock gpui-pre 0.3.15) were executed, in one project on `v0.12.0` (and remain **未验证** on `v1.1.0`); every other recipe here is **source** or **未验证** at runtime, including the derived-palette cache, the 14 built-in locales, multi-selection, `TabBar` drag reorder, bottom Dock, `accessibility_id`, `Input` IME blur commit / priority line-wrap refresh, `gpui-kit-assets`, `gpui_kit::driver`, the layout-direction lock, and the entire motion subsystem.

## 11. Platform status and sources

| Platform | Status |
| --- | --- |
| Windows | Verified only for rows marked **run**, per anchor. `devsweep#5` (A–F): Windows 10.0.26300, 120 dpi (125%), DirectX renderer, debug build, GPUI `gpui` 0.2.2 at `zed-industries/zed` `322cd509dcccaee1f6bc44725d270598ae8171ad`, spike commits dated 2026-11-16. `stock gpui-pre 0.3.15`: Windows 11 Build 26300, 120 dpi (125%), DirectX renderer through `CreateSwapChainForComposition`, release build, unpatched `gpui-pre =0.3.15` + `gpui-base =0.12.0` + `gpui-component =0.12.0`, first-party MIT project `quanergy_client_rs`, 2026-12-06. Both historical run anchors (`devsweep#5` and `stock gpui-pre 0.3.15`) are 未验证 on official `gpui v0.3.0` / `gpui-kit v1.1.0`, and all `v0.3.0` / `v1.1.0` motion capabilities (springs, `gpui_base::motion`, auto `gpui_base::reduce_motion`, `MotionTokens`, `Shimmer`/`Skeleton`/`Spinner`) plus `v1.1.0` UI/a11y/IME deltas (multi-selection, `TabBar` drag reorder, bottom Dock, `accessibility_id`, 14 locales, `Input` IME blur commit & priority line-wrap refresh) are 未验证 at runtime on Windows. For Windows-specific material guards, native title bar / Snap Layouts, CJK fallback, documented Win32/WinRT queries, dual-track verification, and upstream limitations, read [gpui-windows.md](gpui-windows.md) on demand. |
| macOS | 未验证. No recipe here was run (including all `gpui v0.3.0` / `gpui-kit v1.1.0` motion capabilities, `NSWorkspace` auto `reduce_motion` sync, and `v1.1.0` UI/a11y/IME deltas). `WindowBackgroundAppearance::Blurred` with a transparent root is an architecture reference only. |
| Linux | 未验证. No recipe here was run (including all `gpui v0.3.0` / `gpui-kit v1.1.0` motion capabilities, XDG Desktop Portal auto `reduce_motion` sync, and `v1.1.0` UI/a11y/IME deltas). A fixed `Opaque` window with the neutral layers is an architecture reference only. |

Not run on any platform: gpui-ce `backdrop_blur`; a continuous window-edge drag; idle CPU or power in a release build (idle presented frames were counted; CPU was not); `hover`, `active`, `focus_visible`, `with_animation`, and `svg()` measured at runtime; all `gpui v0.3.0` motion primitives (`spring.rs` `SpringConfig` / `SpringState` / `step` / `step_ramp`, `AnimationExt::with_spring`, `with_animations`, `Animation::with_max_fps`, `with_steps`, `repeat_synced`, `ease_out_quint`, `pulsating_between`, active-state `canvas()`) and all `gpui-kit v1.1.0` motion capabilities (`gpui_base::motion` `Presence` / `PresencePhase` / `MotionReveal` / `Sequence` / `Stagger` / `StaggerOrigin` / `Keyframes` / `Easing::cubic_bezier` / `MotionTransform` / `Interpolate`, `gpui_base::reduce_motion` OS sync across macOS / Windows / Linux, `MotionTokens`, `Shimmer` / `Skeleton` / `Spinner`, and Cross-Stack Motion Translation recipes — all 未验证 at runtime on Windows, macOS, and Linux); all `gpui-kit v1.1.0` UI, accessibility, locale, and IME deltas (Table/List/Tree multi-selection, `TabBar` drag reorder, collapsible bottom Dock, `accessibility_id` UI Automation matching, 14 built-in locales including `ko`, `Input` IME blur commit and priority line-wrap refresh, and `gpui-fast 0.1.24`); the one-column narrow layout; opaque and `semantic-ink` (`style:ink-paper`) GPUI surfaces; `style:native-glass` OLED Pure Black, Win10 layered fallback, opt-in **HyperGlass** external `DirectComposition` mounting, **Optical Lens**, and **Liquid Control**; the first six runtime pitfalls (rows 1–6 of section 7) and the `v0.3.0`/`v1.1.0` pitfalls (rows 15–16 of section 7) at runtime; the section 10 items not marked **run** (including `gpui-kit-assets` `bundled` toggles, `gpui_kit::driver`, and the `v1.1.0` motion subsystem); any reproduction of the `stock gpui-pre 0.3.15` rows on upstream `322cd509`; any reproduction of either historical run anchor (`devsweep#5` or `stock gpui-pre 0.3.15`) on official `gpui v0.3.0` / `gpui-kit v1.1.0`; cross-stack typography adaptation from [typography-system.md](typography-system.md) (including Windows DirectWrite `DA11` `NORMAL (400)` dark-mode compensation and CJK orphan-unit wrapping).

Not run because the host's OS settings were not changed (all 未验证): a live OS light/dark switch under a pinned app theme, captured on its first frame; system transparency effects off (follow-system and explicit-allow modes); Windows high contrast on; contrast sampled over the default Windows 11 Bloom wallpapers; the Windows 10 or 11 21H2 release fallback (only a debug build-number override ran); en-US native screenshots (only the unit-tested fallback order); 150% display scaling (the host ran 125%); the Snap Layouts flyout itself (only `WM_NCHITTEST` returning `HTMAXBUTTON`); animation effects on (only the animations-off jump to the end state).

Sources. The GPUI links point at the pinned `zed-industries/gpui` `v0.3.0` tag (`531fd5df2f7fb9c6f8406f885c5254dfa5755ba9`; baseline symbols checked first-hand on 2026-12-16 directly against upstream files, superseding the earlier `zed-industries/zed` `322cd509` source links, and motion primitives in `spring.rs`, `elements/animation.rs`, and `elements/canvas.rs` checked first-hand on 2026-12-22). The `gpui-kit` links point at the pinned `longbridge/gpui-kit` `v1.1.0` tag (released 2026-12-21, superseding `v1.0.0`; all crate sources, `Cargo.toml`, `LICENSE-DOCS.md`, `locales/ui.yml`, multi-selection, `TabBar`/`Dock`, `accessibility_id`, `Input` IME/wrap, and motion subsystem sources checked first-hand on 2026-12-24). The `stock gpui-pre 0.3.15` historical run anchor has no public link; its mechanisms were cross-checked against the published `gpui-pre` 0.3.15 and `gpui-component` 0.12.0 crate sources (Apache-2.0) and remain 未验证 on `gpui v0.3.0` / `gpui-kit v1.1.0`.

- [devsweep#5][spike]: the conclusions table (A–F), its recipes, and its list of items not verified.
- GPUI source at `v0.3.0` (`531fd5df`): [gpui.rs][g-gpui], [spring.rs][g-spring], [color.rs][g-color], [style.rs][g-style], [styled.rs][g-styled], [styles.rs][g-macros] (`gpui_macros`), [div.rs][g-div], [animation.rs][g-anim], [canvas.rs][g-canvas], [img.rs][g-img], [svg.rs][g-svg], [deferred.rs][g-deferred], [anchored.rs][g-anchored], [view.rs][g-view], [font_features.rs][g-fontfeatures], [font_fallbacks.rs][g-fontfallbacks], [app.rs][g-app], [window.rs][g-window], [platform.rs][g-platform], [text_system.rs][g-text], [direct_write.rs][g-dwrite] (`gpui_platform_windows`), [events.rs][g-win-events] (`gpui_platform_windows`), [window.rs][g-win-window] (`gpui_platform_windows`), [directx_renderer.rs][g-win-dx] (`gpui_renderer_d3d11`).
- `longbridge/gpui-kit` source at `v1.1.0`: [Cargo.toml][kit-cargo], [LICENSE-DOCS.md][kit-docs-license], [kit/lib.rs][kit-lib], [driver.rs][kit-driver], [component/lib.rs][kit-comp-lib], [theme/mod.rs][kit-theme], [theme_color.rs][kit-theme-color], [schema.rs][kit-theme-schema], [color.rs][kit-color], [theme/motion.rs][kit-theme-motion], [shimmer.rs][kit-shimmer], [skeleton.rs][kit-skeleton], [spinner.rs][kit-spinner], [component/root.rs][kit-comp-root], [ui.yml][kit-locales], [table/state.rs][kit-table-state], [list/list.rs][kit-list], [base/tree.rs][kit-base-tree], [tab_bar.rs][kit-tab-bar], [dock/mod.rs][kit-dock], [input.rs][kit-input], [switch.rs][kit-switch], [input/base/state.rs][kit-input-state], [input/base/element.rs][kit-input-element], [icon.rs][kit-icon], [base/root.rs][kit-base-root], [theme_tokens.rs][kit-base-tokens], [layout_direction.rs][kit-direction], [motion.rs][kit-base-motion], [reduce_motion.rs][kit-base-reduce-motion], [label.rs][kit-label], [button.rs][kit-button], [dropdown_button.rs][kit-dropdown], [popup_menu.rs][kit-popup], [styled.rs][kit-styled], [tooltip.rs][kit-tooltip], [assets/Cargo.toml][kit-assets-cargo], [assets/build.rs][kit-assets-build], [STYLING-AND-MOTION.md][kit-motion-docs], plus issue [gpui-kit#3598][kit-blur].

No text in this file comes from the `longbridge/gpui-kit` skills. Note that `longbridge/gpui-kit`'s [LICENSE-DOCS.md][kit-docs-license] (`CC BY 4.0`) applies solely to documentation prose and illustrations under `website/` (`website/docs/`, `website/base/`, `website/component/`, `website/shell/`, `website/zh-CN/`) and does not alter this repository's clean-room zero-copy isolation from `longbridge/gpui-kit` `skills/` (Last verified: 2026-12-24 against [LICENSE-DOCS.md][kit-docs-license]).

[spike]: https://github.com/bahayonghang/devsweep/issues/5
[g-gpui]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/gpui.rs
[g-spring]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/spring.rs
[g-color]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/color.rs
[g-style]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/style.rs
[g-styled]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/styled.rs
[g-macros]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui_macros/src/styles.rs
[g-div]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/elements/div.rs
[g-anim]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/elements/animation.rs
[g-canvas]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/elements/canvas.rs
[g-img]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/elements/img.rs
[g-svg]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/elements/svg.rs
[g-deferred]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/elements/deferred.rs
[g-anchored]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/elements/anchored.rs
[g-view]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/view.rs
[g-fontfeatures]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/text_system/font_features.rs
[g-fontfallbacks]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/text_system/font_fallbacks.rs
[g-app]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/app.rs
[g-window]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/window.rs
[g-platform]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/platform.rs
[g-text]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/text_system.rs
[g-dwrite]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui_platform_windows/src/direct_write.rs
[g-win-events]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui_platform_windows/src/events.rs
[g-win-window]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui_platform_windows/src/window.rs
[g-win-dx]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui_renderer_d3d11/src/directx_renderer.rs
[ms-dcomp-target]: https://learn.microsoft.com/en-us/windows/win32/api/dcomp/nf-dcomp-idcompositiondevice-createtargetforhwnd
[kit-cargo]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/Cargo.toml
[kit-docs-license]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/LICENSE-DOCS.md
[kit-lib]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/kit/src/lib.rs
[kit-driver]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/kit/src/driver.rs
[kit-comp-lib]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/lib.rs
[kit-theme]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/theme/mod.rs
[kit-theme-color]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/theme/theme_color.rs
[kit-theme-schema]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/theme/schema.rs
[kit-color]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/theme/color.rs
[kit-theme-motion]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/theme/motion.rs
[kit-shimmer]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/shimmer.rs
[kit-skeleton]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/skeleton.rs
[kit-spinner]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/spinner.rs
[kit-comp-root]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/root.rs
[kit-locales]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/locales/ui.yml
[kit-table-state]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/table/state.rs
[kit-list]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/list/list.rs
[kit-base-tree]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/base/src/tree.rs
[kit-tab-bar]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/tab/tab_bar.rs
[kit-dock]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/dock/mod.rs
[kit-input]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/input/input.rs
[kit-switch]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/switch.rs
[kit-input-state]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/base/src/input/base/state.rs
[kit-input-element]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/base/src/input/base/element.rs
[kit-icon]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/icon.rs
[kit-base-root]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/base/src/root.rs
[kit-base-tokens]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/base/src/theme_tokens.rs
[kit-direction]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/base/src/layout_direction.rs
[kit-base-motion]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/base/src/motion.rs
[kit-base-reduce-motion]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/base/src/reduce_motion.rs
[kit-label]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/label.rs
[kit-button]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/button/button.rs
[kit-dropdown]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/button/dropdown_button.rs
[kit-popup]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/menu/popup_menu.rs
[kit-styled]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/styled.rs
[kit-tooltip]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/component/src/tooltip.rs
[kit-assets-cargo]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/assets/Cargo.toml
[kit-assets-build]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/crates/assets/build.rs
[kit-motion-docs]: https://github.com/longbridge/gpui-kit/blob/v1.1.0/docs/STYLING-AND-MOTION.md
[kit-blur]: https://github.com/longbridge/gpui-kit/issues/3598
