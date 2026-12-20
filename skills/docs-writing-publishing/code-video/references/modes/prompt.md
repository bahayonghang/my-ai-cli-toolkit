# Mode Playbook: `prompt` (Cross-Model Execution Brief Compilation)

Use `prompt` when the user wants a self-contained, model-tailored execution brief and second-round iteration template to run inside an external web chat, CLI, or another frontier model (GPT-6.3 Astra, Gemini 4 Neon, Claude Opus, or generic coding agents). Zero local video rendering occurs in this mode.

## Workflow

1. **Draft & Validate the Video Blueprint**:
   - Ensure the blueprint locks `track`, `target_os`, `backend`, `profile`, `asset_mode` (`pure_code` or allowlisted `hybrid`), `resolution`, `fps`, `duration_seconds`, continuous **Beat Sheet**, decoupled zero-credential `audio`, and safe relative `scratch_dir`.
   - When Python is available, validate via `validate` (`exit 0`). Under `no_python_exec`, explicitly mark the delivery `manual checklist only` with manual blueprint checks and the reproducible local `validate` / `compile` commands.
2. **Compile via Deterministic CLI**:
   ```bash
   # Windows PowerShell: $env:PYTHONUTF8 = '1' (or use `py -3`)
   python "<skill-dir>/scripts/code_video_cli.py" compile blueprint.json --profile <astra|neon|opus|generic> --project-root . --output compiled-brief.md
   ```
   - Supports `-` stdin (with optional UTF-8 BOM) for zero-temp-file chat workflows and `--json` for structured consumers.
   - Verify the compiled brief passes `audit` cleanly when bound to the matching `--mode` (and `--blueprint` for `hybrid`).
3. **Transparent Degradation Hand-Off**:
   - `prompt` is also the clean fallback deliverable whenever `build` encounters `no_local_render_toolchain` (after checking both primary and declared track fallback backends such as Track 1 `WebGL2 / Three.js`).
4. **Deliver Package**:
   - Return the compiled execution brief, profile-specific guardrails, **Contact Sheet Gate** rubric, 5-star/4-star second-round iteration prompt template, and decoupled audio-only remux command.
