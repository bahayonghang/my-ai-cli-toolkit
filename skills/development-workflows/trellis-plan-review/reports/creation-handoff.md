# Creation Handoff

## 0.6.0

- Skill: `trellis-plan-review` (`0.6.0`, Production tier)
- Job to be done: Independently review a Trellis root task and its recursive current/archive children against live code, persist one combined report under `.trellis/reviews/<root-task-name>.md`, and emit one lint-validated copyable handoff prompt requiring independent analysis and verification of every `TPR-NN` before any plan edit.
- Local path: `skills/development-workflows/trellis-plan-review/` (local working-tree updates on `dev`; not committed or published).

## Reference skills studied (2026-12-06)

- `obra/superpowers@receiving-code-review` (`skills/receiving-code-review/SKILL.md`, MIT, `skills.sh` `260.9K` installs, GitHub `333,464` stars; `rating evidence unavailable`): learned verify-before-implementing discipline and technical pushback against inaccurate feedback; mapped to `references/handoff-prompt.md` and `references/revision-question-gate.md`.
- `tobihagemann/turbo@evaluate-findings` (`claude/skills/evaluate-findings/SKILL.md`, MIT, `skills.sh` `31` installs, GitHub `430` stars; `rating evidence unavailable`): learned full-context checks, divergence detection, separating finding validity from Route soundness, security-dismissal counter-evidence requirements, and pre-action verdict triage; mapped to the 5-state Review-the-Review Gate and `scripts/lint_plan_handoff.py`.
- `google-gemini/gemini-cli@pr-address-comments` (`.gemini/skills/pr-address-comments/SKILL.md`, Apache-2.0, `skills.sh` `1K` installs, GitHub `109,678` stars; `rating evidence unavailable`): learned checking live state for already-resolved/stale items before mutating; mapped to `Stale` adjudication and pre-edit hard stops.

## Absorbed and rejected

- `keep`: verify-before-implementing (`receiving-code-review`), drift/staleness checks before mutating (`pr-address-comments`), full-context verification and separating defect validity from proposed-fix validity (`evaluate-findings`).
- `adapt`: generalized into a 5-state Review-the-Review Gate (`Confirmed / Partially Confirmed / Rejected / Stale / Unverified`) tailored to Trellis planning artifacts, AC-clause traceability, and math/unit recomputations, feeding only verified-pass findings into the existing 3-class structured confirmation gate.
- `reject`: `.turbo/loops/` state machinery, mandatory Opus Devil's Advocate subagents, `checkout-snapshot.sh` shell scripts, conversational tone bans, and repo-specific PR fetchers.
- `invent`: zero-dependency `scripts/lint_plan_handoff.py` (supporting `--final-response` while preserving trailing gitignore notes), `tests/test_lint_plan_handoff.py`, and Production Qiaomu package metadata (`README.md`, `manifest.json`, `evals/trigger_cases.json`, `reports/`).

## Advantages and highlights

- `[design advantage]` Enforces independent analysis and verification of every `TPR-NN` before 3-class confirmation or planning-artifact writes, preventing false positives from corrupting valid plans or wasting user confirmation turns.
- `[validated advantage]` Verified locally via `node --test skills/development-workflows/trellis-plan-review/tests/*.mjs`, `python -m unittest discover -s skills/development-workflows/trellis-plan-review/tests -p "test_*.py" -v`, `validate_skill.py`, `export_skill_ir.py`, `trigger_eval.py`, and `just ci`.
- `[hypothesis]` Expected to lower false-positive plan churn in downstream revision sessions; live multi-provider behavioral compliance comparison and independent human blind review remain `missing evidence`.

## Verification and limits

- Package validation, trigger evaluation, Skill IR export, Node contract tests, Python linter tests, and `just ci` verified locally.
- `missing evidence`: live cross-client natural routing telemetry, live downstream LLM compliance comparison, and independent human blind review.
- Excluded actions: reviewer never edits planning artifacts or product code, never edits `.gitignore`, and never runs `task.py start / finish / archive`.
