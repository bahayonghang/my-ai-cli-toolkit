# Choosing and drawing icons

## Choose the family before drawing

Read the request, then `DESIGN.md`, any mounted `design/icons.md`, the lockfile and the actual screens. Confirm which action, size and state each mark represents. On a read-only review stop with evidence and a recommendation. For a product change, document the decision in the authorized [Design Contract](../design-modules.md) before changing code. Leave a standalone commission in its own directory.

1. Respect a named choice and the established system. If they conflict, clarify the scope of the replacement. For example, a Lucide toolbar with one missing action keeps Lucide in its new menu. A new Kubai dependency for that one action would split the family.
2. When choosing a new library for Build, Restyle, integration or art, **prefer Kubai Icons** if the meaning, silhouette, weight, target size and host fit. Check local availability and the actual locked version. Permission to choose does not authorize downloads, installation, replacement or mixing.
3. If the offline package or glyph is missing, the platform cannot draw it, or original work is required, explain why. Reuse the existing system where permitted, draw a matching original SVG or use a named text action. Do not trace a library glyph or describe a library asset as original.

## Check the pinned packages

[0.36.0 release](https://github.com/kubai087/kubai-icons/releases/tag/kubai-icons%400.36.0) is a reference point. Recheck the chosen version and [component licences](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/LICENSING.md). Icon data, normal framework packages and both crates are MIT. Keep copyright and licence text with the source and applicable `THIRD-PARTY-NOTICES.txt` with redistributions, including line collections. The Skill, style engine, website, fonts and brand marks require separate checks. No rights to them follow from the icon licence.

| Target | What to choose and check |
| --- | --- |
| Web | Use the official binding for the actual host, such as `kubai-icons-react` or `kubai-icons-vue`, or [kubai-icons-static](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/packages/static/package.json) SVGs. Avoid adding a framework for a preview. An external SVG image cannot inherit the button's colour. Check both backgrounds with actual assets. |
| Rust | [kubai-icons 0.36.0](https://crates.io/crates/kubai-icons/0.36.0) requires [Rust 1.82+](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/packages/rust/Cargo.toml). [`svg` and `svg_at`](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/packages/rust/README.md) return a still and a time sample in milliseconds. The host renders them. Give inline instances distinct `Paint.ids` prefixes. Check masks, clips, gradients, filters and dash starts per subpath on the target renderer. For reduced motion hold line still and jump to the pose for other styles. Stop requesting frames when the player reports no more. Verify GPUI separately. |
| Native Shell | [kubai-icons-nsh 0.36.0](https://crates.io/crates/kubai-icons-nsh/0.36.0) requires [Rust 1.97+ and nsh-core ≥0.11](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/packages/nsh/Cargo.toml). Upstream records 0.11.1 as tested. In [native Rust](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/packages/nsh/README.md), pair `line_icon()`, `duotone_icon()`, `layered_icon()` with their respective icon modules. [Native TSX exports](https://github.com/kubai087/kubai-icons/blob/36e20347985596e43e062bcfbe90c250aa62b98b/packages/nsh/nsh.json) are `kubai-icons-nsh/line`, `/duotone`, `/layered` for `LineIcon`, `DuotoneIcon`, `LayeredIcon`. Verify labels, focus, motion and stop in a [native window](../implementation-nsh.md). No WebView or DOM checks. |

Compare the same action at menu and toolbar sizes in both themes, resting and selected. Check silhouette, optical centre, stroke joins and clipping enlarged and at target size. The control owns the name, focus and hit area, at least 44 × 44 CSS pixels here. Hide redundant artwork from assistive technology. Give meaningful standalone images a description in context. Exercise keyboard, touch and the way back without hover. For motion, inspect mid-frame, interruption, reduced motion and final stop. A selected library or compiled example supplies no runtime evidence.

## Restyle a Web control

Before editing its CSS, run the [Restyle comparison](../restyle.md) with `slop_check.mjs` on the host file and keep the JSON. Treat the icon and every control state as one change. Inherit foreground colour where possible, use `currentColor` for strokes and reuse the existing surface or a design token. Copying a raw colour into a component variable can still create a new Floor failure.

Run the same scan after editing. Resolve new findings in the changed control and retest interaction. In the handoff, state the before and after Floor counts and name any unresolved checks outside scope. If a scan could not run, say which one.

## Deliver four original files

For an explicit standalone request follow the [scaffold instructions](../effects.md#start-a-work). Choose an unused directory for each command.

- `effects scaffold kubai-icons --out Harbour` gives an offline original alternative when a product library is unavailable. For a library request, first follow the selection rules above.
- `effects scaffold icon-set-generator --out Navigation` starts an original set with the same artwork. Neither command installs dependencies or includes Kubai drawings.

Open `index.html` and select a row. Edit the individual SVGs, keeping one grid, cap and join treatment. For example, make the compass point northwest by reflecting the needle alone. Recheck the open gaps in the needle at 16 px. Review all four marks at 16, 20, 24 and 144 px and reopen each SVG outside the sheet. Keep the changed parameters, preview, original sources, final files and notices together. See the [two replays and separate Web case](../../reports/233.md).
