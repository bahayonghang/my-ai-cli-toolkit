# code-video

Multi-model, cross-platform programmatic video and product-motion creation skill (`1.0.0`) with deterministic stdlib Python guardrails, zero cloud API credentials, and transparent two-axis degradation.

## Value Proposition

Build reproducible 3D animations, 2D brushwork/explainer shorts, and clean software/web/codebase product motion videos purely from code across **macOS, Windows, and Linux**—adaptable to **GPT-6.3 Astra**, **Gemini 4 Neon**, **Claude Opus**, or any **generic** coding agent—while preventing silent static-image shortcuts, frame-timing drift, host-path privacy leaks, and multi-gigabyte scratch-disk blowups.

## Installation & Natural-Language Triggers

Install locally with the repository's live-link installer (`just install-projects`) or via `npx skills add` against this repository's `skills/docs-writing-publishing/code-video` package.

### Bilingual Trigger Examples
- **Chinese (`plan` / `build` / `prompt` / `review`)**:
  - “帮我规划一个 30 秒的 3D 物理粒子纯代码视频方案和分镜蓝图，目标平台 Windows，先不渲染。”
  - “在 macOS Apple Silicon 上用 C++ + Metal 做一段 20 秒程序化角色动效短片，先跑环境预检和蓝图校验。”
  - “把这份 Video Blueprint 编译成适合 Gemini 4 Neon 1M 上下文执行的纯代码视频任务书。”
  - “只读审计这段 Canvas 2D 视频代码和接触表，按五星/四星给我排序建议，不要自动重渲。”
- **English**:
  - "Plan a deterministic 2D ink-wash explainer video blueprint with a continuous Beat Sheet on Linux."
  - "Build a pure-code product motion demo for our CLI repository with a Contact Sheet Gate before final FFmpeg export."
  - "Compile a Claude Opus stage-gate prompt package for a Track 1 WebGL2 / Three.js short."
  - "Review this rendered video contact sheet only (read-only) and swap the BGM without re-rendering frames."

## Three Cross-Platform Tracks × Four Model Execution Profiles

| Track | Primary Backends (by OS) | Zero-Toolchain Fallback | Best For |
| --- | --- | --- | --- |
| **Track 1 (`track1_3d`)** | macOS arm64: `C++ + Metal`; Windows/Linux: `C++ + Vulkan / OpenGL / WebGPU` | `WebGL2 / Three.js` (Chromium/Playwright + FFmpeg) | 3D narrative shorts, physics/particles, math 3D, procedural IK characters + pose-preview page (rejects Blender as default) |
| **Track 2 (`track2_2d`)** | All OS: self-contained `HTML + Canvas 2D / SVG / Three.js` | Same (`window.seek(t)` + Headless Chromium + FFmpeg) | 2D illustration, brushwork/ink-wash, science explainers, infographics, light 3D+2D overlays |
| **Track 3 (`track3_product`)** | `ui_reconstruct` (`pure_code`) or `scripted_capture` (`hybrid` with `declared_assets`) | Same (clean `1600x1000` / `1920x1080` stage + FFmpeg) | Software launches, web UI walkthroughs, local HTML prototypes, open-source codebase demos |

| Profile | Target Base Model | Core Strategy & Guardrails |
| --- | --- | --- |
| **`astra`** | GPT-6.3 Astra | 1–2 autonomous persistent rounds, upfront wall-clock/token cost notice, hard disk ceiling (31 GB lesson), explicit `AGENTS.md` external-tool shortcut firewall |
| **`neon`** | Gemini 4 Neon | Single-pass 1M context ingestion (codebase + blueprint + references), native multimodal 6–12 frame Contact Sheet self-audit, strict `seek(t)` stateless lock |
| **`opus`** | Claude Opus | Five explicit stage gates converging in 2–3 rounds (`Beat Sheet -> validate -> audit -> Contact Sheet targeted fix -> final render`), analytical easing/layout craft |
| **`generic`** | General Coding Agents | Conservative per-stage checkpoints with full preflight discipline and zero vendor assumptions |

## Local Toolchain Prerequisites

- **CLI guardrails**: Python 3.10+ (stdlib only — zero third-party packages). If absent, `code-video` degrades transparently to `no_python_exec` (`manual checklist only`).
- **Rendering**:
  - Track 1 native: C++ compiler (`clang++` / `g++` / `cl`) + Metal (`xcrun` on macOS) or Vulkan/OpenGL/WebGPU SDK + `ffmpeg`/`ffprobe`.
  - Track 1 fallback (`WebGL2 / Three.js`), Track 2, Track 3: Headless Chromium or Playwright + `ffmpeg`/`ffprobe`.
  - If **all** applicable render paths (primary **and** declared track fallback) lack minimum tools, `code-video` triggers `no_local_render_toolchain` upfront and delivers a validated **Video Blueprint** + compiled prompt package.

## Four-Mode Output Contracts

Mode selection always precedes independent two-axis capability probing:

1. **`plan`** (`references/modes/plan.md`): Strictly read-only. Outputs track/backend recommendation, **Video Blueprint** + gapless **Beat Sheet**, disk/time budget, and risks; writes zero files and runs zero renders.
2. **`build`** (`references/modes/build.md`): Strict 8-stage order (`doctor` -> **Video Blueprint** -> `validate` [stop before coding on failure] -> deterministic code -> `audit` -> **Contact Sheet Gate** -> decoupled audio mux -> `plan-cleanup`).
3. **`prompt`** (`references/modes/prompt.md`): Compiles a validated **Video Blueprint** into a self-contained model-tailored brief + 5-star/4-star second-round iteration template; zero rendering.
4. **`review`** (`references/modes/review.md`): Strictly read-only by default across three input combinations (source-only, video/contact-sheet-only, or both), disclosing uninspected axes as `missing evidence` and stopping after prioritized 5-star/4-star findings. Post-approval visual repair caps at 2 rounds; BGM/narration swap remuxes audio only (`-c:v copy`).

## Deterministic Stdlib CLI & Two-Axis Degradation

Replace `<skill-dir>` with the loaded skill directory. On Windows PowerShell, set `$env:PYTHONUTF8 = '1'` before running Python (`python` or `py -3`), and use `--output <path>` instead of PowerShell `>` redirection.

```bash
python "<skill-dir>/scripts/code_video_cli.py" doctor --track track1_3d --json
python "<skill-dir>/scripts/code_video_cli.py" validate blueprint.json --project-root . --json
python "<skill-dir>/scripts/code_video_cli.py" validate - --project-root . --json
python "<skill-dir>/scripts/code_video_cli.py" compile blueprint.json --profile neon --project-root . --output compiled-brief.md
python "<skill-dir>/scripts/code_video_cli.py" audit scene.html --mode pure_code --json
python "<skill-dir>/scripts/code_video_cli.py" audit scene.html --mode hybrid --blueprint blueprint.json --json
python "<skill-dir>/scripts/code_video_cli.py" plan-cleanup blueprint.json --project-root . --json
```

Exit codes are strictly separated: `0` pass/ready/warning-only, `1` validation/audit/disk-block/unsafe-path failure, `2` CLI usage error, invalid JSON, missing `--blueprint` in `hybrid` mode, or `--output` targeting inside `scratch_dir`.

## Disk Cache Thresholds & Three-Layer Privacy Defense

- **Tiered disk preflight (`doctor`)**:
  - 2D / product demo: `< 5 GB` free emits a warning.
  - 3D or `--persistent-multi-round`: `< 20 GB` free emits a warning; `< 10 GB` free blocks (`exit 1`)—directly informed by the `31 GB` multi-round cache blowup observation (`source` / ASR).
  - `plan-cleanup` inventories declared `scratch_dir` strictly read-only and requires explicit user confirmation before moving files to OS Trash.
- **Three-layer privacy defense**:
  1. Static `audit` CLI catches hardcoded host user-home absolute paths and secret/token literals in code or capture scripts.
  2. Track 3 pre-capture clean-stage checklist disables OS desktop notifications (Do Not Disturb), hides browser chrome, and isolates demo windows.
  3. **Contact Sheet Gate** visually verifies sampled frames before final high-resolution export.

## Troubleshooting

- **`validate` rejects `metal` on Windows/Linux**: Switch `backend` to `vulkan`, `opengl`, `webgpu`, or zero-toolchain `webgl2_threejs`.
- **`audit --mode hybrid` exits `2`**: `hybrid` mode is fail-closed and requires `--blueprint <path>` containing `declared_assets`; unlisted assets still exit `1`.
- **`audit` flags `requestAnimationFrame` or CSS `transition`**: Wrap preview loops inside `if (!IS_RENDER) { ... }` and scope UI hover transitions strictly to `.preview-controls`.
- **`plan-cleanup` rejects `scratch_dir` or `--output`**: Ensure `scratch_dir` is a relative subdirectory inside `--project-root` (no `..`, no root, no symlinks/junctions) and pass an `--output` path outside `scratch_dir`.
- **Host lacks Python (`no_python_exec`)**: Follow the explicit `manual checklist only` hand-off and run the printed local CLI commands on a workstation with Python 3.

## Honest Evidence Boundary (`missing evidence`)

- **Historical empirical notes (`source` / `未验证`)**: Case metrics such as 64s HD `C++ + Metal` `< 3 min`, `Three.js` `1h43m` vs `C++ + Metal` `1h25m`, quadruped IK pose-preview workflow, and `31 GB` multi-round cache growth originate from YouTube channel `NiceKate AI` (`https://www.youtube.com/watch?v=0WK0ApniB3o`, `2026-12-14`, `source` / ASR transcript observation); exact on-screen prompt frames and timing slides remain `未验证`.
- **Explicit `missing evidence`**:
  - Controlled same-topic render speed and visual quality benchmarks across **Astra vs Neon vs Opus vs generic**: `missing evidence`.
  - Blinded human aesthetic evaluation of generated videos: `missing evidence`.
  - Live multi-host LLM routing accuracy beyond lexical smoke tests (`reports/trigger-eval.json`): `missing evidence`.
  - Live host-agent zero-write tool traces for `plan` and default `review` modes: `missing evidence`.
