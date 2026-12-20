---
name: code-video
description: >
  Create deterministic, code-driven 3D animations, 2D explainers, and
  software/web/repo product motion videos across macOS, Windows, and Linux for
  multiple frontier models (GPT-6.3 Astra, Gemini 4 Neon, Claude Opus, generic)
  in four modes: plan, build, prompt, and review. Use for 纯代码视频, 代码做视频,
  程序化视频, 产品演示视频, 动效短片, C++ Metal, Vulkan, WebGL2, Three.js,
  Canvas 2D, Video Blueprint, Beat Sheet, seek(t) 确定性渲染, Contact Sheet
  抽帧验收, or 跨基模视频提示词. Enforces Pure-Code Contract, decoupled
  zero-credential audio, tiered disk preflight, and transparent two-axis
  degradation. Excludes Typst slides (touying), offline interactive HTML
  reports or dashboards (html-artifact), numeric data charts (academic-figure),
  academic diagram prompts (academic-diagram-prompt), and pure text-to-video
  diffusion generators (Sora, Veo, Kling).
category: docs-writing-publishing
tags:
  - programmatic-video
  - motion-graphics
  - code-video
  - multi-model
  - cross-platform
  - deterministic-rendering
  - product-demo
version: 1.0.0
allowed-tools: Read, Write, Edit, Glob, Grep, Bash
---

# Code Video

Create deterministic, programmatic 3D animations, 2D/brushwork explainers, and software/web/codebase product motion videos across macOS, Windows, and Linux—layered with **Model Execution Profiles** (`astra`, `neon`, `opus`, `generic`) over one immutable pure-code core.

> Replace `<skill-dir>` with this skill's loaded directory. Never use an unexpanded environment variable or bare relative `scripts/...` paths. On Windows PowerShell, set `$env:PYTHONUTF8 = '1'` before running Python (`python` or `py -3`), and always pass `--output <path>` instead of PowerShell `>` redirection.

## 1. Mode Selection (Precedes Capability Probing)

Choose exactly one entry mode **before** probing host capabilities or touching the filesystem:

| User intent | Mode | Playbook | Side-effect boundary |
| --- | --- | --- | --- |
| Pick track/backend, draft **Video Blueprint** + continuous **Beat Sheet**, estimate disk/time budget | **plan** | `references/modes/plan.md` | **Strictly read-only**: zero writes, zero rendering; stop after delivering plan |
| Build a code-driven video project end to end (from preflight to MP4 and cleanup plan) | **build** | `references/modes/build.md` | Strict order: `doctor` -> **Video Blueprint** -> `validate` (stop before coding on failure) -> deterministic code -> `audit` -> **Contact Sheet Gate** -> mux -> `plan-cleanup` |
| Compile a model-tailored execution brief and iteration template for Astra, Neon, Opus, or generic coding agents | **prompt** | `references/modes/prompt.md` | Compiles prompt package from a validated **Video Blueprint**; zero rendering |
| Audit existing rendering code, draft video, or contact sheet and prioritize 5-star/4-star fixes | **review** | `references/modes/review.md` | **Read-only by default**: report prioritized critique + `missing evidence` and stop; mutate only explicitly approved fixes (max 2 visual repair rounds) or audio-only remuxing |

**Precedence rule**: Mode selection always runs before capability probing. Never trigger rendering in `plan` or `prompt`, and never silently write or re-render during default `review`.

## 2. Independent Two-Axis Capability Probing

After selecting the mode, probe two axes independently:

1. **Python CLI execution axis**:
   - **Python available**: run `<skill-dir>/scripts/code_video_cli.py` (`doctor`, `validate`, `plan-cleanup`, plus upcoming `audit` and `compile`).
   - **No Python execution (`no_python_exec`)**: degrade explicitly to `manual checklist only`—deliver a manual verification checklist (track/OS match, gapless **Beat Sheet**, **Pure-Code Contract**, **Deterministic Seek Contract**, **Contact Sheet Gate**, disk space) plus exact local CLI commands. Never claim automated preflight passed.
2. **Local render toolchain axis**:
   - Evaluate the minimum toolchain for the chosen track and target OS. Check the primary backend first; if missing, evaluate the track's declared fallback backend next (for example, Track 1 without a C++ compiler still succeeds on `WebGL2 / Three.js` when Chromium/Playwright + FFmpeg are ready).
   - **All applicable render paths unavailable (`no_local_render_toolchain`)**: state the missing tools before coding and degrade cleanly to delivering a validated **Video Blueprint** and model-tailored prompt package.

## 3. Core Contracts & Compact CLI Workflow

Every run upholds six domain invariants (`GLOSSARY.md` & ADR-0009):
- **Video Blueprint**: validated JSON contract (`track`, `target_os`, `backend`, `profile`, `asset_mode`, `declared_assets`, positive integer `resolution` and `fps`, `duration_seconds`, decoupled `audio`, safe relative `scratch_dir`, and `beat_sheet`).
- **Beat Sheet**: ordered, gapless, non-overlapping timed beats summing exactly to `duration_seconds`; each beat specifies non-empty `visual_focus` and `camera_motion`, with `on_screen_copy: null` for no text and `sound_cue: "none"` or `null` for silent beats.
- **Pure-Code Contract**: defaults to `pure_code` (references inform layout/palette only; no silent static-image pasting or unauthorized image/video model calls); `hybrid` requires explicit `declared_assets` allowlisting.
- **Deterministic Seek Contract**: every frame is a pure function of time `t` (`seek(t)`) with seeded randomness and pre-baked stateful simulations.
- **Model Execution Profile**: `astra`, `neon`, `opus`, or `generic` iteration pacing layered over shared invariants.
- **Contact Sheet Gate**: inspect a 6–12 frame grid (plus interactive slow-motion pose preview for procedural characters) before full high-res rendering.
- **Tiered disk & cleanup hygiene**: 2D/demo `< 5 GB` warns; 3D or persistent multi-round `< 20 GB` warns and `< 10 GB` blocks (`doctor` exit `1`). Always inspect `scratch_dir` read-only with `plan-cleanup` and require user confirmation before moving scratch files to Trash.

```bash
# Windows PowerShell: $env:PYTHONUTF8 = '1' (or substitute `py -3` for `python`)
python "<skill-dir>/scripts/code_video_cli.py" doctor --track track1_3d --json
python "<skill-dir>/scripts/code_video_cli.py" validate blueprint.json --project-root . --json
python "<skill-dir>/scripts/code_video_cli.py" validate - --project-root . --json
python "<skill-dir>/scripts/code_video_cli.py" compile blueprint.json --profile neon --project-root . --output compiled-brief.md
python "<skill-dir>/scripts/code_video_cli.py" audit scene.html --mode pure_code --json
python "<skill-dir>/scripts/code_video_cli.py" audit scene.html --mode hybrid --blueprint blueprint.json --json
python "<skill-dir>/scripts/code_video_cli.py" plan-cleanup blueprint.json --project-root . --json
```

## 4. Cross-Platform Track & Model Profile Routing

Load only the track manual and **Model Execution Profile** matching the current run:

| Track | Scope | Reference |
| --- | --- | --- |
| **Track 1 (`track1_3d`)** | 3D narrative animation, physics/particles, procedural characters (`C++ + Metal` on macOS arm64; `Vulkan/OpenGL/WebGPU` on Windows/Linux; `WebGL2 / Three.js` fallback; IK pose-preview page) | `references/tracks/track-1-3d-native-and-webgl.md` |
| **Track 2 (`track2_2d`)** | 2D illustration, brushwork, explainers, infographics (`HTML + Canvas 2D / SVG / Three.js` + `window.seek(t)` + Headless Chromium + FFmpeg) | `references/tracks/track-2-2d-canvas-svg-seek.md` |
| **Track 3 (`track3_product`)** | Software, web, local HTML & codebase product demos (`ui_reconstruct` pure-code UI & `scripted_capture` real-app capture + 3-layer privacy defense) | `references/tracks/track-3-product-motion-demo.md` |

| Profile | Target Base Model | Reference |
| --- | --- | --- |
| **astra** | GPT-6.3 Astra (persistent 1–2 round rhythm, cost/disk ceiling, `AGENTS.md` shortcut firewall) | `references/profiles/astra.md` |
| **neon** | Gemini 4 Neon (1M full-context ingestion, multimodal Contact Sheet self-audit, `seek(t)` lock) | `references/profiles/neon.md` |
| **opus** | Claude Opus (explicit stage gates, 2–3 round convergence, analytical easing/layout) | `references/profiles/opus.md` |
| **generic** | General coding agents (conservative checkpointed pipeline, zero vendor lock-in) | `references/profiles/generic.md` |

## 5. Route Elsewhere

| Request | Route to |
| --- | --- |
| Typst slide decks (`.typ`, `#slide`, `#pause`, handout/article decks) | **touying** (`skills/docs-writing-publishing/touying`) |
| Offline interactive HTML reports, explainers, or dashboards (no video export) | **html-artifact** (`skills/development-workflows/html-artifact`) |
| Experimental or statistical data plots (`matplotlib`, `seaborn`, `plotly`) | **academic-figure** (`skills/academic-research-tools/academic-figure`) |
| Static academic architecture/method figure prompts for image generators | **academic-diagram-prompt** (`skills/academic-research-tools/academic-diagram-prompt`) |
| Pure text-to-video diffusion prompting or cloud API pipelines (Sora, Veo, Kling, Grok Video) | Outside this skill |

## 6. Resources

- **Overview, CLI examples & troubleshooting**: `README.md`
- **Mode playbooks (load on demand)**: `references/modes/plan.md`, `references/modes/build.md`, `references/modes/prompt.md`, `references/modes/review.md`
- **Track manuals (load on demand)**: `references/tracks/track-1-3d-native-and-webgl.md`, `references/tracks/track-2-2d-canvas-svg-seek.md`, `references/tracks/track-3-product-motion-demo.md`
- **Model Execution Profiles**: `references/profiles/astra.md`, `references/profiles/neon.md`, `references/profiles/opus.md`, `references/profiles/generic.md`
- **Contact Sheet Gate & decoupled zero-credential audio**: `references/contact-sheet-and-audio.md`
- **Neutral interface & degradation contract**: `agents/interface.yaml`
- **Deterministic stdlib CLI**: `scripts/code_video_cli.py`
- **Evals**: `evals/evals.json`, `evals/trigger_cases.json`
- **Library evidence reports**: `reports/prior-art-research.md`, `reports/skill-ir.json`, `reports/trigger-eval.json`, `reports/creation-handoff.md`
