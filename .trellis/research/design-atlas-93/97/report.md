# `#97` Offline Reference Page & Real-Browser 6x2 Runtime Verification

- Parent spec: `bahayonghang/my-ai-cli-toolkit#93`
- Issue: `bahayonghang/my-ai-cli-toolkit#97`
- Reference page under test: `skills/development-workflows/design-atlas/assets/reference/ink-paper/index.html`
- Token source of truth: `skills/development-workflows/design-atlas/assets/catalog/overlays/palettes.json` (`style:ink-paper`)
- Verification harness: `.trellis/research/design-atlas-93/97/verify_ink_paper.mjs` (zero-dependency Node 20 native CDP over `--remote-debugging-pipe`)

## 1. Environment

| Item | Value |
| --- | --- |
| OS / Arch | `win32 x64` |
| Node.js | `v26.7.0` |
| Browser | `Chrome/158.0.8127.38` (`--headless=new --disable-gpu`) |
| Driver | Node 20 native CDP (`--remote-debugging-pipe`) serving the static page over `127.0.0.1` loopback |
| Console / runtime errors | `0` (`measurements-12.json`) |
| External network requests | `0` (`requests.json`: 2 total requests, both `127.0.0.1` loopback: `/index.html`, `/favicon.ico`) |

## 2. Automated Static & Anti-Slop Checks

1. `python -m unittest discover -s skills/development-workflows/design-atlas/tests -p test_ink_paper.py -v` — `13/13 OK`:
   - `test_reference_page_is_offline_and_locks_all_6x2_tokens_verbatim`: locks zero external `http(s)://` / `//` / `@import` URLs and asserts all `6 presets x 2 modes x 33 roles = 396` CSS custom properties across `:root`, `:root[data-color-preset="<name>"]`, `@media (prefers-color-scheme: dark)`, and `[data-theme="dark"]` equal `overlays/palettes.json` verbatim.
   - `test_slop_check_passes_on_reference_page_next_to_apply_output`: runs `apply style:ink-paper` into a temp project alongside `index.html` and executes `node skills/development-workflows/design-atlas/scripts/slop_check.mjs <tmp> --json` — exit code `0`, `floorFail: 0`, `houseFail: 0`, `reflex: 0`.
   - `test_reference_docs_synced_for_ink_paper_and_stitch_count_144`: verifies `references/restyle.md`, `references/routing.md`, and `references/design-md-format.md` (`stitch: 144`, `theme: 50`, `legacy: 11`, total `205`).

## 3. Single-Session 6x2 Real-Browser Matrix (`12/12` Distinct States)

In one live headless browser session, `verify_ink_paper.mjs` clicked every `[data-select-preset]` button and `[data-select-theme]` button (`light` and `dark`), asserting computed CSS custom properties, painted element colors (`body`, `.sidebar`, `#raised-popover`, `#doc-query` border & `::placeholder`, `#doc-locked` disabled state, `.btn-primary`), `disabled` / `aria-disabled="true"` + `dashed` border cues, and live 10-item AI replacement table cells against `overlays/palettes.json`.

| Preset | Mode | `body` (`canvas`) | `.sidebar` (`surface`) | `#raised-popover` (`surface-raised`) | `body` (`ink`) | `::placeholder` (`muted`) | Disabled (`subtle`) | Input Edge (`control-edge`) | Primary Btn (`accent-fill` / `on-accent`) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `flexoki` | `light` | `#FFFCF0` | `#F2F0E5` | `#E6E4D9` | `#100F0F` | `#575653` | `#B7B5AC` | `#6F6E69` | `#BC5215` / `#FFFCF0` |
| `flexoki` | `dark` | `#100F0F` | `#1C1B1A` | `#282726` | `#CECDC3` | `#9F9D96` | `#575653` | `#878580` | `#DA702C` / `#100F0F` |
| `stone-brass` | `light` | `#F7F5F0` | `#EEEAE2` | `#E4DFD4` | `#1A1918` | `#514E48` | `#A9A295` | `#68645C` | `#A63A2B` / `#F7F5F0` |
| `stone-brass` | `dark` | `#121110` | `#1D1C1A` | `#282623` | `#EBE7DF` | `#A6A096` | `#5D5952` | `#8B867D` | `#C2A676` / `#121110` |
| `rose-pine` | `light` | `#FAF4ED` | `#F2E9DE` | `#E7DFD6` | `#363252` | `#575279` | `#9893A5` | `#6E6984` | `#9C4860` / `#FAF4ED` |
| `rose-pine` | `dark` | `#191724` | `#1F1D2E` | `#26233A` | `#E0DEF4` | `#A6A2BE` | `#6E6A86` | `#908CAA` | `#EBBCBA` / `#191724` |
| `everforest` | `light` | `#FDF6E3` | `#F4F0D9` | `#EFEBD4` | `#2B3338` | `#5C6A72` | `#939F91` | `#67736A` | `#4F6912` / `#FDF6E3` |
| `everforest` | `dark` | `#2D353B` | `#343F44` | `#3D484D` | `#D3C6AA` | `#B4BEB0` | `#7A8478` | `#9DA9A0` | `#A7C080` / `#232A2E` |
| `kanagawa` | `light` | `#F2ECBC` | `#E5DDB0` | `#DCD5AC` | `#262633` | `#4A4958` | `#8A8980` | `#636258` | `#3C5682` / `#F7F3D8` |
| `kanagawa` | `dark` | `#1F1F28` | `#2A2A37` | `#363646` | `#DCD7BA` | `#B4B1A6` | `#727169` | `#9A98A8` | `#7E9CD8` / `#16161D` |
| `nord-slate` | `light` | `#F7F9FB` | `#ECEFF4` | `#E5E9F0` | `#2E3440` | `#4C566A` | `#8D98A9` | `#616E84` | `#355E8C` / `#F7F9FB` |
| `nord-slate` | `dark` | `#2E3440` | `#3B4252` | `#434C5E` | `#ECEFF4` | `#C3CDDE` | `#838FA6` | `#A7B3C7` | `#88C0D0` / `#242933` |

Distinct `(body_bg, sidebar_bg, btn_primary_bg)` painted triples verified: `12 / 12`.

## 4. Interaction, Keyboard Focus, Layout & Visual QA

- **Keyboard focus ring**: Dispatched real `Tab` / `Shift+Tab` key events via CDP onto `#doc-query` (`flexoki` / `light`). Verified `matches(':focus-visible') === true`, `outline: 2px solid #BC5215` (`--color-accent-fill`).
- **Surface-raised disclosure**: Clicked `#toggle-popover-note` inside `#raised-popover` and verified `#popover-note` becomes visible (`hidden === false`).
- **Enabled vs. disabled contract**: In all 12 states, `#doc-query::placeholder` renders `--color-muted`; `#doc-locked` renders `--color-subtle` with `disabled === true`, `aria-disabled="true"`, and `borderTopStyle === "dashed"`.
- **Viewport geometry (after mobile fix)**:
  - `1280 x 800`: `scroll_width: 1265`, `client_width: 1265`, `overflow: false`, `clipped_elements: 0`, sidebar and main pane side-by-side.
  - `375 x 812`: `scroll_width: 375`, `client_width: 375`, `overflow: false`, `clipped_elements: 0`, sidebar stacked cleanly above main pane.
- **Visual QA (independent read-only `research` subagent)**:
  - **Pass 1**: Caught horizontal right-edge clipping at `375px` (`grid-template-columns: 1fr` without `minmax(0, 1fr)` / `min-width: 0`, masked from `scrollWidth` by `html, body { overflow-x: clip; }`).
  - **Fix**: Switched mobile grids to `minmax(0, 1fr)`, added `min-width: 0; max-width: 100%` to grid/flex containers, `white-space: nowrap` on `.badge`, `44px` mobile touch target min-heights, and added per-element `getBoundingClientRect()` viewport boundary checks to `verify_ink_paper.mjs`.
  - **Pass 2**: **PASS** across desktop `1280px` and mobile `375px` — all 6 previously clipped regions fit cleanly inside `375px` with intact borders and single-line status pills (with expected internal horizontal scrolling inside `<pre class="code-block">`).
  - **Pass 3 (post-code-review swatch addition)**: Added a 10-card live colour-scale swatch grid (`.swatch-grid`, covering `canvas`/`surface`/`surface-raised`, `ink`/`muted`/`control-edge`, and all 8 semantic `wash`/`fill`/`text` families) above the AI replacement table, extended `verify_ink_paper.mjs` boundary assertions to cover `.swatch-card`, re-ran `slop_check.mjs` (exit `0`, `0 FAIL`, `0 REFLEX`) and 12/12 CDP verification (`clipped_elements: 0` at both `1280px` and `375px`), and re-verified updated screenshots.

## 5. Evidence Index

| Artifact | Purpose |
| --- | --- |
| `.trellis/research/design-atlas-93/97/verify_ink_paper.mjs` | Reproducible zero-dependency 6x2 CDP runner |
| `.trellis/research/design-atlas-93/97/measurements-12.json` | Raw computed CSS token, painted hex, focus, and viewport geometry measurements |
| `.trellis/research/design-atlas-93/97/requests.json` | Full captured network request log (`external_requests: 0`) |
| `.trellis/research/design-atlas-93/97/flexoki-light-1280.png` | Desktop 1280px (`flexoki` light) |
| `.trellis/research/design-atlas-93/97/flexoki-dark-1280.png` | Desktop 1280px (`flexoki` dark) |
| `.trellis/research/design-atlas-93/97/stone-brass-light-1280.png` | Desktop 1280px (`stone-brass` light, complementary preset) |
| `.trellis/research/design-atlas-93/97/nord-slate-dark-1280.png` | Desktop 1280px (`nord-slate` dark, complementary preset) |
| `.trellis/research/design-atlas-93/97/flexoki-light-375.png` | Mobile 375px (`flexoki` light, post-fix verified) |

## 6. Reproduction

```bash
node .trellis/research/design-atlas-93/97/verify_ink_paper.mjs
```
