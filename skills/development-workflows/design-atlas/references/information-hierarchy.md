# Information Hierarchy & Surface Tiers

Use this on-demand reference when designing, building, restyling, or auditing B-end workbenches, dashboards, detail views, and dense product screens. Run this hierarchy pass **after** **Spacing-First Triage** in [spacing-gestalt.md](spacing-gestalt.md) and **before** tuning colours, shadows, or micro-interactions in [craft-polish.md](craft-polish.md).

> All CLI examples below use `<skill-dir>` as a placeholder for the literal skill directory announced when `design-atlas` loads. On Windows, substitute `py -3` if `python` is unavailable.

## Identity and state

For a new Build, compare the first task with another page in the same product before choosing a composition. For a Problem, Audit or Restyle, start with the supplied record and reproduce its task. Use the relevant rows below with the [existing gates](anti-slop.md#3-gate-table). The numbers continue the second set of visual observations. They carry no grade or waiver of their own.

| Observation and owner | Keep when supported | If the task suffers, change the smallest part and check again |
| --- | --- | --- |
| 13 Regional emphasis · DA10, F4, 44b | Each section can have a clear title. One exhibit can own the view’s saturation. A reading page may need no button. | If three banners compete with the selected item, quiet the secondary two. Locate the intended first action at zero scroll. |
| 14 Weight · 38iii, DA14, DA11 | Reserve bold type for the heading or a short warning. Use size to lead with a figure. | When all labels shout, lower the supporting weight and compare the title, figure and unit using the actual fallback face. |
| 15 Supporting text · 40, 41, DA2 | Keep a quieter note that remains readable at the brightest frame on both themes. Distinguish disabled controls from errors. | Sample the painted surface. Below 4.5∶1 for normal text, protect the copy or adjust its ink and measure again. |
| 16 Comparable numbers · DA11, DA14 | Preserve units, period, baseline and interpretation. Use tabular figures on a common edge. | Try a minus sign, long value and decimal. Align units or wrap labels independently. Mark an unknown baseline and request the record. |
| 17 Gradient and light · 2a, 2b, 29, DA10 | Match the actual stops to a declared brand stripe. Check the existing gate and focus at peak and off. | Remove the unrelated blue-violet glow from every row. Recheck the primary target with effects off. |
| 18 Icon backgrounds · 3, DA10 | A backing can preserve silhouette against a changing picture or identify a documented category with a label. | Remove redundant coloured squares beside identical row actions. Compare recognition and contrast without them, even within a single icon family. |
| 19 Repeated containers · 4, DA9 | Retain a quiet inset or a child with its own task and boundary. | Drop one redundant border and use spacing to tie each caption to the right object. Check focus remains visible. |
| 20 Shadow · Surface Tier, 29 for glow | Keep depth that identifies the active popover or pressed control. | Reduce thick overlapping row shadows. Check the lower row and open overlay still separate at zoom. |
| 21 State · 39a, 40, DA2, DA10, DA15 | With hue removed and motion stopped, text or shape still distinguishes selected, running, failed, cancelled and next action. | Name the state beside the control, restore retry and test focus. Cancel A, start B, deliver A late, then finish B. Check only B can change the result or announcement. A clean scan cannot settle this. |
| 22 First action · 6b, 8, 44b, 58, 85, 3 | Keep repeated stock grids for comparable choices. Look up and book can reuse the same material. | When both open on the same pitch, lead the first with search and the second with available dates. Try each route and return. |
| 23 Task fit · 8, 44b, DA5 | A gallery can spend space on a close material study. | Give frequent order lookup an immediately searchable list. Compare time to reach the chosen record and where Back lands. |
| 24 Provenance · 46a, 70, 47c, 84, DA11, 19 | Retain totals reproduced from dated rows and actions whose outcome you observed. | Remove a claim contradicted by supplied evidence when authorized. With only an image, mark source and behaviour unknown. Wording alone cannot establish fabrication or authorship. |
| 25 Across pages · 1, 37, 48, 26a/b, DA14, DA15, 11 | Preserve a common type fallback and the same outcome for the same action across distinct layouts. | Compare the same record, focus, state and result on both pages. Repair a lost selection or dead link before matching colours. |

Record the location, input and observed result in the [implementation checks](implementation.md). Say what warrants keeping the supported example, what the error costs, and how to retest it. If changing the host logic falls outside permission, report the failing sequence and stop there.

## Workbench decisions

Start with the operator's [first decision](routing.md#first-screen) and the records that can answer it. Keep the contract, scope and existing BI scene. For a new view explain which facts must be adjacent and what a different reading order would cost.

- **Compare peers.** Put identity, like measures with the same units and period, and each record's action on shared axes. Check two differences between known IDs. Keep equal cards when the same fields line up. A card of widths beside a separately sorted card of speeds makes it unsafe to pick a machine by position. Join by ID and align the values with the matching action (Gate 3, DA9).
- **Trace a problem.** Lead with the observed exception, affected work and an available next step. Link the summary to the matching record in context. Check the detail ID, state, evidence and action result against the source. Use the **Focal Budget** (DA10) for the decision. Apply **Metric Context** and the **Explanation Chain** (DA11) to headline figures and explanations. Mark missing baselines per 46a. Show trends or legends only for supported series. Check DA12 for a sidebar, otherwise mark it inapplicable.
- **Return.** Preserve the filter, order, selected ID, focused control and the record's position within its scrolling pane. Restore by ID after updates. If it disappeared, explain why, clear stale selection and focus the nearest surviving action in the filtered order or a recovery control for an empty view. Verify both paths from a scrolled position.

For a [Gate 3](anti-slop.md) comparison, freeze the source, fields, sort, filters, selection, theme, viewport and input method. If defaults change, also start both from a common neutral state with no pre-opened target. On desktop and narrow screens wait for fonts and layout, record the untouched view first, then log the pane, settled offset, whole visible IDs and usable actions once per distinct position and state. Explain gains or losses in terms of the decision. Check narrow column priorities, readable identifiers, units and keyboard access. Operate a record and verify actual selection and detail ownership before claiming success.

## 1. Surface Tier (`canvas` -> `card` -> `inset`)

Stack at most **three** tonal lightness tiers in one product view so regions separate by tone rather than perimeter borders or drop shadows:

| Tier | Token role | OKLCH lightness (`L`) step | Border & shadow default | Structural purpose |
| --- | --- | --- | --- | --- |
| 1. `canvas` | `--surface-canvas` | Low-chroma, hue-tinted ground (e.g. `oklch(97% 0.008 H)` light / `oklch(16% 0.01 H)` dark) | None | Page backdrop behind top-level cards |
| 2. `card` | `--surface-card` | `2%–5%` `L` separation from `canvas` (e.g. `oklch(100% 0 0)` or `oklch(99% 0.004 H)` light / `oklch(20% 0.01 H)` dark) | `border: none; box-shadow: none` | Primary content container or KPI/analysis module |
| 3. `inset` | `--surface-inset` | `2%–5%` `L` separation from `card` (e.g. `oklch(95% 0.008 H)` light / `oklch(24% 0.01 H)` dark) | `border: none; box-shadow: none` | Recessed sub-region inside a `card` (metric strip well, summary band, icon chip ground) |

- **Hairline divider rule**: Restrict `1px solid var(--border-hairline)` to **list-row dividers** and **key-value row separators** only. Do not outline every card or sub-region by default when the `2%–5%` OKLCH `L` step already separates tiers.
- **Boundary with Gate `4` (no nested cards)**: An `inset` carries **no border, no shadow, and no own header actions** (no independent title bar or toolbar). Because it is a tonal sub-region rather than a self-contained card, it does not violate Gate `4`; Gate `4` in [anti-slop.md](anti-slop.md) remains the sole owner of banning cards nested inside cards.
- **Relationship to Gestalt Spacing Hierarchy (`DA9`)**: Spacing comes first (`intra-group < sibling-group < section` and `inner-gap <= container-padding < outer-gap` in [spacing-gestalt.md](spacing-gestalt.md)). Add an `inset` fill **only** when whitespace alone cannot keep a sub-group visually bound; never add borders or extra tint tiers to mask flat uniform spacing.

- **Do:** Separate `canvas` (`oklch(97% 0.008 240)`), `card` (`oklch(100% 0 0)`), and `inset` (`oklch(95% 0.008 240)`) by `2%–5%` OKLCH `L` with `border: none; box-shadow: none`, reserving `1px` hairlines for row dividers inside lists and key-value tables.
- **Don't:** Stack four or more tinted boxes, outline every `card` and `inset` with `1px` borders plus drop shadows, or give an `inset` its own header bar and action buttons (which turns it into a nested card under Gate `4`).

## 2. Radius Ladder & Concentric Ownership

Step corner radii down monotonically from outer container to inner control:

`frame > card > inset > control` (for example `16px > 12px > 8px > 6px`; `9999px` pill is optional for tags or segmented toggles).

- **Concentric corner ownership (`DA4`)**: Whenever an inner element sits across a fixed padding gap inside a rounded container and `DESIGN.md` does not name an explicit inner radius, `DA4` in [anti-slop.md](anti-slop.md) remains the sole owner of the concentric rule `inner-radius = outer-radius - gap`.
- **No `validate` radius rule (`ADR-0006`)**: Radius ladders stay reference guidance only; `design_catalog.py validate` does not enforce an ordered radius rule because catalog `rounded` keys are primarily semantic roles (`control`, `sheet`, `pill`).

- **Do:** Assign decreasing radii along the containment ladder (`--radius-frame: 16px`, `--radius-card: 12px`, `--radius-inset: 8px`, `--radius-control: 6px`) and defer nested corner matching across a gap to `DA4` (`inner-radius = outer-radius - gap`).
- **Don't:** Give an `inset` or inner `control` a larger or equal radius (`12px` inside `12px` across `16px` padding) that flattens containment or breaks concentric alignment.

## 3. Focal Budget

Control visual emphasis so the operator locates the primary decision and active anomalies immediately:

- **Single focal surface**: Spend saturated or gradient emphasis on **at most `1` focal surface per view** (such as one primary insight card, one AI recommendation card, or one active critical-alert banner).
- **Action vs. risk hue separation**: Keep the primary-action hue (`--color-primary`) distinct from the risk/error hue (`--color-danger` / `--color-warning`) so "do this next" never collides visually with "something is wrong".
- **Consistent risk hue**: Use the identical semantic risk token (`--color-danger` or `--color-warning`) in every table badge, chart mark, and alert banner that reports the same risk tier.
- **Dense-view desaturation**: In schedules, calendars, Kanban boards, and dense tables, leave default/normal items desaturated (neutral `--surface-inset` / `--color-ink-muted` with OKLCH chroma `<= 0.02`); reserve saturated colour strictly for current/in-progress state, primary action, AI suggestion, and anomalies.
- **Existing gate ownership**: Gate `2a` (banned purple-blue/cyan gradients), Gate `29` (blurred glow orbs and halos), and Gate `F4` (at most one filled primary button per view) in [anti-slop.md](anti-slop.md) keep their existing responsibilities unchanged.

- **Do:** Keep `0` or `1` saturated/gradient focal surface per view, use `--color-primary` strictly for the main action and `--color-danger` consistently for every risk signal, and hold normal rows in dense schedules at chroma `<= 0.02`.
- **Don't:** Paint three competing hero/KPI cards in full-saturation fills, reuse the primary action blue to flag overdue errors, or assign every status chip in a 20-row table a bright saturated background.

## 4. Metric Context

Every headline metric must stand on its own without forcing the reader to hunt across tooltips or footnotes. Supply all five parts:

1. **Label**: Plain business metric name (`12px–14px`, sentence case).
2. **Value**: Scaled by size rather than heavy boldness — `>= 2.5x` body font size (e.g. `36px` over `14px` body), `font-weight <= 500` (400 or 500; on stock Windows GPUI DirectWrite follow the two-weight rule in [gpui-windows.md](gpui-windows.md) using `FontWeight::NORMAL`), and `font-variant-numeric: tabular-nums`.
3. **Scope, period, or unit**: Explicit timeframe and unit (`Last 30d`, `Q4 FY26`, `CNY`, `%`, `p95 ms`).
4. **Comparison baseline**: Concrete delta against prior period, plan, or target (`+4.2% vs. prior 30d`, `92% of Q4 target`) with colour polarity matching business meaning (rising cost, churn, or latency is negative, not green).
5. **One-line interpretation**: One concise sentence explaining what the delta implies for the operator.

- **Missing baseline rule (Gate `46a`)**: When real comparison or target data is unavailable, render a visible marked slot (e.g. `[baseline pending]` or `[待补对比基准]`) and list it in the report per Gate `46a` and [anti-slop.md](anti-slop.md) section 7. **Never invent a plausible percentage, delta, or target.**
- **Existing gate ownership**: Gate `3` owns merging metric tiles that are read together and binding each record to its actions; `DA3` owns type-size count (`<= 5` sizes per screen); `DA1` owns banning copy that restates its heading or button.

- **Do:** Render `Monthly Net Margin` · `36px` weight `400` `tabular-nums` `24.8%` · `Last 30d` · `-1.4 pp vs. Q3 target` (risk token) · `Driven by freight surcharge in East region`, or `[baseline pending]` when no benchmark exists.
- **Don't:** Display an isolated `700`-weight `24.8%` with no timeframe, no baseline, no explanation line, green colour on a `+18%` cost increase, or a fabricated `+12.5% YoY` figure.

## 5. Explanation Chain

When presenting a gap, forecast, variance, or validation result, decompose the figure into an **Explanation Chain**:

`baseline or target -> itemised drivers -> result + one-sentence conclusion`

Example:
`Q4 Target 100.0k -> Organic +14.2k, Churn -6.8k, Promo +2.1k -> Actual 109.5k (+9.5%)`
Conclusion: `Organic growth offset churn by 7.4k, keeping Q4 9.5% ahead of target.`

- **Do:** Pair every variance, forecast, or check summary with its starting baseline, `2–5` itemised drivers using `tabular-nums`, the resulting total, and one plain conclusion sentence.
- **Don't:** Print a bare forecast or pass/fail total (`109.5k` or `Score: 78`) without showing the baseline and contributing parts that produced it.

## 6. Three Row Templates

Reuse three predictable row structures across lists, detail panels, and sidebars instead of inventing ad-hoc card grids:

| Template | Anatomy | Layout & token anchor |
| --- | --- | --- |
| **Two-line text unit** | Primary title/value (`--color-ink`, `14px`) + secondary metadata (`--color-ink-muted`, `12px–13px`) | Vertical `gap: 2px–4px`; zero extra wrapper border |
| **List row** | Leading icon chip (`28px–36px`, `--surface-inset`, `--radius-inset`) + two-line text unit + trailing right-aligned value or single action | `min-height: 44px`; optional `1px solid var(--border-hairline)` bottom divider between sibling rows |
| **Key-value row** | Left-aligned secondary label (`--color-ink-muted`) + right-aligned primary value (`--color-ink`, `tabular-nums`) | `justify-content: space-between; gap: 16px`; optional `1px` hairline when a block has `> 4` rows |

- **Contrast floor (Gate `40`)**: Secondary metadata and key-value labels (`--color-ink-muted`) must still meet WCAG 2.2 AA `>= 4.5:1` against `canvas`, `card`, and `inset` per Gate `40` in [anti-slop.md](anti-slop.md).

- **Do:** Keep `--color-ink-muted` at `>= 4.5:1` on both `--surface-card` and `--surface-inset`, right-align numeric values with `tabular-nums` in key-value rows, and keep list rows at `>= 44px` hit height.
- **Don't:** Drop secondary labels below `4.5:1` contrast (e.g. `#9CA3AF` on `#FFFFFF` at `2.54:1`), center-align numeric columns, or wrap every list item inside its own bordered card.

### Dense records

If finding the next amount or status requires scanning each row afresh, line up those fields and the repeated action across records. Group short facts on a common baseline. Give variable descriptions and long translations their own wrapping line. At the narrowest width, stack consistently and keep the label with each value in reading and focus order.

Use the existing [spacing roles](spacing-gestalt.md) first. Add a hairline only where adjacent groups still blend together, then a local surface tint for a distinct region if needed. Keep already legible rows unboxed. Repeat the comparison in dark mode and at text zoom. Users should be able to tell [similar files](typography-system.md#distinguishing-similar-identifiers) apart, read both complete amounts and [activate the same row](typography-system.md#moving-click-targets) after selection.

## 7. Charts: Reference-Faint, Current-Solid

Differentiate reference context from live performance at a glance:

- **Reference-faint, current-solid**: Render historical, target, or planned series in a faint tint (`15%–30%` opacity or light neutral fill) or diagonal hatch pattern (use hatching only on bars `>= 16px` wide; fall back to flat faint tint on bars `< 16px` to prevent moiré); render current/actual series in `100%` solid fill.
- **Target & `"Now"` markers**: Draw targets as dashed reference lines (`stroke-dasharray: 4 4`). On time-series timelines that combine actuals and forecasts, place a vertical `"Now"` marker line separating observed history from projected periods.
- **Chart for perception, table for precision**: Pair unit charts, sparklines, or simplified trend charts with an aligned detail table whenever operators must inspect exact values.
- **Cross-chart entity lock**: Bind the same entity or category to the same semantic series token across every chart in the view.
- **Pointer to `scene:bi`**: Axis-truncation rules, non-color-only red/green status cues, tooltip completeness, and chart-type selection stay in `scene:bi` (read via `python "<skill-dir>/scripts/design_catalog.py" show scene:bi`, or `py -3` on Windows; the catalog file remains byte-unchanged).

- **Do:** Paint prior-period bars at `20%` tint, current-period bars at `100%` solid fill, target lines as `4 4` dashes, a vertical `"Now"` divider between actuals and forecast, and keep `East Region` on `--series-1` in every chart.
- **Don't:** Render last year, plan, and actuals at identical `100%` saturation, hatch `6px`-wide sparkline bars, reassign entity colours between adjacent charts, or force users to hover a unit chart to read exact numbers when a table belongs beside it.

## 8. Page-Type Optional Patterns

Select only the pattern that matches the view's metric count and task structure:

1. **Heading + one-line numeric summary (`<= 2` headline metrics)**: Fold `1–2` metrics directly into the page header or a single numeric summary sentence instead of rendering sparse half-empty KPI boxes.
2. **Segmented KPI strip (`3–6` headline metrics read together)**: Combine `3–6` related metrics into one horizontal `card` divided internally by `1px` vertical hairlines (consistent with Gate `3` in [anti-slop.md](anti-slop.md)).
3. **Progressive disclosure in task lists**: Expand the first (highest-priority) item by default with its primary and secondary actions; collapse remaining rows to compact list rows and fold overflow beyond `3–5` items behind an explicit `"N more"` control (consistent with `DA5`).
4. **AI insight card**: Fixed three-part anatomy — `1` conclusion sentence + `<= 3` evidence numbers + `1` action. An AI insight card **counts toward the view's single Focal Budget slot (`<= 1` per view)**.
5. **Three-tier button hierarchy**: Primary filled (`<= 1` per view, owned by Gate `F4` in [anti-slop.md](anti-slop.md)), secondary tinted or outlined, and tertiary ghost/text-only.

- **Do:** Use a single segmented KPI strip for `4` co-read metrics, expand only item #1 in a 9-item queue with `"6 more"` below, and cap an AI insight card at `1` conclusion, `<= 3` evidence numbers, and `1` action inside the view's `1`-focal budget.
- **Don't:** Draw two oversized KPI cards when a header summary sentence suffices, expand all `9` queue rows with duplicated button bars, or stack two gradient AI insight cards in the same viewport.

## 9. Never Copy (Mockup-Specific Anti-Patterns)

Presentation mockups often carry exhibition styling that degrades real product workbenches. Never adopt these as defaults:

- **Presentation outer frames and device bezels**: Marketing canvases, mock browser bars, or phone frames around a running workbench (also gated by `47a` and `47b` in [anti-slop.md](anti-slop.md)).
- **Showcase accent pairs as universal defaults**: Treating one designer's accent pair as the default palette instead of using the project's `DESIGN.md` tokens or colourway dial.
- **Decorative stickers and floating emoji badges**: Non-functional stickers, confetti, or emoji icons on operational cards (`30a`, `66`).
- **Gradient marketing CTA buttons inside operational workbenches**: Multi-stop promotional gradients on routine action buttons (`2a`).
- **Blurred glow orbs and ambient halos**: Radial colour washes or glowing backdrops behind text/cards (owned by Gate `29` in [anti-slop.md](anti-slop.md)).
- **Monospace or tracked-uppercase labels on ordinary UI text**: Using mono or `text-transform: uppercase; letter-spacing > 0.03em` on routine captions, meta rows, or table heads (owned by Gates `64` and `67` in [anti-slop.md](anti-slop.md)).
- **Low-contrast weak gray text**: Secondary metadata below `4.5:1` contrast (owned by Gate `40` in [anti-slop.md](anti-slop.md)).

- **Do:** Keep operational surfaces grounded in the project's `DESIGN.md` palette, solid action fills, sentence-case body-face labels, and `>= 4.5:1` secondary ink.
- **Don't:** Copy presentation borders, showcase accent pairs, stickers, gradient CTA buttons, glow orbs (`29`), tracked-caps/mono labels (`64`/`67`), or washed-out gray captions (`40`) from reference mockups.

## 10. Ownership Boundaries, Sources & Limits

### Ownership boundaries

- [spacing-gestalt.md](spacing-gestalt.md): sole owner of the **4px Spacing Scale**, **Gestalt Spacing Hierarchy**, default `theme:*` `--space-*` fallbacks, and 4-step **Spacing-First Triage** (`DA9`).
- [sidebar-architecture.md](sidebar-architecture.md): owns four-zone **Workbench Sidebar Anatomy**, **Ballast Widget** discipline, **Badge-Count Decoupling**, and translucent sidebar regimes; this file keeps **Surface Tier**, **Focal Budget**, **Metric Context**, and **Explanation Chain**.
- [anti-slop.md](anti-slop.md): sole owner of all gate IDs, tiers, waivers, and judged checklist items — preserving `DA1`, `DA3`, `DA4`, `DA5`, `DA9`, `F4`, and Gates `2a`, `3`, `4`, `29`, `40`, `46a`, `64`, `67` without altering `slop_check.mjs` exit codes (`0` / `1` / `2`).
- [craft-polish.md](craft-polish.md): sole owner of selective feedback, overlay, typography, streaming, and surface micro-polish — entered only after spacing and information-hierarchy passes hold.
- `assets/catalog/scenes/analytics/bi.md` (`scene:bi`): byte-unchanged catalog entry owning the four-layer BI architecture, chart-type selection, axis-truncation rules, and non-color-only status cues.
- `ADR-0006`: no new catalog entries (the 205 visible / 206 total catalog entries stay byte-identical), no mechanical focal/saturation scanner in `slop_check.mjs`, and no `validate` radius rule.

### Clean-room sources & precedents

- **Observation material (clean-room)**: Distilled from `12` cross-industry B-end showcase mockups (plus `1` duplicate image) published in WeChat public account 「随心系」 reproducing 《【B端】如何让Ui界面赏心悦目？》(credited to "优设AIGC"). Used strictly as observation material with zero copied images, copy, or code; original copyrights belong to their respective authors. Five mockups suspected to share one designer were downgraded under the generalization threshold: only patterns recurring across unrelated domains became rules, single-mockup layout proportions remain test fixtures only, and exhibition styling stays in section 9 (Never Copy).
- **Precedent ledger (source-checked 2026-12-16; `rating evidence unavailable`)**:
  - `wshobson/agents@kpi-dashboard-design` (MIT): adopted KPI tiering and the `5–7` headline ceiling; omitted department KPI encyclopedias and SQL troubleshooting.
  - `wondelai/skills@refactoring-ui` (MIT): adopted size/weight/colour three-lever hierarchy and grayscale-first pass; omitted 10-point scoring rubrics.
  - `owl-listener/designer-skills@visual-hierarchy` (MIT): adopted four-level hierarchy and `>= 1.5x` size separation; omitted generic F/Z-pattern prose.
  - `pbakaus/impeccable@arrange`: target `SKILL.md` not located in repository tree (`missing evidence`).
- **First-party synthesis**: **Surface Tier** vs. Gate `4` boundary, **Focal Budget** action-vs-risk separation, and **Metric Context** anti-fabrication linkage to Gate `46a`.
- **Evidence boundary (`missing evidence`)**: Static reference checks, contract tests, and waiver fixtures prove structural reachability and registry parity only. Live model-output comparisons and human blind aesthetic evaluations remain `missing evidence` until executed and recorded.
