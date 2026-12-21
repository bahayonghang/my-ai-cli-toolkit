# Creation Handoff

## 1. Result

- Skill: `no-prose` (`0.1.0`, Production tier)
- Job to be done: Audit unstructured agent-facing prose (`AGENTS.md`, `CLAUDE.md`, rules, skills, and architecture/spec docs), replace mechanically enforceable claims with verified executable code, types, lints, or tests before deleting replaced prose, protect operational/security guardrails and managed fences, and prune surviving text through blinded three-arm ablation evals.
- Local path: `skills/developer-tools-integrations/no-prose/` (uncommitted working-tree additions on `dev`; not committed, pushed, or published).

## 2. Reference skills studied

- `cursor/plugins@no-prose` & `backnotprop/pstack@no-prose` (local `ref/repo/pstack/skills/no-prose`, MIT; as of `2026-12-21`: `skills.sh` `5.5K` installs on `backnotprop/pstack`, SkillsMP `25,644` / `7,918` repo stars): entered as origin and popularity anchor; learned per-claim three-way classification, before/after byte accounting, fail-first structural replacement with zero duplicate prose, guardrail preservation, anti-ceremony early stop, blinded A/B/C ablation, transcript-based file-open/leak auditing, and encoding recurring failures into checks; mapped to `SKILL.md` (`S1`–`S4`) and `references/audit-contract.md`.
- `cursor/plugins@principle-encode-lessons-in-structure` & `cursor/plugins@poteto-mode` (`playbooks/eval.md`, local `ref/repo/pstack/skills/`, MIT): inspected as upstream coupled dependencies; internalized the structural-fix corollary and host-neutral blinding hygiene into `references/structural-encoding-rules.md` and `references/blinded-ablation-playbook.md` while dropping external skill dependencies and hardcoded model names.
- `richardbray/skills@prune-context-file` & `gannonh/skills@agents-md-improver` (as of `2026-12-21`: `skills.sh` `24` / `14` installs): entered as adjacent context-pruning anchors; reinforced lean root files without relaxing structural encoding or preregistered ablation rigor.
- `bahayonghang/my-claude-code-settings@codex-context-improver` (`2.0.0`, first-party in-repo): entered as sibling category boundary anchor; informed report-before-edit default permissions, managed-fence awareness, and clean routing boundaries inside `developer-tools-integrations`.

## 3. Absorbed and rejected

- Keep: exact per-file and total byte tracking, per-claim three-way classification, fail-first structural replacement with zero duplicate prose, operational/security guardrail protection, anti-ceremony early stop on concise unencodable survivors, blinded A/B/C ablation with preregistered prune rules, raw transcript open-vs-prompt audit, and converting recurring failures into tests/types/lints.
- Adapt: 100% self-contained references replacing external `principle-encode-lessons-in-structure`, `poteto-mode`, and `arena` dependencies; three-mode progressive action boundary (`audit-only` default / `enforce` / `ablate`); external managed-fence detection (`TRELLIS:START`, `antigravity-agent-rules:begin`); honest ablation degradation (`missing evidence` + preregistered protocol pack when multi-arm/cross-vendor judging is unavailable); bilingual Chinese/English triggers and repository-compliant frontmatter + neutral `agents/interface.yaml`.
- Reject: dangling external `pstack` skill dependencies, hardcoded model names (`claude-opus-5-5-medium-fast`), top-level `disable-model-invocation: true`, platform-named `agents/openai.yaml`, mutating user rules during read-only audits, and fabricating A/B/C ablation scores.
- Invent: three-mode progressive authority boundary, managed-fence preservation rule, honest ablation degradation protocol, and zero-dependency deterministic CLI `scripts/audit_prose_inventory.py` (`inventory` + `--compare-baseline` + `check-blinding`) backed by `tests/test_no_prose.py`.

## 4. Advantages and highlights

- `[design advantage]` Eliminates all external `pstack` dependencies and hardcoded model pins, defaults safely to read-only auditing, protects external managed fences and unverified guardrails, degrades honestly without fabricating ablation scores, and enforces byte accounting and blinding hygiene via deterministic scripts.
- `[validated advantage]` Verified locally via `tests/test_no_prose.py` (4/4 unittest methods covering inventory/managed-fence/delta accounting, clean vs leaky blinding checks, and package/self-containment/root-isolation contracts), `validate_skill.py`, `trigger_eval.py` (`18/18`, `0 FP / 0 FN`), `release_check.py --phase local --run-tests`, and full `just ci`.
- `[hypothesis]` Expected to keep always-on root guidance leaner and prevent accidental blinding leaks in three-arm ablation studies across bilingual repositories; live multi-provider A/B/C ablation benchmarks remain `missing evidence`.

## 5. Verification and limits

- `tests/test_no_prose.py`: `4/4` unittest methods pass (`0` failures).
- `trigger_eval.py`: `18/18` (`pass_rate: 1.0`, 8 should-trigger, 4 should-not-trigger, 6 near-neighbor, `0 FP`, `0 FN`).
- `validate_skill.py`, `export_skill_ir.py`, `release_check.py --phase local --run-tests`, and `just ci`: run and verified locally.
- `missing evidence`: `skills.sh`/`SkillsMP` user ratings (`rating evidence unavailable`), live cross-client discovery proof, live multi-provider A/B/C ablation benchmark, and blind human review (`reports/output-evidence.json` omitted rather than fabricated).
- Excluded actions: defaults read-only until editing is authorized; never deletes operational/security guardrails before verified enforcing code exists; never fabricates ablation scores; never runs `git commit`, `git push`, or `publish_skill.py` without explicit user authorization.
