# Cross-Platform Desktop Materials & HyperGlass Architecture

Authoritative single source of truth for native desktop glass, **System Backdrop** stratification, **Surface Wash** readability veils, **Optical Lens**, **Liquid Control**, and opt-in **HyperGlass** across **GPUI**, **Tauri/WebView**, and **macOS Swift/AppKit**. This specification implements **ADR-0001** (cross-platform capability stratification), **ADR-0002** (opt-in **HyperGlass** via external composition without forking GPUI), and **ADR-0005** (`zed-industries/gpui v0.3.0` `CreateTargetForHwnd(hwnd, false)` slot-conflict boundary and Path A source-only evidence baseline). Read alongside [implementation-gpui.md](implementation-gpui.md) and [gpui-windows.md](gpui-windows.md) when targeting GPUI. For workbench sidebar layering, native `3px` accent pill + **Optical Lens** pairing, and translucent rail adaptation aligned with this degradation matrix, see [sidebar-architecture.md](sidebar-architecture.md).

Evidence grading follows the **Evidence Anchor** policy in [implementation-gpui.md](implementation-gpui.md) and [gpui-windows.md](gpui-windows.md):

- **run** (stock gpui-pre 0.3.15): historical inherited `0.11.0` Windows 11 Build 26300 (125% DPI, unpatched `gpui-pre =0.3.15` + `gpui-component =0.12.0`, 2026-12-06) anchor for Win11 Mica foreground rendering and opaque menu/tooltip halo fixes only; this anchor is **未验证** on `gpui v0.3.0` and `gpui-kit v1.1.0`. No new **HyperGlass**, Windows 10, Tauri/WebView, or macOS recipe in this file has a local run anchor.
- **source**: public OS API contracts (Microsoft Learn Win32/WinRT/DWM/DXGI/DirectComposition docs and Apple Developer AppKit docs), pinned upstream `zed-industries/gpui` `v0.3.0` (`531fd5df`, split crates `gpui_platform_windows` and `gpui_renderer_d3d11`), and pinned upstream `tauri-apps/window-vibrancy` `v0.9.0` (tag `window-vibrancy-v0.9.0`, Apache-2.0 OR MIT) source read directly. Nothing was executed for a **source** claim.
- **未验证**: every unexecuted cross-platform recipe, shader parameter mapping, Windows 10 fallback, macOS curve, Tauri/WebView binding, **Optical Lens**, **Liquid Control**, and **HyperGlass** runtime behaviour. Every `rustyfiles`-sourced external `DirectComposition` mounting or GPUI compatibility observation keeps the exact provenance `observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI`.

`Last verified: <date> against <link>` marks when an OS API or pinned `zed-industries/gpui` `v0.3.0` (`531fd5df`) source statement was checked.

Clean-room & MIT attribution notice: no text, code, shaders, or configuration in this file comes from AGPL-3.0 third-party repositories or from `longbridge/gpui-kit` skills (`NOASSERTION`). Architectural patterns are cleanly documented with MIT attribution to `rustyfiles` (MIT — cross-platform material stratification, unified configuration contract, Windows 10/11 backdrop guards, macOS **Surface Wash** curves, external `DirectComposition` lifecycle, **Optical Lens**, and **Liquid Control**) and `tomacco/amazing-glass` (MIT — 3-pass real-time refraction and mip-blur optical shader model).

## 1. Unified user configuration contract

All desktop hosts (GPUI, Tauri/WebView, and macOS Swift/AppKit) persist one portable appearance schema while displaying only controls that actually take effect on the active OS (honest capability stratification per **ADR-0001**):

| Field | Type & allowed values | Default | Scope & UI visibility contract |
| --- | --- | --- | --- |
| `theme` | `"system" \| "light" \| "dark" \| "black"` | `"system"` | Cross-platform colourway polarity; `"black"` selects OLED Pure Black and unconditionally forces opaque `Solid` (`alpha == 1.0`). |
| `backdrop` | `"mica" \| "mica_alt" \| "acrylic" \| "solid" \| "hyperglass"` | `"mica"` (Win11 `>= 22621`); `"solid"` (Win10 `< 22621`, Linux); native glass/translucent/solid map on macOS | Main window material. **HyperGlass** is strictly opt-in and never the default (**ADR-0002**). Unsupported options are hidden from the picker rather than disabled placeholders. |
| `menu_material` | `"automatic" \| "mica" \| "mica_alt" \| "acrylic" \| "solid" \| "hyperglass"` | `"automatic"` | Independent popup/menu surface setting on Windows 11 (`build >= 22621`). Hidden and forced to `"solid"` on Windows 10 (`build < 22621`) and Linux. |
| `solid_cleartype` | `bool` | `false` | Windows 11 (`build >= 22621`) sub-toggle shown only when `backdrop == "solid"`. `false` keeps an instant-toggle Mica backing under an opaque client fill for flicker-free live switches; `true` switches to full opaque DWM backing for sharper ClearType subpixel text rendering. |
| `hg_frost` | `u8` (`0..=100`) | `52` | **HyperGlass** frost blur depth (mip level sampling). Shown only when `backdrop == "hyperglass"` on Windows. |
| `hg_tint` | `u8` (`0..=100`) | `50` | **HyperGlass** theme tint blend strength. Shown only when `backdrop == "hyperglass"` on Windows. |
| `hg_refraction` | `u8` (`0..=100`) | `67` | **HyperGlass** Snell edge and **Optical Lens** refraction strength. Shown only when `backdrop == "hyperglass"` on Windows. |
| `hg_saturation` | `u8` (`0..=100`) | `62` | **HyperGlass** behind-window backdrop chroma saturation. Shown only when `backdrop == "hyperglass"` on Windows. |
| `hg_surface` | `u8` (`0..=100`) | `50` | **Surface Wash** readability veil opacity over **HyperGlass** (Windows) or `NSGlassEffectView` / `NSVisualEffectView` (macOS). |
| `hg_freeze_behind` | `bool` | `false` | Freezes live **HyperGlass** capture while unfocused to save GPU/battery; thaws immediately on foreground activation or pointer enter. Shown only when `backdrop == "hyperglass"`. |

- **One-click Reset**: The **HyperGlass** tuning panel MUST provide a single-click **Reset** action restoring `[hg_frost, hg_tint, hg_refraction, hg_saturation, hg_surface]` to `[52, 50, 67, 62, 50]` (and leaving user theme/backdrop selection intact) (**未验证**).
- **Effective controls**: Hide every advanced control unless HyperGlass is actually running. A saved preference alone cannot enable a slider.
- **No fake or no-op controls**: Persisted config files retain unknown or inactive fields untouched so synced profiles round-trip cleanly across machines, while the settings UI hides every picker option and slider that has no runtime effect on the current OS (**ADR-0001**).

## 2. Cross-platform OS capability and degradation truth table

### Material decision

Keep the **preference**, **effective material** and **reason** visible separately. Re-evaluate each window at startup and on every setting, permission, capability or device change. Keep the saved preference through overrides. A failed or revoked session cannot restore itself by clearing a visual restriction.
+
+For advice, read the existing contract and identify the shipped target and window owner first. Keep working Solid and explicitly chosen Synthesized Glass surfaces. Neither is missing Mica. In a mixed workspace, share semantic roles, then map and test them per renderer. Dependency names do not establish window support. For a flat Windows GPUI window or a faded selection, start with [Mica diagnosis](gpui-windows.md#mica-diagnosis). For [NSH targets](implementation-nsh.md#5-windowbackdrop--glasseffect-eight-target-stratification), distinguish native windows, Web output and embedded content. Report unknowns and stop without writing.

1. **Intent.** Read the current Design Contract first. Keep `style:airy-glass` (Synthesized Glass) when requested or already selected. A generic desktop frosted window defaults to `style:native-glass` (System Backdrop). A catalog suggestion cannot replace a contract, authorize capture or prove host support. Keep other contracts intact unless a change was requested. Use [routing](routing.md) for candidates.
2. **Overrides.** Apply the table below before material probes. A system prohibition is binding even if the application allows transparency. When both reduce switches apply, cite the system first. Keep the OLED ground under reduction and under High Contrast only if the active contrast palette permits pure black. Otherwise follow that palette. Reduce Motion independently removes glides, morphing and animated sampling transitions.
3. **Capability.** Use only the OS and host intersection below. Require a verified window composition path, active permission **and** an explicit HyperGlass selection before any capture. No capture for ordinary glass, previews, Air Bloom, Surface Wash, Optical Lens or Liquid Control. On refusal, revocation, opt-out or capability loss, stop capture immediately, release frames, exclusion state and GPU resources, and hide advanced controls. For an isolated advanced failure use an allowed System Backdrop. A failed system material ends in Solid. Report what failed and what actually runs.
4. **Restoration.** Re-read live conditions, including consent. Reapply the retained preference only when permitted. Leave revoked capture off until renewed authorization. Keep controls bound to the effective material, including while a previous choice is suspended.

During the [desktop replay](motion-libraries.md#desktop-replay), reset to the same scene to test Reduce Motion alone and Reduce Transparency alone. Then enable both and clear one at a time in **both orders**. Check the remaining restriction after each change. Record preference, effective material and reason alongside the observed movement. Compare selected text and the keyboard focus ring against busy content on glass, fully opaque fallback and permitted restoration. Keep the existing glass choice when justified. Try releasing the app override while a host restriction or capability loss still applies.

The offline [resolver](../scripts/materials.py) implements this decision. Pass one JSON object on stdin to `python "<skill-dir>/scripts/materials.py"` (`py -3` also works). Use the skill directory shown at load time for `<skill-dir>`. For existing Atlas provenance add `--design <project-root>/DESIGN.md`. Review custom contracts manually (`preserve`). Use `request.selection` for a **confirmed** choice (`auto` for ordinary requests), never infer permission from `request.prompt`. Without host facts the command returns only preference. With `host` and `settings` it models a single surface, without I/O to the host. See the [decision rows](../tests/fixtures/material-decisions.json) and [replay](../reports/193.md). The result's `capture` flag describes an authorized, already functioning **simulation**, never a permission grant.

 Open the [offline glass preview](../assets/reference/native-glass/index.html) to compare preference, effective material and reason. Only simulated **Mica or Mica Alt** exposes two controls. Increase 底材显露度 to weaken the app's root tint, or increase 表面保护度 to strengthen the wash behind navigation and copy. Hold the other setting fixed, not the resulting pixels. Check the local readability floor and reset the scene. These are demonstrations, not saved settings or DWM blur controls. HyperGlass has separate optical controls. Try Reduce Transparency, then clear it and check permitted restoration. The [earlier browser replay](../reports/194.md) covers decision rows and contrast samples. Browser simulations cannot verify native composition, capture or permissions.

To check an ordinary preference only, send `{"request":{"selection":"auto"}}` on stdin.
The reply `{"preference":"system"}` leaves support and effective pixels unverified.

Send UTF-8 JSON (an initial BOM is optional). Invalid input exits with code 2, explains the problem on stderr and emits no decision. Successful calls exit with code 0.

- `request.selection` accepts `auto`, `system`, `synthetic`, `solid`, `mica`, `mica_alt`, `acrylic`, `hyperglass`, `liquid_glass`, `vibrancy` or `web-filter`. Optional `request.prompt` is text. Supply a known contract ID as `contract` or use `null` for no contract.
- `--design` takes precedence over `contract`. With `auto`, the resolver requires a unique, verified catalog marker on its own unindented line in the document body. Fenced, inline, indented and quoted examples do not establish a preference. Missing, stale or conflicting provenance yields `preserve`.
- For a full decision, supply both `host` and `settings`. Use the [decision rows](../tests/fixtures/material-decisions.json) as complete inputs. The resolver ignores their expected outputs.

| Required fields | Accepted values |
| --- | --- |
| `host.stack`, `host.os` | Stack is `gpui`, `tauri`, `tauri-webview`, `web`, `appkit` or `nsh`. OS is `windows`, `macos` or `linux`. |
| `host.version`, `host.surface` | Positive integer Windows build or OS major version, or `null` if unknown. Surface is `main`, `popup` or `secondary`. |
| `host.materials` | Array of nonempty strings naming supported materials. Use `[]` for none. Only exact names match. |
| `host.mount`, `host.capture_result` | Mount is `none`, `same-hwnd` or `verified`. Capture result is `inactive`, `ok`, `failed` or `revoked`. |
| `host.backdrop_ok`, `host.capture_permission`, `host.contrast_black` | JSON booleans |
| `settings.high_contrast`, `settings.system_reduce`, `settings.app_reduce`, `settings.oled`, `settings.reduce_motion` | JSON booleans |

### Unconditional override precedence (evaluated first)

Each match forces opaque `Solid` (`alpha == 1.0`) across the main window, toolbars, popups and dialogs, disabling **System Backdrop**, **HyperGlass**, **Optical Lens** and **Liquid Control**.

| Priority | Condition | Detection API | Forced result | Status |
| --- | --- | --- | --- | --- |
| 1 | High Contrast active | Win32 `SystemParametersInfoW(SPI_GETHIGHCONTRAST)` (`HCF_HIGHCONTRASTON`); macOS Increase Contrast; Linux high-contrast theme | Opaque `Solid` (`alpha == 1.0`), flat high-contrast tokens | **source** for Win32 `SPI_GETHIGHCONTRAST` / `HIGHCONTRASTW`; live High Contrast wiring **未验证** |
| 2 | System or in-app Reduce Transparency enabled | WinRT `UISettings.AdvancedEffectsEnabled == false`; macOS `NSWorkspace.accessibilityDisplayShouldReduceTransparency`; or in-app Reduce Transparency switch | Opaque `Solid` (`alpha == 1.0`), pre-composited `opaque()` tokens | **source** for `AdvancedEffectsEnabled` and `accessibilityDisplayShouldReduceTransparency`; in-app switch on Win11 **run** (stock gpui-pre 0.3.15); OS toggle live wiring **未验证** |
| 3 | OLED Pure Black (`theme == "black"`) | User config `theme == "black"` | Opaque `Solid` (`alpha == 1.0`) on pure black (`#000000`) ground; disables all translucency and capture | **未验证** |

Last verified: 2026-12-07 against [SystemParametersInfoW][ms-spi], [HIGHCONTRASTW][ms-highcontrast], [UISettings.AdvancedEffectsEnabled][ms-advanced-effects] and [accessibilityDisplayShouldReduceTransparency][apple-a11y-trans].

### 010 · Layered glass / 液态玻璃材质

Use this when captions or focus disappear over bright sky, dark photos or a textured rail. Keep an already readable solid surface, especially a chart or dense table. Keep type, layout, semantic colours, selection and focus geometry fixed. Preserve native Light/Dark/OLED and their opaque variants, and the existing airy colourway dial.

- Start with backing, then a tinted **Surface Wash**, optional edge light, and separately painted foreground. First increase protection behind copy. Confine optional refraction to the edge. Never blur text. Air Bloom is a gradient field, Optical Lens marks selection, Liquid Control indicates input. None supplies a window material.
- Use local Web `backdrop-filter` only over useful detail. With unreliable sampling, a missing filter or too little contrast, use a theme fill with an explicit edge. The airy `sheet-solid` recipe at `0.96` still transmits background. When opacity is mandatory, remove filters, flatten layers against a fixed opaque parent and paint every final surface at `alpha == 1.0`.
- Swap the backing through black, white and detailed light/dark images. Tab, select, press and induce an error. Require ordinary and secondary text ≥4.5:1, essential boundaries and focus ≥3:1 against adjacent colours. Toggle reduction and compare pixels on the same patch across wallpapers. Under a forced opaque result no wallpaper variation should remain. Remove the override and verify preference and focus survive. See [sidebar protection](sidebar-architecture.md) and `problem-index.md` → Visual effects.

Adapted judgment from [Vibe Design 010](https://vibedesign.tips/zh/010-liquid-glass/) and its [companion](https://vibedesign.tips/skills/kubai-liquid-glass/SKILL.md). The example blur amount is not a default.

### OS capability & degradation matrix

| OS tier | Build / version detection | Main window materials | Popups, menus & secondary windows | Exposed tuning & mandatory disclosures | Status |
| --- | --- | --- | --- | --- | --- |
| **Windows 11 (`build >= 22621`)** | `RtlGetVersion` (`RTL_OSVERSIONINFOW.dwBuildNumber >= 22621`), or `CurrentBuild` registry fallback; never manifest-spoofed `GetVersionEx` | All 5 backdrops: `mica` (`DWMSBT_MAINWINDOW`), `mica_alt` (`DWMSBT_TABBEDWINDOW`), `acrylic` (`DWMSBT_TRANSIENTWINDOW`), `solid` (with `solid_cleartype` ClearType opaque backing vs instant-toggle Mica backing), and opt-in `hyperglass`. Explicitly restore `DWMWA_WINDOW_CORNER_PREFERENCE = DWMWCP_DEFAULT` on the main window after leaving Acrylic. In Tauri hosts using `window-vibrancy v0.8.0+` / `v0.9.0`, handle propagated `DwmSetWindowAttribute()` errors explicitly (falling back to `Opaque`) and re-sync `DWMWA_USE_IMMERSIVE_DARK_MODE` plus material refresh on in-app light/dark switches. | Independent `menu_material` (`automatic \| mica \| mica_alt \| acrylic \| solid \| hyperglass`). Over light-mode Acrylic popups/menus, apply a `0.8` near-white **Surface Wash** veil to preserve legibility over dark wallpapers. Self-drawn opaque menus remain the zero-halo baseline. | Full Win11 picker + `menu_material`; show `solid_cleartype` under `solid`; show 5 **HyperGlass** sliders + **Reset** + `hg_freeze_behind` only under `hyperglass`. | **source** for `RtlGetVersion`, `DWMWA_SYSTEMBACKDROP_TYPE`, `DWMWA_WINDOW_CORNER_PREFERENCE` (`DWMWCP_DEFAULT`), `DWMWA_USE_IMMERSIVE_DARK_MODE`, `window-vibrancy v0.9.0` `DwmSetWindowAttribute()` error propagation, and `gpui_platform_windows` `>= 22621` gate (`v0.3.0`); Win11 Mica foreground rendering & opaque menu halo fix **run** (stock gpui-pre 0.3.15); `mica_alt`, `acrylic`, `0.8` light-Acrylic popup veil, `DWMWCP_DEFAULT` post-Acrylic restoration, `solid_cleartype`, `menu_material`, `hyperglass`, and Tauri `window-vibrancy v0.9.0` runtime refresh **未验证** (`observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI`) |
| **Windows 10 (`build < 22621`)** | Real OS build via `RtlGetVersion` / `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\CurrentBuild` — never `GetVersionEx` | **Hide `mica` and `mica_alt`** from pickers. Allow only `solid`, legacy blur-behind `acrylic` (`SetWindowCompositionAttribute` / `ACCENT_ENABLE_ACRYLICBLURBEHIND`, undocumented), and DXGI **HyperGlass** on the **main window only**. | **Force opaque `solid` fills (`alpha == 1.0`)** on all popups, menus, tooltips, and secondary windows; hide `menu_material` to avoid blurred non-client frame and shadow artifacts. | Show inline disclosure stating Windows 10 supports translucent/HyperGlass backdrops on the **main window only** (popups stay opaque) plus DXGI screenshot-exclusion disclosure when **HyperGlass** is active. | **source** for `RtlGetVersion` and `gpui_platform_windows/src/window.rs` returning early below `22621` (`v0.3.0`); legacy blur-behind Acrylic and Win10 DXGI **HyperGlass** **未验证** |
| **macOS 26+** | Runtime availability check (`@available(macOS 26, *)`) | Native `NSGlassEffectView` (`hasShadow = false`) for frosted glass + `NSVisualEffectView` translucent mode + `Solid` (`alpha == 1.0`). In Tauri hosts, `window-vibrancy v0.9.0` configures `apply_liquid_glass` via `LiquidGlassOptions` (`content_view`, `opaque`, `radius`, automatic `clipsToBounds` on `radius > 0.0`, and `v0.8.1` `.interactive(true)` -> `NSGlassEffectView.effectIsInteractive` active on macOS 27.0+ only and silently ignored on macOS 26 and earlier); note `"transparent": true` + `"macOSPrivateApi": true` boundary and dark transparent window loss of system highlight border. | Popovers/menus use `NSGlassEffectView` (`hasShadow = false`) or `NSVisualEffectView` `.popover` with readable **Surface Wash**, or opaque `Solid` under overrides. | Expose native glass / translucent / solid picker + **Surface Wash** slider (`hg_surface`) + **Liquid Control** styling. Hide Windows-only DXGI frost/tint/refraction/saturation sliders. | **source** for `window-vibrancy v0.9.0` `LiquidGlassOptions` / `clipsToBounds` / `.interactive(true)` API contract; `NSGlassEffectView` runtime behaviour, macOS 27.0+ interactivity, and asymmetric wash curves **未验证** |
| **macOS 13–15** | Runtime macOS version check (`13 <= major < 26`) | Honest degradation to `NSVisualEffectView` presets: `.sidebar`, `.underWindowBackground`, `.hudWindow`, `.popover`, plus `Solid` (`alpha == 1.0`). Strictly **no `ScreenCaptureKit`** and **no Screen Recording permission prompts**. | `NSVisualEffectView` `.popover` / `.hudWindow` with **Surface Wash**, or opaque `Solid` under overrides. | Expose translucent / solid picker + **Surface Wash** slider (`hg_surface`) + **Liquid Control** styling. Hide `NSGlassEffectView` and Windows DXGI **HyperGlass** sliders. | **source** for `NSVisualEffectView` and `.sidebar` / `.underWindowBackground` / `.hudWindow` / `.popover` presets; **Surface Wash** and **Liquid Control** visual tuning **未验证** |
| **Linux** | All X11 / Wayland sessions | Fixed `Opaque` (`Solid`, `alpha == 1.0`) with stepped neutral layers (`canvas` / `surface` / `surface-raised`) across the cross-stack `AppearanceConfig` contract (`desktop-shell-settings.md`, `sidebar-architecture.md`, `DA12`, and GPUI Linux). See the upstream Tauri host optional extension note below for `window-vibrancy v0.9.0` Wayland `ext-background-effect-v1` (NOT in `AppearanceConfig`). | Fixed `Opaque` (`Solid`, `alpha == 1.0`) with 1 px borders. | Hide backdrop picker, `menu_material`, and all **HyperGlass** sliders; keep `theme` polarity (`system \| light \| dark \| black`). | **未验证** |

### macOS 26+ asymmetric light/dark Surface Wash curves

On macOS 26+ (`NSGlassEffectView`, `hasShadow = false`), the single **Surface Wash** slider (`hg_surface`, `0..=100`) drives asymmetric piecewise-linear opacity curves because dark glass stays legible at low veil alpha whereas light glass requires a substantially stronger wash to avoid busy desktop bleed-through (**未验证**):

| Polarity | Slider `0` | Slider `50` (panel / chrome) | Slider `100` (panel / chrome) | Design rationale |
| --- | --- | --- | --- | --- |
| Light mode | `0.00 / 0.40` (panel / chrome floor) | `0.62 / 0.78` | `0.85 / 0.92` | High bright veil preserves dark-ink contrast (`>= 4.5:1`) over saturated wallpapers without muddying text. |
| Dark mode | `0.00 / 0.12` (panel / chrome floor) | `0.18 / 0.22` | `0.40 / 0.45` | Restrained dark veil preserves luminous depth while preventing washed-out grey fog. |

### Shared cross-host integration map

- **GPUI (Windows / macOS / Linux)**: Keep stock upstream `gpui` / `gpui-pre` / `gpui-kit`; map **System Backdrop** via `WindowBackgroundAppearance` + `RootPlugin` (`transparent_black()` root over glass, `opaque()` flattened tokens under overrides) and mount opt-in **HyperGlass** externally via `DirectComposition` (Section 3). See [implementation-gpui.md](implementation-gpui.md) and [gpui-windows.md](gpui-windows.md).
- **Tauri/WebView (Windows WebView2 / macOS WKWebView / Linux WebKitGTK)**: Apply the identical capability matrix and config schema in the Rust backend; set transparent WebView background when glass is active, only mount explicitly authorized **HyperGlass** behind a verified free WebView2 composition target on Windows (`topmost = false`), apply `NSGlassEffectView` / `NSVisualEffectView` behind `WKWebView` on macOS (or via `tauri-apps/window-vibrancy v0.9.0` `LiquidGlassOptions` with `clipsToBounds` and macOS 27.0+-only `.interactive(true)`, handling Windows `DwmSetWindowAttribute()` errors and in-app dark-mode `DWMWA_USE_IMMERSIVE_DARK_MODE` refresh), and keep Linux on opaque neutral CSS tokens across the cross-stack baseline. **Upstream Tauri Linux optional extension note**: `window-vibrancy v0.9.0` also exposes `apply_wayland_blur` / `clear_wayland_blur` (`ext-background-effect-v1` on Wayland compositors such as **KDE Plasma 6.8+**, optional `RoundedRect`, **source**; runtime **未验证**); treat it strictly as an upstream Tauri host optional extension that is **not** part of cross-stack `AppearanceConfig` and never overrides High Contrast, Reduce Transparency, OLED Pure Black (`#000000`), GPUI Linux, or non-supporting sessions (`Opaque` / `Solid`, `alpha == 1.0`). See [implementation-tauri.md](implementation-tauri.md) (**未验证**).
- **macOS Swift/AppKit**: Host `NSGlassEffectView` (`hasShadow = false`, macOS 26+) or `NSVisualEffectView` (`.sidebar`, `.underWindowBackground`, `.hudWindow`, `.popover`, macOS 13–15) behind AppKit/SwiftUI content, apply the asymmetric **Surface Wash** curve, and activate **Liquid Control** morphing only when glass is active and reduced motion is off (**未验证**).

Last verified: 2026-12-24 against [RtlGetVersion][ms-rtlgetversion], [RTL_OSVERSIONINFOW][ms-rtl-osver], [DwmSetWindowAttribute][ms-dwm-set], [DWMWINDOWATTRIBUTE][ms-dwm-attr], [DWM_SYSTEMBACKDROP_TYPE][ms-dwm-backdrop], [DWM_WINDOW_CORNER_PREFERENCE][ms-dwm-corner], [window.rs][g-win-window], [NSVisualEffectView][apple-vev], [NSVisualEffectView.Material][apple-vev-material], [window-vibrancy src/lib.rs][wv-lib], [window-vibrancy src/macos/liquid_glass.rs][wv-macos-lg], [window-vibrancy src/windows.rs][wv-windows], [window-vibrancy src/linux.rs][wv-linux] and [window-vibrancy CHANGELOG.md][wv-changelog].

## 3. Opt-in HyperGlass architecture blueprint

### External `DirectComposition` mounting without engine forks

Per **ADR-0002** and **ADR-0005**, never fork or patch `gpui` / `gpui_platform_windows` / `gpui_renderer_d3d11` (or WebView2) to inject custom backdrop passes into the UI renderer:

1. **External bottom target (host-dependent prerequisite)**: Create a dedicated D3D11 device, DXGI swap chain (`DXGI_ALPHA_MODE_PREMULTIPLIED`), and `IDCompositionDevice` for the **HyperGlass** layer, and bind it via `IDCompositionDevice::CreateTargetForHwnd(hwnd, FALSE)` (`topmost = false`, **source** for `CreateTargetForHwnd`) ONLY when the host UI framework does not already occupy the `topmost = false` slot on that `HWND` (for example, Tauri WebView2 remains separate from GPUI's renderer change, **未验证**).
2. **GPUI `v0.3.0` `CreateTargetForHwnd(hwnd, false)` slot conflict (**ADR-0005**)**: At historical `zed-industries/zed@322cd509` (`crates/gpui_windows/src/directx_renderer.rs:1017`), stock GPUI called `CreateTargetForHwnd(hwnd, true)` (`topmost = true`). At `zed-industries/gpui@v0.3.0` (`531fd5df`), `crates/gpui_renderer_d3d11/src/directx_renderer.rs:1085` creates GPUI's `CreateSwapChainForComposition` target with `CreateTargetForHwnd(hwnd, false)` (`topmost = false`, **source**). Because a single `HWND` allows only one `topmost = false` DirectComposition target, binding a second `CreateTargetForHwnd(hwnd, false)` target on the same `HWND` hits a slot conflict (`DCOMPOSITION_ERROR_WINDOW_ALREADY_COMPOSED`) and cannot sit behind stock GPUI `v0.3.0`. Always probe your resolved `directx_renderer.rs` via `cargo metadata` first; unless a verified fork-free alternative (such as an owned/backing window strategy, **未验证**) is proven on the target build, fail closed and automatically fall back to **System Backdrop** (`Mica` on Win11 `>= 22621`) or `Solid` (`Opaque`).
3. **Composition ordering & provenance**: Mounting a sibling `DirectComposition` target (`topmost = false`) underneath GPUI's composition swap chain without modifying GPUI is **未验证** (`observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI`). Always probe and verify Z-order, resize synchronization, and input hit-testing on the target upstream build before enabling the option in production.

### Dual capture backend with permission checks

Only after the [material decision](#material-decision) permits an explicitly selected **HyperGlass** session, choose an authorized backend by real OS build (`RtlGetVersion`) and capability. Permission denial or revocation ends all capture paths.

1. **Primary — `CaptureMode::Session` (Windows 11 24H2, `build >= 26100`)**:
   - Uses `Windows.Graphics.Capture` display capture after confirming `graphicsCaptureWithoutBorder == Allowed` so no yellow capture border is drawn (**source** for `Windows.Graphics.Capture` overview).
   - Attaches a **per-session window exclusion list** containing the application's own `HWND`s so the app captures desktop content strictly behind itself while remaining visible to third-party screenshots, screen recordings, and screen sharing.
   - **Experimental COM boundary**: The 24H2 per-session display exclusion WinRT COM interfaces **`IDisplayGraphicsCaptureSession`** and **`IDirect3D11CaptureFrame3`** require hand-declared WinRT COM vtable bindings (experimental boundary, **未验证**). Probe via `QueryInterface`. Stop on `E_ACCESSDENIED` or border-policy refusal. An unavailable interface (`E_NOINTERFACE`) permits only a separately authorized and supported alternative.
2. **Conditional alternative — `CaptureMode::Affinity` (Windows 10 `< 22621`, Windows 11 `< 26100`, or unavailable session API)**:
   - Uses DXGI Desktop Duplication (`IDXGIOutputDuplication`) combined with `SetWindowDisplayAffinity(hwnd, WDA_EXCLUDEFROMCAPTURE)` (**source** for `IDXGIOutputDuplication` and `SetWindowDisplayAffinity` / `WDA_EXCLUDEFROMCAPTURE`).
   - **Mandatory in-UI disclosure**: Because `WDA_EXCLUDEFROMCAPTURE` hides the window from every capture consumer on the host, the appearance settings panel MUST display a clear inline notice stating that under `CaptureMode::Affinity`, application windows are hidden from screenshots, recordings, and screen sharing.
3. **Terminal fallback**: If `CaptureMode::Affinity` also fails (headless/RDP session, secure desktop, unsupported adapter, unrecoverable `DXGI_ERROR_DEVICE_REMOVED`), immediately drop to `Mica` (Win11 `>= 22621`) or `Solid` (`alpha == 1.0`), release capture resources, and surface the structured failure reason in settings (**未验证**).

Last verified: 2026-12-16 against [CreateTargetForHwnd][ms-dcomp-target], [Windows.Graphics.Capture][ms-wgc-overview], [IDXGIOutputDuplication][ms-dxgi-dup], [SetWindowDisplayAffinity][ms-display-affinity] and [directx_renderer.rs][g-win-dx].

### 3-pass optical shader pipeline

Adapted from the `tomacco/amazing-glass` (MIT) optical model for desktop UI framing (all shader passes and coefficients **未验证**):

1. **Pass 1 — `PSCrop` (Region crop, rotation & HDR tone map)**:
   - Crops the full-monitor capture texture to the physical window rectangle (clamped to the active monitor work bounds).
   - Applies inverse `DXGI_MODE_ROTATION` (`Identity`, `Rotate90`, `Rotate180`, `Rotate270`) UV transforms so portrait and rotated multi-monitor layouts align pixel-for-pixel.
   - Detects HDR `scRGB` (`R16G16B16A16_FLOAT`) capture surfaces and applies shoulder tone mapping (`scRGB` → SDR `sRGB`) so bright HDR content behind the window does not clip into blinding white patches behind UI text.
2. **Pass 2 — `PSDown` (13-tap Jimenez 9-level mip pyramid)**:
   - Generates a **9-level mip pyramid** (`mip 0` full-res through `mip 8` `1×1` average) using Jorge Jimenez's **13-tap** downsample filter (five overlapping bilinear box/tent taps weighted to suppress firefly highlights and temporal shimmering while windows or behind-window content scroll).
   - Continuous frost depth samples adjacent mip levels with trilinear interpolation driven by `hg_frost`.
3. **Pass 3 — `PSGlass` (Snell refraction, bevels, colour grading & Optical Lenses)**:
   - Evaluates rounded-rectangle signed distance fields (SDFs) for the main window glass contour and up to **`MAX_LENSES = 8`** active **Optical Lens** pills passed in a per-frame constant buffer.
   - Performs **smooth corner-normal separation** along rounded edges so **Snell refraction** offsets bend smoothly around corners without diagonal miter seams.
   - Synthesizes directional **rim highlight** (top/edge specular catch-light) and **inner shade** (subtle interior recess) for depth cues.
   - Applies behind-glass **saturation** (`hg_saturation`), **luma** bounding/normalization, theme **tint** (`hg_tint`), and **Surface Wash** readability veil (`hg_surface`).

### Piecewise linear `0..=100` slider mappings & bar wash floor

Each of the five **HyperGlass** sliders uses a two-segment piecewise linear mapping anchored at the canonical defaults **`[52, 50, 67, 62, 50]`** (`0 -> min`, `default -> nominal`, `100 -> max`), keeping adjustment sensitivity balanced around the Reset baseline (**未验证**):

| Slider | Default anchor | `0` (min) | At default anchor (nominal) | `100` (max) | Shader target |
| --- | --- | --- | --- | --- | --- |
| `hg_frost` | `52` | `0.0` (sharp `mip 0`) | `4.2` mip level | `8.0` mip level | `PSDown` / `PSGlass` continuous mip LOD |
| `hg_tint` | `50` | `0.00` (neutral) | `0.35` blend | `0.75` blend | `PSGlass` theme colour tint mix |
| `hg_refraction` | `67` | `0.00` (flat blur) | `1.00` nominal Snell offset | `1.50` deep bevel | `PSGlass` Snell edge & lens IOR displacement |
| `hg_saturation` | `62` | `0.00` (monochrome) | `1.15` chroma preserve | `1.85` vivid | `PSGlass` backdrop luma-chroma saturation |
| `hg_surface` | `50` | `0.00` (bare body) | `0.45` light / `0.25` dark | `0.85` light / `0.55` dark | Body **Surface Wash** veil alpha |

- **Bar Surface Wash readability floor (`0.40–0.70`)**: Windows **HyperGlass** and light-mode chrome strips carrying primary navigation, titles, or controls (title bar, toolbar, tab bar, status bar) enforce a dedicated **Surface Wash** floor in the `0.40–0.70` range (never dropping below `0.40` even if `hg_surface == 0`) so text and icon legibility hold against high-contrast behind-window content; on macOS dark `NSGlassEffectView` chrome, the asymmetric dark curve uses a `0.12` floor (Section 2 and [implementation-macos.md](implementation-macos.md) Section 3) (**未验证**).

## 4. Lifecycle, power governance, and backdrop luma readback

- **Safe startup placeholder (`Initializing` → `Running`)**:
  - Open the window immediately on `Mica` (Win11 `>= 22621`) or opaque `Solid` (Win10 / fallback) so startup never flashes blank or black frames while WGC/DXGI initializes asynchronously.
  - Reveal the transparent UI root and external **HyperGlass** swap chain only after the first valid composited frame transitions the backend to **`Running`** (**未验证**).
  - On any startup or runtime failure, transition to `Failed`, restore Mica or opaque `Solid` immediately, tear down capture/D3D surfaces, and surface the human-readable error reason in settings (**未验证**).
- **Dynamic frame-rate & pause governance**:
  - **Foreground (AC power)**: cap capture + composition at **`60 fps`**.
  - **Battery power**: detect via `GetSystemPowerStatus` (`ACLineStatus == 0`, **source**) and cap at **`30 fps`** (**未验证**).
  - **Background (unfocused visible window)**: cap at **`20 fps`** (or pause to `0 fps` when `hg_freeze_behind == true`) (**未验证**).
  - **Automatic pause (`0 fps`)**: pause capture and shader passes whenever the desktop frame is **idle** (zero dirty/damage rects), or the window is **hidden**, **minimized** (`IsIconic`), **cloaked** (`DWMWA_CLOAKED` on another virtual desktop), or fully **occluded** (**未验证**).
  - **`15 s` mip pyramid release**: after **`15 s`** continuously paused, release the 9-level `PSDown` mip pyramid intermediate textures to free VRAM and reallocate lazily on resume (**未验证**).
  - **`hg_freeze_behind` thaw rule**: when `hg_freeze_behind == true`, keep the last composited frame frozen while unfocused and **thaw immediately** upon window **foreground** activation or **pointer enter** (**未验证**).
- **Zero-cost backdrop luma readback**:
  - Sample average behind-window luminance (**luma**) directly from the `1×1` top level (`mip 8`) of the existing 9-level `PSDown` pyramid via a tiny asynchronous staging copy (1–2 frames latency, zero extra shader pass, zero GPU pipeline stall). Use the readback luma to nudge chrome wash opacity or contrast guards without polling pixels on the CPU (**未验证**).

Last verified: 2026-12-07 against [GetSystemPowerStatus][ms-power-status] and [DWMWINDOWATTRIBUTE][ms-dwm-attr].

## 5. Optical Lens and Liquid Control interaction specs

### Optical Lens (HyperGlass active-item refractive layer)

- **Slot budget & geometries**: `PSGlass` accepts up to **`MAX_LENSES = 8`** concurrent refractive lens descriptors per frame across three canonical shapes (**未验证**):
  1. **Row capsule**: active sidebar or list row pill, corner radius clamped to a maximum of **`14 px`**.
  2. **Tab**: **top-rounded**, **bottom-clipped** capsule flush with the content boundary.
  3. **Circle button**: circular refractive lens behind active icon or toggle controls.
- **Spring glide**: When selection changes within a group, interpolate lens origin and size with a critically damped **spring glide** (disabled immediately when `reduce_motion` is active).
- **Scroll / resize stand-in phase machine**: Because the UI swap chain and the external `DirectComposition` **HyperGlass** target commit on separate frames, dragging a scroll container or resizing the window can cause 1-frame visual drift between UI text and the behind-glass lens. Mitigate with a 3-state phase machine (**未验证**; `observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI`):
  1. **`Rest`**: GPU **Optical Lens** renders live on the `PSGlass` layer, locked to settled UI bounds.
  2. **`Moving`**: entered on the first scroll or resize event; hides the GPU lens slot and displays an aligned UI-layer stand-in highlight for zero-lag tracking; resets a **`140 ms`** quiet timer on each scroll/resize tick.
  3. **`Settling`**: entered once `140 ms` elapse without scroll/resize activity; re-enables the GPU **Optical Lens** at the settled bounds and runs a **`70 ms`** overlap cross-fade before retiring the UI stand-in and returning to `Rest`.

### Liquid Control (interactive glass controls)

- **Canonical interactive shapes** (**未验证**):
  - **Switch**: **`46×20`** logical px capsule track whose circular thumb expands **`1.3×`** into a clear refractive capsule while pressed or dragged.
  - **Slider**: capsule thumb morphs into a clear refractive lens during drag so the underlying track and frost refract through the thumb.
  - **Dropdown**: subtle refractive bevel lift on press/focus while keeping the opened popup menu surface governed by Section 2 (opaque `Solid` on Win10 and under overrides; `0.8` light-Acrylic veil or opaque menu on Win11).
- **Glass-only activation**: **Liquid Control** morphing and refractive styling activate **only over glass** (`HyperGlass`, macOS `NSGlassEffectView`, or macOS `NSVisualEffectView`). Under `Solid` / `Opaque`, High Contrast, or Reduce Transparency, every switch, slider, and dropdown renders as a crisp flat opaque control.
- **Reduced motion compliance**: Honor system and in-app **`reduce_motion`** (`SPI_GETCLIENTAREAANIMATION` on Windows, `NSWorkspace.accessibilityDisplayShouldReduceMotion` on macOS, `App::reduce_motion()` in GPUI — **source** for APIs; Liquid Control motion suppression **未验证**). When `reduce_motion` is true, disable spring glide, `1.3×` thumb expansion animation, and `70 ms` settling cross-fades, snapping directly to steady states.

Last verified: 2026-12-16 against [SystemParametersInfoW][ms-spi], [accessibilityDisplayShouldReduceMotion][apple-a11y-motion] and [app.rs][g-app].

## 6. Evidence ledger and sources

| Domain | Claim scope | Grade | Anchor / provenance |
| --- | --- | --- | --- |
| Win11 Mica foreground & opaque menus | Win11 `build >= 22621` Mica rendering, opaque self-drawn menus eliminating halos, in-app Reduce Transparency opaque switch | **run** (stock gpui-pre 0.3.15) | Historical `0.11.0` anchor documented in [gpui-windows.md](gpui-windows.md) (unpatched `gpui-pre =0.3.15`, Win11 Build 26300, 125% DPI, 2026-12-06; **未验证** on `gpui v0.3.0` / `gpui-kit v1.1.0`) |
| `tauri-apps/window-vibrancy` `v0.9.0` (`window-vibrancy-v0.9.0`, Apache-2.0 OR MIT) | `apply_liquid_glass` via `LiquidGlassOptions` (`content_view`, `opaque`, `radius`, `clipsToBounds` on `radius > 0.0`, `.interactive(true)` / `NSGlassEffectView.effectIsInteractive` macOS 27.0+ only), `DwmSetWindowAttribute()` error propagation, Windows `DWMWA_USE_IMMERSIVE_DARK_MODE` refresh, and upstream optional Linux `apply_wayland_blur` / `clear_wayland_blur` (`ext-background-effect-v1`, KDE Plasma 6.8+, `RoundedRect`) | **source** | Pinned `tauri-apps/window-vibrancy` `window-vibrancy-v0.9.0` source & `CHANGELOG.md` (links below; runtime **未验证**) |
| OS APIs & upstream GPUI `v0.3.0` (`531fd5df`) | `RtlGetVersion`, `DWMWA_SYSTEMBACKDROP_TYPE`, `DWMWA_WINDOW_CORNER_PREFERENCE`, `IDCompositionDevice::CreateTargetForHwnd`, `IDXGIOutputDuplication`, `SetWindowDisplayAffinity`, `GetSystemPowerStatus`, `SPI_GETHIGHCONTRAST`, `SPI_GETCLIENTAREAANIMATION`, `UISettings.AdvancedEffectsEnabled`, `NSVisualEffectView`, `accessibilityDisplayShouldReduceTransparency`, `accessibilityDisplayShouldReduceMotion`, `gpui_renderer_d3d11` `CreateTargetForHwnd(hwnd, false)` (`ADR-0005`) & `CreateSwapChainForComposition`, and `gpui_platform_windows` `< 22621` early return | **source** | Microsoft Learn, Apple Developer Documentation, and pinned `zed-industries/gpui` `v0.3.0` (`531fd5df`, see links below) |
| External `DirectComposition` mounting on GPUI, light-Acrylic `0.8` veil, `DWMWCP_DEFAULT` post-Acrylic restoration, Optical Lens scroll stand-in | Runtime composition ordering (blocked on same `HWND` in `gpui v0.3.0` per `ADR-0005`), popup veils, corner restoration, and 1-frame scroll-sync stand-in | **未验证** | `observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI` (`rustyfiles`, MIT) |
| Win11 24H2 WGC exclusion COM | `IDisplayGraphicsCaptureSession`, `IDirect3D11CaptureFrame3`, `graphicsCaptureWithoutBorder == Allowed` | **未验证** | Experimental COM boundary requiring hand-declared WinRT bindings and runtime `QueryInterface` fallback |
| HyperGlass shaders, Win10, macOS 26+ / 13–15, Linux, Tauri/WebView, Liquid Control | 3-pass `PSCrop`/`PSDown`/`PSGlass` (`tomacco/amazing-glass`, MIT), `[52, 50, 67, 62, 50]` slider curves, `0.40–0.70` bar wash floor, 60/30/20 fps & 15 s mip release, `NSGlassEffectView` curves, Linux `Opaque`, Tauri bindings | **未验证** | No local execution anchor yet; verify on real target hosts before claiming runtime proof |

Last verified: 2026-12-24 against [RtlGetVersion][ms-rtlgetversion], [DwmSetWindowAttribute][ms-dwm-set], [CreateTargetForHwnd][ms-dcomp-target], [IDXGIOutputDuplication][ms-dxgi-dup], [SetWindowDisplayAffinity][ms-display-affinity], [NSVisualEffectView][apple-vev], [window.rs][g-win-window], [directx_renderer.rs][g-win-dx], [window-vibrancy src/lib.rs][wv-lib], [window-vibrancy src/macos/liquid_glass.rs][wv-macos-lg], [window-vibrancy src/windows.rs][wv-windows], [window-vibrancy src/linux.rs][wv-linux] and [window-vibrancy CHANGELOG.md][wv-changelog].

[ms-rtlgetversion]: https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/nf-wdm-rtlgetversion
[ms-rtl-osver]: https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/ns-wdm-_osversioninfow
[ms-dwm-set]: https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/nf-dwmapi-dwmsetwindowattribute
[ms-dwm-attr]: https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/ne-dwmapi-dwmwindowattribute
[ms-dwm-backdrop]: https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/ne-dwmapi-dwm_systembackdrop_type
[ms-dwm-corner]: https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/ne-dwmapi-dwm_window_corner_preference
[ms-dcomp-target]: https://learn.microsoft.com/en-us/windows/win32/api/dcomp/nf-dcomp-idcompositiondevice-createtargetforhwnd
[ms-wgc-overview]: https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture
[ms-dxgi-dup]: https://learn.microsoft.com/en-us/windows/win32/api/dxgi1_2/nn-dxgi1_2-idxgioutputduplication
[ms-display-affinity]: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setwindowdisplayaffinity
[ms-power-status]: https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-getsystempowerstatus
[ms-spi]: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-systemparametersinfow
[ms-highcontrast]: https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-highcontrastw
[ms-advanced-effects]: https://learn.microsoft.com/en-us/uwp/api/windows.ui.viewmanagement.uisettings.advancedeffectsenabled
[apple-vev]: https://developer.apple.com/documentation/appkit/nsvisualeffectview
[apple-vev-material]: https://developer.apple.com/documentation/appkit/nsvisualeffectview/material
[apple-a11y-trans]: https://developer.apple.com/documentation/appkit/nsworkspace/accessibilitydisplayshouldreducetransparency
[apple-a11y-motion]: https://developer.apple.com/documentation/appkit/nsworkspace/accessibilitydisplayshouldreducemotion
[g-win-window]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui_platform_windows/src/window.rs
[g-win-dx]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui_renderer_d3d11/src/directx_renderer.rs
[g-app]: https://github.com/zed-industries/gpui/blob/v0.3.0/crates/gpui/src/app.rs
[wv-lib]: https://github.com/tauri-apps/window-vibrancy/blob/window-vibrancy-v0.9.0/src/lib.rs
[wv-macos-lg]: https://github.com/tauri-apps/window-vibrancy/blob/window-vibrancy-v0.9.0/src/macos/liquid_glass.rs
[wv-windows]: https://github.com/tauri-apps/window-vibrancy/blob/window-vibrancy-v0.9.0/src/windows.rs
[wv-linux]: https://github.com/tauri-apps/window-vibrancy/blob/window-vibrancy-v0.9.0/src/linux.rs
[wv-changelog]: https://github.com/tauri-apps/window-vibrancy/blob/window-vibrancy-v0.9.0/CHANGELOG.md
