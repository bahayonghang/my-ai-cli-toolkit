---
status: accepted
---

# 0004: 4px Tokenized Gestalt Spacing, Non-Breaking Validation, and DA9 Ownership

`design-atlas` must operationalize a global **4px Spacing Scale**, **Gestalt Spacing Hierarchy**, and pre-polish **Spacing-First Triage** without breaking its 205 existing catalog **Design Language Entries**, its `theme:*` material invariance, or its `slop_check.mjs` exit-code contract. We lock three architectural boundaries for `design-atlas 0.14.0`:

- **Cross-cutting reference & `theme:*` material invariance**: The **4px Spacing Scale**, **Gestalt Spacing Hierarchy**, and **Spacing-First Triage** live in a single on-demand reference (`references/spacing-gestalt.md`) rather than a new standalone skill or a new catalog `style:*` / `theme:*` entry. The reference also provides a canonical default `--space-*` fallback ladder for the 50 hallmark `theme:*` **Design Language Entries**, closing their existing `Known Gaps` without mutating any catalog `theme:*` file.
- **Non-breaking `validate` warnings & single-owner CLI split**: `design_catalog.py validate` (`design_doc.py`) remains the sole owner of deterministic **Design Contract** checks, adding two `WARN` rules: `spacing-off-grid` (flagging numeric `px`/`rem` spacing values `> 2px` that are not integer multiples of `4px`, exempting `0`, `1px`, `2px`, and non-numeric metadata such as `sourceScale`, and downgrading or exempting pre-existing upstream catalog brand scales—covering the 14 upstream `brand:*` entries with `> 2px` non-4px values—so all 205 existing catalog `apply` outputs stay at `0 ERROR` under default `validate`) and `spacing-hierarchy-inversion` (flagging non-monotonic scale ladders or semantic relational ordering). Both stay `WARN` (exit `0`) by default and escalate to `ERROR` (exit `1`) under `--strict`.
- **Judged `DA9` gate & zero-breakage `slop_check.mjs`**: Register `DA9` (`tier: 'reflex'`, `class: 'J'`) in `references/anti-slop.md` and `scripts/slop_check.mjs` (`TIERS` and `CLASSES` parity only, with no mechanical detector) to audit rendered and restyled **Gestalt Spacing Hierarchy**, nested containment proportions, and wrapper-box overuse. Existing owners remain unchanged (`DA4` for concentric nested radii; Gates `3`, `4`, and `9` for record attachment, nested cards, and uniform section separators), and `slop_check.mjs` exit codes (`0` / `1` / `2`) and existing fixtures stay 100% backward-compatible.

## Considered Options

1. **Make off-4px spacing a default `ERROR` in `validate`**: would break 14 existing upstream `brand:*` catalog entries (such as Apple `17px` and Meta `10px`) and fail legitimate declared legacy brand scales.
2. **Add a mechanical CSS spacing detector inside `slop_check.mjs`**: would introduce a high false-positive surface across borders, `calc()`, media queries, and component micro-adjustments while blurring contract-validation ownership with `design_catalog.py validate`.
3. **Ship a separate standalone spacing skill or a new catalog `style:*` entry**: would fragment spacing discipline instead of applying uniformly across all 205 catalog entries, `init`, `restyle`, and `audit` workflows.

## Consequences

- Project-level **Design Contracts** gain deterministic 4px-grid and monotonic-hierarchy validation (`WARN` by default, `--strict` blocking) with zero third-party dependencies and zero regressions across all 205 existing catalog entries.
- The 50 hallmark `theme:*` entries gain an explicit default 4px Gestalt spacing fallback while remaining pure material definitions untouched on disk.
- Rendered UI audits and restyles gain an explicit **Spacing-First Triage** workflow and a Reflex-waivable `DA9` judged gate without altering `slop_check.mjs` exit-code semantics.
