---
status: accepted
---

# 0002: Opt-In HyperGlass via External Composition Without Forking GPUI

Real-time frosted and refractive desktop glass (**HyperGlass**) requires live behind-window screen capture and custom mip-blur/refraction shaders that stock GPUI does not expose natively. We model **HyperGlass** in `design-atlas` as an opt-in advanced backdrop mounted via an external DirectComposition target (`topmost = false`) behind the UI framework's own composition target (stock GPUI or Tauri WebView2 on Windows), while keeping stock OS **System Backdrop** (Win11 Mica / macOS Vibrancy) as the default desktop glass path and preserving the red line against forking or patching GPUI for visual polish.

On Windows, the **HyperGlass** blueprint specifies automatic dual capture selection: Windows 11 24H2 (`build >= 26100`) `Windows.Graphics.Capture` with a per-session window exclusion list—explicitly marked as an experimental boundary where `IDisplayGraphicsCaptureSession` and `IDirect3D11CaptureFrame3` require hand-declared WinRT COM bindings—falling back automatically to DXGI Desktop Duplication with `WDA_EXCLUDEFROMCAPTURE` (paired with a mandatory in-UI disclosure that windows are hidden from screenshots and screen sharing), and falling back cleanly to Mica or Solid on any startup or runtime failure.

## Considered Options

1. **Promote HyperGlass to the default desktop glass material**: rejected because live screen capture and shader passes carry significantly higher GPU/battery overhead and capture-permission constraints than OS Mica or Vibrancy.
2. **Fork or patch GPUI's DirectX renderer for element-level backdrop blur**: rejected because it breaks upstream GPUI upgradeability and contradicts our no-fork patch boundary.
3. **Omit real-time frosted glass from `design-atlas`**: rejected because users explicitly request configurable frosted/refractive glass alongside system materials and need a safe, well-bounded engineering blueprint.

## Consequences

- Projects can stay on stock upstream `gpui` / `gpui-pre` / `gpui-kit` or Tauri WebView2 while opting into **HyperGlass** behind the scene.
- All unexecuted **HyperGlass**, Windows 10, Tauri, and macOS recipes remain honestly graded as `source` or `未验证` until verified on real target hosts.

## Amendments

- **2026-12-16 — Amended by [ADR-0005](0005-gpui-030-directcomposition-and-source-baseline.md)**: In `zed-industries/gpui` `v0.3.0` (`531fd5df`), `crates/gpui_renderer_d3d11/src/directx_renderer.rs:1085` changed stock GPUI's DirectComposition target from `CreateTargetForHwnd(hwnd, true)` (`322cd509`) to `CreateTargetForHwnd(hwnd, false)` (`topmost = false`). On `gpui v0.3.0+`, binding a second `topmost = false` external target on the same `HWND` now causes a slot conflict; ADR-0005 preserves this ADR's **System Backdrop** default and no-fork GPUI red line while requiring resolved-source probing and automatic fail-closed fallback to `MicaBackdrop` or `Opaque` on conflict.
