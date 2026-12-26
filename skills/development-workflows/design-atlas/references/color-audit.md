# Colour audit on the rendered surface

Use this pass for a colour complaint, a proposed recolour or a state that is hard to read. It supplements the judged checks in [anti-slop.md](anti-slop.md). No seed, palette generation or `DESIGN.md` is required.

**Audit is read-only.** Keep the project's file list and bytes unchanged. No `apply`, `init`, installation, configuration changes or automatic replacement. Use an existing running view or an isolated copy if launching it would write files. Keep captures, measurements and comparisons outside the project. Return the report and stop.

## 1. Establish what should stand out

Start with the user's task, its entry point on the first screen and the brand choices to keep. Record separately which modes exist, which opens by default and who controls switching (system, app or user override). Check the current setting rather than assuming the default. Keep the existing triage order: spacing, information hierarchy, sidebar if present, then typography before colour adjustments.

- Map each use to identity, action, state, data, surface or decoration. Check [Surface Tier and Focal Budget](information-hierarchy.md) in each mode. Can you separate canvas, card, inset and any open overlay in the dark? Compare neighbouring neutrals for an unintended cast. Describe the lost grouping or competing emphasis, not a taste score or a saturation threshold.
- **DA10:** identify competing focal surfaces and action colours that also signal risk. If Save and Delete both use the same brand red fill, distinct verbs help but the emphasis still competes. Keep the red mark, try a neutral high-contrast primary fill for Save and reserve red text for the quieter Delete action. Preserve an explicit destructive label. Errors and gains/losses also need words, signs or shapes, with the correct business meaning.
- Match each legend key to its marks, labels and values. A shared selection fill can mean “selected” across categories. Check the active control and its disclosure before calling that a mismatch. Then mask the accent in a copy of the capture (**DA15**): can you still find the task, selection and next action? Measure contrast on the original.

## 2. Trace the cue to the paint

Walk the task at the relevant widths. In each supported mode exercise default, hover, press, active/selected, error and keyboard focus where applicable, including focus on the selected control. Check any text revealed by the action. Trace the selector or native control through its semantic variable, alias and state override to the resolved foreground and the surface immediately behind it. Note local literals and inherited opacity. Compare with the project's own contract if present. If the scanner found an unrelated ancestor's `DESIGN.md`, flag the mismatch and disregard its waivers. A clean static check cannot establish rendered coverage.

| What carries the information? | What to measure |
| --- | --- |
| Text (Floor 40, also 41 on fills and dark panels) | The actual on-colour against each painted background. Require `4.5:1` for normal text; use `3:1` only with evidence of large text (at least 18 pt or 14 pt bold). |
| Necessary outline, state mark or meaningful graphic (40) | Identify the cue first. Check `3:1` against the adjacent colour needed to distinguish it. A labelled button need not have `3:1` fill against the page. If it disappears into the same surface, check its actual edge or equivalent identifying cue. Exclude purely decorative rules and disabled controls from this boundary test. |
| Keyboard focus (40; also check 15, 26a and 39a) | Tab to the control. Check the indicator appears immediately and remains visible, including after arrow-key selection. Test `3:1` against the colours it touches, including any gap or neighbouring control under the ring. A declared outline alone proves neither visibility nor contrast. |

Use resolved styles and the rendered layer order. Composite translucent backgrounds over their backing, then translucent ink over that result; include group opacity and hover masks. Check the actual area behind the content on gradients and images, including intermediate tones, changing crops and scroll positions. For example, `#757575` text clears `4.5:1` on both black and white but reaches `1:1` over the same grey in between. Test the protective sheet and opaque fallback separately. Record the worst observed position, not a guarantee about arbitrary backdrops.

Compare unrounded WCAG 2.2 ratios. Round only for display. Use the [text](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html), [non-text](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html) and [use of colour](https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html) criteria separately. For native UI use the target window and its actual backdrop, never a Web scan as a substitute.

## 3. Report what would change and what stays

Group by cause, retaining **every affected location**. Use the existing checklist results and gate IDs. Label product observations separately. For each measured pair give:

`gate · selector or control · mode / state / viewport · result · method and token path · effective foreground on background · ratio vs threshold · smallest fix`

- For example, `#767676` helper text passes on white (`4.542:1`) but fails on `#F5F5F5` stripes (`4.166:1`). Suggest changing only the striped row's text binding, not every use of that grey.
- **Keep:** name the verified brand, data and state cues and what remains readable at the point of use. Zero colour changes is a valid outcome.
- **Unverified:** with only a screenshot, describe visible clues by region. Mark live contrast, unknown backgrounds, unexercised modes or states and unavailable runtimes `unverified`. Name the next observation for each gap, such as switching to dark and tabbing onto the selected row over its hover wash.

Only an explicit request to edit continues to [Restyle](restyle.md#4-pick-the-design-source). Follow Spec-First and compare before and after with the same data, viewport, scroll position, mode and interaction state. Use `fixed` only after retesting.
