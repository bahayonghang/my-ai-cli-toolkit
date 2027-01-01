# Implement UI from DESIGN.md in a Native Shell (`nsh v0.11.1`) Project

Read this on-demand adapter **only** when `python "<skill-dir>/scripts/design_catalog.py" signals --root "<project-root>"` reports `"nsh"` in `frameworks` (or the user explicitly targets Native Shell / `longbridge/nsh`). Never load NSH-specific reactivity or `glassEffect` rules into React, GPUI, Tauri, or Swift/AppKit sessions.

> All CLI examples use `<skill-dir>` as a placeholder for the literal skill directory announced when `design-atlas` loads. On Windows, substitute `py -3` if `python` is unavailable.
> Clean-room note: original engineering synthesis anchored strictly to public Apache-2.0 source facts of `longbridge/nsh@v0.11.1` (**source**); zero text, templates, fonts, or code are copied from upstream `skills/` directories or `NOASSERTION` third-party component kits. All runtime rendering behaviors remain `未验证` until executed on target devices.

## 1. Scope, Project Root & Three Development Modes

`longbridge/nsh` (`v0.11.1`, Apache-2.0, **source**) compiles one UI model across eight targets (iOS, Android, macOS, Windows, Linux, Web, TUI, and GPUI embed) through three supported authoring modes:

| Authoring mode | Typical root signals | Token & UI implementation surface |
| --- | --- | --- |
| **TSX mode** | Valid JSON object `nsh.json` at project root | TypeScript/TSX views over `nsh/base` + app-owned `src/ui/` wrapper layer |
| **Hybrid `nshm` mode** | Valid JSON object `nsh.json` paired with Rust `Cargo.toml` (`nsh`, `nsh-core`, `nsh-base`, `nsh-longbridge`) | Shared Rust domain/state crate with declarative UI modules and app-owned `src/ui/` |
| **Pure Rust mode** | Root `Cargo.toml` declaring exact whitelist packages (`nsh`, `nsh-core`, `nsh-base`, `nsh-longbridge`) | Pure Rust component/view tree backed by a single semantic token module |

**Check identity before using this adapter.** The four legacy names above are detection hints. A registry dependency on `nsh` alone can resolve to the unrelated shell `nuta/nsh`. Check the package behind each alias in `Cargo.lock`, its repository and the project’s own wrappers. Use [the component baseline](../assets/upstream-versions.json) for the [workspace](https://github.com/longbridge/nsh/blob/v0.11.1/Cargo.toml) packages `nsh-core`, `nsh-base` and `nsh-cli` (binary `nsh`). Keep their patch versions together. The release keeps the public API and Rust 1.97 minimum. Respect existing locks. After an approved patch, rebuild and replay section 7, including reactive props, bridge teardown and the [window backdrop test](https://github.com/longbridge/nsh/blob/v0.11.1/crates/nsh-platform-macos/tests/native/window_backdrop.rs). On regression restore the previous manifests, lock and CLI together.

Set `--root` to the directory holding `nsh.json` or the crate `Cargo.toml` declaring the NSH dependency. Keep a single semantic token source mapped directly from `DESIGN.md` frontmatter—never maintain parallel hardcoded palettes.

## 2. One-Time Execution Signal Rule (Strictly Confined to NSH)

Unlike React's re-rendering component functions, NSH components follow a **one-time execution signal model** (**source**; do **not** generalize these rules to React or GPUI):

- **Component bodies execute once on creation**: reactive updates flow through signal reads inside bindings, expressions, and child closures rather than re-running the outer function.
- **TSX mode — never destructure `props`**: keep `props` intact in the parameter list and function body (`function Row(props: RowProps)`), reading `props.label` or `props.selected` directly inside reactive JSX expressions or closures. Destructuring `const { label } = props` captures the initial snapshot once and silently breaks future updates.
- **Rust mode — pass reactive closures for dynamic attributes**: any attribute, text value, or style that depends on changing state must be supplied as a reactive closure (`move || ...`) rather than an eagerly evaluated value computed once during mount.

## 3. Explicit `<Text>` Wrapping & Layout Containment

- **Wrap every visible text node in `<Text>`** (**source**): never place raw string literals, interpolated text, or numeric counters directly inside `<View>` or generic layout containers.
- Pair `<Text>` styling with `DESIGN.md` typography roles, tabular numerals (`tabular-nums`) for live counters/metrics, and mixed-script **Orphan-Unit Binding** where applicable (see [typography-system.md](typography-system.md)).
- Follow **No Double Padding** and **Gestalt Spacing Hierarchy** ([spacing-gestalt.md](spacing-gestalt.md)): never stack a second full-padding card inside a pane that already provides outer padding.

## 4. UI Layer Boundary (`nsh/base` -> `src/ui/`) & Semantic Tokens

For an authorized seed change follow the [application gate and role table](implementation.md#apply-a-seed-palette-to-a-project). Bind `canvas`, `surface` and `surface-raised` to the existing page, panel and overlay theme. Resolve `accent-fill` / `on-accent` and hover/pressed values inside the primary variant, `control-edge` / `focus` in the field, and `X-wash` / `X-text` in notices. Use the reactive reads in section 2, not a snapshot at mount. Preserve system materials, OLED and accessibility fallbacks. In section 7 switch appearance while a menu is open; inspect the painted overlay, keyboard focus return and opaque fallback on the target. Build success alone leaves these unverified.

Enforce the cross-engine **UI Layer Boundary** ([design-system-core.md](design-system-core.md), [design-modules.md](design-modules.md)):

1. **Unstyled behavior stays in `nsh/base`**: keyboard interaction, focus management, disclosure, menu positioning, and accessibility semantics live in `nsh/base` primitives.
2. **Visual styling lives in app-owned `src/ui/`**: wrap `nsh/base` primitives inside `src/ui/` (documented in `@design/components.md` `## UI Layer Boundary`) exposing only narrow semantic props (`variant`, `size`, boolean states, and content slots) bound to `DESIGN.md` / shadcn-compatible semantic tokens (`canvas`, `surface`, `ink`, `muted`, `accent`, `control-edge`, `danger`).
3. **Feature views consume `src/ui/` only**: business screens must never bypass `src/ui/` to import raw `nsh/base` primitives with ad-hoc styles or emulate buttons/menus with clickable `<View>` containers.
4. **Desktop anti-Web-inertia & Context Economy**: apply [desktop-shell-settings.md](desktop-shell-settings.md) and [design-system-core.md](design-system-core.md)—in-app command buttons use default arrow cursor, `Escape` closes the topmost overlay layer and returns focus, submenus cascade laterally, icons use one SVG/native family (never Unicode text `▾`/`✕`), and labels stay stripped of redundant `Management`/`管理`/`Module`/`模块`/`Operation`/`操作` wrappers.

## 5. `window.backdrop` & `glassEffect` Eight-Target Stratification

Apply the [material decision](desktop-materials.md#material-decision) per target. A surface shader alone grants neither desktop backing nor capture capability. Keep window-level backing (`window.backdrop`) distinct from surface-level `glassEffect` (`"regular" | "clear" | "regular interactive"`, **source**, runtime `未验证`).

In a mixed workspace, state the boundary in the answer: dependencies identify candidates, not window capabilities. Share selected fill, foreground and focus roles, not component rules. Keep `nsh/base` inside NSH and GPUI controls in the native shell. Follow the actual build output and window owner, then verify the final composite on each target:

- Native NSH window: check its own OS and window capabilities. Replay selection, focus and opaque fallback on that device.
- NSH Web: check the rendered page in the browser, including a solid fallback without local effects. The page has no DWM window material of its own.
- NSH embedded in GPUI: test the mounted panel as the host changes theme and transparency settings. The host owns the backing. Use a solid panel when composition is uncertain. Probe a [Windows GPUI owner](gpui-windows.md#mica-diagnosis) separately.

| Target platform | `window.backdrop` / `glassEffect` capability | Mandatory fallback & optical budget |
| --- | --- | --- |
| **macOS 26+ & iOS 26+** | Native OS Liquid Glass backing and `glassEffect` variants (`"regular"`, `"clear"`, `"regular interactive"`) | Keep **Translucent Contrast Floor** (`>= 4.5:1` over worst-case `#FFFFFF`/`#000000` via `design_catalog.py validate`) and solid fallback under Reduce Transparency / High Contrast. |
| **Android 13+** | Runtime dual-pass optical shader (~128 texture samples per frosted surface) | **Strict weak-GPU budget**: restrict to small chrome/focal controls only; never apply across full-screen scroll containers or dense list rows; degrade cleanly on low-end GPUs and reduced transparency. |
| **Windows, older macOS/iOS (< 26), Linux, Web, TUI, GPUI embed** | No native Liquid Glass surface shader | Degrade honestly to host window backdrop where supported or opaque surface tokens (`alpha == 1.0`). Preserve the cross-stack Linux `Opaque` (`Solid`) baseline ([desktop-materials.md](desktop-materials.md), [desktop-shell-settings.md](desktop-shell-settings.md)). |

Hard optical boundaries:

- **Single glass layer per region**: never nest `glassEffect` inside another `glassEffect` or stack a second real-time blur pass over an already translucent backing surface.
- **No suffocating heavy borders or drop shadows**: let refractive edges breathe with subtle hairlines (`border` / `divider`) and neutral alpha **Surface Wash** rather than thick opaque strokes or heavy outer shadows.
- **No fake transparent `backdrop_blur` overlays**: never place a transparent `backdrop_blur` veil over a control to imitate per-element blur.

## 6. `nsh-core` Known Pitfall: Never Put `PointerEvents::None` in `.style_when(...)`

- In `nsh-core` (**source**, runtime `未验证`), `.style_when(...)` compiles conditional styles into shared CSS-class-level rules. Placing `PointerEvents::None` inside `.style_when(...)` can cascade into reused sibling or child subtrees and silently lock out clicks, focus, and scrolling across unrelated views.
- Use explicit interactive `disabled` state props, conditional event handler gating, or isolated non-cascading container attributes instead of `.style_when(..., PointerEvents::None)`.

## 7. Verification Loop, `slop_check.mjs` Execution Split & Headless Contract

### Four-step NSH verification loop

1. **`nsh check`**: static type, syntax, and manifest check before building.
2. **`nsh build`**: compile the target bundle cleanly with zero suppressed errors.
3. **`nsh test`**: execute automated tests and explicitly trigger, open, interact with, and dismiss every newly added overlay, dialog, popover, and cascading submenu (verifying `Escape` focus restoration and zero click lockout).
4. **`nsh run`**: launch on the target host to inspect typography, **Translucent Contrast Floor**, **Accent-Masked Hierarchy Check**, and reconcile every row of `@design/motion.md` **Motion Inventory** (if mounted) under both normal and reduced-motion modes.

In headless or no-display-server environments where GUI launch cannot run, **never** mark visual or interactive checks as verified: record them explicitly as `unverified` in the delivery report and provide the exact local commands (`nsh check`, `nsh build`, `nsh test`, `nsh run`) for human execution.

### `slop_check.mjs` execution boundary (Pure Native vs. Web Output)

`scripts/slop_check.mjs` keeps its `33` Web mechanical gates (`IMPLEMENTED = 33`) and exit codes `0` / `1` / `2` unchanged:

- **Pure Rust NSH and non-Web target native NSH TSX**: **skip** `node "<skill-dir>/scripts/slop_check.mjs"` (do not run Web CSS/DOM regex rules against native NSH TSX or Rust sources). Report explicitly in the final report that **mechanical gates did not run** (same contract as GPUI in [implementation-gpui.md](implementation-gpui.md)), then walk applicable clauses in [anti-slop.md](anti-slop.md) sections 3 and 6 by hand alongside `nsh check`, `nsh build`, and `nsh test`.
- **Explicit Web HTML/CSS build output**: when the project compiles an explicit Web target producing HTML/CSS assets, run `node "<skill-dir>/scripts/slop_check.mjs" <web-out-dir>` against those built Web assets and resolve all open FAIL/REFLEX findings before fresh-context review ([review-prompt.md](review-prompt.md)).

## 8. Evidence Ledger & Primary Sources

The [TSX compatibility example](https://github.com/longbridge/nsh/blob/v0.11.1/tests/compat/cases/windows/backdrop.tsx) exercises platform-specific backdrop options and clearing. Check them alongside [core window attributes](https://github.com/longbridge/nsh/blob/v0.11.1/crates/nsh-core/src/desktop/window.rs) on the resolved build. The [reactivity design](https://github.com/longbridge/nsh/blob/v0.11.1/docs/dev/reactive-components.md) explains why these switches need live bindings.

| Area | Claim scope | Grade | Anchor / provenance |
| --- | --- | --- | --- |
| Upstream repository & license | `longbridge/nsh` `v0.11.1`, eight-target architecture, TSX / `nshm` / Rust modes, one-time signal execution, `<Text>` wrapping, `nsh/base`, `window.backdrop` / `glassEffect`, `nsh-core` `.style_when` `PointerEvents::None` pitfall, `nsh check/build/test/run` | **source** | [longbridge/nsh v0.11.1][src-nsh-release] (Apache-2.0 per [LICENSE-APACHE][src-nsh-license]) |
| Real-device eight-target rendering & Android 13+ shader performance | Live visual quality, Liquid Glass legibility on macOS/iOS 26+, Android 13+ ~128-sample frame budgets, and interactive overlay focus restoration on target hosts | **未验证** | No local multi-device execution run recorded; verify on target hosts and record `unverified` in headless environments |

Last verified: 2026-12-27 against [longbridge/nsh v0.11.1][src-nsh-release] and [longbridge/nsh LICENSE-APACHE][src-nsh-license].

[src-nsh-release]: https://github.com/longbridge/nsh/releases/tag/v0.11.1
[src-nsh-license]: https://github.com/longbridge/nsh/blob/v0.11.1/LICENSE-APACHE
