# Offline catalog commands

> Commands below write `<skill-dir>` as a placeholder. Substitute the literal skill directory announced when the skill loads; it is not an environment variable. The scripts self-locate their data. If `python` is not found, use `py -3`. `slop_check.mjs` needs Node 20+.

| Task | Command |
| --- | --- |
| [Read design system references](systems.md) | `python "<skill-dir>/scripts/design_catalog.py" systems --help` |
| [Visual techniques](effects.md) in publication order | `python "<skill-dir>/scripts/design_catalog.py" effects list` |
| Search by name, alias or symptom | `... effects search 偏色 --format json` |
| Exact ID or unique alias | `... effects show ai-lights` / `... effects show "Web Logo"` |
| [Start editable standalone artwork](effects.md#start-a-work) | `python "<skill-dir>/scripts/design_catalog.py" effects scaffold algorithmic-art --out "作品 01"` |
| List all design entries by category | `python "<skill-dir>/scripts/design_catalog.py" list` |
| Filter | `... list --kind brand\|style\|theme\|scene` / `--category theme-editorial` / `--all` (show superseded) / `--format json` |
| Search (id, name, description, keywords, category name) | `python "<skill-dir>/scripts/design_catalog.py" search "<words>"` |
| Read one entry | `python "<skill-dir>/scripts/design_catalog.py" show theme:riso` |
| Read project signals (read-only JSON) | `python "<skill-dir>/scripts/design_catalog.py" signals --root "<project-root>"` |
| Pick entries for a request (top 3, deterministic) | `python "<skill-dir>/scripts/design_catalog.py" route --prompt "<request>" --root "<project-root>"` |
| Next three / filter / JSON | `... route --reroll 1` / `--kind theme` / `--include-brands` / `--format json` |
| Write the project `DESIGN.md` | `python "<skill-dir>/scripts/design_catalog.py" apply theme:riso --root "<project-root>"` |
| Replace an existing `DESIGN.md` (backs it up first) | add `--force` |
| Scaffold a custom, adapted, or captured `DESIGN.md` (1+8) | `python "<skill-dir>/scripts/design_catalog.py" init --mode scratch\|adapt\|capture --root "<project-root>" [--name "<title>"] [--source "<id-or-desc>"] [--modules routes,components,icons,motion,interaction,effects,shaders,scenes] [--force]` |
| [Add authorized visual modules](design-modules.md) to an existing contract | `python "<skill-dir>/scripts/design_catalog.py" init --root "<project-root>" --add-modules effects,shaders,scenes` |
| Validate `DESIGN.md` contract & optional CSS token drift | `python "<skill-dir>/scripts/design_catalog.py" validate [--design <DESIGN.md> \| --root "<project-root>"] [--check-color-roles] [--check-drift] [--strict] [--format text\|json]` |
| [Check mounted visual records](design-modules.md#check-and-repair-a-visual-reference) | `python "<skill-dir>/scripts/design_catalog.py" validate --root "<project-root>" --check-visual-modules [--strict] [--format text\|json]` |
| One standalone light/dark brand palette (read-only) | `python "<skill-dir>/scripts/design_catalog.py" palette --seed "#0D9488" [--format text\|json\|css]` |
| Colourway for `style:airy-glass` (default `auto`) | `... apply style:airy-glass --root "<project-root>" --prompt "<request>"` / `--palette mint\|sky\|apricot\|slate\|hue:<0-359>` |
| Colourway for `style:ink-paper` (curated-only, default `auto`) | `... apply style:ink-paper --root "<project-root>" --prompt "<request>"` / `--palette flexoki\|stone-brass\|rose-pine\|everforest\|kanagawa\|nord-slate` |
| Colourway for `style:native-glass` (Light/Dark/OLED, default `auto`) | `... apply style:native-glass --root "<project-root>" --prompt "<request>"` / `--palette fluent-blue\|terracotta\|emerald\|violet\|rose\|graphite\|hue:<0-359>` |
| Colourway for `style:air-bloom` (curated-only 10 soft-mist presets, default `auto`) | `... apply style:air-bloom --root "<project-root>" --prompt "<request>"` / `--palette glacier-mist\|peach-cloud\|sakura-silk\|citrus-sun\|wisteria-air\|matcha-dew\|coral-dawn\|honey-champagne\|lagoon-breeze\|rose-quartz` |
| Preview colourway contrast tables or export CSS variables (read-only) | `python "<skill-dir>/scripts/design_catalog.py" palette <style:airy-glass\|style:ink-paper\|style:native-glass\|style:air-bloom> --root "<project-root>" [--prompt "<request>"] [--palette ...] [--format text\|json\|css]` |
| Anti-slop check | `node "<skill-dir>/scripts/slop_check.mjs" <page-or-src-dir> [--design <DESIGN.md>] [--scope page\|component\|app] [--json]` |

Entry ids are `brand:<slug>`, `style:<slug>`, `theme:<slug>`, or `scene:<slug>`. A bare slug works when it is unique; `claude` and `editorial` need the prefix. Superseded entries (for example `style:riso` → `theme:riso`) still `show` and `apply`, with a note. Catalog exit codes: 0 success, 1 no search result, nothing routable, or a colourway that fails its contrast gates (with `--format css`, **stdout stays empty** and stderr lists every failed gate so redirected CSS files are never corrupted), 2 bad input (including `--palette` or `--prompt` on an entry without a colourway dial, or `hue:<0-359>` on curated-only `style:ink-paper` or `style:air-bloom`), 3 refused overwrite. `validate` exit codes: 0 no `ERROR` findings, 1 `ERROR` findings (or `WARN` escalated under `--strict`), 2 missing `DESIGN.md` or bad input. `slop_check` exit codes: 0 no open FAIL or REFLEX, 1 open findings, 2 bad input, or no file under the paths that the script reads (`.css`, `.html`, `.jsx`, `.tsx`, `.vue`, `.svelte`, `.astro`, `tailwind.config.*`). Exit 2 means the mechanical gates did not run; it is not a pass. `slop_check` also prints non-blocking `NOTE` diagnostics when `DESIGN.md` declares non-empty `omitted` items or `status: seed` / `draft` without altering exit codes.

`init` exits 0 on success, including an unchanged repeat. Bad input, conflicting options, unsafe paths, backup collisions and write errors exit 2. A creation request that would overwrite files without `--force` exits 3. `--mode reproduce`, `3d`, `@scenes/*` and arbitrary module paths exit 2. Use a separate recreation workflow such as `image-to-ui-skill` where available. For additions, select only the authorized names from `effects,shaders,scenes`, pass only `--root` alongside `--add-modules` and save the listed backup for [recovery](design-modules.md#add-modules-to-an-existing-project).

## Dial selection and previews

For explicit colourways pass `--palette`. Otherwise pass the original request with `--prompt`. The project accent takes precedence over content keywords, then the entry default. Keep the generated mode groups together. Changing an existing contract with `apply --force` needs permission to replace it. For a token-only restyle export CSS and map the intended roles. Never edit dial values by hand.

| Entry | Default | Offline sample under `<skill-dir>` |
| --- | --- | --- |
| `style:airy-glass` | mint | Compare the generated contrast tables |
| `style:ink-paper` | flexoki | `assets/reference/ink-paper/index.html` |
| `style:native-glass` | fluent-blue | `assets/reference/native-glass/index.html` for Light, Dark, OLED Pure Black and opaque fallbacks. Compare [Mica root tint and local protection](../reports/257.md) one at a time. |
| `style:air-bloom` | glacier-mist | `assets/reference/air-bloom/index.html` for the Atmospheric Bloom Layer and Protective Sheet Floor |

Open `assets/reference/scandinavian/index.html` only for a requested comparison. A browser sample cannot prove native compositing.

## Validation

Run `validate` after editing the Design Contract and again with `--check-drift` after syncing tokens. Check:

- Spacing warnings `spacing-off-grid` and `spacing-hierarchy-inversion`.
- Typography warnings `typography-fixed-line-height`, `typography-scale-inversion` and `typography-body-floor`.
- Translucent contrast warnings `translucent-contrast-below-aa` and `ambiguous-hex-alpha`. For non-monotonic contrast a 0.01-grid safe suffix may be absent (`min_safe_alpha = null`). Test the actual surface.

Use `--check-visual-modules` to check v1 effects, shaders and scenes alongside the existing checks. Only this option emits `visual_modules`. Check the module and record counts before claiming coverage. `--strict` escalates warnings, including empty visual drafts. Keep role coverage separate from CSS drift and runtime checks.

## Catalog

- `assets/catalog/index.json` — entries, 23 categories with Chinese and English names, upstream commits.
- `assets/catalog/{brands,styles,themes}/*.md`, `assets/catalog/scenes/<category>/*.md` — entry files.
- `assets/catalog/overlays/dedup.json` (theme dedup verdicts), `overlays/routing.json` (routing keywords and clusters), and `overlays/palettes.json` (colourway presets, keyed by entry id) — first-party, kept across rebuilds.
- `assets/catalog/LICENSES/` — MIT license texts of the three upstream collections (VoltAgent, Bergside, Hallmark) and upstream colourways (Flexoki, Rosé Pine, Everforest, Kanagawa, Nord).
- `scripts/build_catalog.py` — maintainer rebuild from upstream checkouts (`--themes-only --hallmark <dir>` for themes alone); not part of the user workflow.
