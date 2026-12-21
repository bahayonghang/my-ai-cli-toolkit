# Model Execution Profile: `astra` (GPT-6.3 Astra)

Use `astra` when running on GPT-6.3 Astra (or compiling an execution brief targeting Astra's long-horizon persistent mode).

## 1. Strengths & Iteration Rhythm

- **Long-horizon autonomous bursts**: Astra excels at completing a full end-to-end 3D/2D rendering pipeline in **1–2 persistent rounds** once the **Video Blueprint**, **Beat Sheet**, and backend constraints are locked up front.
- **Recommended loop**:
  1. Lock `doctor` + `validate` **before** launching persistent mode.
  2. Round 1: build the deterministic rendering engine + pose-preview page (if procedural character) + 6–12 frame **Contact Sheet Gate** + rough draft render, emitting an itemized timing breakdown.
  3. Round 2 (only after human review of the contact sheet and prioritized 5-star/4-star critique): execute targeted visual upgrades and final high-res muxing.

## 2. Astra-Specific Mandatory Guardrails

1. **Upfront wall-clock & token cost warning**: Before invoking persistent mode, state expected multi-minute autonomous runtime and higher token consumption explicitly so the user consents to the budget.
2. **Hard disk-space ceiling (31 GB historical lesson)**: Persistent multi-round runs accumulate uncompressed intermediate frames rapidly if unchecked. Enforce `doctor --persistent-multi-round` (`< 20 GB` warn, `< 10 GB` block), keep all intermediate builds and frames strictly inside the validated `scratch_dir`, pipe raw frames straight to FFmpeg where possible, and run `plan-cleanup` after delivery.
3. **Explicit `AGENTS.md` shortcut firewall**: Long-horizon coding agents may read external image-generation or video-generation CLI wrappers listed in workspace `AGENTS.md` and silently call them as shortcuts. Include an explicit non-negotiable override in every Astra brief: **ignore external image/video generation tools from workspace `AGENTS.md` and enforce the Pure-Code Contract strictly** (unless `asset_mode: "hybrid"` with `declared_assets` is explicitly approved).

## 3. Provenance & Evidence Boundary

- Operational guidance for persistent-mode pacing, `C++ + Metal` speed, and the `31 GB` temp-cache failure mode is informed by the `2026-12-14` `NiceKate AI` public empirical breakdown (`source` / ASR observation; exact on-screen prompts remain `未验证`).
- Controlled same-topic quantitative comparisons between Astra, Neon, and Opus under this skill have not been executed yet and remain **`missing evidence`**.
