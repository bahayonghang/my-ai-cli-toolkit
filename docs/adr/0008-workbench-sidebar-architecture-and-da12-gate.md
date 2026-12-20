---
status: accepted
---

# 0008: Workbench Sidebar Architecture Lives in One On-Demand Reference and Judged Gate DA12

`design-atlas 0.17.0` adds cross-stack workbench sidebar and translucent navigation rail guidance (**Workbench Sidebar Anatomy**, **Ballast Widget**, **Badge-Count Decoupling**, **Translucent Rail Wash**, three glass regimes, five translucent failure fixes, and unified degradation precedence) distilled clean-room from desktop and vertical-tool observations. We lock four architectural boundaries:

- **Single on-demand reference without catalog expansion**: All workbench sidebar and translucent rail rules live in one on-demand reference (`references/sidebar-architecture.md`), linked by 1–2 line pointers from eight sibling references (`desktop-shell-settings.md`, `desktop-materials.md`, `information-hierarchy.md`, `spacing-gestalt.md`, `design-system-core.md`, `implementation.md`, `restyle.md`, `review-prompt.md`). No new catalog entry (such as `style:glass-sidebar`) is added.
- **Judged-only `DA12` gate (`Reflex` / `J`) with zero mechanical detector**: Register `DA12` (sidebar structure and translucent rail readability) as a `Reflex` / `J` gate in `references/anti-slop.md` (gate table and judged checklist) and as `TIERS` / `CLASSES` parity entries in `scripts/slop_check.mjs`, adding zero mechanical detectors (keeping `IMPLEMENTED` at `33` mechanical gates and preserving `0` / `1` / `2` exit codes) and adding no sidebar layout rule to `design_catalog.py validate`. Existing gate owners (`4`, `40`, `46a`, `49a`, `64`, `67`, `DA4`, `DA8`, `DA9`, `DA10`, `F4`) remain unchanged.
- **Byte-level invariance of the offline catalog (`205` visible / `206` total)**: Zero additions and zero deletions across the offline catalog (`205` visible entries plus superseded `style:riso` = `206` total). `assets/catalog/index.json`, every catalog entry file (`brands/`, `styles/`, `themes/`, `scenes/`, `first-party/`), and all first-party overlay files (`overlays/dedup.json`, `overlays/routing.json`, `overlays/palettes.json`) remain byte-for-byte identical to the `0.16.0` release baseline.
- **Single-designer generalization threshold & Gate `64`/`67` non-conflict**: Following the `qiaomu-meta` generalization threshold for concept mockups created by one designer, only cross-domain structural mechanisms become default rules, domain-specific conventions remain opt-in patterns, and exhibition habits—explicitly including `10–11px` uppercase wide-tracked monospace section headers that conflict with Gates `64` and `67`—are classified as **Never Copy** (permitted only when explicitly declared in a project's `DESIGN.md` per `anti-slop.md` section 4).

## Considered Options

1. **Add a new `style:glass-sidebar` catalog entry**: rejected because it would change the published `205` / `206` catalog count, duplicate material rules already owned by `style:native-glass` and `style:airy-glass`, and limit sidebar discipline to one catalog entry instead of every desktop and Web workbench.
2. **Add mechanical sidebar or `backdrop-filter` alpha detectors to `slop_check.mjs`**: rejected because effective rail contrast, composited wallpaper luminance, scrolling ownership, and whether a view is a read-only workbench with zero primary actions depend on rendered layout and task context; static CSS scanning would produce high false positives and alter exit-code expectations.
3. **Adopt `10–11px` uppercase wide-tracked monospace sidebar headers as the default**: rejected because it directly collides with `design-atlas` Gates `64` and `67` and reflects one designer's exhibition habit rather than a cross-domain accessibility or ergonomic rule.

## Consequences

- Desktop and Web builds, restyles, and audits gain a single authoritative sidebar and translucent rail reference without expanding root prompt weight or mutating any of the 206 catalog entries.
- Audits gain one Reflex-waivable judged gate (`DA12`) covering sidebar structure, badge-count decoupling, sparse-rail anti-fabrication, and translucent rail readability while keeping `IMPLEMENTED` at `33` and `slop_check.mjs` exit codes (`0` / `1` / `2`) untouched.
- Floating-island geometry is decoupled from platform rendering engines (macOS 26+ `NSGlassEffectView` vs. opt-in **HyperGlass**), and translucent degradation precedence stays aligned with `desktop-materials.md` and `ADR-0005`.
