---
status: accepted
---

# 0005: GPUI v0.3.0 DirectComposition `topmost = false` Boundary and Source-Only Evidence Baseline

This ADR amends the Windows GPUI external composition assumption in [ADR-0002](0002-hyperglass-external-composition-without-gpui-fork.md) and records the `design-atlas 0.15.0` **Evidence Anchor** policy following the release of `zed-industries/gpui` `v0.3.0` (commit `531fd5df2f7fb9c6f8406f885c5254dfa5755ba9`, splitting Windows platform and D3D11 rendering into `gpui_platform_windows` and `gpui_renderer_d3d11`) and `longbridge/gpui-kit` `v1.0.0`.

Primary-source verification shows a direct conflict with ADR-0002's assumption that stock GPUI occupies the `topmost = true` DirectComposition slot on Windows:

- At historical `zed-industries/zed@322cd509`, `crates/gpui_windows/src/directx_renderer.rs:1017` called `CreateTargetForHwnd(hwnd, true)` (`topmost = true`).
- At `zed-industries/gpui@v0.3.0` (`531fd5df`), `crates/gpui_renderer_d3d11/src/directx_renderer.rs:1085` calls `CreateTargetForHwnd(hwnd, false)` (`topmost = false`).

Because Win32 DirectComposition allows at most one `topmost = false` composition target per `HWND`, binding a second `IDCompositionDevice::CreateTargetForHwnd(hwnd, FALSE)` target for **HyperGlass** on the same `HWND` directly conflicts (`DCOMPOSITION_ERROR_WINDOW_ALREADY_COMPOSED`) and can no longer sit underneath stock GPUI `v0.3.0+` on that `HWND`.

## Decisions

1. **Preserve ADR-0002 core red lines and amend the `gpui v0.3.0+` mounting contract**:
   - OS **System Backdrop** (Windows 11 `MicaBackdrop` / macOS Vibrancy) remains the default desktop glass path; **HyperGlass** remains strictly opt-in; forking or patching upstream `gpui`, `gpui_platform_windows`, or `gpui_renderer_d3d11` remains prohibited.
   - Before attempting external DirectComposition mounting on Windows GPUI, implementers MUST probe their resolved `directx_renderer.rs` via `cargo metadata`. When stock GPUI occupies `CreateTargetForHwnd(hwnd, false)` (`topmost = false`), do not attempt a second `topmost = false` target on the same `HWND`. Unless a verified, fork-free alternative composition path (such as a separate backing or owned `HWND`, currently `未验证`) is proven on the target build, **HyperGlass** MUST fail closed and automatically fall back to **System Backdrop** (`MicaBackdrop` on Windows 11 `>= 22621`) or `Opaque` (`opaque()` tokens).
   - Tauri WebView2 external DirectComposition mounting is unaffected by GPUI's `v0.3.0` renderer change and remains `未验证`.
2. **Path A source-only evidence baseline without laundering historical `**run**` anchors**:
   - `design-atlas 0.15.0` upgrades upstream **source** anchors to `zed-industries/gpui v0.3.0` (`531fd5df`) and `longbridge/gpui-kit v1.0.0` (`Last verified: 2026-12-16`).
   - Both existing MIT **Evidence Anchors** — `devsweep#5` (`gpui 0.2.2` at `322cd509`, debug, 2026-11-16) and `stock gpui-pre 0.3.15` (`gpui-pre =0.3.15` + `gpui-base =0.12.0` + `gpui-component =0.12.0`, release, Windows 11 Build 26300 @ 125% DPI, 2026-12-06) — are retained strictly as historical `**run**` baselines and explicitly graded `未验证` on `gpui v0.3.0` and `gpui-kit v1.0.0` until reproduced on real target hosts.

## Considered Options

1. **Leave ADR-0002's `topmost = true` assumption unchanged**: rejected because engineers targeting `gpui v0.3.0` would collide with `CreateTargetForHwnd(hwnd, false)` on the same `HWND`.
2. **Allow forking or patching `gpui_renderer_d3d11` to flip `topmost` back to `true` or inject backdrop blur passes**: rejected because it breaks upstream GPUI upgradeability and violates ADR-0002's no-fork boundary.
3. **Carry historical `devsweep#5` or `stock gpui-pre 0.3.15` `**run**` claims forward onto `gpui v0.3.0` / `gpui-kit v1.0.0`**: rejected because reusing unexecuted runtime claims across major upstream versions violates **Evidence Anchor** honesty.

## Consequences

- `implementation-gpui.md`, `gpui-windows.md`, and `desktop-materials.md` document the `322cd509` (`topmost = true`) vs `v0.3.0` (`topmost = false`) change consistently, enforce `cargo metadata` probing, and fail closed to `MicaBackdrop` or `Opaque` without forking GPUI.
- All `gpui v0.3.0` and `gpui-kit v1.0.0` runtime behaviours remain honestly graded `未验证` (with API contracts graded `**source**`) until a dedicated Path B verification run executes on real hosts.
