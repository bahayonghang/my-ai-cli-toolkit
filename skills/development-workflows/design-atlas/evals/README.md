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
