# Implement UI from DESIGN.md in a macOS Swift / AppKit Project

Read this file when `signals` reports `swift-appkit` in `frameworks`. It replaces the web-specific token and browser steps in [implementation.md](implementation.md) with native AppKit material wiring, accessibility observers, cached colour tokens, **Liquid Control** views, and two-pane Settings construction. Pair it with [typography-system.md](typography-system.md) (shared **Modular Type Scale**, CJK **Orphan-Unit Binding**, and Measured-vs-Preferred typography rules), [desktop-shell-settings.md](desktop-shell-settings.md) (chrome metrics, `3 px` joined left-edge accent pill, Settings anatomy, live search, keyboard contract), and [desktop-materials.md](desktop-materials.md) (cross-platform capability matrix, canonical config schema, override precedence); do not duplicate their prose here.

Evidence grading follows the **Evidence Anchor** policy:

- **source**: verified directly against official Apple Developer AppKit documentation (`NSVisualEffectView`, `NSWindow`, `NSColor`, `NSAppearance`, `NSWorkspace` accessibility properties, `NSSplitViewController`, `NSFont`, `NSFontDescriptor`). Nothing was executed for a **source** claim.
- **未验证**: every unexecuted macOS Swift/AppKit runtime recipe in this file, including macOS 26+ `NSGlassEffectView` configuration, asymmetric **Surface Wash** compensation curves, OLED Pure Black rendering, cached `Palette` / WCAG helpers, **Liquid Control** AppKit views, and `SettingsCardView` layout. No recipe in this file has a local execution anchor yet; verify on actual macOS 13–15 and macOS 26+ hosts and report untested macOS versions honestly in `Known Gaps`.

`Last verified: <date> against <link>` marks when an Apple AppKit API contract was checked.

Clean-room notice: no text, code, or configuration in this file comes from AGPL-3.0 repositories or `NOASSERTION` third-party skill packages. Architectural patterns (macOS capability stratification, asymmetric **Surface Wash** curves, **Liquid Control** glass styling, and two-pane `SettingsCardView` structure) are documented clean-room from MIT-licensed `rustyfiles` and `design-atlas` first-party contracts (`ADR-0001`).

## 1. Scope and project root

- Applies when `signals` reports `swift-appkit` in `frameworks` (root `Package.swift` declaring `.macOS(` or root `*.xcodeproj/project.pbxproj` with `SDKROOT = macosx`). iOS-only packages (`.iOS(`, `SDKROOT = iphoneos`) and Linux/server Swift packages do not trigger this reference.
- `signals` does not parse Swift source files, so choose a colourway explicitly with `--palette` or `--prompt` and export the measured 17-role colourway via:
  ```bash
  python "<skill-dir>/scripts/design_catalog.py" palette style:native-glass --format json --palette <choice>
  ```
- Place `DESIGN.md` at the repository/package root and compile all tokens into one single-source Swift module (for example `Sources/Theme/Palette.swift`). Never scatter raw `NSColor(red:...)` or hex literals across view files.

## 2. Stratified material wiring (macOS 26+ -> macOS 13–15 -> Solid)

Apply the [material decision](desktop-materials.md#material-decision) before constructing or updating a backing view. Increase Contrast controls the foreground and ground. Retain OLED pure black under Reduce Transparency when compatible. AppKit uses native materials without capture.

### Tier 1 — macOS 26+ (`@available(macOS 26, *)`): `NSGlassEffectView`

- Host `NSGlassEffectView` configured with the `.regular` glass style behind the window's primary chrome/navigation container (**未验证**).
- Match the view's corner radius to the window corner geometry (`layer?.cornerRadius` / `NSWindow` corner framing) and explicitly set **`hasShadow = false`** (or suppress competing inner border shadows on the glass layer) to prevent the `1 px` dark border artifact around frosted glass edges (**未验证**).
- Expose native glass (`liquid_glass`), vibrancy (`vibrancy`), and `solid` in the backdrop picker alongside the single `hg_surface` **Surface Wash** slider. Hide Windows-only DXGI sliders (`hg_frost`, `hg_tint`, `hg_refraction`, `hg_saturation`, `hg_freeze_behind`), `menu_material`, and `solid_cleartype`.

### Tier 2 — macOS 13–15 (`13 <= major < 26`): `NSVisualEffectView`

- Degrade honestly to native `NSVisualEffectView` (**source** for `NSVisualEffectView`, `.sidebar`, `.behindWindow`, `.followsWindowActiveState`, `.popover`, `.underWindowBackground`, `.hudWindow`; visual tuning **未验证**):
  - Navigation sidebar / primary glass rail: `material = .sidebar`, `blendingMode = .behindWindow`, `state = .followsWindowActiveState`.
  - Window backing (when translucent): `material = .underWindowBackground`, `blendingMode = .behindWindow`, `state = .followsWindowActiveState`.
  - Popovers, menus, and transient panels: `material = .popover` (or `.hudWindow` for high-contrast dark utility sheets) overlaid with a readable **Surface Wash** veil, or opaque `Solid` under overrides.
- Expose only `vibrancy` and `solid` plus the single `hg_surface` **Surface Wash** slider; hide macOS 26+ `liquid_glass` and all Windows DXGI sliders.

### Tier 3 — `Solid` (`alpha == 1.0`)

- Set `window.isOpaque = true` and `window.backgroundColor = .windowBackgroundColor` (or the resolved solid `window-bg` token: `#F3F3F3` Light, `#202020` Dark, or `#000000` OLED Pure Black) (**source** for `NSWindow.isOpaque` and `NSColor.windowBackgroundColor`; recipe **未验证**).
- Remove or hide `NSGlassEffectView` / `NSVisualEffectView` backing views so AppKit does not allocate inactive backdrop surfaces, and resolve all 17 palette tokens to `alpha == 1.0`.

### Strict zero-`ScreenCaptureKit` rule

- **NEVER** import `ScreenCaptureKit`, call `SCShareableContent` / `SCStream`, or trigger a macOS Screen Recording permission prompt to simulate refraction or custom behind-window capture. Native AppKit `NSGlassEffectView` (macOS 26+) and `NSVisualEffectView` (macOS 13–15) are the sole approved translucent mechanisms on macOS (`ADR-0001`).

```swift
enum ResolvedBackdrop {
    case liquidGlass   // macOS 26+ only
    case vibrancy      // macOS 13–15 (or user fallback on 26+)
    case solid         // Solid / Increase Contrast / Reduce Transparency / OLED black
}

@MainActor
func applyWindowBackdrop(_ resolved: ResolvedBackdrop, to window: NSWindow, solidBackground: NSColor) {
    switch resolved {
    case .solid:
        window.isOpaque = true
        window.backgroundColor = solidBackground // or .windowBackgroundColor for system solid
    case .vibrancy:
        window.isOpaque = false
        window.backgroundColor = .clear
        // Configure NSVisualEffectView with .sidebar / .behindWindow / .followsWindowActiveState
    case .liquidGlass:
        if #available(macOS 26, *) {
            window.isOpaque = false
            window.backgroundColor = .clear
            // Configure NSGlassEffectView (.regular, matched corner radius, hasShadow = false)
        } else {
            applyWindowBackdrop(.vibrancy, to: window, solidBackground: solidBackground)
        }
    }
}
```

Last verified: 2026-12-07 against [NSVisualEffectView][apple-vev], [NSVisualEffectView.Material][apple-vev-material], [NSVisualEffectView.BlendingMode][apple-vev-blending], [NSVisualEffectView.State][apple-vev-state], [NSWindow.isOpaque][apple-win-opaque] and [NSColor.windowBackgroundColor][apple-win-bg].

## 3. Asymmetric Light / Dark Surface Wash compensation curves

Over `NSGlassEffectView` (and translucent `NSVisualEffectView`), the single `hg_surface` slider (`0...100`, default `50`) drives asymmetric piecewise-linear **Surface Wash** alpha curves defined in [desktop-materials.md](desktop-materials.md) (**未验证**):

- **Light mode**: panel / chrome = **`0.62 / 0.78`** at slider `50`, rising to **`0.85 / 0.92`** at slider `100` (stronger bright veil preserves dark-ink contrast `>= 4.5:1` over saturated wallpapers).
- **Dark mode**: panel / chrome = **`0.18 / 0.22`** at slider `50`, rising to **`0.40 / 0.45`** at slider `100` (restrained dark veil avoids muddy grey fog while maintaining legibility).

```swift
struct SurfaceWashCurve {
    /// Piecewise-linear wash alpha for hg_surface in 0...100 (未验证).
    static func alpha(slider: Int, isDark: Bool, isChrome: Bool) -> CGFloat {
        let clamped = max(0, min(100, slider))
        let mid: CGFloat = isDark ? (isChrome ? 0.22 : 0.18) : (isChrome ? 0.78 : 0.62)
        let high: CGFloat = isDark ? (isChrome ? 0.45 : 0.40) : (isChrome ? 0.92 : 0.85)
        if clamped <= 50 {
            let t = CGFloat(clamped) / 50.0
            let floorAlpha: CGFloat = isChrome ? (isDark ? 0.12 : 0.40) : 0.0
            return floorAlpha + (mid - floorAlpha) * t
        }
        let t = CGFloat(clamped - 50) / 50.0
        return mid + (high - mid) * t
    }
}
```

## 4. Accessibility, appearance observers, and OLED Pure Black override

Keep live state synchronized with macOS system preferences (**source** for `NSWorkspace` accessibility properties and `effectiveAppearance`; observer integration and OLED override **未验证**):

1. **Accessibility observers**: register on `NSWorkspace.shared.notificationCenter` for `NSWorkspace.accessibilityDisplayOptionsDidChangeNotification` and read:
   - `NSWorkspace.shared.accessibilityDisplayShouldReduceTransparency` -> forces `ResolvedBackdrop.solid` (`alpha == 1.0`).
   - `NSWorkspace.shared.accessibilityDisplayShouldIncreaseContrast` -> forces `ResolvedBackdrop.solid` (`alpha == 1.0`) with high-contrast boundaries (`control-edge >= 3.0:1`, `ink >= 7.0:1` where possible).
   - `NSWorkspace.shared.accessibilityDisplayShouldReduceMotion` -> disables **Liquid Control** morph animations, focus/selection glide transitions, and expander chevron rotations.
2. **Effective appearance KVO**: observe `NSApplication.shared.observe(\.effectiveAppearance, options: [.initial, .new])` (or the window's `effectiveAppearance`) and resolve polarity via `appearance.bestMatch(from: [.darkAqua, .aqua]) == .darkAqua` whenever `config.theme == "system"`.
3. **OLED Pure Black (`theme == "black"`) override**:
   - Unconditionally pin `window.appearance = NSAppearance(named: .darkAqua)`.
   - Force `ResolvedBackdrop.solid`, `window.isOpaque = true`, `window.backgroundColor = NSColor(srgbRed: 0, green: 0, blue: 0, alpha: 1)` (`#000000`), remove glass views, and swap every surface role to the opaque OLED table (`alpha == 1.0`).

Last verified: 2026-12-07 against [accessibilityDisplayShouldReduceTransparency][apple-a11y-trans], [accessibilityDisplayShouldIncreaseContrast][apple-a11y-contrast], [accessibilityDisplayShouldReduceMotion][apple-a11y-motion], [accessibilityDisplayOptionsDidChangeNotification][apple-a11y-notif] and [NSAppearanceCustomization.effectiveAppearance][apple-effective-appearance].

## 5. Cached `Palette` and WCAG contrast helpers

For an authorized seed change follow the [application gate and role table](implementation.md#apply-a-seed-palette-to-a-project). Resolve the existing dynamic `NSColor` or SwiftUI colours from the effective appearance and app override: `canvas` → content, `surface` → card, `surface-raised` → popover, `accent-fill` / `on-accent` → action and label. Keep `accent-text`, field edges, focus and notice pairs distinct. Invalidate cached resolved colours when the palette or appearance changes; preserve section 4 overrides and system materials. In section 8 inspect actual views after appearance changes, Tab and press, including Increase Contrast, Reduce Transparency, OLED and solid fallback where supported. Do not substitute the opaque seed for a glass wash.

Avoid recomputing sRGB mixes on every `draw(_:)` pass; cache one immutable `Palette` struct keyed by `(resolvedTheme, effectiveSurface, accentKey, hgSurface)` and invalidate only on config or system notification changes (**未验证**):

- **17 canonical roles**: store `windowBg`, `contentBg`, `tileBg`, `cardBg`, `barBg`, `hover`, `pressed`, `selection`, `border`, `divider`, `controlEdge`, `ink`, `muted`, `accent`, `accentText`, `onAccent`, and `danger` (loaded from `palette --format json` output for `style:native-glass`).
- **Pre-composited opaque mode**: when `effectiveSurface == .solid`, populate `Palette` from the pre-composited `opaque.{light,dark,oled}` values so every token has `alpha == 1.0`.
- **WCAG 2.x contrast helpers**: validate user-picked or system `NSColor.controlAccentColor` accents before applying (`>= 4.5:1` for `onAccent` on `accent` and `accentText` on panel/bar grounds; `>= 3.0:1` for `controlEdge` and focus rings). Fall back to the nearest compliant curated swatch if a custom accent fails the gate.

```swift
struct RGBA: Equatable {
    let r: Double, g: Double, b: Double, a: Double

    func composited(over bg: RGBA) -> RGBA {
        let inv = 1.0 - a
        return RGBA(r: r * a + bg.r * inv, g: g * a + bg.g * inv, b: b * a + bg.b * inv, a: 1.0)
    }

    var relativeLuminance: Double {
        func lin(_ c: Double) -> Double {
            c <= 0.04045 ? (c / 12.92) : pow((c + 0.055) / 1.055, 2.4)
        }
        return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)
    }

    static func contrastRatio(_ fg: RGBA, over bg: RGBA) -> Double {
        let flatFg = fg.a < 1.0 ? fg.composited(over: bg) : fg
        let l1 = max(flatFg.relativeLuminance, bg.relativeLuminance)
        let l2 = min(flatFg.relativeLuminance, bg.relativeLuminance)
        return (l1 + 0.05) / (l2 + 0.05)
    }
}
```

### Native typography, optical sizing & CJK fallback

Align AppKit text styling with [typography-system.md](typography-system.md) without forcing Web CSS patterns onto CoreText:

- **Dynamic text styles, optical sizing & tabular numerals**: map `DESIGN.md` semantic roles onto `NSFont.preferredFont(forTextStyle:)` (macOS 11+ semantic scale), `NSFont.systemFont(ofSize:weight:)`, and `NSFont.monospacedDigitSystemFont(ofSize:weight:)` (**source** for `NSFont` public AppKit APIs; runtime visual tuning **未验证**). Using system `NSFont` constructors lets CoreText switch optical sizes automatically (`SF Pro Text` below `20 pt` vs. `SF Pro Display` at `>= 20 pt`) and aligns dynamic metrics/table columns with tabular figures.
- **Dark-mode CoreText weight compensation vs. `DA11`**: unlike Windows GPUI DirectWrite (which bans `500`), macOS CoreText natively ships `NSFont.Weight.medium` (`500`) alongside `.regular` (`400`) and `.semibold` (`600`), so dark-mode subdued text or halation compensation may step to `.medium` (`500`) on real faces—while still keeping `< 18 pt` copy at `>= .regular` (`400`) and strictly honouring `DA11`'s `<= 500` weight ceiling on headline KPI values (**未验证**).
- **CJK fallback cascade & mixed-script binding**: rely on CoreText / `NSFontDescriptor` cascade lists (`PingFang SC`, `PingFang TC`, `Hiragino Sans`) instead of bundling heavy CJK font files (**source** for `NSFontDescriptor`; runtime CJK rendering **未验证**). Preserve **Orphan-Unit Binding** (non-breaking numeral + unit/currency spans) in narrow settings rows (`<= 760 pt` collapsed rail / `< 120 pt` wrapped controls) so mixed Chinese/English labels never drop standalone units onto a new line (**未验证**).

Last verified: 2026-12-24 against [NSFont][apple-nsfont] and [NSFontDescriptor][apple-nsfontdescriptor].

## 6. Liquid Control AppKit views and Reduce Motion

Implement interactive glass controls (`LiquidSwitchView`, `LiquidSliderView`, `LiquidPopUpButton`) adhering to [desktop-materials.md](desktop-materials.md) and [desktop-shell-settings.md](desktop-shell-settings.md) (**未验证**):

- **Switch (`LiquidSwitchView`)**: `46×20` pt capsule track (`cornerRadius = 10`) whose circular thumb expands `1.3×` into a clear refractive capsule while pressed or dragged over glass. Expose `accessibilityRole = .checkBox` and `accessibilitySubrole = .switch`.
- **Slider (`LiquidSliderView`)**: capsule thumb morphs into a clear refractive lens during drag so the track and frosted wash refract behind it. Expose `accessibilityRole = .slider` with `accessibilityMinValue`, `accessibilityMaxValue`, and `accessibilityValue`.
- **Dropdown (`LiquidPopUpButton`)**: subtle refractive bevel lift on press/focus; opened `NSPopover` / `NSMenu` uses `NSGlassEffectView` (`hasShadow = false`) on macOS 26+ or `NSVisualEffectView` (`.popover`) on macOS 13–15, dropping cleanly to opaque `Solid` under overrides.
- **Glass-only activation**: when `effectiveSurface == .solid` (Solid backdrop, Increase Contrast, Reduce Transparency, or OLED Pure Black), render flat crisp opaque controls with `1 pt` `controlEdge` (`>= 3.0:1`) and zero refractive morphing.
- **Reduce Motion compliance**: check `NSWorkspace.shared.accessibilityDisplayShouldReduceMotion` (**source**) before running any `NSAnimationContext` or `CABasicAnimation`; when true, snap thumb scale, toggle position, selection pill offset, and disclosure chevrons immediately with `duration = 0`.
- **Focus rings**: draw a `2 pt` `accent` focus ring (`>= 3.0:1`, `2 pt` offset) on keyboard focus (`drawFocusRingMask` / `focusRingType = .exterior`) for every custom control.

## 7. Two-pane `SettingsCardView` layout anatomy

Wire the Settings window around `NSSplitViewController` (**source**) implementing the shared geometry in [desktop-shell-settings.md](desktop-shell-settings.md) without repeating its metric tables (**未验证**):

1. **Left navigation rail (`232 pt` wide)**:
   - Backed by `NSGlassEffectView` (macOS 26+) or `NSVisualEffectView` (`.sidebar`, macOS 13–15) when translucent, or solid `windowBg` when opaque.
   - Contains the Settings title, live `NSSearchField` (indexing all cards, closed-expander child rows, and canonical keys), and categorized navigation rows with `18×18` monochrome template SF Symbols and the `3 px` left-edge joined accent selection pill.
   - Automatically collapses to a `52–56 pt` icon-only strip when the Settings window width drops to `<= 760 pt` (preserving `accessibilityLabel` and `toolTip`).
2. **Right detail pane (`NSScrollView`, `980 pt` max content width)**:
   - Hosts a vertical `NSStackView` of `SettingsCardView` rows (`64 pt` min-height, `8 pt` corner radius, `1 pt` `border` hairline, `cardBg` fill, `18×18` leading template icon, `ink` title over `muted` subtitle, and trailing control).
   - **Responsive wrapping (`< 120 pt` remaining label width)**: in `SettingsCardView.layout()`, if available label width falls below `120 pt`, switch the internal stack from horizontal to vertical so the trailing control wraps beneath the label stack aligned with the text column.
   - **Whole-row clickable expander (`SettingsExpanderCardView`)**: clicking anywhere on the `64 pt` header row toggles expansion (except clicks inside an embedded header control), reveals a `1 pt` `divider` and `56 pt`-indented child rows (`48 pt` min-height) inside the same outer card (never nested cards), and cooperates with live search to auto-expand closed expanders, `scrollToVisible(_:)` the matched row, and flash a `1.8 s` accent highlight.
   - **Appearance panel stratification**: display `theme`, macOS-stratified `backdrop`, single `hg_surface` **Surface Wash** slider, accent colourway swatches (`fluent-blue`, `terracotta`, `emerald`, `violet`, `rose`, `graphite`), and typography/scale controls; hide Windows-only keys (`menu_material`, `solid_cleartype`, `hg_frost`, `hg_tint`, `hg_refraction`, `hg_saturation`, `hg_freeze_behind`).

Last verified: 2026-12-07 against [NSSplitViewController][apple-split-vc].

## 8. Verification and evidence ledger

### Verification steps on macOS

1. **Build & pure-logic unit tests**: run `swift build` and `swift test` (or `xcodebuild test`), verifying `SurfaceWashCurve.alpha`, `RGBA.contrastRatio`, override precedence (Increase Contrast -> Reduce Transparency -> OLED black -> failure), and `Palette` cache invalidation.
2. **Live AppKit & accessibility inspection** (record untested macOS versions as **未验证** in `Known Gaps`):
   - Inspect Light, Dark, and OLED Pure Black (`theme == "black"`, `#000000`, `isOpaque == true`) on macOS 13–15 and macOS 26+.
   - Toggle System Settings -> Accessibility -> Display -> Reduce Transparency, Increase Contrast, and Reduce Motion while the app is open and verify immediate transition to opaque `Solid` and zero animations.
   - Confirm zero Screen Recording permission prompts appear at startup or during window resizing.
   - Resize Settings below `760 pt` to verify rail collapse, `< 120 pt` control wrapping, and closed-expander search jump-and-highlight with VoiceOver and keyboard-only navigation.

### Evidence ledger

| Domain | Claim scope | Grade | Anchor / provenance |
| --- | --- | --- | --- |
| Public AppKit backdrop, window & layout APIs | `NSVisualEffectView` (`.sidebar`, `.underWindowBackground`, `.hudWindow`, `.popover`, `.behindWindow`, `.followsWindowActiveState`), `NSWindow.isOpaque`, `NSColor.windowBackgroundColor`, `NSSplitViewController` | **source** | Apple Developer Documentation (links below) |
| Public AppKit accessibility, appearance & typography APIs | `NSWorkspace.accessibilityDisplayShouldReduceTransparency`, `accessibilityDisplayShouldIncreaseContrast`, `accessibilityDisplayShouldReduceMotion`, `accessibilityDisplayOptionsDidChangeNotification`, `effectiveAppearance`, `NSFont` (`preferredFont(forTextStyle:)`, `systemFont(ofSize:weight:)`, `monospacedDigitSystemFont(ofSize:weight:)`), `NSFontDescriptor` | **source** | Apple Developer Documentation (links below) |
| macOS 26+ `NSGlassEffectView` & Swift/AppKit recipes | `NSGlassEffectView` (`.regular`, `hasShadow = false`), asymmetric light/dark **Surface Wash** curves (`0.62/0.78`, `0.85/0.92`, `0.18/0.22`, `0.40/0.45`), OLED Pure Black override, cached `Palette` + WCAG helpers, native optical sizing / CJK cascade / **Orphan-Unit Binding** recipes, **Liquid Control** views, `SettingsCardView` | **未验证** | No local execution anchor yet; verify on target macOS 13–15 and macOS 26+ hosts |

Last verified: 2026-12-07 against [NSVisualEffectView][apple-vev], [NSVisualEffectView.Material][apple-vev-material], [NSVisualEffectView.BlendingMode][apple-vev-blending], [NSVisualEffectView.State][apple-vev-state], [NSWindow.isOpaque][apple-win-opaque], [NSColor.windowBackgroundColor][apple-win-bg], [accessibilityDisplayShouldReduceTransparency][apple-a11y-trans], [accessibilityDisplayShouldIncreaseContrast][apple-a11y-contrast], [accessibilityDisplayShouldReduceMotion][apple-a11y-motion], [accessibilityDisplayOptionsDidChangeNotification][apple-a11y-notif], [NSAppearanceCustomization.effectiveAppearance][apple-effective-appearance] and [NSSplitViewController][apple-split-vc]. Last verified: 2026-12-24 against [NSFont][apple-nsfont] and [NSFontDescriptor][apple-nsfontdescriptor].

[apple-vev]: https://developer.apple.com/documentation/appkit/nsvisualeffectview
[apple-vev-material]: https://developer.apple.com/documentation/appkit/nsvisualeffectview/material
[apple-vev-blending]: https://developer.apple.com/documentation/appkit/nsvisualeffectview/blendingmode
[apple-vev-state]: https://developer.apple.com/documentation/appkit/nsvisualeffectview/state
[apple-win-opaque]: https://developer.apple.com/documentation/appkit/nswindow/isopaque
[apple-win-bg]: https://developer.apple.com/documentation/appkit/nscolor/windowbackgroundcolor
[apple-a11y-trans]: https://developer.apple.com/documentation/appkit/nsworkspace/accessibilitydisplayshouldreducetransparency
[apple-a11y-contrast]: https://developer.apple.com/documentation/appkit/nsworkspace/accessibilitydisplayshouldincreasecontrast
[apple-a11y-motion]: https://developer.apple.com/documentation/appkit/nsworkspace/accessibilitydisplayshouldreducemotion
[apple-a11y-notif]: https://developer.apple.com/documentation/appkit/nsworkspace/accessibilitydisplayoptionsdidchangenotification
[apple-effective-appearance]: https://developer.apple.com/documentation/appkit/nsappearancecustomization/effectiveappearance
[apple-split-vc]: https://developer.apple.com/documentation/appkit/nssplitviewcontroller
[apple-nsfont]: https://developer.apple.com/documentation/appkit/nsfont
[apple-nsfontdescriptor]: https://developer.apple.com/documentation/appkit/nsfontdescriptor
