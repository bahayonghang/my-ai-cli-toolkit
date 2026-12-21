# Prior-Art Research

- Researched at: 2026-12-21
- Queries: `"reframe"`, `"domain terminology"`, `"problem framing"`, `"cross-domain analogy"`
- Catalogs: `skills.sh` (via `npx.cmd --yes skills find`), `SkillsMP` (via `research_prior_art.py --skip-skills-sh`), plus direct GitHub raw `SKILL.md` inspection, `gh api` metadata checks, and local inspection of `ref/repo/pstack/skills/reframe` and `.agents/skills/domain-modeling/SKILL.md`
- Rating evidence: `rating evidence unavailable` (`skills.sh` exposes install telemetry only; `SkillsMP` exposes GitHub repository stars only; metrics kept strictly separate and never summed)

> Deduplication note: `cursor/plugins@reframe`, `backnotprop/pstack@reframe`, and `michael-denyer/pstack-claude@reframe` belong to the same `pstack` origin family (`backnotprop/pstack` is a harness-neutral mirror documented in `MIRROR.md`). They are deduplicated as one origin family rather than double-counted.

| Candidate | Relevance | skills.sh installs | SkillsMP / GitHub repo stars | Quality/trust evidence | Adopt | Reject | License |
|---|---|---:|---:|---|---|---|---|
| `cursor/plugins@reframe` & `backnotprop/pstack@reframe` (deduplicated `pstack` family) | Popularity & origin anchor (matches user's local `ref/repo/pstack/skills/reframe`) | `backnotprop/pstack`: `8.5K`; `cursor/plugins`: `2K` | `cursor/plugins`: `25,644` SkillsMP (`26,825` GitHub); `backnotprop/pstack`: `7,918` SkillsMP (`8,629` GitHub) | Active (`pushed_at: 2026-12-20` / `2026-12-21`); raw `SKILL.md` verified identical in substance; MIT by Lauren Tan | Raw files/code grounding, disambiguate-first (2–3 candidate problems + discriminating signs), 8–12 build-impact ranked terms with 4 elements each, 2–3 neighboring fields with analogy breaks, omissions, rewritten description, verify-or-cut links, `No padding` | Top-level `disable-model-invocation: true` (triggers repo schema warning), platform-named `agents/openai.yaml`, lack of offline link degradation and explicit read-only hard stop | MIT |
| `Yeachan-Heo/oh-my-claudecode@reframe` | Complementary evolution anchor crediting `pstack` | `60` | `41,380` SkillsMP (`41,411` GitHub) | Active (`pushed_at: 2026-12-21`); raw `SKILL.md` inspected; explicit attribution to Lauren Tan & Michael Denyer | Sharp thesis ("wrong words keep producing the wrong plan"), explicit 5-step workflow promoting `Disambiguate first` to Step 1, crisp `No padding` criterion ("a term that would not change what gets built is dropped, not diluted"), natural `"name this"` trigger phrasing | Non-allowlisted `aliases: []` key, missing honest offline degradation contract, no deterministic checker or test suite | Repo metadata `NOASSERTION` (credits MIT `pstack`) |
| `mattpocock/skills@domain-modeling` (with `affaan-m/ECC@context-and-decisions` inspected for contrast) | High-adoption adjacent terminology boundary anchor | `1.1M` | `349,467` SkillsMP (`354,332` GitHub); ECC `322,514` SkillsMP | Active (`pushed_at: 2026-12-21`); full `SKILL.md` inspected locally and via GitHub raw | Cross-referencing fuzzy terms against real codebase evidence in S1 read-only grounding; explicit scope boundary keeping persistent `GLOSSARY.md` / `CONTEXT.md` / `docs/adr/` authoring outside `reframe` | Mutating repository files (`GLOSSARY.md`, `ADR`) during vocabulary reframing | MIT |
| `deanpeters/product-manager-skills@problem-framing-canvas` (plus local `laoyeye/references/modes/cross-domain.md`) | Problem-framing & cross-domain boundary anchor | `2.9K` | N/A in queried SkillsMP slice | Source `SKILL.md` inspected via GitHub raw; local `laoyeye` cross-domain guide inspected | Sharp boundary separating engineering single-shot vocabulary reframing from 30–45 minute PM multi-round workshops (Look Inward/Outward/HMW) and general cross-domain experiment ideation (`laoyeye`) | Heavy interactive workshop questionnaires and external `workshop-facilitation` dependency | Open source (inspected) |

## Original contribution

1. Upgrades `pstack`'s 16-line prompt into a repository-compliant, platform-neutral **Production** skill (`skills/development-workflows/reframe/`) with strict **`Reframe-not-Build`** read-only boundaries (`allowed-tools: Read, Glob, Grep, WebSearch, WebFetch`) and zero platform lock-in (`agents/interface.yaml`, no `agents/openai.yaml`).
2. Introduces a **Three-State Citation Verification & Offline Degradation Contract (`Verified` / `Cut` / `Offline-Unverified`)**: enforces opening and verifying every link when web access is available, while strictly forbidding fabricated `https://` URLs when offline or blocked (requiring `[unverified-offline: <source>]` + explicit missing link verification disclosure).
3. Adds bilingual Chinese/English triggers and adaptive output with dual-label terminology (`English Term / 中文通行译名`) for Chinese sessions so users keep full English literature searchability.
4. Ships a zero-dependency deterministic offline auditor (`scripts/check_reframe.py`) and stdlib `unittest` suite (`tests/test_reframe.py`) checking section completeness, 8–12 term count and evidence anchors, 2–3 neighboring fields with explicit analogy-break points, rewrite term adoption, placeholder/fabricated-offline URL hygiene, and read-only stop compliance.

## What we learned from each candidate

- `cursor/plugins@reframe` & `backnotprop/pstack@reframe`: raw file/code grounding, disambiguate-first with discriminating signs, 8–12 build-impact ranked terms, 2–3 neighboring fields with analogy breaks, omissions, rewritten description, and strict link verification -> mapped to `SKILL.md` (`S1`–`S4`) and `references/reframing-contract.md` Sections 1–4.
- `Yeachan-Heo/oh-my-claudecode@reframe`: explicit 5-step structure with `Disambiguate first`, sharp `No padding` test (drop any term that does not change what gets built), and `"name this"` trigger phrasing -> mapped to `SKILL.md` (`Authority Boundary`, `Workflow`) and `evals/trigger_cases.json`.
- `mattpocock/skills@domain-modeling`: grounding vague language against actual code while clearly separating single-shot read-only reframing from persistent `GLOSSARY.md` / `ADR` maintenance -> mapped to `SKILL.md` (`Authority Boundary`, `S0`, `S1`) and `references/reframing-contract.md` Section 6.
- `deanpeters/product-manager-skills@problem-framing-canvas`: separating single-shot code-grounded vocabulary reframing from multi-round product workshop canvases -> mapped to `SKILL.md` (`S0`) and `evals/trigger_cases.json` (`near_neighbor`).

## Created skill advantages

- `design advantage`: enforces `Reframe-not-Build` read-only hard stop, adds honest three-state offline citation degradation (`[unverified-offline: ...]`) to prevent hallucinated URLs, adds bilingual dual-label terminology, and removes platform-specific `openai.yaml` / non-allowlisted frontmatter keys for full repository schema and VitePress catalog compatibility.
- `validated advantage`: validated locally by `scripts/check_reframe.py` and `tests/test_reframe.py` (covering online Chinese, offline ambiguous English, term count, analogy breaks, rewrite term adoption, fabricated offline URLs, missing evidence, and premature execution), `validate_skill.py`, `trigger_eval.py` (`19/19`, `0 FP / 0 FN`), `release_check.py --phase local`, and `just ci`.
- `hypothesis`: expected to reduce hallucinated citations in offline/restricted environments and improve downstream coding-agent planning precision for Chinese and English briefs; live multi-provider A/B behavioral comparisons remain `missing evidence`.

## Missing evidence

- No `skills.sh` or SkillsMP user ratings/reviews (`rating evidence unavailable`).
- No live multi-provider behavioral A/B benchmark or blind human review pack yet (`reports/output-evidence.json` omitted rather than fabricated).
- No live cross-client new-session discovery proof across external agent harnesses (`missing evidence`).
