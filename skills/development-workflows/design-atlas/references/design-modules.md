# Modular Design Contract Guide (1+5 Companion Modules)

Use this file when scaling a project-root **Design Contract** (`DESIGN.md`) with opt-in **Companion Modules**, setting an **Adaptation Boundary**, resolving rule conflicts, managing contract lifecycle (`seed -> draft -> verified`), or running layered verification.

> All commands below use `<skill-dir>` as a placeholder for the literal skill directory announced when `design-atlas` loads. On Windows, substitute `py -3` if `python` is unavailable. `slop_check.mjs` requires Node 20+.

## 1. Scope Firewall

Keep these boundaries strict across every project:

- **Project-scoped only (`theme:*` material invariance)**: Modular specs extend a project's root **Design Contract** (`DESIGN.md`) only. Never modify or redefine catalog `theme:*` **Design Language Entries**. A `theme:*` entry remains a **material** definition (paper, ink, faces, rules, depth, texture, voice) and never becomes a page outline (see [design-md-format.md](design-md-format.md) section 1.1).
- **No `reproduce` website or screenshot cloning**: Faithful recreation of an existing website, screenshot, or mockup is owned by `image-to-ui-skill`. `design-atlas` only supports borrowing named structural attributes via `mode: adapt`. Running `python "<skill-dir>/scripts/design_catalog.py" init --mode reproduce --root "<project-root>"` exits `2`.
- **No 3D scene modeling or `@scenes/*` templates**: 3D scene modeling, lighting, shaders, and `@scenes/*` templates are out of scope. A 3D canvas on a page stays embedded content governed by [restyle.md](restyle.md) section 7. Passing out-of-scope modules such as `--modules 3d` or `--modules scenes` to `design_catalog.py init` exits `2`.
- **Single colourway ownership**: Palette switching stays owned by the existing **Colourway Dial** (`python "<skill-dir>/scripts/design_catalog.py" apply` and `palette`) and the project's single token layer. Never duplicate palette tables into a separate colour-card module.

## 2. The 1+5 Companion Module System

A small app or single page can keep all rules in the root `DESIGN.md` (1). When a project grows across multiple routes, shared primitives, or richer interaction rules, opt into any subset of the 5 in-scope **Companion Modules** under `design/`:

| Module | File | When to split out | Core rules owned | Minimal structure | Mount syntax |
| --- | --- | --- | --- | --- | --- |
| `routes` | `design/routes.md` | 2+ routes, distinct page shells, or breakpoint collapse differences | Route inventory, shell archetypes, viewport breakpoints, empty/error route fallbacks | `## Route Inventory` table + `## Responsive Breakpoints` (`375px` / `768px` / `1280px`) | `@design/routes.md` |
| `components` | `design/components.md` | 4+ reusable primitives or shared component state contracts | Core primitive geometry, surface/border token bindings, required 6-state matrix, **UI Layer Boundary** (`src/ui/` narrow semantic interface vs. unstyled base) | `## Core Primitives & Token Bindings` + `## Required State Matrix` + `## UI Layer Boundary` | `@design/components.md` |
| `icons` | `design/icons.md` | Custom SVG set or strict iconography consistency rules | Shared `viewBox`, stroke weight, caps/joins, sizing scale, `currentColor`, a11y naming | `## Geometry & Scale` + `## Accessibility & Hygiene` | `@design/icons.md` |
| `motion` | `design/motion.md` | Shared transition tiers, overlays, drawers, or scroll-linked motion | Duration/easing tiers, GPU-composited properties (`transform`, `opacity`), interruption, `prefers-reduced-motion`, pre-coding **Motion Inventory**, and curated Web library/frequency/sanitation rules ([motion-libraries.md](motion-libraries.md)) | `## Duration & Easing Scale` + `## Motion Inventory` + `## Performance & Reduced Motion` | `@design/motion.md` |
| `interaction` | `design/interaction.md` | Multi-step forms, dialogs, async loading, or dense keyboard workflows | Tab order, `:focus-visible` ring, hit targets, async feedback thresholds, inline error recovery | `## Keyboard & Focus Discipline` + `## Async Feedback & Error Recovery` | `@design/interaction.md` |

Scaffold the root contract and any requested stubs together:

```bash
python "<skill-dir>/scripts/design_catalog.py" init --mode scratch --root "<project-root>" --modules routes,components,icons,motion,interaction
```

Companion files consume tokens from root `DESIGN.md` (following the two-layer spacing roles in [spacing-gestalt.md](spacing-gestalt.md)); they never declare a parallel token layer.

### Mount Security Rules

`python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>"` verifies every `@design/<mod>.md` and relative `@<relpath>.md` mount referenced in `DESIGN.md`:

- Every mounted target must exist on disk and resolve strictly inside `<project-root>`.
- Absolute paths (e.g. `/etc/passwd`, `C:/...`), parent traversal (`..`), and symlinks resolving outside `<project-root>` fail with `ERROR` (exit `1`).

## 3. Unified 5-Level Conflict Priority Order (统一 5 级冲突取舍顺序)

When design rules, layout constraints, and aesthetic preferences collide, resolve strictly in this order (aligned with [design-system-core.md](design-system-core.md) section 1):

1. **Information accuracy & actionable reach (信息准确与操作可达)** — Keep task data, labels, errors, disclosures, and primary actions accurate and reachable (44x44 CSS px minimum touch target).
2. **Accessibility & WCAG 2.2 AA readability (无障碍可读性)** — Hold >= 4.5:1 contrast for body text and >= 3:1 for large text, UI controls, and `:focus-visible` indicators; preserve full keyboard access and `prefers-reduced-motion`.
3. **Spatial hierarchy & zero overflow (空间层级与零溢出)** — Maintain clear visual grouping, token-bound spacing cadence (see [spacing-gestalt.md](spacing-gestalt.md) for **4px Spacing Scale** and **Gestalt Spacing Hierarchy** invariants), and 0px horizontal page overflow across desktop and mobile viewports (1440px / 390px / 320px).
4. **Brand visual character (品牌视觉特征)** — Express visual identity through declared colour roles, typography, radius, elevation, and material voice without violating levels 1–3.
5. **Local micro-motion (局部微动效)** — Constrain hover, press, and state transitions to 120ms–320ms GPU-composited `transform` and `opacity` changes with immediate focus indicators and reduced-motion fallbacks.

### Cross-Skill Precedence Order (跨 UI Skill 冲突裁决优先级)

When multiple UI skills are installed in the same workspace, resolve authority across competing skill instructions in this strict order—keeping it distinct from the **Unified 5-Level Conflict Priority Order** above (which resolves competing visual rules within one design system):

1. **User's explicit instruction for the current turn (用户当次显式指令)**
2. **Project-root `DESIGN.md` and mounted `@design/*.md` contracts (项目 `DESIGN.md`)**
3. **Active target-stack adapter (活跃栈适配器: `implementation-gpui.md`, `implementation-tauri.md`, `implementation-macos.md`, `implementation-nsh.md`)**
4. **`design-atlas` core & on-demand references (`design-atlas` 核心与参考)**
5. **Other co-installed UI skills (其他并存 UI Skill)**

## 4. Adaptation Boundary (`Keep / Replace / Never Copy` — 保留 / 替换 / 禁止照搬)

Whenever `DESIGN.md` uses `mode: adapt`, it must include an `## Adaptation Boundary` section covering all three pillars (checked by `design_catalog.py validate`):

| Pillar | Scope | Concrete Rule |
| --- | --- | --- |
| **Keep / 保留** | Structural mechanics and readability discipline | Retain spacing cadence, grid proportions, surface contrast hierarchy, typographic scale mechanics, and WCAG 2.2 AA contrast discipline. |
| **Replace / 替换** | Product identity, semantics, and domain content | Replace brand hue and palette roles, product copy, navigation taxonomy, domain data models, business logic, and open/system font substitutes with project-owned assets. |
| **Never Copy / 禁止照搬** | Protected brand assets and literal clones | Never copy logos, wordmarks, trademarks, brand taglines, proprietary illustrations/photography, licensed font files, or pixel-exact page layouts (follow [brand-boundary.md](brand-boundary.md)). |

Scaffold an adaptation contract with:

```bash
python "<skill-dir>/scripts/design_catalog.py" init --mode adapt --root "<project-root>" --source "<entry-id-or-description>" [--modules routes,components]
```

Reminder: faithful reproduction of a screenshot, mockup, or reference site stays outside `design-atlas` and belongs to `image-to-ui-skill`.

## 5. Lifecycle (`status`), `omitted` List, and Spec-First Sync Discipline

### Lifecycle Progression

- `seed`: Starter contract written by `init --mode scratch` or `init --mode adapt` with baseline tokens and explicit open decisions in `omitted`.
- `draft`: Working contract written by `init --mode capture` or iteratively refined from `seed`, where core tokens match project decisions while some states or assets remain unconfirmed.
- `verified`: Delivery-ready contract whose `omitted` items are resolved and removed, **Token Drift** is 0, and runtime + anti-slop verification has passed.

### Machine-Readable `omitted` List

- Declare undecided tokens, font sources, or interactive states as a YAML list of non-empty strings under `omitted:` so agents never silently fabricate missing decisions.
- `node "<skill-dir>/scripts/slop_check.mjs"` surfaces non-blocking `NOTE` diagnostics (`design-omitted`, `design-status`) while `omitted` is non-empty or `status` is `seed` / `draft`; these notes never turn a passing page into exit `1`.
- `python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>"` separates hard structural and mount-safety errors (`ERROR`, exit `1`) from open lifecycle, `omitted`, contrast, unanchored-adjective, and **Token Drift** warnings (`WARN`, exit `0`). Run `validate --strict` as the final delivery gate so actionable warnings escalate to `ERROR` (exit `1`).

### Spec-First Sync Discipline

Every visual, token, layout, or interaction change updates `DESIGN.md` (and any affected `@design/<mod>.md`) **before** changing CSS, Tailwind, or component code. After syncing the token layer, run `validate --check-drift` so code never silently diverges from the contract.

## 6. Layered Verification Order (分层验收顺序)

Verify from contract outward to rendered UI in four ordered layers:

1. **Document structure & contract gates (文档结构与契约门禁)**: Run `python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>"` (add `--strict` before final delivery) to verify YAML frontmatter, `{group.token}` references, `@design/*.md` mount safety, contrast pairs, spacing cadence ([spacing-gestalt.md](spacing-gestalt.md)), typography token structure ([typography-system.md](typography-system.md)), and anchored constraint language.
2. **Asset & token alignment (素材与 Token 对齐)**: Run `python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>" --check-drift` to confirm 0 `token-drift` warnings between `DESIGN.md` frontmatter and project CSS/Tailwind custom properties, and confirm licensed fonts and assets obey [brand-boundary.md](brand-boundary.md).
3. **Multi-viewport layout & component states (多屏排版与组件状态)**: Verify the running UI at desktop (`1440px`), mobile (`390px`), and narrow (`320px`) widths for 0px horizontal overflow, full keyboard focus continuity, WCAG 2.2 AA contrast on painted surfaces, and every applicable component state (see [implementation.md](implementation.md) section 5).
4. **Interaction & anti-AI-slop gates (交互与防 AI 味门禁)**: Run `node "<skill-dir>/scripts/slop_check.mjs" <page-or-src-dir>` until it reports 0 FAIL and every REFLEX is fixed or waived, walk the judged checklist in [anti-slop.md](anti-slop.md) section 6, and run the fresh-context review in [review-prompt.md](review-prompt.md).

## 7. 3-Line Agent Quick-Ref Card Template (文末 3 行 Agent 速查卡)

End every project `DESIGN.md` with a compact 3-line summary so agents can re-anchor palette, typography/geometry, and Spec-First guardrails in one glance:

````markdown
## Agent Quick-Ref Card

- Palette & ground: {colors.canvas} canvas, {colors.surface} surface, {colors.ink} ink, {colors.primary} / {colors.on-primary} primary action (>= 4.5:1 AA floor).
- Type & geometry: {typography.display} / {typography.body} ({typography.mono} code), radius {rounded.md}, spacing base {spacing.md}, 44px min touch target.
- Guardrails & Spec-First: zero undeclared hex overrides and zero text below 4.5:1 contrast; update DESIGN.md first before changing CSS tokens or promoting status to verified.
````

## Source

Clean-room methodology inspired conceptually by Google `design.md`, Vercel `design.md`, and `@tanglele0318` (modular contract architecture and Spec-First workflow concepts only; zero copied external text or code). Base format and upstream catalog provenance live in [design-md-format.md](design-md-format.md).
