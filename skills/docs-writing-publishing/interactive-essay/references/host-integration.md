# Multi-Host Integration Guide

The **Widget State Contract** and `IE01–IE14` engineering gates stay identical regardless of publishing stack. Only mounting, styling scope, and lifecycle cleanup vary by host.

## 1. Standalone Single-File HTML

Best for portable essays, prototypes, and `file://` sharing (zero build step):
- Keep inline CSS variables for light/dark themes, inline SVG markup or HiDPI `<canvas>`, and vanilla ES module script at the end of `<body>`.
- Avoid remote CDNs, web fonts, or `fetch()` calls that break offline viewing.
- Include a `<noscript>` summary so prose and core takeaways remain readable without JavaScript.
- Clean up `ResizeObserver`, `IntersectionObserver`, and `matchMedia` listeners on `pagehide` if timers or workers run.

## 2. Vite / TypeScript SPA (Including Hash-Routed Learning Sites)

Best for multi-chapter courses and interactive technical workbenches (e.g. `electricity-trading-learning-web`):
- Separate `*-math.ts` (pure **Widget State Contract** tested in Node) from `*-scenes.ts` (pure SVG string/descriptor builders) and `*-player.ts` (DOM mounting, `IntersectionObserver`, pointer capture, step timers).
- **Critical disposal rule**: On every route navigation, call `dispose()` before wiping or replacing the DOM so `IntersectionObserver`, `visibilitychange`, `matchMedia`, timers, and Workers never leak across chapters.
- **Persistent SVG patching**: Keep the `<svg>` root element mounted per widget so updates never destroy focus rings or active pointer capture on the host container.
- Wire both static unit tests (Node/JSDOM checking DOM order, `IntersectionObserver` pause, `touch-action`, drag sync) and dual-viewport Playwright regression (`1360×864` light + `390×864` dark).

## 3. MDX / Astro / Next.js Blogs

Best for long-form engineering blogs integrating live islands into Markdown prose:
- **SSR / Hydration CLS safety**: Render the server-side shell with the exact `aspect-ratio` / `min-height` and static **frame-0** markup (`IE06`, `IE08`) so hydration produces zero layout shift.
- **Client island scoping**: Hydrate interactive widgets lazily (`client:visible` in Astro, or guarded dynamic mount via `IntersectionObserver`), keeping prose statically rendered HTML for SEO, RSS, and print.
- **Print & RSS fallback**: Provide concise static `<figcaption>` or text summary lines inside `<figure>` so stripped RSS feeds and printed PDFs preserve the insight.
- **Scoped CSS**: Ensure global blog styles do not strip `touch-action: manipulation` on widget buttons or inject `max-width: none` / fixed `min-width` onto inline SVGs on mobile.

## Quick Host Comparison

| Concern | Standalone HTML | Vite / TS SPA | MDX / Astro / Next.js |
| --- | --- | --- | --- |
| Zero-library primitives | Inline HTML/SVG/Canvas | TS modules + CSS vars | Native Web islands |
| Cleanup hook | `pagehide` | Explicit `dispose()` on route change | Effect/component unmount |
| CLS protection | Inline `aspect-ratio` / dims | Container CSS + `min-height` | SSR-matched `aspect-ratio` + frame 0 |
| No-JS / RSS reading | `<noscript>` + prose | Fallback summary text | Static SSR HTML + `<figcaption>` |
