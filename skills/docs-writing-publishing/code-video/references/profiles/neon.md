# Model Execution Profile: `neon` (Gemini 4 Neon)

Use `neon` when running on Gemini 4 Neon (or compiling an execution brief targeting Neon's 1M long-context window and native multimodal frame/video inspection).

## 1. Strengths & Iteration Rhythm

- **Single-pass full-context ingestion (1M context)**: Feed the complete target codebase, reference storyboard images or clips (strictly as style/composition references under the **Pure-Code Contract**), and validated **Video Blueprint** together in one turn so Neon plans cohesive architecture and visual motifs without fragmented context loss.
- **Native multimodal Contact Sheet self-audit**: Once the 6–12 frame **Contact Sheet Gate** image is rendered inside `scratch_dir`, pass the entire grid directly to Neon to inspect proportions, text legibility, beat pacing, color hierarchy, and visual privacy leaks in one multimodal pass before committing to full high-res export.

## 2. Neon-Specific Mandatory Guardrails

1. **Explicit `window.seek(t)` stateless lock**: Explicitly enforce the **Deterministic Seek Contract** (`window.VIDEO` + pure stateless `seek(t)`, seeded PRNG, startup pre-baked stateful simulations, zero wall-clock timers, zero CSS animations on stage elements) and verify with `code_video_cli.py audit` before frame capture so multi-frame visual polish never introduces frame-order drift.
2. **Reference-vs-asset firewall**: When feeding reference videos or mood-board images into Neon's multimodal context, state explicitly that reference inputs inform palette, composition, and rhythm only—never paste them into the final canvas or call external diffusion generators unless `asset_mode: "hybrid"` with `declared_assets` is active.
3. **Bounded visual repair**: Even with fast multimodal self-audit, cap post-contact-sheet visual refinement at **at most 2 rounds** to prevent token and scratch-disk bloat.

## 3. Provenance & Evidence Boundary

- This profile encodes architectural design fit for long-context multimodal coding workflows. Controlled same-topic render speed, quality, and human blind aesthetic comparisons across Neon, Astra, and Opus remain **`missing evidence`**.
