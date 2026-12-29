---
status: accepted
---

# 0003: Design Contract Lifecycle, CLI Ownership, and Modular Boundaries

[ADR-0015](0015-standalone-artwork-and-visual-modules.md) amends two limits below in the development tree following the 1.0.0 baseline. It permits explicitly requested interactive web scenes and shaders and extends the five optional modules with `effects`, `shaders` and `scenes`. The [tested commits](../../skills/development-workflows/design-atlas/reports/246.md) distinguish this work from the historical contract for 0.13.0 through 1.0.0. Lifecycle, command ownership, faithful reproduction exclusions and rejection of `3d` and `@scenes/*` templates still apply.

`design-atlas` must support creating, validating, and evolving project-level **Design Contracts** (`DESIGN.md`) without breaking its existing offline catalog, its skill routing boundaries, or its anti-AI-slop mechanical gates. We lock three architectural boundaries for `design-atlas 0.13.0`:

- **Creation modes and scope firewall**: `design-atlas` provides `scratch`, `adapt` (with an explicit **Adaptation Boundary** table separating `Keep / Replace / Never Copy`), and `capture` (deduplicated, size-capped CSS token extraction) modes through `design_catalog.py init`. It explicitly refuses a `reproduce` website-cloning mode—which remains owned by `image-to-ui-skill`—and refuses 3D scene/lighting templates (`@scenes/*`). Catalog `theme:*` **Design Language Entries** remain material definitions rather than page outlines.
- **Single-owner CLI split**: **Design Contract** parsing, scaffolding (`init`), structural/contrast validation, and **Token Drift** analysis (`validate`) live in `design_catalog.py`, backed by a pure-stdlib Python module (`design_doc.py`) that reuses `signals`'s CSS token reader (preserving `signals`'s 9-key JSON contract) and `palette.py`'s unrounded WCAG 2.x contrast math. `slop_check.mjs` remains the sole owner of rendered/source UI anti-slop gates and waivers, adding only non-blocking `NOTE` diagnostics when `omitted` is non-empty or `status` is `seed`/`draft`.
- **Backward-compatible 1+5 Companion Modules and severity tiers**: Optional `status` (`seed | draft | verified`), `omitted`, and `@design/<domain>.md` mounts (`routes`, `components`, `icons`, `motion`, `interaction`) are project-scoped extensions. All 205 existing catalog entries and default `apply` outputs remain byte-compatible and pass default `validate` with zero `ERROR`s. Default `validate` separates hard structural and path-safety failures (`ERROR`, exit `1`) from lifecycle, `omitted`, contrast, unanchored subjective-adjective, and **Token Drift** diagnostics (`WARN`, exit `0`), while `--strict` escalates actionable warnings to `ERROR` (exit `1`).

## Considered Options

1. **Fold `DESIGN.md` validation into `slop_check.mjs`**: would force duplicating WCAG 2.x contrast math and CSS token-drift scanning in Node, blurring ownership between contract validation and page anti-slop linting.
2. **Adopt a full `reproduce | adapt` + 1+7 system including 3D templates inside `design-atlas`**: would collide with `image-to-ui-skill`'s faithful reproduction scope and violate `design-atlas`'s explicit 3D modeling/lighting exclusion.
3. **Make non-empty `omitted` or **Token Drift** hard-fail by default without `--strict`**: would break incremental `seed -> draft -> verified` authoring workflows and produce false-positive failures on legacy or upstream catalog `DESIGN.md` files.

## Consequences

- Project-level **Design Contracts** gain machine-verifiable structure, lifecycle visibility, modular scaling, and **Token Drift** checks with zero third-party Python or Node dependencies.
- Existing `apply`, `signals`, `route`, `palette`, and `slop_check.mjs` workflows and fixtures remain 100% backward-compatible.
- Clear routing boundaries hold between `design-atlas`, `image-to-ui-skill`, and embedded 3D content.
