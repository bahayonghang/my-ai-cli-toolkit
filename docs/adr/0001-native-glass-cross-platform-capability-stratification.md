---
status: accepted
---

# 0001: Cross-Platform Material Capability Stratification for Native Glass

`design-atlas` must guide desktop applications across Windows 11, Windows 10, macOS 26+, macOS 13–15, and Linux where operating-system backdrop capabilities differ substantially. We stratify material options and controls honestly by host OS capability—hiding unsupported materials and non-functional controls—while giving accessibility and OLED pure-black modes unconditional override precedence to opaque surfaces.

- **Windows 11 (`build >= 22621`)**: expose Mica, Mica Alt, Acrylic, Solid (with an optional ClearType opaque sub-toggle), and opt-in **HyperGlass**, plus an independent popup/menu material setting.
- **Windows 10 (`build < 22621`)**: hide Mica and Mica Alt; allow only Solid, legacy blur-behind Acrylic, and DXGI **HyperGlass** on the main window with an explanatory note, and force all popups, menus, and secondary windows to opaque Solid fills to avoid blurred non-client frame artifacts.
- **macOS 26+**: map frosted glass to native `NSGlassEffectView` (`hasShadow = false`) with a **Surface Wash** slider and **Liquid Control** styling, alongside `NSVisualEffectView` translucent and Solid modes.
- **macOS 13–15**: degrade cleanly to `NSVisualEffectView` presets (`.sidebar`, `.underWindowBackground`, `.hudWindow`, `.popover`) with **Surface Wash** and **Liquid Control** styling, without invoking ScreenCaptureKit.
- **Linux**: stay on opaque stepped neutral surfaces, as compositors share no portable backdrop blur protocol.
- **Accessibility & OLED precedence**: High Contrast, system or in-app Reduce Transparency, OLED Pure Black theme, and any backdrop or capture failure always override to opaque `Solid` (`alpha == 1.0`).

## Considered Options

1. **Force Windows 10 entirely to opaque Solid**: simpler, but unnecessarily denies Windows 10 users main-window Acrylic and DXGI **HyperGlass** that work safely once popups stay opaque.
2. **Mandate identical 5-slider optical refraction on macOS 13–15 via ScreenCaptureKit + Metal**: triggers intrusive macOS Screen Recording permission prompts and adds heavy platform maintenance cost.
3. **Render uniform placeholder sliders on unsupported OSes**: misleads users with controls that have no visible effect.

## Consequences

- Cross-platform settings schemas remain unified while per-OS pickers and parameter panels show only controls that actually take effect on the current host.
- Every implementation reference (GPUI, Tauri/WebView, macOS Swift/AppKit) shares one authoritative capability and degradation truth table without duplicating conflicting fallback rules.
