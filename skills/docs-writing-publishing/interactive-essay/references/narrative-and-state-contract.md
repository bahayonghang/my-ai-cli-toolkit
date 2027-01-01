# Widget State Contract, Explorable Narrative & Library Waivers (`IE13`)

Engineering hygiene keeps a page fast and accessible; disciplined scoping keeps it worth reading. Synthesized from Bret Victor, Nicky Case, Bartosz Ciechanowski, Sam Rose (`samwho/visualisations`), Amit Patel (Red Blob Games), Josh W. Comeau, `gmchande/explorable`, and `rohitg00/isometric-explainer`.

## 1. Pure Widget State Contract (Model Before UI)

Write every widget's computation as a **pure, deterministic, DOM-free and clock-free module** before touching SVG, Canvas, or event handlers:

```ts
// Pure state model — zero DOM, zero Date.now(), zero Math.random()
export interface SimulationState {
  clearingPrice: number;
  curtailedMw: number;
  explanationKey: string;
}

export function computeState(input: Readonly<InputParams>): SimulationState {
  // Single source of truth for visuals, readouts, and narrative copy.
}
```

Why this matters:
- Unit tests verify exact numbers, edge cases, and invalid inputs before drawing a pixel.
- Visual geometry, metric cards, and bottom explanation sentences can never silently disagree.
- Both live rendering and reduced-motion static snapshots consume the exact same output structure.

## 2. Lightweight Explorable Narrative Checklist

Keep prose and interactivity proportional to the article's genre — do not turn a simple essay into a 50-slider cockpit:

1. **Hook with a question or paradox** (not a wall of definitions): Give readers a reason to pull the lever.
2. **Ladder of abstraction**: Start concrete (one number, one packet, one hour), then widen to the system rule.
3. **Do / Show / Tell balance**:
   - Prose explains context and abstraction.
   - Static diagrams show structure.
   - Interactive widgets are reserved for **feedback loops, parameter trade-offs, and cause-and-effect processes**.
4. **Progressive variable disclosure**: Introduce one control per new concept (`<= 8` controls per widget by default; hide advanced knobs in presets or collapsible sections).
5. **Predict-then-reveal**: When teaching a counter-intuitive result, invite the reader to pick or guess before revealing the outcome.
6. **Forgiving inputs & reset**: Clamp extreme values cleanly, avoid throwing blank screens on intermediate typing, and always offer a one-click Reset to the canonical example.

## 3. Zero-Heavy-Library Default & Explicit Waiver Boundary (`IE13`)

Follow Sam Rose's principle: LLMs work directly with HTML, CSS, SVG, and Canvas — skipping heavy third-party chart or animation libraries yields full control over layout, accessibility, dark mode, bundle size, and offline durability.

Disallowed by default (flagged by `IE13`):
- Charting suites: `chart.js`, `echarts`, `plotly`, `highcharts`, `apexcharts`, `d3`
- Heavy motion frameworks: `gsap`, `framer-motion`

**When an explicit waiver IS justified** (e.g., rendering a million-point scatter plot, complex force-directed graph, or approved 3D WebGL scene):
1. Record the dependency object `{ "name": "...", "waiver_reason": "..." }` inside the **Essay Blueprint**'s `library_dependencies`.
2. Add an inline waiver comment beside the import or script line:
   ```ts
   // ie-allow: IE13 — approved for 250k-point WebGL scatter plot exceeding Canvas 2D budget
   ```
3. Confirm licence compatibility and offline/bundle impact before shipping.
