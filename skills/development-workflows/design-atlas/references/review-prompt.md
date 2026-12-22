# Fresh-context review prompt

Use this prompt after `slop_check` reports no open FAIL and every REFLEX is fixed or waived. It asks a reader who did not build the page to judge it the way a visitor would. The structure follows hallmark's `review-hero.md` and `review-finish.md` (MIT, commit `8f6969f8`); the wording is new.

## How to run it

1. Take screenshots: the first screen at about 1440px wide, the same at about 390px, and one full-page capture at desktop width. Note the file paths. For a native window, use the inputs in "Native window variant" below.
2. Start a subagent with no history from the build. Give it the prompt below with the three inputs filled in. Do not paste your build notes, your reasoning, or the `slop_check` output; the reviewer should see what a visitor sees, plus the contract.
3. If the host has no subagent, run the prompt yourself in a clean pass: read only the inputs, answer in the format, and mark the result `自检，非独立复核` in the final report.
4. `fix` means: apply the listed fixes, rerun `slop_check`, and review once more. `rebuild` means: return to the composition step. Stop after three review rounds and report what is still open.

For spacing rhythm and nested containment checks referenced in question 9, see [spacing-gestalt.md](spacing-gestalt.md).
For surface tiers, focal budget, and metric context checks referenced in question 9, see [information-hierarchy.md](information-hierarchy.md).
For workbench sidebar anatomy, badge-count decoupling, and translucent rail readability checks referenced in question 9, see [sidebar-architecture.md](sidebar-architecture.md).
For open-source motion library sanitation, interaction frequency restraint, reduced-motion guards, and Web-to-GPUI motion translation checks referenced in question 9, see [motion-libraries.md](motion-libraries.md).

## Prompt

```text
You are reviewing a web page you did not build. Judge it as its first visitor would, then as a designer
checking it against its written contract.

Inputs
- Screenshots: <paths: desktop first screen, mobile first screen, desktop full page>
- Contract: <path to DESIGN.md>
- Page source: <paths to the page files>

Read DESIGN.md first. It is the contract: colours, type, spacing, components, the x-theme block if present,
and any "## Anti-slop Waivers" lines. A choice the contract declares is not a fault.

First screen (look at the desktop and mobile first screens only)
1. In five seconds, is it clear who this is for and which task they can start? Point to the search, index or text for a reading task,
   or the visible primary action for a conversion. Flag a missing task entry. A reading view can have zero primary buttons.
2. Does one element clearly lead, or do several compete?
3. Would this first screen still make sense with the brand name swapped for another? If yes, it is generic.
4. Is anything on it invented: a customer logo, a metric, a quote, a person, an award?

Whole page (full-page screenshot and source)
5. Does each section help the visitor’s task? For repeated records, can you tell which title, metadata and
   actions go together, including at narrow width? Keep a grid that makes comparisons clear. Flag filler
   such as stock testimonials or a closing action that merely repeats the hero.
6. Do the colours, faces and radii match DESIGN.md? Name any value that drifts.
7. Does the type set a clear order (display, section head, body, small text) without labels shouting in
   tracked capitals or monospace for decoration?
8. Read the copy aloud. Flag stock phrases, rhetorical patterns repeated three times, buzzwords, and labels that
   could sit on any product.
9. Check the details at close range: alignment edges, spacing rhythm and nested proximity proportions
   (intra-group < sibling-group < section; inner-gap <= container-padding < outer-gap), whether redundant
   borders or boxes are masking flat spacing, focal budget (at most one saturated or gradient focal surface,
   action hue separate from a consistent risk hue, dense defaults neutral), metric context (label, scaled
   tabular value, period/unit, comparison baseline or marked 46a slot, one-line interpretation, and
   explanation chain on gaps/forecasts), workbench sidebar anatomy (fixed top identity with optional 0 or 1
   primary anchor allowing zero primary CTA on reading/lookup views, top CTA clearly separated from the active
   nav row, shared left alignment rail with chevrons and 1px tree guides on nested items, independent middle
   vertical scroll so the footer never clips, badge-count decoupling keeping inventory totals borderless vs.
   filled alert pills, and no fabricated sparse-rail widgets per 46a), translucent rail readability (at most
   two translucent layers, native 3px left accent pill or Web achromatic wash + top specular highlight, >= 4.5:1
   worst-case text, 0.85–1.0 backing plates behind micro-charts/thumbnails/brand marks, single window polarity,
   and solid fallback under reduced transparency/high contrast), motion hygiene by stack — Web: token
   rebinding of adopted motion components to DESIGN.md (Post-Install Token Sanitation, preserving Radix/Base UI
   keyboard focus and ARIA), 100+/day frequency restraint (shortcuts/command palettes/tab flips instantaneous),
   single-focal (<= 1) animated surface budget, and root-level JS reduced-motion guards (MotionConfig
   reducedMotion="user" or JS matchMedia alongside CSS prefers-reduced-motion), judging only from provided
   root config/source or frequency evidence and recording unverified whenever runtime or root-level source
   evidence is missing (never infer motion from static screenshots); Native / GPUI: skip JS MotionConfig
   checks and instead verify OS reduce_motion sync, active-state-only with_spring/Presence stopping cleanly
   at rest (<= 1 idle frame / 60s), ADR-0005 no-fork bounds, and non-portable red lines (no WebGL shaders,
   SVG feColorMatrix Gooey filters, per-element CSS backdrop-filter ripples, or 3D CSS perspective flips),
   recording unverified whenever Track B frame-count or runtime evidence is missing — plus one icon style,
   image crops, focus rings, hover and disabled states visible in the source.
10. Did a change remove or hide information a visitor needs (a form label, an input limit, an error, a price,
   consent or legal text, a risk or irreversible-action warning, or a credit), including by moving it into a
   hover-only tooltip? Check its prominence and contrast on the surface where it appears. For affected colours,
   does the legend still identify the data, and can you tell which control is focused, selected or in error?

Answer format (nothing before the first word)
- First word: ship, fix, or rebuild.
  ship    = a visitor would trust it and the contract holds.
  fix     = the structure is right; specific issues remain.
  rebuild = the first screen or the section order fails; patching will not save it.
- Then at most five issues, most important first. Each one line:
  <where: section or selector> · <what is wrong, concretely> · <the change to make>
- No praise, no summary, no issue you cannot point to on a screenshot or in the source.
```

## Native window variant

Use this variant when the product is a native window, for example a GPUI application ([implementation-gpui.md](implementation-gpui.md), plus [gpui-windows.md](gpui-windows.md) on demand for Windows targets). A native window has no 390px phone layout and no full-page capture.

1. Inputs are two native screenshots: the window at its default size and the window at its minimum width. Take them in the theme the user will see first. Do not make a 390px screenshot. On Windows GPUI targets, follow the dual-track protocol in [gpui-windows.md](gpui-windows.md) section 4 and name the track next to each screenshot. Track A (isolated test data, non-activating `HWND_BOTTOM` show, `Windows.Graphics.Capture` or `PrintWindow` fallback, and `UIAutomationClient` accessibility-tree verification) covers opaque colours, layout, and accessibility. Track B (foreground window confirmed with `GetForegroundWindow`, a `PER_MONITOR_AWARE_V2` capture host, DWM read-back, and title-bar pixel diversity) is the only valid source for Mica screenshots and frame counts; a track A capture of a Mica window shows the flat inactive colour. Check 125% and 150% fractional DPI on either track.
2. Run the prompt above with these changes, and leave the rest as it is:
   - First line: `You are reviewing a native application window you did not build. Judge it as its first user would, then as a designer checking it against its written contract.`
   - Screenshots line: `- Screenshots: <paths: window at default size, window at minimum width>`
   - Source line: `- Source: <paths to the view and token source files>`
   - Heading of questions 1–4: `First screen (look at the default-size window)`
   - Heading of questions 5–10: `Whole window (both screenshots and the source)`
   - In questions 1, 4 and 10, read "visitor" as "user". In question 5, read "section" as "pane or panel".
   - In question 9, apply the Native / GPUI motion branch (skip JS `MotionConfig`; check OS `reduce_motion` sync, active-only `with_spring`/`Presence` stopping cleanly at rest, `ADR-0005` no-fork and non-portable red lines, and record `unverified` whenever Track B frame-count or runtime evidence is absent).
   - Add question 11: `At the minimum width, is anything clipped, overlapped, or pushed out of the window?`
   - In the answer format, `<where>` is a pane, a control, or a source location.
3. The steps in "How to run it" and the meaning of `ship`, `fix`, and `rebuild` do not change. When `slop_check` exited 2 with `no scannable files`, the review runs after the manual walk of `anti-slop.md` section 3, and "rerun `slop_check`" means repeat that walk.

## Recording the result

Put the verdict and the issue lines in the final report under "Review". State whether the review was independent (a subagent) or `自检，非独立复核`.
