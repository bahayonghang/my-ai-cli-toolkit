# Windows GPUI engineering reference

Read this file on demand only when targeting Windows in a GPUI project (`signals` reports `gpui` in `frameworks`), alongside [implementation-gpui.md](implementation-gpui.md). Non-Windows GPUI targets and Web/Tauri stacks skip this file.

This file follows the evidence policy in [implementation-gpui.md](implementation-gpui.md):

- **source**: API contracts, system constants, and pinned upstream GPUI mechanics verified first-hand against Microsoft Learn official documentation or pinned `zed-industries/zed` `322cd509` source. Nothing here was executed locally.
- **未验证**: visual recipes and runtime behaviours not proven on upstream GPUI. Every runtime observation noted below is marked **未验证** with explicit provenance (`observed in a third-party app using patched gpui-pre; not reproduced on upstream GPUI`).
- This file makes no standalone run claims; for measured Windows material spike results (rows A–F), cross-reference [implementation-gpui.md](implementation-gpui.md) sections 4 and 8.

`Last verified: <date> against <link>` marks when an API or source statement was checked. Probe your project's resolved `gpui*` crates first (`cargo metadata`, [implementation-gpui.md](implementation-gpui.md) section 2) before assuming any behaviour matches `322cd509`.

Clean-room notice: no text, code, shaders, or configuration in this file comes from AGPL-3.0 third-party repositories or from the `longbridge/gpui-kit` skills (`NOASSERTION`).

## 1. Window material and rendering pitfalls

- **Gate Mica / MicaAlt on OS build >= 22621 with explicit `Opaque` fallback**:
  - `DWMWA_SYSTEMBACKDROP_TYPE` (`DWMSBT_MAINWINDOW` for Mica, `DWMSBT_TABBEDWINDOW` for MicaAlt, `DWMSBT_NONE` for none) is supported starting with Windows 11 22H2 (`dwBuildNumber >= 22621`) (**source**: `DwmSetWindowAttribute`, `DWMWINDOWATTRIBUTE`, `DWM_SYSTEMBACKDROP_TYPE`, `RtlGetVersion`, `RTL_OSVERSIONINFOW`).
  - At `322cd509`, `gpui_windows` checks `RtlGetVersion` inside `dwm_set_window_composition_attribute` and returns early without error when `!status.is_ok() || version.dwBuildNumber < 22621`, while `Window::set_background_appearance` returns `()` (**source**: `gpui_windows/src/window.rs`).
  - Check `RtlGetVersion` (`dwBuildNumber >= 22621`) in application code before selecting `MicaBackdrop` or `MicaAltBackdrop`. Whenever the OS is older than build 22621, the version query fails, system transparency is disabled, or high contrast is active (section 3), explicitly set `WindowBackgroundAppearance::Opaque` and paint the opaque `DESIGN.md` canvas fill. (**source** for API contract; older-build fallback rendering **未验证**.)
- **Synchronize `DWMWA_USE_IMMERSIVE_DARK_MODE` on theme switches**:
  - `DWMWA_USE_IMMERSIVE_DARK_MODE` controls the dark non-client window frame and Mica polarity (**source**: Microsoft Learn `DWMWINDOWATTRIBUTE` and `apply-windows-themes`).
  - At `322cd509`, `gpui_windows` calls `configure_dwm_dark_mode` at window creation and on OS `WM_SETTINGCHANGE` appearance updates, not when an application toggles an in-app manual theme override (**source**: `gpui_windows/src/util.rs`, `window.rs`, `events.rs`).
  - Whenever an application allows manual light/dark switching, update `DWMWA_USE_IMMERSIVE_DARK_MODE` on the window `HWND` alongside the token swap so the native border and Mica tint match the UI mode. (**source** for DWM call; runtime manual-toggle parity on upstream GPUI **未验证**.)
- **Keep menus, dropdowns, tooltips, and toasts opaque with 1 px borders and no outer shadow**:
  - On translucent or Mica windows, paint menus, dropdowns, tooltips, and notifications with an opaque surface fill (`alpha = 1.0`), a 1 px border (`border_1().border_color(...)`), and `.shadow_none()` (**source** for `shadow_none` in `gpui_macros/src/styles.rs`; visual composition **未验证**).
  - Animate dropdown open/close with clip or height transitions rather than whole-surface opacity fade-outs (**未验证**).
  - Bright outer-shadow edge halos and white flashes during whole-surface opacity fade-outs over Mica/translucent windows on some NVIDIA environments are **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI).
- **Avoid double-darkening on popups and nested tinted controls**:
  - Keep popup and popover backgrounds solid (`alpha = 1.0`). When placing tinted controls or badges on top of translucent cards or panels, pre-blend their colour against the host surface instead of stacking translucent fills over an outer box shadow or transparent window backing.
  - GPUI paints outer `BoxShadow` across the full element box rather than strictly outside it (see [implementation-gpui.md](implementation-gpui.md) section 4); double-darkening on translucent Windows popup surfaces is **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI).

Last verified: 2026-12-01 against [RtlGetVersion][ms-rtlgetversion], [RTL_OSVERSIONINFOW][ms-rtl-osver], [DwmSetWindowAttribute][ms-dwm-set], [DWMWINDOWATTRIBUTE][ms-dwm-attr], [DWM_SYSTEMBACKDROP_TYPE][ms-dwm-backdrop], [apply-windows-themes][ms-dark-win32], [window.rs][g-win-window], [util.rs][g-win-util], [events.rs][g-win-events] and [styles.rs][g-macros].

## 2. Native title bar, Snap Layouts, and high-DPI layout

- **Split the title bar from the page header and preserve a continuous drag strip**:
  - Limit the custom title bar to window identity, an optional global search/command trigger, and native window controls; keep page tabs, view filters, and document toolbars in a separate page header below it.
  - Mark all remaining empty title-bar space—and a continuous strip along the bottom edge beneath interactive title-bar controls—with `WindowControlArea::Drag` so narrow windows never split the drag area into unreachable slivers (**source** for `WindowControlArea::Drag` -> `HTCAPTION`; ergonomic layout **未验证**).
- **Preserve Windows 11 Snap Layouts with native caption areas**:
  - Register custom minimize, maximize/restore, and close buttons with `WindowControlArea::Min`, `WindowControlArea::Max`, and `WindowControlArea::Close`. At `322cd509`, `gpui_windows/src/events.rs` maps these in `WM_NCHITTEST` to `HTMINBUTTON`, `HTMAXBUTTON`, and `HTCLOSE` (gated by `is_minimizable`, `is_resizable`, and `is_movable`) (**source**).
  - Returning `HTMAXBUTTON` from `WM_NCHITTEST` is what enables the Windows 11 Snap Layouts flyout on maximize-button hover (**source**: Microsoft Learn `apply-snap-layout-menu`).
  - Size custom caption buttons to standard Windows desktop geometry (`46×32` logical px per button; the 32 px standard title-bar height is **source** in Microsoft Learn `titlebar-design`, while the 46 px caption width and GPUI Snap Layouts flyout behaviour are **未验证** — observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI).
- **Suppress text-selection leakage during title-bar drags**:
  - Prevent left-button press and drag gestures on custom title-bar regions from initiating or extending text selection across adjacent labels or content (**未验证**; observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI).
- **Clamp `window_min_size` against the primary display work area**:
  - Compute `window_min_size` (and initial `window_bounds`) by clamping requested logical dimensions to `primary_display().visible_bounds().size`. At `322cd509`, `gpui_windows/src/display.rs` populates `visible_bounds` from `MONITORINFOEXW.monitorInfo.rcWork` (the monitor work area excluding the taskbar) scaled to logical pixels (**source**: `platform.rs`, `display.rs`).
  - Clamping against `visible_bounds` prevents oversized minimums from overflowing 1366×768 or 150%/175% high-DPI laptop screens (runtime clamping check **未验证**).
- **Degrade narrow toolbars by measured available width**:
  - Step toolbars down in progressive tiers (full label -> compact label -> icon + tooltip -> overflow menu) using the pane's measured available width rather than hardcoded whole-window pixel thresholds, because sidebars and fractional DPI scaling shift the real inner budget (**未验证**).

Last verified: 2026-12-01 against [apply-snap-layout-menu][ms-snap], [titlebar-design][ms-titlebar], [events.rs][g-win-events], [display.rs][g-win-display] and [platform.rs][g-platform].

## 3. Fonts, CJK fallback, icons, and documented Windows system queries

### CJK fallback, font verification, weight, and icons

- **Set explicit locale-grouped `FontFallbacks` and verify primary resolution**:
  - At `322cd509`, `gpui_windows/src/direct_write.rs` registers explicit `FontFallbacks` mappings first and then appends `IDWriteFactory::GetSystemFontFallback()` (**source**).
  - On English-locale Windows installations, relying solely on default system fallback can resolve Simplified Chinese glyphs to Japanese `Yu Gothic UI` rather than `Microsoft YaHei UI` (**未验证**; observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI).
  - Set a locale-grouped `FontFallbacks::from_fonts(...)` chain on the root style (primary Latin face -> preferred CJK UI face for the locale -> emoji/symbol face) and verify primary family resolution at startup with `TextSystem::resolve_font` and `TextSystem::get_font_for_id` (**source** in `font_fallbacks.rs` and `text_system.rs`; runtime CJK fallback result **未验证**).
- **Avoid weight-600 CJK jumps and share measurement/render text settings**:
  - Variable Latin weights snap to named instances (see [implementation-gpui.md](implementation-gpui.md) section 6). On Windows, requesting weight `600` (Semibold) on a CJK fallback chain can jump directly to `Microsoft YaHei UI` Bold (`700`), making Chinese labels disproportionately heavy next to Latin optical sizes (**未验证**; observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). Prefer weight `500` for medium emphasis in mixed Latin/CJK interfaces where the primary Latin face provides it, and inspect at 100%, 125%, and 150% DPI.
  - Pass the exact same `FontFallbacks` and tabular-figures (`tnum`) `FontFeatures` to both text measurement and rendering paths so table columns, truncation ellipses, and numeric readouts never drift (**未验证**).
- **Icon discipline**:
  - Use one icon set and one stroke width ([design-system-core.md](design-system-core.md), Icons).
  - Register every embedded SVG/asset path in an explicit manifest rather than relying on ad-hoc paths that fail silently at runtime.
  - Keep icon feedback transitions one-shot and returning cleanly to a resting state (no perpetual decorative motion, and honour `reduce_motion`) (**未验证**).

Last verified: 2026-12-01 against [direct_write.rs][g-dwrite], [font_fallbacks.rs][g-fontfallbacks] and [text_system.rs][g-text].

### Documented Win32/WinRT system queries

GPUI `322cd509` does not populate `App::reduce_motion()`, high contrast, or system transparency settings from Windows ([implementation-gpui.md](implementation-gpui.md) section 2 and section 8). Query these documented Win32/WinRT APIs at startup and re-query on `WM_SETTINGCHANGE` / `UISettings::ColorValuesChanged`:

| Setting | Documented Windows API | How to interpret and wire | Status |
| --- | --- | --- | --- |
| Reduced motion | `SystemParametersInfoW(SPI_GETCLIENTAREAANIMATION, 0, &mut enabled, 0)` | When `enabled == FALSE`, call `cx.set_reduce_motion(true)` so `with_animation` skips frames and renders end/start states immediately. | **source** (Last verified: 2026-12-01 against [SystemParametersInfoW][ms-spi]); GPUI runtime wiring **未验证** |
| Dark / Light theme | `UISettings::GetColorValue(UIColorType::Foreground)` luminance check | Per Microsoft Learn (*Support Dark and Light themes in Win32 apps*), a light foreground (`(5 * G + 2 * R + B) > 8 * 128`) indicates Dark mode; matches `gpui_windows/src/util.rs` `system_appearance()`. | **source** (Last verified: 2026-12-01 against [apply-windows-themes][ms-dark-win32], [UISettings::GetColorValue][ms-uisettings-color], [UIColorType][ms-uicolortype] and [util.rs][g-win-util]) |
| System accent colour | `UISettings::GetColorValue(UIColorType::Accent)` (`AccentLight2` for dark surfaces, `AccentDark1` for light surfaces) | Use only when the active `DESIGN.md` allows OS-accent following; verify contrast before replacing gated palette roles. | **source** (Last verified: 2026-12-01 against [UISettings::GetColorValue][ms-uisettings-color] and [UIColorType][ms-uicolortype]); GPUI wiring **未验证** |
| High contrast | `SystemParametersInfoW(SPI_GETHIGHCONTRAST, size_of::<HIGHCONTRASTW>(), &mut hc, 0)` | Check `(hc.dwFlags & HCF_HIGHCONTRASTON) != 0`; when set, force `WindowBackgroundAppearance::Opaque` and high-contrast opaque tokens. | **source** (Last verified: 2026-12-01 against [SystemParametersInfoW][ms-spi] and [HIGHCONTRASTW][ms-highcontrast]); GPUI wiring **未验证** |
| System transparency | `UISettings.AdvancedEffectsEnabled` (Windows 10 build 15063+) | When `false`, disable Mica/blur backdrops, switch to `WindowBackgroundAppearance::Opaque`, and paint solid surfaces (`sheet-solid` or opaque canvas). | **source** (Last verified: 2026-12-01 against [UISettings.AdvancedEffectsEnabled][ms-advanced-effects]); GPUI wiring **未验证** |

Undocumented registry fallback caveat: do not rely on registry keys such as `AppsUseLightTheme` or `EnableTransparency` as primary API contracts. If a legacy host environment forces falling back to `AppsUseLightTheme` or `EnableTransparency`, treat them strictly as undocumented fallbacks (**未验证**) and never claim Microsoft Learn verification for them.

## 4. Non-intrusive native window verification protocol

Use this protocol on Windows alongside [implementation-gpui.md](implementation-gpui.md) section 9 and the Native window variant in [review-prompt.md](review-prompt.md) so automated or shared-desktop verification never steals user focus or touches live user data:

1. **Isolate test identity and app data**: launch verification builds with a dedicated test app ID and redirected `%APPDATA%` / `%LOCALAPPDATA%` directories so test runs never overwrite or screenshot real user settings (**未验证**).
2. **Use deterministic local fixtures**: seed fixed local data with stable strings, counts, and timestamps so screenshots and layout checks are reproducible (**未验证**).
3. **Create hidden, then show non-activating at the bottom of the Z-order**: create the window hidden and reveal it without stealing foreground focus via `SetWindowPos(hwnd, HWND_BOTTOM, 0, 0, 0, 0, SWP_SHOWWINDOW | SWP_NOACTIVATE | SWP_NOMOVE | SWP_NOSIZE)` (**source** for Win32 `SetWindowPos` flags; GPUI end-to-end launch flow **未验证**).
4. **Capture the target `HWND` directly (WGC primary, `PrintWindow` fallback)**:
   - Prefer `Windows.Graphics.Capture` via `IGraphicsCaptureItemInterop::CreateForWindow` to capture the target `HWND` cleanly without grabbing unrelated desktop windows (**source** for WGC API; GPUI harness execution **未验证**).
   - On hosted CI environments without WGC support, fall back to `PrintWindow` (**source** for `PrintWindow` and `PW_CLIENTONLY`). Note that `PW_RENDERFULLCONTENT` (`0x00000002`, declared in Windows SDK `WinUser.h` for hardware-accelerated surfaces) is not documented on the Microsoft Learn `PrintWindow` page and its DirectX capture reliability is **未验证**.
5. **Account for pixel-diff noise**: driver dithering, linear-gradient ±2/255 variance, ClearType/DirectWrite subpixel phase, and Mica wallpaper sampling produce small pixel differences across machines. Pair perceptual or tolerance-aware comparison with structural visual inspection rather than brittle exact-byte screenshot equality (**未验证**).
6. **Verify fractional DPI scales (125% and 150%)**: capture and inspect at both **125%** and **150%** Windows scaling (in addition to 100% if targeted) to catch hairline border rounding, CJK hinting shifts, icon blur, and `window_min_size` overflow (**未验证**).
7. **Audit the AccessKit tree with `UIAutomationClient`**: inspect the running `HWND` via Windows `UIAutomationClient` (`IUIAutomation`, **source**) to verify that interactive controls expose expected roles, accessible names, and focusability through GPUI's `accesskit_windows::Adapter` (**source** for adapter wiring at `322cd509`; UIA verification harness **未验证**).

Last verified: 2026-12-01 against [SetWindowPos][ms-setwindowpos], [Windows.Graphics.Capture][ms-wgc-overview], [IGraphicsCaptureItemInterop][ms-wgc-interop], [PrintWindow][ms-printwindow], [IUIAutomation][ms-uia], [window.rs][g-win-window] and [a11y.rs][g-a11y].

## 5. Upstream Windows GPUI limitations and patch boundary

Before debugging a Windows visual or performance defect—or changing layout/style code repeatedly—probe your project's resolved `gpui*` source (`cargo metadata`, [implementation-gpui.md](implementation-gpui.md) section 2) to check whether your GPUI version already addresses the item below. **Never vendor or patch `gpui` or `gpui_windows` merely to tweak visual polish**, and never invent undocumented private engine hooks.

| Limitation | Verified `322cd509` mechanism & runtime provenance | Boundary & mitigation |
| --- | --- | --- |
| Full-VSync idle invalidation overhead | **source**: `gpui_windows/src/platform.rs` `begin_vsync_thread` calls `RedrawWindow(..., RDW_INVALIDATE)` on every tracked window each VSync tick. Idle power/CPU impact is **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **Upstream engine limitation — probe first**. At the app layer, avoid idle `cx.notify()` timers and repeating animations, honour `reduce_motion`, and record remaining idle VSync wakeups in `Known Gaps`. |
| `WM_SIZE` trailing DWM composition (resize background flash) | **source**: `gpui_windows/src/events.rs` `handle_size_msg` resizes the renderer when `WM_SIZE` arrives. Exposed-edge flash during interactive drag is **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **Upstream engine limitation — probe first**. Match the root/clear background to the active theme canvas (`Opaque` ground) so exposed resize strips blend instead of flashing high-contrast black/white; do not loop on layout tweaks. |
| Variable font weight snapping & Microsoft YaHei `gasp` hinting | **source**: `gpui_windows/src/direct_write.rs` delegates `rendering_mode` and `grid_fit_mode` to `GetRecommendedRenderingMode` (named-instance snapping for Figtree is noted in [implementation-gpui.md](implementation-gpui.md) section 6). YaHei `gasp` grid-fit blur and weight-600 Bold jumps are **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **App-layer styling + upstream limitation**. Prefer weight `500` over `600` for medium CJK emphasis, set explicit `FontFallbacks`, test at 125%/150% DPI, and do not fork DirectWrite rasterization for aesthetics. |
| Chinese IME cancellation residue (`WM_IME_ENDCOMPOSITION`) | **source**: `gpui_windows/src/events.rs` handles `WM_IME_STARTCOMPOSITION` and `WM_IME_COMPOSITION` but does not handle `WM_IME_ENDCOMPOSITION` at `322cd509`. Stale composing text after cancel is **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **Upstream engine limitation — probe first**. Check whether your resolved `gpui_windows` handles `WM_IME_ENDCOMPOSITION`; if absent, log it in `Known Gaps` rather than synthesizing fake key events. |
| AccessKit omitting un-ID'd text and dropping nodes on replayed/cached frames | **source**: `gpui` builds AccessKit trees in `window/a11y.rs` via `accesskit_windows::Adapter` (`gpui_windows/src/window.rs`) and filters `GenericContainer` (`div.rs`). Missing un-ID'd static text and cached-frame node drops are **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **App-layer public APIs + upstream limitation**. Assign explicit `.id(...)`, roles, and accessible names on interactive controls and semantic containers via public GPUI APIs, and verify with `UIAutomationClient` (section 4). |
| Hidden-window `WM_PAINT` / `ValidateRect` spin | **source**: `gpui_windows/src/platform.rs` still calls `RedrawWindow(..., RDW_INVALIDATE)` on non-visible windows, while `events.rs` calls `ValidateRect` inside `draw_window`. Hidden-window busy-loop spin when `WM_PAINT` returns early without `ValidateRect` is **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **Upstream engine limitation — probe first**. Close unused hidden windows instead of parking them indefinitely, stop background timers while hidden, and probe your resolved `gpui_windows` `WM_PAINT` path. |
| Mica dialog scrim / single-surface fade-out white flash | **未验证** (observed in a third-party app using patched `gpui-pre`; not reproduced on upstream GPUI). | **App-layer workaround**. On Mica or translucent windows, use opaque or pre-blended scrim/dialog surfaces with 1 px borders, clear outer shadows via `.shadow_none()`, and use clip/height transitions instead of whole-surface opacity fades (section 1). |

Last verified: 2026-12-01 against [platform.rs][g-win-platform], [events.rs][g-win-events], [direct_write.rs][g-dwrite], [window.rs][g-win-window], [a11y.rs][g-a11y] and [div.rs][g-div].

[ms-rtlgetversion]: https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/nf-wdm-rtlgetversion
[ms-rtl-osver]: https://learn.microsoft.com/en-us/windows-hardware/drivers/ddi/wdm/ns-wdm-_osversioninfow
[ms-dwm-set]: https://learn.microsoft.com/en-us/windows/win32/api/dwmapi/nf-dwmapi-dwmsetwindowattribute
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
[ms-wgc-overview]: https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture
[ms-wgc-interop]: https://learn.microsoft.com/en-us/windows/win32/api/windows.graphics.capture.interop/nn-windows-graphics-capture-interop-igraphicscaptureiteminterop
[ms-printwindow]: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-printwindow
[ms-uia]: https://learn.microsoft.com/en-us/windows/win32/api/uiautomationclient/nn-uiautomationclient-iuiautomation
[g-platform]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui/src/platform.rs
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
[g-dwrite]: https://github.com/zed-industries/zed/blob/322cd509dcccaee1f6bc44725d270598ae8171ad/crates/gpui_windows/src/direct_write.rs
