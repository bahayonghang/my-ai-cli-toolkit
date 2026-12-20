# Creation Handoff (`code-video` 1.0.0)

## Result

- **Skill**: `code-video` `1.0.0` (`category: docs-writing-publishing`)
- **Location**: `skills/docs-writing-publishing/code-video`
- **Job**: Create deterministic, cross-platform (macOS / Windows / Linux) programmatic 3D animations, 2D brushwork/explainers, and software/web/codebase product motion videos across multiple frontier coding models (`astra`, `neon`, `opus`, `generic`) with zero cloud API credentials and zero-dependency stdlib Python guardrails.
- **Publication scope**: Local repository implementation on `feat/code-video-100-spec-159` for merge into local `dev`; no `git push`, GitHub Release, or remote clean install was performed.
- **Review cadence**: Re-audit whenever cross-platform track backends, Model Execution Profiles, CLI audit/validation rules, or neighbor skill boundaries (`touying`, `html-artifact`, `academic-figure`, `academic-diagram-prompt`) change, and at least quarterly while actively shared.

## Reference Skills & Empirical Sources Studied

1. `heygen-com/hyperframes@hyperframes` (Apache-2.0; `skills.sh` 2M installs, GitHub 110,843 stars as of `2026-12-20`; `rating evidence unavailable`): informed paused-timeline deterministic rendering, upfront `doctor` checks, blueprint-before-code discipline, and decoupled audio. Rejected telemetry beacons, desktop app coupling, and paid media dependency.
2. `remotion-dev/skills@remotion-best-practices` (no explicit SPDX; `skills.sh` 1.1M installs, GitHub 9,849 stars as of `2026-12-20`; `rating evidence unavailable`): informed protecting manual edits and preview confirmation before expensive renders. Rejected heavy React/Node Remotion scaffolding as default runtime.
3. `Barty-Bart/motion-graphics@explainer-default` (NOASSERTION; `skills.sh` 5.2K installs, GitHub 1,882 stars as of `2026-12-20`; `rating evidence unavailable`): informed single-page `window.seek(t)`, startup pre-baked simulations, `?render` control hiding, analytical easing/springs, product-demo truthfulness ("one focus per screen", zero fabricated metrics), and Web Audio synthesis. Rejected single light-SaaS style lock-in.
4. `getopenscreen/openscreen@openscreen-demo` (MIT; `skills.sh` 2.4K installs, GitHub 9,749 stars as of `2026-12-20`; `rating evidence unavailable`): informed lean Beat Sheet framing, 12-frame Contact Sheet Gate visual QA, and clean-stage privacy guardrails. Rejected mandatory desktop app and MCP server coupling.
5. **Empirical programmatic video breakdown (clean-room)**: YouTube `NiceKate AI`, `https://www.youtube.com/watch?v=0WK0ApniB3o` (`2026-12-14`, `source` / ASR transcript observation covering 11 builds; exact frame prompt screenshots and timing slides remain `未验证`).

Full prior-art tables and `Keep / Adapt / Reject / Invent` rationale live in [prior-art-research.md](prior-art-research.md).

## Absorbed, Rejected & Original Contributions

- **Keep**: stateless `window.seek(t)` determinism, seeded PRNG, startup pre-baked simulations, blueprint-before-code validation, 6–12 frame Contact Sheet Gate, procedural character pose-preview page, clean-stage product demo truthfulness, and audio-only `-c:v copy` remuxing.
- **Adapt**: cross-platform Track 1 mapping (`Metal` on macOS arm64; `Vulkan / OpenGL / WebGPU` on Windows/Linux; zero-toolchain `WebGL2 / Three.js` fallback), fail-closed `pure_code` / `hybrid` asset allowlisting, tiered disk thresholds (`5 / 10 / 20 GB`) informed by the `31 GB` historical cache observation, and three-layer Track 3 privacy defense.
- **Reject**: single-model or macOS-only lock-in, Blender as default renderer, Remotion / HyperFrames / OpenScreen mandatory runtimes, telemetry, cloud API keys for audio/video generation, pure text-to-video diffusion pipelines (Sora / Veo / Kling / Grok Video), and silent destructive cache deletion.
- **Original contributions**:
  - Unified immutable core + four **Model Execution Profiles** (`astra`, `neon`, `opus`, `generic`).
  - Mode-first routing (`plan`, `build`, `prompt`, `review` with read-only defaults and 3-input `missing evidence` reporting) + independent two-axis capability probing (`no_python_exec` -> `manual checklist only`; `no_local_render_toolchain` evaluated only after track fallback backends).
  - Zero-dependency Python stdlib CLI (`doctor`, `validate`, `compile`, `audit`, `plan-cleanup`) with strict `0`/`1`/`2` exit codes, UTF-8 LF `--output`, BOM `-` stdin zero-temp-file execution, cross-platform symlink/Windows junction escape blocking, and syntax-context-aware preview allowlists.

## Advantages & Evidence Labels

- **Design advantage**: Mode selection precedes independent two-axis capability probing (`no_python_exec` and `no_local_render_toolchain`), guaranteeing `plan` and default `review` never write or render while pure-text or no-toolchain hosts degrade transparently without silent faking.
- **Design advantage**: Decoupling the shared pure-code/determinism core from four **Model Execution Profiles** (`astra`, `neon`, `opus`, `generic`) lets any frontier or general coding model execute the same contracts across macOS, Windows, and Linux without duplicating rules or locking to one vendor.
- **Validated advantage**: Zero-dependency Python stdlib CLI (`scripts/code_video_cli.py`) passes black-box contract tests (`python -S` stdlib-only proof, `0`/`1`/`2` exit codes, UTF-8 LF `--output`, BOM `-` stdin zero-temp-file execution, `5 / 10 / 20 GB` tiered disk thresholds, Track 1 `WebGL2 / Three.js` fallback priority, non-macOS `metal` & `blender` rejection, gapless Beat Sheet validation, symlink/Windows junction escape rejection, `plan-cleanup` three write-boundary scenarios, `audit` determinism + preview allowlists + 3-state fail-closed `hybrid` + runtime-synthesized privacy/secret checks, and 3 tracks × 4 profiles `compile` with `pure_code`/`hybrid` round-trip `audit` exit `0`).
- **Validated advantage**: Qiaomu lexical trigger smoke evaluation ([trigger-eval.json](trigger-eval.json)) passes **28/28** (`pass_rate: 1.0`, `0` false positives, `0` false negatives, `0` missing description concepts) across `should_trigger`, `should_not_trigger`, and `near_neighbor`. This is lexical smoke evidence only, not live model routing accuracy.
- **Validated advantage**: Package hygiene tests verify single root `SKILL.md`, all local Markdown links reachable, `<skill-dir>` script invocations, POSIX `/` normalized [skill-ir.json](skill-ir.json) with `package.version == "1.0.0"`, and zero-exemption full-package privacy/path/credential cleanliness.
- **Hypothesis**: Enforcing **Video Blueprint** validation, **Deterministic Seek Contract**, fail-closed **Pure-Code Contract**, **Contact Sheet Gate**, and profile-adapted iteration pacing should reduce visual drift, shortcut image-pasting, and multi-round cache waste across Astra, Neon, Opus, and generic models. Actual cross-model render benchmarks and human blind aesthetic preferences remain `missing evidence`.

## Verification, Skill IR Normalization & `missing evidence`

- **Repository gates**: Full local `just ci` (`docs-check` + VitePress build, `skills-check`, `python-check`, `python-test`, `install-projects-test`, `node-test`, `evals-check`, `git diff --check`).
- **Skill IR export & post-normalization**: [skill-ir.json](skill-ir.json) was exported via `qiaomu-meta`'s `export_skill_ir.py` and post-normalized to POSIX `/` relative paths (zero Windows backslashes) with `package.version` aligned to `SKILL.md` frontmatter `"1.0.0"` (keeping `SKILL.md` as single version source with no redundant `manifest.json` / `package.json`). Runtime and repository CI carry zero hard dependency on external `qiaomu-meta`.
- **Explicit `missing evidence` items**:
  1. Controlled live render speed and visual quality comparison across GPT-6.3 Astra, Gemini 4 Neon, Claude Opus, and generic profiles: `missing evidence`.
  2. Blinded human aesthetic evaluation of rendered videos: `missing evidence`.
  3. Live multi-host LLM routing accuracy beyond lexical smoke tests (`reports/trigger-eval.json`): `missing evidence`.
  4. Live host-agent zero-write tool-call traces in `plan` and default `review` modes (beyond CLI snapshot tests): `missing evidence`.
  5. Frame-by-frame visual verification of on-screen prompts/slides inside the `2026-12-14` `NiceKate AI` reference video: `未验证` / `missing evidence`.
  6. Remote publication, GitHub Release, and clean remote `npx skills add` installation proof: `missing evidence`.

## Trust, Permissions & Rollback

- **Trust & permissions**: Local-only Python stdlib execution, zero network calls, zero credentials/API keys, strictly read-only `plan` and default `review` modes, explicit `--output` writes strictly outside `scratch_dir` during `plan-cleanup`, and user-confirmed OS Trash cleanup only.
- **Rollback**: Remove `skills/docs-writing-publishing/code-video/`, revert `GLOSSARY.md` and `docs/adr/0009-code-video-multi-model-cross-platform-and-determinism.md`, and run `just docs-sync` to restore the prior catalog state cleanly.
