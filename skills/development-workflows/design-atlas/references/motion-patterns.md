# Motion patterns by task / 按任务选动效做法

Use this when a control already works but its movement, value or feedback feels wrong, or when a new control needs one of the six jobs below. Pick one card. For a symptom without a card, return to the [problem index](problem-index.md).

Before choosing, apply the [Motion Frequency Gate](motion-libraries.md#3-motion-frequency-gate-frequency--purpose-filter). Write one timeline for the normal and the worst case: press → first visible change → result. The state change owns the timeline. Movement only explains it. Keep the project's components, tokens and dependencies. Rules for interruption, stale replies and native hosts stay in [state motion](craft-polish.md#state-motion-and-interruption).

## Continuous value

连续取值 · 滑杆、旋钮、刻度尺

- **Use when.** People tune a number by feel and still need to land on an exact default. Skip it for a few named choices.
- **State and value.** Keep the last confirmed value and the draft apart. Dragging changes the draft. A valid release confirms it once. Nothing else may move the value.
- **Input and cancel.** Prefer a native range input. When drawing one, capture the pointer, step with the arrow keys and support Home and End. Escape, `pointercancel`, lost capture and page hide restore the confirmed value. Offer a tap on the track and a number field. Keyboard support alone does not replace dragging for touch.
- **Smallest motion.** The thumb follows the pointer with no easing. Snap only pointer drags, only near the default, and let people turn it off. Arrow keys and typed values must reach numbers inside the snap range. Set numerals to equal width.
- **Fallback.** A labelled number field with its unit and range.
- **Counterexample.** A showcase dial returns to its idle loop after release, so the reading drifts away from what the person chose.
- **Retest.** Drag beyond the track, release, wait two seconds and compare the value. Cancel mid-drag. Reach a value next to the default by keyboard.

## Segments and switches

分段切换与开关 · 指示块滑动

- **Use when.** Two to five short, exclusive views or one immediate setting. Follow [choice and commit](craft-polish.md#choice-and-commit) for which control fits.
- **State and value.** Selection, content and accessible state change together on input. The sliding indicator is decoration and never gates them.
- **Input and cancel.** Use native radios or the project's tabs. A new choice redirects the indicator from where it is now. A failed save follows [feedback and recovery](craft-polish.md#feedback-and-recovery).
- **Smallest motion.** None at `100+/day`. Otherwise one `transform` within 120–150ms and no overshoot. Keep segments equal in width, or crossfade instead of stretching.
- **Fallback.** A static fill or underline on the selected segment.
- **Counterexample.** The panel waits for the animation to end, so rapid clicks show the wrong content.
- **Retest.** Switch ten times quickly, then reverse. One item is selected, its content is already visible and focus stays put.

## Confirm in place

就地确认 · 复制、收藏、保存

- **Use when.** A low-risk action succeeds without a visible result, such as copying a link.
- **State and value.** Show success only after the action reports it. Tag each attempt so an older reply cannot overwrite a newer one.
- **Input and cancel.** Repeating the action starts a new attempt and restarts the hold time. The button stays usable by keyboard and touch, and focus does not move.
- **Smallest motion.** Stack both labels in one grid cell so the width never changes. Swap opacity briefly, hold long enough to read, then reset.
- **Fallback.** Swap the text at once. Announce the outcome from one status region.
- **Counterexample.** A check mark appears on press while the clipboard request is still failing.
- **Retest.** Compare the button and its neighbour before, during and after. Fail once, retry, then deliver the older reply late.

## Press and hold

按住操作 · 按住确认、按住录音

- **Use when.** Accidental activation is costly and undo is weak, or holding matches the task, as in push to talk. Try a plain button with Undo first.
- **State and value.** Separate holding, ready, done and cancelled. Progress tracks the real duration. A recording ends as a draft that still needs Send.
- **Input and cancel.** Commit on release inside the control after the hold completes. Early release, moving out, Escape, `pointercancel`, window blur and page hide all cancel with no write. Always show a second path made of ordinary taps. Enter or Space opens that same path.
- **Smallest motion.** One progress fill plus changing text. Clear it at once on cancel.
- **Fallback.** Text says when to release. The tap path needs no timing.
- **Counterexample.** The action fires on press, or holding is the only way to finish.
- **Retest.** Cancel by each route and count writes. Finish by keyboard and by taps alone.

## Compare and inspect

对比与局部查看 · 前后对比、放大镜

- **Use when.** The difference between two aligned images or a fine detail drives a decision.
- **State and value.** Keep both sources, their labels and the split position. The original stays available.
- **Input and cancel.** Pair a movable divider with Before and After buttons. Treat the divider as a continuous value. Open a detail with a click or Enter, not hover alone.
- **Smallest motion.** The divider follows input directly. A lens moves without lag and hides when the pointer leaves.
- **Fallback.** Two labelled images side by side or stacked, plus a full-size link.
- **Counterexample.** A lens covers the caption or swallows clicks on the link below it.
- **Retest.** Reach both full images by keyboard and touch. Check labels at each end of the divider.

## Status container

状态容器 · 任务胶囊、步骤条、悬浮进度

- **Use when.** One ongoing task must stay visible while people work elsewhere, and its few states share one place.
- **State and value.** The task record owns progress. The container only displays it. Never invent a percentage or a step.
- **Input and cancel.** Keep Cancel, Retry and the link to the result reachable in every state that needs them. Preserve focus when the shape changes. [Request ownership](craft-polish.md#request-ownership) decides which reply counts.
- **Smallest motion.** Update the text first, then settle the shape once. Allow one focal animated surface per view. Avoid animating width. Crossfade two sizes or change the size at once.
- **Fallback.** A static row with the state name, time and action.
- **Counterexample.** The capsule keeps pulsing after the task has finished or been cancelled.
- **Retest.** Walk through waiting, running, failed, retried, cancelled and done. At rest nothing should keep drawing.

## Sample values

These are starting points to test, not tokens. The project's own durations and curves win.

| Situation | Sample | Limit |
| --- | --- | --- |
| Dialog enters and leaves | 220ms in, 150ms out, from `scale(0.96)`. Fade the backdrop only | Use within the `occasional` tier. A mobile sheet slides from its edge instead |
| Button press | `scale(0.97)` in about 80ms. Compact icons may go to 0.94 | Follow [tactile feedback](craft-polish.md#tactile-button-feedback). Skip full-width cards and text links |
| First reveal of a short list | 40ms per item, 200ms total delay, 10px travel | Off by default under DA6. Never replay on filter, sort or tab changes |
| Snap range | 3% of the track on each side of the default | Off for colour, timeline and other exact work |
| Confirmation hold | 1.6–2 seconds | Persistent text for errors |
| Easing | `cubic-bezier(0.22, 1, 0.36, 1)` | Gate 12 flags control points outside 0–1 on UI states |

Reduced motion removes travel, scaling and drawn progress. Keep the text, the selected state and the result.

## Already covered elsewhere

| Seen in a gallery | Existing guide |
| --- | --- |
| A card moves across board columns | [Drag target and cancellation](craft-polish.md#drag-target-and-cancellation) |
| A stack or exploded layers of cards | [Local visual effects](craft-polish.md#local-visual-effects) |
| A reaction bar opens over a message | [Overlay choice and focus](craft-polish.md#choose-an-overlay-by-its-content-and-task) |
| A like counter rolls to a new number | [Changing numbers](craft-polish.md#changing-numbers) with Confirm in place |
| A refracting dock or a pair of liquid lenses | [Material decision](desktop-materials.md#material-decision), or [shader artwork](effects/shaders.md) on request |
| An orb while an assistant is working | [Task light](effects/ai-lights.md) |
| A field of moving dots behind a section | [Section particles](effects/noctua.md) |
| A light sweep around a command palette | Leave it still. Opening a palette is a `100+/day` action |

## Source and licence

[Dinggao](https://dinggao.design/library) prompted this list. Checked 2026-12-30 against its [terms](https://dinggao.design/terms) and pinned repository. The cards, values and sample page here are independently written. No source code, prompt or guide text was copied.

| Part of the library | What may be used |
| --- | --- |
| 12 components in [dinggao-ui at `9c8e9317`][dinggao-src] | MIT text with a scope notice for these 12 only. Keep the copyright and permission notice when copying code |
| 11 further free components, site only | The terms call them MIT, with no pinned source. Recheck the terms and record the date before copying. Check embedded images separately |
| 544 Pro components | Commercial licence. Never fetch, rebuild from a prompt pack, mirror or bundle them. If someone holds a licence, they supply the files and confirm its terms |
| Design guides | No stated open licence. Link to them and describe the idea in your own words |

Treat the free source as a visual sketch. In the 12 pinned files a text search found no reduced-motion check, focusable control, key handler or context-loss recovery (**source**). In a browser with reduced motion on, two of three sampled demos kept moving, and a released ruler changed its reading from 47.2 to 49.7 within 1.5 seconds (**run**, 2026-12-30). Before adapting any of it, rebuild the state and input rules from the card, then complete [Post-Install Token Sanitation](motion-libraries.md#mandatory-6-step-post-install-token-sanitation). Product names and platform looks follow the [brand boundary](brand-boundary.md).

Input rules follow WCAG 2.2 [pointer cancellation][wcag-cancel] and [dragging movements][wcag-drag], and the APG [slider pattern][apg-slider], read 2026-12-30. APG warns that touch screen readers may not operate custom sliders, so test one or keep the native input. The [sample page](../tests/fixtures/motion-patterns/index.html) runs the first four cards. Compare and inspect, Status container, native hosts and screen readers remain `未验证`. See the [replay record](../reports/motion-patterns.md).

[dinggao-src]: https://github.com/VaneAi888/dinggao-ui/tree/9c8e931787a60596e11a808d68cb1f3bc689f6de
[wcag-cancel]: https://www.w3.org/WAI/WCAG22/Understanding/pointer-cancellation.html
[wcag-drag]: https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements.html
[apg-slider]: https://www.w3.org/WAI/ARIA/apg/patterns/slider/
