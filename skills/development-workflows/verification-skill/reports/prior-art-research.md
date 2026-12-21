# Prior-Art Research

- Researched at: 2026-12-21
- Queries: `"verification skill"`, `"create-verification-skill"`, `"formal verification"`
- Catalogs: `skills.sh` (via `npx.cmd --yes skills find`), `SkillsMP` (via `research_prior_art.py --skip-skills-sh`), plus local source inspection of `ref/repo/pstack/skills/{create-verification-skill,create-formal-verification-skill,maintain-verification-skill,maintain-formal-verification-skill,statechart}`
- Rating evidence: `rating evidence unavailable` (`skills.sh` exposes install telemetry only; `SkillsMP` exposes GitHub repository stars only; metrics kept strictly separate and never summed)

> Deduplication note: `cursor/plugins@create-verification-skill`, `cursor/plugins@create-formal-verification-skill`, `cursor/plugins@maintain-verification-skill`, `cursor/plugins@maintain-formal-verification-skill`, and local `ref/repo/pstack/skills/*` belong to the same `pstack` origin family (MIT). Forks/mirrors (`e2e-inc/e2e`, `q-qp-p/pstack`, `karanmrn/kstack`, etc.) were deduplicated rather than double-counted.

| Candidate | Relevance | skills.sh installs | SkillsMP repo stars | Quality/trust evidence | Adopt | Reject | License |
|---|---|---:|---:|---|---|---|---|
| `cursor/plugins@create-verification-skill` & `maintain-verification-skill` (`pstack` family) | Origin & behavioral popularity anchor | `9.4K` / `7.5K` | `25,644` | Active upstream + full local `SKILL.md` and `references/feature-map-example/` inspected | 5-dimension repo self-interview, 6 required sections (`Launch`/`Doctor`/`Drive`/`Evidence`/`Cleanup`/`Helpers`), 4-H2 Feature Map contract, dry-run real-effect check, post-cleanup evidence survival, PID-safe cleanup, upkeep outcomes (`clean`/`changed`/`blocked`) | Top-level `disable-model-invocation: true` (triggers repo warning), platform-named `agents/openai.yaml`, dangling `/maintain-verification-skill` external pointer, POSIX-only `tmux` assumption | MIT |
| `cursor/plugins@create-formal-verification-skill` & `maintain-formal-verification-skill` (`pstack` family) | Origin & formal verification anchor | `3.9K` / `3.7K` | `25,644` | Active upstream + full local `SKILL.md` inspected | Highest-risk target selection, question-driven minimal-cost tool selection (TLA+/SMT/Lean 4/PBT fallback), 7 quality invariants, `sync_commit` anchor, scratch-break mutation self-proof, upkeep outcomes (`in-sync`/`updated`/`bug`/`blocked`) | Hard dependency on external `/statechart` and `/maintain-formal-verification-skill`, top-level `disable-model-invocation: true`, platform-named `agents/openai.yaml` | MIT |
| `affaan-m/ecc@verification-loop` | High-adoption adjacent verification boundary anchor | `15.6K` | `322,514` | Inspected catalog metadata & description | Clear boundary separating one-off build/lint/test verification loops from generating persistent, cold-start project-local verification skills | Treating a generic single-session check loop as a substitute for repo-specific user-path driving or formal model checking | Open source |
| `yeachan-heo/oh-my-claudecode@create-verification-skill` & `create-formal-verification-skill` | Complementary evolution anchor | `146` (formal) | `41,380` | Inspected catalog metadata | Emphasizing grounding generated verify skills directly in executed repository commands | Separate unmerged entrypoints and missing deterministic post-generation static auditor | Open source |

## Original contribution

1. Unifies `create-verification-skill` and `create-formal-verification-skill` into one repository-compliant **Production** meta-generator (`skills/development-workflows/verification-skill/`) using the **"Generator-Unified, Output-Focused"** principle: a single codebase triage selects `behavioral`, `formal`, or `hybrid`, while generated local skills remain strictly focused (`verify-<app>/` vs `verify-<area>-formal/`).
2. Eliminates all dangling `pstack` external dependencies: replaces the hard `/statechart` requirement with a host-neutral TLA+ counterexample & Mermaid reporting contract (`statechart` demoted to optional enhancement) and absorbs `maintain-verification-skill` / `maintain-formal-verification-skill` into an on-demand `maintain` mode (`references/maintenance-loop.md`).
3. Adds Windows + POSIX cross-platform guidance (explicit PID-tree cleanup, fallback when `tmux` is unavailable) and bilingual Chinese/English triggers and output support, fully aligned with the repository frontmatter schema and VitePress docs catalog.
4. Ships a zero-dependency deterministic static auditor (`scripts/check_verification_skill.py`) and stdlib `unittest` suite (`tests/test_verification_skill.py`) validating generated behavioral and formal verification skills for frontmatter, zero placeholders, process-name kill prohibition, Feature Map 4-H2/index integrity, `sync_commit` SHA anchors, bounds, mutation self-proof, and root isolation.

## What we learned from each candidate

- `cursor/plugins@create-verification-skill` & `maintain-verification-skill`: 5-dimension repo interview, 6-section `verify-<app>` structure, 4-H2 Feature Map contract, post-cleanup evidence survival, and live maintenance invariants -> mapped to `SKILL.md`, `references/behavioral-track.md`, `references/feature-map-template.md`, and `references/maintenance-loop.md`.
- `cursor/plugins@create-formal-verification-skill` & `maintain-formal-verification-skill`: question-driven tool picker, 7 quality invariants, scratch-break mutation self-proof, and `sync_commit` drift triage -> mapped to `SKILL.md`, `references/formal-track.md`, and `references/maintenance-loop.md`.
- `affaan-m/ecc@verification-loop`: sharp trigger boundary excluding one-off test/lint loops -> mapped to `SKILL.md` (`S0`) and `evals/trigger_cases.json`.
- `yeachan-heo/oh-my-claudecode@create-verification-skill`: grounding every generated command in real executed repo checks -> mapped to `SKILL.md` (`Authority Boundary`, `S4`) and `scripts/check_verification_skill.py`.

## Created skill advantages

- `design advantage`: eliminates split entrypoints and dangling external dependencies (`/statechart`, `/maintain-*`), enforces root isolation (no nested `SKILL.md`), adds Windows/POSIX cross-platform cleanup safety, and ships an executable static auditor for generated `verify-*` skills.
- `validated advantage`: validated locally by `scripts/check_verification_skill.py`, `tests/test_verification_skill.py`, `validate_skill.py`, `trigger_eval.py`, `release_check.py --phase local`, and full `just ci`.
- `hypothesis`: expected to reduce friction when choosing between behavioral E2E harnesses and formal verification while catching placeholder/cleanup defects before handoff; live multi-provider A/B benchmarks across real target repositories remain `missing evidence`.

## Missing evidence

- No `skills.sh` or SkillsMP user ratings/reviews (`rating evidence unavailable`).
- No live multi-provider behavioral A/B benchmark or blind human review pack yet (`reports/output-evidence.json` omitted rather than fabricated).
- No live cross-client new-session discovery proof across external agent harnesses (`missing evidence`).
