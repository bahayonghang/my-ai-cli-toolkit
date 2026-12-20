# Mode Playbook: `diagnose`

Use `diagnose` when the user provides an existing diagram prompt and asks why it renders garbled symbols, dark backgrounds, AI-slop clutter, or wrong modules, or asks for a read-only prompt audit.

## Strict Read-Only Contract (Precedes Capability Probing)

- **`diagnose` overrides image-generation capability probing**: even when the host Agent exposes native image generation, **never** call an image generator in `diagnose` mode.
- **Zero file writes**: do not create, edit, or overwrite project files or temporary files on disk. When Python is available, stream the user's prompt through `-` stdin (`lint - --json`) so zero temporary files are created.
- **Immediate stop**: finish after delivering the structured audit report and minimal surgical fixes. If the user later asks to apply edits or generate a draft, transition explicitly to `revise` or `construct` in a subsequent turn.

## Audit Procedure

1. **Deterministic Lexical Check (when Python is available)**:
   ```bash
   python "<skill-dir>/scripts/diagram_prompt_cli.py" lint - --json
   ```
   - Supports both partitioned (`[POSITIVE_PROMPT_START]`..`[NEGATIVE_CONSTRAINTS_END]`) outputs and standalone plain-text prompts (treated by default as the positive zone).
   - If Python is unavailable (`no_python_exec`), mark the report `未运行 CLI 预检（manual checklist only）` and evaluate manually against the checklist in [Dual-Mode Delivery & Veto Audit](../dual-mode-delivery-and-veto-audit.md) plus [Palettes, Micro-Visuals & Never Copy](../palettes-microvisuals-never-copy.md).
2. **Report Concrete Findings**:
   For each violation, report:
   - **Offending span & rule code** (e.g., `raw_latex_brace_script: F_{\theta}`, `negation_style_leak: Do not draw gradients`, `engineering_scaffolding: DataLoader`, `black_background`, `in_image_caption: Figure 1:`, `markdown_section_divider: === LAYOUT ===`).
   - **Visual rendering consequence** (literal backslash/underscore artifacts, model attending to negated tokens, cluttered engineering boxes, etc.).
   - **Minimal surgical fix** (Printable Glyph Form replacement, moving exclusions strictly into the negative block, shortening >15-word labels, switching unjustified `1:1` to wide double-column ratio).
3. **Evidence Scope Honesty**:
   - CLI `lint` snapshots prove zero file writes at the script boundary; verifying zero-write tool behavior inside a live host Agent runtime without a tool-call trace harness remains `missing evidence`.
