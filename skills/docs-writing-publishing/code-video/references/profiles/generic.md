# Model Execution Profile: `generic` (General Coding Agents)

Use `generic` for any other frontier or local coding agent model (or multi-vendor teams) where no vendor-specific context window or persistent-mode assumption should be made.

## 1. Strengths & Iteration Rhythm

- **Conservative checkpointed pipeline**: Never assume 1M context ingestion or autonomous multi-hour persistent loops. Advance one verified checkpoint at a time so every failure surfaces cheaply before expensive rendering.
- **Checkpoint ladder**:
  1. `doctor` preflight (confirm OS backend, fallback viability, and tiered disk space).
  2. **Video Blueprint** + gapless **Beat Sheet** confirmation + `validate` exit `0`.
  3. Minimal vertical slice (single beat or low-res draft) + `audit` exit `0`.
  4. Full scene implementation + `audit` exit `0`.
  5. **Contact Sheet Gate** (6–12 frames) review + at most 2 targeted visual repair rounds.
  6. Final high-res render, decoupled audio mux, and `plan-cleanup` inventory.

## 2. Generic Mandatory Guardrails

1. **Zero vendor lock-in**: Enforce the exact same core invariants (**Video Blueprint**, **Beat Sheet**, **Pure-Code Contract**, **Deterministic Seek Contract**, **Contact Sheet Gate**, tiered disk hygiene) without assuming proprietary model flags or cloud APIs.
2. **Explicit preflight gating**: When Python is absent (`no_python_exec`), follow the `manual checklist only` protocol explicitly instead of skipping verification.

## 3. Provenance & Evidence Boundary

- This profile provides a conservative, vendor-neutral baseline. Quantitative performance comparisons between `generic` and named profiles (`astra`, `neon`, `opus`) remain **`missing evidence`**.
