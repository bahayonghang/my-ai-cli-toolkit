# Diagram Archetypes & Wide Double-Column Layout Defaults

## 1. Empirical Aspect-Ratio Distribution

Across 482 vector-reconstructed top-venue architecture figures audited in our clean-room study:

- **80.5%** are wide or ultra-wide double-column figures (`>= 1.5:1`):
  - **51.5%** are ultra-wide (`>= 2.2:1`, typically `21:9` or `2.4:1` full-width header/overview figures).
  - **29.0%** are standard wide (`1.5:1` to `2.2:1`, typically `16:9` or `2:1`).
- Fewer than 20% are near-square or portrait.

**Default rule**: Always recommend a wide double-column aspect ratio (`16:9`, `2:1`, or `21:9`) mapped from the chosen diagram archetype. **Avoid unjustified `1:1` square canvases**: generic image models default to `1:1`, which cramps multi-stage academic pipelines and breaks LaTeX two-column page budgets. Only allow `1:1` when the user explicitly requests a single-column square diagram (and record `aspect_ratio_justification` in the Diagram Blueprint).

## 2. Seven Registered Diagram Archetypes

Every archetype slug below is registered in `scripts/diagram_prompt_cli.py`:

| Archetype Slug | Chinese / English Name | Default Aspect Ratio | Alternate Wide Ratio | Structural Composition |
| --- | --- | --- | --- | --- |
| `pipeline` | 总体框架 / 流水线 (Overall Framework / Pipeline) | `16:9` | `2:1` | Aligned left-to-right staged workflow showing inputs, multi-stage processing, and outputs |
| `neural-architecture` | 神经网络 / 模块架构 (Neural / Modular Architecture) | `16:9` | `2:1` | Layered or branched network topology detailing encoders, attention/conv blocks, fusion gates, and heads |
| `telescoping-mechanism` | 中心主干 + 虚线放大局部插图 (Core Trunk + Dashed Zoom-Cone Mechanism Inset) | `2:1` | `21:9` | Compact macro pipeline linked by dashed zoom cones to one or two enlarged internal mechanism panels |
| `isomorphic-comparison` | 同构并排对比 / 范式演进 (Isomorphic Side-by-Side Comparison / Paradigm Evolution) | `21:9` | `2:1` | Two or three parallel identically framed sub-panels contrasting baseline paradigms vs proposed method |
| `closed-loop-system` | 闭环控制 / 工业信息物理系统 (Closed-Loop Control / Industrial CPS) | `16:9` | `2:1` | Disciplined grid of forward plant/controller blocks paired with explicit dashed feedback/estimation loops |
| `token-sequence` | Token / 多模态序列流 (Token / Multimodal Sequence Flow) | `21:9` | `2:1` | Horizontal sequence trays of discrete visual/text/control tokens routed through frozen and trainable blocks |
| `graphical-abstract` | 图形摘要与综述分类框架 (Graphical Abstract & Survey Taxonomy) | `16:9` | `2:1` | High-level visual thesis connecting problem context, core mechanism/taxonomy branches, and scientific impact |

## 3. Reading Order & Compact Rectangular Bounding Geometry

1. **Single dominant reading order**: Choose one explicit order (`left-to-right`, `top-to-bottom`, `two-column-compare`, `loop`, or `hierarchical-tree`) so readers trace causality effortlessly without hunting across disconnected corners.
2. **Compact rectangular bounding box**: Pack sub-panels tightly into a balanced rectangular envelope suitable for LaTeX `\begin{figure*}...\end{figure*}` double-column placement, avoiding dead L-shaped whitespace corners or floating orphan legends.
3. **Horizontal text everywhere**: Keep every stage title, node label, and edge annotation strictly horizontal (`0°`). Never rotate axis/module labels `90°` vertically.
4. **Concise label budget**: Keep visible node/edge strings under 15 words (ideally 2–5 words per node) and render formulas strictly in **Printable Glyph Form**.

See also: [Visual Grammar Presets](visual-grammar-presets.md) and [Palettes, Micro-Visuals & Never Copy](palettes-microvisuals-never-copy.md).
