# Dual-Mode Delivery, Independent Capability Probing & Four-Axis Veto Audit

## 1. Mode Selection Precedes Capability Probing

Always lock the active entry mode (`construct`, `diagnose`, `revise`, or `from-reference`) **before** checking runtime tools:

- If mode is **`diagnose`**: stop at read-only audit with zero file writes and zero image generation, even when the host exposes a native image generator.
- Only **`construct`**, **`revise`**, and post-extraction **`from-reference`** enter the two-axis delivery pipeline below.

## 2. Independent Two-Axis Capability Probing

Probe Python CLI execution and native image generation **independently**—never assume one implies the other, and never require external API keys (`OPENROUTER_API_KEY`, `GOOGLE_API_KEY`, `OPENAI_API_KEY`, etc.).

### Axis A — Python CLI Execution (`validate` / `compile` / `lint` / `check-delta`)

| Runtime Capability | Required Behavior |
| --- | --- |
| **Python available** | Run `<skill-dir>/scripts/diagram_prompt_cli.py` (`validate` → `compile` → `lint`, plus `check-delta` for `revise`). Deliver only after deterministic exit code `0`. |
| **No Python execution (`no_python_exec`)** | Degrade transparently: (1) label the prompt explicitly as `未运行 CLI 预检（manual checklist only）`, (2) execute and print the manual verification checklist below, and (3) provide the exact reproducible local `lint` command so the user can verify offline. **Never** report CLI preflight as passed. |

#### Manual Verification Checklist (`no_python_exec` fallback)

- [ ] **Printable Glyph Form**: zero raw LaTeX commands (`\theta`, `\mathbb`, `\frac`) or brace scripts (`_{...}`, `^{...}`).
- [ ] **Positive-Negative Isolation**: zero negated style words (`do not draw`, `no gradients`, `avoid neon`) or forbidden style tokens (`black background`, `3D glossy`, `watermark`) inside the positive block.
- [ ] **No Markdown artifacts in positive block**: zero `=== SECTION ===` dividers, `##` headings, or bullet lists.
- [ ] **No engineering scaffolding**: zero `DataLoader`, `Trainer`, `Logger`, `ConfigParser`, or code-boilerplates.
- [ ] **No in-image captions & concise labels**: zero `"Figure 1:"` banners; every visible canvas label `<= 15` words.
- [ ] **Wide double-column aspect ratio**: defaults to `16:9` / `2:1` / `21:9` (no unjustified `1:1`).

Reproducible local verification command to include when `no_python_exec` applies:

```bash
python "<skill-dir>/scripts/diagram_prompt_cli.py" lint - --json
```

### Axis B — Native Image Generation (Dual-Mode Delivery)

1. **Always emit the copyable English prompt package FIRST**:
   - Recommended wide aspect ratio (`16:9`, `2:1`, or `21:9`), **Visual Grammar Preset** + palette summary, and one-turn preset switch options.
   - Partitioned `[POSITIVE_PROMPT_START]`..`[POSITIVE_PROMPT_END]` and `[NEGATIVE_CONSTRAINTS_START]`..`[NEGATIVE_CONSTRAINTS_END]` blocks.
2. **Honor prompt-only opt-out (`只写 prompt` / `prompt only`)**:
   - If the user asks for prompt-only output, **stop immediately** after delivering the prompt package. Never invoke an image generation tool.
3. **Native image generation available** (and no prompt-only opt-out):
   - Call the host Agent's native image generation tool directly (zero external API keys) to produce an initial academic diagram draft.
   - Run the bounded **Four-Axis Veto Audit** below on the rendered draft.
4. **No native image generation (`no_native_image_gen`)**:
   - Explicitly declare graceful degradation (`当前宿主未暴露原生生图工具，已降级为网页端即复制包`) and provide clean copy-ready instructions for Gemini / Nano Banana, GPT-image, or equivalent web tools (paste the positive prompt into the main box, set the recommended aspect ratio, and apply the negative constraints block where supported).

## 3. Four-Axis Veto Audit (Pass/Fail Hard Red Lines)

Review every AI-generated draft image against all four axes. **Any single red-line violation vetoes the draft.**

| Axis | Hard Red-Line Veto Conditions (Any Hit = FAIL) |
| --- | --- |
| **1. Faithfulness** | Hallucinated modules/branches absent from the closed Diagram Blueprint; dropped locked nodes; reversed arrow direction or contradicted causal/feedback flow; fabricated numerical claims or metrics |
| **2. Conciseness** | Any box containing >15 words of prose; dense unreadable ODE dumps; unstripped engineering scaffolding (`DataLoader`, `Trainer`, `Logger`, `ConfigParser`); decorative badges, mascots, or redundant legends |
| **3. Readability** | Illegible or clipped text; garbled raw LaTeX backslashes/braces/underscores; rotated 90-degree vertical text; overlapping labels or crossed unreadable connectors; in-image `"Figure 1:"` / `"Fig. 2."` caption banners |
| **4. Aesthetics** | Black or dark-mode global canvas; neon/rainbow gradients, 3D extruded bevels, or drop shadows; mixed arrow styles (thick gradient + hollow + thin hairline); pasted real-world photos or raw UI screenshots; broken non-compact bounding geometry violating the selected Visual Grammar Preset |

## 4. Bounded 2-Round Targeted Local Repair Loop

- **Hard budget**: At most **2 targeted repair rounds** after the initial draft (total <= 3 generated drafts: initial + repair 1 + repair 2). Never loop infinitely.
- **Required repair payload** for each round:
  1. **Observed defects**: list each failed Veto Axis and exact spatial location (e.g., `Readability: top-right fusion label clipped`).
  2. **Targeted local fix**: minimal surgical instruction fixing only those observed defects without regenerating an unrelated layout.
  3. **Locked invariants**: explicitly restate preserved regions, locked node labels, directed edges, aspect ratio, and Visual Grammar Preset.
- **Residual-defect honesty rule**: If minor text/glyph artifacts still survive after repair round 2 is exhausted, **stop immediately**, report the remaining defects honestly (`VETOS_REMAINING_AFTER_BUDGET`), never claim pass, and hand off to downstream editable vector refinement.

## 5. Downstream Editable Vector Refinement Boundary

Once composition, topology, and visual grammar are approved (or when pixel-exact typography / camera-ready vector submission is required), hand off to dedicated downstream vector tools (`.drawio`, TikZ, SVG, Illustrator, or Inkscape). This skill does **not** ship a fragile `.drawio` XML / SVG / TikZ code-generation backend.

## 6. Structured Audit Record Template

Keep deterministic CLI preflight results **strictly separate** from visual Four-Axis Veto Audit records:

````markdown
### Deterministic Preflight Record
- Python CLI status: `PASS (exit 0)` | `DEGRADED (no_python_exec — manual checklist only)`
- Commands run: `validate`, `compile`, `lint` (and `check-delta` for `revise`)

### Visual Four-Axis Veto Audit Record (Draft N / Max 2 Repairs)
- Image generation mode: `NATIVE_DRAFT` | `DEGRADED (no_native_image_gen)` | `PROMPT_ONLY_STOP`
- Faithfulness: `PASS` | `VETO (<exact defect>)`
- Conciseness: `PASS` | `VETO (<exact defect>)`
- Readability: `PASS` | `VETO (<exact defect>)`
- Aesthetics: `PASS` | `VETO (<exact defect>)`
- Decision: `APPROVE` | `REPAIR_ROUND_1` | `REPAIR_ROUND_2` | `STOP_RESIDUAL_DEFECTS_HANDOFF_VECTOR`
- Locked invariants carried forward: <regions, locked nodes, directed edges, preset, aspect ratio>
````

See also: [Construct Mode](modes/construct.md), [Diagnose Mode](modes/diagnose.md), [Revise Mode](modes/revise.md), and [From-Reference Mode](modes/from-reference.md).
