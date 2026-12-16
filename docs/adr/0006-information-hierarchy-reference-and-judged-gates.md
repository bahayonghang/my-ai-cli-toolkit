---
status: accepted
---

# 0006: Information Hierarchy Lives in a Reference and Judged Gates, Not in Mechanical Scans or New Catalog Entries

`design-atlas 0.16.0` adds B-end information-hierarchy guidance (**Surface Tier**, **Focal Budget**, **Metric Context**, **Explanation Chain**, row templates, and the reference-faint / current-solid chart rule) distilled from twelve cross-industry workbench mockups. We lock three boundaries:

- **Single on-demand reference**: The guidance lives in one on-demand reference under `references/`, with one- or two-line pointers from existing references. No new catalog `scene:*`, `style:*`, or `theme:*` entry is added, and all 205 catalog files, including `scene:bi`, stay byte-for-byte unchanged. The root entry points BI and workbench builds to the reference.
- **Judged `DA10` and `DA11` only**: Register `DA10` (**Focal Budget**) and `DA11` (**Metric Context**) as `Reflex` / `J` gates in `references/anti-slop.md` and as `TIERS` / `CLASSES` parity entries in `scripts/slop_check.mjs`, with no mechanical detector. Existing owners stay unchanged: Gate `3` (record attachment and metric-tile merging), Gate `4` (nested cards), `2a` and `29` (gradients and glow), `F4` (filled-button count), `DA3` (type-size count), `DA4` (concentric radii), and `DA9` (spacing). `DA11` defers to `46a`: a missing baseline becomes a marked slot, never an invented figure.
- **No radius validation rule**: Radius ladders stay as reference guidance. Most catalog `rounded` keys are semantic roles (`control`, `sheet`, `pill`), so an ordered-ladder `validate` rule would cover few contracts.

## Considered Options

1. **Add `scene:workbench` to the catalog**: would duplicate most of `scene:bi`, change the published entry count, and make hierarchy rules apply only when that entry is picked instead of to every product view.
2. **Mechanically detect saturation or focal count in `slop_check.mjs`**: computed colour and focal intent depend on rendered layout and business meaning, so a static scan would have a high false-positive rate.
3. **Add `radius-hierarchy-inversion` to `validate`**: rejected for low coverage (see above); it can be revisited if ordered radius ladders become common.

## Consequences

- Builds, restyles, and audits gain an explicit hierarchy pass after **Spacing-First Triage** and before colour, shadow, or polish tweaks.
- Audits gain two Reflex-waivable judged items without changing `slop_check.mjs` exit-code semantics or existing fixtures.
- Mockup-specific styling (presentation frames, a specific accent pair, stickers, gradient marketing buttons) is recorded as Never Copy, so one designer's style does not become a rule.
