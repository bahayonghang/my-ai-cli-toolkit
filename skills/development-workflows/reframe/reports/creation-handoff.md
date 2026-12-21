# Creation Handoff

## 1. Result

- Skill: `reframe` (`0.1.0`, Production tier)
- Job to be done: Teach the expert vocabulary for what the user is building from their raw files and description, borrow isomorphic terms from 2 to 3 neighboring fields with explicit analogy-break boundaries, surface omitted concerns, and rewrite their description with the new terms before hard-stopping read-only.
- Local path: `skills/development-workflows/reframe/` (uncommitted working-tree additions on `dev`; not committed, pushed, or published).

## 2. Reference skills studied

- `cursor/plugins@reframe` & `backnotprop/pstack@reframe` ([GitHub upstream](https://github.com/cursor/plugins/tree/main/pstack/skills/reframe), [mirror](https://github.com/backnotprop/pstack/tree/main/skills/reframe), local `ref/repo/pstack/skills/reframe/SKILL.md`, MIT, deduplicated `pstack` family; as of `2026-12-21`: `skills.sh` `8.5K` installs on mirror / `2K` on upstream, GitHub `26,825` / `8,629` stars): entered as popularity and origin anchor; learned raw-file grounding, disambiguate-first with discriminating signs, 8–12 build-impact ranked terms, 2–3 neighboring fields with analogy breaks, omissions, rewritten description, and verify-or-cut link discipline; mapped to `SKILL.md` (`S1`–`S4`) and `references/reframing-contract.md` Sections 1–4.
- `Yeachan-Heo/oh-my-claudecode@reframe` ([GitHub](https://github.com/Yeachan-Heo/oh-my-claudecode/blob/main/skills/reframe/SKILL.md), as of `2026-12-21`: `skills.sh` `60` installs, SkillsMP `41,380` / GitHub `41,411` repo stars): entered as complementary evolution anchor; learned explicit 5-step sequencing, crisp `No padding` drop criterion ("a term that would not change what gets built is dropped, not diluted"), and `"name this"` natural trigger wording; mapped to `SKILL.md` (`Authority Boundary`, `Workflow`) and `evals/trigger_cases.json`.
- `mattpocock/skills@domain-modeling` ([GitHub](https://github.com/mattpocock/skills/tree/main/skills/engineering/domain-modeling), local `.agents/skills/domain-modeling/SKILL.md`, MIT, as of `2026-12-21`: `skills.sh` `1.1M` installs, SkillsMP `349,467` / GitHub `354,332` repo stars): entered as high-adoption adjacent terminology anchor; learned grounding vague terminology against code while drawing a strict read-only boundary that keeps persistent `GLOSSARY.md` / `ADR` mutations out of `reframe`; mapped to `SKILL.md` (`Authority Boundary`, `S0`, `S1`) and `references/reframing-contract.md` Section 6.
- `deanpeters/product-manager-skills@problem-framing-canvas` ([GitHub](https://github.com/deanpeters/product-manager-skills/blob/main/skills/problem-framing-canvas/SKILL.md), as of `2026-12-21`: `skills.sh` `2.9K` installs): entered as problem-framing boundary anchor; learned keeping `reframe` single-shot and code-grounded rather than a 30–45 minute multi-round PM workshop canvas; mapped to `SKILL.md` (`S0`) and `evals/trigger_cases.json`.

## 3. Absorbed and rejected

- Keep: raw files/code grounding, disambiguate-first (2–3 candidate problems + discriminating signs), 8–12 build-impact ranked expert terms with 4 elements each, 2–3 neighboring fields with explicit analogy breaks, omitted concerns, rewritten description, verify-or-cut link discipline, and `No padding`.
- Adapt: bilingual Chinese/English triggers and adaptive output with dual-label terminology (`English Term / 中文通行译名`); moving `disable-model-invocation: true` host preferences into `agents/interface.yaml` and `references/reframing-contract.md` to satisfy the repository frontmatter allowlist; keeping near-neighbor routing self-contained to in-repo skills (`in-your-own-words`, `laoyeye`, `renhua`, `cross-review`, `tickets-review`, `trellis-plan-review`).
- Reject: platform-named `agents/openai.yaml`, non-allowlisted top-level keys (`disable-model-invocation`, `aliases`), mutating `GLOSSARY.md`/`ADR` or source code during reframing, multi-round PM workshop questionnaires, and padding terms or hallucinating unverified URLs.
- Invent: strict `Reframe-not-Build` read-only contract (`allowed-tools: Read, Glob, Grep, WebSearch, WebFetch`), Three-State Citation Verification & Honest Offline Degradation (`Verified` / `Cut` / `[unverified-offline: <source>]`), rewrite term-adoption check, and zero-dependency deterministic auditor `scripts/check_reframe.py` with `tests/test_reframe.py`.

## 4. Advantages and highlights

- `[design advantage]` Enforces `Reframe-not-Build` read-only hard stop, prevents hallucinated URLs in offline/restricted environments via honest `[unverified-offline: ...]` degradation, pairs English canonical terms with Chinese labels in Chinese sessions, and stays 100% compliant with the repository frontmatter schema and VitePress docs catalog.
- `[validated advantage]` Verified locally via `tests/test_reframe.py` (9/9 unittest methods covering checker positive/adversarial cases and package contract integrity), `validate_skill.py` (`0` failures, `0` warnings), `trigger_eval.py` (`19/19`, `0 FP / 0 FN`), `release_check.py --phase local`, and full `just ci`.
- `[hypothesis]` Expected to produce sharper downstream prompts and fewer fabricated links across bilingual Chinese/English coding sessions; live multi-provider A/B output benchmarks remain `missing evidence`.

## 5. Verification and limits

- `validate_skill.py`: passes with `0` failures and `0` warnings.
- `trigger_eval.py`: passes `19/19` (`pass_rate: 1.0`, 9 should-trigger, 4 should-not-trigger, 6 near-neighbor, 0 FP, 0 FN).
- `tests/test_reframe.py`: all `9/9` unittest methods pass covering positive/adversarial offline audits and package integrity.
- `release_check.py --phase local` and `just ci`: all local release gates (0 blocks) and all 8 repository CI steps pass.
- `missing evidence`: `skills.sh`/`SkillsMP` user ratings (`rating evidence unavailable`), live cross-client runtime discovery, provider-backed A/B output benchmark, and blind human review (`reports/output-evidence.json` omitted rather than fabricated).
- Excluded actions: never modifies repository files, writes `GLOSSARY.md`/`ADR`, generates implementation diffs, runs mutating commands, or executes `git commit` / `publish_skill.py` without explicit user authorization.
