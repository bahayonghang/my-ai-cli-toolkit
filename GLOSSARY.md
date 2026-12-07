# Design Atlas & Desktop Materials

Shared domain vocabulary for catalogued design languages, colourway dials, cross-platform desktop glass materials, and evidence grading in this repository.

## Language

### Catalog & Colourways

**Design Language Entry**:
A catalogued visual system in `design-atlas` identified by kind and slug (`brand:*`, `style:*`, `theme:*`, or `scene:*`) that can be routed and applied as a project's `DESIGN.md`.
_Avoid_: template, preset, boilerplate

**Colourway Dial**:
A deterministic palette-switching mechanism attached to a **Design Language Entry** that selects or derives light and dark (and optionally OLED black) colour groups gated by automated WCAG contrast checks.
_Avoid_: skin, theme pack, swatch list

### Desktop Surfaces & Materials

**System Backdrop**:
An operating-system-composited window surface behind the application frame—such as Windows 11 Mica, Mica Alt, or Acrylic, Windows 10 blur-behind, or macOS `NSVisualEffectView` / `NSGlassEffectView`—owned by the OS compositor rather than drawn by the UI toolkit.
_Avoid_: CSS glass, background blur, transparency hack

**Synthesized Glass**:
An application-painted translucent surface built from a tinted gradient field and radial blobs (exemplified by `style:airy-glass`) that requires no **System Backdrop**.
_Avoid_: native glass, frosted window, blur glass

**HyperGlass**:
An opt-in, real-time frosted and refractive window layer composited behind the UI scene from live screen capture with user-tunable optical parameters (frost, tint, refraction, saturation, and **Surface Wash**).
_Avoid_: Mica, Acrylic, CSS backdrop-filter

**Surface Wash**:
An application-painted translucent veil layered over a **System Backdrop** or **HyperGlass** so foreground text and controls maintain readable contrast regardless of what lies behind the window.
_Avoid_: tint, background opacity, dimming layer

**Optical Lens**:
A clear, sharp refractive pill rendered on the **HyperGlass** layer behind an active navigation row, tab, or button that glides smoothly when selection changes.
_Avoid_: highlight bar, active pill background

**Liquid Control**:
An interactive switch, slider, or dropdown control rendered over glass whose thumb or surface morphs into a refractive capsule while pressed or dragged.
_Avoid_: glassmorphism button, glossy widget

### Evidence & Governance

**Evidence Anchor**:
A provenance grade (`run`, `source`, or `未验证`) attached to a technical claim naming the exact execution build or pinned primary source that backs it.
_Avoid_: verified (without anchor), proven, tested
