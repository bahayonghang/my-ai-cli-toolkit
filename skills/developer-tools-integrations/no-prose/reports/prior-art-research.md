# Prior-Art Research

- Researched at: 2026-12-21
- Queries: `"no-prose"`, `"audit AGENTS.md"`
- Catalogs: `skills.sh` (via `npx.cmd --yes skills find`), `SkillsMP` (via `research_prior_art.py --skip-skills-sh`), plus local source inspection of `ref/repo/pstack/skills/{no-prose,principle-encode-lessons-in-structure,poteto-mode/playbooks/eval.md}` and in-repo `skills/developer-tools-integrations/codex-context-improver`
- Rating evidence: `rating evidence unavailable` (`skills.sh` exposes install telemetry only; `SkillsMP` exposes GitHub repository stars only; metrics kept strictly separate and never summed)

> Deduplication note: `cursor/plugins@no-prose`, `backnotprop/pstack@no-prose`, `michael-denyer/pstack-claude@no-prose`, and mirror forks (`posaune0423/pstack-orca`, `chhoumann/t3-pstack`, `karanmrn/kstack`, etc.) belong to the same `pstack` origin family (MIT) and were deduplicated rather than double-counted.

| Candidate | Relevance | skills.sh installs | SkillsMP repo stars | Quality/trust evidence | Adopt | Reject | License |
|---|---|---:|---:|---|---|---|---|
| `cursor/plugins@no-prose` & `backnotprop/pstack@no-prose` (deduplicated `pstack` family) | Origin & popularity anchor | `5.5K` (`backnotprop/pstack`) | `25,644` (`cursor/plugins`) / `7,918` (`backnotprop/pstack`) | Full local `SKILL.md` + referenced `principle-encode-lessons-in-structure` and `poteto-mode/playbooks/eval.md` inspected | Per-claim three-way classification, byte-size before/after tracking, fail-first structural encoding with zero duplicate prose, guardrail preservation, anti-ceremony early stop, blinded three-arm (A/B/C) ablation, raw transcript audit, failure-to-check encoding | Hard dependencies on `principle-encode-lessons-in-structure`, `poteto-mode`, and `arena`; hardcoded model name `claude-opus-5-5-medium-fast`; top-level `disable-model-invocation: true`; platform-named `agents/openai.yaml` | MIT |
| `richardbray/skills@prune-context-file` & `gannonh/skills@agents-md-improver` | Adjacent context-pruning anchors | `24` / `14` | N/A | Inspected catalog metadata & descriptions | Reinforced keeping root files lean and task-specific instructions out of always-on context | Ad-hoc manual trimming without fail-first structural encoding or preregistered blinded ablation | Open source |
| `bahayonghang/my-claude-code-settings@codex-context-improver` (first-party in-repo) | In-repo neighbor boundary anchor (`2.0.0`) | N/A (first-party) | N/A | Full local `SKILL.md` inspected | Read-only-audit-before-edit discipline, managed-fence preservation, clear sibling routing boundary (`codex-context-improver` for Codex conflict/map repair vs `no-prose` for host-agnostic structural encoding & ablation pruning) | Conflating Codex-specific `code_map.md` authoring with cross-host prose-to-code replacement | MIT |

## Original contribution

1. Ports `no-prose` into a 100% self-contained, repository-compliant **Production** skill (`skills/developer-tools-integrations/no-prose/`), completely removing hard dependencies on external `pstack` skills (`principle-encode-lessons-in-structure`, `poteto-mode`, `arena`) and removing hardcoded model identifiers (`claude-opus-5-5-medium-fast`).
2. Introduces a **Three-Mode Progressive Permission Model** (`audit-only` default read-only / `enforce` authorized code-first replacement / `ablate` blinded three-arm pruning), explicit external managed-fence protection (`TRELLIS:START`, `antigravity-agent-rules:begin`), and an **Honest Ablation Degradation Contract** (refusing to fabricate A/B/C scores when multi-arm isolation or cross-vendor judges are unavailable, outputting a preregistered protocol pack with `missing evidence` instead).
3. Practices `no-prose`'s own philosophy via a zero-dependency deterministic Python helper (`scripts/audit_prose_inventory.py`) with two subcommands (`inventory` for exact byte/line/fence tracking and `--compare-baseline` before/after deltas; `check-blinding` to automatically catch forbidden blinding meta-words, chain-eliciting cues, and git SHA/branch/arm leaks) backed by `tests/test_no_prose.py`.

## What we learned from each candidate

- `cursor/plugins@no-prose` & `backnotprop/pstack@no-prose`: per-claim 3-way classification, fail-first structural replacement, guardrail preservation, anti-ceremony early stop, blinded A/B/C ablation, and transcript-based adherence audit -> mapped to `SKILL.md` (`S1`–`S4`) and `references/audit-contract.md`.
- `cursor/plugins@principle-encode-lessons-in-structure`: structural fix over prose corollary ("the instruction is the symptom") -> internalized into `references/structural-encoding-rules.md`.
- `cursor/plugins@poteto-mode` (eval playbook): blinding forbidden words, organic prompts, no chain-eliciting cues, swapped A/B order, verbosity-bias check, and transcript-over-self-report hygiene -> distilled and host-neutralized in `references/blinded-ablation-playbook.md` and `scripts/audit_prose_inventory.py check-blinding`.
- `codex-context-improver`: report-before-edit authority boundary, managed-fence awareness, and sharp in-category neighbor routing -> mapped to `SKILL.md` (`Authority Boundary`, `S0`) and `references/audit-contract.md`.

## Created skill advantages

- `design advantage`: completely self-contained (zero dangling `pstack` dependencies or hardcoded model names), defaults safely to read-only `audit-only`, protects managed fences and unencoded guardrails, degrades honestly without fabricating ablation scores, and enforces byte accounting and blinding hygiene via deterministic scripts.
- `validated advantage`: validated locally by `tests/test_no_prose.py`, `validate_skill.py`, `trigger_eval.py`, `release_check.py --phase local --run-tests`, and full `just ci`.
- `hypothesis`: expected to reduce context bloat and prevent blinding leaks in multi-agent ablation runs across bilingual repositories; live multi-provider A/B ablation benchmarks remain `missing evidence`.

## Missing evidence

- No `skills.sh` or SkillsMP user ratings/reviews (`rating evidence unavailable`).
- No live multi-provider A/B/C ablation benchmark or blind human review pack yet (`reports/output-evidence.json` omitted rather than fabricated).
- No live cross-client new-session discovery proof across external agent harnesses (`missing evidence`).
