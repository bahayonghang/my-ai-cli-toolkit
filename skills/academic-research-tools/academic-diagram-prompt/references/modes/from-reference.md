# Mode Playbook: `from-reference`

Use `from-reference` when the user supplies a style reference figure (uploaded paper screenshot, layout example, or venue figure) and wants their **own** method/system drawn in that transferable visual grammar.

## Style Extraction & Strict Isolation Protocol

1. **Consume the `reference-led` Schema** from [Visual Grammar Presets](../visual-grammar-presets.md):
   Inspect the reference image and extract **only** the six transferable visual-grammar fields into `reference_style`:
   - `canvas_tone`: light/white background tone and flat vector finish
   - `container_grammar`: corner radius, border stroke weight, card vs pastel-zone nesting
   - `palette_roles`: semantic role mapping (primary, novel accent, output, structural neutral) — optionally paired with `palette: "custom"` and 2–5 `custom_hex` codes
   - `typography_grammar`: sans-serif visual feel, heading vs node weight hierarchy, horizontal orientation
   - `connector_grammar`: uniform arrowhead style, orthogonal vs curved routing, solid vs dashed semantics
   - `layout_rhythm`: wide aspect-ratio class, panel cadence, spacing rhythm
2. **Enforce Keep / Replace / Never Copy Isolation**:
   - **Keep**: transferable visual grammar (`canvas_tone`, `container_grammar`, `palette_roles`, `typography_grammar`, `connector_grammar`, `layout_rhythm`).
   - **Replace**: 100% of regions, semantic nodes, directed connections, formulas (in Printable Glyph Form), and closed `visible_text` with the user's own scientific method.
   - **Never Copy**: zero literal labels, acronyms, datasets, metrics, equations, topologies, logos, mascots, real-world photos, UI screenshots, or `"Figure N:"` captions from the reference image. Never store copied-source keys (`copied_labels`, `source_topology`, `source_data`, `source_numbers`, `source_image_path`) in `reference_style`.
   - Also reject any anti-patterns present in the reference image itself (see [Palettes, Micro-Visuals & Never Copy](../palettes-microvisuals-never-copy.md)): purify dark backgrounds, mixed arrow styles, or 90-degree vertical labels rather than reproducing them.
3. **Hand Off to `construct` Dual-Mode Delivery**:
   - Set `"preset": "reference-led"` and populate `reference_style` inside the user's **Diagram Blueprint**.
   - Continue directly through Steps 3–5 of [Construct Mode](construct.md) and [Dual-Mode Delivery & Veto Audit](../dual-mode-delivery-and-veto-audit.md):
     - Run deterministic CLI `validate` → `compile` → `lint` (or `no_python_exec` manual checklist degradation).
     - Emit the copyable English prompt package first (including one-turn switch options to the 4 empirical presets).
     - Honor `只写 prompt` immediate stop, `no_native_image_gen` web copy degradation, or native draft generation + bounded max-2 Four-Axis Veto Audit.
