# Mode Playbook: `build` (End-to-End Deterministic Programmatic Video)

Execute every stage in strict sequence—never skip preflight or blueprint validation before writing rendering code.

## Strict Stage Sequence

1. **Stage 1 — `doctor` Environment & Tiered Disk Preflight**:
   - Run `python "<skill-dir>/scripts/code_video_cli.py" doctor --track <track> [--persistent-multi-round] --json`.
   - Enforce tiered disk rules: 2D/demo `< 5 GB` warns; 3D or persistent multi-round `< 20 GB` warns and `< 10 GB` blocks (`exit 1` — stop and ask user to free disk space before proceeding).
   - Evaluate toolchain on two independent axes:
     - **Python CLI axis**: if Python is absent (`no_python_exec`), explicitly disclose `manual checklist only`, run through the manual verification checklist, and include reproducible local CLI commands without faking automated pass.
     - **Local render toolchain axis**: evaluate the track's primary backend first and declared fallback backend next (for example, Track 1 without a C++ compiler still runs cleanly on `WebGL2 / Three.js` when Chromium/Playwright + FFmpeg are ready). Only when **all** applicable render paths lack minimum tools, trigger `no_local_render_toolchain` upfront and degrade cleanly to delivering a validated **Video Blueprint** + model-tailored prompt package.
2. **Stage 2 — Video Blueprint Finalization**:
   - Lock track, `target_os`, `backend`, **Model Execution Profile**, `asset_mode` (`pure_code` default; `hybrid` only with user-approved `declared_assets`), resolution, `fps`, continuous **Beat Sheet**, decoupled zero-credential `audio`, and safe relative `scratch_dir`.
3. **Stage 3 — `validate` Blueprint Gate (Stop Before Coding on Failure)**:
   - Run `python "<skill-dir>/scripts/code_video_cli.py" validate blueprint.json --project-root . --json`.
   - If validation exits non-zero, fix the blueprint and re-validate; **do not write scene code against an invalid blueprint**. (Under `no_python_exec`, verify every blueprint field via the manual checklist.)
4. **Stage 4 — Deterministic Rendering Implementation**:
   - Load the matching track manual (`references/tracks/*.md`) and **Model Execution Profile** (`references/profiles/*.md`).
   - Implement clean code honoring **Pure-Code Contract** and **Deterministic Seek Contract** (`window.seek(t)` or deterministic `render_frame(t)`, seeded PRNG, pre-baked stateful simulations, `?render` hiding `.preview-controls`, zero external CDN/font fetches).
   - For procedural characters (`character_rig: true`), also emit the standalone slow-motion/pose-switching preview page.
5. **Stage 5 — `audit` Static Preflight**:
   - Run `python "<skill-dir>/scripts/code_video_cli.py" audit <source> --mode <asset_mode> [--blueprint blueprint.json] --json`.
   - Fix all determinism, **Pure-Code Contract**, and source-privacy violations until `audit` exits `0`.
6. **Stage 6 — Contact Sheet Gate (Low-Cost Visual QA)**:
   - Render 6–12 sampled key frames into a single contact-sheet grid inside `scratch_dir` (see `references/contact-sheet-and-audio.md`).
   - Inspect proportions, typography, beat pacing, pure-code fidelity, and clean-stage privacy (plus pose-preview page for characters). Cap visual repair iterations at **at most 2 rounds** after contact-sheet feedback.
7. **Stage 7 — Decoupled Audio Mux & Final High-Res Export**:
   - Render the full frame sequence cleanly into `scratch_dir` (or pipe directly to FFmpeg) and mux decoupled audio (`-c:v copy` for audio swaps, zero cloud API keys).
8. **Stage 8 — `plan-cleanup` Read-Only Scratch Inventory**:
   - After final delivery confirmation, run `python "<skill-dir>/scripts/code_video_cli.py" plan-cleanup blueprint.json --project-root . --json`.
   - Present file count and total size to the user and move `scratch_dir` to OS Trash **only after explicit user confirmation**—never delete silently.
