# Colorblind-Safe Palettes, Micro-Visuals Dictionary & Real-Paper Never Copy

## 1. Colorblind-Safe Academic Palettes

All five palette keys below are registered in `scripts/diagram_prompt_cli.py`:

| Palette Slug | Role & Hex Anchors | Best Paired With |
| --- | --- | --- |
| `okabe-ito` *(Default)* | Deep blue `#0072B2` (primary encoder), vermilion `#D55E00` (novel proposed module), bluish green `#009E73` (fusion/output), amber `#E69F00` (auxiliary/feedback), sky `#56B4E9` (input/tray), slate `#4A5568` (borders & arrows) | Universal colorblind-safe default across all four empirical presets |
| `navy-coral` | Deep navy `#1B365D` (structural core), muted coral `#E05A47` (highlighted innovation), steel blue `#4A7C9B` (secondary branch), pale tint `#E8EEF5` (zone wash), slate `#4A5568` (strokes) | `telescoping-blueprint`, `closed-loop-grid`, IEEE / engineering venues |
| `teal-amber` | Deep teal `#0F766E` (primary pipeline), warm amber `#D97706` (gating/novel operator), soft cyan `#0284C7` (auxiliary token/branch), pale mint `#ECFDF5` (zone wash), slate `#475569` (strokes) | `soft-zone-pastel`, `graphical-abstract`, biomedical / interdisciplinary venues |
| `minimal-grey` | Charcoal `#1F2937` (primary text & emphasis), mid grey `#6B7280` (secondary blocks), hairline `#D1D5DB` (strokes), pale fill `#F3F4F6` (containers), single accent `#0072B2` (novel module only) | `telescoping-blueprint`, math/theory venues preferring monochrome restraint |
| `custom` | User-supplied `custom_hex` array (2–5 valid `#RRGGBB` hex colors) mapped semantically to primary, highlight, secondary, and neutral structural roles | `reference-led` style transfers or venue-specific brand constraints |

## 2. Monochrome / Dual-Tone Micro-Visuals Dictionary

Use crisp, minimalist flat vector thumbnails inside semantic modules only when they clarify data modality or mathematical operation (registered as optional node `micro_visual` hints in `scripts/diagram_prompt_cli.py`):

| `micro_visual` Key | Visual Description Rendered in Positive Prompt | Typical Use |
| --- | --- | --- |
| `waveform` | Crisp monochrome time-series signal waveform icon | Raw sensor, audio, ECG, or temporal input |
| `fft-spectrum` | Clean vertical spectral-bar FFT magnitude mini-plot | Frequency-domain filtering or spectral encoders |
| `attention-heatmap` | Compact dual-tone square attention-weight matrix grid | Self-attention, cross-attention, affinity maps |
| `tensor-slab` | Flat layered multi-channel rectangular tensor slice icon | Feature maps (`H×W×C`) without 3D glossy bevels |
| `token-tray` | Aligned row of small uniform rounded token chips | LLM / ViT / multimodal token sequences |
| `gate-sum` | Minimalist circular arithmetic junction (`+` or `⊗`) | Residual connections, gating, Hadamard modulation |
| `distribution-curve` | Clean unimodal bell-curve density glyph | Variational latent distributions (`μ`, `σ`) |
| `graph-nodes` | Minimalist 4-node connected graph glyph | GNNs, knowledge graphs, structured state spaces |
| `trapezoid-block` | Tapered flat encoder or decoder trapezoid glyph | Dimensionality compression or upsampling stages |
| `feedback-loop` | Compact circular comparator node with return arc | PID, MPC, observer, and closed-loop control |

## 3. Real-Paper Never Copy Anti-Pattern Checklist

Audited failure modes observed in real published papers and generic AI diagram outputs. Every item below belongs strictly in the **isolated negative-constraints block**—never written as negated words inside the positive prompt (**Positive-Negative Isolation**):

1. **Mascots, brand logos, cartoon icons, and badge clutter**: cute animals, glowing robot faces, commercial logos, or trophy badges degrade scholarly credibility.
2. **Mixed arrow styles in one figure**: combining thick gradient block arrows, hollow outline arrows, and thin hairline connectors breaks visual hierarchy. Stick to one uniform thin vector arrow family (solid primary + dashed secondary).
3. **Rotated 90-degree vertical text**: vertical neck-craning side labels ruin readability in print and PDF readers; keep all text horizontal.
4. **Collaging real-world photos or raw UI screenshots**: pasting noisy camera photos or IDE/browser screenshots into vector frameworks causes clashing resolution and clutter (especially common in industrial/IEEE drafts).
5. **Prose walls (>15 words) and microscopic ODE blocks**: stuffing full-sentence explanations or dense multi-line equations inside diagram cards causes illegible text collapse; move derivations to the paper body.
6. **In-image `"Figure 1:"` captions or top banner titles**: LaTeX `\caption{...}` owns the figure title; rendering captions inside the bitmap duplicates and misaligns typesetting.
7. **Misspelled terms, duplicated labels, and engineering scaffolding**: never include `DataLoader`, `Trainer`, `Logger`, `ConfigParser`, `ArgParser`, or implementation boilerplate in a scientific method diagram.
8. **Dark/black backgrounds, neon glows, rainbow gradients, 3D bevels, and unjustified `1:1` squares**: break print contrast, waste ink, and trigger generic AI-infographic templates.

See also: [Visual Grammar Presets](visual-grammar-presets.md) and [Archetypes & Layout](archetypes-and-layout.md).
