# academic-research-tools — suite conventions

House standard for academic research tooling skills. This category holds
`academic-figure`, `academic-diagram-prompt`, `idea-bib-review`,
`literature-mentor`, and `laoyeye`. Within the three-skill research production
division:

- `academic-figure` creates or reviews journal-compliant **numeric and
  experimental data figures** (`matplotlib`, `seaborn`, `plotly`, `pubfig`,
  `industrytslib`) and reproduces paper data styles from data or uploaded
  images.
- `academic-diagram-prompt` compiles structured **Diagram Blueprint** prompts
  and optional audited AI drafts for **conceptual, architecture, method
  framework, mechanism, comparison, closed-loop system, token-flow, survey
  taxonomy, and graphical-abstract figures** (zero external API keys, stdlib
  deterministic CLI, dual-mode native draft vs web copy degradation).
- `idea-bib-review` drafts an evidence-grounded literature review **only when
  the user supplies both an argument and BibTeX** (general multi-paper
  synthesis without both stays outside these skills; single-paper deep reading
  belongs to `literature-mentor`).

Future academic research tools belong here and should follow the same
conventions. `academic-figure` and `academic-diagram-prompt` are the structural
templates for figure skills: a lean `SKILL.md` router + a `references/` layer
for heavy content + bundled `scripts`, `tests`, and `evals`.

## Script path resolution

- Refer to a skill's own directory as `` `<skill-dir>` `` and instruct the agent
  to substitute the literal path announced when the skill loads.
- **Do not** use a bare `$SKILL_DIR` — it is not set at runtime and expands to a
  broken path. `${CLAUDE_SKILL_DIR}` is a Claude-Code-only load-time token; the
  literal-substitution pattern above is portable and is what this suite uses.
- Bundled scripts self-locate via `Path(__file__)`, so only the script _path_
  must resolve. In Windows PowerShell, set `$env:PYTHONUTF8 = '1'` before
  Python commands that read or write UTF-8.

## Frontmatter

- Keep top-level `name`, `description`, `category`, `tags`, `version` aligned
  with the directory category. `category` **must** equal `academic-research-tools`
  and match the parent directory. `scripts/check_skill_frontmatter.py` enforces these (and the
  canonical category set), and warns on unknown top-level keys.
- `description` must not contain angle brackets and stays under 1024 characters;
  the checker rejects both.
- Keep marketplace/registry metadata (`package.json`, `_meta.json`, vendor-only
  fields) out of the skill; the repo tooling reads only `SKILL.md` frontmatter.
  Pin a single source of truth for `version` (the frontmatter), not duplicated
  across sidecar files.

## Evals

- One format and location: `evals/evals.json` using the git-commit schema
  (`{ skill_name, evals: [ { id, prompt, expected_output, files, assertions[] } ] }`).
  This matches the repo-wide house standard; do **not** use a root
  `test-prompts.json`.
- Keep prompts in their natural language; write `expected_output` and
  `assertions` in English.
- Cover each skill's core modes and boundary rules:
  - `academic-figure`: all four internal modes (`advise`, `journal-spec`,
    `from-data`, `from-image`), the display branch of `from-data`, the
    explicit-journal precedence rule for data charts, create/review behavior,
    and Figure Intent Pre-Routing to `academic-diagram-prompt` for graphical
    abstracts and architecture diagrams.
  - `academic-diagram-prompt`: all four modes (`construct`, `diagnose`,
    `revise`, `from-reference`), 4+1 Visual Grammar Presets, independent
    two-axis degradation (`no_python_exec` and `no_native_image_gen`),
    prompt-only stop, and bounded Four-Axis Veto Audit.
  - Include near-neighbor routing negatives across skills: numeric data charts
    belong to `academic-figure`, conceptual/architecture diagrams belong to
    `academic-diagram-prompt`, single-paper reading belongs to
    `literature-mentor`, and `idea-bib-review` applies only when the user
    already supplies both an argument and BibTeX (general multi-paper synthesis
    stays outside).
- `just evals-check` checks this schema. It does not call a model.
  `scripts/check_skill_frontmatter.py` still validates only `SKILL.md` frontmatter, and
  `node-test` runs `tests/*.mjs`.

## Tests

- Node tests under `tests/*.mjs` **are** run by `just node-test` and gate CI;
  keep them deterministic and use a temp config directory (never touch a real
  `~/.config`).
- If a skill here ever ships `pytest` tests, treat them as **local/optional**:
  `pytest` is not a declared repo dependency (`just check-deps` covers only
  just/node/npm/python) and `just python-check` does `py_compile`, not test
  execution. Do **not** wire `pytest` into `just ci` — that would add an
  unguaranteed dependency and break the dependency-light CI.

## Scope & boundaries

- **Figure intent pre-routing**: separate numeric/experimental data plotting
  (`academic-figure`) from conceptual/architecture diagrams and AI graphical
  abstracts (`academic-diagram-prompt`) **before** applying `academic-figure`'s
  four modes or journal/reference-image conflict rules. A request for a method
  architecture diagram with a journal target and reference image routes to
  `academic-diagram-prompt` (`from-reference`).
- `academic-figure` owns four data-plotting modes and selects one output
  contract before loading branch guidance. `advise` recommends a chart and draws
  nothing. `journal-spec` is vector/compliance-first; `from-data` and
  `from-image` are matplotlib/300-DPI-PNG mimicry modes. The `from-data` display
  branch serves poster, slide, and README figures with no journal target.
- For numeric data figures, an explicit journal or thesis target selects
  `journal-spec`, even when a style or reference image is also present. If exact
  mimicry and journal compliance are both explicit, ask once which contract is
  authoritative.
- `academic-diagram-prompt` owns four modes (`construct`, `diagnose`, `revise`,
  `from-reference`) where mode selection precedes independent two-axis
  capability probing (Python CLI execution and native image generation).
  Editable `.drawio` / TikZ / SVG vector refinement stays with downstream vector
  tools.
- `idea-bib-review` applies **only** when the user already supplies both an
  argument and BibTeX; general multi-paper synthesis without both remains
  outside `academic-figure` and `academic-diagram-prompt`.
- Integration with `industrytslib` is call-only: use its visualization API,
  never modify that library from a skill.

## After structural changes

Deleting/adding resource folders or moving evals drifts the docs catalog. Run
`just docs-sync`, then `just ci` (which runs `docs-check`) must pass clean. A new
category also needs a label in `docs/scripts/sync_docs_catalog.py`
(`CATEGORY_LABELS_ZH` / `CATEGORY_LABELS_EN`) so the catalog shows a localized
title instead of the title-cased fallback.
