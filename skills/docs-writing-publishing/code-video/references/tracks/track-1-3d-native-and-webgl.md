# Track 1: High-Performance 3D, Physics Particles & Procedural Characters

Use Track 1 for 3D narrative animation, physics or particle simulations, mathematical 3D visualizations, and articulated or quadruped character motion where pure-code procedural geometry and GPU frame speed matter.

## 1. Cross-Platform Backend Matrix

Select the backend from `target_os` and `doctor` output—never hardcode macOS-only `Metal` on Windows or Linux:

| Target OS / Arch | Primary Native Backend | Zero-Toolchain Fallback | Notes |
| --- | --- | --- | --- |
| macOS Apple Silicon (`arm64`) | `C++ + Metal` (`metal`) | `WebGL2 / Three.js` (`webgl2_threejs`) | Fastest native headless frame render on Apple Silicon unified memory |
| Windows (`x86_64` / `arm64`) | `C++ + Vulkan / OpenGL / WebGPU` (`vulkan`, `opengl`, `webgpu`) | `WebGL2 / Three.js` (`webgl2_threejs`) | Prefer `vulkan` or `webgpu` for compute particles; `opengl` for minimal setup |
| Linux (`x86_64` / `arm64`) | `C++ + Vulkan / OpenGL / WebGPU` (`vulkan`, `opengl`, `webgpu`) | `WebGL2 / Three.js` (`webgl2_threejs`) | Headless EGL / Vulkan offscreen swapchain, piped directly to FFmpeg |

**Fallback precedence**: When `doctor` reports missing C++ compiler or native GPU SDK on any OS, evaluate `WebGL2 / Three.js` (Chromium/Playwright + FFmpeg) first before triggering `no_local_render_toolchain`.

## 2. Rejecting Blender as Default Renderer

- **Default policy (ADR-0009)**: Do **not** select Blender as the default renderer for programmatic 3D videos. Procedural C++/GPU or WebGL2 pipelines render orders of magnitude faster, iterate cleanly in code diffs, and avoid heavy GUI/scene-file disk overhead.
- **Narrow exception**: Only touch Blender when the user already supplies a pre-existing `.blend` rig or sculpted mesh they explicitly require to preserve; even then, prefer baking geometry/animation cleanly rather than authoring a fresh procedural short inside Blender Python.

## 3. Deterministic 3D Frame Contract

- Every frame index `frame_idx` maps deterministically to `t = frame_idx / fps` (or pure `render_frame(t)`).
- **Forbid wall-clock and unseeded randomness**: Never drive camera, particles, or shaders with `std::chrono::steady_clock::now()`, `system_clock::now()`, `std::rand()`, or `std::random_device`. Use fixed-seed PRNG (`std::mt19937 rng(SEED)` or hash-based GPU noise keyed on integer IDs).
- **Pre-bake stateful physics**: Run Verlet/fluid/particle stepping deterministically with fixed `dt = 1.0 / fps` from `t = 0` before sampling or exporting random contact-sheet frames, so random frame seeks match sequential full renders byte-for-byte.
- **Pipe frames directly to FFmpeg**: Prefer streaming raw RGBA frames over a pipe to `ffmpeg` (or writing tightly scoped frames into the blueprint's `scratch_dir`) instead of leaving uncompressed frame sequences across multiple retries.

## 4. Procedural Character Animation & Pose-Preview Page

For quadrupeds, humanoids, or articulated mechanical rigs:
1. **Procedural rig architecture**: Build explicit hierarchical joints with analytic or FABRIK **IK** (inverse kinematics), smooth **skeletal skinning** (linear blend skinning or capsule metaballs), and a deterministic **gait controller** driven purely by phase `phi(t)` (stance/swing foot contact curves, spine pitch/roll coupling, secondary tail/ear lag).
2. **Mandatory standalone interactive pose-preview page**: Before committing to a full high-resolution 3D render, emit a lightweight local HTML/WebGL pose-preview page allowing the human reviewer to:
   - scrub time `t` or toggle slow-motion playback (`0.1x`, `0.25x`, `0.5x`, `1.0x`),
   - switch canonical poses/gaits (idle, walk, trot, turn, hero pose), and
   - inspect limb proportions, foot sliding, prop attachment, and silhouettes from orbiting angles.
3. Combine the pose-preview check with the 6–12 frame **Contact Sheet Gate** before full final export.

## 5. Disk Budget & Cache Hygiene

- Track 1 enforces the heavy disk tier in `doctor`: `< 20 GB` free triggers a **warning**; `< 10 GB` free triggers a **block** (`exit 1`).
- Keep all intermediate builds, raw frames, and contact sheets strictly inside the blueprint's validated relative `scratch_dir`.
- After delivering the verified MP4, run `plan-cleanup` (read-only) and obtain explicit user approval before moving `scratch_dir` to OS Trash.

## 6. Empirical Case Notes & Evidence Anchor

The operational heuristics above were distilled clean-room from historical programmatic video builds with explicit provenance boundaries (`GLOSSARY.md` **Evidence Anchor**):

- **Primary public anchor**: YouTube channel `NiceKate AI`, video `https://www.youtube.com/watch?v=0WK0ApniB3o` (published `2026-12-14`), grade **`source`** (derived from public metadata, chapter timestamps, and full ASR transcript observation).
- **Historical observations (`source`, not locally reproduced `run` benchmarks)**:
  - A 64-second HD 3D animation built on `C++ + Metal` rendered in `< 3 minutes` of render execution time.
  - A same-topic comparison observed `Three.js` taking `1h43m` end-to-end versus `C++ + Metal` taking `1h25m`.
  - Complex quadruped character motion benefited decisively from procedural IK + skeletal skinning + gait control paired with an interactive pose-preview webpage.
  - Multi-round persistent iterations without scratch-directory pruning accumulated **`31 GB`** of temporary cache files—directly motivating the `< 20 GB` warn / `< 10 GB` block thresholds and `plan-cleanup` workflow.
- **Boundary (`未验证`)**: Exact on-screen prompt text, slide tables, and itemized timing screenshots inside the video frames cannot be verified frame-by-frame from ASR transcripts alone and remain graded **`未验证`**. Never present these historical observations as locally reproduced `run` benchmarks of `code-video`.
