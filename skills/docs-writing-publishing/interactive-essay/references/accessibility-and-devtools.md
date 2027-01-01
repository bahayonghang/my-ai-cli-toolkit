# Dual-Channel Accessibility Audit & DevTools Diagnostics (`IE11`, `IE12`, `IE14`)

Static source checks (`IE01–IE13`) catch structural mistakes early, but real accessibility and rendering hygiene require browser-level verification (`IE14`).

## 1. Non-Colour Secondary Encoding (`IE11`)

Never rely on red vs green (or teal vs red) alone to convey pass/fail, inside/outside, or bullish/bearish status. About 8% of male readers experience red-green colour vision deficiency.

Always pair colour with a second channel:
- **Categorical points**: Filled `<circle>` (hit/normal) vs rotated diamond `<polygon>` or triangle (miss/alert) with crisp stroke.
- **Lines**: Solid vs dashed (`stroke-dasharray`) plus direct inline endpoint labels.
- **Status boxes & tables**: `✓` / `✗`, `≥` / `<`, or explicit status words (`已阻塞` / `未阻塞`, `达标` / `超界`).
- **Copy**: Describe both shape and colour (e.g., `"青色圆点（命中）与红色菱形（超出）"`), never `"红点和绿点"`.

## 2. Reduced Motion & Semantic SVG / ARIA (`IE12`)

- **Motion sensitivity**: Wrap CSS transitions/animations with a real `@media (prefers-reduced-motion: reduce)` rule that removes motion and still renders a clear static view — never hide or collapse essential content.
- **Inline `<svg>` naming**:
  - Informative diagrams: `role="img"`, concise `aria-label="..."`, and an inner `<title>...</title>` element.
  - Purely decorative icons: `aria-hidden="true"`.
- **Interactive SVG controls**: Give clickable/draggable nodes `role="button"` or `role="slider"`, `tabindex="0"`, clear `aria-label` and `aria-valuenow`/`aria-pressed`, and visible `:focus-visible` outlines.
- **Core prose in the DOM**: Keep narrative conclusions and numeric results inside real HTML (`<p>`, `<table>`, `<output aria-live="polite">`), never baked solely into `<canvas>` pixels.
- **Theme contrast**: Use CSS custom properties that satisfy WCAG AA (`>= 4.5:1`) in both light and dark modes, avoiding hardcoded light backgrounds (`#fff`, `#f7f5f0`) behind theme-switched text.

## 3. Chrome DevTools Verification Runbook (`IE14`)

Run these manual checks in Chromium/Chrome (and record any skipped step as `missing evidence`):

1. **Colourblind, low-contrast, and blurred vision emulation**:
   - Open DevTools → press `Cmd+Shift+P` (macOS) or `Ctrl+Shift+P` (Windows/Linux).
   - Type **`no red`** (Emulate protanopia) and also check deuteranopia, blurred vision, and low contrast.
   - Verify every status distinction remains legible without guessing colours.
   - Run `Cmd/Ctrl+Shift+P` → **`dont emul`** to reset emulation.
2. **Accessibility Tree & Screen Reader**:
   - In the Elements panel, toggle **`show accessibility tree`** to inspect how controls, SVG `<title>` labels, and slider values expose themselves.
   - Test actual speech order using VoiceOver (macOS, recommended menu-bar Accessibility shortcut) or NVDA (Windows).
3. **Paint Flashing**:
   - Open DevTools → `Cmd/Ctrl+Shift+P` → **Show Rendering** → enable **Paint flashing**.
   - Scroll the essay and drag sliders: green flashes should appear strictly inside the targeted active widget, not across surrounding prose or whole SVGs every frame.
4. **Frame Rendering Stats FPS Caveat**:
   - The Rendering tab FPS counter looks tempting, **but keeping DevTools open actively slows frame rates on pages performing heavy DOM mutation**. Treat FPS numbers with DevTools open as directional diagnostics only, not ground-truth benchmarks; corroborate with Performance traces or closed-DevTools user perception.

## 4. Honest Evidence Reporting

- Automated `audit` passes prove **static compliance (`IE01–IE13`) only**.
- Automated `audit-runtime` (Playwright) proves headless Chromium CLS, overflow, computed `touch-action`, widget geometry order, and accessibility snapshot availability.
- Visual vision-emulation review, Paint Flashing confirmation, and real VoiceOver/NVDA listening remain **`missing evidence`** until explicitly observed and recorded.
