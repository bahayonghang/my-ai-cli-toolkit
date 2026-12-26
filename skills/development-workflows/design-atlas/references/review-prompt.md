# Fresh-context review prompt

For a build or restyle, use this prompt after `slop_check` reports no open FAIL and every REFLEX is fixed or waived. It asks a reader who did not build the page to judge it the way a visitor would. The structure follows hallmark's `review-hero.md` and `review-finish.md` (MIT, commit `8f6969f8`); the wording is new.

## How to run it

For an independent read-only [colour audit](color-audit.md), supply the original request and available inputs below. This review can run with open findings, no contract or only a screenshot. Use the existing captures if the view cannot run. Keep evidence outside the project and stop before step 4: the verdict does not authorise edits.

1. Take screenshots: the first screen at about 1440px wide, the same at about 390px, and one full-page capture at desktop width. When typography wrapping, fluid `clamp()` scaling, or Web font loading is in scope, optionally add on demand a `320px` narrow-mobile capture, a `768px–1024px` intermediate viewport capture, and actual font-loading/transfer evidence (loaded/fallback faces and total initial transfer bytes against the `<= 200 KB` budget, `1 KB = 1024 B`). Note the file paths. For a native window, use the inputs in "Native window variant" below.
2. Start a subagent with no history from the build. Give it the prompt below with the inputs filled in (including any optional `320px`/intermediate captures or font/runtime evidence). Do not paste your build notes, your reasoning, or the `slop_check` output; the reviewer should see what a visitor sees, plus the contract.
3. If the host has no subagent, run the prompt yourself in a clean pass: read only the inputs, answer in the format, and mark the result `自检，非独立复核` in the final report.
4. `fix` means: apply the listed fixes, rerun `slop_check`, and review once more. `rebuild` means: return to the composition step. Stop after three review rounds and report what is still open.

For spacing rhythm and nested containment checks referenced in question 9, see [spacing-gestalt.md](spacing-gestalt.md).
For surface tiers, focal budget, and metric context checks referenced in question 9, see [information-hierarchy.md](information-hierarchy.md).
For workbench sidebar anatomy, badge-count decoupling, and translucent rail readability checks referenced in question 9, see [sidebar-architecture.md](sidebar-architecture.md).
For open-source motion library sanitation, interaction frequency restraint, reduced-motion guards, and Web-to-GPUI motion translation checks referenced in question 9, see [motion-libraries.md](motion-libraries.md).
For modular type scale, Measure × Leading coupling, CJK mixed-script orphan-unit binding, Web font budget (`<= 200 KB`), and cross-stack desktop typography checks referenced in questions 7 and 9, see [typography-system.md](typography-system.md).
For cross-engine **UI Layer Boundary**, desktop anti-Web-inertia, **Context Economy**, **Accent-Masked Hierarchy Check**, and per-stack native rules (`DA15`) referenced in questions 7, 8, and 9, see [design-system-core.md](design-system-core.md), [desktop-shell-settings.md](desktop-shell-settings.md), [implementation-tauri.md](implementation-tauri.md), [implementation-macos.md](implementation-macos.md), and [implementation-nsh.md](implementation-nsh.md).

## Prompt

```text
You are reviewing a web page you did not build. Judge it as its first visitor would, then as a designer
checking it against its written contract.

Inputs
- Screenshots: <paths: desktop first screen, mobile first screen (390px), desktop full page; optional on demand: 320px narrow mobile and 768px–1024px intermediate viewport>
- Contract: <path to DESIGN.md or absent>
- Page source: <paths to the page files or unavailable>
- For colour review: <original request, path to references/color-audit.md, available view or captures by mode and state>
- Optional font/runtime evidence: <paths or summary if captured: actual initial font transfer bytes (<= 200 KB, 1 KB = 1024 B), loaded/fallback faces, or native Track B frame/font captures; omit if not captured>

For colour review, follow color-audit.md for questions 6, 9 and 10. Report only. Trace the task in the
provided view where possible. Limit screenshot-only claims to visible evidence. Without a contract,
judge the task and observed cues, not drift from an assumed design.

Read DESIGN.md first if present. It is the contract: colours, type, spacing, components, the x-theme block if present,
and any "## Anti-slop Waivers" lines. A choice the contract declares or waives is not a fault ONLY when it
is a discretionary style, House, or Reflex choice. Contract declarations and waivers NEVER clear independent
hard boundaries: any Floor gate (such as contrast, focus, token-layer literals, wrapping uppercase heading
line-height < 1.0, or hidden required info), open-source or commercial font Webfont licensing and clean-room
zero-copy / zero-tracing red lines, the Windows GPUI DirectWrite two-weight constraint (NORMAL 400 / SEMIBOLD
600 only, MEDIUM 500 banned, with DA11 headline metrics held at 400), or engine/motion hard boundaries (Tier 3
non-commercial/Pro/Commons Clause red lines, ADR-0005 no-fork GPUI, GPUI no-local-element-blur, Track B <= 1
idle frame / 60s, and non-portable GPUI effects). Even with a valid DA14, DA13, or DA15 waiver in DESIGN.md,
any violation of those hard boundaries remains a fault.

First screen (look at the desktop and mobile first screens only)
1. In five seconds, is it clear who this is for and which task they can start? Point to the search, index or text for a reading task,
   or the visible primary action for a conversion. Flag a missing task entry. A reading view can have zero primary buttons.
2. Does one element clearly lead, or do several compete?
3. Would this first screen still make sense with the brand name swapped for another? If yes, it is generic.
4. Is anything on it invented: a customer logo, a metric, a quote, a person, an award?

Whole page (full-page screenshot and source)
5. Does each section help the visitor’s task? For repeated records, can you tell which title, metadata and
   actions go together, including at narrow width? Keep a grid that makes comparisons clear. Flag filler
   such as stock testimonials or a closing action that merely repeats the hero.
6. Where a contract exists, do the colours, faces and radii match DESIGN.md? Name any value that drifts.
7. Does the type set a clear order (display, section head, body, small text) matching DESIGN.md without
   hierarchy collapse (respecting DA3 size counts and editorial/data-dense exceptions) and without labels
   shouting in tracked capitals or monospace for decoration? Check typography by stack — headings stay at
   unitless 1.1–1.25 with no line collision (wrapping uppercase headings >= 1.0 per Floor 55a) while body
   copy and wrapping >= 3-line descriptions stay >= 1.4 with constrained measure; Web: check
   Fluid Convergence Guard (no adjacent small-tier clamp() slopes converging at 768px–1024px, no pure vw
   breaking 200% zoom), no 100–300 thin weights < 18px, high-level CSS properties over raw
   font-variation-settings/font-feature-settings, no faux bold/italic or blanket font-synthesis: none,
   mobile <input> >= 16px, CJK mixed-script Orphan-Unit Binding across 390px -> 320px (no orphan
   currency/unit such as "元", no global word-break: keep-all, manual CJK-Latin spaces, or hardcoded <br>), and identifier-only ellipsis (min-inline-size: 0 + recovery
   path, never hiding explanatory copy per DA2), listing missing 320px or intermediate viewport captures under
   Unverified; Native / GPUI: skip Web CSS-only checks (clamp(), vw, iOS 16px <input>, font-synthesis,
   word-break) and instead verify Locale-grouped CJK FontFallbacks, Windows DirectWrite two-weight discipline
   (NORMAL 400 and SEMIBOLD 600 only, MEDIUM 500 banned, and dark-mode DA11 headline metric values kept at
   NORMAL 400 rather than bumped to 600), tabular-nums on dynamic digits, and zero truncation at minimum
   width, listing missing native font-fallback captures under Unverified.
8. Read the copy aloud. Flag stock phrases, rhetorical patterns repeated three times, buzzwords, labels that
   could sit on any product, and Context Economy violations (DA15): redundant sidebar/nav wrappers
   (Management/管理, Module/模块), empty table Operation/操作 column headers, vague confirmations (OK/确定)
   where concrete action verbs (Delete/删除, Save draft/保存草稿) belong, or a split product lexicon across
   toolbars, context menus, command palettes, and dialogs.
9. Check the details at close range: alignment edges, spacing rhythm and nested proximity proportions
   (intra-group < sibling-group < section; inner-gap <= container-padding < outer-gap), whether redundant
   borders or boxes are masking flat spacing, focal budget (at most one saturated or gradient focal surface,
   action hue separate from a consistent risk hue, dense defaults neutral), metric context (label, scaled
   tabular value, period/unit, comparison baseline or marked 46a slot, one-line interpretation, and
   explanation chain on gaps/forecasts), workbench sidebar anatomy (fixed top identity with optional 0 or 1
   primary anchor allowing zero primary CTA on reading/lookup views, top CTA clearly separated from the active
   nav row, shared left alignment rail with chevrons and 1px tree guides on nested items, independent middle
   vertical scroll so the footer never clips, badge-count decoupling keeping inventory totals borderless vs.
   filled alert pills, and no fabricated sparse-rail widgets per 46a), translucent rail readability (at most
   two translucent layers, native 3px left accent pill or Web achromatic wash + top specular highlight, >= 4.5:1
   worst-case text, 0.85–1.0 backing plates behind micro-charts/thumbnails/brand marks, single window polarity,
   and solid fallback under reduced transparency/high contrast), motion hygiene by stack — Web: token
   rebinding of adopted motion components to DESIGN.md (Post-Install Token Sanitation, preserving Radix/Base UI
   keyboard focus and ARIA), 100+/day frequency restraint (shortcuts/command palettes/tab flips instantaneous),
   single-focal (<= 1) animated surface budget, and root-level JS reduced-motion guards (MotionConfig
   reducedMotion="user" or JS matchMedia alongside CSS prefers-reduced-motion), judging only from provided
   root config/source or frequency evidence and recording unverified whenever runtime or root-level source
   evidence is missing (never infer motion from static screenshots); Native / GPUI: skip JS MotionConfig
   checks and instead verify OS reduce_motion sync, active-state-only with_spring/Presence stopping cleanly
   at rest (<= 1 idle frame / 60s), ADR-0005 no-fork bounds, and non-portable red lines (no WebGL shaders,
   SVG feColorMatrix Gooey filters, per-element CSS backdrop-filter ripples, or 3D CSS perspective flips),
   recording unverified whenever Track B frame-count or runtime evidence is missing — typography & font
   loading by stack — Web: unitless line-height tokens (no fixed px/rem/%), real weight/italic files within
   initial transfer budget <= 200 KB (1 KB = 1024 B, per language subset) in WOFF2 with font-display: swap
   and metric-matched fallbacks, verified Webfont commercial license and clean-room boundary, root-only
   font-smoothing, and selectable copy (no global user-select: none), never equating CSS @font-face rules with
   proven rendered fonts or transfer bytes and listing missing network transfer, loaded-face, or OpenType
   feature-support evidence under Unverified; Native / GPUI: skip Web WOFF2 / 200 KB / font-display: swap /
   CSS smoothing checks and instead verify bundled/system font licensing & clean-room bounds, Windows
   DirectWrite 400/600 discipline (zero 500, DA11 metrics held at 400), Locale-grouped CJK FontFallbacks,
   FontFeatures tabular-nums, and root rem sync (set_rem_size), listing missing live font-fallback or Track B
   evidence under Unverified — cross-engine engineering & optical discipline (DA15): UI Layer Boundary
   (feature views consume app-owned narrow src/ui/ semantic variant/size/state wrappers instead of importing
   headless nsh/base, gpui-base, or raw Radix/Base UI inline or faking standard controls with clickable
   containers), desktop anti-Web-inertia (default arrow cursor on ordinary in-app desktop buttons with
   cursor: pointer reserved for external links/mailto:, overscroll-behavior: none in WebView roots, layered
   Escape dismissal restoring trigger focus, lateral submenu cascade, single SVG/native icon set without
   Unicode ▾/✕ substitutes, and No Double Padding), Accent-Masked Hierarchy Check (primary task, active
   selection, and next action remain distinguishable without brand accent), and single-pass optical
   refraction/blur (no nested glassEffect inside glassEffect, no CSS backdrop-filter stacked on an active
   native OS backdrop main container, and no transparent backdrop_blur veil faking per-element blur, while
   exempting plain alpha Surface Wash, DA12 <= 2-layer rail + 0.85–1.0 backing plates, and Tauri §5 scoped
   floating overlays) — plus one icon style,
   image crops, focus rings, hover and disabled states visible in the source.
10. Did a change remove or hide information a visitor needs (a form label, an input limit, an error, a price,
   consent or legal text, a risk or irreversible-action warning, or a credit), including by moving it into a
   hover-only tooltip? Check its prominence and contrast on the surface where it appears. For affected colours,
   does the legend still identify the data, and can you tell which control is focused, selected or in error?

Answer format (nothing before the first word)
- First word: ship, fix, or rebuild.
  ship    = a visitor would trust it and the contract holds.
  fix     = the structure is right; specific issues remain.
  rebuild = the first screen or the section order fails; patching will not save it.
- Then at most five issues, most important first. Each one line:
  <where: section or selector> · <what is wrong, concretely> · <the change to make>
- For colour review, group by cause. Retain affected locations, mode, state, cue and measured pairs
  with method and threshold. Add Keep: <verified uses to preserve>. Zero colour changes is valid.
- For missing viewport, font-loading, OpenType, runtime, mode, state or surface evidence:
  Unverified: <item> · <missing evidence and next check>
- No praise, no summary, no issue you cannot locate in the view, a capture or the source.
```

## Native window variant

Use this variant when the product is a native window, for example a GPUI application ([implementation-gpui.md](implementation-gpui.md), plus [gpui-windows.md](gpui-windows.md) on demand for Windows targets), a Tauri desktop app ([implementation-tauri.md](implementation-tauri.md)), a macOS Swift/AppKit app ([implementation-macos.md](implementation-macos.md)), or a Native Shell / NSH app ([implementation-nsh.md](implementation-nsh.md)). A native window has no 390px phone layout and no full-page capture.

1. Inputs are two native screenshots: the window at its default size and the window at its minimum width. Take them in the theme the user will see first. Do not make a 390px screenshot. On Windows GPUI targets, follow the dual-track protocol in [gpui-windows.md](gpui-windows.md) section 4 and name the track next to each screenshot. Track A (isolated test data, non-activating `HWND_BOTTOM` show, `Windows.Graphics.Capture` or `PrintWindow` fallback, and `UIAutomationClient` accessibility-tree verification) covers opaque colours, layout, and accessibility. Track B (foreground window confirmed with `GetForegroundWindow`, a `PER_MONITOR_AWARE_V2` capture host, DWM read-back, and title-bar pixel diversity) is the only valid source for Mica screenshots and frame counts; a track A capture of a Mica window shows the flat inactive colour. Check 125% and 150% fractional DPI on either track.
2. Run the prompt above with these changes, and leave the rest as it is:
   - First line: `You are reviewing a native application window you did not build. Judge it as its first user would, then as a designer checking it against its written contract.`
   - Screenshots line: `- Screenshots: <paths: window at default size, window at minimum width>`
   - Source line: `- Source: <paths to the view and token source files>`
   - Heading of questions 1–4: `First screen (look at the default-size window)`
   - Heading of questions 5–10: `Whole window (both screenshots and the source)`
   - In questions 1, 4 and 10, read "visitor" as "user". In question 5, read "section" as "pane or panel".
   - In question 7, branch by the active rendering stack (keeping unitless heading `1.1–1.25` / body `>= 1.4` discipline and recording missing captures under `Unverified:`):
     - **GPUI**: apply the Native / GPUI typography branch (skip Web CSS-only checks such as `clamp()`, `vw`, iOS `16px` `<input>`, `font-synthesis`, and `word-break`; verify Locale-grouped CJK `FontFallbacks`, Windows DirectWrite two-weight discipline holding `NORMAL (400)` / `SEMIBOLD (600)` with `MEDIUM (500)` banned and dark-mode `DA11` headline metrics held at `NORMAL (400)`, `tabular-nums`, and zero truncation at minimum width, recording missing native font-fallback captures under `Unverified:`).
     - **Tauri**: keep the WebView frontend Q7 CSS typography checks (`clamp()` **Fluid Convergence Guard**, unitless `line-height`, CJK mixed-script **Orphan-Unit Binding**, no global `word-break: keep-all`, `< 18px` `font-weight >= 400`, `tabular-nums`, identifier-only ellipsis) and add desktop host checks (`WKWebView` / WebView2 transparent-surface contrast over worst-case wallpapers, ClearType vs. grayscale fallback awareness, and zero truncation at minimum width), recording missing captures under `Unverified:`.
     - **Swift/AppKit**: audit via native AppKit typography primitives (`NSFont` / SF Pro optical sizing, system CJK fallback, `monospacedDigitSystemFont` / `tabular-nums`, zero truncation at minimum width); skip non-applicable Web CSS-only (`clamp()`, `vw`, iOS `16px` `<input>`, `word-break`) and GPUI-only (`FontFallbacks`, DirectWrite, `set_rem_size`) checks, recording missing runtime captures under `Unverified:`.
     - **NSH**: audit via native NSH typography primitives (explicit `<Text>` wrapping with zero bare text inside `<View>`, `DESIGN.md` role typography, `tabular-nums`, CJK **Orphan-Unit Binding** where applicable, zero truncation at minimum width); skip non-applicable Web CSS-only (unless auditing an explicit Web build output) and GPUI-only (`FontFallbacks`, DirectWrite, `set_rem_size`) checks, recording missing target-host captures under `Unverified:`.
   - In question 9, branch by the active rendering stack (applying `DA15` across all four stacks and recording missing runtime evidence under `Unverified:`):
     - **GPUI**: apply both the Native / GPUI motion branch (skip JS `MotionConfig`; check OS `reduce_motion` sync, active-only `with_spring`/`Presence` stopping cleanly at rest `<= 1 idle frame / 60s`, `ADR-0005` no-fork, GPUI no-local-element-blur, and non-portable red lines) and the Native / GPUI typography/font-loading branch (skip Web `200 KB`/WOFF2/`font-display: swap`/CSS smoothing; verify licensing/clean-room, Windows DirectWrite `400`/`600` with `DA11` metrics held at `400`, Locale-grouped CJK `FontFallbacks`, `FontFeatures` `tabular-nums`, and `set_rem_size`), plus `DA15` (**UI Layer Boundary** `gpui-base` -> `src/ui/`, desktop anti-Web-inertia, **Accent-Masked Hierarchy Check**, **No Double Padding**, and single-pass optical backdrop discipline), recording `unverified` under `Unverified:` whenever Track B frame-count, live font-fallback, or runtime evidence is absent.
     - **Tauri**: keep the WebView frontend Q9 CSS/JS checks (`<= 200 KB` WOFF2 with `font-display: swap`, JS `MotionConfig reducedMotion="user"` / `matchMedia` alongside CSS `prefers-reduced-motion`, **Post-Install Token Sanitation**, `100+/day` frequency restraint, and selectable text) and add Tauri host & `WKWebView` pitfall checks (`window-vibrancy` / OS backdrop stratification and solid fallbacks, banning silent-false `window.confirm`/`alert`/`prompt`, avoiding inline subcomponents or whole-store subscriptions that break sidebar clicks during high-frequency updates, `overscroll-behavior: none`, titlebar traffic-light / toolbar height sync, and banning CSS `backdrop-filter` stacked on an active native OS backdrop main container or ancestor `opacity`/`filter` breaking compositing — keeping [implementation-tauri.md](implementation-tauri.md) §5 scoped floating overlays exempt), plus `DA15`, recording missing WebView or host runtime evidence under `Unverified:`.
     - **Swift/AppKit**: audit via native AppKit primitives (`NSGlassEffectView` on macOS 26+ vs. `NSVisualEffectView` on macOS 13–15 vs. `Solid` fallback, zero `ScreenCaptureKit`, OS Reduce Transparency / High Contrast / Reduce Motion observers, single-pass glass without nested blur/refraction, and `DA15` **UI Layer Boundary**, cursor, overlay `Escape`/focus, icon, and **No Double Padding** discipline); skip non-applicable Web CSS/WOFF2/JS `MotionConfig` and GPUI-only (`FontFallbacks`, `set_rem_size`, DirectWrite) checks, recording missing macOS runtime captures under `Unverified:`.
     - **NSH**: audit via native NSH primitives (**UI Layer Boundary** `nsh/base` -> `src/ui/`, one-time execution signal rule with zero `props` destructuring in TSX and reactive closures in Rust, explicit `<Text>` wrapping, `window.backdrop` / `glassEffect` stratification with zero nested `glassEffect` or fake transparent `backdrop_blur` veils and Android 13+ shader budget awareness, zero `PointerEvents::None` inside `nsh-core` `.style_when(...)`, `nsh test` overlay/`Escape`/focus verification, and `DA15` desktop anti-Web-inertia and **Context Economy**); skip non-applicable Web CSS/WOFF2/JS `MotionConfig` (unless auditing an explicit Web build output) and GPUI-only (`FontFallbacks`, `set_rem_size`, DirectWrite) checks, recording missing target-host or headless `nsh run` evidence under `Unverified:`.
   - Add question 11: `At the minimum width, is anything clipped, overlapped, or pushed out of the window?`
   - In the answer format, `<where>` is a pane, a control, or a source location.
3. The steps in "How to run it" and the meaning of `ship`, `fix`, and `rebuild` do not change. When `slop_check` exited 2 with `no scannable files`, the review runs after the manual walk of `anti-slop.md` section 3, and "rerun `slop_check`" means repeat that walk.

## Recording the result

Put the verdict, issue lines and any `Keep:` and `Unverified:` lines in the final report under "Review". State whether the review was independent (a subagent) or `自检，非独立复核`.
