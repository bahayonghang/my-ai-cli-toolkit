# Prior-Art Research

- Researched at: `2026-12-06`
- Queries: `"receiving code review"`, `"review feedback verification"`, `"address pr comments"` (`skills.sh` via `npx.cmd --yes skills find`), `"receiving code review"`, `"verify code review findings"` (`SkillsMP` via `search_skillsmp.py`), plus direct read-only GitHub `SKILL.md` inspection of shortlisted candidates.
- Rating evidence: `rating evidence unavailable` (`skills.sh` exposes install telemetry only; `SkillsMP` exposes GitHub repository stars only).

| Candidate | Relevance | skills.sh installs | SkillsMP repo stars | Quality/trust evidence | Adopt | Reject | License |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| `obra/superpowers@receiving-code-review` | Popularity anchor for verifying review feedback before applying changes | `260.9K` | GitHub `333,464` stars | Active repo (`pushed_at: 2026-11-28`); inspected `skills/receiving-code-review/SKILL.md` directly | Verify-before-implementing discipline, technical rigor over blind compliance, YAGNI and compatibility checks | Conversational tone bans ("never say thanks") and GitHub inline thread reply workflow | MIT |
| `tobihagemann/turbo@evaluate-findings` | Complementary specialist for adversarial finding triage | `31` | GitHub `430` stars | Active repo (`pushed_at: 2026-12-05`); inspected `claude/skills/evaluate-findings/SKILL.md` directly | Read full surrounding context and check drift first; separate finding validity from proposed-fix soundness; consensus != proof; concrete counter-evidence required before rejecting security/fail-open findings; explicit pre-action verdicts | `.turbo/loops/` backlog state machinery, mandatory Opus Devil's Advocate subagent spawn, and `checkout-snapshot.sh` shell scripts | MIT |
| `google-gemini/gemini-cli@pr-address-comments` | Trust anchor for drift-aware feedback triage | `1K` | GitHub `109,678` stars | Official CLI repo (`pushed_at: 2026-12-06`); inspected `.gemini/skills/pr-address-comments/SKILL.md` directly | Check live diff/commits to separate already-resolved items from open ones; forbid automatic edits before triage | Repo-specific `scripts/fetch-pr-info.js` and manual user confirmation on every trivial verified fix | Apache-2.0 |

## Original contribution

1. Generalized the **Review-the-Review Gate** (5-state adjudication: `Confirmed / Partially Confirmed / Rejected / Stale / Unverified`, with verify-pass-only admission before 3-class confirmation and planning edits) into `trellis-plan-review`'s bilingual handoff templates (`references/handoff-prompt.md`) and `references/revision-question-gate.md`, tailored to Trellis planning artifacts (`prd.md`, `design.md`, `implement.md`, `*.jsonl`, `task.json`), AC-clause traceability, and arithmetic/unit recomputations.
2. Added zero-dependency `scripts/lint_plan_handoff.py` to deterministically enforce the verify-before-modify gate, false-positive rejection guardrail, single top-level `text` handoff fence (preserving trailing gitignore notes), structured confirmation gate, and no-code-edit / no-`task.py start` boundaries.

## What we learned from each candidate

- `obra/superpowers@receiving-code-review`: verify against codebase reality before applying review feedback -> mapped to `references/handoff-prompt.md` and `references/revision-question-gate.md`.
- `tobihagemann/turbo@evaluate-findings`: full-context checks, divergence detection, separating finding validity from Route soundness, security-dismissal evidence bar, and explicit verdict triage -> mapped to the 5-state Review-the-Review Gate in `references/handoff-prompt.md` and enforced via `scripts/lint_plan_handoff.py`.
- `google-gemini/gemini-cli@pr-address-comments`: checking live state to distinguish stale/resolved findings before mutating -> mapped to `Stale` adjudication and pre-edit hard stops.

## Created skill advantages

- `[design advantage]` Protects accurate Trellis planning artifacts from blind edits caused by inaccurate, miscalculated, or stale review findings while keeping the persisted review report unmodified as historical evidence.
- `[validated advantage]` Verified locally via `tests/tree-review-contract.test.mjs`, `tests/test_lint_plan_handoff.py`, `validate_skill.py`, `export_skill_ir.py`, `trigger_eval.py`, and full repository `just ci`.
- `[hypothesis]` Expected to reduce false-positive churn during downstream Trellis plan revisions; live downstream LLM compliance comparison and independent human blind review remain `missing evidence`.

## Missing evidence

- No `skills.sh` or SkillsMP user ratings/reviews (`rating evidence unavailable`).
- No live multi-provider downstream compliance A/B benchmark or independent human blind review (`missing evidence`).
