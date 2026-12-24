---
version: alpha
name: 柔雾渐变 · Air Bloom
description: "Soft-mist atmospheric gradient design language pairing a three-stop radial bloom layer with a protective translucent-to-opaque sheet floor and 10 curated Light/Dark colourways gated by WCAG 2.2 AA contrast checks."
colors:
  canvas: "#FFFFFF"
  bloom-start: "#A2EFE8"
  bloom-mid: "#70C4FA"
  bloom-core: "#4E8BFF"
  surface: "rgba(255,255,255,0.78)"
  surface-solid: "#FFFFFF"
  surface-muted: "rgba(27,36,48,0.05)"
  border-subtle: "rgba(27,36,48,0.12)"
  control-edge: "rgba(27,36,48,0.56)"
  ink: "#1B2430"
  muted: "#4A5666"
  on-accent: "#FFFFFF"
  accent-fill: "#2D6FBE"
  accent-text: "#2264B2"
  accent-wash: "#E7F1FF"
  canvas-dark: "#0D1117"
  bloom-start-dark: "#00322F"
  bloom-mid-dark: "#00283F"
  bloom-core-dark: "#081E47"
  surface-dark: "rgba(22,28,38,0.78)"
  surface-solid-dark: "#161C26"
  surface-muted-dark: "rgba(238,242,247,0.06)"
  border-subtle-dark: "rgba(238,242,247,0.12)"
  control-edge-dark: "rgba(238,242,247,0.44)"
  ink-dark: "#EEF2F7"
  muted-dark: "#A4B0C0"
  on-accent-dark: "#0D1117"
  accent-fill-dark: "#73B1FF"
  accent-text-dark: "#85BAFF"
  accent-wash-dark: "#18283D"
typography:
  display:
    fontFamily: '"Instrument Serif", "Source Han Serif SC", "Songti SC", Georgia, serif'
    fontSize: 36px
    fontWeight: 400
    lineHeight: 1.15
  title:
    fontFamily: '"Plus Jakarta Sans", "PingFang SC", "Noto Sans SC", system-ui, sans-serif'
    fontSize: 18px
    fontWeight: 600
    lineHeight: 1.35
  body:
    fontFamily: '"Plus Jakarta Sans", "PingFang SC", "Noto Sans SC", system-ui, sans-serif'
    fontSize: 15px
    fontWeight: 400
    lineHeight: 1.65
  meta:
    fontFamily: '"Plus Jakarta Sans", "PingFang SC", "Noto Sans SC", system-ui, sans-serif'
    fontSize: 12px
    fontWeight: 500
    lineHeight: 1.45
  code:
    fontFamily: '"JetBrains Mono", ui-monospace, SFMono-Regular, monospace'
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.55
rounded:
  check: 4px
  control: 10px
  surface: 20px
  pill: 999px
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 32px
  xxl: 48px
---

## Overview

柔雾渐变（Air Bloom）is a dual-mode soft-mist atmospheric gradient design language built on two distinct layers: an **Atmospheric Bloom Layer** (a feathered three-stop radial gradient composed strictly from `{colors.bloom-start}`, `{colors.bloom-mid}`, and `{colors.bloom-core}` over `{colors.canvas}`) and a **Protective Sheet Floor** (`{colors.surface}`, upgrading to opaque `{colors.surface-solid}` under reduced transparency or high contrast).

The bloom layer carries the view's single chromatic **Focal Budget** (`DA10`). Cards, forms, navigation rails, and prose sit on the protective sheet so every foreground text and control boundary passes WCAG 2.2 AA even over high-chroma bloom cores. Light and dark groups ship together; follow `prefers-color-scheme: dark` by default and let an explicit `data-theme` selection win in both directions.

## Colourway

The colourway is a curated-only dial (`air-bloom` model) shipping 10 calibrated soft-mist gradient presets. `apply` picks a preset from `--palette <preset>`, a chromatic brand accent within `12°` of one preset anchor, bilingual domain keywords in `--prompt` and project metadata, or the default preset. Arbitrary `hue:<0-359>` derivation exits with code `2` so every three-stop bloom preserves its calibrated transitions and contrast gates.

<!-- palette:begin colourway -->
Colourway: `glacier-mist` (冰川薄雾 · Glacier Mist / Glacier Mist).

- Source: first-party, MIT, color-stops-only.
- Available presets (curated-only): `glacier-mist`, `peach-cloud`, `sakura-silk`, `citrus-sun`, `wisteria-air`, `matcha-dew`, `coral-dawn`, `honey-champagne`, `lagoon-breeze`, `rose-quartz`.

| Role | Value |
| --- | --- |
| `canvas` | `#FFFFFF` |
| `bloom-start` | `#A2EFE8` |
| `bloom-mid` | `#70C4FA` |
| `bloom-core` | `#4E8BFF` |
| `surface` | `rgba(255,255,255,0.78)` |
| `surface-solid` | `#FFFFFF` |
| `surface-muted` | `rgba(27,36,48,0.05)` |
| `border-subtle` | `rgba(27,36,48,0.12)` |
| `control-edge` | `rgba(27,36,48,0.56)` |
| `ink` | `#1B2430` |
| `muted` | `#4A5666` |
| `on-accent` | `#FFFFFF` |
| `accent-fill` | `#2D6FBE` |
| `accent-text` | `#2264B2` |
| `accent-wash` | `#E7F1FF` |
<!-- palette:end colourway -->

<!-- palette:begin colourway-dark -->
Dark group of `glacier-mist` (冰川薄雾 · Glacier Mist / Glacier Mist).

| Role | Value |
| --- | --- |
| `canvas` | `#0D1117` |
| `bloom-start` | `#00322F` |
| `bloom-mid` | `#00283F` |
| `bloom-core` | `#081E47` |
| `surface` | `rgba(22,28,38,0.78)` |
| `surface-solid` | `#161C26` |
| `surface-muted` | `rgba(238,242,247,0.06)` |
| `border-subtle` | `rgba(238,242,247,0.12)` |
| `control-edge` | `rgba(238,242,247,0.44)` |
| `ink` | `#EEF2F7` |
| `muted` | `#A4B0C0` |
| `on-accent` | `#0D1117` |
| `accent-fill` | `#73B1FF` |
| `accent-text` | `#85BAFF` |
| `accent-wash` | `#18283D` |
<!-- palette:end colourway-dark -->

To switch colourways, rerun `apply style:air-bloom --force --palette <preset>`, or export standalone CSS tokens for an existing layout via `palette style:air-bloom --palette <preset> --format css`. Do not hand-edit individual dial hex values; the contrast tables under Accessibility belong strictly to the active colourway.

## Colors

### Two-layer atmospheric material

- **Atmospheric Bloom Layer**: paint `{colors.canvas}` (`{colors.canvas-dark}` in dark mode) topped by three wide feathered radial stops—`{colors.bloom-start}`, `{colors.bloom-mid}`, and `{colors.bloom-core}`—fading smoothly to transparent at `68%–72%` radius. Add only subtle fine film grain (`opacity <= 0.04`, per `references/texture.md`) when desired.
- **Protective Sheet Floor**: place content cards, panels, dialogs, and navigation containers on `{colors.surface}` (`{colors.surface-dark}` in dark mode) with `1px solid {colors.border-subtle}` and `backdrop-filter: blur(18px) saturate(1.12)` where supported. Under `prefers-reduced-transparency: reduce`, `prefers-contrast: more`, or `@supports not (backdrop-filter: blur(1px))`, promote `--color-surface` directly to `{colors.surface-solid}` (`{colors.surface-solid-dark}`).
- **Nested inset troughs**: use `{colors.surface-muted}` (`{colors.surface-muted-dark}`) inside a protective sheet for quiet groupings without stacking borders or outer drop shadows.

### Neutral ink, boundaries, and single accent family

- `{colors.ink}` / `{colors.ink-dark}`: headings, primary copy, and primary numerals (`>= 4.5:1` on `{colors.canvas}`, `{colors.surface}`, `{colors.surface-solid}`, `{colors.surface-muted}`, and `{colors.accent-wash}`).
- `{colors.muted}` / `{colors.muted-dark}`: captions, metadata, table headers, and enabled input placeholders (`>= 4.5:1` across canvas and protective sheets; never placed unshielded over raw bloom cores).
- `{colors.control-edge}` / `{colors.control-edge-dark}`: `1px` boundary for enabled text inputs, selects, checkboxes, radios, and off switches (`>= 3.0:1` over worst protective sheet and opaque fallback).
- `{colors.border-subtle}` / `{colors.border-subtle-dark}`: decorative hairlines and sheet edges only; never a form control boundary.
- `{colors.accent-fill}`, `{colors.accent-text}`, `{colors.accent-wash}`, and `{colors.on-accent}` (plus `-dark` twins): single hue-calibrated action family for primary buttons, active chips, links, and immediate `2px` keyboard focus rings.

## Dual-Mode CSS Tokens

Copy this token layer directly, or export any of the 10 presets standalone via `palette style:air-bloom --palette <preset> --format css`:

<!-- palette:begin tokens-css -->
```css
:root {
  color-scheme: light;
  --color-canvas: #FFFFFF;
  --color-bloom-start: #A2EFE8;
  --color-bloom-mid: #70C4FA;
  --color-bloom-core: #4E8BFF;
  --color-surface: rgba(255,255,255,0.78);
  --color-surface-solid: #FFFFFF;
  --color-surface-muted: rgba(27,36,48,0.05);
  --color-border-subtle: rgba(27,36,48,0.12);
  --color-control-edge: rgba(27,36,48,0.56);
  --color-ink: #1B2430;
  --color-muted: #4A5666;
  --color-on-accent: #FFFFFF;
  --color-accent-fill: #2D6FBE;
  --color-accent-text: #2264B2;
  --color-accent-wash: #E7F1FF;
  --bg-air-bloom: radial-gradient(62% 56% at 24% 34%, var(--color-bloom-start) 0%, transparent 68%), radial-gradient(58% 54% at 52% 54%, var(--color-bloom-mid) 0%, transparent 70%), radial-gradient(56% 52% at 76% 62%, var(--color-bloom-core) 0%, transparent 72%), var(--color-canvas);
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --color-canvas: #0D1117;
    --color-bloom-start: #00322F;
    --color-bloom-mid: #00283F;
    --color-bloom-core: #081E47;
    --color-surface: rgba(22,28,38,0.78);
    --color-surface-solid: #161C26;
    --color-surface-muted: rgba(238,242,247,0.06);
    --color-border-subtle: rgba(238,242,247,0.12);
    --color-control-edge: rgba(238,242,247,0.44);
    --color-ink: #EEF2F7;
    --color-muted: #A4B0C0;
    --color-on-accent: #0D1117;
    --color-accent-fill: #73B1FF;
    --color-accent-text: #85BAFF;
    --color-accent-wash: #18283D;
    --bg-air-bloom: radial-gradient(62% 56% at 24% 34%, var(--color-bloom-start) 0%, transparent 68%), radial-gradient(58% 54% at 52% 54%, var(--color-bloom-mid) 0%, transparent 70%), radial-gradient(56% 52% at 76% 62%, var(--color-bloom-core) 0%, transparent 72%), var(--color-canvas);
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --color-canvas: #0D1117;
  --color-bloom-start: #00322F;
  --color-bloom-mid: #00283F;
  --color-bloom-core: #081E47;
  --color-surface: rgba(22,28,38,0.78);
  --color-surface-solid: #161C26;
  --color-surface-muted: rgba(238,242,247,0.06);
  --color-border-subtle: rgba(238,242,247,0.12);
  --color-control-edge: rgba(238,242,247,0.44);
  --color-ink: #EEF2F7;
  --color-muted: #A4B0C0;
  --color-on-accent: #0D1117;
  --color-accent-fill: #73B1FF;
  --color-accent-text: #85BAFF;
  --color-accent-wash: #18283D;
  --bg-air-bloom: radial-gradient(62% 56% at 24% 34%, var(--color-bloom-start) 0%, transparent 68%), radial-gradient(58% 54% at 52% 54%, var(--color-bloom-mid) 0%, transparent 70%), radial-gradient(56% 52% at 76% 62%, var(--color-bloom-core) 0%, transparent 72%), var(--color-canvas);
}
@media (prefers-reduced-transparency: reduce), (prefers-contrast: more) {
  :root {
    --color-surface: var(--color-surface-solid);
  }
}
:root[data-surface="opaque"] {
  --color-surface: var(--color-surface-solid);
}
```
<!-- palette:end tokens-css -->

## Typography

Pair a serif display voice (`{typography.display}`) for short editorial headlines with a geometric sans family (`{typography.title}`, `{typography.body}`, `{typography.meta}`) for UI chrome and bilingual prose, and monospace (`{typography.code}`) with `tabular-nums` for hex readouts and numeric metrics. Keep running Chinese body line-height at `1.65` with zero negative letter-spacing.

| Role | Token | Size | Weight | Notes |
| --- | --- | --- | --- | --- |
| Display | `{typography.display}` | 36px | 400 | Short section or hero titles; no negative CJK tracking |
| Title | `{typography.title}` | 18px | 600 | Card and panel headings |
| Body | `{typography.body}` | 15px | 400 | Line-height `1.65`; measure `55–70ch` |
| Meta | `{typography.meta}` | 12px | 500 | Color `{colors.muted}`; captions and labels |
| Code | `{typography.code}` | 13px | 400 | Swatch hex codes, tokens, and numeric tables (`tabular-nums`) |

## Layout

Follow the 4px spacing scale (`{spacing.xs}` `4px` through `{spacing.xxl}` `48px`) and **Gestalt Spacing Hierarchy** (`intra-group < sibling-group < section`; `inner-gap <= container-padding < outer-gap`). Leave open breathing room around protective sheets (`>= 24px` outer viewport margin on desktop, `>= 16px` on narrow viewports) so the **Atmospheric Bloom Layer** remains visible without crowding content. Keep visual container nesting to at most three levels (`canvas` -> `surface` -> `surface-muted`).

## Elevation & Depth

Depth comes from the luminous soft-mist bloom behind translucent protective sheets (`{colors.surface}`) plus a `1px` `{colors.border-subtle}` edge and one gentle neutral shadow (`0 16px 40px -24px rgba(15, 23, 42, 0.14)` in light mode; `0 20px 44px -24px rgba(0, 0, 0, 0.45)` in dark mode). Limit blurred overlays to at most 6 per viewport and never animate `backdrop-filter`.

## Shapes

| Token | Radius | Use |
| --- | --- | --- |
| `{rounded.check}` | 4px | Checkboxes and compact keycaps |
| `{rounded.control}` | 10px | Text inputs, selects, secondary buttons, swatch pills |
| `{rounded.surface}` | 20px | Protective content sheets and modal panels |
| `{rounded.pill}` | 999px | Primary action pills, status tags, and mode toggles |

## Accessibility

Every preset is mechanically gated with unrounded WCAG 2.2 AA contrast ratios across `{colors.canvas}`, all four composited protective sheets (`{colors.surface}` over `{colors.canvas}`, `{colors.bloom-start}`, `{colors.bloom-mid}`, and `{colors.bloom-core}`), `{colors.surface-solid}`, `{colors.surface-muted}`, `{colors.accent-wash}`, and `{colors.on-accent}` on `{colors.accent-fill}` (`17` gated pairs + `2` reported pairs per mode, `34` gated pairs total).

<!-- palette:begin contrast -->
Light group worst-surface minimums over canvas and all three bloom stops: ink on protective sheet 12.35:1, muted on protective sheet 5.89:1, control-edge 3.47:1 (>= 3:1), accent-fill 4.01:1 (>= 3:1), on-accent 5.09:1 (>= 4.5:1), accent-text 4.69:1 (>= 4.5:1); direct ink on worst raw bloom stop is 4.82:1 (>= 4.5:1).

| ID | 前景 | 背景 | 比值 | 门槛 | 用途 |
| --- | --- | --- | --- | --- | --- |
| `ink-canvas` | `#1B2430` | `#FFFFFF` | 15.65 | 4.5 | 正文/标题,纯画布底 |
| `ink-surface-solid` | `#1B2430` | `#FFFFFF` | 15.65 | 4.5 | 正文/标题,不透明回退托板 |
| `ink-surface-worst` | `#1B2430` | 白 0.78 叠 `#4E8BFF` (bloom-core) | 12.35 | 4.5 | 正文/标题,最差保护托板 |
| `ink-surface-muted-worst` | `#1B2430` | `#1B2430` 0.05 叠 (白 0.78 叠 `#4E8BFF` (bloom-core)) | 11.26 | 4.5 | 正文/标题,最差次级凹槽 |
| `muted-canvas` | `#4A5666` | `#FFFFFF` | 7.46 | 4.5 | 次要文字,纯画布底 |
| `muted-surface-solid` | `#4A5666` | `#FFFFFF` | 7.46 | 4.5 | 次要文字,不透明回退托板 |
| `muted-surface-worst` | `#4A5666` | 白 0.78 叠 `#4E8BFF` (bloom-core) | 5.89 | 4.5 | 次要文字,最差保护托板 |
| `muted-surface-muted-worst` | `#4A5666` | `#1B2430` 0.05 叠 (白 0.78 叠 `#4E8BFF` (bloom-core)) | 5.37 | 4.5 | 次要文字,最差次级凹槽 |
| `control-edge-surface-solid` | `#1B2430` 0.56 叠不透明托板 | `#FFFFFF` | 3.77 | 3 | 表单控件边界,不透明回退托板 |
| `control-edge-surface-worst` | `#1B2430` 0.56 叠保护托板 | 白 0.78 叠 `#4E8BFF` (bloom-core) | 3.47 | 3 | 表单控件边界,最差保护托板 |
| `accent-fill-surface-solid` | `#2D6FBE` | `#FFFFFF` | 5.09 | 3 | 主强调填充/聚焦环,不透明回退托板 |
| `accent-fill-surface-worst` | `#2D6FBE` | 白 0.78 叠 `#4E8BFF` (bloom-core) | 4.01 | 3 | 主强调填充/聚焦环,最差保护托板 |
| `on-accent-accent-fill` | `#FFFFFF` | `#2D6FBE` | 5.09 | 4.5 | 主按钮/强调块前景字 |
| `accent-text-surface-solid` | `#2264B2` | `#FFFFFF` | 5.94 | 4.5 | 主强调正文/链接,不透明回退托板 |
| `accent-text-surface-worst` | `#2264B2` | 白 0.78 叠 `#4E8BFF` (bloom-core) | 4.69 | 4.5 | 主强调正文/链接,最差保护托板 |
| `accent-text-wash` | `#2264B2` | `#E7F1FF` | 5.21 | 4.5 | 主强调洗色标签正文 |
| `ink-accent-wash` | `#1B2430` | `#E7F1FF` | 13.73 | 4.5 | 洗色底上的中性正文 |
| `ink-bloom-worst` | `#1B2430` | `#4E8BFF` (bloom-core) | 4.82 | 只报告 | 正文直压原雾核,只报告,本色板可以 |
| `border-subtle-surface` | `#E4E5E6` | `#FFFFFF` | 1.26 | 只报告 | 装饰发丝线,只报告,不可作控件边界 |
<!-- palette:end contrast -->

### Dark group contrast

The dark group enforces the same `17` gated pairs and `2` reported pairs across `{colors.canvas-dark}`, `{colors.bloom-start-dark}`, `{colors.bloom-mid-dark}`, `{colors.bloom-core-dark}`, `{colors.surface-dark}`, `{colors.surface-solid-dark}`, `{colors.surface-muted-dark}`, `{colors.accent-wash-dark}`, and `{colors.on-accent-dark}` on `{colors.accent-fill-dark}`.

<!-- palette:begin contrast-dark -->
Dark group worst-surface minimums over canvas and all three bloom stops: ink on protective sheet 14.68:1, muted on protective sheet 7.51:1, control-edge 3.91:1 (>= 3:1), accent-fill 7.44:1 (>= 3:1), on-accent 8.53:1 (>= 4.5:1), accent-text 8.23:1 (>= 4.5:1); direct ink on worst raw bloom stop is 12.48:1 (>= 4.5:1).

| ID | 前景 | 背景 | 比值 | 门槛 | 用途 |
| --- | --- | --- | --- | --- | --- |
| `ink-canvas` | `#EEF2F7` | `#0D1117` | 16.83 | 4.5 | 正文/标题,纯画布底 |
| `ink-surface-solid` | `#EEF2F7` | `#161C26` | 15.21 | 4.5 | 正文/标题,不透明回退托板 |
| `ink-surface-worst` | `#EEF2F7` | `#161C26` 0.78 叠 `#00322F` (bloom-start) | 14.68 | 4.5 | 正文/标题,最差保护托板 |
| `ink-surface-muted-worst` | `#EEF2F7` | `#EEF2F7` 0.06 叠 (`#161C26` 0.78 叠 `#00322F` (bloom-start)) | 12.49 | 4.5 | 正文/标题,最差次级凹槽 |
| `muted-canvas` | `#A4B0C0` | `#0D1117` | 8.61 | 4.5 | 次要文字,纯画布底 |
| `muted-surface-solid` | `#A4B0C0` | `#161C26` | 7.78 | 4.5 | 次要文字,不透明回退托板 |
| `muted-surface-worst` | `#A4B0C0` | `#161C26` 0.78 叠 `#00322F` (bloom-start) | 7.51 | 4.5 | 次要文字,最差保护托板 |
| `muted-surface-muted-worst` | `#A4B0C0` | `#EEF2F7` 0.06 叠 (`#161C26` 0.78 叠 `#00322F` (bloom-start)) | 6.39 | 4.5 | 次要文字,最差次级凹槽 |
| `control-edge-surface-solid` | `#EEF2F7` 0.44 叠不透明托板 | `#161C26` | 3.96 | 3 | 表单控件边界,不透明回退托板 |
| `control-edge-surface-worst` | `#EEF2F7` 0.44 叠保护托板 | `#161C26` 0.78 叠 `#00322F` (bloom-start) | 3.91 | 3 | 表单控件边界,最差保护托板 |
| `accent-fill-surface-solid` | `#73B1FF` | `#161C26` | 7.70 | 3 | 主强调填充/聚焦环,不透明回退托板 |
| `accent-fill-surface-worst` | `#73B1FF` | `#161C26` 0.78 叠 `#00322F` (bloom-start) | 7.44 | 3 | 主强调填充/聚焦环,最差保护托板 |
| `on-accent-accent-fill` | `#0D1117` | `#73B1FF` | 8.53 | 4.5 | 主按钮/强调块前景字 |
| `accent-text-surface-solid` | `#85BAFF` | `#161C26` | 8.52 | 4.5 | 主强调正文/链接,不透明回退托板 |
| `accent-text-surface-worst` | `#85BAFF` | `#161C26` 0.78 叠 `#00322F` (bloom-start) | 8.23 | 4.5 | 主强调正文/链接,最差保护托板 |
| `accent-text-wash` | `#85BAFF` | `#18283D` | 7.42 | 4.5 | 主强调洗色标签正文 |
| `ink-accent-wash` | `#EEF2F7` | `#18283D` | 13.25 | 4.5 | 洗色底上的中性正文 |
| `ink-bloom-worst` | `#EEF2F7` | `#00322F` (bloom-start) | 12.48 | 只报告 | 正文直压原雾核,只报告,本色板可以 |
| `border-subtle-surface` | `#30363F` | `#161C26` | 1.40 | 只报告 | 装饰发丝线,只报告,不可作控件边界 |
<!-- palette:end contrast-dark -->

### Control boundaries

| Control | Identified by | Boundary & text rule |
| --- | --- | --- |
| Text input, textarea, select | `1px` `{colors.control-edge}` on `{colors.surface}` | Required `>= 3.0:1`; placeholder uses `{colors.muted}` (`>= 4.5:1`) |
| Checkbox or radio (unchecked) | `1px` `{colors.control-edge}` | Required `>= 3.0:1` across protective and opaque sheets |
| Primary action button | Fill `{colors.accent-fill}`, label `{colors.on-accent}` | Label `>= 4.5:1`; fill `>= 3.0:1`; no extra grey outline |
| Accent tag / pill | Fill `{colors.accent-wash}`, text `{colors.accent-text}` | Text on wash `>= 4.5:1` |
| Keyboard focus ring | `2px` `{colors.accent-fill}`, `2px` offset | Immediate visibility; zero transition delay |

## Writing Tone

Write direct, unhurried, concrete copy that states function, value, or state plainly. Avoid exclamation-heavy marketing clichés or fabricated metrics.

## Do's and Don'ts

### Do

- Paint gradients exclusively from the declared `{colors.bloom-start}`, `{colors.bloom-mid}`, `{colors.bloom-core}`, and `{colors.canvas}` tokens (and `-dark` twins) so `slop_check.mjs` Gate `2a` recognizes the declared gradient material automatically.
- Place body copy, secondary text, and interactive forms on `{colors.surface}` (or `{colors.surface-solid}` under opaque fallback), especially when a bloom core has high chroma (such as `glacier-mist` or `lagoon-breeze`).
- Treat the **Atmospheric Bloom Layer** as the single chromatic focal surface per viewport (`DA10` Focal Budget) and use solid `{colors.accent-fill}` / `{colors.accent-wash}` for controls.
- Switch presets only through `apply style:air-bloom --force --palette <preset>` or `palette style:air-bloom --palette <preset> --format css`.
- Honor `prefers-reduced-transparency: reduce`, `prefers-contrast: more`, and `prefers-reduced-motion: reduce`.

### Don't

- Don't place `{colors.muted}` text or white text directly on unshielded bloom cores without a protective sheet; check the measured `ink-bloom-worst` row before placing even large headlines over a bloom.
- Don't stack competing saturated gradient cards, gradient-clipped headlines (`2b`), or neon outer glows on top of the bloom field (`DA10`).
- Don't use `{colors.border-subtle}` as a form input or checkbox border; use `{colors.control-edge}`.
- Don't pass `--palette hue:<0-359>` to `style:air-bloom` or hand-edit single dial hexes; select one of the 10 curated presets.
- Don't mix light-group tokens onto dark-group surfaces.

## Responsive Behavior

On desktop viewports (`>= 960px`), keep generous viewport padding (`32px–48px`) around protective sheets so the multi-blob bloom frames the workspace. On narrow viewports (`<= 768px`), stack content cards into a single column with `16px` horizontal margins, keep touch targets `>= 44px`, and simplify bloom radial radii so no horizontal overflow occurs. Under `prefers-reduced-transparency: reduce` or `prefers-contrast: more`, switch `--color-surface` to `--color-surface-solid` and disable `backdrop-filter`.

## Known Gaps

- Curated colourways only: arbitrary `hue:<0-359>` derivation is intentionally rejected (exit `2`) to preserve calibrated three-stop soft-mist transitions and 34-pair AA compliance.
- Contrast gates verify `{colors.canvas}` and all three bloom stops individually under `{colors.surface}`, plus opaque fallbacks and accent washes; placing text over embedded user photography still requires its own opaque backing plate.
- Offline interactive preview (`assets/reference/air-bloom/index.html`) uses pure CSS radial gradients and inline SVG grain with zero external requests; rendering fidelity of multi-blob soft-mist blooms in non-Web native stacks (GPUI / Swift AppKit) remains `未验证`.
