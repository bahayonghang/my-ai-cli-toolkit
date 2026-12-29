# Modular Design Contract Guide (1+8 Companion Modules)

Use this file when scaling a project-root **Design Contract** (`DESIGN.md`) with opt-in **Companion Modules**, setting an **Adaptation Boundary**, resolving rule conflicts, managing contract lifecycle (`seed -> draft -> verified`), or running layered verification.

> All commands below use `<skill-dir>` as a placeholder for the literal skill directory announced when `design-atlas` loads. On Windows, substitute `py -3` if `python` is unavailable. `slop_check.mjs` requires Node 20+.

## 1. Scope Firewall

Keep these boundaries strict across every project:

- **Project-scoped only (`theme:*` material invariance)**: Modular specs extend a project's root **Design Contract** (`DESIGN.md`) only. Never modify or redefine catalog `theme:*` **Design Language Entries**. A `theme:*` entry remains a **material** definition (paper, ink, faces, rules, depth, texture, voice) and never becomes a page outline (see [design-md-format.md](design-md-format.md) section 1.1).
- **No `reproduce` website or screenshot cloning**: Faithful recreation of an existing website, screenshot, or mockup is owned by `image-to-ui-skill`. `design-atlas` only supports borrowing named structural attributes via `mode: adapt`. Running `python "<skill-dir>/scripts/design_catalog.py" init --mode reproduce --root "<project-root>"` exits `2`.
- **Respect the requested surface.** A page review covers the canvas container, input access and fallback. Edit a shader or interactive web scene only on an explicit request. Keep Standalone Artwork in its own directory. Obtain permission to integrate it before changing a host contract. General 3D modelling, `@scenes/*` templates and a bare `--modules 3d` remain outside this workflow.
- **Single colourway ownership**: Palette switching stays owned by the existing **Colourway Dial** (`python "<skill-dir>/scripts/design_catalog.py" apply` and `palette`) and the project's single token layer. Never duplicate palette tables into a separate colour-card module.

## 2. The 1+8 Companion Module System

A small app can keep all rules in the root `DESIGN.md`. Select any subset of the eight **Companion Modules** under `design/`. Existing 1+5 projects need no migration.

| Module | File | When to split out | Core rules owned | Minimal structure | Mount syntax |
| --- | --- | --- | --- | --- | --- |
| `routes` | `design/routes.md` | 2+ routes, distinct page shells, or breakpoint collapse differences | Route inventory, shell archetypes, viewport breakpoints, empty/error route fallbacks | `## Route Inventory` table + `## Responsive Breakpoints` (`375px` / `768px` / `1280px`) | `@design/routes.md` |
| `components` | `design/components.md` | 4+ reusable primitives or shared component state contracts | Core primitive geometry, surface/border token bindings, required 6-state matrix, **UI Layer Boundary** (`src/ui/` narrow semantic interface vs. unstyled base) | `## Core Primitives & Token Bindings` + `## Required State Matrix` + `## UI Layer Boundary` | `@design/components.md` |
| `icons` | `design/icons.md` | Custom SVG set or strict iconography consistency rules | [Family and platform choice](effects/icons.md), shared `viewBox`, stroke weight, caps/joins, sizing scale, `currentColor`, a11y naming | `## Geometry & Scale` + `## Accessibility & Hygiene` | `@design/icons.md` |
| `motion` | `design/motion.md` | Shared transition tiers, overlays, drawers, or scroll-linked motion | Duration/easing tiers, GPU-composited properties (`transform`, `opacity`), interruption, `prefers-reduced-motion`, pre-coding **Motion Inventory**, and curated Web library/frequency/sanitation rules ([motion-libraries.md](motion-libraries.md)) | `## Duration & Easing Scale` + `## Motion Inventory` + `## Performance & Reduced Motion` | `@design/motion.md` |
| `interaction` | `design/interaction.md` | Multi-step forms, dialogs, async loading, or dense keyboard workflows | Tab order, `:focus-visible` ring, hit targets, async feedback thresholds, inline error recovery | `## Keyboard & Focus Discipline` + `## Async Feedback & Error Recovery` | `@design/interaction.md` |
| `effects` | `design/effects.md` | An effect communicates a state | Purpose, target, trigger, stop, input and accessible fallback | Visual contract, e.g. a visible chapter focus cue | `@design/effects.md` |
| `shaders` | `design/shaders.md` | A render pass needs configurable inputs | Backend, parameters, texture provenance, colour output and failure response | Visual contract, e.g. an edge pass with CSS fallback | `@design/shaders.md` |
| `scenes` | `design/scenes.md` | A web scene conveys ordered information | Space, camera, chapters, resources, budget and alternate route | Visual contract, e.g. a tour with equivalent HTML chapters | `@design/scenes.md` |

Scaffold the root contract and any requested stubs together:

```bash
python "<skill-dir>/scripts/design_catalog.py" init --mode scratch --root "<project-root>" --modules routes,components,icons,motion,interaction,effects,shaders,scenes
```

Companion files consume tokens from root `DESIGN.md` (following the two-layer spacing roles in [spacing-gestalt.md](spacing-gestalt.md)); they never declare a parallel token layer.

### Add modules to an existing project

Use the following command only after the user authorizes these specific additions. Select a subset by removing unwanted names.

```bash
python "<skill-dir>/scripts/design_catalog.py" init --root "<project-root>" --add-modules effects,shaders,scenes
```

Start with a nonempty UTF-8 `DESIGN.md`. An addition keeps the actual spelling of a single legacy file such as `design.md`, including in the backup name. Multiple case variants are ambiguous. Use a single comma-separated list for either `--modules` or `--add-modules`. Repeating the option exits 2.

Repair structural errors and missing files for actual mounts first. Additions and `validate --check-visual-modules` read mounts in nested lists. Indentation for code examples counts from the list item's content column. Both ignore indented code, fenced examples (including quoted fences), HTML comments and raw code blocks. Legacy `validate` alone can still interpret an indented example as a mount.

Both lists accept comma-separated names in first-use order and ignore repeated names. Only the three visual names are valid for additions. Omit `--mode`, `--name`, `--source`, `--modules` and `--force`. The command appends missing mounts, keeps the original bytes, preserves existing module files and creates missing files. Repeating an unchanged request writes nothing. Run the visual check separately to inspect the records in reused files. Review the examples and replace them with project decisions before implementation. Preserve the existing icon system in `icons`, transition timing in `motion` and keyboard behaviour in `interaction`.

Save the `backup:` and `wrote:` lines. To undo an addition, compare later edits first. Restore the original `DESIGN.md` from that run's `DESIGN.md.bak-YYYYMMDD-HHMMSS-ffffff`, then remove only the new module files listed by `wrote:` after checking that nobody changed them. Keep all reused files. Remove the empty `design/` directory only if this run created it. Run default validation again. Creation with `--force` keeps its original per-file `.bak-YYYYMMDD-HHMMSS` convention.

### Visual contract v1

In each mounted visual module, write human guidance and one independent `## Visual contract` section with one fenced `json` object. Only the JSON carries structured data. Do not duplicate keys. A single effect can stand alone.

```json
{"version":1,"module":"effects","items":[{"id":"focus","purpose":"Identify keyboard focus","target":"chapter navigator","trigger":"focus-visible","stop":"blur","input":"keyboard","fallback":"Native outline and visible title","refs":[]}]}
```

- `version` is the integer 1. `module` matches the filename stem. `items` is an array. An empty `items` array explicitly marks an unfinished draft. Every populated record needs a unique module-local `id`, a nonempty text `fallback` and an array `refs`. Use stable lower-case identifiers matching `[a-z][a-z0-9-]*` for IDs and parameter names.
- A reference such as `{"module":"shaders","id":"edge"}` resolves only to that ID in that mounted visual module. An ID in another module cannot satisfy it. Cycles are valid and require no recursive expansion. Creating all three examples together links `effects/focus` → `shaders/edge` → `scenes/tour` → `effects/focus`. Otherwise the generated references start empty to avoid guessing existing IDs.
- Effects require nonempty text `purpose`, `target`, `trigger`, `stop` and `input`. Shaders require nonempty text `backend` and `output` (include colour conversion), and arrays `parameters` and `textures`. Scenes require nonempty text `space` and `camera`, an ordered nonempty array of distinct chapter names in `chapters`, a `resources` array and a nonempty `budget` array. Specify the alternate reading route in the scene fallback.
- For `textures` and `resources`, use `[]` when none are needed. A local asset has a nonempty `source` and a project-relative file `path`, e.g. `{"source":"project illustration","path":"assets/cover.svg"}`. Never fetch a source, execute a generator or follow a path outside the project. Procedural resources have `"source":"generated"` and a nonempty `parameters` array instead of a path.
- Each parameter or budget supplies a unique `name` within its list, a `type` of `integer` or `number`, a finite JSON numeric `value` and an explicit `unit`, e.g. `{"name":"frame","type":"number","value":16.7,"unit":"ms"}`. Booleans are invalid. Budgets must be positive. The inclusive ranges below define valid data. Measure runtime performance separately.

| Unit | Range |
| --- | --- |
| `unitless` | −1,000,000,000 to 1,000,000,000 |
| `ratio` | 0 to 1 |
| `deg` | −360 to 360 |
| `px` | 0 to 65,536 |
| `ms` | 0 to 60,000 |
| `count` | 0 to 1,000,000,000, integer only |
| `bytes` | 0 to 1,099,511,627,776, integer only |

### Check and repair a visual reference

Use `validate --check-visual-modules` to read the three canonical mounts above when present in the main document. Examples in code or comments, files sitting on disk and nested mentions in custom modules do not opt in. Without the flag, `validate` retains its original mount checks and does not inspect visual records.

Try this in an authorized scratch copy. Start with `DESIGN.md` containing only `# Chapter reader`, with no existing modules. Add all three at once.

```bash
python "<skill-dir>/scripts/design_catalog.py" init --root "<project-root>" --add-modules effects,shaders,scenes
python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>" --check-visual-modules --strict
```

Expect three modules, three records and exit 0. In `design/effects.md` change only the reference `{"module":"shaders","id":"edge"}` to `{"module":"scenes","id":"edge"}`. The effect now targets the wrong kind of record.

```bash
python "<skill-dir>/scripts/design_catalog.py" validate --design "<project-root>/DESIGN.md" --check-visual-modules --format json
```

Expect exit 1. The `visual-reference` error identifies `effects`, `items[0].refs[0].module` and `shaders/edge`. Restore `"module":"shaders"` in that reference. Run the strict command above again and confirm exit 0. Keep the enclosing module set to `effects`.

The JSON `visual_modules` report lists `scope` in mount order, `checked_modules` with readable v1 envelopes, `records` inspected, `zero_coverage` and `diagnostics`. Counts describe inspection, including records with findings. An empty scope adds no error. An empty `items` array warns (exit 0, or 1 with `--strict`). Missing or duplicate mounts, malformed data, unknown versions, unresolved references and missing or placeholder fallbacks in populated records are errors (exit 1). Bad command input exits 2. Other contract findings still count independently.

The check reads only project declarations for these records. Keep module and resource paths free of links, devices and traversal. For assets it checks path components and existing file metadata only. It never fetches source links, reads asset contents or runs generators. Confirm asset availability and usage rights separately. Test GPU behaviour, readability and fallback effectiveness in the running work.

### Mount Security Rules

`python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>"` verifies every `@design/<mod>.md` and relative `@<relpath>.md` mount referenced in `DESIGN.md`:

- Every mounted target must exist on disk and resolve strictly inside `<project-root>`.
- Absolute paths (e.g. `/etc/passwd`, `C:/...`), parent traversal (`..`), and symlinks resolving outside `<project-root>` fail with `ERROR` (exit `1`).
- Existing custom mounts remain valid under those rules. `init` never accepts arbitrary paths as module names. It checks types, aliases, links and backup collisions before writing. It prefers hard links for publication and backups. If the filesystem reports that hard links are unsupported, it uses an exclusive same-directory rename on Windows, Linux or macOS. During replacement the original name is briefly vacant while the original file is at its backup path. If neither operation is available, the command exits 2.
- Pause other writers during `init`. Each file is staged and checked separately. On ordinary write failure the command rolls back completed steps. If a different writer has taken over a file, compare it against any retained backup before recovery. A process kill or power loss may also require manual recovery.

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
