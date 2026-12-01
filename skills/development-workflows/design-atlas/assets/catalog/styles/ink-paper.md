---
version: alpha
name: 纸墨工作台 · Ink & Paper
description: "Opaque dual-mode paper-and-ink workbench with three layered surfaces, restrained semantic inks, and automated WCAG 2.2 AA contrast gates across every curated colourway."
colors:
  canvas: "#FFFCF0"
  surface: "#F2F0E5"
  surface-raised: "#E6E4D9"
  border-subtle: "#CECDC3"
  subtle: "#B7B5AC"
  control-edge: "#6F6E69"
  muted: "#575653"
  ink: "#100F0F"
  on-accent: "#FFFCF0"
  accent-fill: "#BC5215"
  accent-text: "#9D4310"
  accent-wash: "#FFE7CE"
  danger-fill: "#AF3029"
  danger-text: "#AF3029"
  danger-wash: "#FFE1D5"
  warning-fill: "#8E6B01"
  warning-text: "#664D01"
  warning-wash: "#FAEEC6"
  success-fill: "#536907"
  success-text: "#536907"
  success-wash: "#EDEECF"
  info-fill: "#205EA6"
  info-text: "#205EA6"
  info-wash: "#E1ECEB"
  code-fill: "#1C6C66"
  code-text: "#1C6C66"
  code-wash: "#DDF1E4"
  syntax-fill: "#5E409D"
  syntax-text: "#5E409D"
  syntax-wash: "#F0EAEC"
  series-fill: "#A02F6F"
  series-text: "#A02F6F"
  series-wash: "#FEE4E5"
  canvas-dark: "#100F0F"
  surface-dark: "#1C1B1A"
  surface-raised-dark: "#282726"
  border-subtle-dark: "#403E3C"
  subtle-dark: "#575653"
  control-edge-dark: "#878580"
  muted-dark: "#9F9D96"
  ink-dark: "#CECDC3"
  on-accent-dark: "#100F0F"
  accent-fill-dark: "#DA702C"
  accent-text-dark: "#EC8B49"
  accent-wash-dark: "#40200D"
  danger-fill-dark: "#E8705F"
  danger-text-dark: "#E8705F"
  danger-wash-dark: "#3E1715"
  warning-fill-dark: "#D0A215"
  warning-text-dark: "#D0A215"
  warning-wash-dark: "#3A2D04"
  success-fill-dark: "#879A39"
  success-text-dark: "#879A39"
  success-wash-dark: "#252D09"
  info-fill-dark: "#4385BE"
  info-text-dark: "#66A0C8"
  info-wash-dark: "#12253B"
  code-fill-dark: "#3AA99F"
  code-text-dark: "#3AA99F"
  code-wash-dark: "#122F2C"
  syntax-fill-dark: "#8B7EC8"
  syntax-text-dark: "#A699D0"
  syntax-wash-dark: "#261C39"
  series-fill-dark: "#CE5D97"
  series-text-dark: "#E47DA8"
  series-wash-dark: "#39172B"
typography:
  display:
    fontFamily: 'Newsreader, "Source Han Serif SC", "Songti SC", Georgia, serif'
    fontSize: 28px
    fontWeight: 600
    lineHeight: 1.25
  title:
    fontFamily: '"IBM Plex Sans", "PingFang SC", "Noto Sans SC", sans-serif'
    fontSize: 16px
    fontWeight: 600
    lineHeight: 1.4
  body:
    fontFamily: '"IBM Plex Sans", "PingFang SC", "Noto Sans SC", sans-serif'
    fontSize: 15px
    fontWeight: 400
    lineHeight: 1.7
  meta:
    fontFamily: '"IBM Plex Sans", "PingFang SC", "Noto Sans SC", sans-serif'
    fontSize: 12px
    fontWeight: 400
    lineHeight: 1.5
  code:
    fontFamily: '"IBM Plex Mono", ui-monospace, SFMono-Regular, monospace'
    fontSize: 13px
    fontWeight: 400
    lineHeight: 1.6
rounded:
  check: 4px
  control: 6px
  surface: 8px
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

纸墨工作台（Ink & Paper）is an opaque, dual-mode design system for documentation, knowledge bases, reading workbenches, and restrained tools. Every surface is solid paper or solid ink—no translucent glass, no neon gradients, and no pure-white or blue-black stock templates. Depth comes from three stepped opaque grounds (`{colors.canvas}`, `{colors.surface}`, `{colors.surface-raised}`), hairline rules (`{colors.border-subtle}`), and clear typographic rhythm.

The system ships light and dark modes together as one contract. Every token in frontmatter has a `-dark` twin. Follow `prefers-color-scheme: dark` by default, and let an explicit `data-theme` choice by the reader win in both directions.

## Colourway

The colourway is a curated-only dial (`semantic-ink` model). `apply` selects a preset from an explicit `--palette <preset>`, a matching chromatic brand accent token, domain keywords in `--prompt` and project text, or the default preset. Arbitrary `hue:<0-359>` derivation is refused (exit 2) so every multi-hue ink family keeps its calibrated harmony and AA compliance.

<!-- palette:begin colourway -->
Colourway: `flexoki` (暖纸印墨 · Flexoki / Flexoki warm paper & ink).

- Source: kepano/flexoki@8d723ba, css/flexoki.css, MIT, exact-subset.
- Available presets (curated-only): `flexoki`, `stone-brass`, `rose-pine`, `everforest`, `kanagawa`, `nord-slate`.

| Role | Hex |
| --- | --- |
| `canvas` | `#FFFCF0` |
| `surface` | `#F2F0E5` |
| `surface-raised` | `#E6E4D9` |
| `border-subtle` | `#CECDC3` |
| `subtle` | `#B7B5AC` |
| `control-edge` | `#6F6E69` |
| `muted` | `#575653` |
| `ink` | `#100F0F` |
| `on-accent` | `#FFFCF0` |
| `accent-fill` | `#BC5215` |
| `accent-text` | `#9D4310` |
| `accent-wash` | `#FFE7CE` |
| `danger-fill` | `#AF3029` |
| `danger-text` | `#AF3029` |
| `danger-wash` | `#FFE1D5` |
| `warning-fill` | `#8E6B01` |
| `warning-text` | `#664D01` |
| `warning-wash` | `#FAEEC6` |
| `success-fill` | `#536907` |
| `success-text` | `#536907` |
| `success-wash` | `#EDEECF` |
| `info-fill` | `#205EA6` |
| `info-text` | `#205EA6` |
| `info-wash` | `#E1ECEB` |
| `code-fill` | `#1C6C66` |
| `code-text` | `#1C6C66` |
| `code-wash` | `#DDF1E4` |
| `syntax-fill` | `#5E409D` |
| `syntax-text` | `#5E409D` |
| `syntax-wash` | `#F0EAEC` |
| `series-fill` | `#A02F6F` |
| `series-text` | `#A02F6F` |
| `series-wash` | `#FEE4E5` |
<!-- palette:end colourway -->

<!-- palette:begin colourway-dark -->
Dark group of `flexoki` (暖纸印墨 · Flexoki / Flexoki warm paper & ink).

| Role | Hex |
| --- | --- |
| `canvas` | `#100F0F` |
| `surface` | `#1C1B1A` |
| `surface-raised` | `#282726` |
| `border-subtle` | `#403E3C` |
| `subtle` | `#575653` |
| `control-edge` | `#878580` |
| `muted` | `#9F9D96` |
| `ink` | `#CECDC3` |
| `on-accent` | `#100F0F` |
| `accent-fill` | `#DA702C` |
| `accent-text` | `#EC8B49` |
| `accent-wash` | `#40200D` |
| `danger-fill` | `#E8705F` |
| `danger-text` | `#E8705F` |
| `danger-wash` | `#3E1715` |
| `warning-fill` | `#D0A215` |
| `warning-text` | `#D0A215` |
| `warning-wash` | `#3A2D04` |
| `success-fill` | `#879A39` |
| `success-text` | `#879A39` |
| `success-wash` | `#252D09` |
| `info-fill` | `#4385BE` |
| `info-text` | `#66A0C8` |
| `info-wash` | `#12253B` |
| `code-fill` | `#3AA99F` |
| `code-text` | `#3AA99F` |
| `code-wash` | `#122F2C` |
| `syntax-fill` | `#8B7EC8` |
| `syntax-text` | `#A699D0` |
| `syntax-wash` | `#261C39` |
| `series-fill` | `#CE5D97` |
| `series-text` | `#E47DA8` |
| `series-wash` | `#39172B` |
<!-- palette:end colourway-dark -->

To switch presets, rerun `apply style:ink-paper --force --palette <preset>` or export tokens directly with `palette style:ink-paper --palette <preset> --format css`. Do not edit individual hex values by hand; all measured contrast tables under Accessibility belong strictly to the active colourway.

## Colors

### Three opaque surface tiers

- `{colors.canvas}` (`{colors.canvas-dark}` in dark mode): primary reading canvas and page ground.
- `{colors.surface}` (`{colors.surface-dark}` in dark mode): secondary cards, sidebars, callouts, and table headers.
- `{colors.surface-raised}` (`{colors.surface-raised-dark}` in dark mode): hovered table rows, active navigation items, popovers, dropdown menus, and elevated panels.

Allowed content boundary on `{colors.surface-raised}`: `{colors.ink}`, `{colors.muted}`, `{colors.control-edge}`, all eight semantic `text` roles, all eight semantic `fill` roles, plus purely decorative `{colors.border-subtle}` dividers and disabled `{colors.subtle}` cues. Every allowed text, fill, and control-edge pairing on `{colors.surface-raised}` passes the same WCAG 2.2 AA threshold as `{colors.canvas}` and `{colors.surface}`.

### Neutral text and boundary roles

- `{colors.ink}`: headings, primary body copy, active labels, and primary figures across all three surface tiers (`>= 4.5:1`).
- `{colors.muted}`: secondary copy, captions, metadata, table headers, and **enabled form input placeholder text** across all three surface tiers (`>= 4.5:1`).
- `{colors.control-edge}`: 1px boundaries of enabled text inputs, textareas, selects, unchecked checkboxes/radios, and off switches across all three surface tiers (`>= 3.0:1`).
- `{colors.border-subtle}`: decorative dividers, card outlines, and horizontal rules only. Reported in the contrast table with no 3:1 gate; never use as a form control boundary.
- `{colors.subtle}`: **strictly restricted to disabled controls (paired with `disabled` or `aria-disabled="true"` plus non-color cues such as explicit disabled text or cursor state) and purely decorative hints**. Never use `{colors.subtle}` for enabled placeholder text, captions, or required labels.

### Eight restrained semantic ink families

Each semantic family separates filled accents (`fill`, `>= 3.0:1` against all three surfaces) from small body text (`text`, `>= 4.5:1` against all three surfaces and its paired `wash`), and pairs every `fill` with one mode-shared foreground label `{colors.on-accent}` (`>= 4.5:1` on all eight `fill` roles):

- `accent` (`{colors.accent-fill}`, `{colors.accent-text}`, `{colors.accent-wash}`): primary buttons, active indicators, and focus rings.
- `danger` (`{colors.danger-fill}`, `{colors.danger-text}`, `{colors.danger-wash}`): destructive actions, validation errors, and failed states.
- `warning` (`{colors.warning-fill}`, `{colors.warning-text}`, `{colors.warning-wash}`): cautionary notices, pending checks, and non-blocking warnings.
- `success` (`{colors.success-fill}`, `{colors.success-text}`, `{colors.success-wash}`): passing gates, verified states, and completed runs.
- `info` (`{colors.info-fill}`, `{colors.info-text}`, `{colors.info-wash}`): hyperlinks, cross-references, and informational banners.
- `code` (`{colors.code-fill}`, `{colors.code-text}`, `{colors.code-wash}`): inline code badges, CLI flags, and technical tags.
- `syntax` (`{colors.syntax-fill}`, `{colors.syntax-text}`, `{colors.syntax-wash}`): language keywords, schema constants, and taxonomy chips.
- `series` (`{colors.series-fill}`, `{colors.series-text}`, `{colors.series-wash}`): secondary chart series and comparative highlights.

## Dual-Mode CSS Tokens

Copy this token block directly, or generate it standalone via `palette style:ink-paper --palette <preset> --format css`:

<!-- palette:begin tokens-css -->
```css
:root {
  color-scheme: light;
  --color-canvas: #FFFCF0;
  --color-surface: #F2F0E5;
  --color-surface-raised: #E6E4D9;
  --color-border-subtle: #CECDC3;
  --color-subtle: #B7B5AC;
  --color-control-edge: #6F6E69;
  --color-muted: #575653;
  --color-ink: #100F0F;
  --color-on-accent: #FFFCF0;
  --color-accent-fill: #BC5215;
  --color-accent-text: #9D4310;
  --color-accent-wash: #FFE7CE;
  --color-danger-fill: #AF3029;
  --color-danger-text: #AF3029;
  --color-danger-wash: #FFE1D5;
  --color-warning-fill: #8E6B01;
  --color-warning-text: #664D01;
  --color-warning-wash: #FAEEC6;
  --color-success-fill: #536907;
  --color-success-text: #536907;
  --color-success-wash: #EDEECF;
  --color-info-fill: #205EA6;
  --color-info-text: #205EA6;
  --color-info-wash: #E1ECEB;
  --color-code-fill: #1C6C66;
  --color-code-text: #1C6C66;
  --color-code-wash: #DDF1E4;
  --color-syntax-fill: #5E409D;
  --color-syntax-text: #5E409D;
  --color-syntax-wash: #F0EAEC;
  --color-series-fill: #A02F6F;
  --color-series-text: #A02F6F;
  --color-series-wash: #FEE4E5;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --color-canvas: #100F0F;
    --color-surface: #1C1B1A;
    --color-surface-raised: #282726;
    --color-border-subtle: #403E3C;
    --color-subtle: #575653;
    --color-control-edge: #878580;
    --color-muted: #9F9D96;
    --color-ink: #CECDC3;
    --color-on-accent: #100F0F;
    --color-accent-fill: #DA702C;
    --color-accent-text: #EC8B49;
    --color-accent-wash: #40200D;
    --color-danger-fill: #E8705F;
    --color-danger-text: #E8705F;
    --color-danger-wash: #3E1715;
    --color-warning-fill: #D0A215;
    --color-warning-text: #D0A215;
    --color-warning-wash: #3A2D04;
    --color-success-fill: #879A39;
    --color-success-text: #879A39;
    --color-success-wash: #252D09;
    --color-info-fill: #4385BE;
    --color-info-text: #66A0C8;
    --color-info-wash: #12253B;
    --color-code-fill: #3AA99F;
    --color-code-text: #3AA99F;
    --color-code-wash: #122F2C;
    --color-syntax-fill: #8B7EC8;
    --color-syntax-text: #A699D0;
    --color-syntax-wash: #261C39;
    --color-series-fill: #CE5D97;
    --color-series-text: #E47DA8;
    --color-series-wash: #39172B;
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --color-canvas: #100F0F;
  --color-surface: #1C1B1A;
  --color-surface-raised: #282726;
  --color-border-subtle: #403E3C;
  --color-subtle: #575653;
  --color-control-edge: #878580;
  --color-muted: #9F9D96;
  --color-ink: #CECDC3;
  --color-on-accent: #100F0F;
  --color-accent-fill: #DA702C;
  --color-accent-text: #EC8B49;
  --color-accent-wash: #40200D;
  --color-danger-fill: #E8705F;
  --color-danger-text: #E8705F;
  --color-danger-wash: #3E1715;
  --color-warning-fill: #D0A215;
  --color-warning-text: #D0A215;
  --color-warning-wash: #3A2D04;
  --color-success-fill: #879A39;
  --color-success-text: #879A39;
  --color-success-wash: #252D09;
  --color-info-fill: #4385BE;
  --color-info-text: #66A0C8;
  --color-info-wash: #12253B;
  --color-code-fill: #3AA99F;
  --color-code-text: #3AA99F;
  --color-code-wash: #122F2C;
  --color-syntax-fill: #8B7EC8;
  --color-syntax-text: #A699D0;
  --color-syntax-wash: #261C39;
  --color-series-fill: #CE5D97;
  --color-series-text: #E47DA8;
  --color-series-wash: #39172B;
}
```
<!-- palette:end tokens-css -->

## AI-Slop Default Replacements

When restyling an existing AI-generated page, replace the ten stock template colours systematically using this colourway's measured semantic roles:

<!-- palette:begin replacements -->
| AI 默认色 | 语义角色 | 亮色替换（填充 / 文字 / 洗色） | 暗色替换（填充 / 文字 / 洗色） | 说明 |
| --- | --- | --- | --- | --- |
| `#FFFFFF` | `canvas` | `#FFFCF0` (`{colors.canvas}`) | — | 亮色主底（替纯白底） |
| `#0F172A` | `canvas-dark` | — | `#100F0F` (`{colors.canvas-dark}`) | 暗色主底（替蓝黑模板底） |
| `#6366F1` | `accent` | `#BC5215` / `#9D4310` / `#FFE7CE` | `#DA702C` / `#EC8B49` / `#40200D` | 主强调（替紫蓝模板主色） |
| `#EF4444` | `danger` | `#AF3029` / `#AF3029` / `#FFE1D5` | `#E8705F` / `#E8705F` / `#3E1715` | 报错/危险（替霓虹红） |
| `#FACC15` | `warning` | `#8E6B01` / `#664D01` / `#FAEEC6` | `#D0A215` / `#D0A215` / `#3A2D04` | 警告（替刺眼黄） |
| `#22C55E` | `success` | `#536907` / `#536907` / `#EDEECF` | `#879A39` / `#879A39` / `#252D09` | 成功（替荧光绿） |
| `#3B82F6` | `info` | `#205EA6` / `#205EA6` / `#E1ECEB` | `#4385BE` / `#66A0C8` / `#12253B` | 信息/链接（替默认蓝） |
| `#06B6D4` | `code` | `#1C6C66` / `#1C6C66` / `#DDF1E4` | `#3AA99F` / `#3AA99F` / `#122F2C` | 代码/标签（替霓虹青） |
| `#A855F7` | `syntax` | `#5E409D` / `#5E409D` / `#F0EAEC` | `#8B7EC8` / `#A699D0` / `#261C39` | 语法/常量（替霓虹紫） |
| `#EC4899` | `series` | `#A02F6F` / `#A02F6F` / `#FEE4E5` | `#CE5D97` / `#E47DA8` / `#39172B` | 辅助序列（替霓虹粉） |
<!-- palette:end replacements -->

## Typography

Display headings use `Newsreader, "Source Han Serif SC", "Songti SC", Georgia, serif` for calm editorial authority. UI controls and running prose use `"IBM Plex Sans", "PingFang SC", "Noto Sans SC", sans-serif`. Code blocks, hashes, and numeric tables use `"IBM Plex Mono", ui-monospace, SFMono-Regular, monospace` with `tabular-nums`. Do not fall back to Inter, Roboto, or generic system display stacks.

| Role | Token | Size | Weight | Notes |
| --- | --- | --- | --- | --- |
| Display | `{typography.display}` | 28px | 600 | Serif headings; never tighten Chinese tracking |
| Title | `{typography.title}` | 16px | 600 | Section titles and card headings |
| Body | `{typography.body}` | 15px | 400 | Line-height 1.7; measure 55 to 72 characters |
| Meta | `{typography.meta}` | 12px | 400 | Color `{colors.muted}`; captions and timestamps |
| Code | `{typography.code}` | 13px | 400 | Inline code and syntax blocks; `tabular-nums` |

## Layout

Use an 8px spacing rhythm (`{spacing.xs}` 4px through `{spacing.xxl}` 48px). Structure desktop workbenches as a slim navigation rail on `{colors.surface}` beside a focused reading and working pane on `{colors.canvas}`, keeping outer card nesting to at most two visual levels. On narrow viewports, collapse the navigation rail cleanly above the main document without horizontal overflow.

## Elevation & Depth

Surfaces are completely opaque. Separate sections with whitespace and surface step (`{colors.canvas}` -> `{colors.surface}` -> `{colors.surface-raised}`) plus a 1px `{colors.border-subtle}` hairline rule. Reserve subtle elevation borders for popovers and menus on `{colors.surface-raised}`. Never apply `backdrop-filter`, glass blur, stacked drop shadows, or coloured outer glows.

## Shapes

| Token | Radius | Use |
| --- | --- | --- |
| `{rounded.check}` | 4px | Checkboxes, keyboard keycaps |
| `{rounded.control}` | 6px | Inputs, buttons, selects, code blocks |
| `{rounded.surface}` | 8px | Cards, callouts, popovers, panels |
| `{rounded.pill}` | 999px | Status badges and toggle tracks |

## Accessibility

Every colourway is gated mechanically before `apply` writes `DESIGN.md` or `palette --format css` emits CSS. Unrounded WCAG 2.x contrast ratios are checked across all three opaque surfaces (`{colors.canvas}`, `{colors.surface}`, `{colors.surface-raised}`), every semantic `wash`, and mode-shared `{colors.on-accent}` on all eight semantic `fill` roles (73 gated pairs per mode, 146 total).

<!-- palette:begin contrast -->
Light group worst-surface minimums across `{colors.canvas}`, `{colors.surface}`, and `{colors.surface-raised}`: ink 15.00:1, muted (including enabled placeholders) 5.75:1, control-edge 4.01:1 (>= 3:1), semantic fill 3.78:1 (>= 3:1), `{colors.on-accent}` on every semantic fill 4.69:1 (>= 4.5:1), semantic text on surfaces 4.85:1 (>= 4.5:1), semantic text on wash 5.18:1 (>= 4.5:1).

| ID | 前景 | 背景 | 比值 | 门槛 | 用途 |
| --- | --- | --- | --- | --- | --- |
| `ink-canvas` | `#100F0F` | `#FFFCF0` | 18.62 | 4.5 | 正文/标题,主底 |
| `ink-surface` | `#100F0F` | `#F2F0E5` | 16.74 | 4.5 | 正文/标题,卡片/侧栏底 |
| `ink-surface-raised` | `#100F0F` | `#E6E4D9` | 15.00 | 4.5 | 正文/标题,悬浮/浮层底 |
| `muted-canvas` | `#575653` | `#FFFCF0` | 7.14 | 4.5 | 次要文字与启用占位字,主底 |
| `muted-surface` | `#575653` | `#F2F0E5` | 6.42 | 4.5 | 次要文字与启用占位字,卡片/侧栏底 |
| `muted-surface-raised` | `#575653` | `#E6E4D9` | 5.75 | 4.5 | 次要文字与启用占位字,悬浮/浮层底 |
| `control-edge-canvas` | `#6F6E69` | `#FFFCF0` | 4.97 | 3 | 表单控件边界,主底 |
| `control-edge-surface` | `#6F6E69` | `#F2F0E5` | 4.47 | 3 | 表单控件边界,卡片/侧栏底 |
| `control-edge-surface-raised` | `#6F6E69` | `#E6E4D9` | 4.01 | 3 | 表单控件边界,悬浮/浮层底 |
| `border-subtle-canvas` | `#CECDC3` | `#FFFCF0` | 1.55 | 只报告 | 装饰分割线,只报告,不可作控件边界,主底 |
| `border-subtle-surface` | `#CECDC3` | `#F2F0E5` | 1.40 | 只报告 | 装饰分割线,只报告,不可作控件边界,卡片/侧栏底 |
| `border-subtle-surface-raised` | `#CECDC3` | `#E6E4D9` | 1.25 | 只报告 | 装饰分割线,只报告,不可作控件边界,悬浮/浮层底 |
| `subtle-canvas` | `#B7B5AC` | `#FFFCF0` | 2.00 | 只报告 | 禁用态与纯装饰,只报告,禁止用于启用占位字,主底 |
| `subtle-surface` | `#B7B5AC` | `#F2F0E5` | 1.80 | 只报告 | 禁用态与纯装饰,只报告,禁止用于启用占位字,卡片/侧栏底 |
| `subtle-surface-raised` | `#B7B5AC` | `#E6E4D9` | 1.61 | 只报告 | 禁用态与纯装饰,只报告,禁止用于启用占位字,悬浮/浮层底 |
| `accent-fill-canvas` | `#BC5215` | `#FFFCF0` | 4.69 | 3 | 主强调填充/图标/聚焦环,主底 |
| `accent-fill-surface` | `#BC5215` | `#F2F0E5` | 4.22 | 3 | 主强调填充/图标/聚焦环,卡片/侧栏底 |
| `accent-fill-surface-raised` | `#BC5215` | `#E6E4D9` | 3.78 | 3 | 主强调填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-accent-fill` | `#FFFCF0` | `#BC5215` | 4.69 | 4.5 | 主强调按钮前景字 |
| `accent-text-canvas` | `#9D4310` | `#FFFCF0` | 6.30 | 4.5 | 主强调正文小字/标签,主底 |
| `accent-text-surface` | `#9D4310` | `#F2F0E5` | 5.66 | 4.5 | 主强调正文小字/标签,卡片/侧栏底 |
| `accent-text-surface-raised` | `#9D4310` | `#E6E4D9` | 5.08 | 4.5 | 主强调正文小字/标签,悬浮/浮层底 |
| `accent-text-wash` | `#9D4310` | `#FFE7CE` | 5.42 | 4.5 | 主强调洗色底上的小字 |
| `danger-fill-canvas` | `#AF3029` | `#FFFCF0` | 6.23 | 3 | 报错/危险填充/图标/聚焦环,主底 |
| `danger-fill-surface` | `#AF3029` | `#F2F0E5` | 5.61 | 3 | 报错/危险填充/图标/聚焦环,卡片/侧栏底 |
| `danger-fill-surface-raised` | `#AF3029` | `#E6E4D9` | 5.02 | 3 | 报错/危险填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-danger-fill` | `#FFFCF0` | `#AF3029` | 6.23 | 4.5 | 报错/危险按钮前景字 |
| `danger-text-canvas` | `#AF3029` | `#FFFCF0` | 6.23 | 4.5 | 报错/危险正文小字/标签,主底 |
| `danger-text-surface` | `#AF3029` | `#F2F0E5` | 5.61 | 4.5 | 报错/危险正文小字/标签,卡片/侧栏底 |
| `danger-text-surface-raised` | `#AF3029` | `#E6E4D9` | 5.02 | 4.5 | 报错/危险正文小字/标签,悬浮/浮层底 |
| `danger-text-wash` | `#AF3029` | `#FFE1D5` | 5.18 | 4.5 | 报错/危险洗色底上的小字 |
| `warning-fill-canvas` | `#8E6B01` | `#FFFCF0` | 4.80 | 3 | 警告填充/图标/聚焦环,主底 |
| `warning-fill-surface` | `#8E6B01` | `#F2F0E5` | 4.32 | 3 | 警告填充/图标/聚焦环,卡片/侧栏底 |
| `warning-fill-surface-raised` | `#8E6B01` | `#E6E4D9` | 3.87 | 3 | 警告填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-warning-fill` | `#FFFCF0` | `#8E6B01` | 4.80 | 4.5 | 警告按钮前景字 |
| `warning-text-canvas` | `#664D01` | `#FFFCF0` | 7.78 | 4.5 | 警告正文小字/标签,主底 |
| `warning-text-surface` | `#664D01` | `#F2F0E5` | 6.99 | 4.5 | 警告正文小字/标签,卡片/侧栏底 |
| `warning-text-surface-raised` | `#664D01` | `#E6E4D9` | 6.27 | 4.5 | 警告正文小字/标签,悬浮/浮层底 |
| `warning-text-wash` | `#664D01` | `#FAEEC6` | 6.89 | 4.5 | 警告洗色底上的小字 |
| `success-fill-canvas` | `#536907` | `#FFFCF0` | 6.03 | 3 | 成功填充/图标/聚焦环,主底 |
| `success-fill-surface` | `#536907` | `#F2F0E5` | 5.42 | 3 | 成功填充/图标/聚焦环,卡片/侧栏底 |
| `success-fill-surface-raised` | `#536907` | `#E6E4D9` | 4.85 | 3 | 成功填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-success-fill` | `#FFFCF0` | `#536907` | 6.03 | 4.5 | 成功按钮前景字 |
| `success-text-canvas` | `#536907` | `#FFFCF0` | 6.03 | 4.5 | 成功正文小字/标签,主底 |
| `success-text-surface` | `#536907` | `#F2F0E5` | 5.42 | 4.5 | 成功正文小字/标签,卡片/侧栏底 |
| `success-text-surface-raised` | `#536907` | `#E6E4D9` | 4.85 | 4.5 | 成功正文小字/标签,悬浮/浮层底 |
| `success-text-wash` | `#536907` | `#EDEECF` | 5.23 | 4.5 | 成功洗色底上的小字 |
| `info-fill-canvas` | `#205EA6` | `#FFFCF0` | 6.36 | 3 | 信息/链接填充/图标/聚焦环,主底 |
| `info-fill-surface` | `#205EA6` | `#F2F0E5` | 5.72 | 3 | 信息/链接填充/图标/聚焦环,卡片/侧栏底 |
| `info-fill-surface-raised` | `#205EA6` | `#E6E4D9` | 5.12 | 3 | 信息/链接填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-info-fill` | `#FFFCF0` | `#205EA6` | 6.36 | 4.5 | 信息/链接按钮前景字 |
| `info-text-canvas` | `#205EA6` | `#FFFCF0` | 6.36 | 4.5 | 信息/链接正文小字/标签,主底 |
| `info-text-surface` | `#205EA6` | `#F2F0E5` | 5.72 | 4.5 | 信息/链接正文小字/标签,卡片/侧栏底 |
| `info-text-surface-raised` | `#205EA6` | `#E6E4D9` | 5.12 | 4.5 | 信息/链接正文小字/标签,悬浮/浮层底 |
| `info-text-wash` | `#205EA6` | `#E1ECEB` | 5.42 | 4.5 | 信息/链接洗色底上的小字 |
| `code-fill-canvas` | `#1C6C66` | `#FFFCF0` | 6.03 | 3 | 代码/标签填充/图标/聚焦环,主底 |
| `code-fill-surface` | `#1C6C66` | `#F2F0E5` | 5.43 | 3 | 代码/标签填充/图标/聚焦环,卡片/侧栏底 |
| `code-fill-surface-raised` | `#1C6C66` | `#E6E4D9` | 4.86 | 3 | 代码/标签填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-code-fill` | `#FFFCF0` | `#1C6C66` | 6.03 | 4.5 | 代码/标签按钮前景字 |
| `code-text-canvas` | `#1C6C66` | `#FFFCF0` | 6.03 | 4.5 | 代码/标签正文小字/标签,主底 |
| `code-text-surface` | `#1C6C66` | `#F2F0E5` | 5.43 | 4.5 | 代码/标签正文小字/标签,卡片/侧栏底 |
| `code-text-surface-raised` | `#1C6C66` | `#E6E4D9` | 4.86 | 4.5 | 代码/标签正文小字/标签,悬浮/浮层底 |
| `code-text-wash` | `#1C6C66` | `#DDF1E4` | 5.25 | 4.5 | 代码/标签洗色底上的小字 |
| `syntax-fill-canvas` | `#5E409D` | `#FFFCF0` | 7.58 | 3 | 语法/常量填充/图标/聚焦环,主底 |
| `syntax-fill-surface` | `#5E409D` | `#F2F0E5` | 6.81 | 3 | 语法/常量填充/图标/聚焦环,卡片/侧栏底 |
| `syntax-fill-surface-raised` | `#5E409D` | `#E6E4D9` | 6.11 | 3 | 语法/常量填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-syntax-fill` | `#FFFCF0` | `#5E409D` | 7.58 | 4.5 | 语法/常量按钮前景字 |
| `syntax-text-canvas` | `#5E409D` | `#FFFCF0` | 7.58 | 4.5 | 语法/常量正文小字/标签,主底 |
| `syntax-text-surface` | `#5E409D` | `#F2F0E5` | 6.81 | 4.5 | 语法/常量正文小字/标签,卡片/侧栏底 |
| `syntax-text-surface-raised` | `#5E409D` | `#E6E4D9` | 6.11 | 4.5 | 语法/常量正文小字/标签,悬浮/浮层底 |
| `syntax-text-wash` | `#5E409D` | `#F0EAEC` | 6.56 | 4.5 | 语法/常量洗色底上的小字 |
| `series-fill-canvas` | `#A02F6F` | `#FFFCF0` | 6.53 | 3 | 辅助序列填充/图标/聚焦环,主底 |
| `series-fill-surface` | `#A02F6F` | `#F2F0E5` | 5.87 | 3 | 辅助序列填充/图标/聚焦环,卡片/侧栏底 |
| `series-fill-surface-raised` | `#A02F6F` | `#E6E4D9` | 5.26 | 3 | 辅助序列填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-series-fill` | `#FFFCF0` | `#A02F6F` | 6.53 | 4.5 | 辅助序列按钮前景字 |
| `series-text-canvas` | `#A02F6F` | `#FFFCF0` | 6.53 | 4.5 | 辅助序列正文小字/标签,主底 |
| `series-text-surface` | `#A02F6F` | `#F2F0E5` | 5.87 | 4.5 | 辅助序列正文小字/标签,卡片/侧栏底 |
| `series-text-surface-raised` | `#A02F6F` | `#E6E4D9` | 5.26 | 4.5 | 辅助序列正文小字/标签,悬浮/浮层底 |
| `series-text-wash` | `#A02F6F` | `#FEE4E5` | 5.57 | 4.5 | 辅助序列洗色底上的小字 |
<!-- palette:end contrast -->

### Dark group contrast

The dark group enforces the exact same 73 gated pairs and 6 reported pairs on `{colors.canvas-dark}`, `{colors.surface-dark}`, `{colors.surface-raised-dark}`, dark semantic washes, and `{colors.on-accent-dark}` on all eight dark semantic fills.

<!-- palette:begin contrast-dark -->
Dark group worst-surface minimums across `{colors.canvas-dark}`, `{colors.surface-dark}`, and `{colors.surface-raised-dark}`: ink 9.33:1, muted (including enabled placeholders) 5.49:1, control-edge 4.04:1 (>= 3:1), semantic fill 3.79:1 (>= 3:1), `{colors.on-accent-dark}` on every semantic fill 4.86:1 (>= 4.5:1), semantic text on surfaces 4.77:1 (>= 4.5:1), semantic text on wash 4.60:1 (>= 4.5:1).

| ID | 前景 | 背景 | 比值 | 门槛 | 用途 |
| --- | --- | --- | --- | --- | --- |
| `ink-canvas` | `#CECDC3` | `#100F0F` | 11.98 | 4.5 | 正文/标题,主底 |
| `ink-surface` | `#CECDC3` | `#1C1B1A` | 10.77 | 4.5 | 正文/标题,卡片/侧栏底 |
| `ink-surface-raised` | `#CECDC3` | `#282726` | 9.33 | 4.5 | 正文/标题,悬浮/浮层底 |
| `muted-canvas` | `#9F9D96` | `#100F0F` | 7.05 | 4.5 | 次要文字与启用占位字,主底 |
| `muted-surface` | `#9F9D96` | `#1C1B1A` | 6.34 | 4.5 | 次要文字与启用占位字,卡片/侧栏底 |
| `muted-surface-raised` | `#9F9D96` | `#282726` | 5.49 | 4.5 | 次要文字与启用占位字,悬浮/浮层底 |
| `control-edge-canvas` | `#878580` | `#100F0F` | 5.19 | 3 | 表单控件边界,主底 |
| `control-edge-surface` | `#878580` | `#1C1B1A` | 4.67 | 3 | 表单控件边界,卡片/侧栏底 |
| `control-edge-surface-raised` | `#878580` | `#282726` | 4.04 | 3 | 表单控件边界,悬浮/浮层底 |
| `border-subtle-canvas` | `#403E3C` | `#100F0F` | 1.80 | 只报告 | 装饰分割线,只报告,不可作控件边界,主底 |
| `border-subtle-surface` | `#403E3C` | `#1C1B1A` | 1.62 | 只报告 | 装饰分割线,只报告,不可作控件边界,卡片/侧栏底 |
| `border-subtle-surface-raised` | `#403E3C` | `#282726` | 1.40 | 只报告 | 装饰分割线,只报告,不可作控件边界,悬浮/浮层底 |
| `subtle-canvas` | `#575653` | `#100F0F` | 2.61 | 只报告 | 禁用态与纯装饰,只报告,禁止用于启用占位字,主底 |
| `subtle-surface` | `#575653` | `#1C1B1A` | 2.34 | 只报告 | 禁用态与纯装饰,只报告,禁止用于启用占位字,卡片/侧栏底 |
| `subtle-surface-raised` | `#575653` | `#282726` | 2.03 | 只报告 | 禁用态与纯装饰,只报告,禁止用于启用占位字,悬浮/浮层底 |
| `accent-fill-canvas` | `#DA702C` | `#100F0F` | 5.77 | 3 | 主强调填充/图标/聚焦环,主底 |
| `accent-fill-surface` | `#DA702C` | `#1C1B1A` | 5.19 | 3 | 主强调填充/图标/聚焦环,卡片/侧栏底 |
| `accent-fill-surface-raised` | `#DA702C` | `#282726` | 4.50 | 3 | 主强调填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-accent-fill` | `#100F0F` | `#DA702C` | 5.77 | 4.5 | 主强调按钮前景字 |
| `accent-text-canvas` | `#EC8B49` | `#100F0F` | 7.62 | 4.5 | 主强调正文小字/标签,主底 |
| `accent-text-surface` | `#EC8B49` | `#1C1B1A` | 6.84 | 4.5 | 主强调正文小字/标签,卡片/侧栏底 |
| `accent-text-surface-raised` | `#EC8B49` | `#282726` | 5.93 | 4.5 | 主强调正文小字/标签,悬浮/浮层底 |
| `accent-text-wash` | `#EC8B49` | `#40200D` | 5.84 | 4.5 | 主强调洗色底上的小字 |
| `danger-fill-canvas` | `#E8705F` | `#100F0F` | 6.30 | 3 | 报错/危险填充/图标/聚焦环,主底 |
| `danger-fill-surface` | `#E8705F` | `#1C1B1A` | 5.66 | 3 | 报错/危险填充/图标/聚焦环,卡片/侧栏底 |
| `danger-fill-surface-raised` | `#E8705F` | `#282726` | 4.91 | 3 | 报错/危险填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-danger-fill` | `#100F0F` | `#E8705F` | 6.30 | 4.5 | 报错/危险按钮前景字 |
| `danger-text-canvas` | `#E8705F` | `#100F0F` | 6.30 | 4.5 | 报错/危险正文小字/标签,主底 |
| `danger-text-surface` | `#E8705F` | `#1C1B1A` | 5.66 | 4.5 | 报错/危险正文小字/标签,卡片/侧栏底 |
| `danger-text-surface-raised` | `#E8705F` | `#282726` | 4.91 | 4.5 | 报错/危险正文小字/标签,悬浮/浮层底 |
| `danger-text-wash` | `#E8705F` | `#3E1715` | 5.17 | 4.5 | 报错/危险洗色底上的小字 |
| `warning-fill-canvas` | `#D0A215` | `#100F0F` | 8.08 | 3 | 警告填充/图标/聚焦环,主底 |
| `warning-fill-surface` | `#D0A215` | `#1C1B1A` | 7.26 | 3 | 警告填充/图标/聚焦环,卡片/侧栏底 |
| `warning-fill-surface-raised` | `#D0A215` | `#282726` | 6.29 | 3 | 警告填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-warning-fill` | `#100F0F` | `#D0A215` | 8.08 | 4.5 | 警告按钮前景字 |
| `warning-text-canvas` | `#D0A215` | `#100F0F` | 8.08 | 4.5 | 警告正文小字/标签,主底 |
| `warning-text-surface` | `#D0A215` | `#1C1B1A` | 7.26 | 4.5 | 警告正文小字/标签,卡片/侧栏底 |
| `warning-text-surface-raised` | `#D0A215` | `#282726` | 6.29 | 4.5 | 警告正文小字/标签,悬浮/浮层底 |
| `warning-text-wash` | `#D0A215` | `#3A2D04` | 5.69 | 4.5 | 警告洗色底上的小字 |
| `success-fill-canvas` | `#879A39` | `#100F0F` | 6.12 | 3 | 成功填充/图标/聚焦环,主底 |
| `success-fill-surface` | `#879A39` | `#1C1B1A` | 5.50 | 3 | 成功填充/图标/聚焦环,卡片/侧栏底 |
| `success-fill-surface-raised` | `#879A39` | `#282726` | 4.77 | 3 | 成功填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-success-fill` | `#100F0F` | `#879A39` | 6.12 | 4.5 | 成功按钮前景字 |
| `success-text-canvas` | `#879A39` | `#100F0F` | 6.12 | 4.5 | 成功正文小字/标签,主底 |
| `success-text-surface` | `#879A39` | `#1C1B1A` | 5.50 | 4.5 | 成功正文小字/标签,卡片/侧栏底 |
| `success-text-surface-raised` | `#879A39` | `#282726` | 4.77 | 4.5 | 成功正文小字/标签,悬浮/浮层底 |
| `success-text-wash` | `#879A39` | `#252D09` | 4.60 | 4.5 | 成功洗色底上的小字 |
| `info-fill-canvas` | `#4385BE` | `#100F0F` | 4.86 | 3 | 信息/链接填充/图标/聚焦环,主底 |
| `info-fill-surface` | `#4385BE` | `#1C1B1A` | 4.37 | 3 | 信息/链接填充/图标/聚焦环,卡片/侧栏底 |
| `info-fill-surface-raised` | `#4385BE` | `#282726` | 3.79 | 3 | 信息/链接填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-info-fill` | `#100F0F` | `#4385BE` | 4.86 | 4.5 | 信息/链接按钮前景字 |
| `info-text-canvas` | `#66A0C8` | `#100F0F` | 6.77 | 4.5 | 信息/链接正文小字/标签,主底 |
| `info-text-surface` | `#66A0C8` | `#1C1B1A` | 6.08 | 4.5 | 信息/链接正文小字/标签,卡片/侧栏底 |
| `info-text-surface-raised` | `#66A0C8` | `#282726` | 5.27 | 4.5 | 信息/链接正文小字/标签,悬浮/浮层底 |
| `info-text-wash` | `#66A0C8` | `#12253B` | 5.49 | 4.5 | 信息/链接洗色底上的小字 |
| `code-fill-canvas` | `#3AA99F` | `#100F0F` | 6.70 | 3 | 代码/标签填充/图标/聚焦环,主底 |
| `code-fill-surface` | `#3AA99F` | `#1C1B1A` | 6.02 | 3 | 代码/标签填充/图标/聚焦环,卡片/侧栏底 |
| `code-fill-surface-raised` | `#3AA99F` | `#282726` | 5.22 | 3 | 代码/标签填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-code-fill` | `#100F0F` | `#3AA99F` | 6.70 | 4.5 | 代码/标签按钮前景字 |
| `code-text-canvas` | `#3AA99F` | `#100F0F` | 6.70 | 4.5 | 代码/标签正文小字/标签,主底 |
| `code-text-surface` | `#3AA99F` | `#1C1B1A` | 6.02 | 4.5 | 代码/标签正文小字/标签,卡片/侧栏底 |
| `code-text-surface-raised` | `#3AA99F` | `#282726` | 5.22 | 4.5 | 代码/标签正文小字/标签,悬浮/浮层底 |
| `code-text-wash` | `#3AA99F` | `#122F2C` | 5.01 | 4.5 | 代码/标签洗色底上的小字 |
| `syntax-fill-canvas` | `#8B7EC8` | `#100F0F` | 5.39 | 3 | 语法/常量填充/图标/聚焦环,主底 |
| `syntax-fill-surface` | `#8B7EC8` | `#1C1B1A` | 4.85 | 3 | 语法/常量填充/图标/聚焦环,卡片/侧栏底 |
| `syntax-fill-surface-raised` | `#8B7EC8` | `#282726` | 4.20 | 3 | 语法/常量填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-syntax-fill` | `#100F0F` | `#8B7EC8` | 5.39 | 4.5 | 语法/常量按钮前景字 |
| `syntax-text-canvas` | `#A699D0` | `#100F0F` | 7.37 | 4.5 | 语法/常量正文小字/标签,主底 |
| `syntax-text-surface` | `#A699D0` | `#1C1B1A` | 6.62 | 4.5 | 语法/常量正文小字/标签,卡片/侧栏底 |
| `syntax-text-surface-raised` | `#A699D0` | `#282726` | 5.74 | 4.5 | 语法/常量正文小字/标签,悬浮/浮层底 |
| `syntax-text-wash` | `#A699D0` | `#261C39` | 6.19 | 4.5 | 语法/常量洗色底上的小字 |
| `series-fill-canvas` | `#CE5D97` | `#100F0F` | 5.14 | 3 | 辅助序列填充/图标/聚焦环,主底 |
| `series-fill-surface` | `#CE5D97` | `#1C1B1A` | 4.62 | 3 | 辅助序列填充/图标/聚焦环,卡片/侧栏底 |
| `series-fill-surface-raised` | `#CE5D97` | `#282726` | 4.00 | 3 | 辅助序列填充/图标/聚焦环,悬浮/浮层底 |
| `on-accent-series-fill` | `#100F0F` | `#CE5D97` | 5.14 | 4.5 | 辅助序列按钮前景字 |
| `series-text-canvas` | `#E47DA8` | `#100F0F` | 7.11 | 4.5 | 辅助序列正文小字/标签,主底 |
| `series-text-surface` | `#E47DA8` | `#1C1B1A` | 6.39 | 4.5 | 辅助序列正文小字/标签,卡片/侧栏底 |
| `series-text-surface-raised` | `#E47DA8` | `#282726` | 5.54 | 4.5 | 辅助序列正文小字/标签,悬浮/浮层底 |
| `series-text-wash` | `#E47DA8` | `#39172B` | 5.86 | 4.5 | 辅助序列洗色底上的小字 |
<!-- palette:end contrast-dark -->

### Control boundaries

| Control | Identified by | Boundary & text rule |
| --- | --- | --- |
| Text input, textarea, select (enabled) | 1px `{colors.control-edge}` on `{colors.canvas}` or `{colors.surface}` | Required `>= 3.0:1`; enabled placeholder uses `{colors.muted}` (`>= 4.5:1`) |
| Checkbox or radio (unchecked) | 1px `{colors.control-edge}` | Required `>= 3.0:1` across all three surfaces |
| Checkbox, radio, or switch (checked) | Fill `{colors.accent-fill}`, mark/thumb `{colors.on-accent}` | Fill `>= 3.0:1` against surface; mark `>= 4.5:1` on fill |
| Switch (off) | 1px `{colors.control-edge}` track, thumb `{colors.muted}` | Track boundary `>= 3.0:1` |
| Disabled control | `disabled` or `aria-disabled="true"` + explicit non-color label/cue | May use `{colors.subtle}`; never rely on colour alone |
| Primary action button | Fill `{colors.accent-fill}`, label `{colors.on-accent}` | Label `>= 4.5:1`; no extra grey outline |
| Status badge / pill | Fill `{colors.<family>-wash}`, text `{colors.<family>-text}` | Text on wash `>= 4.5:1` |
| Keyboard focus ring | 2px `{colors.accent-fill}`, 2px offset | Visible immediately; never delayed by transitions |

## Writing Tone

Write direct, verifiable labels and concise prose. State the fact, metric, or action plainly without marketing slogans, exclamation bursts, or filler superlatives.

## Do's and Don'ts

### Do

- Keep all three surfaces opaque (`{colors.canvas}`, `{colors.surface}`, `{colors.surface-raised}`) in both light and dark modes.
- Use `{colors.muted}` for enabled input placeholders and `{colors.control-edge}` for all enabled form control boundaries.
- Restrict `{colors.subtle}` strictly to disabled controls paired with `disabled` or `aria-disabled="true"` plus non-color cues, and purely decorative hints.
- Use `{colors.<family>-text}` for small body text or badges and `{colors.<family>-fill}` with `{colors.on-accent}` for filled buttons, icons, and focus rings.
- Switch colourways only via `apply style:ink-paper --force --palette <preset>` or `palette style:ink-paper --palette <preset> --format css`.

### Don't

- Don't use `{colors.border-subtle}` as a form input or checkbox boundary; it is reported below 3:1 by design.
- Don't use `{colors.subtle}` for enabled placeholders, footnotes, or secondary body text.
- Don't mix light-mode tokens onto dark-mode surfaces or hand-edit single hex values outside the dial.
- Don't introduce pure white or blue-black stock backgrounds, neon purple-blue gradients, or frosted glass blur.
- Don't pass `--palette hue:<0-359>` to this entry; pick one of the curated presets instead.

## Responsive Behavior

At desktop widths (`>= 1024px`), keep the sidebar rail fixed at `240px–264px` on `{colors.surface}` and cap prose column width around `68ch` on `{colors.canvas}`. At mobile widths (`<= 768px`), stack the navigation drawer/bar cleanly above the main content with at least `16px` horizontal padding and `44px` minimum touch target heights for interactive controls. Respect `prefers-reduced-motion: reduce` by removing transition delays immediately.

## Known Gaps

- Curated colourways only: arbitrary `hue:<0-359>` derivation is intentionally unsupported so multi-hue semantic ink harmony and 146-pair AA compliance remain guaranteed.
- Font stacks name `Newsreader`, `IBM Plex Sans`, and `IBM Plex Mono`; offline environments without those faces fall back gracefully to local serif, CJK sans, and monospace system fonts.
- Contrast gates verify solid colour pairs across the three opaque surfaces, washes, and `on-accent` fills; text placed over arbitrary photographs must still supply its own opaque backing plate.
