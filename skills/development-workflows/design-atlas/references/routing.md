# Build direction and catalog selection

## First screen

Before writing a new view, read the project contract, relevant mounted rules,
adjacent screens and available content. For a single component, stay with its
host, object, action and states. Skip page planning and layout alternatives.

For a new page, send a short decision to the user **before writing UI code**.
Name the real object and first action, a different order and what it would
delay, then a nearby task that would change this choice while keeping one
convention. Use the user’s language. Continue without waiting.

1. **Check the materials.** Trace usable records, copy, images and working
   actions to their sources. Name gaps that affect the result. Ask one focused
   question only if a missing fact would change the direction. Otherwise state
   a reversible assumption and carry on. Omit unsupported claims or mark gaps
   in place. Never invent prices, metrics, customers, screenshots, promises or
   success. Label local demos where used and say what they do and cannot do.
   For a booking, check the fee even when the brief omits it. For a list
   with details, plan the [return after removal](implementation.md#web-tasks)
   before deciding where the next action belongs.
2. **Choose the order.** Say briefly who needs to distinguish which real object
   or field on arrival, what they can do there and what result they can use
   next. Reading may be the whole task. Give each main section a job. Follow
   the [selection rules](#decision-rules) for the visual language. A quiet
   theme can support complex interactions.
3. **Explain one trade-off.** Name a different reading or action order, what
   it helps and what it delays here. Keep this separate from Picks. Changing
   colours or type leaves the path intact. Substitute a neighbouring product
   in the brief. Explain which evidence or action would force a change and
   keep shared patterns justified by the same task, platform or brand.

For example, readers holding a street address can start with an address
lookup and see their waste collection day. A calendar first helps people
who already know their route, but makes newcomers search across dates.
Keep the town header and address control for reporting a missed collection.
There the next step needs the missed date and material.

For an authorized build, check whether an existing clause already covers
the action, visible states and recovery. A style guide alone rarely does.
If anything is missing, make the first edit to the working contract or its
mounted module. Add just the missing behavior, preserve the original text,
then validate and write the UI. Otherwise identify the covering clause
without making a redundant edit. No new schema, questionnaire, network
lookup or cross-project log. Check the initial view and follow
the action through to its result against [the existing gates](anti-slop.md).
For a searchable reference or a booking flow, see [Web tasks](implementation.md#web-tasks).

## Commands

For automatic selection, replace `<skill-dir>` with the skill directory path
announced at load.

```bash
python "<skill-dir>/scripts/design_catalog.py" signals --root <project-root>
python "<skill-dir>/scripts/design_catalog.py" route --prompt "<the user's request>" --root <project-root>
```

- `signals` is read-only. It reads `package.json` (name, description, keywords,
  dependencies), `pyproject.toml`, `Cargo.toml`, the first 4 KB of the README,
  CSS token blocks (`:root`, `@theme`, `[data-theme]`), Tailwind config, and
  whether `DESIGN.md` exists. Anything missing or unreadable is listed in
  `notes`. The `palette` object carries the paper band and the accent token
  (`accent_var`, `accent_hue`, `accent_C`, `accent_hex`). When the token
  layer has an accent but no readable paper token, `band`, `paper_var`, and
  `L` are `null`; `route` then gives no `palette` point. `accents` lists up
  to 8 accent-named tokens in name order (`var`, `hue`, `C`, `hex`); the
  colourway dial uses the first one with enough chroma and lightness, so a
  near-gray `--accent` does not hide a chromatic `--primary`, and a near-black
  `--primary` (OKLCH L under 0.25) is not read as a brand colour.
  `frameworks` lists the npm frameworks, then `gpui` when the root
  `Cargo.toml` depends on GPUI (`[dependencies]`, `[workspace.dependencies]`,
  or a `[target.<cfg>.dependencies]` table; a renamed dependency counts by its
  `package`), plus `gpui-kit` for `gpui-component` or `gpui-kit`. A GPUI
  project has no CSS token layer: `notes` says the tokens are in Rust source,
  which the script does not read, so name the colourway with `--palette` or
  `--prompt`. A second note names `references/implementation-gpui.md`
  ([implementation-gpui.md](implementation-gpui.md)), the file a GPUI project
  is implemented and verified by. When `frameworks` also includes `gpui-kit`,
  an extra note guides single-source component theme mapping via the `gpui-kit`
  section of the GPUI reference (without repeating the reference's file path).
  When the root `Cargo.toml` does not report `gpui`, `signals` scans the union
  of `[workspace] members` (explicit nested paths and glob patterns, respecting
  `workspace.exclude`, `SKIP_DIRS`, and root containment) and one-level child
  directories in deterministic POSIX path order; `frameworks` stays as it is
  and `notes` names each GPUI crate's `Cargo.toml` and the `--root` to rerun
  with. When the root `Cargo.toml` — or, for a GPUI member crate, the nearest
  enclosing ancestor workspace `Cargo.toml` whose `members` cover `--root`
  (never `.cargo/config.toml`) — declares any `[patch.*]` entry targeting a
  recognized `gpui*` crate (any source) or a local `path =` dependency on one
  in an ordinary dependency table (`[dependencies]`, `[workspace.dependencies]`,
  or `[target.<cfg>.dependencies]` at root; `[workspace.dependencies]` in an
  ancestor workspace), `notes` adds a vendored/patched GPUI warning instructing
  the agent to run `cargo metadata` to inspect the resolved crate source
  instead of assuming standard upstream GPUI APIs.
  `signals` also detects three additional desktop/native stacks deterministically:
  `tauri` (from root `package.json` `@tauri-apps/*`, root `src-tauri/tauri.conf.json`
  or `src-tauri/Cargo.toml` — the sole `src-tauri` exception when `--root` is the
  repo root — or root `Cargo.toml` `tauri` dependency), emitting a note pointing to
  `references/implementation-tauri.md` while keeping the web CSS/Tailwind token layer
  in `references/implementation.md` and never emitting `gpui`; `swift-appkit`
  (from root `Package.swift` matching `.macOS(` or root `*.xcodeproj/project.pbxproj`
  matching `SDKROOT = macosx`), emitting a note pointing to
  `references/implementation-macos.md` alongside `references/desktop-materials.md`;
  and `nsh` (from a valid JSON-object root `nsh.json` or root `Cargo.toml`
  dependencies matching the exact four-package whitelist `nsh`, `nsh-core`,
  `nsh-base`, `nsh-longbridge` with explicit `package` field precedence), emitting
  a single note pointing to `references/implementation-nsh.md` without perturbing
  shared CSS scanning. In `route()`, a desktop framework can disambiguate
  a glass request only. It cannot supply glass intent.
- `route` prints the top 3 with a score breakdown
  (`kw`, `genre`, `scene`, `palette`, `deps`), the matched keywords, and
  `confidence: high|low`. Options: `--n N`, `--reroll K` (skip the entries
  from the first K rounds), `--kind style|theme|scene` (repeatable),
  `--include-brands`, `--format json`.
- The result is deterministic: same prompt, same project root, same reroll →
  same output. Exit 0 with picks; 1 only when nothing is routable (for example
  a `--reroll` past the end); 2 for bad arguments.
- Brands are not routed by default. A named brand goes through `show` /
  `apply` and the brand boundary, not through `route`.

Pass the user's own words as `--prompt`, in the language they wrote. Chinese
keywords match as substrings; English keywords match on stemmed words. Project
text counts at half weight, so the user's words win.

## Decision rules

Apply the first relevant row. Advice, comparisons and unresolved choices
preserve every project file, directory and backup. Stop before any capture,
initialization or application. A structural alternative never triggers a vote.

| Situation | Action |
| --- | --- |
| Compare or “给我几个选择” | Use `show` for named candidates or `route --n 3` for open options. Compare and wait. |
| Advice only | Explain the proposal and its cost in the reply. Stop. |
| Existing DESIGN.md, no requested change of look | Use it directly. Skip catalog selection, `apply` and `init`. |
| Scene plus named brand or style | List both neutrally and wait, even headless. Never rank, merge or auto-select. |
| BI alone without a contract | Use `scene:bi` directly. |
| One applicable entry named | `show` and `apply` that entry. No automatic ranking. |
| Ordinary new build without a contract, named choice or dedicated scene | Run `signals` and `route`. Show Picks, `apply` #1 and continue even headless. Disclose a weak match and its signals without pausing. |

For a new selection in an authorized build, run the supplied CLI’s
`apply <id> --root <project-root>` normally. Read the resulting `DESIGN.md`
on disk in that project and check the selected entry before implementing.
A preview or an in-memory validation cannot establish a saved contract.
If writing fails, stop before coding and report the blocker. Preserve
unrelated files and follow any explicit limits on the allowed changes.

An explicit request to replace the design reopens selection. Keep the
timestamped backup when applying the replacement.

For `style:scandinavian`, a named request or a selection after comparison authorizes application. Show its offline reference when comparing. An unnamed mood, project keywords, genre or reroll alone cannot select it.

## Picks block

Put this at the top of the reply, before the implementation work:

```text
Picks
- Chosen: theme:hedgerow (Hedgerow) — brewery and 精酿 match; dark leaf-green paper suits a distillery.
- Alternates: 2. theme:vellum (Vellum) · 3. theme:solstice (Solstice)
- Switch: say "换成 2" / "switch to 2", or name any entry. DESIGN.md is replaced with --force.
```

- The reason is one line. Use the `fits:` keywords from `route` plus one
  phrase about the material.
- Alternates are #2 and #3 from the same `route` run. They come from
  different clusters, so they are real alternatives.
- When the chosen entry has a colourway dial (`style:airy-glass`, `style:ink-paper`, `style:native-glass`, or `style:air-bloom`), add the
  `palette:` line that `apply` printed, as the name and the reason:
  `- Palette: sky — accent --color-primary #2563EB. Switch with --palette <preset|hue:N>.`
  In Chinese: `- 色板：sky（依据：--color-primary #2563EB），可用 --palette 切换。`
  Say so when the reason is `fallback`. Pass the user's words to `apply` as
  `--prompt`, so content keywords can pick the colourway when the project
  has no accent token. For `style:ink-paper` and `style:air-bloom`, only curated presets are accepted
  (`hue:N` exits 2).
- When `confidence` is `low`, add one line:
  `- Match: weak (signals: <signals_used or "prompt only">). Proceeding with #1.`
  In Chinese: `- 匹配度低（依据：…），继续使用首选。`
  If no keywords matched, say so and explain the fallback genre.

## Switching

- "换成 2" / "switch to 2": `apply <id of #2> --root <project-root> --force`.
  The old file is kept as `DESIGN.md.bak-<timestamp>`.
- "show me others" / "再换一批": `route ... --reroll 1` (then 2, …), and present
  the new three.
- Any named entry: `show` it, then `apply ... --force`.
- "换个色板" / "make it blue" on `style:airy-glass`:
  `apply style:airy-glass --root <project-root> --force --palette <preset|hue:N>`.
  Presets: `mint`, `sky`, `apricot`, `slate`. `palette style:airy-glass --root
  <project-root>` previews the choice and the contrast tables of its light and
  dark groups without writing; `--format css` exports dual-mode CSS tokens.
- "换个纸墨色系" / "switch paper-ink palette" on `style:ink-paper`:
  `apply style:ink-paper --root <project-root> --force --palette <preset>`.
  Curated presets only (`hue:<0-359>` exits 2): `flexoki` (default),
  `stone-brass`, `rose-pine`, `everforest`, `kanagawa`, `nord-slate`.
  Use `palette style:ink-paper --palette <preset> --format css` to export a
  dual-mode CSS stylesheet with a 10-item AI-default replacement comment; on
  any contrast gate failure, `--format css` keeps stdout strictly empty and
  prints full diagnostics to stderr (exit 1) so redirected files are never
  corrupted.
- "换个原生玻璃色板" / "switch native-glass palette" on `style:native-glass`:
  `apply style:native-glass --root <project-root> --force --palette <preset|hue:N>`.
  Presets: `fluent-blue` (default), `terracotta`, `emerald`, `violet`, `rose`,
  `graphite`, or `hue:<0-359>`. `palette style:native-glass --root <project-root>`
  previews Light, Dark, OLED Pure Black, and opaque-fallback tables; `--format css`
  exports fail-closed CSS custom properties (empty stdout on any gate failure).
- "换个柔雾渐变配色" / "switch air-bloom palette" on `style:air-bloom`:
  `apply style:air-bloom --root <project-root> --force --palette <preset>`.
  Curated presets only (`hue:<0-359>` exits 2): `glacier-mist` (default),
  `peach-cloud`, `sakura-silk`, `citrus-sun`, `wisteria-air`, `matcha-dew`,
  `coral-dawn`, `honey-champagne`, `lagoon-breeze`, `rose-quartz`. Use
  `palette style:air-bloom --palette <preset> --format css` to export dual-mode
  CSS custom properties and `--bg-air-bloom` radial gradient tokens (fail-closed
  empty stdout on any gate failure).
- Glass & workbench disambiguation follows the [material decision](desktop-materials.md#material-decision). A generic desktop request ranks System Backdrop first. Preserve a current airy contract or an explicit airy selection. An explicit change requires normal change authorization. A ranking proves neither capability nor capture permission.
  - `style:native-glass` (`native-desktop-glass` cluster): native desktop glass
    workbenches and Settings UI using OS System Backdrops (Mica/Mica Alt/Acrylic,
    macOS Liquid Glass/Vibrancy) and opt-in HyperGlass with OLED Pure Black and
    opaque fallbacks.
  - `style:airy-glass` (`glass` cluster): Web/UI synthesized frosted glass built
    on a low-chroma two-stop gradient field and three radial blobs.
  - `style:air-bloom` (`air-bloom` cluster): soft-mist three-stop atmospheric
    radial bloom gradients over white/dark canvas with a translucent-to-opaque
    protective sheet floor across 10 curated dual-mode presets.
  - `style:glassmorphism` / `theme:refract`: general decorative CSS glassmorphism
    or optical refractive atmospheric web pages rather than OS-native desktop chrome.
  - `scene:bi`: business-intelligence / 经营分析 / 数据看板 workbenches; when
    BI intent is named, `scene:bi` wins over glass styles (and if both a scene and
    a style are named, list candidates and wait).

## How scores are built

- `kw`: sum of matched keywords. A keyword rare across routable entries is
  worth more (document frequency ≤ 2 → 3, ≤ 4 → 2, else 1). Matches only in
  project text count half. For the glass clusters, ignore project prose.
  Combine an affirmative glass request with an explicit desktop target or a
  verified desktop framework signal. Explicit airy glass wins that comparison.
  A qualified match has a two-point margin over competing style and theme
  keywords (such as menu) or the genre-only baseline. This rule skips BI and leaves Web requests on Web routes.
  Ignore mentions of glass products and negated materials, including lists
  such as “no Mica or Acrylic”. Use “airy” to select synthesized glass only
  when it describes that material. Omit glass candidates when the only
  mention is a product or refusal.
- `genre`: +2 when the entry's genre matches the inferred genre, −1 otherwise.
  Genre comes from words such as SaaS / API / 后台 (modern-minimal), AI /
  video / 语音 (atmospheric), kids / game / 儿童 (playful); editorial is the
  default when nothing fires.
- `scene`: +4 for a scene entry with `kw ≥ 3`.
- `palette`: +1 when the project's existing paper token is in the same
  lightness band (light / mid / dark) as the entry.
- `deps`: +1 when dependency hints (charts → dashboard, docs frameworks →
  docs, commerce SDKs → buy) overlap the entry's keywords.
- Ties break on a hash of prompt, project folder name, and entry id.
- Picks: #1 is the top score; #2 prefers a different paper band within 2
  points; every pick has a different cluster.

Routing metadata lives in `assets/catalog/overlays/routing.json`. Theme genre,
axes, and English keywords come from the hallmark index; the overlay adds
Chinese keywords and clusters.
