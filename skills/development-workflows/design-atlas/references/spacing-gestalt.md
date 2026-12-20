# 4px Spacing Scale & Gestalt Spacing Hierarchy

Use this on-demand reference when authoring spacing tokens in `DESIGN.md`, resolving `theme:*` `--space-*` gaps, composing nested containers, or triaging a UI that feels cramped, floaty, or visually off before tuning colours, shadows, or micro-motion.

> All CLI examples below use `<skill-dir>` as a placeholder for the literal skill directory announced when `design-atlas` loads. On Windows, substitute `py -3` if `python` is unavailable.

## 1. 4px Spacing Scale & Micro-Exceptions

Build project spacing ladders on integer multiples of `4px` (`0.25rem` at a `16px` root font size) so rhythm stays predictable across components and viewports:

| Step | `px` | `rem` (@ `16px`) | Typical structural use |
| --- | --- | --- | --- |
| `0` | `0` | `0rem` | Flush reset, zero collapse |
| `1` | `4px` | `0.25rem` | Tight icon-to-label gap, compact badge inset |
| `2` | `8px` | `0.5rem` | Label-to-input gap, dense inline controls |
| `3` | `12px` | `0.75rem` | Compact card inner stack, list row vertical gap |
| `4` | `16px` | `1rem` | Default control/card padding, standard grid gutter |
| `5` | `20px` | `1.25rem` | Medium panel inset when `16px` feels tight and `24px` feels loose |
| `6` | `24px` | `1.5rem` | Roomy card inset, compact sibling-group separation |
| `8` | `32px` | `2rem` | Sibling-group gap, desktop grid gutter |
| `10` | `40px` | `2.5rem` | Sub-section break, toolbar-to-workspace offset |
| `12` | `48px` | `3rem` | Compact section break, mobile band spacing |
| `16` | `64px` | `4rem` | Standard desktop section separation (extend on `4px` steps such as `80px` / `96px` for editorial bands) |

### Micro-exceptions & legacy brand scales

- **Allowed micro-exceptions**: `0` (flush reset), `1px` (hairline borders, rules, crisp dividers), and `2px` (optical nudges for icon-to-label alignment or dense chip tweaks). Values `> 2px` must snap to multiples of `4px`.
- **Respect declared brand scales**: Upstream catalog `brand:*` entries with declared legacy scales (such as Apple `17px` or Meta `10px`) stay intact when applied verbatim. Do not rewrite an upstream brand's declared spacing values just to force 4px compliance; apply the **4px Spacing Scale** to new contracts, custom token layers, and restyles.

### Contract validation rules

`python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>" [--strict]` (use `py -3` on Windows when `python` is unavailable) checks two spacing rules on `DESIGN.md`:

- `spacing-off-grid`: flags numeric `px`/`rem` spacing tokens `> 2px` that are not integer multiples of `4px` (exempting `0`, `1px`, `2px`, non-numeric metadata such as `sourceScale`, and declared upstream catalog brand scales).
- `spacing-hierarchy-inversion`: flags non-monotonic scale ladders or inverted semantic relational ordering.

Both rules emit `WARN` (exit `0`) under default `validate` and escalate to `ERROR` (exit `1`) under `validate --strict`.

## 2. Two-Layer Tokenization

Separate the raw **4px Spacing Scale** (primitive layer) from relational intent (semantic layer). Component and layout stylesheets must consume semantic spacing tokens only — never scatter raw magic `px` values through business CSS.

| Semantic role | Primitive range | Relational intent |
| --- | --- | --- |
| `tight` | `4px` | Elements bound as one atomic unit (icon + label, inline status + text, compact pill padding) |
| `related` | `8px`–`12px` | Closely coupled peers inside one record (label + input, heading + helper line, stacked meta rows) |
| `inset` | `16px`–`24px` | Internal breathing room of a container (card, panel, form block, dialog body) |
| `group` | `24px`–`32px` | Separation between sibling containers or peer clusters (adjacent cards, form fieldsets, sidebar groups) |
| `section` | `48px`–`64px`+ | Macro rhythm between distinct page bands or major task zones |

Single `:root` token-layer example:

```css
:root {
  /* Layer 1: Primitive 4px Spacing Scale */
  --space-0: 0;
  --space-1: 4px;
  --space-2: 8px;
  --space-3: 12px;
  --space-4: 16px;
  --space-5: 20px;
  --space-6: 24px;
  --space-8: 32px;
  --space-10: 40px;
  --space-12: 48px;
  --space-16: 64px;

  /* Layer 2: Semantic relational roles */
  --space-tight: var(--space-1);
  --space-related: var(--space-2);
  --space-inset: var(--space-4);
  --space-group: var(--space-6);
  --space-section: var(--space-16);
}
```

## 3. Gestalt Spacing Hierarchy & Nested Containment Invariants

Treat whitespace as logical structure rather than leftover emptiness. Enforce four invariants across desktop (`1440px`) and narrow (`390px` / `320px`) viewports:

1. **Proximity monotonicity**: `intra-group < sibling-group < section`. Keep clear perceptual step-ups (typically `1.5x`–`2x` between adjacent tiers) so every label, metadata line, and action visibly belongs to its own record rather than floating midway between neighbours.
2. **Nested containment invariant**: `inner-gap <= container-padding < outer-gap`. Inside any card, dialog, toolbar, or panel, the gap between internal elements (`inner-gap`) must not exceed the container's own internal padding (`container-padding`), and the container's padding must stay strictly smaller than the gap separating that container from external siblings (`outer-gap`).
3. **Common region restraint (fewer boxes, more whitespace)**: Prefer proximity, alignment, and typographic contrast to group related content before adding borders, tinted cards, or wrapper boxes. Re-wrapping flat spacing inside extra borders adds visual noise and risks violating Gate `4` (no cards nested inside cards) in [anti-slop.md](anti-slop.md).
4. **Concentric radii, similarity, and alignment continuity**:
   - Concentric nested corner radii remain owned exclusively by `DA4` in [anti-slop.md](anti-slop.md): use `inner-radius = outer-radius - gap` whenever `DESIGN.md` does not name an explicit inner radius.
   - Peer items meant for scanning or comparison keep consistent alignment edges and internal rhythm while binding each record's metadata and actions tightly to its title — aligning with Gate `3` (record attachment) and Gate `9` (varied section separators instead of one uniform gap everywhere) in [anti-slop.md](anti-slop.md).

## 4. Default 4px Fallback for Hallmark `theme:*` Materials

Catalog `theme:*` entries obey **`theme:*` material invariance**: never edit or mutate any file under `assets/catalog/themes/`. Each `theme:*` entry remains a pure material definition whose `Known Gaps` notes undefined `--space-*` variables.

When implementing a `theme:*` entry, paste this default 4px fallback block into the project's single `:root` token layer (alongside the theme's `:root` block) to satisfy all seven `--space-*` variables referenced across the 50 hallmark themes while preserving the **Gestalt Spacing Hierarchy**:

| Fallback token | Value | Semantic alignment |
| --- | --- | --- |
| `--space-3xs` | `2px` | Micro-exception optical nudge |
| `--space-2xs` | `4px` | `tight` |
| `--space-xs` | `8px` | `related` (compact) |
| `--space-sm` | `12px` | `related` (comfortable) |
| `--space-md` | `16px` | `inset` (default) |
| `--space-lg` | `24px` | `inset` (roomy) / `group` (compact) |
| `--space-xl` | `32px` | `group` (default) |
| `--space-2xl` *(optional)* | `48px` | `section` (compact / mobile) |
| `--space-section` *(optional)* | `64px` | `section` (desktop) |

```css
:root {
  /* Default 4px fallback for hallmark theme:* materials (project token layer only) */
  --space-3xs: 2px;
  --space-2xs: 4px;
  --space-xs: 8px;
  --space-sm: 12px;
  --space-md: 16px;
  --space-lg: 24px;
  --space-xl: 32px;
  --space-2xl: 48px;
  --space-section: 64px;

  /* Optional semantic aliases */
  --space-tight: var(--space-2xs);
  --space-related: var(--space-xs);
  --space-inset: var(--space-md);
  --space-group: var(--space-lg);
}
```

## 5. 4-Step Spacing-First Triage

Whenever a page or component looks subtly off, crowded, or unstructured, run this 4-step **Spacing-First Triage** **before** adjusting colours, shadows, blur, or selecting recipes from [craft-polish.md](craft-polish.md):

1. **Snap to 4px tokens**: Audit paddings, margins, and gaps; replace arbitrary off-grid `px` values (`> 2px`, outside declared legacy brand scales) with the **4px Spacing Scale** semantic tokens.
2. **Audit proximity ratios**: Check every title, metadata row, label/input pair, and action group for `intra-group < sibling-group < section` at desktop (`1440px`) and mobile (`390px` / `320px`) widths.
3. **Verify nested containment**: Measure every card, panel, dialog, and toolbar against `inner-gap <= container-padding < outer-gap`, and verify nested corners follow `DA4` (`inner-radius = outer-radius - gap`).
4. **Strip redundant wrapper boxes**: Remove borders, dividers, or wrapper cards that were added to compensate for flat spacing; let whitespace and alignment carry the common region first.

Only after all four steps hold should you reach for colour, surface depth, or [craft-polish.md](craft-polish.md) micro-interaction adjustments.

## 6. Ownership Boundaries & Sources

### Ownership boundaries

- `python "<skill-dir>/scripts/design_catalog.py" validate` (`py -3` on Windows): sole owner of deterministic `DESIGN.md` contract checks (`spacing-off-grid`, `spacing-hierarchy-inversion`, `--check-drift`, `--strict`).
- [anti-slop.md](anti-slop.md): sole owner of anti-slop gate IDs, tiers, waivers, and judged checklist items — including `DA4` (concentric nested radii `inner-radius = outer-radius - gap`), Gate `3` (record attachment and metadata grouping), Gate `4` (no nested cards), and Gate `9` (varied section separators). This file introduces no new gate IDs or exit codes.
- [craft-polish.md](craft-polish.md): sole owner of selective feedback, overlay, mixed-script reading, streaming, and surface micro-polish — entered only after **Spacing-First Triage** confirms spacing structure is sound.
- [information-hierarchy.md](information-hierarchy.md): owns **Surface Tier** (`canvas` → `card` → `inset`, where `inset` tonal separation is used only when whitespace alone cannot carry grouping), **Focal Budget**, **Metric Context**, and **Explanation Chain**, while this file remains the sole owner of the **4px Spacing Scale**, **Gestalt Spacing Hierarchy**, and **Spacing-First Triage**.
- [sidebar-architecture.md](sidebar-architecture.md): owns four-zone **Workbench Sidebar Anatomy**, sparse-sidebar spacing step-ups, **Badge-Count Decoupling**, and translucent sidebar layering, building on this file's **4px Spacing Scale** and **Gestalt Spacing Hierarchy**.
- [design-md-format.md](design-md-format.md) and [design-modules.md](design-modules.md): own `DESIGN.md` format rules, `theme:*` material invariance, and the 1+5 Companion Module system.

### Sources & evidence limits

- **Clean-room acknowledgments**: Conceptual synthesis inspired by `@Kubai087` (枯白) and `@MichaelFilipiuk` (Michael Filipiuk) on Gestalt proximity, nested containment spacing, and spacing-first diagnosis, plus dual-catalog ecosystem precedents `wshobson/agents@visual-design-foundations`, `pbakaus/impeccable`, and `julianoczkowski/designer-skills@design-tokens`. Zero external prose or code was copied.
- **Evidence boundary (`missing evidence`)**: Static contract validation (`spacing-off-grid`, `spacing-hierarchy-inversion`) checks declared tokens in `DESIGN.md` only. It does not inspect live computed DOM gaps, rendered box geometry, or visual perception; any spacing or polish improvement claimed without actual rendered viewport inspection remains `missing evidence` until verified on the running UI.
