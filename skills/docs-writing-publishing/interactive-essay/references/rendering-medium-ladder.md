# Rendering Medium Ladder & Main-Thread Budgets (`IE01`, `IE02`, `IE05`)

Synthesized from Sam Rose's interactive-post thread (`@samwho`), *The Web Animation Performance Tier List* (`motion.dev`), and *The Browser's Main Thread Is Expensive* (`kciter.so`).

## 1. The Rendering Medium Ladder

Always pick the lightest browser medium that honestly expresses the concept:

| Tier | Medium | When to Use | What It Buys You | Main Pitfalls |
| --- | --- | --- | --- | --- |
| 1 | **Semantic HTML / CSS** | Bar comparisons, timelines, equations, state toggles, callouts, small data grids | Crisp text, native zoom, full screen-reader semantics, GPU-composited transitions | Avoid animating layout properties (`width`, `height`, `top`, `left`) |
| 2 | **Persistent Inline SVG + CSS / WAAPI** | Diagrams, curves, node-edge graphs, interactive handles (`< ~300` primitives) | Vector sharpness at any DPR, CSS theme variables, native hit-testing and ARIA | Never rebuild the subtree via `innerHTML` per frame (`IE02`) |
| 3 | **HiDPI `<canvas>` 2D** | Dense particle fields, heatmaps, noise/fluid grids (`> ~500` moving items) | Constant DOM node count, fast raster blits | Blurry without DPR scaling (`IE04`), flashes on resize (`IE03`), loses native DOM a11y |
| 4 | **Web Worker + `OffscreenCanvas`** | Heavy physics, Monte Carlo sweeps, or large simulations blocking the `~10 ms` frame budget | Keeps scroll and input responsive on the main thread | Added messaging complexity; keep DOM text overlays semantic |

## 2. Animation Performance Tier Summary

- **S-Tier (Compositor only)**: `transform`, `opacity`, `clip-path`, `filter`, CSS scroll timelines — run off the main JS thread.
- **A-Tier (Main thread → Compositor)**: Same properties updated every frame from JS; still vulnerable to JS long tasks (`> 50 ms`).
- **B-Tier (Measured setup)**: FLIP one-time measurement before GPU transitions.
- **C-Tier (Repaint triggers)**: `background-color`, `color`, `box-shadow`, SVG attributes, CSS variables.
- **D-Tier (Layout triggers)**: `width`, `height`, `margin`, `padding`, `top`, `left`, `gap`, `font-size`.
- **F-Tier (Thrashing)**: Interleaved DOM reads and writes in loops, or mutating `:root` CSS variables every frame.

## 3. Why `requestAnimationFrame` + `innerHTML` Fails (`IE01`, `IE02`)

- **Do NOT** use `requestAnimationFrame` for ordinary DOM/SVG motion: it executes on the main thread, blocks compositor offloading, and some browsers (notably Safari) cap `rAF` at `60fps` even on `120 Hz` displays.
- **Do** use CSS transitions / keyframes or the Web Animations API (WAAPI), or discrete step timers (`setTimeout`) paired with CSS transitions for pedagogical step-through players.
- **Do NOT** execute `container.innerHTML = newSvgMarkup` inside a frame loop or animation tick: it destroys and recreates nodes continuously, triggers full paint flashing, drops keyboard focus, and churns the accessibility tree.
- **Do** keep one persistent `<svg>` root (or DOM host) and update only attributes or the minimal inner layer cleanly when user parameters actually change, preserving focus on active controls (`[data-mill-slot]`, `[data-drag-field]`).

## 4. Main-Thread Budget & Offscreen Pause (`IE05`)

- A `60fps` frame gives roughly `16.6 ms` total — leaving `~10 ms` for JS/style/layout/paint; tasks exceeding `50 ms` block clicks and scrolling.
- Split long work, debounce/throttle high-frequency inputs, and pause every running timer or frame loop whenever the widget leaves the viewport or tab:

```ts
const observer = new IntersectionObserver((entries) => {
  for (const entry of entries) {
    if (!entry.isIntersecting) pause();
  }
});
observer.observe(root);

document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "hidden") pause();
});
```

Always call `observer.disconnect()` and remove listeners when unmounting widgets in an SPA (`dispose()`).

## Waiver Criteria

- `ie-allow: IE01 — <reason>`: Allowed only for genuinely custom non-canvas visual stepping that cannot be expressed cleanly via CSS/WAAPI or discrete step timers.
- `ie-allow: IE02 — <reason>`: Rarely valid; only for one-shot initial mount or static non-animated rebuilds outside loops.
