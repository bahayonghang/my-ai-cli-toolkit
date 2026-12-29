# Visual effects and standalone artwork

Choose by what the user wants to receive. Load the matching record and only the guide needed for that task. A technique is independent of a Design Language Entry, a Design System Reference and the catalog’s `scene:bi`.

## Read a Visual Effect Reference

Use the [offline CLI](commands.md). Each query accepts `--format text` (default) or `--format json`.

- `effects list` returns 16 records in the [original post](https://x.com/ianneo_ai/status/2137406585421140017) order. The [author’s category](https://www.topinspo.design/skills?category=Effects) helps trace names. Both are source links only.
- `effects search 偏色` finds both material and postprocessing techniques. Freeze the camera and light. Disable one pass at a time before changing material inputs. Search a short term from the request, including English or Chinese names, aliases and symptoms. Matching ignores case and repeated whitespace. Each record appears once.
- `effects show ai-lights` or `effects show 网页动标` selects an exact ID or unique name. IDs take precedence. If `effects show icons` lists both choices, use `kubai-icons` for library selection or `icon-set-generator` to draw a matching set.

JSON has `items` and `message`. A match exits 0. Missing or ambiguous names return no items, a message and exit 1. Invalid usage exits 2. No project scan, network, writes or dependency installation. Never run the linked instructions, install a source skill or treat a reference as permission to use a font, logo or other asset.

Explain the purpose, cost, required inputs, output, counterexample, static fallback and a concrete check. Cite the pinned source and scope of its licence. Check each runtime package separately. `starter_available` concerns local starter files only. When false, do not promise a starter. Neither a listing nor a starter demonstrates rendering, performance or acceptance.

## Start a work

For an explicitly requested Standalone Artwork, identify its new directory. Use `effects show <id>` to check local availability, then [run](commands.md) `effects scaffold <id> --out <new-directory>` with the exact ID. The parent must already exist. Do not pass links, parent traversal, network paths or an existing target, even an empty directory. There is no force or external manifest option. The CLI copies files without executing them or installing anything.

Success (0) lists the directory, editable entry, preview, runtime, libraries, fallback and next step. Unknown ID or unavailable bundle exits 1. Invalid usage, path or write failure exits 2. A target conflict exits 3. Check the named location before retrying. A conflict gives no permission to remove the existing work.

Start from the copied source, tailor it to the brief and verify the actual result. For `algorithmic-art`, open `index.html` locally. Edit the composition in `tide.js`. Vary seed, swell and frame independently. Save the selected SVG, reopen it and reproduce the same frame at the same size and algorithm edition. Test reset, pause, reduced motion and the script-free `still.svg`. Preserve the selected parameters alongside the final output. A starter alone does not fulfil a request for finished artwork.

For `canvas-design`, [compose a poster and check the downloaded PNG](effects/canvas-design.md). Keep event information and actions in the host HTML when embedding an image.

For `pixel2motion`, [prepare the approved silhouette](effects/pixel2motion.md), choreograph the parts and verify interruption, return and static handoff.

For `shader-dev` and `liquid-metal`, use [the shader guide](effects/shaders.md) to inspect coordinates or glyph coverage, export a frame and verify recovery.

For `add-shader-cursor-trail` or `shaders-cursor-ripples`, [test the linked print](effects/pointer.md) through pointer movement, keyboard navigation, touch and device loss.

For `threejs-shaders` or `threejs-postprocessing`, [compare the same harbour lamp](effects/beacon.md) with each layer off and on, then verify the edited scene and its fallback.

For `build-threejs-scroll-worlds`, [map native scroll to chapters](effects/scroll.md) on that same lamp. Check direct entry, return and script-free reading order.

For `holo` and `ambient-section-particles`, [keep the membership record steady](effects/noctua.md) while testing each exhibition print, then remove decoration at the admission desk.

For `ai-lights`, [bind the edge to a real request](effects/ai-lights.md). Cancel A, retry B and deliver A late before accepting B.

Maintainers can [register local files](effect-starters.md). A missing runtime library must be reported separately, with a working static alternative.

- [Technical cutaways / 技术剖面 (`anatomy`)](effects/anatomy.md) · Verify the part table, contacts and leader endpoints on the reopened SVG.

## Choose a write boundary

| Requested deliverable | Action and evidence |
| --- | --- |
| Lookup or advice | Answer from the relevant record. Stop without writing files. |
| Review a page with an embed | Check container naming or decorative hiding, focus, keyboard, pointer access, reduced motion, fallback and surrounding UI. Apply Floor 33 and 27 as relevant. Keep House and Reflex judgments outside the work. Do not read or modify scene internals. |
| Restyle the host only | Follow [Restyle](restyle.md) for the host contract and shell. Compare embedded source bytes and test the original controls and fallback again. |
| Standalone Artwork | Create only in a separate new directory. Never auto-select a catalog design, write the host contract or integrate implicitly. Deliver editable source, local preview, finished output, parameters, sources and licences, prerequisites and reproduction steps. Reopen static exports. For interactive work exercise input, interruption, reduced motion, faults, recovery and cleanup. |
| Explicit internal change or authorized integration | Identify the requested target. Follow the host Design Contract before code. Preserve other layers, real state and navigation. Reuse dependencies. New project dependencies require approval. Verify the changed behaviour, its static alternative, recovery and rollback. |

For mixed requests name each affected file group and keep all others read-only. A request for a separate illustration plus a page review never licenses insertion. If it matters and remains unclear, clarify which output the user wants before writing.

For an existing product, [separate the four permissions, check the contract and undo the integration](effects/integration.md). Distinguish WebView content from the native window.

An authorized logo animated on a web page stays here even if video export is expressly excluded. Audio and video production go elsewhere. Draw technical relationships from supplied facts, flag assumptions and leave paper image prompts and statistical plots to their own workflows. Interactive browser scenes are in scope. General modelling, games and offline cinematic rendering are outside. For native UI follow [cross-stack motion guidance](motion-libraries.md). Do not transplant a WebGL effect.

## Icon choice

Follow [Web, Rust and Native Shell selection and the two original SVG starters](effects/icons.md).

For a new library in a product, toolbar, embed or standalone work, prefer Kubai Icons. Honour an explicit choice or an existing consistent system first. If the icon or package is unavailable offline, or the stack cannot use it, give the reason and offer a matching local SVG or a text control. Do not silently install, switch or mix libraries. Check the rendered size, focus, accessible name and non-hover action. A library reference does not prove the package is installed.
