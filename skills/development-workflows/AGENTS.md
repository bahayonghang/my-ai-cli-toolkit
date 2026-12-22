# development-workflows — suite conventions

House standard for the skills in this directory: `bro`, `cross-review`, `design-atlas`,
`html-artifact`, `in-your-own-words`, `matt-implement-prompt`, `reframe`,
`rust-build-optimization`, `tickets-review`, `trellis-plan-review`, `verification-skill`.
These skills cover code review, ticket and Trellis plan review, implementation-prompt
compilation, design-system UI implementation, explanation, Rust build tuning, project-local
verification skill generation/maintenance, and artifact
generation. They drifted apart on script paths, eval schemas, and interface files; new or
edited skills here should match the conventions below so the suite does not drift again.

Root `AGENTS.md` and `../AGENTS.md` (the `skills/**` guidelines) still apply. This file
mirrors `../developer-tools-integrations/AGENTS.md` and `../git-github-collaboration/AGENTS.md`;
where they agree, those files are the older reference.

## Reference exemplars

- **`trellis-plan-review`** — exemplar for script/reference path resolution (`<skill-dir>`
  placeholder + the substitution note) and a `references/`-split, rules-driven workflow.
- **`tickets-review`** — exemplar for the eval schema (`evals/evals.json` using `assertions`)
  with near-neighbor routing negatives.
- Cross-category, `../git-github-collaboration/git-commit` remains the repo reference for
  the evals schema and `agents/interface.yaml`.

## Script path resolution

- Refer to the skill's own directory as `` `<skill-dir>` `` and instruct the agent to
  substitute the literal path announced when the skill loads. Add a one-line note where
  paths/commands first appear (see the blockquote in `trellis-plan-review`).
- **Do not** use a bare `$SKILL_DIR` — it is not set at runtime and expands to a broken
  path. Do **not** use a cwd-relative path like `python scripts/foo.py`; the working
  directory is normally the repo root, not the skill directory.
  (`${CLAUDE_SKILL_DIR}` is a Claude-Code-only load-time token; the literal-substitution
  pattern above is portable and is what this suite uses.)
- Bundled scripts self-locate via `Path(__file__)`, so only the script _path_ must
  resolve. Keep a Windows-friendly interpreter fallback (`python` / `py -3`); do not
  assume a single interpreter name.
- Several skills ship scripts (`bro`, `cross-review`, `html-artifact`, `reframe`, `trellis-plan-review`, `verification-skill`).
  A chat-only skill may omit scripts. Every first-party skill still has at least one test collected by `just node-test` or `just python-test`.

## `allowed-tools`

- Declare it as a comma-separated string, not a YAML sequence, so external skill-review
  tools can validate it (also required by `../AGENTS.md`). Exemplars: `rust-build-optimization`
  (`Read, Write, Edit, Glob, Grep, Bash`), `html-artifact` (`Read, Write, Edit, Bash`).
- Declare exactly the real Claude Code tools the skill uses — no invalid tokens (`python`
  is not a tool; use `Bash(python *)`), no missing tools a step needs, no unused
  over-declarations.
- Advisory skills that only produce chat output may omit `allowed-tools` entirely;
  do not add file-writing tools to a skill whose hard gate is
  "do not write code or modify files".

## Evals

- One format and location: `evals/evals.json` using the git-commit schema
  (`{ skill_name, evals: [ { id, prompt, expected_output, files, assertions[] } ] }`).
  Use the key **`assertions`**, not `expectations`, and do not add stray per-item keys
  such as `name` (the `id` is the stable identifier). `tickets-review` is the in-suite
  exemplar.
- Keep prompts in their natural language (中文/English as written); write
  `expected_output` and `assertions` in English.
- Include at least two near-neighbor **routing-negative** cases asserting the request
  should route elsewhere (e.g. `cross-review` → `tickets-review` for a spec/ticket audit;
  `trellis-plan-review` → `cross-review` for a code-diff review, not a planning-artifact review).
- `just evals-check` checks this schema only. Model scoring is not in CI.
  `scripts/check_skill_frontmatter.py` still validates only SKILL.md frontmatter.

## Interface contract

- Optional. If present, ship one **neutral** `agents/interface.yaml` — never a
  platform-named `openai.yaml`, and never both. Required fields: `display_name`,
  `short_description`, `default_prompt`. Richer `compatibility` / `trust` / `degradation`
  blocks are allowed but optional.
- Skill instruction text should be host-neutral. Do not hardcode a specific runner (e.g.
  "Codex") as the acting agent in a skill that installs for any agent; say "the agent",
  "the model", or address the reader as "you". `cross-review` may name each external
  reviewer CLI (Codex, Claude Code, …) because the user names that reviewer in the trigger.

## Self-containment

- A first-party skill must not hard-depend on a skill that does not ship in this repo.
  Routing to in-repo skills by name is fine (`cross-review`, `tickets-review`,
  `git-commit`). For capabilities with
  no in-repo skill, use generic phrasing ("a planning workflow", "your environment's
  testing workflow", "if available"). Naming a non-bundled skill is
  acceptable only as an explicit, lowest-priority fallback rubric, never as a hard route
  ("stop and invoke X first"). Do not hard-depend on, or unconditionally route to, an
  external or deleted skill.
- When a skill is removed, grep the suite for references to it and repoint or genericize
  them in the same change.

## Code review ownership

`cross-review` owns code review in this suite: review of uncommitted changes, the whole
repository, a commit, a branch baseline or a GitHub PR, with paired Markdown and offline HTML reports.

- A review request that names no reviewer goes to `cross-review` as an internal review by the
  current agent; it calls no external CLI.
- A named reviewer (GPT / Codex, Claude Code, Grok Build, Antigravity / agy, Pi, OMP,
  OpenCode, Droid) runs that local CLI through `cross-review`. A brand name that could mean
  several CLIs is asked about, not guessed. External CLIs are optional and never called
  without being named.
- A cross review (交叉评审) is a `cross-review` panel on one frozen evidence pack; without a
  named external reviewer it lists the installed backends and asks first.
- Model and effort requests travel in the `cross-review` roster. Backend facts (isolation
  gaps, defaults and their sources, evidence levels) live in the backend records under
  `cross-review/scripts/backends/`; docs pages render them, so do not copy them by hand.

Neighbour boundaries:

| Request | Owner |
| --- | --- |
| Ticket and spec audits | `tickets-review` |
| Trellis planning artifacts | `trellis-plan-review` |
| Fresh-session implementation prompts | `matt-implement-prompt` |
| PR creation, merge, release, PR comments | `../git-github-collaboration/gh-pr-release` |
| Commits | `../git-github-collaboration/git-commit` |
| PR descriptions, applying fixes | the user's writing or implementation workflow, outside `cross-review` |
| Standards + Spec conformance review against the originating issue | a separate Standards + Spec review workflow, if available; `cross-review` does not hard-depend on it |

The always-loaded boundary list is the `cross-review` description; keep this table and that
description in step.

## Frontmatter

- Required top-level keys (enforced by `scripts/check_skill_frontmatter.py`): `name`, `description`,
  `category` (`development-workflows`), `tags`, `version`. Optional but encouraged:
  `allowed-tools`, `argument-hint` for skills that take an argument.
- `description` is the always-loaded routing contract: ≤1024 chars, **no angle brackets**,
  written as "use when the user …" triggers with explicit non-triggers.
- `version` numbers reflect real maturity; do not homogenize them. Leave `version`
  unquoted.
- Governance metadata (`owner`, review cadence) is optional; if added, nest it under a
  `metadata:` block — top-level unknown keys trigger a `check_skill_frontmatter.py` warning.

## After structural changes

Adding/removing `evals/`, scripts, or `agents/` interface files, or renaming interface
files, can drift the docs catalog. Run `just docs-sync`, then `just ci` (which runs
`docs-check`, `skills-check`, `python-check`, `python-test`, `install-projects-test`,
`node-test`, `evals-check`, and `git diff --check`) must pass clean.
