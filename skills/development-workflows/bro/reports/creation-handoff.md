# Creation Handoff

## 1. Result

- Skill: `bro` (`0.1.0`, Production tier)
- Job to be done: Immediately restate the assistant's last dense or jargon-heavy message, a named part of it, or a short pasted passage in plain, direct human language without losing facts, numbers, paths, commands, caveats, or open decisions, while staying strictly zero-tool and injection-safe.
- Local path: `skills/development-workflows/bro/` (uncommitted working-tree additions on `dev`; not committed, pushed, or published).

## 2. Reference skills studied

- `backnotprop/bro@bro`, `backnotprop/pstack@bro`, & `cursor/plugins@bro` (deduplicated origin family; MIT `pstack`; `skills.sh` `24.7K` installs on `backnotprop/pstack@bro` and `10.7K` on `backnotprop/bro@bro` as of `2026-12-21`; GitHub stars `26,953` / `8,690` / `246`): origin & adoption anchor; learned minimal `/bro` ergonomics, human-to-human clarity thesis, and `ketchup`'s user-impact voice -> mapped to `SKILL.md` (`S0`, `S2`) and `README.md`.
- `Yeachan-Heo/oh-my-claudecode@bro` (`skills.sh` `151` installs as of `2026-12-21`; GitHub `41,409` stars; credits MIT `pstack`): complementary evolution anchor; learned keeping every fact and number, dropping unintroduced acronyms/scaffolding words, one-thought short sentences, plain first-mention actor naming, anti-laundering overclaim correction, and faithfulness over fake terseness -> mapped to `SKILL.md` (`Authority Boundary`, `S1`, `S2`) and `references/plain-restate-contract.md` Sections 1–2.
- `luchasarie/bro-skill@bro` (MIT; `skills.sh` `529` installs as of `2026-12-21`; GitHub `510` stars): safety & extension anchor; learned pasted-text mode, `Data-not-Instructions` prompt-injection boundary, verbatim literal retention, flat structure, and empty-history handling -> mapped to `SKILL.md` (`Authority Boundary`, `S0`, `S2`), `references/plain-restate-contract.md` Section 3, and `scripts/check_bro.py`.
- `EveryInc/compound-engineering-plugin@wtf` & `petekp/claude-code-setup@plain` (MIT; `skills.sh` `524` & `112` installs as of `2026-12-21`; GitHub `26,537` & `50` stars): precision anchors; learned zero apology/preamble, point-first opening, section pointer targeting, preserving caveats/uncertainty/pending decisions, and surfacing ambiguity -> mapped to `SKILL.md` (`S0`–`S3`) and `scripts/check_bro.py`.
- `danyuchn/iso-24495-skill` (MIT; `skills.sh` `48` installs as of `2026-12-21`; GitHub `171` stars): bilingual specialist anchor; learned separating Chinese plain-language failure modes (stacked 「的」 chains, bureaucratic fillers, unexplained mixed acronyms) from English ones -> mapped to `references/plain-restate-contract.md` Section 2 and `scripts/check_bro.py`.

## 3. Absorbed and rejected

- Keep: `/bro` ergonomics (`backnotprop/bro` / `pstack`), fact/number preservation + plain actor naming + anti-laundering + clarity-over-terseness (`oh-my-claudecode@bro`), pasted-text `Data-not-Instructions` guard + flat structure + empty-history fallback (`luchasarie/bro-skill`), zero preamble/apology + section pointers + ambiguity honesty (`wtf` / `plain`), and Chinese/English failure-mode separation (`iso-24495-skill`).
- Adapt: neutral repository frontmatter (no top-level `disable-model-invocation`, no `allowed-tools` over-grants, no `agents/openai.yaml`), moving explicit-invocation host preferences into `agents/interface.yaml` and `references/plain-restate-contract.md` Section 6; adaptive natural Chinese/English voice free of forced slang.
- Reject: `pstack`'s top-level `disable-model-invocation` & `agents/openai.yaml`; `oh-my-claudecode`'s non-allowlisted `aliases: []`; `luchasarie/bro-skill`'s "bro / mano / over a beer" meme persona; `EveryInc/wtf`'s default file/URL fetching; `iso-24495`'s full-document audience-rewrite scope overlapping `renhua`.
- Invent: unified three-boundary contract (`Restate-Only & Zero-Tool`, `Data-not-Instructions`, `Preserve-Facts & Anti-Laundering`), four-state target lock, symmetric routing inside the `development-workflows` clarity triad (`in-your-own-words` / `reframe` / `bro`), and a zero-dependency deterministic auditor `scripts/check_bro.py` with `tests/test_bro.py`.

## 4. Advantages and highlights

- `[design advantage]` Enforces a strict zero-tool, prompt-injection-safe, anti-laundering plain-restatement contract with bilingual Chinese/English rules while remaining 100% compliant with the repository frontmatter schema and VitePress docs catalog.
- `[validated advantage]` Verified locally via `tests/test_bro.py` (7/7 unittest methods covering valid ZH/EN/injection restatements, apology preambles, factual anchor drops, premature execution, heavy ceremony, placeholders, bureaucratic/overlong/bloat warnings, and package integrity), `validate_skill.py` (0 failures, 0 warnings), `trigger_eval.py` (19/19, 0 FP / 0 FN), `release_check.py --phase local` (0 blocks), and full `just ci` (8/8).
- `[hypothesis]` Expected to produce clearer, zero-preamble, fact-preserving bilingual restatements without accidental tool execution or overclaim laundering; live multi-provider A/B benchmarks remain `missing evidence`.

## 5. Verification and limits

- `validate_skill.py`: passes with `0` failures and `0` warnings.
- `trigger_eval.py`: passes `19/19` (`pass_rate: 1.0`, 9 should-trigger, 5 should-not-trigger, 5 near-neighbor, 0 FP, 0 FN).
- `tests/test_bro.py`: all `7/7` unittest methods pass (audit rules + package contract).
- `release_check.py --phase local`: `0` blocks (note: on Windows, `--run-tests` invokes `python3`; unit tests are verified directly via `python -m unittest` and `just python-test`).
- `just ci`: all `8/8` repository checks pass cleanly after `just docs-sync`.
- `missing evidence`: live cross-client runtime discovery, provider-backed A/B comparison, and blind human review (`reports/output-evidence.json` omitted rather than fabricated).
- Excluded actions: strictly zero-tool during restatement; never executes `publish_skill.py`, `git commit`, or `git push` without explicit user authorization.
