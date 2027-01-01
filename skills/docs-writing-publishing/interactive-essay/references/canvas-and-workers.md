# Canvas Resize Redraw, Dynamic DPR & Worker Offloading (`IE03`, `IE04`, `IE05`)

Use `<canvas>` only when the **Rendering Medium Ladder** justifies it (high primitive counts or pixel-level simulations). Whenever you do, uphold all three rules below.

## 1. Synchronous Redraw Immediately After Resize (`IE03`)

Assigning `canvas.width = ...` or `canvas.height = ...` clears the entire backing buffer immediately. If your drawing only runs inside a deferred `requestAnimationFrame` callback, resizing the browser window produces visible blank flashing.

**Do**: Draw synchronously inside the resize handler immediately after setting the buffer size:

```ts
function resizeAndDraw() {
  const rect = canvas.getBoundingClientRect();
  const dpr = window.devicePixelRatio || 1;
  canvas.style.width = `${rect.width}px`;
  canvas.style.height = `${rect.height}px`;
  canvas.width = Math.max(1, Math.round(rect.width * dpr));
  canvas.height = Math.max(1, Math.round(rect.height * dpr));
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  draw(rect.width, rect.height); // synchronous frame prevents resize flash
}
```

Watch out for `ResizeObserver` feedback loops: observe a stable wrapper container with CSS `aspect-ratio` or fixed height rather than the canvas itself when possible.

## 2. Dynamic `devicePixelRatio` Scaling (`IE04`)

Hardcoding `width`/`height` leaves canvas graphics blurry on Retina/HiDPI monitors. Worse, reading `window.devicePixelRatio` once at startup goes stale the moment a reader zooms the page (`Ctrl/Cmd +` / `-`) or drags the browser window between a `1×` and `2×` display.

**Do**: Re-arm a `matchMedia` resolution listener every time DPR changes (because each query fires once for its specific ratio):

```ts
let removeDprListener: (() => void) | null = null;

function watchDpr() {
  removeDprListener?.();
  const mq = window.matchMedia(`(resolution: ${window.devicePixelRatio}dppx)`);
  const onChange = () => {
    resizeAndDraw();
    watchDpr(); // re-arm for the new ratio
  };
  mq.addEventListener("change", onChange, { once: true });
  removeDprListener = () => mq.removeEventListener("change", onChange);
}
```

Always pair CSS logical dimensions (`style.width`/`height`) with integer backing-store dimensions (`width`/`height`) and call `ctx.setTransform(dpr, 0, 0, dpr, 0, 0)` (not cumulative `ctx.scale(dpr, dpr)` without resetting).

## 3. Web Workers & `OffscreenCanvas` (`IE05`)

When computing thousands of particles, matrix solves, or iterative physics pushes frame work past `10 ms`:

1. Move pure numeric computation into a **Web Worker** (`new Worker(...)`) returning compact `Float32Array` / `Float64Array` transferable buffers to keep the main thread free for scrolling and input.
2. For heavy rendering itself, transfer canvas control via `canvas.transferControlToOffscreen()` to the Worker where browser support fits, while keeping a standard fallback path and semantic HTML summary outside the canvas so screen readers still read core takeaways.
3. Combine with `IntersectionObserver` to post `{ type: "pause" }` / `{ type: "resume" }` messages whenever the canvas scrolls offscreen.

## Failure Modes to Catch

- Calling `ctx.scale(dpr, dpr)` repeatedly on resize without resetting the transform matrix first (magnifies strokes exponentially).
- Forgetting to call `removeDprListener?.()` on SPA unmount.
- Placing vital labels exclusively inside `<canvas>` pixels without a DOM legend or fallback table.
