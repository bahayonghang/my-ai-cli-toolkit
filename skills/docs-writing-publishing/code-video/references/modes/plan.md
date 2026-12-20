# Mode Playbook: `plan` (Strictly Read-Only Architecture & Storyboard)

`plan` is **strictly read-only**: perform zero file writes, zero code generation on disk, and zero rendering. Stop immediately after delivering the plan.

## Workflow

1. **Classify Track & Cross-Platform Backend**:
   - **Track 1 (`track1_3d`)**: macOS Apple Silicon → `metal`; Windows / Linux → `vulkan` / `opengl` / `webgpu` (zero-toolchain fallback `webgl2_threejs`). Reject Blender as default.
   - **Track 2 (`track2_2d`)**: `canvas2d_svg` or `webgl2_threejs` single-page deterministic HTML.
   - **Track 3 (`track3_product`)**: `ui_reconstruct` (`pure_code`) or `scripted_capture` (`hybrid` with explicit `declared_assets`).
2. **Select Model Execution Profile**: Match the user's target model (`astra`, `neon`, `opus`, or `generic`) and cite its iteration rhythm without claiming unmeasured cross-model benchmarks.
3. **Draft a Valid Video Blueprint & Gapless Beat Sheet**:
   - Positive integer `resolution` and `fps`, positive `duration_seconds`, decoupled zero-credential `audio`, safe relative `scratch_dir`, and continuous non-overlapping **Beat Sheet** summing cleanly to `duration_seconds` (use `on_screen_copy: null` for no text and `sound_cue: "none"` or `null` for silent beats).
   - If Python CLI is available, optionally verify the drafted JSON over `-` stdin (`validate - --project-root . --json`) with zero temp files. Under `no_python_exec`, provide the `manual checklist only` verification items and local command.
4. **Estimate Budgets & Risks**:
   - State tiered disk requirements (`< 5 GB` 2D/demo warn; `< 20 GB` warn / `< 10 GB` block for 3D or persistent multi-round runs).
   - Call out **Pure-Code Contract** boundaries, **Contact Sheet Gate** checkpoint, and Track 3 privacy layers when relevant.
5. **Stop**: Do not create project files or invoke renderers until the user switches explicitly to `build` or `prompt`.
