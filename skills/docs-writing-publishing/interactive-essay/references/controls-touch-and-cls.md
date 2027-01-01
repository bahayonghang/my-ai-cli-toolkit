# Zero-Shift Control Floor, Mobile Touch & Pointer Capture (`IE06–IE10`)

An interactive essay must feel rock-solid on both a `1360×864` desktop monitor and a `390×864` smartphone held in one hand.

## 1. Zero Layout Shift (`IE06`)

When a reader adjusts a slider or switches presets, surrounding paragraphs and buttons must not jump.

- **Visual stage**: Declare `aspect-ratio: <w> / <h>` (matching SVG `viewBox` or canvas logical ratio) or reserve an explicit `min-height`.
- **Dynamic numeric readouts**: Apply `font-variant-numeric: tabular-nums;` and reserve height for variable-row output cards (`[data-practice] output { min-height: ... }`).
- **Explanations**: Give live explanation banners a generous `min-height` and keep them below interactive controls (see `IE07`).

## 2. Controls Below Visuals (`IE07`)

Always order interactive widgets top-to-bottom as:

1. Concise title + one-line hint.
2. **Visual stage** (SVG / Canvas / primary readout chart).
3. **Interactive controls** (play/step/reset, presets, sliders, scrubber) — directly underneath the visual so mobile fingers never obscure the graphic.
4. **Variable-height explanation panel** and collapsible data tables — strictly below controls so longer explanations never shove buttons away under the user's thumb or mouse.

## 3. User-Paced Controls & Self-Explanatory First Frame (`IE08`)

- Most readers skim before clicking controls; **frame 0 must already explain the idea** with a meaningful, complete state (not an empty chart awaiting autoplay).
- Avoid "on rails" autoplay that hijacks attention on load. Move or animate only when the user drags a slider, clicks Play/Step, or switches a preset.
- Switching presets or clicking Reset should display the complete updated result state immediately (`progress = 1`), reserving step-by-step playback from `progress = 0` for explicit user Replay or Step controls.

## 4. Mobile Touch & Non-Hijacked Scroll (`IE09`)

- **Eliminate double-tap zoom delay on controls**:
  ```css
  button, summary, [role="button"], input[type="range"] {
    touch-action: manipulation;
  }
  ```
- **Preserve vertical page scrolling**: Full-width visual containers must never capture vertical swipes accidentally. Use `touch-action: pan-y;` on horizontal drag handles inside vertically scrolling essays.
- **No fixed wide SVG traps**: Do NOT apply `min-width: 520px` (or similar `>= 480px`) to inline SVGs inside mobile articles; let `width: 100%; height: auto;` scale responsively via `viewBox` on `390px` viewports so readers avoid nested horizontal scrollbars. Keep data tables explicitly scrollable (`overflow-x: auto`) only when genuinely tabular.

## 5. Direct Dragging with `setPointerCapture` (`IE10`)

When users drag a thin line, point, or slider inside a chart, moving a finger or mouse slightly outside the element drops the drag unless the pointer is captured.

**Critical rule**: Lock pointer capture on a **persistent outer container** (e.g. the `<div class="pt-scene-canvas">` host), never on an ephemeral inner SVG child node that might be patched or replaced during redraw:

```ts
let activeDrag: { field: string; pointerId: number; /* bounds */ } | null = null;

host.addEventListener("pointerdown", (event) => {
  const handle = (event.target as Element)?.closest("[data-drag-field]");
  if (!handle) return;
  event.preventDefault();
  activeDrag = readDragConfig(handle, event.pointerId);
  host.setPointerCapture?.(event.pointerId);
  applyPointerValue(event.clientX);
});

host.addEventListener("pointermove", (event) => {
  if (!activeDrag || event.pointerId !== activeDrag.pointerId) return;
  applyPointerValue(event.clientX);
});

const endDrag = (event: PointerEvent) => {
  if (!activeDrag || event.pointerId !== activeDrag.pointerId) return;
  host.releasePointerCapture?.(event.pointerId);
  activeDrag = null;
};
host.addEventListener("pointerup", endDrag);
host.addEventListener("pointercancel", endDrag);
```

Pair every drag handle with:
- Wide invisible hit area (`width >= 24` in SVG units / `>= 44px` touch target where practical).
- `role="slider"`, `tabindex="0"`, `aria-label`, `aria-valuemin`, `aria-valuemax`, `aria-valuenow`.
- Keyboard stepping (`ArrowLeft`/`ArrowDown`, `ArrowRight`/`ArrowUp`, `Home`, `End`) synced bidirectionally with form inputs and preserving focus across updates.
