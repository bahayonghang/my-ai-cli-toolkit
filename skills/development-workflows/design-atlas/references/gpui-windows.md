# Windows GPUI engineering reference

Read this file on demand only when targeting Windows in a GPUI project (`signals` reports `gpui` in `frameworks`), alongside [implementation-gpui.md](implementation-gpui.md). Non-Windows GPUI targets and Web/Tauri stacks skip this file.

This file follows the evidence policy in [implementation-gpui.md](implementation-gpui.md):

- **run** (stock gpui-pre 0.3.15): measured in the first-party MIT project `quanergy_client_rs` (its GPUI desktop console) on unpatched `gpui-pre =0.3.15` + `gpui-base =0.12.0` + `gpui-component =0.12.0`, release build, Windows 11 Build 26300 at 125% DPI, 2026-12-06. Every run claim in this file uses that anchor and is written that way. It is local evidence without a public link, so the `Last verified` lines cite the public source of each mechanism. The `devsweep#5` spike rows (A–F) stay in [implementation-gpui.md](implementation-gpui.md) sections 4 and 8.
- **source**: API contracts, system constants, and pinned upstream GPUI mechanics verified first-hand against Microsoft Learn official documentation or pinned `zed-industries/zed` `322cd509` source. Nothing was executed for a **source** statement.
- **未验证**: visual recipes and runtime behaviours not proven by either anchor. Observations from a third-party app using patched `gpui-pre` keep the provenance `observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI`. A stock-anchor result is 未验证 on upstream `322cd509` until reproduced there, and on any other Windows build, scale, or locale until run there.

`Last verified: <date> against <link>` marks when an API or source statement was checked. Probe your project's resolved `gpui*` crates first (`cargo metadata`, [implementation-gpui.md](implementation-gpui.md) section 2) before assuming any behaviour matches `322cd509`.

Clean-room notice: no text, code, shaders, or configuration in this file comes from AGPL-3.0 third-party repositories or from the `longbridge/gpui-kit` skills (`NOASSERTION`).

## 1. Window material and rendering pitfalls

- **Resolve the material with the R1 table (first match wins)**. Run it at startup and whenever an input changes; it decides the window background, the root fill, and the token set together:

  | Priority | Condition | `WindowBackgroundAppearance` | Root fill | Token set |
  | --- | --- | --- | --- | --- |
  | 1 | OS build `< 22621` or unknown (`RtlGetVersion`) | `Opaque` | solid `window-bg` | `opaque()` |
  | 2 | High contrast on (`SPI_GETHIGHCONTRAST`) | `Opaque` | solid `window-bg` | `opaque()` |
  | 3 | In-app reduce transparency = on | `Opaque` | solid `window-bg` | `opaque()` |
  | 4 | In-app reduce transparency = off (explicit allow) | `MicaBackdrop` | `transparent_black()` | translucent tokens; Windows still decides what it shows when its own transparency switch is off |
  | 5 | Follow system, and system transparency effects off (`AdvancedEffectsEnabled == false`) | `Opaque` | solid `window-bg` | `opaque()` |
  | 6 | Follow system, and system transparency effects on | `MicaBackdrop` | `transparent_black()` | translucent tokens |

  `opaque()` pre-composites every translucent layer onto its parent so every surface has `alpha == 1.0`. The table logic is unit-tested, and rows 1, 3, and 6 rendered: foreground Mica in light and dark, and flat `#F3F3F3` / `#202020` with a zero-pixel background difference for rows 1 and 3 (**run** (stock gpui-pre 0.3.15)). Rows 2 and 5 on a live host, and row 4 with the system switch off, are 未验证 because the host settings were not changed.
- **Gate Mica / MicaAlt on OS build >= 22621 with explicit `Opaque` fallback**:
  - `DWMWA_SYSTEMBACKDROP_TYPE` (`DWMSBT_MAINWINDOW` for Mica, `DWMSBT_TABBEDWINDOW` for MicaAlt, `DWMSBT_NONE` for none) is supported starting with Windows 11 22H2 (`dwBuildNumber >= 22621`) (**source**: `DwmSetWindowAttribute`, `DWMWINDOWATTRIBUTE`, `DWM_SYSTEMBACKDROP_TYPE`, `RtlGetVersion`, `RTL_OSVERSIONINFOW`).
  - At `322cd509`, `gpui_windows` checks `RtlGetVersion` inside `dwm_set_window_composition_attribute` and returns early without error when `!status.is_ok() || version.dwBuildNumber < 22621`, while `Window::set_background_appearance` returns `()` (**source**: `gpui_windows/src/window.rs`). If the application still paints a transparent root there, the window shows an undefined ground.
  - Query `RtlGetVersion` in application code (it is not subject to manifest version lies) before selecting `MicaBackdrop` or `MicaAltBackdrop`. To test the fallback, read an app-specific build-number override from an environment variable only when `cfg!(debug_assertions)` is set; release builds ignore it (**run** (stock gpui-pre 0.3.15) for the debug override). A real Windows 10 or Windows 11 21H2 release run is 未验证.
- **Sync `DWMWA_USE_IMMERSIVE_DARK_MODE` at four moments, unconditionally**:
  - `DWMWA_USE_IMMERSIVE_DARK_MODE` controls the dark non-client frame and Mica polarity (**source**: Microsoft Learn `DWMWINDOWATTRIBUTE` and `apply-windows-themes`).
  - At `322cd509` (and in `gpui-pre-windows` 0.3.15), `gpui_windows` calls `configure_dwm_dark_mode` at window creation and in the `WM_SETTINGCHANGE` `ImmersiveColorSet` handler. That handler first runs the application's appearance callback and then writes the **OS** appearance to the attribute (**source**: `gpui_windows/src/util.rs`, `window.rs`, `events.rs`). An app that pins its own light or dark mode therefore loses its value right after its own callback, and the Mica tint flips without any token change.
  - Write the app's effective mode with `DwmSetWindowAttribute` (1) before the first frame, (2) in every system-appearance callback, (3) on every window activation, and (4) on every settings change, whether or not the tokens changed. Call `set_background_appearance` only when the resolved material changes. DWM read-back matched the app mode (`0` light, `1` dark) in both Mica captures (**run** (stock gpui-pre 0.3.15)). Which of the four calls restores the pinned value after a live OS switch, on its first frame, is 未验证.
- **Switch `Mica -> Opaque` at runtime with a solid root plus flattened tokens**:
  - The `Opaque` arm of `set_background_appearance` only calls `set_window_composition_attribute(hwnd, None, 0)` and does not reset `DWMWA_SYSTEMBACKDROP_TYPE` (**source**, same at `322cd509` and in `gpui-pre-windows` 0.3.15). After the switch the attribute still reads back `2` (**run** (stock gpui-pre 0.3.15)).
  - Make the switch visible in the same process by repainting the root solid through the `RootPlugin` ([implementation-gpui.md](implementation-gpui.md) section 10) and swapping in the `opaque()` token set; the client area is then opaque whatever the attribute says (**run** (stock gpui-pre 0.3.15), no restart). Do not read the stale attribute as a failed switch. Writing `DWMSBT_NONE` yourself is documented (**source**) but was not run (未验证).
- **Keep menus, dropdowns, tooltips, and notices opaque with 1 px borders and no outer shadow**:
  - On translucent or Mica windows, paint menus, dropdowns, tooltips, and notifications with an opaque surface fill (`alpha = 1.0`), a 1 px border (`border_1().border_color(...)`), and `.shadow_none()` (**source** for `shadow_none` in `gpui_macros/src/styles.rs`).
  - `gpui-component` menus and string tooltips hard-code shadows that drew bright halos over dark Mica; replace them as the [implementation-gpui.md](implementation-gpui.md) section 7 pitfalls describe. Seven self-drawn menus and one flat-tooltip helper showed no halo over light or dark Mica, with full keyboard use and focus return (**run** (stock gpui-pre 0.3.15)). Only a modal dialog keeps a shadow, over an opaque `scrim`.
  - Animate dropdown open/close with clip or height transitions rather than whole-surface opacity fade-outs (**未验证**).
  - White flashes during whole-surface opacity fade-outs over Mica on some NVIDIA environments are **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI).
- **Split control boundaries from decorative hairlines**: inputs, unchecked checkboxes, radios, and switch tracks use `control-edge`, the Fluent `ControlStrongStroke` (`>= 3:1`); card, table, and tooltip hairlines stay decorative and exempt. Over the host wallpaper under Mica, sampled secondary text measured `5.52–6.67:1` and input edges `3.16–6.02:1` (**run** (stock gpui-pre 0.3.15)).
- **Avoid double-darkening; keep chart canvases solid**:
  - Keep popup and popover backgrounds solid (`alpha = 1.0`). When placing tinted controls or badges on top of translucent cards or panels, pre-blend their colour against the host surface instead of stacking translucent fills over an outer box shadow or transparent window backing.
  - GPUI paints outer `BoxShadow` across the full element box rather than strictly outside it (see [implementation-gpui.md](implementation-gpui.md) section 4); double-darkening on translucent Windows popup surfaces is **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI).
  - Paint every chart plot area with opaque `sheet-solid` under Mica and `Opaque` alike, so neither the wallpaper nor a modal `scrim` shows behind data (**run** (stock gpui-pre 0.3.15)).

Last verified: 2026-12-06 against [RtlGetVersion][ms-rtlgetversion], [RTL_OSVERSIONINFOW][ms-rtl-osver], [DwmSetWindowAttribute][ms-dwm-set], [DWMWINDOWATTRIBUTE][ms-dwm-attr], [DWM_SYSTEMBACKDROP_TYPE][ms-dwm-backdrop], [apply-windows-themes][ms-dark-win32], [window.rs][g-win-window], [util.rs][g-win-util], [events.rs][g-win-events] and [styles.rs][g-macros].

## 2. Native title bar, Snap Layouts, and high-DPI layout

- **Split the title bar from the page header and preserve a continuous drag strip**:
  - Limit the custom title bar to window identity, an optional global search/command trigger, and native window controls; keep page tabs, view filters, and document toolbars in a separate page header below it.
  - Mark all remaining empty title-bar space—and a continuous strip along the bottom edge beneath interactive title-bar controls—with `WindowControlArea::Drag` so narrow windows never split the drag area into unreachable slivers (**source** for `WindowControlArea::Drag` -> `HTCAPTION`). A 16 px drag strip under the caption buttons answered double-click maximize/restore (**run** (stock gpui-pre 0.3.15)).
- **Never wrap the custom title bar in `.cached(...)`**: `Window::reuse_prepaint` and `Window::reuse_paint` do not re-push `window_control_hitboxes`, so a cached title bar stops answering `WM_NCHITTEST` with its caption codes (**source**, [implementation-gpui.md](implementation-gpui.md) section 7). An uncached title bar returned the expected code in 5/5 probes (`HTMINBUTTON` 8, `HTMAXBUTTON` 9, `HTCLOSE` 20, and `HTCAPTION` 2 on two drag points) (**run** (stock gpui-pre 0.3.15)).
- **Preserve Windows 11 Snap Layouts with native caption areas**:
  - Register custom minimize, maximize/restore, and close buttons with `WindowControlArea::Min`, `WindowControlArea::Max`, and `WindowControlArea::Close`. At `322cd509`, `gpui_windows/src/events.rs` maps these in `WM_NCHITTEST` to `HTMINBUTTON`, `HTMAXBUTTON`, and `HTCLOSE` (gated by `is_minimizable`, `is_resizable`, and `is_movable`) (**source**).
  - Returning `HTMAXBUTTON` from `WM_NCHITTEST` is what enables the Windows 11 Snap Layouts flyout on maximize-button hover (**source**: Microsoft Learn `apply-snap-layout-menu`). The flyout itself is 未验证: the host had it turned off, so only the hit-test code was measured.
  - Size custom caption buttons to standard Windows desktop geometry: the 32 px title-bar height is **source** (Microsoft Learn `titlebar-design`); `46×32` logical px caption buttons, flush top-right, were hit-tested above (**run** (stock gpui-pre 0.3.15)).
- **Suppress text-selection leakage during title-bar drags**:
  - Prevent left-button press and drag gestures on custom title-bar regions from initiating or extending text selection across adjacent labels or content (**未验证**; observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI).
- **Clamp `window_min_size` against the primary display work area**:
  - Compute `window_min_size` (and initial `window_bounds`) by clamping requested logical dimensions to `primary_display().visible_bounds().size`. At `322cd509`, `gpui_windows/src/display.rs` populates `visible_bounds` from `MONITORINFOEXW.monitorInfo.rcWork` (the monitor work area excluding the taskbar) scaled to logical pixels (**source**: `platform.rs`, `display.rs`).
  - Clamping against `visible_bounds` prevents oversized minimums from overflowing 1366×768 or 150%/175% high-DPI laptop screens (runtime clamping check **未验证**).
- **Degrade narrow toolbars by measured available width**:
  - Step toolbars down in progressive tiers (full label -> compact label -> icon + tooltip -> overflow menu) using the pane's measured available width rather than hardcoded whole-window pixel thresholds, because sidebars and fractional DPI scaling shift the real inner budget (**未验证**).

Last verified: 2026-12-06 against [apply-snap-layout-menu][ms-snap], [titlebar-design][ms-titlebar], [events.rs][g-win-events], [display.rs][g-win-display], [platform.rs][g-platform] and [window.rs][g-window].

## 3. Fonts, CJK fallback, icons, and documented Windows system queries

### CJK fallback, font verification, weight, and icons

- **Set explicit locale-grouped `FontFallbacks` and verify primary resolution**:
  - At `322cd509`, `gpui_windows/src/direct_write.rs` registers explicit `FontFallbacks` mappings first and then appends `IDWriteFactory::GetSystemFontFallback()` (**source**).
  - On English-locale Windows installations, relying solely on default system fallback can resolve Simplified Chinese glyphs to Japanese `Yu Gothic UI` rather than `Microsoft YaHei UI` (**未验证**; observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI).
  - Set a locale-grouped `FontFallbacks::from_fonts(...)` chain on the root style (primary Latin face -> preferred CJK UI face for the locale -> emoji/symbol face), attach it to custom families too, and verify each family with `TextSystem::resolve_font` plus `TextSystem::get_font_for_id`, checking that the resolved face carries the requested family name, because `resolve_font` silently resolves a missing family to another face (**source** in `font_fallbacks.rs` and `text_system.rs`; the silent fallback **run** (stock gpui-pre 0.3.15)).
  - A Windows desktop chain that ran: UI `Segoe UI Variable Text` -> `Segoe UI` -> `Microsoft YaHei UI`; display roles `Segoe UI Variable Display` first; code-like text `Cascadia Mono` -> `Cascadia Code` -> `Consolas`; fallbacks with `Microsoft YaHei UI` ahead of `Yu Gothic UI`, `Meiryo`, and `Segoe UI Symbol`; a 13 px rem, `line_height = 1.4`, and global `tnum` on the root (**run** (stock gpui-pre 0.3.15) in a Chinese locale, no clipping from 0.8× to 1.6× interface scale). The en-US fallback order is unit-tested only; en-US native screenshots are 未验证.
- **Use two weights on stock DirectWrite: `NORMAL` (400) and `SEMIBOLD` (600); never `FontWeight::MEDIUM` (500)**:
  - On stock DirectWrite, without a variable-`wght` patch, `FontWeight::MEDIUM` on `Microsoft YaHei UI` and on single-weight CJK faces collapses to 400 or jumps unpredictably. Two weights plus size steps and `ink` / `muted` keep mixed Latin/CJK hierarchy stable (**run** (stock gpui-pre 0.3.15)). Ban `FontWeight::MEDIUM` in the style guard ([implementation-gpui.md](implementation-gpui.md) section 9).
  - Patched-engine note: a third-party app on patched `gpui-pre` with its own DirectWrite weight handling reported that weight `600` on a CJK fallback chain jumped to `Microsoft YaHei UI` Bold (`700`) and preferred `500`. That stays **未验证** and applies only to such a patched engine; probe your resolved source before following it.
  - A single-weight custom family cannot render bold (GPUI's DirectWrite path does not synthesize it). Two adjacent levels in one container then differ by a size ratio `>= 1.25`, by `ink` versus `muted`, or by at least 2 px plus owning their own first line; weight only reinforces (**run** (stock gpui-pre 0.3.15), with a single-weight CJK custom face).
  - Pass the exact same `FontFallbacks` and tabular-figures (`tnum`) `FontFeatures` to both text measurement and rendering paths so table columns, truncation ellipses, and numeric readouts never drift (**未验证**).
- **Icon discipline**:
  - Use one icon set and one stroke width ([design-system-core.md](design-system-core.md), Icons).
  - Register every embedded SVG/asset path in an explicit manifest rather than relying on ad-hoc paths that fail silently at runtime.
  - Keep icon feedback transitions one-shot and returning cleanly to a resting state (no perpetual decorative motion, and honour `reduce_motion`) (**未验证**).

Last verified: 2026-12-06 against [direct_write.rs][g-dwrite], [font_fallbacks.rs][g-fontfallbacks] and [text_system.rs][g-text].

### Documented Win32/WinRT system queries

GPUI `322cd509` does not populate `App::reduce_motion()`, high contrast, or system transparency settings from Windows ([implementation-gpui.md](implementation-gpui.md) section 2 and section 8). Query these documented Win32/WinRT APIs at startup, on every window activation, and on `WM_SETTINGCHANGE` / `UISettings::ColorValuesChanged`:

| Setting | Documented Windows API | How to interpret and wire | Status |
| --- | --- | --- | --- |
| Reduced motion | `SystemParametersInfoW(SPI_GETCLIENTAREAANIMATION, 0, &mut enabled, 0)` | When `enabled == FALSE`, call `cx.set_reduce_motion(true)` so `with_animation` skips frames and renders end/start states immediately. Re-query on window activation so a change applies without a restart. | **source** (Last verified: 2026-12-01 against [SystemParametersInfoW][ms-spi]); animations-off wiring **run** (stock gpui-pre 0.3.15), transitions jumped to their end state; animations-on smooth transitions **未验证** |
| Dark / Light theme | `UISettings::GetColorValue(UIColorType::Foreground)` luminance check | Per Microsoft Learn (*Support Dark and Light themes in Win32 apps*), a light foreground (`(5 * G + 2 * R + B) > 8 * 128`) indicates Dark mode; matches `gpui_windows/src/util.rs` `system_appearance()`. | **source** (Last verified: 2026-12-01 against [apply-windows-themes][ms-dark-win32], [UISettings::GetColorValue][ms-uisettings-color], [UIColorType][ms-uicolortype] and [util.rs][g-win-util]) |
| System accent colour | `UISettings::GetColorValue(UIColorType::Accent)` (`AccentLight2` for dark surfaces, `AccentDark1` for light surfaces) | Use only when the active `DESIGN.md` allows OS-accent following. Run a full-surface guard first: the candidate must give `>= 4.5:1` for its foreground on the accent fill and as accent text on every surface it can sit on (window ground, cards, wells, controls, flyouts, tinted tiles), and its matching `input-wash` is derived from it. Any failure keeps the default accent. | **source** for the API (Last verified: 2026-12-01 against [UISettings::GetColorValue][ms-uisettings-color] and [UIColorType][ms-uicolortype]); the guard **run** (stock gpui-pre 0.3.15): it rejected `#f38064` and `#0078d4`, each of which passed on one surface and fell below `4.5:1` on another |
| High contrast | `SystemParametersInfoW(SPI_GETHIGHCONTRAST, size_of::<HIGHCONTRASTW>(), &mut hc, 0)` | Check `(hc.dwFlags & HCF_HIGHCONTRASTON) != 0`; when set, force `WindowBackgroundAppearance::Opaque` and high-contrast opaque tokens (R1 row 2). | **source** (Last verified: 2026-12-01 against [SystemParametersInfoW][ms-spi] and [HIGHCONTRASTW][ms-highcontrast]); GPUI wiring with high contrast on **未验证** |
| System transparency | `UISettings.AdvancedEffectsEnabled` (Windows 10 build 15063+) | When `false` and the app follows the system, disable Mica/blur backdrops, switch to `WindowBackgroundAppearance::Opaque`, and paint solid surfaces (`sheet-solid` or the `opaque()` token set) (R1 row 5). | **source** (Last verified: 2026-12-01 against [UISettings.AdvancedEffectsEnabled][ms-advanced-effects]); GPUI wiring with the switch off **未验证** |

Undocumented registry fallback caveat: do not rely on registry keys such as `AppsUseLightTheme`, `EnableTransparency`, or `AccentPalette` as primary API contracts. If a legacy host environment forces falling back to `AppsUseLightTheme`, `EnableTransparency`, or `AccentPalette`, treat them strictly as undocumented fallbacks (**未验证**) and never claim Microsoft Learn verification for them.

## 4. Non-intrusive native window verification protocol

Use this dual-track protocol on Windows alongside [implementation-gpui.md](implementation-gpui.md) section 9 and the Native window variant in [review-prompt.md](review-prompt.md). Track A never steals focus and covers most checks; track B is the only valid source for Mica visuals and frame counts. Name the track next to every capture in the report.

Track A — non-activating capture for opaque colours, layout, and accessibility:

1. **Isolate test identity and app data**: launch verification builds with a dedicated test app ID and redirected `%APPDATA%` / `%LOCALAPPDATA%` directories so test runs never overwrite or screenshot real user settings (**未验证** as a general harness; the stock project ran its own isolated launcher).
2. **Use deterministic local fixtures**: seed fixed local data with stable strings, counts, and timestamps so screenshots and layout checks are reproducible (**未验证** as a general harness).
3. **Create hidden, then show non-activating at the bottom of the Z-order**: create the window hidden and reveal it without stealing foreground focus via `SetWindowPos(hwnd, HWND_BOTTOM, 0, 0, 0, 0, SWP_SHOWWINDOW | SWP_NOACTIVATE | SWP_NOMOVE | SWP_NOSIZE)` (**source** for Win32 `SetWindowPos` flags; GPUI end-to-end launch flow **未验证**).
4. **Capture the target `HWND` directly (WGC primary, `PrintWindow` fallback)**:
   - Prefer `Windows.Graphics.Capture` via `IGraphicsCaptureItemInterop::CreateForWindow` to capture the target `HWND` cleanly without grabbing unrelated desktop windows (**source** for WGC API; GPUI harness execution **未验证**).
   - On hosted CI environments without WGC support, fall back to `PrintWindow` (**source** for `PrintWindow` and `PW_CLIENTONLY`). Note that `PW_RENDERFULLCONTENT` (`0x00000002`, declared in Windows SDK `WinUser.h` for hardware-accelerated surfaces) is not documented on the Microsoft Learn `PrintWindow` page and its DirectX capture reliability is **未验证**.
5. **Audit the AccessKit tree with `UIAutomationClient`**: inspect the running `HWND` via Windows `UIAutomationClient` (`IUIAutomation`, **source**) to verify that interactive controls expose expected roles, accessible names, and focusability through GPUI's `accesskit_windows::Adapter` (**source** for adapter wiring at `322cd509`). Save a per-page snapshot and compare it with the baseline; a nine-page compare reported `unexpected = 0` (**run** (stock gpui-pre 0.3.15)).
6. **Know what track A cannot show**: an inactive Mica window renders the flat inactive colour (`#F3F3F3` light, `#202020` dark), and DWM marks presents of an occluded window as dropped. Never use a track A capture as Mica evidence or a frame count (**run** (stock gpui-pre 0.3.15)).

Track B — foreground, unobstructed capture for Mica visuals and frame budgets:

1. **Make the capture host DPI-aware, not the app**: the capture or window-rect script calls `SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2)` before it reads rectangles or captures. Without it, DPI virtualization rescales the client capture (a `1401×1051` client area came back as `1754×1315` at 125%) (**run** (stock gpui-pre 0.3.15)). Record `GetDpiForWindow(hwnd) / 96` and the client size with every capture.
2. **Activate and confirm**: bring the window to the foreground, confirm `GetForegroundWindow() == hwnd` (`FG=True`), and confirm no other window overlaps the client area.
3. **Read back DWM state**: `DwmGetWindowAttribute` must report `DWMWA_SYSTEMBACKDROP_TYPE == 2` (`DWMSBT_MAINWINDOW`) and `DWMWA_USE_IMMERSIVE_DARK_MODE` equal to the app mode (`0` light, `1` dark) (**run** (stock gpui-pre 0.3.15)). After a runtime `Mica -> Opaque` switch the backdrop attribute stays `2` (section 1), so judge that switch by pixels, not by read-back.
4. **Check the tint in pixels**: sample one horizontal line across the transparent title-bar strip. Mica shows several distinct wallpaper-tinted colours (17 in the stock captures); an inactive, opaque, or fallback window shows one flat colour (**run** (stock gpui-pre 0.3.15)). Mica samples the wallpaper, so compare against the same wallpaper before and after.
5. **Count frames with PresentMon, using an upper bound**: `gpui_windows` presents through `CreateSwapChainForComposition` (**source**). PresentMon 2.x `--v1_metrics` marks some or all of those DXGI rows `Dropped = 1` even for a foreground, unobstructed window, so report `displayed_frames = max(displayed_frames_v1, dxgi_present_frames)` as the stricter upper bound. When no row has `Dropped = 0`, report `cold_start_ms = null` and a separate `first_dxgi_present_ms`. Budget: after 5 s of warm-up, `<= 1` frame in 60 s idle; the stock project measured 0 idle and 117 under load against its own 600 budget (**run** (stock gpui-pre 0.3.15)).

Both tracks:

- **Account for pixel-diff noise**: driver dithering, linear-gradient ±2/255 variance, ClearType/DirectWrite subpixel phase, and Mica wallpaper sampling produce small pixel differences across machines. Pair perceptual or tolerance-aware comparison with structural visual inspection rather than brittle exact-byte screenshot equality (**未验证**).
- **Verify fractional DPI scales (125% and 150%)**: capture and inspect at both **125%** and **150%** Windows scaling (in addition to 100% if targeted) to catch hairline border rounding, CJK hinting shifts, icon blur, and `window_min_size` overflow. 125% ran (**run** (stock gpui-pre 0.3.15)); 150% display scaling is **未验证**.

Last verified: 2026-12-06 against [SetWindowPos][ms-setwindowpos], [Windows.Graphics.Capture][ms-wgc-overview], [IGraphicsCaptureItemInterop][ms-wgc-interop], [PrintWindow][ms-printwindow], [IUIAutomation][ms-uia], [SetProcessDpiAwarenessContext][ms-dpi-ctx], [DPI_AWARENESS_CONTEXT][ms-dpi-awareness], [GetDpiForWindow][ms-getdpi], [GetForegroundWindow][ms-foreground], [DwmGetWindowAttribute][ms-dwm-get], [window.rs][g-win-window], [directx_renderer.rs][g-win-dx] and [a11y.rs][g-a11y].

## 5. Upstream Windows GPUI limitations and patch boundary

Before debugging a Windows visual or performance defect—or changing layout/style code repeatedly—probe your project's resolved `gpui*` source (`cargo metadata`, [implementation-gpui.md](implementation-gpui.md) section 2) to check whether your GPUI version already addresses the item below. **Never vendor or patch `gpui` or `gpui_windows` merely to tweak visual polish**, and never invent undocumented private engine hooks.

| Limitation | Verified `322cd509` mechanism & runtime provenance | Boundary & mitigation |
| --- | --- | --- |
| Full-VSync idle invalidation overhead | **source**: `gpui_windows/src/platform.rs` `begin_vsync_thread` calls `RedrawWindow(..., RDW_INVALIDATE)` on every tracked window each VSync tick. Idle presented frames stayed at 0 in 60 s (**run** (stock gpui-pre 0.3.15)); idle CPU and power are **未验证** (power impact observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **Upstream engine limitation — probe first**. At the app layer, avoid idle `cx.notify()` timers and repeating animations, update only when measured bounds change, honour `reduce_motion`, and record remaining idle VSync wakeups in `Known Gaps`. |
| `WM_SIZE` trailing DWM composition (resize background flash) | **source**: `gpui_windows/src/events.rs` `handle_size_msg` resizes the renderer when `WM_SIZE` arrives. Exposed-edge flash during interactive drag is **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **Upstream engine limitation — probe first**. Match the root/clear background to the active theme canvas (`Opaque` ground) so exposed resize strips blend instead of flashing high-contrast black/white; do not loop on layout tweaks. |
| Variable font weight snapping, `FontWeight::MEDIUM`, and Microsoft YaHei `gasp` hinting | **source**: `gpui_windows/src/direct_write.rs` delegates `rendering_mode` and `grid_fit_mode` to `GetRecommendedRenderingMode` (named-instance snapping for Figtree is noted in [implementation-gpui.md](implementation-gpui.md) section 6). `FontWeight::MEDIUM` collapsing or jumping on stock DirectWrite: **run** (stock gpui-pre 0.3.15). YaHei `gasp` grid-fit blur and the weight-600 Bold jump are **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **App-layer styling + upstream limitation**. On stock DirectWrite use `NORMAL` and `SEMIBOLD` only and never `FontWeight::MEDIUM` (section 3), set explicit `FontFallbacks`, test at 125%/150% DPI, and do not fork DirectWrite rasterization for aesthetics. |
| Chinese IME cancellation residue (`WM_IME_ENDCOMPOSITION`) | **source**: `gpui_windows/src/events.rs` handles `WM_IME_STARTCOMPOSITION` and `WM_IME_COMPOSITION` but does not handle `WM_IME_ENDCOMPOSITION` at `322cd509`. Stale composing text after cancel is **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **Upstream engine limitation — probe first**. Check whether your resolved `gpui_windows` handles `WM_IME_ENDCOMPOSITION`; if absent, log it in `Known Gaps` rather than synthesizing fake key events. |
| AccessKit omitting un-ID'd text and dropping nodes on reused (cached) frames | **source**: `gpui` builds AccessKit trees in `window/a11y.rs` via `accesskit_windows::Adapter` (`gpui_windows/src/window.rs`) and filters `GenericContainer` (`div.rs`); `Window::reuse_prepaint` has no accessibility step, and `gpui-component` `Label::new` defaults its id to `Location::caller()`. Both losses and their fixes: **run** (stock gpui-pre 0.3.15), nine-page UI Automation compare `unexpected = 0`. | **App-layer public APIs + upstream limitation**. Assign explicit `.id(...)`, roles, and accessible names on interactive controls, semantic containers, and labels built in shared helpers; `cx.notify()` a cached host whose size did not change when the shell around it did; verify with `UIAutomationClient` (section 4). |
| Hidden-window `WM_PAINT` / `ValidateRect` spin | **source**: `gpui_windows/src/platform.rs` still calls `RedrawWindow(..., RDW_INVALIDATE)` on non-visible windows, while `events.rs` calls `ValidateRect` inside `draw_window`. Hidden-window busy-loop spin when `WM_PAINT` returns early without `ValidateRect` is **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **Upstream engine limitation — probe first**. Close unused hidden windows instead of parking them indefinitely, stop background timers while hidden, and probe your resolved `gpui_windows` `WM_PAINT` path. |
| Mica dialog scrim / single-surface fade-out white flash | Library-default menu and tooltip shadows drew bright halos over dark Mica (**run** (stock gpui-pre 0.3.15)); the whole-surface fade-out white flash is **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **App-layer workaround**. On Mica or translucent windows, use opaque or pre-blended scrim/dialog surfaces with 1 px borders, clear outer shadows via `.shadow_none()` and self-drawn menus and tooltips, and use clip/height transitions instead of whole-surface opacity fades (section 1). |

Last verified: 2026-12-06 against [platform.rs][g-win-platform], [events.rs][g-win-events], [direct_write.rs][g-dwrite], [window.rs][g-win-window], [a11y.rs][g-a11y], [window.rs][g-window] and [div.rs][g-div].

[ms-rtlgetversion]: https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/nf-wdm-rtlgetversion
[ms-rtl-osver]: https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/ns-wdm-_osversioninfow
[ms-dwm-set]: https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/nf-dwmapi-dwmsetwindowattribute
[ms-dwm-get]: https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/nf-dwmapi-dwmgetwindowattribute
[ms-dwm-attr]: https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/ne-dwmapi-dwmwindowattribute
[ms-dwm-backdrop]: https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/ne-dwmapi-dwm_systembackdrop_type
[ms-dark-win32]: https://learn.microsoft.com/en-us/windows/apps/desktop/modernize/ui/apply-windows-themes
[ms-snap]: https://learn.microsoft.com/en-us/windows/apps/desktop/modernize/ui/apply-snap-layout-menu
[ms-titlebar]: https://learn.microsoft.com/en-us/windows/apps/design/basics/titlebar-design
[ms-spi]: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-systemparametersinfow
[ms-highcontrast]: https://learn.microsoft.com/en-us/windows/win32/api/winuser/ns-winuser-highcontrastw
[ms-uisettings-color]: https://learn.microsoft.com/en-us/uwp/api/windows.ui.viewmanagement.uisettings.getcolorvalue
[ms-uicolortype]: https://learn.microsoft.com/en-us/uwp/api/windows.ui.viewmanagement.uicolortype
[ms-advanced-effects]: https://learn.microsoft.com/en-us/uwp/api/windows.ui.viewmanagement.uisettings.advancedeffectsenabled
[ms-setwindowpos]: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setwindowpos
[ms-dpi-ctx]: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-setprocessdpiawarenesscontext
[ms-dpi-awareness]: https://learn.microsoft.com/en-us/windows/win32/hidpi/dpi-awareness-context
[ms-getdpi]: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getdpiforwindow
[ms-foreground]: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getforegroundwindow
[ms-wgc-overview]: https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture
[ms-wgc-interop]: https://learn.microsoft.com/en-us/windows/win32/api/windows.graphics.capture.interop/nn-windows-graphics-capture-interop-igraphicscaptureiteminterop
[ms-printwindow]: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-printwindow
[ms-uia]: https://learn.microsoft.com/en-us/windows/win32/api/uiautomationclient/nn-uiautomationclient-iuiautomation
[g-platform]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui/src/platform.rs
[g-window]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui/src/window.rs
[g-text]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui/src/text_system.rs
[g-fontfallbacks]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui/src/text_system/font_fallbacks.rs
[g-div]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui/src/elements/div.rs
[g-a11y]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui/src/window/a11y.rs
[g-macros]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui_macros/src/styles.rs
[g-win-window]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui_windows/src/window.rs
[g-win-util]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui_windows/src/util.rs
[g-win-events]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui_windows/src/events.rs
[g-win-display]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui_windows/src/display.rs
[g-win-platform]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui_windows/src/platform.rs
[g-win-dx]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui_windows/src/directx_renderer.rs
[g-dwrite]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui_windows/src/direct_write.rs
