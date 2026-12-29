# Typography System, Mixed-Script Orphan-Unit Binding & Font Hygiene

Use this on-demand reference when authoring typography tokens, sizing responsive type scales, fixing narrow-viewport text overflow or mixed CJK/Latin orphan characters, budgeting Web font loading (`<= 200 KB`), aligning cross-stack desktop font weights, or auditing typography without turning a review into an unrequested redesign.

> All CLI examples below use `<skill-dir>` as a placeholder for the literal skill directory announced when `design-atlas` loads. On Windows, substitute `py -3` if `python` is unavailable. HTML tag examples in prose and project **Design Contracts** (`DESIGN.md`) are written inside inline code spans or fenced code blocks.

## 1. Measured-vs-Preferred Typography & Audit ≠ Redesign Boundary

Separate **objective, verifiable typographic violations** from **subjective aesthetic preferences** before filing an audit finding or changing tokens:

| Layer | What belongs here | Action rule |
| --- | --- | --- |
| **Measured (Objective Violations)** | Fixed-unit `line-height` (`px`/`rem`/`em`/`pt`/`%`), body or wrapping `>= 3`-line explanatory copy with `line-height < 1.4` (or lacking WCAG 1.4.12 `1.5` headroom), `100–300` thin weights `< 18px`, unconstrained long-form measure, mobile `<input>` `< 16px` causing iOS Safari auto-zoom, missing `font-variant-numeric: tabular-nums` on dynamic/aligned numbers, faux bold/italic from missing font weights, low-level `font-variation-settings` / `font-feature-settings` raw tags overriding high-level CSS properties, or `> 200 KB` initial font transfer. | Always flag and fix; anchor every finding to a concrete selector, pixel/ratio value, or observable failure. |
| **Preferred (Subjective Heuristics)** | Typeface pairing taste, exact scale ratio choice (`1.200` vs `1.250`), display tracking nuance, stylistic OpenType sets (`ss01`–`ss20`). | Report **only** when the implementation contradicts the project's declared **Design Contract** (`DESIGN.md`). |

- **Audit ≠ Redesign**: In a read-only audit or targeted bug fix, **never propose swapping the project's font family** or rewriting a clear existing scale unless the user explicitly asks for a redesign or the face fails a Measured legibility / licensing rule.

- **Do:** Flag fixed `line-height: 20px`, `12px` mobile `<input>` fields, `300`-weight `14px` body copy, and faux bold synthesized from a missing `600` face as objective Measured defects while respecting the project's existing font family during an audit.
- **Don't:** Tell a team to abandon their working sans-serif font family during a typography audit or report subjective tracking preferences when `DESIGN.md` states no rule against them.

## 2. Density-Calibrated Modular Type Scale, Hierarchy Restraint & Fluid Convergence Guard

Choose one **Modular Type Scale** ratio by interface density and bundle every semantic role into a single atomic `(size, line-height, weight)` decision:

| Interface Density / Surface | Ratio Range | Scale Name | Typical Usage |
| --- | --- | --- | --- |
| **Data-dense workbench** (BI, tables, trading, IDE, admin) | `1.067–1.125` | Minor Second – Major Second | Tight step separation keeping dense dashboards compact without dropping body below `14px` |
| **Standard product UI** (SaaS apps, settings, forms, docs) | `1.200` | Minor Third | Balanced hierarchy across headings, cards, controls, and reading copy |
| **Editorial & marketing** (articles, landing pages, product stories) | `1.250–1.333` | Major Third – Perfect Fourth | Clear headline contrast and comfortable section rhythm |
| **High-drama display** (hero posters, launch showcases) | `1.414` | Augmented Fourth | Reserved for top-level hero display; pair with tighter smaller steps for body UI |

### Hierarchy Restraint & Small-Viewport Compression

- **New-build defaults (`<= 4` stops & `H1–H3`)**: On new screens, target `<= 4` distinct size stops per view and keep heading semantics within `H1–H3`. Needing `H4–H6` inside a single UI screen is an information-architecture complexity smell—simplify section nesting before minting more heading sizes.
- **Existing-page audit alignment (`DA3`)**: When auditing existing pages, preserve `DA3`'s existing ~5-size ceiling and editorial / data-dense exceptions in [anti-slop.md](anti-slop.md); do not fail a readable existing dashboard merely for using 5 distinct sizes.
- **Small-viewport compression**: Below `768px`, compress **top-level display and heading steps only**. Never shrink body copy below the `14px` (`0.875rem`) floor (`16px` preferred for long-form reading).

### Fluid Convergence Guard

- Apply fluid `clamp()` sizing **only to top-level display or hero headings**, always including a `rem` base term (for example `clamp(1.75rem, 1.2rem + 2vw, 3rem)`) so `200%` browser text zoom still scales the heading. Never use pure `vw` (`font-size: 4vw`), which breaks user zoom accessibility.
- Keep body copy (`14px`–`16px`) and adjacent small roles (meta, labels, `h3`/`h4`) at **fixed sizes** (or discrete breakpoint steps). Assigning independent `clamp()` slopes to adjacent small tiers causes intermediate viewports (`768px`–`1024px`) to converge or invert sizes (`h3` colliding with `body`).

- **Do:** Pick `1.125` for a data workbench or `1.200` for a SaaS app, bundle each role as `(size, line-height, weight)`, limit new views to `<= 4` size stops / `H1–H3`, and restrict `clamp()` with a `rem` base term to hero/display headings while keeping body (`>= 14px`) and adjacent small tiers fixed.
- **Don't:** Put independent `clamp()` slopes on `h2`, `h3`, `body`, and `caption` so they collide at `820px`, use pure `vw` font sizes that resist browser zoom, or shrink body text to `12px` on mobile to make a hero fit.

## 3. Measure × Leading × Size Coupling & Modern CSS Typography Hygiene

Couple line length (**measure**), unitless `line-height` (**leading**), and font size together:

| Text Role / Column Width | Target Measure | Unitless `line-height` | Notes & Floor Boundary |
| --- | --- | --- | --- |
| **Narrow body column / card copy** | ~`45ch` | `1.4` | Minimum `1.4` for body and wrapping `>= 3`-line explanatory copy |
| **Standard body / article copy** | `55–66ch` | `1.5` | Leaves headroom for [WCAG 1.4.12][spec-wcag-1412] (`1.5x` line-height override) |
| **Wide reading column** | `75ch` (cap) | `1.6–1.7` | Longer lines require wider vertical tracking so eyes re-acquire the next line |
| **Large / display / section headings** | Short (`1–2` lines typical) | `1.1–1.25` | Tighten as size rises with zero ascender/descender collision; wrapping uppercase headings keep Floor Gate `55a` (`>= 1.0`) |

- **Heading vs. multi-line description boundary**: A 2-line `32px` section heading at `line-height: 1.2` is **compliant** (no line collision, `>= 1.0` Floor `55a`); a 3-line `14px` card description at `line-height: 1.2` **violates** the `>= 1.4` body / wrapping `>= 3`-line explanatory rule and clips under WCAG 1.4.12 user overrides (`1.5x` line-height, `0.12em` letter-spacing, `0.16em` word-spacing, `2x` paragraph spacing).
- **Unitless `line-height` always**: Never declare fixed `px`, `rem`, `em`, `pt`, or `%` line-height tokens (fixed values inherit rigidly and collide when text scales or wraps).

### Dense workbench hierarchy

Open the [offline handover desk](../assets/reference/dense-hierarchy/index.html). In a read-only diagnosis, give the observations and smallest proposed change. Leave the project untouched.

1. **Find the owner.** Ask which switch sends only the highest-priority alert. Compare equal and grouped spacing with the arrow keys. Keep text, type, ink, indentation, dividers, controls and current values fixed. Measure title bottom to description top and description bottom to next title top. Record the actual choice, then verify the accessible description and the log after Space. If readers pair the wrong items, try a smaller inner gap and larger outer gap first. Fix a wrong control association separately.
2. **Respect roles.** Headings identify sections, labels name controls, logs record events, and long replies need room for several lines. Keep readable existing dense scales and DA3 exceptions. A fifth size or equal gaps alone prove no defect. Keep body copy at least `14px`. Preserve native role and weight restrictions, including Windows GPUI, when adapting a Web observation.
3. **Test the same text.** Change only width, then leading, then paragraph gap. Record rendered widths, actual line counts per script, gaps and any clipped tails in “logging” and “pickup”. For horizontal text, `ch` follows the advance of “0” and `ic` that of “水”, possibly from a fallback face. If metrics are unavailable the estimates are `0.5em` and `1em` respectively. Supply a bounded `rem` or `em` width before unsupported units. Neither unit guarantees a character count. [CSS font-relative lengths](https://www.w3.org/TR/css-values-4/#font-relative-lengths)
4. **Retest.** At narrow widths, 200% zoom and with text spacing overrides, check the full note, next control and focus. If content clips, let the row grow and wrap before changing size. Press Enter on 复位 and verify the initial values, log, line breaks and focus on 等距. See [browser observations and replay](../reports/215.md).

Report lost content, wrong associations or inaccessible actions as measured failures. Treat a clearer rhythm with both tasks successful as a preference. Without rendering or actual task evidence, mark fit or attribution unverified. Keep native behavior and population-wide reading speed outside the browser result.

### Modern CSS Typography Hygiene & Quick-Fix Matrix

| Objective Rule | High-Level Standard Mechanism | Anti-Pattern to Avoid |
| --- | --- | --- |
| **No thin weights below `18px`** | Keep `< 18px` text at `font-weight >= 400` (`100–300` restricted to large display `>= 18px` with verified contrast). | `14px` body or `13px` labels at `font-weight: 300`. |
| **High-level CSS properties first** | Use `font-weight`, `font-variant-numeric: tabular-nums`, and `font-optical-sizing: auto`. | Writing raw `font-variation-settings: "wght" 600` or `font-feature-settings: "tnum"` (breaks fallback fonts and wipes inherited features). |
| **Real weights & narrow `font-synthesis-*`** | Load every weight and italic actually used; apply targeted `font-synthesis-weight: none` / `font-synthesis-style: none` only after confirming the fallback chain supplies genuine faces. | Relying on browser faux bold/italic, or applying blanket `font-synthesis: none` across mixed CJK/Latin stacks without verified bold glyphs. |
| **Tight container optical trim** | Progressively enhance buttons, pills, and badges with `@supports (text-box: trim-both cap alphabetic)` (`text-box-trim` / `text-box-edge`). | Hardcoding asymmetric magic pixel paddings (`padding-top: 7px; padding-bottom: 5px`) to compensate for cap-height shift. |
| **Crisp link underlines** | Pair `text-decoration-thickness: from-font` with `text-underline-offset: 0.15em–0.2em` and `text-decoration-skip-ink: auto`. | `border-bottom: 1px solid` hacks that cut through descenders or break multi-line wrapping. |
| **iOS mobile `<input>` anti-zoom (`16px`)** | Keep mobile `<input>`, `<select>`, and `<textarea>` at `>= 16px` directly; if strict visual compactness is required, render the control at `16px` inside a scaled wrapper (`transform: scale(0.875)` with inverse width) instead of shrinking font-size below `16px`. | Setting `14px` or `13px` directly on mobile `<input>` elements, triggering iOS Safari viewport auto-zoom. |
| **Root smoothing & text selection** | Declare font-smoothing (`-webkit-font-smoothing` / `-moz-osx-font-smoothing`) once at `:root`/`html` only if intentional; keep body/UI copy selectable. | Toggling font-smoothing per component or putting `user-select: none` on `body`, cards, tables, or error messages. |

- **Do:** Use unitless `line-height` (`1.4–1.7` for body and `>= 3`-line descriptions with WCAG 1.4.12 headroom; `1.1–1.25` for headings), `font-weight >= 400` below `18px`, high-level CSS properties (`font-weight`, `font-variant-numeric: tabular-nums`, `font-optical-sizing: auto`), targeted `font-synthesis-weight`/`font-synthesis-style`, `from-font` underlines, and `>= 16px` mobile `<input>` sizing (or scaled wrapper).
- **Don't:** Declare fixed `px`/`rem` line-heights, use `font-variation-settings` where `font-weight` works, drop mobile `<input>` below `16px`, spray `font-smoothing` per component, or disable text selection globally with `user-select: none`.

## 4. Slot Overflow Three-Step Honest Fix & Truncation Isolation

When narrow containers cause text overflow, respect the priority chain in [design-system-core.md](design-system-core.md) (**"Reduce columns before you scale components down"**) and the protected **Keep** list in [restyle.md](restyle.md) / [anti-slop.md](anti-slop.md):

1. **Direct skip to parent column reduction / layout reflow** whenever ANY of these hold:
   - The slot carries **Keep-list protected copy** (prices/fees, error messages, input limits/formats, consent/legal text, risk or irreversible-action warnings);
   - Text has already reached the `14px` body floor (or `16px` mobile `<input>` floor); or
   - Fixing overflow would require scaling down an entire component.
   In all three cases, **skip copy shortening and size reduction immediately**—reduce parent columns (e.g., 3 columns → 2 → 1) or reflow the parent layout.
2. **Three-Step Honest Fix (local, non-protected slots with size headroom only)**:
   - **Step 1 — Shorten copy**: tighten redundant filler wording without dropping domain facts.
   - **Step 2 — Step down one scale tier**: move one declared token step down within the **Modular Type Scale** while staying `>= 14px` for body roles.
   - **Step 3 — Adjust parent column count / layout**: widen the track or drop a column so content breathes without overflow.
3. **Identifier vs. Explanatory Copy Truncation Isolation (Floor Gate `DA2`)**:
   - **Identifiers only** (file names, UUIDs, commit SHAs, email addresses, long URLs) may use `min-inline-size: 0` + `overflow: hidden; text-overflow: ellipsis; white-space: nowrap`, **strictly paired with a full recovery path** (detail view, focus+hover accessible tooltip, or copy action).
   - **Explanatory copy** (warnings, prices, descriptions, status reasons, error details) must **never** be ellipsized—wrap cleanly or reduce columns so zero decision-critical meaning disappears (aligned with Floor Gate `DA2`).
4. **Dual-line stacked slots (Label + Description)**: When stacking a label and a secondary description inside one slot, separate the two lines using **font-weight** (`600` vs `400`) and **ink luminance** (`ink` vs `muted`, both `>= 4.5:1`) rather than pushing description size below `14px` or rendering both lines in identical muted grey.

- **Do:** Skip directly to parent column reduction for Keep-list copy, floor-bound text, or whole-component tightness; apply shorten → one-step-down → reflow only on non-protected slots with headroom; confine ellipsis + `min-inline-size: 0` to recoverable identifiers; separate stacked labels and descriptions via weight and ink contrast.
- **Don't:** Truncate error messages, pricing disclaimers, or status explanations with `text-overflow: ellipsis`, shorten legal/Keep-list text to squeeze a 4-column card row, or drop stacked card descriptions to `11px` grey text.

### Distinguishing similar identifiers

When two rows look identical, compare the original strings and the rendered slots. Keep the full amount, sign, currency, unit and decision status visible. Give them a separate row if necessary. Let the identifier track shrink before sacrificing an action or its focus ring.

- Measure the **full** label in the space available without a disclosure control. On Web compare its intrinsic width with the usable inline size after fonts settle. Recheck on resize, zoom, data or language changes. Measuring an already shortened label or reserving a permanent button can make the result oscillate or stick. If everything fits, show it unchanged and remove redundant hints and tab stops.
- On real overflow, preserve the distinguishing **tail** of same-prefix filenames, including the part before a shared extension. For a serial, retain the head and check digits at the end. Elide only a shared middle at grapheme boundaries. If the remaining values still collide, widen or reflow. Use one accessible name from the full source. Offer selectable, exact text via keyboard and touch, e.g. a labelled disclosure with focus return. Hover alone leaves both paths stranded. Respect existing masking and copy permissions.
- For an indivisible value wider than its own row, allow local keyboard and touch scrolling. Hint only at a side with more content. Compare the two content edges against the clip after scrolling, resizing and changing direction, including RTL. At the start show only the far cue, in the middle both, at the end only the near cue, and when it fits neither. Keep cues outside text and hit areas. Native scrolling without decoration is a safe fallback.

### Moving click targets

When the next action slides away during an update, fix the viewport, scroll offset, locale and row identity. Record its rectangle and a point just inside the vulnerable edge. Change **one state at a time**, then combine them. Compare the bounds during and after each change. Hit-test and activate at the original point with a safe sample action, verify the same command on the same row and check keyboard focus. A page-wide layout score can miss a wrong click.

| Trigger | Smallest local reservation |
| --- | --- |
| Media decodes or async data arrives | Match placeholder and final image aspect ratio, text tracks and insets. Preserve the slot on error. |
| Busy label or bold selection pushes a neighbour | Size for the wider translated state including spinner and real weight. Keep one accessible label. An existing selection tint can avoid changing metrics. |
| Inline validation moves the actions | Reserve room for the expected wrapped message. Longer errors must still grow in flow. Move the action group above unpredictable detail if needed. |
| Font swaps or a scrollbar appears | Compare actual fallback and loaded line boxes. Match metrics or reserve the larger extent. Use a stable gutter for classic scrollbars where supported, skip extra padding for overlays. |
| A price crosses a digit boundary | Measure the widest formatted sample including sign, separators and decimals. Tabular figures equalize individual digits only. Align the value to the end of a reserved track. |

Avoid freezing every row to the tallest possible translation. If the targets already hold, keep the fluid layout. Test the smallest supported width, text zoom, light and dark. For Web and Tauri WebView inspect client rectangles and hit targets within the document. Verify window changes separately in Tauri. For GPUI use shaped text and hit bounds, for AppKit use the control's fitting size and hit test, and for Native Shell check the active renderer's layout and input path. Without reliable measurement prefer natural flow, full rows and native scrolling. Record untested hosts separately.

## 5. CJK Mixed-Script Typography & Orphan-Unit Binding

Mixed Chinese/English product UI fails most visibly at narrow widths when a numeral detaches from its currency or unit—for example, `"蓝牙耳机 Pro X2 限时 299 元"` narrowing from `390px` to `320px` and dropping `"元"` alone onto the next line.

### Orphan-Unit Binding Rules

- **Localized numeral + unit binding**: Bind the numeral and its immediately attached short unit, currency, or status suffix locally (for example `<span class="nowrap-unit">299 元</span>` with `white-space: nowrap` on `299 元`, `10 kg`, `99.9%`, `3 天`) so `"299 元"` wraps as an indivisible unit when `390px` narrows to `320px` while surrounding CJK/Latin words break naturally.
- **CJK long-form measure & leading**: Set Chinese long-form reading columns to `28–40` full-width CJK characters per line paired with unitless `line-height: 1.6–1.8` (wider than Latin `1.5` because square Han glyphs have denser visual mass and no ascender/descender air).
- **Script metadata & bidi isolation**: Always declare accurate `lang` (`lang="zh-CN"`, `lang="en"`) and `dir` attributes, and wrap user-supplied or mixed-direction inserts (usernames, filenames, SKU codes, RTL snippets) in `<bdi>` so punctuation and numerals never reorder unexpectedly. Always write HTML tag examples like `<bdi>`, `<br>`, and `<input>` inside inline code or fenced blocks in documentation and `DESIGN.md`.
- **Wrapping enhancements & hard bans**:
  - Reserve `text-wrap: balance` strictly for short headings (`<= 3–4` lines); use `text-wrap: pretty` as an optional progressive body enhancement, never as a substitute for **Orphan-Unit Binding**.
  - **NEVER** apply global `word-break: keep-all` on Chinese prose (breaks line-wrapping at `320px` and causes severe ragged edges or horizontal overflow).
  - **NEVER** manually inject ASCII spaces between Chinese and Latin characters in source copy (use natural script typography or progressive CSS `text-autospace` instead).
  - **NEVER** hardcode `<br>` tags to fix an orphan at a single width (it immediately produces broken mid-line wraps at other viewports).

````html
<!-- Good: localized Orphan-Unit Binding preserves natural CJK wrapping at 390px -> 320px -->
<p lang="zh-CN" class="promo-line">
  蓝牙耳机 <bdi>Pro X2</bdi> 限时 <span class="nowrap-unit">299 元</span>
</p>
````

- **Do:** Bind numerals with short units/currencies locally (`299 元`, `10 kg`) via **Orphan-Unit Binding**, use `28–40` full-width characters and `1.6–1.8` line-height for Chinese long-form reading, declare `lang`/`dir` and wrap mixed inserts in `<bdi>`, and test `390px` → `320px` line breaks.
- **Don't:** Set global `word-break: keep-all`, type manual spaces around Latin tokens in Chinese copy, insert hardcoded `<br>` tags to patch orphans, or apply `text-wrap: balance` to long multi-line paragraphs.

### Mixed-script line breaks

Open the [offline punctuation, spacing and wrapping comparison](../assets/reference/mixed-script/index.html). For a **read-only diagnosis**, report the observed defect, preference and missing evidence separately. Keep the project's copy, fonts, direction and links. Suggest one local change with its downside and a retest. Leave project files and the Design Contract untouched.

- **Full stop.** Compare the same short centred heading with its box centre marked. Wait for the actual face and check its punctuation. Only if a final full-width stop leaves visible space on the right *and* the heading looks left-heavy, try shifting this single horizontal LTR line within its spare room. The demo estimates half the mark's trailing ink gap. Judge by eye. A centred or tightly fitted mark, uncertain face, line wrap or changed direction calls for natural centring. Never assign a global negative margin.
- **Breaks.** At 320, 390 and a recorded wider content width (640 px here), compare natural flow with just the fixed phrase protected. Record every line ending and check all following lines for new gaps, isolated marks or overflow. Revert unnecessary protection. Let lists and input wrap naturally. Keep only short quantities together. Allow a long link to wrap visually or a long identifier to scroll locally with keyboard access. Never freeze a whole paragraph.
- **Spacing and copy.** Compare CSS `text-autospace: normal` against natural spacing on the same string. Measure the actual change, repeat with authored spaces, and check the unavailable path. If unsupported, ineffective or doubled, leave natural spacing. Do not pad or rewrite the source. Select and paste code, URLs, identifiers, bidirectional text, amounts and units into plain text. Check every character in logical order, including punctuation and original spaces.

Use Tab, Space and arrow keys, then activate 复位 and verify both settings and rendered results. Check narrow screens again. The [browser record and replay](../reports/214.md) separate actual observations from simulated fallback. Native layouts need their own evidence.

Narrow a short heading and a paragraph using the actual locale, fonts and type scale. Check that a closing mark such as `，` does not start a line and that `《` does not end one. Try language-aware line breaking (e.g. `line-break: strict` for Chinese when needed). Keep ordinary native wrapping when optional balancing or punctuation controls are unavailable. Recheck the long translation at text zoom.

Compare the baseline of Latin digits, Han text and the unit after fallback and final fonts load. Prefer a shared text baseline over centring separate boxes. Use tabular figures for changing values if the face supplies them. Otherwise reserve the measured width and retain the project's face. Keep `INV-27-A9`, `−¥1,000.00` and `sum(x)` intact. Wrap around each token, never force breaks inside it. For exact copy, bind visually with a local nonwrapping span and leave source characters, spacing and direction intact. Verify the selectable value against the original.

## 6. Typeface Selection, Pairing, `<= 200 KB` Web Font Budget & Commercial Licensing

### Two Contexts, Legibility & Pairing

- **Two Contexts**: Separate **Type for a moment** (hero displays, editorial headlines, wordmarks where silhouette and voice lead) from **Type to live with** (UI chrome, body prose, tables, logs where long-session reading comfort leads).
- **Glyph legibility checks**: Before committing a body or code face, inspect ambiguous glyph groups (`Il1`, `O0`, `rn` vs `m`), check moderate-to-generous x-height, and test against real mixed Latin/CJK/numeric copy rather than Lorem Ipsum.
- **Pairing anti-collision**: Pair roles with clear structural contrast (e.g., editorial serif display + clean sans body, or one superfamily separated by size/optical/weight contrast); never pair two near-identical neo-grotesques.

### Inline code size and baseline

When code looks larger at the same 16px, check the actual faces first. In the [offline proof](../assets/reference/inline-size/index.html), compare the Latin x-height, the ink of the Han character `校` and the digits against the same body. The em square sets the scale. Each glyph occupies a different part of it. A Latin x-height cannot stand in for Han ink. The baseline aligns the runs while the line box reserves vertical space, including room for descenders like `gyp`.

Diagnose read-only. Compare the actual component with its Design Contract. Keep the text, body size, weight, language, family and width fixed within each trial.

1. Inspect Rendered Fonts for the Han, digit, Latin and code runs separately. Record computed sizes and weights, the faces actually used, line count and total line-box height. Unknown face or weight? Label the gap. A declared stack, a successful load or matching widths cannot identify the rendered face.
2. Use Tab and an arrow key to try one local code size step. Compare the orange baseline marks on the same line. Test a baseline shift separately, only for a visible offset. Check the next line after each change. Simulate a missing target face, then copy the code, reset and repeat at 200% and a narrow width. Compare every copied character, `Il1`, `O0`, `rn` versus `m` and the bottom of `gyp`. See the [browser observations and fallback](../reports/213.md).
3. Report clipping, collisions, changed copy or a broken contract with the failing state. If the line clips, first check its available height and overflow. A different optical proportion alone is a preference. Keep a legible pairing unless the user asks to tune it. A local adjustment of inline code has no universal ratio. For movement during font replacement, evaluate the fallback face's `size-adjust` and vertical metrics separately under the budget below.

### Web Font Performance Budget (`<= 200 KB`)

- **Strict transfer budget**: Total actual transferred font bytes on initial page load MUST be **`<= 200 KB`** (`1 KB = 1024 B`, i.e. `<= 204,800` bytes compliant; **`> 200 KB` exceeds budget**). Account per page language subset separately so unused locale subsets (e.g., lazy CJK `unicode-range` chunks not downloaded on an English route) are not charged against the initial transfer.
- **Loading mechanics**:
  - Ship `WOFF2` exclusively for modern Web delivery.
  - Preload (`rel="preload" as="font" type="font/woff2" crossorigin`) only the `1–2` critical above-the-fold faces.
  - Declare `font-display: swap` (or `optional` when zero layout shift outranks late webfont swap) alongside metric-matched system fallbacks (`size-adjust`, `ascent-override`, `descent-override`).
  - Subset cleanly via `unicode-range` by script/locale—never strip required multilingual punctuation, currency symbols, or emphasis weights (bold/italic) needed by the page.
  - Confirm readable reflow and zero clipping at `200%` browser text zoom.

### Font swaps and transfer

Start with the [offline ticket](../assets/reference/font-loading/index.html). Use Tab, arrows and Space to change one factor, then Reset and replay. The font states and coverage choices are simulated with local stacks. The width, lines and button offset come from this browser. Use the [separate HTTP and byte checks](../reports/216.md) for transfer evidence.

- **Observed movement.** Keep the text, container, zoom, locale, scroll and action fixed. Capture rendered faces, token width, line count × line height and the button rectangle on fallback, success and failure. A different shape or width alone does not establish movement. If the button moves, try reserving just the observed lines or matching fallback metrics. Recheck the original hit point, keyboard action and failed load at narrow widths. Remove unused space when the target already stays put. No pixel delta here is a universal limit.
- **One character.** Compare two cold English loads differing only by 中 in the language control. Match U+4E2D against the selected face, its actual coverage and the network request. Keep the language name and interaction. If a suitable system face already covers the mark, the same character need not download anything. Subset known fixed copy only with permission. For changing content test script ranges, punctuation, currency, real emphasis faces and missing-glyph fallback. Never remove needed text to meet a budget.
- **Read-only finding.** Give the observed cause, smallest local option, what to preserve and how to repeat. Keep aesthetic preference separate. Report absent rendered-face or transfer evidence as unverified. The existing font signal only suggests an inspection. Without browser access, preserve system fallback and leave the result open. Web observations do not establish native behavior.

### Commercial Licensing & Clean-Room Boundary

- Confirm an explicit **Webfont (`@font-face` / WOFF2) commercial license** before self-hosting or embedding any proprietary typeface; a desktop license does not grant Web distribution rights (see [brand-boundary.md](brand-boundary.md)).
- **Zero glyph copying or tracing**: Never scrape, re-host, convert, or auto-trace commercial font outlines. Custom font-creation pipelines (`make-font` class) remain strictly outside `design-atlas`.

- **Do:** Select body faces verified on `Il1`/`O0`/`rn` vs `m` with real copy, keep initial transferred fonts `<= 200 KB` (`1 KB = 1024 B`, per language subset) in `WOFF2` with `font-display: swap`, targeted `preload`, clean `unicode-range` subsetting, `200%` zoom verification, and verified Webfont licenses.
- **Don't:** Ship `> 200 KB` of full-weight desktop TTFs on initial load, preload five unused font weights, strip bold/multilingual glyphs during subsetting, or self-host unlicensed commercial brand fonts.

## 7. Zero-Conflict Cross-Rule Bridges

Typography guidance MUST stay 100% compatible with existing mechanical gates in [anti-slop.md](anti-slop.md) and native rendering constraints in [gpui-windows.md](gpui-windows.md):

### Bridge 1 — House Gate `19` (Punctuation & Dash Hygiene)

- Use an en-dash (`–`) **only** for pure numeric or date ranges (`2024–2026`, `10–20px`, `1.250–1.333`).
- **Never** insert em-dashes (`—`) or en-dashes (`–`) between English prose words (triggers House Gate `19` in `slop_check.mjs`), and **never** alter punctuation inside fenced code blocks, inline code, URLs, CLI flags, or string literals.

### Bridge 2 — House Gate `54` & House Gate `67` (Eyebrows, Uppercase, Small-Caps & Tracking)

- **House Gate `54`**: Do not place eyebrow/kicker lines above headings unless `DESIGN.md` explicitly declares an eyebrow/kicker component under `Components`.
- **House Gate `67` — three independent triggers**: On label/nav/table-header/caption/meta roles OR any text `<= 15px`, **ANY ONE** of the following triggers Gate `67` independently in `slop_check.mjs`:
  1. `text-transform: uppercase` (or typed ALL-CAPS text `<= 15px`),
  2. `small-caps` (`font-variant-caps: small-caps`, `font-variant: small-caps`, or `font-feature-settings: "smcp"`), OR
  3. `letter-spacing > 0.03em` (even on plain sentence-case lowercase text!).
- **Exact `DECLARED['67']` automatic waiver syntax in `DESIGN.md`**:
  - Either declare a frontmatter `typography.<role>` object containing **both** `textTransform: uppercase` (or `text-transform: uppercase`) **and** positive `letterSpacing` (or `letter-spacing` `> 0`), OR
  - State an explicit uppercase label rule inside `## Typography` containing both an uppercase keyword (`uppercase` / `all caps` / `small caps`) and a label-role keyword (`label` / `caption` / `tag` / `nav` / `button` / `meta`).
- **Three-way Gate `67` contrast examples**:
  - *Uppercase-only fail*: `.nav-label { font-size: 13px; text-transform: uppercase; letter-spacing: 0; }` → triggers Gate `67` even with zero tracking.
  - *Tracking-only fail*: `.table-head { font-size: 12px; letter-spacing: 0.05em; }` → triggers Gate `67` even in sentence case with no `uppercase`.
  - *Compliant declared rule*: either keep `.nav-label` / `.table-head` in sentence case with `letter-spacing: 0` (body face, no declaration needed), OR declare `typography.label: { textTransform: uppercase, letterSpacing: "0.06em" }` in `DESIGN.md` when the brand deliberately uses tracked uppercase labels.

### Bridge 3 — Dark-Mode Halation Compensation vs. `DA11` & Windows GPUI DirectWrite

- **Web & macOS (CoreText / Swift / AppKit)**: Dark-background halation or subdued-text legibility compensation may step weight to `500` (`MEDIUM`) on a real `500` face or adjust an optical `GRAD` variable axis.
- **Windows GPUI (Native DirectWrite)**: Stock Windows DirectWrite enforces the **two-weight constraint** (`NORMAL (400)` and `SEMIBOLD (600)` only; **`FontWeight::MEDIUM (500)` is BANNED** because DirectWrite falls back to blurry/thin synthesis—see [gpui-windows.md](gpui-windows.md)).
- **`DA11` × Windows GPUI intersection rule**: Headline metric / KPI values governed by `DA11` (weight ceiling `<= 500`, size `>= 2.5x` body, `tabular-nums`) **MUST stay at `NORMAL (400)` on Windows GPUI**. Compensate dark-ground legibility through larger scale (`>= 2.5x`) and higher ink luminance—never bump a `DA11` metric value to `600`. Reserve `SEMIBOLD (600)` strictly for text roles with no stricter weight cap (section headings, emphasized labels, primary button labels).

- **Do:** Restrict en-dashes to numeric/date ranges (zero English word-space dashes for Gate `19`), treat `uppercase`, `small-caps`, and `letter-spacing > 0.03em` as three independent Gate `67` triggers (declaring `DECLARED['67']` accurately only when the brand owns that style), and keep Windows GPUI `DA11` headline metrics at `NORMAL (400)` while reserving `SEMIBOLD (600)` for uncapped roles.
- **Don't:** Copy external guides that add `letter-spacing: 0.05em` to `12px` labels without a Gate `67` declaration, insert em-dashes between English words, or blindly bump Windows GPUI dark-mode KPI numbers to `500` or `600`.

## 8. Signal-Driven 10-Dimension On-Demand Audit Router & 4 Anti-False-Positive Iron Laws

During an audit or Restyle diagnosis, inspect only the dimensions activated by concrete project signals instead of dumping a flat checklist:

| # | Trigger Signal in Code / UI | Audit Dimension | Checks Activated | Severity Separation |
| --- | --- | --- | --- | --- |
| 1 | `font-size`, `h1–h6`, `clamp()` | Type scale & fluid convergence | **Modular Type Scale**, `H1–H3` / `DA3` alignment, **Fluid Convergence Guard** (no adjacent small-tier `clamp()`, no pure `vw`) | Rule-level (`clamp` collision = high; preferred ratio diff = contract-only) |
| 2 | `line-height`, `max-width`/`ch`, multi-line copy | Measure × Leading × Size | Unitless `line-height`, `>= 1.4` for body & `>= 3`-line explanations (WCAG 1.4.12 `1.5` headroom), `1.1–1.25` headings + `55a` `>= 1.0` | Rule-level (fixed px / `< 1.4` body = high; heading `1.2` = pass) |
| 3 | `font-weight`, `font-style`, `@font-face` | Weight & face integrity | No `100–300` `< 18px`, real weight/italic files loaded, zero faux bold/italic | Rule-level (`< 18px` thin weight = high) |
| 4 | `font-variation-settings`, `font-feature-settings`, `font-variant-numeric`, `font-synthesis` | Modern CSS font features | High-level CSS properties before raw tags, `tabular-nums` on dynamic digits, narrow `font-synthesis-*` | Rule-level (raw tag override / blanket `font-synthesis: none` = medium-high) |
| 5 | `<input>`, `<select>`, `<textarea>`, `390px`/`320px` | Forms & mobile zoom safety | Mobile `<input>` `>= 16px` (or scaled wrapper), zero `320px` horizontal overflow | Rule-level (iOS auto-zoom = high) |
| 6 | CJK text, `lang`, `dir`, price/unit copy, `word-break` | CJK mixed-script & bidi | **Orphan-Unit Binding** (`390px` → `320px`), `28–40` CJK measure, `1.6–1.8` leading, `<bdi>`, no global `keep-all` / hard `<br>` / manual spaces | Rule-level (orphan unit / global `keep-all` = high) |
| 7 | `text-overflow: ellipsis`, `line-clamp`, `min-inline-size` | Overflow & truncation isolation | Keep-list / column-reduction skip rule, local three-step fix, identifier vs. explanatory isolation (`DA2`), dual-line weight/ink contrast | Rule-level (truncated explanation = Floor `DA2`) |
| 8 | `@font-face`, `preload`, `fonts.googleapis.com`, `@fontsource/*`, `WOFF2` | Web font loading & licensing | `<= 200 KB` initial transfer (`1 KB = 1024 B`), `WOFF2`, `preload`, `font-display: swap`, `unicode-range`, `200%` zoom, Webfont license | Rule-level (unlicensed commercial font = hard block; `> 200 KB` = high) |
| 9 | `text-transform`, `letter-spacing`, `—`/`–`, eyebrow markup | Anti-slop cross-gate alignment | Gate `19` dashes, Gate `54` eyebrows, Gate `67` three independent triggers + `DECLARED['67']`, `DA11` weight cap | Rule-level (per owning gate tier) |
| 10 | `Cargo.toml` GPUI, Tauri WebView, macOS Swift/AppKit | Cross-stack native typography | Windows GPUI `400`/`600` + `DA11` `400`, Locale `FontFallbacks`, `FontFeatures` `tabular-nums`, `set_rem_size`, Tauri WebView & AppKit optical mapping | Rule-level (Windows GPUI `500` = hard block; unrun native items = `未验证`) |

- **Rule-level vs. category-level severity**: Keep severity bound to the individual failing rule rather than escalating one localized defect (e.g., one `13px` input) into a full-category typography rewrite.

### 4 Anti-False-Positive Iron Laws

1. **Never scan inside code blocks, inline code, URLs, or string literals**: Ignore punctuation, dashes, angle brackets, and tracking inside code or literals.
2. **Never blindly flag unconfirmed OpenType features**: Do not report missing `tabular-nums`, `ss01`, or `GRAD` unless the active font actually supports that feature/axis—otherwise record `unverified`.
3. **Never equate CSS declarations with proven rendered typography**: Seeing `@font-face` or `font-family` in CSS does not prove the font downloaded, cleared CORS, stayed `<= 200 KB`, or rendered without fallback; without network/computed/screenshot evidence, mark `unverified`.
4. **Never turn an Audit into an unrequested Redesign**: Keep read-only audits strictly diagnostic; do not recommend switching font families or re-inventing a working scale unless asked.

- **Do:** Activate only the audit dimensions matching real project signals, keep severity rule-scoped, and apply all 4 anti-false-positive iron laws (marking missing runtime/font-capability proof as `unverified`).
- **Don't:** Run all 10 dimensions blindly on a plain static HTML card, flag dashes inside code blocks, assume a CSS `@font-face` rule proves font rendering, or prescribe a font-family redesign during an audit.

## 9. Never Copy, Scope Firewall, Clean-Room Attribution, Precedent Ledger & Evidence Limits

### Never Copy (Anti-Patterns Excluded from Adoption)

- **Blanket `0.05em` uppercase tracking on small labels**: Directly trips House Gate `67` unless intentionally declared via `DECLARED['67']`.
- **English word-space em-dashes or en-dashes**: Directly trips House Gate `19`.
- **Uniform dark-mode `500` or `600` weight bumps across all text**: Breaks Windows GPUI DirectWrite (bans `500`) and collides with `DA11` (`<= 500` cap on headline metrics).
- **Global `word-break: keep-all`, hardcoded `<br>` orphan patches, or manual CJK-Latin spaces**: Shatters narrow-viewport CJK wrapping at `320px`.
- **Copying or tracing commercial font outlines / bundling 78 fragmented audit files into root prompts**: Violates commercial licensing / clean-room boundaries and bloats agent context.

### Scope Firewall & Catalog Byte-Invariance (`ADR-0012`)

- **Out of scope**: Custom font creation / glyph-fitting pipelines (`make-font` class) and single-effect creative kinetic text animation templates (`kinetic-typography` class) stay outside `design-atlas`.
- **Catalog byte-invariance**: Zero catalog entries are added or edited; all `206` visible / `207` total offline catalog entries (including superseded `style:riso`) and first-party overlays remain byte-for-byte identical to the `0.19.0` baseline (inspect entries via `python "<skill-dir>/scripts/design_catalog.py" show <id>`; `py -3` on Windows).
- **Cross-stack references**: Detailed native engine rules live in [implementation-gpui.md](implementation-gpui.md), [gpui-windows.md](gpui-windows.md), [implementation-tauri.md](implementation-tauri.md), and [implementation-macos.md](implementation-macos.md).

### Clean-Room Attribution & `qiaomu-meta` Precedent Ledger

- **Clean-room discovery leads**: `@ianneo_ai` post (`2136024654666207449`), TopInspo Typography index (6 MIT skills), and `@rch0618`'s mixed CJK/Latin orphan-unit test case (`"蓝牙耳机 Pro X2 限时 299 元"`, `390px` → `320px`) served purely as discovery and problem-framing leads; zero upstream prose, code, or font files were copied.
- **Precedent ledger (`Last verified: 2026-12-24`; `rating evidence unavailable`; all 6 upstream licenses verified first-hand as MIT)**:
  1. [`jakubkrehel/skills@better-typography`][prec-better-typography] (MIT, `2c72762`, `skills.sh` 59.5K installs, TopInspo GitHub ★12.3k): adopted Measured-vs-Preferred split, high-level CSS properties over raw tags, narrow `font-synthesis-*`, `text-box`, iOS `16px` `<input>` guard, root smoothing, `<bdi>`, and compact fix matrix; omitted unconditional `0.05em` uppercase tracking (Gate `67`) and English word-space dashes (Gate `19`).
  2. [`wondelai/skills@web-typography`][prec-web-typography] (MIT, `c85fda4`, `skills.sh` 12.3K installs, TopInspo GitHub ★2.7k): adopted Two Contexts, glyph legibility & Webfont commercial licensing, `<= 200 KB` budget, `WOFF2`/`preload`/`swap`/`unicode-range`, and three-lever hierarchy; omitted consulting-pitch copy and 10-point scorecard rhetoric.
  3. [`mblode/agent-skills@typography-audit`][prec-typography-audit] (MIT, `62166b6`, `skills.sh` 1.5K installs, TopInspo GitHub ★210): adopted signal-routed on-demand dimension loading, rule-vs-category severity separation, Audit ≠ Redesign, and the 4 anti-false-positive iron laws; omitted copying 78 fragmented rule files and external skill coupling.
  4. [`dembrandt/dembrandt-skills@modular-scale-typography`][prec-modular-scale] (MIT, `28a409a`, `skills.sh` 1.3K installs, TopInspo GitHub ★195): adopted density-calibrated modular scale, `<= 4` stops new-build default & `H1–H3` rule, Measure×Leading table, **Fluid Convergence Guard**, local three-step slot fix (bounded by core column-reduction & Keep list), and identifier/explanation truncation separation; omitted proprietary engine coupling and blanket dark-mode `500` weight bumps (Windows GPUI / `DA11` conflict).
  5. [`arla6ka/design.how@make-font`][prec-design-how] (MIT, `1ce5304`, `skills.sh` 908 / 310 same-source mirror not double-counted, TopInspo GitHub ★502): explicitly out of scope (font-creation pipeline); retained only commercial glyph zero-tracing clean-room awareness.
  6. [`arla6ka/design.how@kinetic-typography`][prec-design-how] (MIT, `1ce5304`, TopInspo GitHub ★502; deduplicated from unrelated same-name repo [`iart-ai/kinetic-typography-skills`][prec-kinetic-unrelated] 10.3K): explicitly out of scope (single-effect kinetic text template); retained only embedded-canvas reduced-motion static-frame awareness.
- **Honest evidence boundary (`missing evidence` / `未验证`)**: Static contract tests, `validate` unit tests, `signals` tests, waiver fixtures, and `evals.json` schema validation verify structural invariants, rule logic, link reachability, registry parity, and signal non-interference only. The [mixed-script browser replay](../reports/214.md) checked `临时入口` and `10 km` in containers of `320px`, `390px` and `640px`. The original `299 元` example at `390px` → `320px`, live multi-model typography rendering comparisons, blind human reading-comfort studies, physical iOS Safari `16px` zoom runs and live GPUI native font-fallback captures remain `missing evidence` / `未验证` until executed and recorded.

- **Do:** Keep all typography engineering rules in this single clean-room reference while preserving `206`/`207` catalog byte-invariance, rejecting out-of-scope font-creation and single-effect kinetic text pipelines, and labeling unexecuted runtime claims `missing evidence` / `未验证`.
- **Don't:** Copy upstream skill text or commercial glyph outlines, merge font-creation or kinetic-text templates into `design-atlas`, or present static contract checks as proof of live human reading comfort or device rendering.

[prec-better-typography]: https://github.com/jakubkrehel/skills
[prec-web-typography]: https://github.com/wondelai/skills
[prec-typography-audit]: https://github.com/mblode/agent-skills
[prec-modular-scale]: https://github.com/dembrandt/dembrandt-skills
[prec-design-how]: https://github.com/arla6ka/design.how
[prec-kinetic-unrelated]: https://github.com/iart-ai/kinetic-typography-skills
[spec-wcag-1412]: https://www.w3.org/WAI/WCAG22/Understanding/text-spacing.html
