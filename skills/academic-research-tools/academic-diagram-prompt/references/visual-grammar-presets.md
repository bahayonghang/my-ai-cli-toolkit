# Visual Grammar Presets (4 Empirical + `reference-led`)

Distilled clean-room from an empirical audit of 1,413 top-venue literature notes (1,339 architecture-figure entries, 596 drawing-technique critiques, 482 vector reconstructions, and 10 representative top-venue originals across ICLR, ICML, NeurIPS, KDD, ACL, IEEE TII, and IEEE JAS).

Each **Visual Grammar Preset** governs container fills, strokes, color-hue budget, typography, and connector grammar independently of scientific content.

## 1. Smart Auto-Selection & One-Turn Switch (`construct` Mode)

When the user specifies neither a preset nor a reference image, auto-select **one** best-fit preset immediately (paired with the `okabe-ito` colorblind-safe default palette) instead of forcing a pre-flight menu, and append the remaining 3 presets at the bottom of the delivery package for one-turn switching:

| Domain / Venue / Structural Cue | Auto-Selected Preset | Why It Fits |
| --- | --- | --- |
| Neural / Transformer / novel module zoom-in inset (ICLR, NeurIPS, ICML) | `telescoping-blueprint` | Pure white operator cards and dashed zoom cones emphasize architectural novelty without tinted-box noise |
| Multi-branch ML pipeline, staged method overview, multi-view fusion (ICML, KDD, NeurIPS) | `soft-zone-pastel` | Low-saturation tinted semantic zones carry stage grouping cleanly across wide multi-branch canvases |
| LLM, multimodal alignment, autoregressive/diffusion token stream, masking/RAG (ACL, ICLR, NeurIPS) | `token-flow` | Sequence trays, saturated token chips, and compact dark frozen-backbone anchors disambiguate alignment |
| IEEE TII / IEEE JAS, control loop, industrial CPS, closed-loop optimization | `closed-loop-grid` | Crisp `(a)–(d)` grid frames and solid-forward / dashed-feedback loops keep control paths legible while purging photo/UI clutter |
| User supplies a reference image for visual style | `reference-led` | Extracts structural grammar only while isolating original labels, numbers, and topology |

**One-turn switch line** (always included in compiled delivery): list the remaining presets (`telescoping-blueprint`, `soft-zone-pastel`, `token-flow`, `closed-loop-grid`) so the user can say `"Switch to soft-zone-pastel"` in one turn without rewriting the Diagram Blueprint.

## 2. Empirical Preset Specifications

### `telescoping-blueprint` (逐级放大矢量蓝图)

- **Canvas & Containers**: Pure white canvas (`#FFFFFF`); pure white operator cards with crisp `1px–1.5px` dark-slate strokes (`#334155`); subtle pale-grey macro wrappers (`#F8FAFC`) only for top-level stage boundaries; dashed zoom-cone callout polygons linking a compact trunk node to an expanded mechanism panel.
- **Semantic Hue Budget**: At most 3 semantic accent hues (typically primary encoder, highlighted novel operator, output/fusion head) over a neutral monochrome structural skeleton.
- **Typography**: Clean geometric sans-serif (Arial / Helvetica / Inter visual feel); bold stage titles, regular horizontal short node labels (`<= 15` words, Printable Glyph Form).
- **Connector Grammar**: Uniform thin solid vector arrows (`1.5px`, closed triangular arrowheads) for primary data flow; thin dashed arrows strictly for skip, residual, or zoom-callout links. Never mix hollow block arrows with hairline arrows.

### `soft-zone-pastel` (柔彩分区流水线)

- **Canvas & Containers**: Pure white canvas (`#FFFFFF`) divided into 2–4 low-saturation pastel semantic zones (e.g. pale cool blue `#EEF5FB`, soft warm peach `#FDF2EC`, pale sage `#EDF7F2`, muted lavender `#F4F1FA`) with rounded corners (`8px–12px`) and either hairline tinted borders or borderless common-region framing. Inner operator pills remain pure white (`#FFFFFF`) with crisp dark-slate outlines.
- **Semantic Hue Budget**: One muted pastel tint per logical stage (3–4 zones max) plus one saturated accent hue reserved exclusively for the novel proposed module.
- **Typography**: Crisp horizontal sans-serif; zone header pinned consistently to the top-left or top-center of each pastel band; short labels inside inner pills.
- **Connector Grammar**: Uniform thin solid dark-slate vector arrows (`#334155`) crossing stage boundaries; orthogonal or gently curved splines with consistent arrowheads; dashed arrows reserved for auxiliary supervision or loss paths.

### `token-flow` (高对比 Token 流图)

- **Canvas & Containers**: Pure white canvas (`#FFFFFF`) with light-neutral horizontal sequence trays (`#F1F5F9`, crisp thin borders) holding compact saturated rounded token/symbol chips (uniform pill height and width). Frozen foundation-model backbones use compact dark-charcoal anchor blocks (`#1E293B`) with high-contrast white labels **confined strictly to the small frozen-module chip** (the global canvas remains pure white).
- **Semantic Hue Budget**: Distinct saturated chip colors per modality (e.g. visual tokens vs text tokens vs special control tokens) from a colorblind-safe palette, contrasted against neutral grey structural trays.
- **Typography**: Crisp geometric sans-serif with monospace-like legibility on short mathematical tokens (`x₁`, `z subscript t`, `[CLS]`, `ℝ^(L×D)` in Printable Glyph Form).
- **Connector Grammar**: Uniform crisp thin solid arrows for token projection and sequence flow; fine dashed or dotted curves for cross-attention, masking, or alignment links.

### `closed-loop-grid` (净化版闭环系统网格)

- **Canvas & Containers**: Pure white canvas (`#FFFFFF`) organized into disciplined rectangular grid panels (`(a)`, `(b)`, `(c)`, `(d)` when multi-panel) with uniform thin orthogonal frames (`#475569`) and clean white engineering block symbols. Explicitly purges real-world photographs, raw software UI screenshots, and PowerPoint bevel gradients.
- **Semantic Hue Budget**: Controlled 2–3 hue engineering palette (e.g. deep navy forward plant/controller, vermilion disturbance or adaptive update, teal observer/estimator) over clean neutral grid frames.
- **Typography**: Crisp horizontal sans-serif with disciplined alignment; compact equation symbols in Printable Glyph Form inside operator blocks; zero rotated 90-degree vertical labels.
- **Connector Grammar**: Orthogonal routed lines with uniform thin solid arrows for forward physical/control signals and clearly distinguishable dashed return arrows for feedback, state estimation, or closed-loop optimization.

## 3. `reference-led` Extraction Protocol (Consumed by `from-reference`)

When the user supplies a style reference image, switch to `preset: "reference-led"` and populate the structured `reference_style` object in the **Diagram Blueprint** before compiling:

| Required `reference_style` Field | What to Extract (Transferable Visual Grammar) | What to Isolate (Never Copy) |
| --- | --- | --- |
| `canvas_tone` | Background brightness and flat vector finish (must stay light/white academic canvas unless explicitly justified) | Reference image background photos, watermarks, or dark slide themes |
| `container_grammar` | Corner radius, fill opacity, border weight, card vs zone nesting rhythm | Original box count when it forces hallucinated or dropped user modules |
| `palette_roles` | Semantic role mapping (primary, novel accent, output, structural neutral) | Brand logos, institution colors tied to trademarked marks |
| `typography_grammar` | Sans-serif vs serif contrast, heading-to-label weight hierarchy, horizontal orientation | Any literal text string, variable name, acronym, or `"Figure N:"` caption |
| `connector_grammar` | Arrowhead geometry, orthogonal vs curved routing, solid vs dashed convention | Reference paper's edges, feedback topology, or causal directions |
| `layout_rhythm` | Aspect ratio class, spacing cadence, panel grid alignment | Reference paper's numerical metrics, datasets, or experimental claims |

**Isolation Enforcement**: `scripts/diagram_prompt_cli.py` validates that every `reference-led` blueprint supplies all six `reference_style` fields in clean positive phrasing and rejects copied-source keys (`copied_labels`, `source_topology`, `source_data`, `source_numbers`, `source_image_path`).

See also: [Archetypes & Layout](archetypes-and-layout.md) and [Palettes, Micro-Visuals & Never Copy](palettes-microvisuals-never-copy.md).
