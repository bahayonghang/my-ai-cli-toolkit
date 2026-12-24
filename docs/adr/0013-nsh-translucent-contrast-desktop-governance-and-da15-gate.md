---
status: accepted
---

# 0013: NSH v0.11.0 Adapter, Translucent Worst-Alpha WCAG 2.1 Validation, Cross-Engine Governance, and Judged Gate DA15

`design-atlas 0.21.0` adds fourth-stack Native Shell (`longbridge/nsh v0.11.0`) on-demand guidance and strict read-only signaling, **Translucent Contrast Floor** (`translucent-contrast-below-aa`) and `#RGBA`/`#RRGGBBAA` (`ambiguous-hex-alpha`) static validation, cross-engine **UI Layer Boundary**, desktop anti-Web-inertia, **Context Economy**, and **Motion Inventory** governance, upstream source refreshes for `longbridge/gpui-kit v1.1.0` and `tauri-apps/window-vibrancy v0.9.0` (plus universal Tauri `WKWebView` pitfall loading), and judged gate `DA15`. We lock six architectural boundaries:

1. **Preserve all 22 existing on-demand reference paths and `206` visible / `207` total offline catalog byte-invariance**:
   - Do not rename, split, or flatten the existing 22 reference files into a parallel directory tree; add `references/implementation-nsh.md` strictly as an on-demand fourth native stack adapter loaded only when targeting Native Shell (`nsh`).
   - All `206` visible / `207` total offline catalog entries (including superseded `style:riso`), `assets/catalog/index.json`, first-party entries, and overlay files stay byte-for-byte identical to the `0.19.0`/`0.20.0` baseline.
2. **Keep root `DESIGN.md` YAML frontmatter lightweight and backward-compatible**:
   - Do not add heavy mandatory frontmatter schemas (`ui_layer_contract`, `material_and_glass_budget`, `motion_inventory`, or `product_lexicon`) to root `DESIGN.md`.
   - Place narrow-interface **UI Layer Boundary** contracts into opt-in **Companion Module** `@design/components.md` (`## UI Layer Boundary`) and pre-coding **Motion Inventory** tables into `@design/motion.md` (`## Motion Inventory`).
3. **Non-blocking `validate` translucent worst-alpha WCAG 2.1 (`0.01` safe-suffix semantics) & hex-alpha ambiguity with paired `(fg_value, bg_value)` baseline exemption**:
   - In `design_catalog.py validate` (`design_doc.validate_design_file()`), replace the `bg_alpha < 1.0` skip with `translucent-contrast-below-aa` (**Translucent Contrast Floor**): composite each translucent background separately over `#FFFFFF` and `#000000` (applying foreground alpha over each composite when present) and evaluate unrounded WCAG 2.1 contrast against `4.5:1`.
   - Because translucent foregrounds can be non-monotonic with respect to background alpha, reject binary search and scan the deterministic `0.01` grid from `ceil(bg_alpha * 100) / 100` through `1.00` to find the smallest safe-suffix start `a*` where every point in `[a*, 1.00]` reaches `>= 4.5:1`. When no safe suffix exists (even if an interior feasible band exists), report `min_safe_alpha = null`, note any interior band, and advise adjusting foreground or base fill.
   - Add `ambiguous-hex-alpha` for 4-digit `#RGBA` and 8-digit `#RRGGBBAA` literals in frontmatter `colors:`, recommending explicit `rgba(r, g, b, a)` to eliminate cross-engine channel-order ambiguity.
   - Both rules emit default non-blocking `WARN` (exit `0`, escalated to `ERROR` / exit `1` only under `--strict`). Apply paired `(fg_value, bg_value)` baseline exemption against provenance-matched offline catalog entries and rendered colourway presets (including all 10 `style:air-bloom` presets) so all `207` entries and presets stay at `0 ERROR` and `0 WARN` on the new rules while tampering either foreground or background revokes exemption immediately.
4. **Strict, bounded read-only `nsh` signaling with zero perturbation to schema, CSS scan, or `route()`**:
   - `design_catalog.py signals` detects `"nsh"` through exactly two strict rules: (a) root `nsh.json` parses as a valid JSON object (`dict`; empty, malformed, array, or scalar files record `nsh.json skipped: ...` in `notes` and do not report `"nsh"`), or (b) `Cargo.toml` ordinary/workspace/target dependencies match the exact four-package whitelist `NSH_CARGO_PACKAGES = frozenset({"nsh", "nsh-core", "nsh-base", "nsh-longbridge"})` with explicit `package` field taking precedence over the dependency alias key and strictly disjoint from `GPUI_PATCH_PACKAGES`.
   - Hits append deduplicated `"nsh"` to `frameworks` and one `notes` pointer to `references/implementation-nsh.md`. `collect_signals()` 9/10 top-level keys, shared CSS scanner budget, non-NSH `notes`, and `route()` rankings remain completely unchanged.
5. **Judged-only `DA15` (`Reflex` / `J`), `IMPLEMENTED = 33` invariance, NSH `slop_check.mjs` split, and hard-boundary isolation**:
   - Register `DA15` solely in `references/anti-slop.md` and `scripts/slop_check.mjs` (`TIERS` / `CLASSES`) with zero new mechanical detectors—keeping `IMPLEMENTED = 33`, exit codes `0`/`1`/`2`, and rejecting any cross-language Rust/TSX regex drift scanner.
   - Pure Rust NSH and non-Web native NSH TSX skip Web-oriented `slop_check.mjs` (reporting that mechanical gates did not run and auditing applicable `anti-slop.md` §3/§6 clauses + `nsh check/build/test`); only explicit Web HTML/CSS build outputs run `slop_check.mjs`.
   - Manual `DA15` Reflex waivers cover discretionary interaction/copy choices only and can NEVER override Floor gates, open-source/font license and clean-room red lines, `ADR-0005` no-fork GPUI, GPUI no-local-element-blur, or Track B idle-frame budgets.
6. **Linux cross-stack `Opaque` (`Solid`) baseline invariance, clean-room discipline, and honest evidence boundaries**:
   - Preserve the unified cross-stack Linux `Opaque` (`Solid`, `alpha == 1.0`) baseline across `AppearanceConfig.backdrop`, `desktop-shell-settings.md`, `sidebar-architecture.md`, `DA12`, and GPUI Linux. Record `tauri-apps/window-vibrancy v0.9.0` Wayland `ext-background-effect-v1` (`apply_wayland_blur` / `clear_wayland_blur`) solely as an upstream Tauri host optional extension note (not added to `AppearanceConfig` and never overriding accessibility solid overrides or GPUI Linux).
   - Distinguish deterministic mechanical clean-room/anti-doxxing/asset checks from source-review zero-copy verification: zero copying from upstream `longbridge/nsh` or `longbridge/gpui-kit` `skills/`, `CC-BY-SA-4.0` `sthbryan/design-atlas`, or `NOASSERTION` `ShintoKosei/nsh-miuix`; attribute MIT `WKWebView` pitfalls to `joeseesun/qiaomu-macos-dev`; grade all newly verified upstream APIs `source` and label unexecuted runtime/device/LLM/human evaluations honestly as `未验证` / `missing evidence`.

## Considered Options

1. **Use binary search to recommend minimum safe alpha in `translucent-contrast-below-aa`**: rejected because translucent foreground colors (`fg_alpha < 1.0`) can produce non-monotonic worst-case contrast curves where an interior alpha band passes while `alpha = 1.00` fails again, causing binary search to promise a false safe threshold.
2. **Add Rust/TSX regex scanners to `slop_check.mjs` or promote `DA15` to mechanical enforcement**: rejected because static regex scanning across Rust/TSX/Swift component boundaries produces high false positives and violates the frozen `IMPLEMENTED = 33` Web detector contract.
3. **Add Wayland blur into cross-stack `AppearanceConfig.backdrop` for Linux**: rejected because GPUI Linux and cross-stack desktop settings/sidebar contracts remain `Opaque` (`Solid`), and Wayland `ext-background-effect-v1` is compositor-dependent and `未验证` on real hosts.
4. **Embed mandatory `ui_layer_contract` / `motion_inventory` / `product_lexicon` schemas into root `DESIGN.md` frontmatter**: rejected because single-page contracts should remain lightweight while multi-page projects opt into `@design/components.md` and `@design/motion.md`.

## Consequences

- Translucent `DESIGN.md` surfaces gain rigorous worst-wallpaper WCAG 2.1 validation and unambiguous alpha syntax without breaking any of the `207` catalog entries or rendered colourway presets.
- Native Shell (`longbridge/nsh v0.11.0`) joins GPUI, Tauri, and Swift/AppKit as a clean, strictly scoped on-demand adapter without polluting React or GPUI sessions.
- Cross-engine desktop workbenches gain unified **UI Layer Boundary**, anti-Web-inertia, **Context Economy**, **Motion Inventory**, refreshed `gpui-kit v1.1.0` / `window-vibrancy v0.9.0` / universal Tauri `WKWebView` guidance, and `DA15` review discipline while preserving every frozen invariant and honest evidence grade.
