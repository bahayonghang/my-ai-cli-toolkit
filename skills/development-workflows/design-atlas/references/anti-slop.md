# Anti-slop gates

Use this file while you build UI from `DESIGN.md` and when you audit an existing page. It lists the habits that make a page read as machine-made, says which ones block delivery, and says how a project records a deliberate exception.

Gate numbers follow [Nutlope/hallmark](https://github.com/nutlope/hallmark) (MIT, commit `8f6969f8`), so a theme entry that cites `(64)` or `waive 38iii` points at a row in this file or in the appendix. The wording and tier choices here are this skill's own.

`scripts/slop_check.mjs` checks every gate with class `M`. You answer every gate with class `J` from the judged checklist in section 6. The script keeps its own copy of the section 3 tier table; a test fails when the two disagree.

## 1. Tiers

Ids prefixed `DA` are design-atlas's own series. Hallmark numbers and `F*` finish ids stay in their own series.

| Tier   | What it covers                                                                                                                                                          | Unanswered grade | May it be waived?                                                                                     |
| ------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------- | ----------------------------------------------------------------------------------------------------- |
| Floor  | Access, correctness, honesty. No good page breaks these on purpose.                                                                                                     | `FAIL`           | Never. A waiver naming a Floor gate is rejected and the gate still fails.                             |
| House  | Hallmark's own taste rules that this skill keeps as defaults: eyebrows, tracked-caps labels, template punctuation, copy tells, the purple-blue gradient, nested cards, emoji icons, drawn browser chrome. | `FAIL`           | Only through `DESIGN.md`: a declared material (section 4) or a line in `## Anti-slop Waivers`.        |
| Reflex | Defaults a model falls into. A real reason can justify one.                                                                                                             | `REFLEX`         | Yes, with a `DESIGN.md` waiver line, or automatically when `DESIGN.md` declares the material.         |
| Finish | Craft details you notice only up close.                                                                                                                                 | reported only    | Not needed. Answer each one in the report.                                                            |

Grades the script prints:

- `FAIL`: an open Floor or House finding. Fix it.
- `REFLEX`: an open Reflex finding. Fix it or waive it.
- `WAIVED`: the finding matched a declared material (`declared`) or a valid waiver line (`manual`).
- `WARN`: a suspected finding. Confirm and fix it, or explain in the report why it does not apply.
- `NOTE`: bookkeeping, including every rejected waiver.

Delivery needs `0 FAIL` and `0 REFLEX`. `WARN` and `NOTE` do not block, but the report lists them.

## 2. Classes

- `M`: the script checks it from CSS, markup, JSX/Vue/Svelte/Astro templates, Tailwind utility classes, and `cn` / `clsx` / `cva` calls.
- `J`: you judge it on the running page and answer it in the checklist.
- `M+J`: the script catches the mechanical half; you still judge the rest.

## 3. Gate table

Only gates this skill adopts appear here. Clause letters (`a`, `b`, `i`) are separate gates with their own tier.

| Gate  | Tier   | Class | Tell                                                                                                                                                       | Fix                                                                                  |
| ----- | ------ | ----- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| 1     | Reflex | M     | A default UI face (Inter, Roboto, Open Sans, Poppins, Lato, Arial, Helvetica, a system stack) sets the display or heading type.                            | Use the display face `DESIGN.md` names.                                              |
| 2a    | House  | M     | A purple-to-blue or purple-to-pink gradient, or a cyan gradient on a dark page, on any surface or clipped to text.                                         | One anchor hue; solid ink for text.                                                  |
| 2b    | Reflex | M     | Gradient-filled text in any other hue.                                                                                                                     | Solid ink; get emphasis from weight, size, or the display face.                      |
| 3     | Reflex | J     | Equal icon tiles or side stripes give unrelated items the same weight, or spacing makes an action look attached to the next record.                                       | Group each record with its metadata and actions. Keep aligned peers when people compare them.                      |
| 4     | House  | M     | A card nested inside another card.                                                                                                                         | Keep one containment layer.                                                          |
| 6b    | Reflex | J     | An existing hero stacks headline, lede, action, and visual on one centred axis.                                                                                    | At most two centred elements; break one alignment.                                   |
| 7a    | Floor  | M     | Pure `#000` or `#fff` (or `oklch(0% …)` / `oklch(100% …)`) written as a literal outside the token layer.                                                    | Reference a token. If `DESIGN.md` declares pure white or black, the token holds it.  |
| 8     | Reflex | J     | A stock sequence (hero, features, call to action, footer) interrupts lookup, comparison, or reading.                                         | Order sections around the visitor’s task; repeated rows may serve it.                                       |
| 9     | Reflex | J     | Every section is separated the same way with the same gap.                                                                                                 | Mix separators: space, a rule, a tinted band, a change of surface.                   |
| 10a   | Floor  | M     | `transition: all`, or a transition or keyframe that animates `width`, `height`, `top`, `left`, `right`, `bottom`, or `inset`; Tailwind `transition-all`.    | Name the properties; move things with `transform` and `opacity`.                     |
| 10b   | Reflex | M     | A transition or keyframe on `margin` or `padding`.                                                                                                         | `transform`.                                                                         |
| 11    | Reflex | J     | The same lift or scale on every card, an image that scales or rotates on hover, a hover state on something that does nothing.                              | One signal per element, on the container.                                            |
| 12    | Reflex | M     | Bounce or overshoot easing on UI state (`cubic-bezier` with a y value outside 0 to 1, `animate-bounce`).                                                   | An exponential ease-out.                                                             |
| 15    | Floor  | M     | A focus ring that transitions in.                                                                                                                          | The ring appears at once.                                                            |
| 19    | House  | M     | Copy tells: placeholder people (Jane Doe), stock company names (Acme, Nexus), buzzwords (seamless, robust, unleash, supercharge, effortless, world-class; 赋能, 无缝, 一站式, 全方位, 释放…潜能, 开启…之旅, 颠覆性, 极致体验, 重新定义), Latin em or en dashes between words, a repeated "Not X. Y." cadence, stock second actions (Learn more, Get started, Book a demo, 了解更多). | Say what the product does in its own nouns.                                          |
| 26a   | Floor  | M     | Interactive elements and no `:focus-visible` / `:focus` styling anywhere, or `outline: none` on focus with nothing drawn instead.                            | A ring with 3:1 contrast, shown at once.                                             |
| 26b   | Reflex | M     | No `:active` styling anywhere, or form controls and no `:disabled` styling.                                                                                | Style every state in `design-system-core.md` section 4.                              |
| 27    | Floor  | M     | Keyframes or transform transitions with no `prefers-reduced-motion` fallback (Tailwind: no `motion-reduce:` / `motion-safe:`).                              | Add the fallback.                                                                    |
| 28a   | Floor  | M     | A video that autoplays without `muted`; `loading="lazy"` on the first image or video (reported as `WARN`).                                                 | `autoplay muted loop playsinline`; eager-load the largest first-screen media.        |
| 29    | Reflex | J     | Glow and wash: blurred colour orbs or mesh blobs behind text, a radial halo, a coloured zero-offset glow on a dark page.                                   | A solid or textured surface; depth from lightness steps and offset shadows.          |
| 30a   | House  | M     | An emoji used as an icon, or an emoji at the start of a label or heading.                                                                                  | One icon set, a custom SVG, or the word alone.                                       |
| 30b   | Reflex | M     | Two icon libraries on one page.                                                                                                                            | One library.                                                                         |
| 33    | Floor  | M     | A decorative `<svg>` or `<canvas>` with neither `aria-hidden="true"` nor a label or `<title>`.                                                              | Hide it or name it.                                                                  |
| 34    | Floor  | M     | `overflow-x: hidden` on `html` or `body`, a page with no `overflow-x: clip` on both, or a `100vw` width.                                                    | `overflow-x: clip` on `html` and `body`; `width: 100%`.                              |
| 37    | Reflex | M     | More than three font families.                                                                                                                             | Display, body, and at most one outlier.                                              |
| 38i   | Floor  | M     | One italic word (`<em>`, `<i>`) inside an otherwise roman heading.                                                                                          | Set the whole head one way, or break the line.                                       |
| 38iii | Reflex | J     | One word in a heading singled out by colour, weight, a highlight, or an underline.                                                                         | Set the whole head one way. A theme that names this as its signature uses it once.   |
| 39a   | Floor  | M     | Input states that shift layout or hide meaning: border width changes between states, focus drawn only with `border`, disabled shown by opacity alone.       | Constant border, `outline` for focus, three disabled signals.                        |
| 40    | Floor  | J     | Text, icons, focus rings, or field edges below WCAG AA against their background.                                                                           | Fix the pair in `DESIGN.md`, then in the token layer.                                |
| 41    | Floor  | J     | Button text too close to its fill, a dark panel that keeps dark text, grey text on a coloured surface.                                                    | Use the paired on-colour token.                                                      |
| 44b   | Floor  | J     | At 1280 x 800 the first screen hides the task entry, such as the search field, readable index or genuine conversion action.                                                  | Bring the task entry into view. Keep the existing hierarchy when it already serves readers.                              |
| 46a   | Floor  | J     | A metric, testimonial, customer logo, rating, or case-study count that the user did not supply.                                                           | The user's number, a marked text slot, or nothing (section 6).                       |
| 47a   | House  | M     | A drawn browser bar or window title bar (traffic lights, URL pill).                                                                                        | A real screenshot in a `<figure>`, or no chrome.                                     |
| 47b   | Reflex | M     | A drawn phone, laptop, terminal, or editor frame.                                                                                                          | One frame at most, holding real content, or none.                                    |
| 47c   | Reflex | J     | Imitation material: a styled-div "product UI" with invented values, CSS bevels faking an object, a decorative grid with nothing under it.                  | Build the real product view, use a real asset, or leave it out.                      |
| 48    | Floor  | M     | A colour or `font-family` literal outside the token layer (CSS, inline `style`, Tailwind arbitrary values such as `bg-[#123]` or `font-['Inter']`).          | Move the value into the token layer and reference it.                                |
| 49a   | Floor  | J     | A button label or primary nav link that wraps at any width from 320 to 1920.                                                                              | Shorten it; `white-space: nowrap`.                                                   |
| 50    | Floor  | M     | A grid track holding images on bare `1fr`; a display heading with a long word and no `overflow-wrap`.                                                     | `minmax(0, 1fr)`; `overflow-wrap: break-word` with `min-width: 0`.                   |
| 53    | Floor  | M     | CSS-only radio tabs at `position: absolute; top: 0` with no script guard, so the page jumps on each click.                                                | Radios in flow at zero size, or a handler using `preventScroll`.                     |
| 54    | House  | M+J   | The eyebrow: short inert text above a heading that only announces it ("Features", "01 / The tour"), in any shape.                                         | Open the section another way; if the line carries a fact, keep it as a fact.          |
| 55a   | Floor  | M     | An uppercase display heading that can wrap, with `line-height` under 1.0.                                                                                 | 1.0 or more.                                                                         |
| 58    | House  | J     | Promotional copy overwhelms one screen or delays the hero’s real action.                                            | Use about 80 words of promotional copy per 1440 × 900 screen as a guide. Trim repeated claims. |
| 62    | Floor  | M     | Content hidden at rest (`opacity: 0`, `visibility: hidden`) by a reveal class that needs a script to show it.                                              | Visible by default; hide only under a `.js` class or use `@starting-style`.          |
| 63    | House  | M+J   | Template punctuation: meta strings joined by middle dots (`A · B · C`), an arrow glued to link text (`Read more →`), decorative status dots, `WORD - fragment` labels. | Line breaks, columns, rules; a verb as the label.                                    |
| 64    | Reflex | M     | Monospace on labels, captions, meta rows, or table heads when neither the display nor the body face is monospace and the text is not code or a figure.     | Labels in the body face, a step smaller, normal case.                                |
| 65    | Reflex | J     | The best-known generated look: cream paper, a high-contrast serif display, a terracotta or clay accent, on a page that did not ask for it.                 | Move one axis: the accent first, then the paper, then the display face.              |
| 66    | Reflex | J     | Decoration text: rotated labels, scroll cues, a version pill in the hero, a city-and-weather strip, `01 / 4` counters on tiles.                           | Delete it; keep a real fact as a caption.                                            |
| 67    | House  | M     | The tracked-caps label: a label, caption, table head, nav link, tag, or any text at 15px or less set in uppercase or small caps, or letter-spaced past 0.03em. | The body face, a step smaller, sentence case, no tracking.                           |
| 68    | Reflex | J     | Many empty image slots on one page (a row of blank portraits or products).                                                                               | Set the set in type; keep one or two replaceable slots.                              |
| 69    | Reflex | J     | The echo: one fact (price, date, count) repeated in four or more sections, or a section's last line restating its heading.                                | Say each fact once, where it does work.                                              |
| 70    | Floor  | J     | A form that shows success ("Sent", "You're on the list") with no request behind it.                                                                      | No success state until the endpoint exists; say plainly that nothing was sent.       |
| 73    | Floor  | J     | Text painted under another element (an image, a box, another line of text), sticky chrome excepted.                                                      | Give the text its own space or surface.                                              |
| 74    | Reflex | M     | A framework's stock palette (Tailwind indigo-500, violet-600, slate-900 and kin) as a token value or as utility classes.                                  | Colours from `DESIGN.md`.                                                            |
| 76    | Floor  | J     | A broken image: no source, a source that does not load, or a hotlinked stock photo the project has no right to.                                          | The real file, or a marked placeholder (section 6).                                  |
| 80    | Reflex | J     | A drawn illustration of an object, person, or scene standing in for a photograph.                                                                        | A real photograph, the product itself, or type at scale.                             |
| 83    | Reflex | J     | The photo wall: below the hero, photographs fill more than about a third of the page, so it reads as a stock gallery.                                    | Keep the strongest pictures large; build the rest from the material: type, tables, the product. |
| 84    | Reflex | J     | A drawn mock of a product that already runs and could be captured.                                                                                        | Run it, capture real screens, frame them in the design.                              |
| 85    | Reflex | J     | The page ends on an email sign-up when a mailing list is not what the visitor came for.                                                                  | End on the visitor's real next action (book, buy, download), or on the last strong section. |
| F4    | Finish | J     | More than one filled primary button style, or two filled buttons side by side.                                                                           | Use at most one filled primary per view. A reading or lookup task can have zero.                                                         |
| F21   | Finish | J     | A skipped heading level.                                                                                                                                   | Use consecutive levels.                                                              |
| F23   | Finish | J     | A document without `lang`, `<title>`, or a meta description.                                                                                              | Add them.                                                                            |
| F26   | Finish | J     | A paragraph ending on one word, or a heading ending on a stub, at 375 or 1280.                                                                            | Rewrite, or `text-wrap: pretty` on copy.                                             |
| DA1   | House  | J     | A subtitle, helper line, or card description that restates its heading or the button beside it.                                                            | Say it once; let grouping, position, and spacing carry the relation. Keep text that adds a constraint, an error, or a consequence. |
| DA2   | Floor  | J     | De-cluttering removed or hid information a visitor needs: a form label, an input limit, an error, a price, consent or legal text, a risk or irreversible-action warning, a credit; or moved it into a hover-only tooltip. A restyle can also obscure a disclosure or break the mapping between a legend, data mark and state. | Restore visible information at the point of use, reachable by keyboard and touch. Verify the text pair (40/41) or show the mapping and state in use. |
| DA3   | Reflex | J     | One screen of an ordinary product page uses more than about five type sizes, or sizes outside the `DESIGN.md` scale, while the reading order is still unclear. | Fewer sizes; separate levels with weight, spacing, and contrast. Editorial and data-dense pages may need more levels. |
| DA4   | Finish | J     | An icon that is box-centred but looks off its label; nested corners where the inner radius equals the outer radius across a gap.                         | Align the visible shape; inner radius = outer radius - gap when `DESIGN.md` names no inner radius. |
| DA5   | Reflex | J     | Low-frequency settings or extra choices stand before the page's main task; repeated confirmations on a reversible step.                                   | Required input first; optional settings behind a findable disclosure. Keep confirmation for authorisation, payment, deletion, and irreversible actions. |
| DA6   | Reflex | J     | Every card staggers in before it can be read, or decoration keeps moving while nothing happens.                                                           | Keep motion that shows a state change, guides attention once, or tells the content's story; remove the rest. |
| DA7   | Floor  | J     | A headline, price, figure, or caption baked into a raster image or outlined paths.                                                                       | Live text over or beside the image. A logo is exempt; brand logos remain under `brand-boundary.md`. |
| DA8   | Reflex | J     | Inline icons in one set drawn differently: mixed `viewBox`, stroke width, caps, or fill style; a monochrome icon with a hard-coded fill; detail unreadable at its rendered size. | One drawing rule per set; `currentColor` for monochrome icons; check at the rendered size. |
| DA9   | Reflex | J     | Spacing breaks the **Gestalt Spacing Hierarchy**: intra-group gaps equal or exceed sibling-group gaps, nested containers invert padding below inner element gaps, hardcoded off-grid spacing values scatter outside the token layer, or redundant wrapper borders mask flat uniform spacing. | Converge on the two-layer 4px semantic token scale in [spacing-gestalt.md](spacing-gestalt.md), restore `intra-group < sibling-group < section` and `inner-gap <= container-padding < outer-gap`, and strip redundant borders. |
| DA10  | Reflex | J     | **Focal Budget** violation: more than one saturated or gradient focal surface competes in one view, the primary-action hue is reused to signal risk, or every item in a dense view shares the same high saturation so state cannot be located. | Cap saturated or gradient emphasis at one focal surface per view, keep default items neutral, reserve saturation for current state, primary action, and AI recommendation, and separate primary-action hue from a consistent risk hue per [information-hierarchy.md](information-hierarchy.md). Gates `2a` (banned gradients), `29` (glow/orbs), and `F4` (filled primary buttons) keep their existing ownership. |
| DA11  | Reflex | J     | **Metric Context** violation: a headline metric appears isolated without scope or period, comparison baseline, or a one-line interpretation; rise/fall colours contradict business meaning; or a gap, forecast, or summary lacks an **Explanation Chain**. | Supply full **Metric Context** (label, size-scaled `>= 2.5x` body `tabular-nums` value at weight `<= 500`, period/unit, comparison baseline with business-accurate polarity, one-line interpretation) and an **Explanation Chain** per [information-hierarchy.md](information-hierarchy.md). When baseline data is missing, use a marked slot linked to `46a` and never invent a baseline. Gate `3` (tile merging and record attachment), `DA1` (restated copy), and `DA3` (type-size count) keep their existing ownership. |
| DA12  | Reflex | J     | Sidebar structure or translucent rail failure: fixed identity absent, or optional domain primary anchor (`0` or `1`, consistent with `F4` — reading/lookup workbenches with zero primary CTA pass) missing when needed or colliding with active nav rows; broken left alignment rail, missing chevrons/`1px` tree guides, or missing independent middle scroll (`overflow-y: auto; min-height: 0`); inventory totals mixed with alert pills (**Badge-Count Decoupling**); fabricated sparse-rail data (`46a`); or translucent rail stacking `> 2` layers, vanishing gray selection pills, lost native `3px` left accent pill, `< 4.5:1` text / `< 0.20–0.28` tree guides, unbacked micro-charts/thumbnails/brand marks (missing `alpha 0.85–1.0` backing, e.g. `alpha 0.90` on glass or `alpha == 1.0` under opaque overrides), or bipolar black/white splits in one translucent window. | Converge on four-zone **Workbench Sidebar Anatomy**, **Badge-Count Decoupling**, three glass regimes, and five translucent failure fixes in [sidebar-architecture.md](sidebar-architecture.md) (native `3px` left accent pill layered with **Optical Lens** under **HyperGlass**, or Web achromatic wash + `inset 0 1px 0`), following [desktop-materials.md](desktop-materials.md) & `ADR-0005` degradation precedence (High Contrast / Reduce Transparency / OLED `#000000` / Linux / **System Backdrop** failure force `Solid (alpha == 1.0)`, with frozen `style:airy-glass` using `sheet-solid` `0.96`; Win11 `build >= 22621` **HyperGlass**-only capture/DComp `topmost = false` conflict fails closed to `Mica`, then `Solid`). Leave whitespace or a `46a` marked slot when data is absent. Gates `4`, `40`, `46a`, `49a`, `64`, `67`, `F4`, `DA4`, `DA8`, `DA9`, and `DA10` keep their existing ownership. |
| DA13  | Reflex | J     | Third-party motion-library integration hygiene, frequency restraint, or JS reduced-motion failure: skipping **Post-Install Token Sanitation** after adopting an external motion component (leaking unbound framework stock palettes or hardcoded colour literals, overwriting customized business primitives, or dropping Radix UI / Base UI / shadcn keyboard focus and ARIA semantics); breaking **Motion Frequency Gate** (adding choreographed/spring animation to `100+/day` shortcuts, command palettes, or tab flips, or stacking multiple concurrent glowing beams, particles, or 3D showcase effects that break focal restraint); introducing a JS spring/gesture library (`motion` / `framer-motion`, `gsap`, or custom `requestAnimationFrame` loops) without mounting root `MotionConfig reducedMotion="user"` or an equivalent JS `matchMedia` guard (CSS `@media (prefers-reduced-motion: reduce)` alone does not stop JS inline transforms); or introducing a new motion dependency during Restyle without explicit user approval. A manual `DA13` Reflex waiver applies strictly to discretionary motion or interaction choices (such as an argued showcase flourish, custom transition style, or user-approved Restyle dependency) and NEVER overrides independent hard boundaries: **Motion Library Tier** Tier 3 commercial red lines (silently introducing `Libraries.dev` non-commercial on-device ML models `magnetic` / `voice-position` / `mood-recognition`, paid Pro / Studio blocks, or redistributing Commons Clause source as a competing component library), `ADR-0005` no-fork boundary for upstream GPUI, GPUI Track B `<= 1` idle frame / `60s` and non-portable GPUI red lines (WebGL shaders, SVG `feColorMatrix` Gooey filters, per-element CSS `backdrop-filter` ripples, 3D CSS perspective flips), or any Floor gate (`10a`, `15`, `27`, `33`, `48`). | Follow [motion-libraries.md](motion-libraries.md) (and [implementation-gpui.md](implementation-gpui.md) for GPUI): apply the dual-track dependency policy (greenfield React/Tailwind/shadcn build vs. Restyle default zero new deps unless explicitly user-approved, with non-React CSS/WAAPI fallback), three-tier **Motion Library Tier** license screening (Tier 1 MIT first, Tier 2 end-product free with no competing-library redistribution, Tier 3 hard exclusion), four-tier **Motion Frequency Gate**, pre-install overwrite guard, 6-step **Post-Install Token Sanitation** (enforcing both CSS/Tailwind Floor Gate `27` fallback and JS `DA13` reduced-motion guard plus focus/ARIA checks), and GPUI capability / Track B idle-frame guards. Existing gate ownership stays unchanged: House `2a` (purple-blue / purple-pink or dark-page cyan banned gradients; non-banned warm gradients allowed), Reflex `2b` (gradient-filled text in other hues), Floor `10a` (`transition: all` / `transition-all` or animating `width` / `height` / `top` / `left` / `right` / `bottom` / `inset`), Reflex `10b` (`margin` / `padding` animation), Reflex `11` (uniform card hover lift/scale or no-op hover), Reflex `12` (bounce/overshoot easing), Floor `15` (transitioning focus ring), Floor `27` (missing CSS/Tailwind `prefers-reduced-motion` / `motion-reduce:` / `motion-safe:` fallback), Reflex `29` (blurred colour orbs/halos/glows), Floor `33` (decorative `<svg>`/`<canvas>` missing `aria-hidden` or label), Floor `48` (colour or `font-family` literals outside the token layer), Reflex `74` (framework stock palette), and Reflex `DA6` (full-page card stagger and idle decorative loops). |

Gate 19 matches the Chinese words in that row on visible text, with no word boundary. A longer ordinary word that only contains a listed piece is not a hit: `天赋能力`, `禀赋能力`, and `天衣无缝`. A literal unseamed product is not a hit either (`无缝钢管`, `无缝焊接`, `无缝内衣`, `无缝针织`, `无缝服装`, `无缝袜`). `全方位` matches only before a slogan object (`服务`, `解决`, `方案`, `体验`, `护航`, `覆盖`, `升级`, `打通`, `整合`, `赋能`), so `全方位检查` stays quiet. `重新定义` matches a slogan and does not match the ordinary verb (`重新定义函数`, `重新定义快捷键`, `重新定义为`). The `释放…潜能` gap does not cross `按钮`, `点击`, `查看`, or `设置`. `打造`, `助力`, `智能`, and `高效` are not on the list. `了解更多` matches only as the whole label of a link or button, after a trailing arrow is removed.

## 4. Declared material

A finding is `WAIVED (declared)` when `DESIGN.md` itself says the page is made of the thing the gate looks for. The script reads the frontmatter tokens, the `x-theme` block of a theme entry, and the body sections. A declared material never lifts a Floor gate.

| Gate | `DESIGN.md` declares it when                                                                                                                       |
| ---- | -------------------------------------------------------------------------------------------------------------------------------------------------- |
| 1    | A display or heading typography token (`display*`, `headline*`, `h1`, `h2`, `hero*`, `title*`) or `x-theme.display.face` names the flagged family first. Example: a brand entry whose `display-lg` is Inter. |
| 2a   | The name, description, overview, or a token key says the material is a gradient (for example `style:gradient`), and every gradient stop on the page matches a `DESIGN.md` colour. |
| 54   | The `## Components` section, or a frontmatter component key, names an eyebrow or kicker as a component.                                            |
| 64   | `x-theme.display.class` is `mono`, or a display, body, or label typography token names a monospace family first. Example: `theme:terminal`.       |
| 67   | A typography token sets `textTransform: uppercase` with a positive `letterSpacing`, or `## Typography` states an uppercase label rule.              |
| 74   | The flagged stock colour is itself one of the `DESIGN.md` colour values.                                                                           |
| 65   | (judged) The paper hue is 55 to 105 at L 90 or more, the display is a serif, and the primary hue is 20 to 50, all in `DESIGN.md`. Answer 65 as satisfied by the entry. |

Pure white or black in `DESIGN.md` is not a waiver for 7a. It means the token layer may hold that value; the page still references the token instead of writing `#fff`.

## 5. Waiver lines in DESIGN.md

Write exceptions in one section of the project `DESIGN.md`:

```markdown
## Anti-slop Waivers

- waive 47b · one terminal frame holding a real CLI capture · the command-line output is the product this page sells
```

Rules the script applies:

- One line per gate: `- waive <gate> · <evidence> · <reason>`. Name the clause (`47b`, not `47`).
- The gate must exist in section 3 and must not be Floor. A Floor waiver is rejected and the gate still fails.
- The reason is at least 24 characters, is not boilerplate ("design choice", "intentional", "looks better"), and shares a word with the page or with `DESIGN.md`.
- A gate waived twice is rejected the second time. A line that starts with `- waive` but does not have three fields is reported as malformed.
- Every rejection prints `NOTE <gate> … waiver rejected: <why>`. The original finding keeps its grade.
- Waivers cover the whole project that `DESIGN.md` covers. There is no per-file waiver. More than three waivers is reported as a `NOTE`: a house style belongs in the `DESIGN.md` body, not in exceptions.

## Keep list

Anti-slop fixes never remove: form labels and their association, input limits and formats, error and recovery text, prices and fees, consent and legal text, risk and irreversible-action warnings, credits and image attributions, the user's declared brand choices. A finding that seems to require removing one of these is fixed by moving or restyling it, not by deleting it. Exclude required information from gate 58’s promotional word count, including lookup text, table cells, labels, prices and actions.

Keep the meaning and prominence of required information on its actual surface. A label can survive in the DOM while a faded disclosure or mismatched legend misleads the visitor. Preserve the user’s own identity and deliberate expressive colour where the task remains clear. For each proposed recolour, identify the affected use and follow the [rendered colour checks](restyle.md#colour-on-the-rendered-surface).

## 6. Judged checklist

For each judged item record its ID, selector or screenshot region, and one result. Audit the current state even when the scanner has open findings. For build and restyle, repeat the affected observations after editing.

- `pass` with the actual evidence that satisfies the gate.
- `fail: <located problem>` for an observed failure. Leave it open in a read-only audit.
- `fixed: <change and retest>` only after observing the correction under the same conditions.
- `n/a: <absent task condition>` when the check has no subject. Hero-specific clauses in 6b, 8 and 58 apply only where there is a hero. A lookup page can start with search and entries. An applicable Floor failure cannot be waived.
- `unverified: <missing observation>` when the evidence is unavailable, for example first-screen visibility without a rendered page or native window.

These results belong to the judged checklist. Use the scanner’s own grades and exit codes and the independent review’s ship/fix/rebuild verdict for their respective reports.

- [ ] **8** Trace the visitor’s lookup, comparison, reading or conversion task through the sections. If a stock sequence interrupts it, name the section and its better position. An ordered catalogue can pass unchanged.
- [ ] **9** Are sections separated in more than one way?
- [ ] **46a** Is every number, quote, rating, customer name, and logo supplied by the user or the project? Remove or mark any that are not.
- [ ] **54** For each short line above a heading: delete it and reread. If nothing but a name for the next block was lost, it was an eyebrow. Keep it only when it carries a fact, a destination, or an identifier. On a Chinese page, an English uppercase line such as `PLATFORM` above `潮汐时刻表` is the same test.
- [ ] **58** In a marketing section, identify promotional prose that buries the offer or action. About 80 promotional words in a 1440 × 900 screen is a guide. For a task-only directory, record `n/a` with its task; assess usable records and actions under 3.
- [ ] **63** Each remaining single middle dot: is it in a byline, a caption, or a live state? Otherwise replace it. On a Chinese page, a habit string such as `产品 · 价格 · 文档` is the same tell.
- [ ] **69** Is any price, date, time, or count printed in four or more sections?
- [ ] **70** Does every form either post to a real endpoint or say that nothing was sent?
- [ ] **84** Does the product already run? Then the page shows captures of it, not a drawn mock.
- [ ] **85** Is the last section before the footer an email sign-up? Keep it only when a mailing list is the visitor's goal.
- [ ] **3** Pick adjacent records. Point to the title, metadata and actions belonging to each. If spacing attaches an action to its neighbour, tighten the group or use aligned rows. Merge isolated metric tiles when the figures are read together. Keep an equal grid when its shared axes make comparison easier. Gate 4 covers nested cards; DA1 covers copy that repeats a heading or action.

  For a dense list, record the input, state, viewport, scroll container and settled scroll offset. Count records fully inside its visible area and list their IDs and available actions; operate a record to confirm ownership. Count repeated observations at the same actual position once. Compare the same data, state, viewport and position after editing at desktop and narrow widths. Explain any gain or loss in records or actions; an audit reports only current values.

- [ ] **6b** If there is a hero, are its four elements stacked on one centre line?
- [ ] **11** Does each element have at most one hover signal, on the container, and only when it is interactive?
- [ ] **29** Is there a blurred orb, halo, or coloured glow behind content?
- [ ] **38iii** Is one word in a heading set apart by colour, weight, or a highlight? Allowed once, in the hero, only when the entry names it as its signature.
- [ ] **40** Run a contrast check on each text and surface pair actually used, in every theme.
- [ ] **41** Does text on every filled button and dark panel use the paired on-colour token?
- [ ] **44b** At 1280 x 800 before scrolling (default window for native), can the user start the actual task? Locate and try the search field, index or reading content for lookup, or the real primary action for conversion. Record a displaced action at its control and viewport edge.
- [ ] **47c** Is any styled-div imitation of a product, object, or photo pretending to be real?
- [ ] **49a** Do button labels and primary nav links stay on one line from 320 to 1920?
- [ ] **65** Is the page cream paper plus a high-contrast serif plus a clay accent without `DESIGN.md` asking for it?
- [ ] **66** Is there text that exists only to look designed (scroll cues, rotated labels, version pills, tile counters)?
- [ ] **68** Are more than five image slots empty, or four in one row?
- [ ] **73** Is any line of text covered by another element at any tested width?
- [ ] **76** Does every image load, and is every image one the project may use?
- [ ] **80** Is a drawing standing in for a photograph?
- [ ] **83** Do photographs fill more than about a third of the page below the hero?
- [ ] **F4** Do filled actions compete? Zero is valid, including for an ordinary search or reading view.
- [ ] **F21** Heading levels consecutive?
- [ ] **F23** `lang`, `<title>`, and meta description present?
- [ ] **F26** No one-word last lines in copy at 375 and 1280?
- [ ] **DA1** Does a subtitle, helper line, or card description restate its heading or the button beside it? Say it once. Keep text that adds a constraint, an error, or a consequence.
- [ ] **DA2** Did de-cluttering remove or hide a form label, an input limit, an error, a price, consent or legal text, a risk or irreversible-action warning, or a credit, including by moving it into a hover-only tooltip? Restore it as visible text reachable by keyboard and touch. Check contrast where it appears (40, also 41 on a filled control or dark panel). Show whether any affected legend still maps to its data and whether a user can distinguish the exercised state.
- [ ] **DA3** Does one screen of an ordinary product page use more than about five type sizes, or sizes outside the `DESIGN.md` scale, while the reading order is still unclear? Editorial and data-dense pages may need more levels.
- [ ] **DA4** Is an icon box-centred but optically off its label, or do nested corners keep the inner radius equal to the outer radius across a gap? When `DESIGN.md` names no inner radius, inner radius = outer radius - gap.
- [ ] **DA5** Do low-frequency settings or extra choices stand before the page's main task, or does a reversible step ask for confirmation twice? Keep confirmation for authorisation, payment, deletion, and irreversible actions.
- [ ] **DA6** Does every card stagger in before it can be read, or does decoration keep moving while nothing happens? Keep motion that shows a state change, guides attention once, or tells the content's story.
- [ ] **DA7** Is a headline, price, figure, or caption baked into a raster image or outlined paths? Use live text over or beside the image. A logo is exempt; brand logos stay under `brand-boundary.md`.
- [ ] **DA8** Are inline icons in one set drawn differently (mixed `viewBox`, stroke width, caps, or fill), is a monochrome icon given a hard-coded fill instead of `currentColor`, or is detail unreadable at its rendered size?
- [ ] **DA9** On the rendered UI or screenshot, check nested container spacing ratios (`inner-gap <= container-padding < outer-gap`), proximity monotonicity (`intra-group < sibling-group < section`), single-source two-layer 4px semantic tokens without scattered hardcoded off-grid spacing values, and fewer boxes with whitespace carrying grouping first; see [spacing-gestalt.md](spacing-gestalt.md). `DA4` still exclusively owns concentric nested corner radii and optical icon alignment; gates `3`, `4`, and `9` keep their existing responsibilities unchanged.
- [ ] **DA10** Check **Focal Budget** on the rendered view or screenshot: at most one saturated or gradient focal surface per view, primary-action hue kept separate from risk hue (consistent across every anomaly surface), and default items in dense schedules, tables, or boards desaturated so active state, primary action, and AI recommendation stand out; see [information-hierarchy.md](information-hierarchy.md). Record with the checklist result format (`pass` / `fail` / `fixed` / `n/a` / `unverified`). Gates `2a`, `29`, and `F4` keep their existing responsibilities unchanged.
- [ ] **DA11** Check **Metric Context** and **Explanation Chain** on headline metrics, gaps, forecasts, and validation summaries: label, size-scaled `tabular-nums` value (`>= 2.5x` body, weight `<= 500`), scope/period/unit, comparison baseline with business-accurate polarity, and a one-line interpretation; gaps and forecasts decompose as `baseline or target -> itemised drivers -> result + conclusion`; see [information-hierarchy.md](information-hierarchy.md). When comparison data is missing, render a visible marked slot linked to `46a` (section 7) and never fabricate a baseline. Record with the checklist result format (`pass` / `fail` / `fixed` / `n/a` / `unverified`). Gate `3`, `DA1`, and `DA3` keep their existing responsibilities unchanged.
- [ ] **DA12** Check workbench sidebars and translucent rails per [sidebar-architecture.md](sidebar-architecture.md): four-zone **Workbench Sidebar Anatomy** (fixed top identity + optional `0` or `1` domain primary anchor — reading/lookup views with zero primary CTA pass — distinct from active nav rows; `3–6` single-line nav items; shared left alignment rail; nested chevrons + `1px` tree guides; independent Zone 3 scroll `overflow-y: auto; min-height: 0`; pinned Zone 4 footer + `0` or `1` real **Ballast Widget**); **Badge-Count Decoupling** with arithmetic closure and zero fabricated sparse-rail data (whitespace or `46a` marked slot); and translucent rail readability (`<= 2` layers, opaque CTA, native `3px` accent pill layered with **Optical Lens** under **HyperGlass** or Web achromatic wash + `inset 0 1px 0`, `>= 4.5:1` text / `>= 0.20–0.28` tree guides / `control-edge >= 3.0:1`, `alpha 0.85–1.0` backing such as `alpha 0.90` on glass behind micro-visuals, single window polarity, and [desktop-materials.md](desktop-materials.md) / `ADR-0005` degradation to `Solid (alpha == 1.0)` or frozen `style:airy-glass` `0.96`, with Win11 `build >= 22621` **HyperGlass**-only conflict failing closed to `Mica` then `Solid`). Record with `pass` / `fail` / `fixed` / `n/a` / `unverified`. Gates `4`, `40`, `46a`, `49a`, `64`, `67`, `F4`, `DA4`, `DA8`, `DA9`, and `DA10` keep their existing ownership.
- [ ] **DA13** Check third-party motion-library integration hygiene, frequency restraint, and JS/native reduced-motion guards per [motion-libraries.md](motion-libraries.md) (and [implementation-gpui.md](implementation-gpui.md) for GPUI): verify the dual-track dependency rule (greenfield React/Tailwind/shadcn build vs. Restyle default zero new dependencies unless explicitly user-approved, or native CSS/WAAPI fallback on non-React stacks); **Motion Library Tier** license screening (Tier 1 MIT first, Tier 2 end-product free with no competing-library Commons Clause redistribution, Tier 3 hard exclusion); **Motion Frequency Gate** (`100+/day` shortcuts/command palettes/tab flips stay instantaneous at `0ms`, `tens/day` micro-feedback stays minimal, `occasional` overlays stay interruptible, and `rare / AI-waiting` caps at `<= 1` focal animated surface stopping cleanly on completion); pre-install overwrite guard + 6-step **Post-Install Token Sanitation** (stock palettes and hex literals rebound to `DESIGN.md` tokens, duplicated `dark:` overrides stripped, BOTH CSS/Tailwind `prefers-reduced-motion`/`motion-reduce:`/`motion-safe:` fallback for Floor Gate `27` AND root `MotionConfig reducedMotion="user"` or JS `matchMedia` guard for `DA13`, Radix UI / Base UI / shadcn keyboard focus and ARIA preserved); and on Native / GPUI targets skip JS `MotionConfig` to verify OS `reduce_motion` sync, active-only `with_spring` / `Presence` stopping at rest (`<= 1` idle frame / `60s`), `ADR-0005` no-fork bounds, and non-portable WebGL/Gooey/element `backdrop-filter`/3D red lines. Record with `pass` / `fail` / `fixed` / `n/a` / `unverified` (mark `unverified` whenever root config/source, interaction-frequency basis, or Track B frame/runtime evidence is absent). Manual `DA13` Reflex waivers cover discretionary motion/interaction choices only and never override independent hard boundaries (Tier 3 `Libraries.dev` non-commercial ML models `magnetic`/`voice-position`/`mood-recognition` & paid Pro/Studio blocks & Commons Clause competing-library redistribution, `ADR-0005` no-fork GPUI, Track B `<= 1` idle frame / `60s` & non-portable GPUI red lines, or Floor gates `10a`/`15`/`27`/`33`/`48`). *Counter-example*: even when `DESIGN.md` carries a valid `- waive DA13` line for an approved onboarding showcase transition, silently importing a Tier 3 `Libraries.dev` ML model or Pro block, forking upstream GPUI (`ADR-0005`), exceeding Track B `<= 1` idle frame / `60s`, or leaving CSS Floor Gate `27` / raw token literal Floor Gate `48` broken MUST still be graded `fail`. Existing gates keep their exact ownership unchanged: House `2a`, Reflex `2b`, Floor `10a`, Reflex `10b`, Reflex `11`, Reflex `12`, Floor `15`, Floor `27`, Reflex `29`, Floor `33`, Floor `48`, Reflex `74`, and Reflex `DA6`.

## 7. Do not invent facts

- Numbers, quotes, ratings, customer names, and logos appear only when the user or the project supplied them. A plausible figure is still invented.
- When the page needs a fact you do not have, leave a visible, replaceable text slot (for example `[customer count]`) and list it in the report.
- When an image is missing, use a neutral placeholder with the correct aspect ratio and a `data-slot` or comment naming what goes there. Do not draw a substitute and do not hotlink stock photos.
- Forms do not claim success until a real endpoint exists.

## Appendix: hallmark gates not adopted

These numbers come from hallmark. Theme entries or other material may cite them; this skill does not check them.

- 2 (bare): split into 2a and 2b; cite the clause.
- 6a: hero sized in `vh`; the `dvh` / `svh` advice is useful but not gated here.
- 7b: a surface token holding pure white or black; `DESIGN.md` decides the palette.
- 10 (bare): split into 10a and 10b.
- 16: celebratory toasts; covered by the component state rules.
- 17: tooltip focus delay; not gated.
- 18: auto-rotating content without pause; not gated (keep the pause control from `design-system-core.md`).
- 20: the hallmark CSS stamp; this skill records decisions in `DESIGN.md` instead.
- 22: zero-chroma neutrals on a hued page; a palette choice owned by `DESIGN.md`.
- 23: accent footprint and colour posture; owned by the entry's colour rules.
- 24a, 24b: spacing tokens and off-scale spacing; covered by `design-system-core.md` section 3.
- 25: prose measure; covered by the entry's layout rules.
- 26 (bare): split into 26a and 26b.
- 28b: video without poster; not gated.
- 30 (bare): split into 30a and 30b.
- 32: repetition ledger across builds; this skill keeps one design per project.
- 38 (bare): split into 38i, 38ii, and 38iii; cite the clause.
- 38ii: an italic display system; the entry's typography decides.
- 39b: control height range; covered by the touch-target rule in `design-system-core.md`.
- 42: the default nav and footer shapes; judged under 8.
- 44a, 44c, 44d: hero centring and wide-screen fit; need a render pass this skill does not run.
- 46b: a bare figure as the hero headline; judged under 46a.
- 49b: footer link or tab wrapping; not gated.
- 55b: a single-line caps lockup under 1.02; not gated.
- 56: two sticky elements at `top: 0`; not gated.
- 59: section gap size; owned by the entry's spacing scale.
- 71, 72, 75, 77, 78, 79: render-measured spacing and size checks; need a render pass.
- 81: an empty gradient picture box; judged under 68 and 80.
- 82: counting marks instead of a number; judged under 47c.
- F1 to F26 except F4, F21, F23, F26: hallmark Finish checks not adopted.
- Retired upstream: 5, 13, 14, 21, 31, 35, 36, 43, 45, 51, 52, 57, 60, 61.
