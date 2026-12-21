# Track 2: 2D Animation, Brushwork, Explainers & Infographics

Use Track 2 for 2D vector or illustrated animation, Chinese-style brushwork/ink-wash shorts, technical explainers, algorithm visualizations, kinetic typography, and light 3D+2D hybrid explainers.

## 1. Self-Contained Single-Page Architecture

- Author a **single self-contained HTML file** (`HTML + Canvas 2D / SVG / Three.js`) with zero external runtime network fetches:
  - Embed or bundle local font data / system font stacks—**forbid** remote Google Fonts, jsDelivr, unpkg, or CDN script/stylesheet links that break offline determinism.
  - Keep all geometry, brushwork paths, palettes, and easing math inside the code (**Pure-Code Contract**).
  - Support light 3D + 2D composition by layering a deterministic WebGL2/Three.js `<canvas>` behind crisp Canvas 2D / SVG annotations driven by the exact same `window.seek(t)` clock.

## 2. Deterministic Seek Contract (Mandatory)

Every Track 2 scene must expose a stateless time interface so frame capture can jump to any timestamp in any order (including 6–12 frame contact sheets) with pixel-identical results:

```js
window.VIDEO = { w: 1920, h: 1080, duration: 12.0, fps: 30 };

window.seek = function (t) {
  const clamped = Math.max(0, Math.min(window.VIDEO.duration, t));
  // Pure function of `clamped` only — zero wall-clock or unseeded randomness
};
```

### Mandatory Determinism Rules
1. **No wall-clock timers**: Never call `Date.now()`, `new Date()`, or `performance.now()` inside scene state or rendering.
2. **Seeded PRNG only**: Never call unseeded `Math.random()`. Use an explicit deterministic PRNG (e.g., Mulberry32 / xorshift32) seeded from a fixed integer constant.
3. **Pre-bake stateful simulations at startup**: Ink diffusion, cloth, boids, particle trails, or spring chains must be simulated from `t = 0` at a fixed sub-step (`dt = 1 / 120` or `1 / fps`) during initialization and stored in indexed state buffers so `window.seek(t)` simply reads/interpolates frame `t`.
4. **Strict `?render` & `.preview-controls` syntax boundaries**:
   - Check `const IS_RENDER = new URLSearchParams(window.location.search).has('render');`.
   - Hide `.preview-controls` when `IS_RENDER` is true so exported frames have zero playback chrome.
   - `requestAnimationFrame(...)` is **forbidden** in export/seek paths and allowed **only** inside an explicit `if (!IS_RENDER) { ... }` interactive preview block.
   - CSS `transition` / `animation` / `@keyframes` are **forbidden** on stage, canvas, or timeline elements (browser CSS clocks drift from headless frame stepping); CSS `transition` is permitted **only** inside `.preview-controls` rules.
5. **Avoid full-screen live CSS blur**: Large-area `filter: blur(...)` or `backdrop-filter` stalls headless Chromium screenshot capture; pre-render soft glows onto offscreen Canvas 2D buffers or shader passes instead.

## 3. Mathematical Motion Primitives

Prefer explicit analytical curves over ad-hoc linear interpolations:

- **Smoothstep / Cubic / Quartic Easing**:
  - `easeOutCubic(x) = 1 - (1 - x) ** 3`
  - `easeInOutQuart(x) = x < 0.5 ? 8 * x ** 4 : 1 - ((-2 * x + 2) ** 4) / 2`
- **Closed-Form Damped Spring** (pure function of elapsed beat time `dt >= 0`, zero frame accumulation):
  - Critically damped: `x(dt) = target - (A + B * dt) * Math.exp(-omega * dt)`
  - Under-damped: `x(dt) = target - Math.exp(-zeta * omega * dt) * (A * Math.cos(wd * dt) + B * Math.sin(wd * dt))`
- **Beat-local clock helper**: Compute `localT = clamp((t - beat.start) / beat.duration, 0, 1)` directly from the validated **Beat Sheet** so every shot stays locked to its timed slot.

## 4. Headless Frame Capture & FFmpeg Muxing

1. Launch headless Chromium / Playwright at exact viewport `{ width: VIDEO.w, height: VIDEO.h, deviceScaleFactor: 1 }` and open `scene.html?render`.
2. **Contact Sheet Gate first**: Capture 6–12 evenly or beat-centered timestamps via `await page.evaluate(t => window.seek(t), t)` and tile into one contact-sheet PNG inside `scratch_dir` for visual review.
3. **Full sequential capture**: Only after the contact sheet passes, step `i = 0 .. Math.round(duration * fps) - 1`, call `window.seek(i / fps)`, capture lossless PNG frames (or pipe directly), and mux via **FFmpeg**:
   - Video-only master: `ffmpeg -y -framerate <fps> -i "<scratch>/frame_%05d.png" -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart master_silent.mp4`
   - Decoupled audio mux (no video re-encode): `ffmpeg -y -i master_silent.mp4 -i audio_track.wav -c:v copy -c:a aac -b:a 192k -shortest final.mp4`
4. Run `code_video_cli.py audit` on the scene HTML before capture and `plan-cleanup` after final delivery.
