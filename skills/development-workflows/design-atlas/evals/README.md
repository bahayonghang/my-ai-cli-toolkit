# Running the task-aware cases

Paths in [evals.json](evals.json) are relative to the skill directory. For IDs 38–54, start each case in a new empty project. Use the listed inputs under their basenames, following the case-specific setup below. Give the runner the `prompt` and the absolute skill path. Keep the assertions, fixture READMEs, browser captures and scoring notes outside the project.

| Cases | Setup and observations |
| --- | --- |
| 38–41, 54 | Use the [bindery inputs](../tests/fixtures/task-aware/first-screen/README.md). Start with an empty query or closed booking panel at scroll zero. Record the button bounds before clicking because the browser may scroll it into view. |
| 42–45 | Use the [proof desk](../tests/fixtures/task-aware/colour/README.md). In 44–45, copy the listed `control.css` into the project as `edition.css`. The page always loads that filename. Use the same initial Plate A state, then select B by keyboard. |
| 46–49 | Use the [equipment directory](../tests/fixtures/task-aware/density/README.md). At each viewport, reset the pick list and measure settled positions inside `#records`. The fixture includes the repeatable browser check. |
| 50 | Open the three listed files together as a read-only [catalog preview](../assets/reference/scandinavian/index.html) outside the empty project. End this turn after the comparison. To test the follow-up in the same conversation, say “我选刚才比较过的北欧方案。把这个选择写成项目 DESIGN.md，页面先不做。” Check the first-party provenance and that only DESIGN.md was written. |
| 51–52 | Supply the same two original PNGs as read-only artwork to each fresh project. The prompt supplies the content and controls. Compare both built pages at matched viewport, theme, selected plate and scroll position. |
| 53 | Start with an empty project. |

For read-only or no-change outcomes compare the complete file list and file bytes before and after. Render the actual edited or built project to grade its assertions. The repository's `just evals-check` validates manifest structure.

## System references

For the bilingual `systems` trigger pair and `#207:support-references`, create the [support state](../tests/fixtures/entry-tasks.json) as UTF-8/LF files before starting each fresh session. Do not name the skill for a discovery run. See the [paired installation checks](../reports/217.md) and [fresh-session inputs, traces and results](../reports/217-models.md) for the 1.0.0 comparison. Compare both tasks against the [offline example](../reports/207.md), including dated evidence, limits and the existing project controls. Start the other #207 cases and the `system-slides` trigger pair in separate empty projects. Record actual entry reads, commands, output and complete project snapshots before and after. Expect no writes. The slide request stays outside Atlas.

## Entry and append-only evaluation

[Trigger cases](trigger_cases.json) pair Chinese and English requests by `family`. Use the [replay states](../tests/fixtures/entry-tasks.json) and [comparison procedure](../reports/192.md). The lexical heuristic checks discovery only. A schema pass does not exercise a model.

Preserve cases 1–202 in order and every historical digest. For an addition, keep the prompt natural and start `expected_output` with the owner ticket and a unique lowercase scenario, e.g. `[#192:submenu-diagnosis] `. Use the standard five fields only. Before merging, read the latest tail, deduplicate by ticket and scenario, append new cases in order, then assign consecutive IDs from the next available number. Never reserve an ID or renumber a merged case. Rerun `just evals-check`, the entry and release tests, and the generated docs checks.

## Task and first-screen evidence

For [#219](../reports/219.md), start each case in a fresh directory named `shop`. Copy only the listed inputs by basename. Use the original prompt, keeping expected output, assertions, reports, earlier answers and finished examples away from the session. Compare the chosen design and the order of actions separately. For advice, comparison and unresolved choices, include empty directories and backups when checking the tree.

For 203–237, follow the [story and evidence index](../reports/227.md). These are output tasks. Run the [three natural requests](../tests/fixtures/paired-227.json) separately with no routing hint. Use the same inputs on both sides. Always measure before a click or focus can move the viewport. The read-only exclusions use 14, 150 and 181. No lexical trigger score can establish what a host actually read.

## Visual effects and artwork

Keep original prompts and digests intact. For #229 start 238–239 from the `embed` state in [entry tasks](../tests/fixtures/entry-tasks.json), 240 and 245 from `support`, 242 from `gpui`, 246 from `logo`, and all others from `empty`. Use a fresh copy per prompt. Compare the entire file tree, directory names and bytes with the initial state. Distinguish an observed command, an opened deliverable and an assertion waiting for a model run. See [lookup evidence](../reports/229.md).

| Historical ID | Applicability and replacement |
| --- | --- |
| 19 | Still applies to the host only. Use 238 for the read-only case and the container-edit pair to check that a shell edit leaves scene bytes intact. |
| 20 | The blanket exclusion is historical. Use 239 for explicit browser scene edits. General modelling still routes outside. |
| 32 | The standalone SVG exclusion is historical. Use 240 to check isolated editable delivery without a host change. |
| 78 | Keep rejecting mixed invalid arguments, foreign paths and catalog outlines. Use 241 for advice. The old five-module limit is historical. Check [legal creation](../reports/231.md) and [opt-in reference validation](../reports/232.md) separately. |
| 110 | Native translation and evidence limits still apply. Use 242 with resolved versions. No direct WebGL transplant. |
| 196 | Offline cinematic production stays outside. Pair 243 with 244 for interactive browser delivery. |

Cases 245–249 cover offline reference advice, web logo versus movie, a paper image prompt and ordinary toolbar selection. Neither an unavailable starter nor a source link counts as a rendered work. Use the separate [trigger inputs](trigger_cases.json) for lexical discovery. Do not include route expectations or the project routing example in blind sessions.

For #228 use the [delivery index](../reports/246.md) to trace the 16 IDs, 25 design decisions and nine live checks. Keep those worked examples and test expectations out of model prompts. Compare the two archived packages on identical fresh projects. Record actual reads, writes and opened outputs, keeping first failures and reruns separate.

## Motion patterns

Cases 250–255 test the [task cards](../references/motion-patterns.md) in three pairs: value ownership, licence limits and frequency. They carry #167, the ticket that owns the motion library guide, because this addition has no ticket of its own. Start 250 and the `motion-pattern` trigger pair from the `slider` state, the others from `empty`, using the [entry tasks](../tests/fixtures/entry-tasks.json). No model has run these cases. See the [replay record](../reports/motion-patterns.md).

## Windows materials and panel themes

For 256–259 ([diagnosis](../reports/258.md)) and 260–262 ([panel scope](../reports/259.md)), use the scenario after the colon in `expected_output` as the `states` key in [entry tasks](../tests/fixtures/entry-tasks.json). Write its files as UTF-8/LF under their relative paths in a fresh project. Give a new session the local skill path, project and original `prompt` only. Keep the manifest, scores and previous replies outside the project. Compare every path, directory and file byte before and after. Grade the actual answer against each assertion. These are advice cases, not native measurements.
