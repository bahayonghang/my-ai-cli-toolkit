# Creation Handoff

## 1. Result

- Skill: `verification-skill` (`0.2.0`, Production tier)
- Job to be done: Generate or maintain zero-placeholder, cold-start project-local verification skills tailored to any repository, unifying behavioral user-path driving (`verify-<app>/` + `features/` map) and formal invariant verification (`verify-<area>-formal/` + `sync_commit` + mutation self-proof) with an on-demand drift maintenance loop.
- Local path: `skills/development-workflows/verification-skill/`. New packages target `.agents/skills/` and `.claude/skills/` by default. Explicit selections and optional project configuration use `scripts/skill_targets.py`; directory discovery is not a create policy. No installer change or publication.

## 2. Reference skills studied

- `cursor/plugins@create-verification-skill` & `maintain-verification-skill` (local `ref/repo/pstack/skills/`, MIT; as of `2026-12-21`: `skills.sh` `9.4K` / `7.5K` installs, SkillsMP `25,644` repo stars): entered as behavioral origin and popularity anchor; learned 5-dimension repo self-interview, 6 required `verify-<app>` sections, 4-H2 Feature Map contract, dry-run real-effect checks, post-cleanup evidence survival, PID-scoped cleanup, and live maintenance invariants; mapped to `SKILL.md`, `references/behavioral-track.md`, `references/feature-map-template.md`, and `references/maintenance-loop.md`.
- `cursor/plugins@create-formal-verification-skill` & `maintain-formal-verification-skill` (local `ref/repo/pstack/skills/`, MIT; as of `2026-12-21`: `skills.sh` `3.9K` / `3.7K` installs, SkillsMP `25,644` repo stars): entered as formal verification origin anchor; learned highest-risk target selection, question-driven minimal-cost tool picker (TLA+/SMT/Lean 4/PBT fallback), 7 quality invariants, `sync_commit` anchor, scratch-break mutation self-proof, and `in-sync/updated/bug/blocked` upkeep triage; mapped to `SKILL.md`, `references/formal-track.md`, and `references/maintenance-loop.md`.
- `affaan-m/ecc@verification-loop` (as of `2026-12-21`: `skills.sh` `15.6K` installs, SkillsMP `322,514` repo stars): entered as high-adoption adjacent boundary anchor; learned separating single-session check loops from generating persistent project-local verification skills; mapped to `SKILL.md` (`S0`) and `evals/trigger_cases.json`.
- `yeachan-heo/oh-my-claudecode@create-verification-skill` & `create-formal-verification-skill` (as of `2026-12-21`: `skills.sh` `146` installs on formal variant, SkillsMP `41,380` repo stars): entered as complementary evolution anchor; reinforced grounding generated commands strictly in executed repo runs; mapped to `SKILL.md` (`Authority Boundary`, `S4`) and `scripts/check_verification_skill.py`.

## 3. Absorbed and rejected

- Keep: 5-dimension repo self-interview, 6-section behavioral contract + 4-H2 Feature Map, dry-run observation, stand-in disclosure, post-cleanup evidence survival; formal risk triage, question-driven tool picker with real-code PBT fallback, 7 quality invariants, `sync_commit`, scratch-break mutation proof; maintenance outcome enums and edit-scope locks.
- Adapt: bilingual Chinese/English triggers and adaptive output; Windows + POSIX cross-platform driving and PID-tree cleanup recipes; host-neutral TLA+ counterexample/Mermaid reporting (`statechart` demoted to optional enhancement); absorbing `maintain-*` into on-demand `maintain` mode; replacing `disable-model-invocation` and `agents/openai.yaml` with standard frontmatter and `agents/interface.yaml`.
- Reject: cramming behavioral and formal instructions into a single bloated generated `SKILL.md`; committing any nested `SKILL.md` fixture/example inside subdirectories; dangling `/statechart` and `/maintain-*` hard dependencies; mutating product code or weakening assertions/properties to force green runs.
- Invent: "Generator-Unified, Output-Focused" dual-track triage (`behavioral` / `formal` / `hybrid` + `maintain`), unified Prove-or-Draft handoff gate, and zero-dependency static auditor `scripts/check_verification_skill.py` with `tests/test_verification_skill.py`.

## 4. Advantages and highlights

- `[design advantage]` Eliminates split entrypoints and dangling external dependencies (`/statechart`, `/maintain-*`), enforces root isolation, adds Windows/POSIX cleanup safety, and ships an executable static auditor for generated `verify-*` skills.
- `[validated advantage]` Disposable projects exercise dual-root creation, explicit replacement and additions, hybrid packages, drift detection, scoped maintenance and rollback after a simulated second-target failure. A tracked-directory layout is a fixture, not permission to write into `.github/skills/`.
- `[hypothesis]` Expected to cut friction when selecting between behavioral E2E harnesses and formal model checks while catching placeholder/cleanup defects before handoff; live multi-provider A/B benchmarks on target repos remain `missing evidence`.

## 5. Verification and limits

- `tests/test_verification_skill.py` and `tests/test_skill_targets.py`: 18 local unittest methods pass. The target tests copy the two Python helpers outside the repository and compare actual package contents.
- `trigger_eval.py`: `20/20` (`pass_rate: 1.0`, 10 should-trigger, 4 should-not-trigger, 6 near-neighbor, `0 FP`, `0 FN`).
- Two independent read-only agent walkthroughs recommended both default roots without a path question for the tracked GitHub / ignored universal layout and for an empty project under Cursor. These cover the recommendation only, not live discovery or generation against the user's repository.
- Local Qiaomu gate: 6 passed, 3 warnings (working tree, clean install, provider/human evidence), 0 blocked. Schema checks on `evals/evals.json` do not score agent output.
- `missing evidence`: `skills.sh`/`SkillsMP` user ratings (`rating evidence unavailable`), live cross-client discovery proof, multi-provider A/B output benchmarks, and blind human review (`reports/output-evidence.json` omitted rather than fabricated).
- Excluded actions: never mutates product code without explicit user request, never weakens assertions/properties, never kills processes by name, and never executes `git commit`, `git push`, or `publish_skill.py` without authorization.
