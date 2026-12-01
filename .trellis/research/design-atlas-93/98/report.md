# `#98` Release `0.9.0` Acceptance & Verification Record

- Parent spec: `bahayonghang/my-ai-cli-toolkit#93`
- Issue: `bahayonghang/my-ai-cli-toolkit#98`
- Target release: `skills/development-workflows/design-atlas` `0.9.0` (`204` visible entries / `69` visible styles; `205` total / `70` styles with `--all`; `stitch: 144`, `theme: 50`, `legacy: 11`)

## 1. Entrypoints, Evals & Persistent Contracts

- `skills/development-workflows/design-atlas/SKILL.md`: upgraded `version: 0.9.0`, `description` length `919 <= 1024` characters (`just skills-check` 0 errors / 0 warnings) including `204`, `69 styles`, `纸墨`, and `Flexoki`; synced `style:ink-paper`, 6 curated presets, `palette --format css` (strictly empty stdout on gate failure), and curated-only exit `2` on `hue:<0-359>`.
- `skills/development-workflows/design-atlas/README.md`: synced `204` visible / `69` styles (`205` total / `70` styles), added the `style:ink-paper` 6-preset table whose example keywords and labels match `overlays/palettes.json` verbatim (locked by `test_readme_presets_keywords_and_licenses_match_palettes_json`), documented `--format css` restyle workflow, updated `编辑与印刷` count `8 -> 9`, and aligned all 5 upstream MIT copyright attributions verbatim with `assets/catalog/LICENSES/*.LICENSE`.
- `skills/development-workflows/design-atlas/agents/interface.yaml`: preserved strictly the three canonical keys (`display_name`, `short_description`, `default_prompt`), updated `203 -> 204`, and added `style:ink-paper` / Flexoki / `--format css` trigger semantics.
- `skills/development-workflows/design-atlas/evals/evals.json`: preserved existing IDs `1..54` and appended 3 end-to-end scenarios (`55`: Flexoki knowledge-base workbench build + AA & `slop_check`; `56`: curated preset switch `nord-slate` / `stone-brass` / `everforest` with `--force` backup & no `hue:N`; `57`: restyle via `palette style:ink-paper --format css` replacing AI stock colors while preserving the Keep list).
- `.trellis/spec/backend/skill-helper-command-contracts.md` & `.trellis/spec/guides/skill-authoring-conventions.md`: recorded all `0.9.0` dual-engine (`airy-glass` vs `semantic-ink`), `(mode, role)` rendering, 146-pair AA gates, curated-only exit `2`, CSS empty-stdout-on-fail, per-preset `kind`/`repo`/`commit`/`palette_file`/`license`/`license_file`/`adoption` MIT archive, and `style:ink-paper` template invariants.

## 2. `#97` Real-Browser `6x2` Runtime Verification Reference

- Detailed report: `.trellis/research/design-atlas-93/97/report.md`
- Reproducible CDP harness: `.trellis/research/design-atlas-93/97/verify_ink_paper.mjs`
- Raw evidence: `.trellis/research/design-atlas-93/97/measurements-12.json`, `.trellis/research/design-atlas-93/97/requests.json`
- Environment: `win32 x64`, `Node v26.7.0`, `Chrome/158.0.8127.38` (`--headless=new --disable-gpu`, Node 20 native CDP `--remote-debugging-pipe`)
- Verified outcome: `12/12` distinct preset × mode transitions via real page controls matching `overlays/palettes.json`, `external_requests = 0`, `console_errors = 0`, keyboard `:focus-visible` `2px solid #BC5215`, `surface-raised` disclosure toggle, disabled `subtle` + `disabled`/`aria-disabled` + dashed border, `1280px` & `375px` `overflow = false` / `clipped_elements = 0` (including the 10-card live `.swatch-grid`), `slop_check.mjs` exit `0` (`0 FAIL`, `0 REFLEX`), and independent read-only visual QA subagent **PASS** across all three passes.
- Screenshot index (under `.trellis/research/design-atlas-93/97/`):
  - `flexoki-light-1280.png`
  - `flexoki-dark-1280.png`
  - `stone-brass-light-1280.png`
  - `nord-slate-dark-1280.png`
  - `flexoki-light-375.png`

## 3. Upstream Rebuild Idempotency (`build_catalog.py`)

Verified during Wave 2 (`#95`) in an isolated temp copy outside the repo against all three pinned upstream commits (`VoltAgent/awesome-design-md@3b60532`, `bergside/awesome-design-skills@f631a09`, `Nutlope/hallmark@8f6969f`):
- Pass 1: `files_written=0, files_removed=0, DIFF=0` across all 219 catalog files.
- Pass 2: `files_written=0, files_removed=0, DIFF=0`.
- `assets/catalog/first-party/`, `assets/catalog/overlays/`, and `assets/catalog/LICENSES/*.LICENSE` remained byte-identical across rebuilds.

## 4. Two-Axis `/code-review` & Remediation

Executed parallel fresh-context read-only `/code-review` subagents (Standards axis + Spec axis) against `git diff dev...HEAD`:
- **Standards axis findings fixed (`d64c3533`)**: aligned `.trellis/spec/` schema keys (`model`, `kind`, `palette_file`, `adoption`, removing nonexistent `allow_derive`), synced `README.md` 6-preset keywords/labels/MIT copyright attributions verbatim to `palettes.json` & `LICENSES/*.LICENSE`, removed skill-test coupling to `.trellis/` in favor of self-contained `README` keyword & license verification, updated `palette.py` / `design_catalog.py` docstrings, and extracted `failed_gate_rows` / `format_failed_gate_diagnostics` / `_fill_blocks` / `_replacement_group`.
- **Spec axis findings fixed (`d64c3533` & this report finalization)**: zero scope creep; added the 10-card live `.swatch-grid` to `assets/reference/ink-paper/index.html` (re-verified via `slop_check.mjs`, 12/12 CDP, and visual QA subagent PASS), synced `README.md` and `.trellis/spec/`, and finalized real CI & review metrics here.

## 5. Full 8-Step `just ci` Verification (`d64c3533`, Exit Code `0`)

| Step | Command | Measured Result |
| --- | --- | --- |
| 1/8 | `just docs-check` | `25 skills, 57 generated files checked`, `test_sync_docs_catalog.py` `11/11 OK`, VitePress build `3.47s` |
| 2/8 | `just skills-check` | `25/25 [OK]` (`0` errors, `0` warnings; `design-atlas` `description` = `919 <= 1024` chars) |
| 3/8 | `just python-check` | `Checked 140 Python files` |
| 4/8 | `just python-test` | `12` suites, `636/636 OK` (`design-atlas`: `275/275 OK`) |
| 5/8 | `just install-projects-test` | `35/35 OK` |
| 6/8 | `just node-test` | `401` tests: `395 pass`, `0 fail`, `6 skipped` (unrelated optional scipy/seaborn/opt-in browser tests; `0` skipped in `design-atlas`) |
| 7/8 | `just evals-check` | `Checked 25 skill eval files` |
| 8/8 | `git diff --check` | Exit `0` (clean whitespace / no conflict markers) |

## 6. Unrun / Scope Boundaries (Honest Disclosure)

- Live LLM grading / execution of the 57 scenarios in `skills/development-workflows/design-atlas/evals/evals.json` was **not run** (`just evals-check` validates schema integrity only, per repo contract).
- Cross-host new-session skill discovery (Claude Code / Codex / Grok Build / Kimi Code / OMP) was **not run** in this local branch verification.
- The two-axis `/code-review` and visual screenshot QA were executed by fresh-context read-only `research` subagents under the current session model (not an external human or separate third-party vendor model).
