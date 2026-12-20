# Prior-Art Research

- Researched: 2026-12-19 (read-only source inspection)
- Queries: `academic architecture diagram prompt`, `paper illustration method framework skill`, `graphical abstract prompt compiler`, `top-venue figure prompt visual audit`
- Catalogs inspected: skills.sh CLI catalog, GitHub upstream source repositories, and local `academic-research-tools` suite
- Metric semantics: **skills.sh installs** measure catalog installation adoption; **GitHub stars** belong to the parent repository; neither metric is a user rating or output quality score.
- Rating evidence: `rating evidence unavailable` (`missing evidence` across all inspected catalogs).

## Inspected Candidates

| Candidate | License & Dated Signal (2026-12-19) | Mechanisms Adopted / Adapted | Limits or Rejections |
| --- | --- | --- | --- |
| `Azhi-ss/academic-figure-skills@fig-draw` | MIT; 256 repository stars; 138 skills.sh installs | Structured intermediate diagram specification, **Printable Glyph Form** (avoiding raw LaTeX leaks), **Positive-Negative Isolation**, engineering scaffolding stripping (`DataLoader`/`Logger`/`Trainer`), and multi-mode entry | Rejected rigid multi-skill fragmentation and hiding the compiled prompt by default during native image generation |
| `LigphiDonk/academic-figure-generator@academic-figure-prompt` | MIT; 3,215 repository stars; 645 skills.sh installs | Okabe-Ito colorblind-safe academic palettes, concise micro-visual vocabulary, and copy-ready web prompt formatting | Rejected "longer prompt is better" bloat, inserting `=== SECTION ===` Markdown headings inside positive prompts, and a single rigid pure-white-only dogma without preset taxonomy |
| `dwzhu-pku/PaperBanana` | Apache-2.0; 8,095 repository stars; 28 skills.sh installs | **Four-Axis Veto Audit** (Faithfulness, Conciseness, Readability, Aesthetics) hard red-line pass/fail criteria and compact rectangular bounding geometry for LaTeX figures | Rejected mandatory external API keys (`OPENROUTER_API_KEY` / `GOOGLE_API_KEY`) and heavy `uv` / remote pipeline runtime dependencies |
| `wanshuiyin/Auto-claude-code-research-in-sleep@paper-illustration` | MIT; 21,074 repository stars; 692 skills.sh installs | Bounded 2-round visual self-check repair loop with targeted defect instructions and `reference-led` style transfer concept | Rejected vendor-locked CLI/model orchestration and unisolated style cloning |
| Local sibling `academic-figure` | First-party repository neighbor (no external popularity metric applies) | Lean root router + `references/modes/` split, portable `<skill-dir>` script invocation, `agents/interface.yaml` schema, and `evals/evals.json` contract | Pure numeric/statistical plotting (`matplotlib`/`seaborn`/`plotly`/`pubfig`/`industrytslib`) and journal vector QA remain strictly in `academic-figure` via Figure Intent Pre-Routing |

## Clean-Room Empirical Visual Grammar Basis

Independently of the four open-source prior-art candidates above, the 4+1 **Visual Grammar Presets**, 7 diagram archetypes, wide aspect-ratio defaults (`80.5% >= 1.5:1`, `51.5% >= 2.2:1`, `29.0% 1.5–2.2:1`), and real-paper **Never Copy** anti-pattern checklist were distilled clean-room from an empirical audit of 1,413 top-venue literature notes (1,339 architecture-figure entries, 596 drawing-technique critiques, 482 vector reconstructions, and 10 representative originals spanning ICLR, ICML, NeurIPS, KDD, ACL, IEEE TII, and IEEE JAS). Zero original images, private notes, or local paths are included in this package; line-by-line diffing against private external notes stays `missing evidence`.

## Keep, Adapt, Reject, Invent

- **Keep**: structured intermediate blueprint before prompt rendering, colorblind-safe Okabe-Ito default palette, Printable Glyph Form, Positive-Negative Isolation, engineering scaffolding stripping, and Four-Axis Veto Audit within a 2-round repair cap.
- **Adapt**: combine web-ready copyable prompt output and optional native draft generation into one capability-aware skill; express the positive prompt as compact 6-part natural English free of Markdown headings; extract only six transferable grammar fields in `reference-led` mode while rejecting copied labels/data/topology.
- **Reject**: vendor API keys, third-party Python/Node dependencies, built-in fragile `.drawio`/TikZ/SVG code generators, `=== SECTION ===` positive-prompt dividers, hidden prompts during native generation, unjustified `1:1` square defaults, and unbounded retry loops.
- **Invent**:
  1. Four empirically grounded **Visual Grammar Presets** (`telescoping-blueprint`, `soft-zone-pastel`, `token-flow`, `closed-loop-grid`) + `reference-led` isolation schema with smart auto-selection and one-turn preset switching.
  2. Mode-first routing + independent two-axis capability probing (`no_python_exec` explicit `manual checklist only` degradation + `no_native_image_gen` web copy degradation).
  3. Zero-dependency Python stdlib CLI with machine-parseable `[POSITIVE_PROMPT_START]`..`[NEGATIVE_CONSTRAINTS_END]` partition-scoped linting and `check-delta` locked-node/directed-edge invariant verification.

## Public Sources

- https://github.com/Azhi-ss/academic-figure-skills
- https://github.com/LigphiDonk/academic-figure-generator
- https://github.com/dwzhu-pku/PaperBanana
- https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep
- https://skills.sh/
