---
status: accepted
---

# 0011: Air Bloom Soft-Mist Gradient Colourways and Fourth Palette Dial Engine

`design-atlas 0.19.0` introduces first-party catalog entry `style:air-bloom` (柔雾渐变 · Air Bloom) and a fourth curated-only **Colourway Dial** engine (`air-bloom`) shipping 10 soft-mist atmospheric gradient colourways across Light and Dark modes, fail-closed cross-style CSS/JSON token export, and a zero-external-request offline interactive specimen (`assets/reference/air-bloom/index.html`). We lock five architectural boundaries:

1. **First-party catalog expansion (`205 -> 206` visible, `206 -> 207` total) without altering existing styles or overlays**:
   - `style:air-bloom` is registered under `assets/catalog/first-party/manifest.json` (`category: style-tactile-depth`, `source: first-party`, `format: stitch`) with byte-identical copies at `assets/catalog/first-party/air-bloom.md` and `assets/catalog/styles/air-bloom.md`, bringing visible styles from `70` to `71` (total including superseded `style:riso` from `71` to `72`) and visible catalog entries from `205` to `206` (`207` total).
   - This intentionally supersedes the `205`-entry baseline freeze scoped to `0.16.0`–`0.18.0` (`ADR-0006`, `ADR-0008`, `ADR-0010`), following the same first-party catalog expansion precedent established by `style:ink-paper` (`0.9.0`, `203 -> 204`) and `style:native-glass` (`0.12.0`, `204 -> 205`). All existing `205` visible entries (including `style:airy-glass`, `style:ink-paper`, `style:native-glass`, `style:gradient`, and `scene:bi`) remain functionally and byte-for-byte unchanged.
2. **Curated-only `air-bloom` engine with two-layer legibility separation and 34 automated WCAG 2.2 AA gates**:
   - The `air-bloom` model preserves all 10 original 3-stop light soft-mist hexes verbatim (`bloom-start`, `bloom-mid`, `bloom-core`) on `#FFFFFF` light canvas alongside hue-matched low-glare nocturnal bloom stops on `#0D1117` dark canvas, paired with 15 canonical roles per mode rewritten strictly by `(mode, role)` key name.
   - Because high-chroma bloom cores such as `glacier-mist` (`#4E8BFF`) and `lagoon-breeze` (`#3B92E8`) measure below `4.5:1` for direct text, the model separates the **Atmospheric Bloom Layer** from a **Protective Sheet Floor** (`rgba(255,255,255,0.78)` light / `rgba(22,28,38,0.78)` dark, upgrading to opaque `#FFFFFF` / `#161C26` under `prefers-reduced-transparency: reduce` or `prefers-contrast: more`). Every preset must pass 17 unrounded WCAG 2.2 AA gates per mode (34 total) over the worst composited sheet (`canvas` and all three bloom stops) plus opaque fallback and accent washes, while reporting direct `ink-bloom-worst` ratio transparently.
   - All 10 presets carry non-overlapping representative hue anchors (minimum circular gap `15° > match_degrees 12°`) and reject arbitrary `--palette hue:<0-359>` with exit code `2` (curated-only, matching `style:ink-paper`). `palette style:air-bloom --palette <preset> --format css` supports cross-style colourway adoption without layout replacement and remains fail-closed (empty stdout, stderr diagnostics, exit `1` on any failed gate).
3. **Zero modifications to `slop_check.mjs` — automatic Gate `2a` compatibility and `DA10` Focal Budget alignment**:
   - `scripts/slop_check.mjs` keeps its `33` mechanical detectors, `TIERS` / `CLASSES` (`DA1`–`DA13`), and `0` / `1` / `2` exit codes completely unchanged.
   - Because `style:air-bloom` declares `"柔雾渐变"` / `"gradient"` in its frontmatter and `Overview` and lists exact `canvas`, `bloom-start`, `bloom-mid`, and `bloom-core` hexes (and `-dark` twins) in frontmatter `colors:`, `slop_check.mjs` `DECLARED['2a']` automatically waives declared stops for pink-lilac (`wisteria-air`, `rose-quartz`) and cyan-accented (`glacier-mist`, `lagoon-breeze`) colourways while still catching undeclared AI purple-blue gradients.
   - The **Atmospheric Bloom Layer** counts as the single chromatic focal carrier per viewport under `DA10` (**Focal Budget**); components on top of it must not stack competing saturated gradient fills.
4. **Strict clean-room attribution & licensing firewall**:
   - The 10 3-stop hex sets were observed from `@guanmo_ai` X post `2135919388473913687` (`2026-12-23`, no explicit OSI license). Only non-copyrightable hex stops and the soft-mist atmosphere concept are adopted (`source.kind: "first-party"`, `adoption: "color-stops-only"`).
   - Zero downloaded poster images, zero third-party brand marks, and zero verbatim English poetic card captions enter the repository; all bilingual preset labels, neutral slug `peach-cloud`, domain keywords, dark-mode stops, calibrated UI accents, CSS recipes, and the offline specimen HTML are original first-party MIT works.
5. **Honest evidence boundary (`missing evidence`)**:
   - Deterministic Python/Node unit tests, `validate`, `slop_check.mjs`, `evals.json` schema checks, and `just ci` verify contrast math, rendering, Gate `2a` auto-waiver, routing, and document synchronization only. Live multi-model visual generation A/B runs, human blind aesthetic evaluations, and non-Web native rendering of multi-blob blooms remain explicitly labeled `missing evidence`.

## Considered Options

1. **Add all 10 soft-mist palettes as extra presets inside `style:airy-glass` (`4 -> 14` presets)**: rejected because `style:airy-glass` enforces ultra-low-chroma fields (`C <= 0.03`), pale blobs (`C <= 0.045`, `L >= 0.88`), two semantic hues `>= 90°` apart outside red/amber reserved bands, and `> 20°` anchor spacing. Most Air Bloom palettes are analogous warm/pastel gradients with `C = 0.045–0.184` and `L = 0.649–0.935`, so forcing them into `style:airy-glass` would either break existing invariants or desaturate the gradients beyond recognition.
2. **Edit upstream Bergside `assets/catalog/styles/gradient.md` in place**: rejected because upstream style entries are build outputs overwritten by `scripts/build_catalog.py`.
3. **Store the 10 palettes in a catalog-external JSON file with a separate CLI subcommand (keeping catalog at `205`)**: rejected because it fragments colourway discovery away from `list` / `search` / `route` / `apply` / `palette`, prevents first-class `DESIGN.md` provenance generation, and forfeits automatic `DECLARED['2a']` material waivers in `slop_check.mjs`.

## Consequences

- Users can adopt any of the 10 soft-mist gradient colourways either as a full Light/Dark design system (`apply style:air-bloom --palette <preset>`) or as a standalone CSS/JSON token layer on an existing layout (`palette style:air-bloom --palette <preset> --format css|json`).
- Existing `style:airy-glass`, `style:ink-paper`, and `style:native-glass` colourways and `slop_check.mjs` mechanical gates remain untouched and regression-free.
- Legacy contract tests that previously pinned exact `205` / `70` catalog counts or exact `0.17.0`–`0.18.0` overlay digests are smoothly migrated to forward-compatible lower bounds (`>= 205`) while `tests/test_release_0190_contract.py` locks the new `0.19.0` (`206` visible / `207` total) baseline.
