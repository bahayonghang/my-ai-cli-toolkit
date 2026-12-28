<!-- TRELLIS:START -->
# mini-trellis

This project uses mini-trellis as a memory layer. Working knowledge lives under `.trellis/`:

- `.trellis/spec/` — durable contracts (short markdown; read `index.md` first)
- `.trellis/research/` — cross-task research by recurring question (`<topic>.md`; `README.md` is not a topic)
- `.trellis/workspace/` — per-developer journals

Save project knowledge with `/mini-trellis:remember` (Claude/OpenCode), `/mini-trellis-remember` (Pi/OMP/Kiro/Antigravity/Droid/Trae), `$mini-trellis-remember` (Codex/ZCode), or the `mini-trellis-remember` skill (Cursor and DeepSeek Harness). Before proposing a design, changing existing behavior, or answering how this project does something, use the relevant project knowledge. If the current context is insufficient, check `.trellis/index.md` and open the entries that apply. Use `mini-trellis mem recall` when project documents may fill the remaining gap, or `--source history` for original dialogue. If evidence is still insufficient, try one query rewrite grounded in a project term. Stop when the evidence suffices, and skip lookup for unrelated work. Promote lasting boundaries into spec with `mini-trellis-update-spec`.

When the user confirms or corrects a project rule, save it through remember even without an explicit “remember” request, unless they ask not to save. An agreed future policy is recorded as agreed, not implemented. Save findings with evidence that another task can use for a specific decision. Questions, reviews, ordinary edits and unconfirmed proposals need no new record. New installs write notes without an automatic git commit; use `mini-trellis doctor` to check host wiring and `mini-trellis refresh --dry-run` before refreshing assets.

Keep one current rule in the document that already owns it. Preserve conditions with their rules: “when X, do not Y” must not become “never Y.” Unconfirmed scope, exceptions, and implementation choices stay open or are labeled as inference, not added to the contract.

For a confirmed update, use remember to edit the existing topic, verify the saved section once and finish. A journal entry is optional, including in older installations whose stock mini-memory guide required one. For the same event and outcome, link to the original entry as written. For a separate entry requested by the user or a new milestone worth dating, record it and check the entry/index row. Keep status, tests and next steps in the existing plan or report. Complete these authorized steps in the same turn without asking again between writes. Reuse returned file contents while unchanged instead of repeating reads. Journal-only success is not topic success; report partial writes accurately. New notes follow the requested or discussion language; updates preserve the document language.

For a memory-only update, reply with one short sentence linking the actual files updated; expand for conflicts or partial writes. In a development task, include the links briefly with the requested result. Update affected README/docs/spec/research descriptions, including stale implementation status, in the same turn as the code. This maintenance needs no separate remember request or new journal entry.

When recall excerpts already answer the question with source and qualifiers, cite them and stop. Expand only missing context; do not repeat a lookup or fall back to dialogue-only `search` merely to reconfirm sufficient evidence.

Use project knowledge or supply Markdown/text exports when working with earlier ZCode, Kiro, or OMP conversations. To organize selected past sessions or supplied exports into project knowledge, use `mini-trellis-session-insight`, update existing documents, and preserve sources.

mini-trellis does not create or drive tasks.

Managed by mini-trellis. Edits outside this block are preserved.
<!-- TRELLIS:END -->

# Repository Guidelines

This `AGENTS.md` governs the repository root and all descendants unless a deeper `AGENTS.md` narrows the scope. Before broad search or repo-wide grep, read `./code_map.md` and use its routing/search anchors to choose targeted files.

Shared rules in this file are host-agnostic. Native instruction roots, skill discovery, hooks or extensions, delegation, and permission or sandbox facts live in [`docs/harnesses.md`](docs/harnesses.md) ([English](docs/en/harnesses.md)). Do not copy host-specific load rules into this file.

## Project Structure & Module Organization
This repository organizes content at the repo root. Installable skills live under `skills/<category>/<skill-name>/`. Platform-scoped source assets live under `platforms/<platform>/` only when that platform has them. In this repo: `platforms/antigravity/commands/`; `platforms/claude/agents/` and `platforms/claude/hooks/`; `platforms/codex/agents/` (no Codex `prompts/` directory). Shared behavioral rule files live in root `rules/`. Host placement for Claude Code and OMP, and Codex global `AGENTS.md` `@` references, are documented in [`docs/rules.md`](docs/rules.md) ([English](docs/en/rules.md)); do not copy those load paths into this file. Shared validation scripts live in `scripts/`. Keep navigation/search detail in `code_map.md`, not in this file. Check scoped guidance files such as `platforms/codex/AGENTS.md` and `platforms/claude/AGENTS.md` before editing a nested area that provides its own instructions.

## Build, Test, and Development Commands
Use `just` from the repository root:

- `just ci` — full local CI: `docs-check`, `skills-check`, `python-check`, `python-test`, `install-projects-test`, `node-test`, `evals-check`, then `git diff --check`.
- `just lint` — `skills-check` + `python-check`.
- `just skills-check` — runs `scripts/check_skill_frontmatter.py` over `skills/`.
- `just python-check` — byte-compiles every `*.py` under `skills/`, `platforms/`, and `scripts/` (skips `scaffolds`).
- `just python-test` — stdlib unittest discovered under `platforms/claude/hooks/tests`, `skills/**/tests`, and `scripts/tests`.
- `just evals-check` — schema check for each first-party `evals/evals.json`. It does not score evals with a model.
- `just install-projects` — live-links selected first-party skills into the current project (default `.agents/skills`). Extra agent destinations are linked only when that agent root already exists. Destination maps are a repo contract, not new-session discovery proof.
- `just install-projects-test` — runs `scripts/tests/test_install_projects.py`.
- `just node-test` — discovers and runs Node skill tests under `skills/**/tests/*.mjs`.

The third-party `npx skills add` CLI installs from GitHub into client skill directories. `just install-projects` is the local live-link installer. They are different tools.

## Coding Style & Naming Conventions
Follow existing language conventions instead of introducing local variants. Markdown should stay concise; use kebab-case for content directory names and skill slugs. Python scripts under `skills/`, `platforms/`, and `scripts/` must remain byte-compilable (`just python-check`). Node skill scripts target plain Node >= 20 and live alongside their `tests/*.mjs`. Keep `SKILL.md` frontmatter in the documented top-level form: `name`, `description`, `category`, `tags`, `version`.

## Testing Guidelines
Prefer targeted checks while iterating: `just skills-check` for metadata changes, `just node-test` for Node skill changes, `just python-check` for Python compile, and `just python-test` for stdlib unittest. Run `just ci` once from the repository root before finishing or opening a PR. When adding or changing a Node skill, add or update a matching test file in its `tests/` directory.

## Safety and Generated Paths
Do not edit generated, dependency, runtime, or local-only state by hand unless the task is explicitly about recovery for that path. Common skip paths include `.git/`, `.omx/`, `.claude/`, `.agents/`, `.codex/`, `.grok/`, `.kimi-code/`, `.omp/`, `.antigravitycli/`, `ref/`, `.planning/`, `.plannings/`, `docs/node_modules/`, `docs/.vitepress/cache/`, `docs/.vitepress/dist/`, and `__pycache__/`. When changing public skill metadata or platform catalog content, run `just docs-sync` or `just docs-check` so generated docs stay aligned.

## Codex Workflow Notes
Project-local Codex activation files may live under `.codex/`, but that directory is ignored and should stay local unless the repository policy changes. The source-of-truth Codex agent templates live under `platforms/codex/agents/`; keep reusable templates free of stale hardcoded model names unless a task explicitly requires a pinned model.

## Commit & Pull Request Guidelines
Use Conventional Commits with an optional scope and emoji, for example `feat(skills): ✨ add drawio skill` or `chore(platforms): 🧹 prune dead command source`. Keep subjects imperative and scoped. Run `just ci` before committing and fix any failures. Pull requests should summarize the change, list the verification commands used (typically `just ci`), and link related issues; include screenshots only when a skill or platform asset has a visible artifact worth showing.

## Agent skills

### Product UI

When design-atlas is available, read its SKILL.md before answering product UI questions, including read-only diagnosis of pointer and keyboard behavior, control feedback, or live content and cancellation. For diagnosis, inspect the relevant component and problem guide without editing files.

Choose by the requested deliverable. Skip design-atlas entirely for slides, decks, prose, video, exact copies or backend-only changes, even if a style or interface is mentioned. An editor's own UI is in scope.

### Issue tracker

Issues live in GitHub Issues for `bahayonghang/my-ai-cli-toolkit`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default role names: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

single-context. See `docs/agents/domain.md`.
