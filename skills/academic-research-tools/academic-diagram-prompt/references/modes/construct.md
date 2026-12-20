# Mode Playbook: `construct`

Use `construct` when designing a brand-new conceptual diagram, architecture figure, mechanism inset, closed-loop system, token-flow, survey taxonomy, or graphical abstract from paper text, method notes, or an outline.

## Step-by-Step Procedure

1. **Select Visual Grammar Preset & Palette** (see [Visual Grammar Presets](../visual-grammar-presets.md)):
   - If the user did not specify a preset, auto-select the single best-fit empirical preset (`telescoping-blueprint`, `soft-zone-pastel`, `token-flow`, or `closed-loop-grid`) paired with `okabe-ito`.
   - Never block on a pre-flight style questionnaire; include the other 3 presets in the one-turn switch line at delivery.
2. **Select Archetype & Wide Aspect Ratio** (see [Archetypes & Layout](../archetypes-and-layout.md)):
   - Map the figure to one of the 7 registered archetypes (`pipeline`, `neural-architecture`, `telescoping-mechanism`, `isomorphic-comparison`, `closed-loop-system`, `token-sequence`, `graphical-abstract`).
   - Use its wide double-column default (`16:9`, `2:1`, or `21:9`); never pick `1:1` without explicit user justification (`aspect_ratio_justification`).
3. **Draft a Closed Diagram Blueprint JSON**:
   - Strip all engineering scaffolding (`DataLoader`, `Trainer`, `Logger`, `ConfigParser`).
   - Convert every symbol/tensor dimension to **Printable Glyph Form** (`italic F with subscript θ`, `ℝ^(N×D)`).
   - Keep every visible label concise (`<= 15` words; target 2–5 words), close `visible_text`, and mark key scientific nodes/edges `locked: true` for future `revise` safety.
   - Apply optional micro-visual hints from [Palettes, Micro-Visuals & Never Copy](../palettes-microvisuals-never-copy.md) only when they clarify modality or operators.
4. **Run Deterministic CLI Preflight (or `no_python_exec` Degradation)**:
   - When Python is available:
     ```bash
     python "<skill-dir>/scripts/diagram_prompt_cli.py" validate blueprint.json --json
     python "<skill-dir>/scripts/diagram_prompt_cli.py" compile blueprint.json --output compiled-prompt.txt
     python "<skill-dir>/scripts/diagram_prompt_cli.py" lint compiled-prompt.txt --json
     ```
   - When Python is unavailable: follow `no_python_exec` degradation in [Dual-Mode Delivery & Veto Audit](../dual-mode-delivery-and-veto-audit.md) (`未运行 CLI 预检（manual checklist only）` + manual checklist + reproducible local `lint` command).
5. **Execute Dual-Mode Delivery & Bounded Veto Audit**:
   - Always emit the copyable English prompt package first.
   - Follow [Dual-Mode Delivery & Veto Audit](../dual-mode-delivery-and-veto-audit.md) for `只写 prompt` immediate stop, native draft generation + max 2-round Four-Axis Veto Audit, or `no_native_image_gen` web copy package.
