# Prior Art Research & Clean-Room Synthesis (`code-video` 1.0.0)

- **Audit Date**: `2026-12-20`
- **Method**: Read-only upstream source review + clean-room distillation of public empirical programmatic video case studies.
- **Rating Evidence Policy**: External marketplace ratings were not verified across independent user reviews (`rating evidence unavailable`). `skills.sh` install counts and GitHub repository star counts measure different surfaces and are reported strictly in separate columns as observed on `2026-12-20`.

## 1. Upstream Skill Prior Art Ledger (`2026-12-20`, Read-Only Source Audit)

| Candidate Skill / Repo | License | `skills.sh` Installs (`2026-12-20`) | GitHub Stars (`2026-12-20`) | Ratings | Key Takeaways & Rejection Boundary |
| --- | --- | --- | --- | --- | --- |
| `heygen-com/hyperframes@hyperframes` | Apache-2.0 | 2M | 110,843 | `rating evidence unavailable` | Keep/Adapt paused-timeline deterministic rendering (no wall-clock timers or unseeded randomness), upfront `doctor` FFmpeg/FFprobe checks, blueprint-before-code workflow, safe zones, and decoupled audio. Reject telemetry beacons, mandatory desktop app binding, and paid media coupling. |
| `remotion-dev/skills@remotion-best-practices` | No explicit SPDX | 1.1M | 9,849 | `rating evidence unavailable` | Keep protection of user manual edits outside agent sessions and preview confirmation before expensive high-res renders. Reject heavy React/Node Remotion scaffolding as the default runtime. |
| `Barty-Bart/motion-graphics@explainer-default` | NOASSERTION | 5.2K | 1,882 | `rating evidence unavailable` | Keep/Adapt self-contained single-page `window.seek(t)`, startup pre-baked stateful simulations, `?render` preview-control hiding, analytical easing and damped-spring primitives, product demo "one focus per screen / no fabricated metrics", and deterministic Web Audio synthesis. Reject single light-SaaS aesthetic lock-in. |
| `getopenscreen/openscreen@openscreen-demo` | MIT | 2.4K | 9,749 | `rating evidence unavailable` | Keep/Adapt lean Beat Sheet framing, 12-frame Contact Sheet Gate visual QA, and clean-stage zero-privacy-leak rules. Reject mandatory desktop app installation and dedicated MCP server coupling. |

## 2. Empirical Programmatic Video Case Studies (Clean-Room Distillation)

- **Public Primary Evidence Anchor**: YouTube channel `NiceKate AI`, video `https://www.youtube.com/watch?v=0WK0ApniB3o` (published `2026-12-14`).
- **Evidence Grade (`GLOSSARY.md` Evidence Anchor)**:
  - **`source` (ASR transcript & chapter metadata observation)**: 11 historical programmatic video builds spanning 5 `C++ + Metal` projects (including a 64-second HD render finishing in `< 3 min`, a quadruped procedural IK/skinning/gait project paired with a slow-motion pose-preview page, and a multi-round persistent run accumulating `31 GB` of unpruned temp cache), 3 `JS Canvas 2D / Three.js` projects (including a same-topic comparison observing `Three.js` `1h43m` vs `C++ + Metal` `1h25m`), and 3 product motion demos (including a codebase feature demo under `18 min`).
  - **`未验证` boundary**: Exact on-screen prompt screenshots, technical slide decks, and itemized timing breakdown tables inside the video frames cannot be verified frame-by-frame from ASR transcripts alone and remain marked **`未验证`**. None of these observations are presented as locally reproduced `run` benchmarks of `code-video`. Unverified third-party voice service names from ASR are intentionally omitted.

## 3. Keep / Adapt / Reject / Invent Ledger

- **Keep**:
  - Stateless paused-timeline determinism (**Deterministic Seek Contract**: `window.seek(t)` / pure `render_frame(t)`, seeded PRNG, pre-baked simulations).
  - Pre-coding blueprint & environment doctor gates, 6–12 frame **Contact Sheet Gate**, procedural character pose-preview page, and clean-stage product demo honesty ("one focus per screen", zero fabricated metrics).
  - Decoupled audio architecture enabling audio-only FFmpeg remuxing (`-c:v copy`) without video re-rendering.
- **Adapt**:
  - Upgrade single-OS `C++ + Metal` heuristics into a three-track cross-platform architecture covering macOS Apple Silicon (`Metal`), Windows/Linux (`Vulkan / OpenGL / WebGPU`), and zero-toolchain `WebGL2 / Three.js` fallback.
  - Adapt the pure-code anti-shortcut principle into a fail-closed **Pure-Code Contract** (`pure_code` default + opt-in `hybrid` with blueprint `declared_assets` allowlist and static CLI enforcement).
  - Adapt multi-round cache lessons (`31 GB`) into tiered disk thresholds (`< 5 GB` 2D/demo warn; `< 20 GB` warn / `< 10 GB` block for 3D or persistent multi-round) and read-only `plan-cleanup` with Trash confirmation.
- **Reject**:
  - Single-model lock-in (Astra-only) and single-OS lock-in (macOS Metal-only).
  - Heavy default runtime dependencies (Blender, Remotion, HyperFrames desktop/telemetry, OpenScreen MCP) and cloud API keys / credentialed TTS or music SDKs.
  - Pure text-to-video diffusion generation pipelines (Sora, Veo, Kling, Grok Video) and silent destructive cache deletion.
- **Invent (Original Contributions)**:
  - Unified immutable core + four **Model Execution Profiles** (`astra`, `neon`, `opus`, `generic`) matching long-horizon persistence, 1M multimodal context inspection, stage-gate convergence, and conservative checkpointing.
  - Mode-first routing (`plan`, `build`, `prompt`, `review` with read-only defaults and 3-input `missing evidence` transparency) paired with independent two-axis capability probing (`no_python_exec` -> `manual checklist only`; `no_local_render_toolchain` evaluated only after track fallback backends).
  - Zero-dependency Python stdlib CLI (`doctor`, `validate`, `compile`, `audit`, `plan-cleanup`) with strict `0`/`1`/`2` exit codes, UTF-8 LF `--output`, BOM `-` stdin zero-temp-file support, cross-platform symlink/Windows junction escape protection, and syntax-context-aware preview allowlists.

## 4. Explicit `missing evidence` Boundaries

1. Controlled same-topic render timing and quality comparisons across Astra, Neon, Opus, and generic profiles: **`missing evidence`**.
2. Blinded human aesthetic evaluation of output videos: **`missing evidence`**.
3. Live cross-host LLM routing accuracy beyond lexical smoke evaluation: **`missing evidence`**.
4. Live host-agent tool-call zero-write traces during `plan` and default `review`: **`missing evidence`**.
