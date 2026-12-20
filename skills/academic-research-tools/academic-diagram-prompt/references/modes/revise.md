# Mode Playbook: `revise`

Use `revise` when the user wants targeted incremental edits to an existing **Diagram Blueprint**, compiled prompt, or generated draft without losing validated scientific structure.

## Delta & Invariant-Preservation Procedure

1. **Lock Scientific Invariants Before Editing**:
   - Inventory all existing regions, locked nodes (`locked: true`), locked directed edges (`locked: true`, preserving exact `source -> target` direction), and locked layout fields (`locked_fields`, such as `preset`, `aspect_ratio`, `reading_order`) unless the user explicitly requested changing them.
2. **Apply Requested Delta Only**:
   - Produce the revised **Diagram Blueprint** reflecting ONLY the requested additions, renamings, micro-visual tweaks, or preset/palette switches.
   - Maintain **Printable Glyph Form**, **Positive-Negative Isolation**, concise labels (`<= 15` words), and closed `visible_text`.
3. **Run Three-Step Deterministic Verification (when Python is available)**:
   Lexical `lint` alone cannot catch accidentally dropped modules or flipped causal arrows; always run `check-delta` before `compile` and `lint`:
   ```bash
   python "<skill-dir>/scripts/diagram_prompt_cli.py" check-delta previous-blueprint.json revised-blueprint.json --json
   python "<skill-dir>/scripts/diagram_prompt_cli.py" compile revised-blueprint.json --output revised-prompt.txt
   python "<skill-dir>/scripts/diagram_prompt_cli.py" lint revised-prompt.txt --json
   ```
   - `check-delta` exits `1` if any `locked: true` node was dropped (`locked_node_dropped`), any `locked: true` edge had its direction flipped (`locked_edge_reversed`) or was removed (`locked_edge_dropped`), or any `locked_fields` entry drifted (`locked_field_changed`).
   - If Python is unavailable (`no_python_exec`), explicitly mark `未运行 CLI 预检（manual checklist only）`, manually cross-check every locked node and directed edge, and include the reproducible `check-delta` + `lint` commands.
4. **Emit Delta Report & Enter Dual-Mode Delivery**:
   - Present: (a) **Delta Summary** (what changed), (b) **Invariant Preservation Checklist** (locked nodes/edges/fields verified intact), and (c) the updated partitioned English prompt package.
   - Apply the exact dual-mode delivery rules in [Dual-Mode Delivery & Veto Audit](../dual-mode-delivery-and-veto-audit.md) (respect `只写 prompt` stop, `no_native_image_gen` web copy degradation, or native draft + max 2-round Four-Axis Veto Audit).
