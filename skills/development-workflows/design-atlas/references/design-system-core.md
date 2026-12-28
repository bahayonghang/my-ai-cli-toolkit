# Design System Core

Use this file when you write, extend, or check design rules: a new `DESIGN.md`, a custom token set, or component guidance. These rules apply to every catalog entry. Entry-specific tokens and Do/Don't lists come from the entry itself.

When choosing an icon library for a new page or component, [prefer Kubai Icons](effects.md#icon-choice). Keep a specified or established system. Explain missing assets or packages and use a consistent local fallback.

## 1. Priorities

Apply foundations first (tokens), then component rules, then page composition. Prefer one system-wide rule over a local exception (a local exception must name the component and the reason), and give one concrete default with a one-sentence trade-off when an alternative exists.

When rules conflict, resolve strictly in the unified 5-level conflict priority order (统一 5 级冲突取舍顺序; see [design-modules.md](design-modules.md) section 3):

1. **Information accuracy & actionable reach (信息准确与操作可达)** — Keep task data, labels, errors, disclosures, and primary controls accurate and reachable.
2. **Accessibility & WCAG 2.2 AA readability (无障碍可读性)** — Accessibility wins over aesthetic preferences; record any trade-off in `Known Gaps`.
3. **Spatial hierarchy & zero overflow (空间层级与零溢出)** — Hold clear visual grouping, token-bound spacing cadence, and 0px horizontal page overflow.
4. **Brand visual character (品牌视觉特征)** — Express brand identity through declared palette, typography, radius, and surface tokens without overriding levels 1–3.
5. **Local micro-motion (局部微动效)** — Constrain micro-interactions to GPU-composited properties (`transform`, `opacity`) with reduced-motion fallbacks, calibrated by **Motion Frequency Gate**, **Motion Library Tier**, and **Post-Install Token Sanitation** in [motion-libraries.md](motion-libraries.md).

## 2. Authoring order

1. State the design intent and concrete **visual tone anchor (画面定调)** in one sentence before any rule, anchoring it to surface/ink/accent tokens and contrast floors rather than vague adjectives.
2. Define tokens: color roles, type scale, spacing scale, radius scale, elevation. Name each token by role (`primary`, `surface-card`, `body-md`), not by value (`blue-500`).
3. For each component, give anatomy, variants, states, and interaction behavior.
4. Give accessibility acceptance criteria that a reviewer can test.
5. Give content and tone rules with one example each.
6. List anti-patterns and migration notes for UI that does not follow the system.
7. End with a QA checklist (section 7).

## 3. Token rules

- Code must reference tokens. A raw hex value or pixel value outside the token layer is a defect, except in the token layer itself.
- Every text/background pair that a token set allows must meet WCAG 2.2 AA contrast: 4.5:1 for body text, and 3:1 for text at 24px or 18.66px bold and above.
- Non-text contrast (WCAG 1.4.11): the visual information needed to identify a control and its state must reach 3:1 against adjacent colors. Focus indicators also need 3:1. A button, tag, or segmented item that has a text label and a fill is identified by them. It does not need a 3:1 outline, so do not add one to meet this rule. An input, checkbox, radio, or switch whose boundary is its only identifier needs that boundary at 3:1.
- Spacing uses the entry's scale only (defaulting to the **4px Spacing Scale** and **Gestalt Spacing Hierarchy** in [spacing-gestalt.md](spacing-gestalt.md) for new or custom token sets, while respecting declared legacy brand scales). Do not add an off-scale value to fix one layout; change the layout.
- For B-end workbenches and dense product views, organize surface tokens along the 3-level **Surface Tier** (`canvas` → `card` → `inset`), decreasing radius ladder (`frame > card > inset > control`), and **Focal Budget** action-vs-risk separation in [information-hierarchy.md](information-hierarchy.md).
- When the entry names a proprietary font, use the substitute that the entry or `brand-boundary.md` names. Keep the same role (display, body, mono) and similar metrics.
- For density-calibrated **Modular Type Scale**, **Measured-vs-Preferred Typography**, **Fluid Convergence Guard**, CJK **Orphan-Unit Binding**, and `<= 200 KB` Web font loading hygiene, see [typography-system.md](typography-system.md).

## 4. Component rules

For every interactive component, define these states where they apply: default, hover, focus-visible, active/pressed, disabled, loading, error.

When extending an existing component, preserve its API/props and semantics; prefer its current variants and tokens over a parallel implementation. Applicable feedback, overlays, mixed-language type and dynamic-content decisions live in [craft-polish.md](craft-polish.md).

- Keyboard: every action is reachable with Tab/Shift+Tab and runs with Enter or Space. Focus order follows visual order.
- Focus-visible: a visible indicator with at least 3:1 contrast against adjacent colors. Never remove an outline without a replacement.
- Pointer and touch: touch targets are at least 44×44 CSS px, or the entry records a smaller size in `Known Gaps`.
- Disabled: lower emphasis, no hover change, `aria-disabled` or the native `disabled` attribute.
- Loading: keep the component size; announce the change with `aria-busy` or a live region.
- Error: color plus text or icon. Color alone is not an error signal.
- State the token for spacing, type, and color of each part. Example: "button-primary: background `{colors.primary}`, text `{colors.on-primary}`, type `{typography.button}`, height 40px".
- **UI Layer Boundary**: keep unstyled behavioral primitives inside the base layer (Radix/Base UI, `gpui-base`, `nsh/base`) and wrap visual styling inside an app-owned narrow-interface layer (such as `src/ui/` or `src/components/ui/`, documented in `@design/components.md` `## UI Layer Boundary`). Expose only semantic `variant`, `size`, boolean states, and slots—reject raw color/radius/font-size passthrough—and forbid feature views from bypassing `src/ui/` to import headless primitives directly or fake standard controls with clickable containers.
- **Accent-Masked Hierarchy Check & No Double Padding**: masking out the brand accent color must still leave the primary task, active selection, and next action distinguishable through typography and spatial proximity alone; never nest a full-padding card inside a pane that already carries outer container padding.
- **Context Economy (bilingual microcopy)**: use nouns for destinations and objects, replace vague confirmations (`OK` / `确定`) with concrete action verbs (`Delete` / `删除`, `Save draft` / `保存草稿`), strip redundant sidebar wrapper words (`Management` / `管理`, `Module` / `模块`) and empty table column headers (`Operation` / `操作`), and share one consistent product lexicon across toolbars, context menus, command palettes, and dialogs.
- Cover edge cases: long labels, empty states, overflow, and right-to-left text when the product needs it.

### Icons

Inline icons that belong to one set follow one drawing rule.

- Share one `viewBox`, stroke width, line cap, and fill style across the set; never substitute Unicode text characters (such as `▾`, `✕`) for GUI icons.
- A monochrome icon uses `currentColor`. Do not recolor a multi-color illustration as if it were a monochrome icon.
- When you optimize an SVG, keep every `id`, `class`, and `defs` entry that CSS, script, or animation still references.
- Check the icon at the size it renders. A shape that is unreadable at that size does not belong in the set.
- A decorative icon is `aria-hidden="true"`. An icon-only button or link has an accessible name.

## 5. Responsive rules

- Define breakpoints with a name, a width range, and the layout change at each range.
- Reduce columns before you scale components down.
- Navigation needs a stated collapse pattern and a stated breakpoint (for four-zone **Workbench Sidebar Anatomy**, collapse breakpoints, **Badge-Count Decoupling**, and translucent rail readability, see [sidebar-architecture.md](sidebar-architecture.md)).
- Code blocks and data tables scroll horizontally inside their container. The page body does not scroll horizontally.

## 6. Constraint language

- "must" marks a non-negotiable rule. "should" marks a recommendation.
- Anchor every rule to a concrete numeric threshold (`px`, `ms`, contrast ratio), colour literal/token (`{group.token}`, `--var`), or testable example. An unanchored subjective adjective ("clean and modern", "高级感", "bold") is not a rule and triggers warnings in `python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>"` (use `py -3` on Windows when `python` is unavailable).
- Pair every Do with at least one concrete Don't.
- When you add a new pattern, add a migration note for existing components.

## 7. QA checklist

Run this list in code review or after implementation:

- [ ] No raw color, font-size, radius, or spacing values outside the token layer.
- [ ] Spacing tokens follow [spacing-gestalt.md](spacing-gestalt.md) (**4px Spacing Scale**, `intra-group < sibling-group < section`, and `inner-gap <= container-padding < outer-gap`, unless a declared legacy brand scale overrides the base step).
- [ ] Product views and dashboards hold [information-hierarchy.md](information-hierarchy.md) (**Surface Tier** `canvas` → `card` → `inset`, `<= 1` **Focal Budget** surface with separated action/risk hues, **Metric Context** with `46a` slots on missing baselines, and **Explanation Chain** on gaps/forecasts).
- [ ] Workbench sidebars and translucent rails follow [sidebar-architecture.md](sidebar-architecture.md) (four-zone **Workbench Sidebar Anatomy**, independent Zone 3 scroll, **Badge-Count Decoupling**, and translucent readability/degradation rules).
- [ ] Typography tokens and copy hold [typography-system.md](typography-system.md) (unitless leading, density-matched **Modular Type Scale**, **Fluid Convergence Guard**, CJK **Orphan-Unit Binding**, `<= 200 KB` Web font transfer, and zero conflict with Gates `19`/`54`/`67` and `DA11`).
- [ ] Text contrast meets section 3 for every used pair, in every theme.
- [ ] Every interactive component shows the states in section 4.
- [ ] Keyboard-only use reaches and runs every action; focus is always visible.
- [ ] Layout works at each documented breakpoint and at 320px width.
- [ ] `prefers-reduced-motion` (and root JS `<MotionConfig reducedMotion="user">` / `matchMedia` guards when JS motion libraries are used; see [motion-libraries.md](motion-libraries.md)) disables non-essential animation.
- [ ] Labels follow **Context Economy** (specific action verbs like "Save draft" / "Delete" instead of "OK" / "确定"; no redundant `Management` / `管理`, `Module` / `模块`, or empty `Operation` / `操作` column headers; consistent lexicon across toolbars, menus, and dialogs).
- [ ] **UI Layer Boundary**, **Accent-Masked Hierarchy Check**, and **No Double Padding** hold across feature views (narrow `src/ui/` semantic `variant`/`size` interface; no raw base-primitive bypass or clickable fake controls).
- [ ] The entry's Do's and Don'ts hold on every new screen.
- [ ] No brand asset violates `brand-boundary.md`.
- [ ] `anti-slop.md` holds: `slop_check` reports 0 FAIL, every REFLEX is fixed or waived in `DESIGN.md`, and the judged checklist (section 6) is walked.
- [ ] Inline icons in one set follow one drawing rule (DA8): a shared `viewBox`, stroke, and caps; monochrome icons use `currentColor`; each icon is readable at its rendered size.

## Source

Adapted from the shared rule sections of [bergside/awesome-design-skills](https://github.com/bergside/awesome-design-skills) (MIT, Copyright (c) 2026 Bergside) and the DESIGN.md conventions of [VoltAgent/awesome-design-md](https://github.com/VoltAgent/awesome-design-md) (MIT, Copyright (c) 2026 VoltAgent). License texts: `assets/catalog/LICENSES/`.
