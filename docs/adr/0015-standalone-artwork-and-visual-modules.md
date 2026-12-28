---
status: accepted
---

# 0015. Separate visual authoring from permission to change a product

Accepted on 2026-12-28 for [Spec #228](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/228). This amends the five-module limit and the blanket exclusion of 3D authoring in [ADR-0003](0003-design-contract-lifecycle-and-modular-boundaries.md). Its existing lifecycle, command ownership and rejection of faithful reproduction remain in force.

Implemented in the development tree. The [acceptance record](../../skills/development-workflows/design-atlas/reports/246.md) identifies the tested commits, including a Windows directory inheritance fix. It covers the offline CLI, the web and static examples, and isolated model trials. The published version and native runtime are unchanged.

One Design Atlas entry routes by the requested deliverable. An explicit request for Standalone Artwork can produce editable illustrations, posters, generative art, a web logo animation, a working shader or an interactive 3D web scene. The work has its own output directory. A UI review inspects the surrounding controls and the embedded surface’s accessibility and fallback. Editing the internals requires a request covering them. This separation lets a designer make a scene without granting permission to rewrite the host product.

The Design Contract keeps its five optional modules and adds three more. `effects` owns the purpose, surface, triggering conditions, stop conditions and accessible fallback. `shaders` owns rendering inputs, parameters, output conversion and failure behaviour. `scenes` owns space, camera, chapters, resources and the alternate reading path. Use references across modules so that each decision has one owner. Existing contracts remain valid without migration.

The CLI uses `init --add-modules <list>` to add modules to existing contracts and `validate --check-visual-modules` to check the versioned JSON in each new module. Offline lookup of Visual Effect References is read-only. The command `effects scaffold <id> --out <new-directory>` creates an editable starter only in a new directory, without network access or dependency installation. Actual renders and interactions require separate evidence. The distinction in [ADR-0014](0014-design-system-references.md) still applies. A visual technique cannot change the design catalog, and a 3D scene has no effect on the meaning of `scene:bi`.

Use independently authored examples and dependencies with checked versions and licences. Preserve [ADR-0010](0010-web-motion-libraries-gpui-baseline-and-da13-gate.md) for project dependencies and native translation. General modelling, film, games, audio, font creation and faithful copying remain outside this decision.
