# `#98` Release `0.9.0` Acceptance & Verification Record

- Parent spec: `bahayonghang/my-ai-cli-toolkit#93`
- Issue: `bahayonghang/my-ai-cli-toolkit#98`
- Target release: `skills/development-workflows/design-atlas` `0.9.0` (204 visible entries / 69 visible styles; 205 total / 70 styles with `--all`; `stitch: 144`, `theme: 50`, `legacy: 11`)

## 1. Entrypoints, Evals & Persistent Contracts

- `skills/development-workflows/design-atlas/SKILL.md`: upgraded `version: 0.9.0`, kept `description <= 1024` characters with `204`, `69 styles`, `纸墨`, and `Flexoki`, synced `style:ink-paper`, 6 curated presets, `palette --format css` (empty stdout on gate failure), and curated-only exit `2` on `hue:<0-359>`.
- `skills/development-workflows/design-atlas/README.md`: synced `204` visible / `69` styles (`205` total / `70` styles), added the `style:ink-paper` 6-preset table, `--format css` restyle workflow, `编辑与印刷` count `8 -> 9`, and pinned commit/MIT attribution rows for all 5 upstream colourways.
- `skills/development-workflows/design-atlas/agents/interface.yaml`: preserved strictly the three canonical keys (`display_name`, `short_description`, `default_prompt`), updated `203 -> 204`, and added `style:ink-paper` / Flexoki / `--format css` guidance.
- `skills/development-workflows/design-atlas/evals/evals.json`: preserved existing IDs `1..54` and appended 3 end-to-end scenarios (`55`: Flexoki knowledge-base workbench build + AA & `slop_check`; `56`: curated preset switch `nord-slate` / `stone-brass` / `everforest` with `--force` backup & no `hue:N`; `57`: restyle via `palette style:ink-paper --format css` replacing AI stock colors while preserving the Keep list).
- `.trellis/spec/backend/skill-helper-command-contracts.md` & `.trellis/spec/guides/skill-authoring-conventions.md`: recorded all `0.9.0` dual-engine (`airy-glass` vs `semantic-ink`), `(mode, role)` rendering, 146-pair AA gates, curated-only exit `2`, CSS empty-stdout-on-fail, per-preset MIT archive, and `style:ink-paper` template invariants.

## 2. `#97` Real-Browser `6x2` Runtime Verification Reference

- Detailed report: `.trellis/research/design-atlas-93/97/report.md`
- Reproducible CDP harness: `.trellis/research/design-atlas-93/97/verify_ink_paper.mjs`
- Raw evidence: `.trellis/research/design-atlas-93/97/measurements-12.json`, `.trellis/research/design-atlas-93/97/requests.json`
- Environment: `win32 x64`, `Node v26.7.0`, `Chrome/158.0.8127.38` (`--headless=new --disable-gpu`, Node 20 native CDP `--remote-debugging-pipe`)
- Verified outcome: `12/12` distinct preset × mode transitions via real button clicks matching `overlays/palettes.json`, `external_requests = 0`, `console_errors = 0`, keyboard `:focus-visible` `2px solid #BC5215`, `surface-raised` disclosure toggle, disabled `subtle` + `disabled`/`aria-disabled` + dashed border, `1280px` & `375px` `overflow = false` / `clipped_elements = 0`, and independent read-only visual QA subagent **PASS** after fixing initial 375px grid track clipping.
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

## 4. Full Automated Verification & Review Status

- `just docs-sync`: synchronized VitePress generated catalog pages (`docs/skills/development-workflows/design-atlas.md` and `docs/en/skills/development-workflows/design-atlas.md`).
- Full 8-step `just ci` (`docs-check`, `skills-check`, `python-check`, `python-test`, `install-projects-test`, `node-test`, `evals-check`, `git diff --check`): verified exit code `0` (updated with final run metrics before merge).
- Two-axis `/code-review` (Standards + Spec via parallel fresh-context read-only subagents on `git diff dev...HEAD`): pending final branch review (updated after execution; live LLM eval scoring on `evals/evals.json` was not run — schema validation via `just evals-check` proves schema only).
