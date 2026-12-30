# Craft polish within the existing design

Load this reference for build/restyle details that affect feedback, reading, overlays, or changing content. In an audit, use it to explain a finding only; change no files. This is a selection pass, not a checklist of effects to add.

## 1. Select the smallest useful change

Read `DESIGN.md`, the existing component variants/props, tokens, and the Restyle Keep list first. Extend that system. Preserve public APIs, semantics, the dependency set by default, business behavior, and the user's chosen look. When keeping an existing design, skip `route` and `apply`. Check [whether to edit](restyle.md#before-writing) before considering capture under [restyle.md](restyle.md) §4.

When a page feels visually off, run the 4-step **Spacing-First Triage** in [spacing-gestalt.md](spacing-gestalt.md), the information-hierarchy pass (**Surface Tier**, **Focal Budget**, and **Metric Context**) in [information-hierarchy.md](information-hierarchy.md), and the typography pass in [typography-system.md](typography-system.md) first before choosing any polish mechanism here. Choose a mechanism only for an observed problem. A flat, terminal, or brutalist interface can be finished with clear type, stable content, immediate focus, and restrained state feedback. Depth, blur, bounce, and gradients are not prerequisites. Do not add an animation dependency or parallel component implementation for polish on existing pages—reuse CSS/WAAPI or an already-installed matching motion stack (adding a new motion library during Restyle requires explicit user approval). For greenfield React/Tailwind/shadcn Web builds (including new standalone pages on the Build path) or approved motion-library adoption, follow [motion-libraries.md](motion-libraries.md).

For a weak record, trace its ID to the field, state and action it owns. Reconnect existing facts or give feedback tied to an actual event. If the source cannot establish a value, owner or outcome, flag that gap instead of filling it. Before removing anything, try the task without it in a preview. What would people lose when choosing, confirming or recovering? Keep essential instructions at the decision point. For example, a repeated fee can let readers compare rows without opening each one.

For each selected change, record this applicability sheet before coding.

| Field | Required evidence or decision |
| --- | --- |
| Problem and fit | Selector/state, observed problem, and why the change fits `DESIGN.md` |
| Existing system | Component/variant, API/props to preserve, and existing token roles to reuse |
| State contract | Trigger, intermediate and end state, allowed animated properties, duration/easing role tokens, and repeat behavior |
| Interruption | Retarget/reversal, cancellation, pending work cleanup, and final state after rapid input |
| Access | Keyboard/focus, pointer/touch, and reduced-motion result; focus indicators are immediate |
| Fallback | Baseline behavior when the CSS feature, font capability, or input method is unavailable |
| Verification | Scenario, viewport/theme, runtime evidence path and result, or explicitly unverified |

Record unselected mechanisms as `n/a — <reason>`; do not fill every recipe by implementing it. Token names below are roles to map onto the project's existing names, not a mandatory new token vocabulary. Source timings and effect parameters are examples, not cross-theme constants.

## 2. Core decisions

### Choice and commit

When a setting looks live but changes disappear, trace one edit through the real write boundary. Identify the last confirmed value, draft, trigger, validation and available reversal. Preserve IDs, empty values, permissions, submission timing and existing undo history when changing presentation. If a labelled native control already matches, keep it. A scope label such as “Save delivery settings” may resolve the ambiguity alone.

| On one settings page | Smallest fit | Replay and expected result |
| --- | --- | --- |
| Immediate binary effect | Labelled switch with a stable name, checked state and local status, outside the draft's Save scope | Space or tap changes only this setting. Saving stays provisional. On current failure follow [recovery](#feedback-and-recovery). |
| Batch of independent choices | Group checkboxes under one legend and show the pending scope | Toggle several, cancel and reopen. Zero writes and the original set returns. Save once submits the validated draft together, excluding the live switch. |
| One stored value | Named radio group for short comparable choices, native select for compact lists. Preserve a real “none” option when allowed. | Arrow between choices. The selected value remains visible and changes only the draft where Save is required. |
| Many hard-to-scan values | Existing accessible search picker, or a labelled filter beside a native list | Distinguish query from selected ID. Try no matches, clear and reselect by keyboard. Filtering alone never resets the choice or submits. |
| Command | Use an action verb on a button or menu item. A split button needs distinct names and targets for the default action and the alternatives. | Opening alternatives executes nothing. After execution keep the command name. A value picker instead displays its selection. |

Apply [component rules](design-system-core.md#4-component-rules) across themes. Use labelled form controls on Web and in a Tauri WebView. Verify host persistence separately. On GPUI, AppKit and Native Shell, reuse the project's native or wrapped controls and check role, name, value, focus order and activation in the host. If custom search or depth lacks accessible support, keep the standard picker or button.

### Feedback and recovery

Pick the least interruption that leaves the next action reachable. Follow the existing [request lifecycle](#numbers-loading-and-streaming-content) for ownership, cancellation and stale completions. Map only accepted events to feedback.

| Consequence | Where it belongs | Check |
| --- | --- | --- |
| Invalid field | Associate corrective text with that field, expose invalid state and keep the input | Submit by keyboard. Reach the first error and correct it without retyping other fields. |
| Immediate save | Update one local status. On a definitive current failure restore the last confirmed value and offer a labelled retry of the intended value. Reconcile uncertain outcomes before claiming rollback. | Fail, retry, then if concurrency is supported return the newer success before the older failure. Keep the new value and focus, with no stale error, rollback or second announcement. |
| Low-cost success with no visible result | Brief status or toast, without moving focus. Skip it when the result already speaks for itself. | Missing the message must cost no information or action. |
| Recoverable change | Offer Undo only while the inverse operation really works. Keep it keyboard reachable for the actual window and explain expiry. | Activate, verify restored data, then test expiry. Preserve confirmation for irreversible actions and never promise Undo there. |
| Background completion or important failure | Update the task record with outcome and destination or remedy. Use a persistent notification when attention is needed away from the task. | Leave and return. Find the result or retry without relying on a disappearing toast. |

Use one announcement source per event. Coalesce repeated updates by operation and state, including rerenders, while allowing a new attempt to report its outcome. Prefer polite status for routine updates. Reserve interrupts for urgent action. Inside a modal keep its error, retry and undo within the active focus scope. Defer unrelated actions until dismissal. Test Tab, activation, dismissal and focus return. Report the decision, reason, preserved behavior and observed versus expected result per action.

### State motion and interruption

Before changing a curve, trace one failing action. Record trigger and input, frequency, start → target, which object persists, cancellation and the expected last valid state. Use the existing [Motion Inventory](design-modules.md) when mounted. Apply the [Motion Frequency Gate](motion-libraries.md#3-motion-frequency-gate-frequency--purpose-filter) first. Keep frequent commands direct, with zero motion at `100+/day`. Leave a working instant change alone unless users lose track of an object.

| Purpose | Smallest change within the budget |
| --- | --- |
| Explain an arrival or departure | Decelerate into the destination (ease-out). Ease in on exit as the object clears the view. Keep the trigger, distance and endpoint when tuning rhythm. Large surfaces settle without bounce. |
| Show the same object moving between two visible positions | Ease in and out in either direction. Reverse from the current presentation, with only the remaining distance to cover. Skip the path when identity is uncertain. |
| Settle after direct manipulation | Follow the pointer directly. Only on release, a short critically damped spring can carry velocity into a valid target. Use an instant marker if velocity is unreliable. Gate 12 still requires an allowed waiver for bounce or overshoot. |

Use existing duration and easing tokens. Animate only `transform` and `opacity`, never `all`. For material changes crossfade decorative layers. Keep focus rings immediate and provide keyboard and touch equivalents. DA6 still owns restraint. Avoid idle loops and staggered waits across a list.

Update state, accessibility, hit testing and focus with the action. An exiting visual copy must be inert, inaccessible and unselectable. On reversal, cancel the old animation and discard stale completions by object and operation. Never make a command wait for an end event. On hide, unmount or a switch to reduced motion, cancel pending gestures, timers, frames and visual listeners. Settle to the latest accepted state immediately. On return read current data once, without replaying the backlog. A pending operation still follows its own cancellation contract.

- **Web / Tauri WebView.** Use CSS transitions for simple reversals or cancel and retarget WAAPI or an installed equivalent. Pair CSS reduced motion with a live JS preference check. Handle page visibility and host hiding separately. If unsupported, render the final state directly. Reduced motion leaves transparency preferences alone.
- **Native.** Retarget the existing platform animator or update directly. Observe host visibility and accessibility settings. In [GPUI](implementation-gpui.md), use the resolved spring primitives only during active interaction or settling. Sync reduced motion in stock GPUI, stop requesting frames at rest and verify Track B in release (at most one idle presented frame in 60 seconds). A browser trace cannot establish that budget.
- **Replay.** Toggle open and closed ten times quickly, then reverse mid-flight to open. Check one usable layer, correct focus, no invisible hit area, settled opacity and no pending refresh. Repeat while hiding and restoring the window and with reduced motion enabled during travel.
- **By task.** For a slider, segmented control, inline confirmation, hold action, image comparison or task capsule, use its [motion pattern](motion-patterns.md).

#### Returning to a list

If Back lands at the top, save the selected ID, focused control, scroll container, anchor item and offset before opening detail. Carry the ID and title into detail. On return resolve the ID against current data, restore the anchor after layout, then focus without scrolling. If removed, choose the nearest surviving row or list heading. Reserve a shared transition for a clear one-to-one match. A direct swap with the title and selection intact works in a WebView without transitions. Retest from a scrolled list after sorting and after deleting the source.

#### Deleting an item

If a row vanishes before a failed delete, retain its ID, neighbours, selection and focus while the real request is pending. Preserve confirmation and retry semantics. Deduplicate pending commands by ID. A short inert fade or instant gap closure must never commit deletion. On failure restore the row between its surviving neighbours, report the error and restore focus unless the user moved on. On success move displaced focus to a surviving neighbour. Offer Undo only with real restoration support and reconcile the result before claiming success. Test a double activation, late failure after the exit and undo after another row changes. Expect one command and the correct order without overwriting newer edits.

#### Scroll-driven stories

Only link motion to scroll when the sequence explains a relationship. Map the current section's scroll position to reversible progress. Preserve normal wheel, touch and keyboard scrolling. Skip pinning for a short viewport, reduced motion, keyboard jumps or unsupported timelines. Keep all items in ordinary reading order there. Scrub backwards, follow an anchor, use Back and reach the last item. If focus is obscured or reading requires a gesture, remove the effect.

### Choose an overlay by its content and task

For each finding record the current content and control, the failed action and consequence, the smallest substitution and what stays. Stop at that report for an audit. Reuse existing controls, placement, elevation, spacing, motion roles and pending/error states.

| Can users act here? Must work stop? How long? | Smallest useful change |
| --- | --- |
| Optional text only | Tooltip on focus and hover. Leave focus on the trigger, allow travel onto the text and Escape to dismiss. Keep essential directions, prices, consent and errors inline. |
| A link or brief secondary task, background still usable | A link inside a disappearing tooltip is unreachable. Move just that action inline or into a nonmodal popover with a named trigger and an explicit close action. |
| One local decision | Use in-place confirmation with a clear verb and cancel. A routine reversible action may need no prompt. DA5 protects authorisation, payment, deletion and irreversible confirmations. Offer undo only if it works. |
| Extended work alongside the original | Use the existing drawer if context must remain available. Keep it nonmodal while both areas are usable. An inline section costs less if space permits. |
| Continuing would be unsafe until a decision | Use a named modal dialog with a visible exit and safe initial focus. Length alone never requires blocking. |

Only a modal confines Tab and Shift+Tab and disables the background. For a nonmodal surface, preserve the component's focus order and allow leaving. Provide explicit touch entry and exit. Escape closes just the top dismissible layer and returns focus to its opener, or a visible logical neighbour if it vanished. Outside dismissal, where supported, must respect the newly focused target. Cancel stale callbacks on close and reopen. Retest rapid reopen with reduced motion and check that required decisions remain intact.

### Available space and scrolling

If the panel stayed open but a row disappeared, inspect bounds before changing timing.

1. Measure the visible viewport intersected with the actual clipping ancestors in one coordinate system. Exclude the union of safe insets, fixed bars, software keyboard and other obstructions once. Check the anchor too. On scroll, zoom, content changes or resize, remeasure. Dismiss an anchored menu that loses its anchor, clear pending work and recover focus without scrolling back. Preserve unsaved work in independent dialogs.
2. Try the preferred side, flip to a side that fits, then shift along its edge. Keep the last good side while it fits. If neither fits, switch only for a meaningful space gain to avoid bouncing at the boundary. Limit height to the remaining room. If columns would overlap, show one level at a time with a visible Back action. Recompute [pointer travel](#pointer-safe-submenu-travel) after placement.
3. Keep the dialog heading, exit and primary action visible. Let the body shrink and scroll independently. In a menu scroll the list, keeping the focused row fully visible. Reserve room for pinned controls. Prefer native scrolling and system scrollbar visibility, including always-show and high contrast. Add markers only for meaningful destinations, or a synced sticky horizontal bar only when a wide table's own bar is out of reach. Recalculate positions on reflow and data changes. Remove enhancements that obscure focus or break wheel, trackpad, keyboard or touch.

**Web replay.** Put a long command list at both bottom corners above a fixed footer. Zoom and narrow the viewport. Reach the final item separately by wheel and End, dismiss, reopen and scroll the opener out of view. Check for a reachable last action, no stranded panel or focus loss. If collision handling is absent, use an inline disclosure and a native scroll container. For a Tauri WebView check the content viewport and host chrome separately.

**Desktop replay.** In the host's real menu, open a nested list near the window edge and move the window against the opposite work-area edge at a different display scale. Use client bounds for in-window layers and monitor work area for native popups. Compare the actual side, cross the gap, page to the last row, then Escape one level at a time. Verify focus and selection after resizing. Without reliable geometry, keep native click and keyboard commands or use an inline list. Follow [desktop material rules](desktop-materials.md) independently. Record the host, build and observations. Browser replay alone leaves native behaviour unverified.

### Mixed CJK/Latin reading

- **Use / exclude:** Use for awkward heading breaks, squeezed mixed-language labels or long identifiers. Keep the chosen typeface hierarchy. Do not impose `word-break: keep-all` globally, insert manual spaces between scripts, or add a segmentation dependency for appearance alone. For density-calibrated scales, **Orphan-Unit Binding** (`390px` → `320px`), CJK long-form measure/leading, and slot overflow boundaries, see [typography-system.md](typography-system.md).
- **Tokens / states:** Reuse body/display font, line-height, measure and spacing roles. Give flex/grid text children `min-inline-size: 0` where needed. Use `overflow-wrap: anywhere` for unbroken identifiers when they would otherwise overflow; code and tables retain their own scroll containers. Optional `text-wrap: balance` suits short headings; `pretty` is a body-text enhancement, not guaranteed punctuation control.
- **Interruption / access:** Content replacement and font loading must leave text readable and focus attached to the same control. Do not animate line breaks or truncate a focused control's only accessible label. Keyboard/touch users get the full required label; reduced motion keeps the same readable layout.
- **Fallback / verify:** Ordinary wrapping is the baseline; use `@supports` for optional wrapping enhancements such as `text-wrap: balance` or `pretty`. Check Chinese/Latin mixing, punctuation, a long title/URL, text zoom, font fallback, desktop/mobile and 320px width. Inspect actual line breaks and horizontal overflow; CSS support alone proves neither readability nor correct language segmentation.

### Numbers, loading, and streaming content

- **Use / exclude:** Stabilise changing metrics, action labels and the input area. Do not freeze meaningful content growth or hide longer real values to preserve a screenshot. Do not animate a number merely because it updates.
- **Tokens / states:** Reuse numeric/body type and spacing. `font-variant-numeric: tabular-nums` can align digit widths when the selected font supports it; separators, signs and digit count can still change width. Allow realistic values with a suitable column/reserved space. Keep loading controls the same box size; distinguish idle, pending, partial, error and complete, and announce updates proportionally using the existing accessible status pattern.
- **Interruption / access:** For a pending task, trace [request ownership](#request-ownership) through cancellation and retry. For a jumping chat, check [reading position and announcements](#conversation-and-approval).
- **Fallback / verify:** Without tabular figures, use the existing aligned numeric layout and allow growth. Reduced motion updates content immediately and avoids animated counters or smooth forced scrolling. Test short/long values, negative/decimal values, slow/failed loads, stream completion/cancel, user scroll-away and explicit return, keyboard/touch and reduced motion. Distinguish intended text growth from avoidable jumps of controls or the user's reading anchor.

#### Changing numbers

When a readout trails input, separate [value commitment](#choice-and-commit) from presentation. Start with the latest accepted value for this object. Record who changed it, cadence, locale, sign, precision and unit. Compare numeric values in the same unit. Leave first paints, dense tables, rapid feeds and typing static. For an occasional deliberate change, a small directional cue can show increase or decrease. Drop it on reversals too fast to follow. A unit or format switch alone does not establish direction.

Render the complete formatted value at once in one selectable, accessible text node. Keep any travel cue decorative, unselectable and hidden from assistive technology. Never count through invented values or announce intermediate frames. Retarget or remove the cue when superseded. Use the project's [numeric column](typography-system.md) and check both edges with real signs, separators and units.

Replay 99 → 100 → 98, reverse and cancel a drag before settling, then repeat with reduced motion. Display, copied text and the accessibility tree should each give 98 once. Check a negative fraction, unit change, hide and resume, and compare a dense feed that updates directly. No idle animation or stale callbacks should remain.

#### Request ownership

When a cancelled job keeps updating the view, trace one event from the existing request to its destination. Match the view, item or message ID **and attempt** before applying a chunk, progress, approval, error, completion or delayed callback. A local generation captured at dispatch suffices if the protocol lacks attempt IDs. Invalidate it on replacement or disposal. Scope this to the affected slot so independent jobs can finish. Keep the data and event protocols intact.

On Stop, detach the old stream and cancel pending visual work immediately. Preserve accepted content, retire decisions and request cancellation where supported. Say “Stopping” until confirmed, or “Stopped displaying · job may continue” for local detachment. Reconcile any committed writes with the actual job. Only offer undo or a retry when safe. A retry gets a fresh attempt with the original input.

Use the existing accessible status channel for meaningful changes. Plain text and immediate updates suffice. [State motion](#state-motion-and-interruption) owns pacing. On hide or reduced motion, stop decorative frames, timers and reveal queues without cancelling a valid task. Resume from current data. On exit release view listeners and resources. On every terminal path verify no pending refresh. For Web or Tauri WebView, test visibility and live status separately from host jobs. For GPUI, AppKit or Native Shell check native lifecycle, accessibility and idle drawing on the target build.

#### List waiting and empty states

For changing records, [replay data boundaries](data-stress.md) before choosing a fix and again with the same inputs after an authorized change.

If a loader flashes or displaces an action, compare cached and slow paths. Keep the toolbar, input, scroll container and row geometry stable. Choose the least feedback that explains what is pending.

| Evidence | Response |
| --- | --- |
| Usually immediate | Skip extra waiting UI. Cancel any deferred indicator on settlement. Calibrate against actual latency. |
| Uncertain duration or shape | Keep valid rows visible, mark the affected region busy and identify the action locally. |
| Slow initial fill with known geometry | Use a same-size skeleton, hidden from assistive technology. Skip it when refreshing usable content. |
| Measured work and known total | Show real counts or progress. With no denominator use an indeterminate state. |
| Reversible local edit | Optimistic display can preserve flow. Mark pending, retain the prior value and roll back only that attempt on rejection. For irreversible work wait for confirmation. |

Interpret the confirmed result before choosing an action. First use can offer creation if allowed. No matches → clear filters. All done → show history if available. Access denied → explain access or request it through an existing path. Load failed → retain input and offer in-place retry. Use one line in a small panel, room for context on a full page. Drop illustration first. Replay no matches → clear → results and failure → retry at narrow width with long labels. The adjacent action and keyboard focus should stay in place.

#### Conversation and approval

If a reply jumps, repeats or inherits a previous decision, keep each message ID, role, props, menu, composer and selection. Reuse the thread's surfaces. Check these boundaries with decoration off.

1. **Waiting → working.** Name the wait before the first packet. Show activity only from a real event. Never infer reasoning, progress or success from time. A request for approval pauses work. Name the action and target, expose keyboard and touch choices, retire them on decision or cancellation, and wait for confirmed resumption.
2. **Streaming → complete or interrupted.** Decode incrementally. Retain the exact source, including mixed scripts, whitespace and split fences. Append complete graphemes in batches or show plain text immediately. Skip the reveal queue on bursts. Never replay the growing prefix. Copy from the correct message or code source, with partial output identified. Keep unfinished text outside live announcements. Announce phase changes once, including confirmed success or failure. Keep interrupted output marked partial with a safe retry.
3. **Following → reading history.** Follow output only if already at the bottom before insertion. After scrolling up, preserve the visible message and offset even on reflow. Offer an explicit return to latest. Keep the composer and focused controls usable without forced scrolling.

Cancel A during approval, start B, then deliver A’s late chunk and finish. B must retain its own controls, status, announcements and copy target. Scroll up through a bilingual code burst, return, disconnect, retry and finish. Check the exact copied text and a quiet transcript after completion.

#### Generated images

When a finished job leaves a blank frame, separate job completion from display readiness. Reserve the image slot and keep an accessible waiting label until that result decodes successfully (Web `img.decode()` or the host’s ready signal). Recheck [ownership](#request-ownership) after the await, per image. Skip the transition for cached results or reduced motion. On missing or corrupt data show a text fallback and retry retrieval where supported. Keep other results usable. Release obsolete decoders and object URLs when safe. Test slow decode, a broken image, cancellation and an old result arriving beside a new one. Only the current decoded image should appear.

For the list, conversation and preview traces, see the [offline replay and case sources](../reports/197.md).

## 3. Optional adapters

Use only adapters that address the observed problem and fit the selected material.

### Tactile button feedback

Distinguish Save from Cancel by grouping, label weight and the existing primary variant. Keep frequent toolbar commands quiet and immediate under the [Motion Frequency Gate](motion-libraries.md). If the design already uses elevation, drop the primary's contact shadow on press and restore it on release. Leave the secondary flatter. Change the inner face only. Keep an independent focus ring on the stationary hit target.

Measure that target and its neighbor at rest, pressed, busy, disabled, failed and ready to retry in light and dark. Press, drag outside and release for zero actions. Retry by keyboard and tap. For single-submit work, guard the submit path as well as the button during loading. A second activation must produce no extra write. Keep the accessible name and space for the longest state, announce progress separately and restore retry on failure. Preserve intentionally concurrent edits.

- **Use / exclude:** Use for an unclear press/release on a real action. Flat and terminal variants may use only existing active contrast/border feedback; do not add bevels to make them look expensive.
- **Tokens / states:** Reuse the button variant's surface, border, focus and press tokens. Preserve box geometry through default/hover/focus/pressed/loading/disabled. If a material needs contact/ambient layers, reuse its surface roles and crossfade opacity; do not animate shadows.
- **Interruption / access:** Pointer cancel, drag-off and release restore the right state without firing an extra action. Enter/Space and touch get equivalent feedback, immediate focus remains visible, disabled/loading follows existing semantics. Do not delay the action for a press animation.
- **Fallback / verify:** Immediate state colour/border changes work without transforms, layers or motion. Check rapid repeat, cancel, keyboard, touch and reduced motion; ensure no layout shift or new action handler behavior.

### Pointer-safe submenu travel

Use the existing menu's intent handling only when a pointer crossing closes a branch or opens the wrong sibling. Leave short click-open menus immediate. Do not add a new menu or dependency for this fix. Keep the component's timing policy. Tune from observed accidental opens and reading cost. Sample delays are starting points.

| Input | Result |
| --- | --- |
| Fast pass, then a stationary hover | Cancel an uncommitted open on pass-through. After dwell open the current target even without another movement. |
| Diagonal travel through a sibling or gap | From the last point in the active row to the two corners of the child's **near** edge, protect only motion closing the distance within that triangle. Use its right edge for a left-opening child, left edge for right-opening. Use actual [placed bounds](#available-space-and-scrolling). Never cover adjacent controls with an invisible hit target. |
| Child entered, direction reversed or movement stopped | End protection on entry or reversal. Bound it even when stationary. Recheck the row under the pointer at expiry. Deliberate same-group switches can use the component's faster warm state. Reset it on group exit. |
| Brief leave, then re-entry | Allow a short close grace period. Re-entering the trigger or child cancels it. New intent invalidates earlier open, switch and close callbacks. Clear timers on dismissal, cancellation and unmount. Check the current owner before committing any delayed change. |
| Keyboard, click or touch | Bypass trajectory and delays. Preserve arrows, Enter, Escape and [focus return](#choose-an-overlay-by-its-content-and-task), with immediate visible focus. Use explicit tap to open and close. Keep this path if geometry is unavailable or motion reduced. |

Replay diagonally in both directions, switch rows rapidly, leave and return before closing, then wait past every old deadline. Only the latest target may remain open. Activate once and verify that Escape from each open depth restores the matching trigger. A clipped last row calls for a space check instead.

### Drag target and cancellation

- **Use / exclude:** Use where drag/reorder already exists but the drop location or cancellation is unclear. Do not introduce drag as a styling feature. A non-drag keyboard/touch action remains available through the existing interaction contract.
- **Lift and target.** Record item ID, original neighbours, selection and focus. Capture the pointer on the handle. Preserve real order and geometry during preview. Mark the current insertion boundary and announce pickup and target changes. On reversal recompute against the actual list, excluding the lifted row. A line and position text suffice even without motion.
- **Drop and cancel.** Commit once on valid release. On Escape, pointer cancellation, lost capture before release, hiding or invalid drop, clear the preview and release capture. Restore order, selection and focus without rolling back unrelated data updates. Ignore a late release. A failed save restores the original position and reports the failure. Announce the result and keep focus on the same item.
- **Fallback / verify.** Keyboard users can pick up with Space, choose with arrows, drop with Enter or cancel with Escape. Existing Move up/down actions also work for touch without dragging. Try first and last positions, reverse across the starting row, drag outside, cancel and repeat with reduced motion. Verify no write on cancel, one write on drop, and no fake undo of an irreversible operation.

### Surface layers and themes

- **Use / exclude:** Use only when a style already calls for surface depth and actual controls lack separation. Keep flat/terminal surfaces flat. Do not add liquid refraction, background sampling, blend-mode text, Halo, or invented product/browser illustrations; gates 29, 47a, 47c and 84 still apply.
- **Tokens / states:** Reuse canvas, raised surface, border, contact/ambient shadow and on-surface roles for light/dark and disabled/focus states. Keep text on a predictable readable surface. In airy-glass, retain the material contract of the project's `DESIGN.md` (its colourway dial, which surfaces may blur, its opaque fallback and layer limits); do not hand-edit palette hex values.
- **Interruption / access:** Theme switches keep focus, selection and readable text immediately. Crossfade decorative layers with opacity only if useful; reduced motion switches immediately. Pointer, keyboard and touch retain the same control hit targets.
- **Fallback / verify:** Use the design's opaque surface when `backdrop-filter` is unsupported or unsuitable. A parsed CSS feature does not establish performance or contrast over an unknown background. Check text/boundary contrast on actual worst-case surfaces in both supported themes, disabled/focus states, fallback and reduced motion. Measure before claiming smoothness or speed.

### Local visual effects

First try the real task with decoration off. Keep the same copy, theme tokens, layout, selection, visible errors and accessible actions. If ordinary contrast or spacing solves it, stop. A showcase treatment needs an explicit purpose, room in the [Focal Budget](information-hierarchy.md) and permission under the [frequency and licence rules](motion-libraries.md). Keep high-frequency tables, body text and dense navigation free of embellishment. A gallery is never the desktop default. Preserve [anti-slop](anti-slop.md) gates 2a, 15, 29 and 33. A request for light grants no waiver, new dependency or media rights.

| Symptom and fit | Smallest change and static path | Reject or retest |
| --- | --- | --- |
| 003 · Dither / ASCII obscures a promotional image | For licensed, nonessential media only, sample luminance into a small palette or character densities. Tune grid and threshold separately. Keep the original, alt text and reset. | Skip diagrams, text and meaningful pixels. At thumbnail size or with graphics off, revert to the source if the subject disappears. |
| 004 · Corners form wedges around a nested preview | Use the existing inner token if specified. Otherwise apply DA4 per adjacent pair using actual edge separation (border plus inset). Clamp `max(0, outer radius − gap)`. For 12 with a gap of 4 use 8, then 0 across another 9. | Unequal insets need separate horizontal and vertical checks at each corner. Preserve circles and pills. Avoid global overrides. Compare ordinary corners, focus and clipping before trying continuous curvature. |
| 006 · A document cover gives no clue it opens | Keep the title and Open link visible. A page edge can lift on hover or focus. Return to the original cover on exit. A static edge suffices. | Skip file tables. Press Enter or tap once to open, without a preview step. |
| 013 · A rare start action lacks acknowledgement | Show the real status immediately. Optionally send one crisp ripple from the source within the decorative area, then remove it. A stationary keyline and status suffice. | Skip repeated focus, frequent commands and full-screen distortion. Refocus and retry quickly. Never stack waves or imply completion. |
| 018 · A collectible or identity card needs a material cue | Limit pointer tilt to the artwork. Put details behind an explicit button usable by touch and keyboard, with a flat disclosure fallback. Keep entitlements readable. | Skip routine records and device sensors. Reverse twice, verify a single visible face, move focus before hiding either face and exclude the hidden side from tab order. |
| 021 · A small exhibition loses its current object | Keep the active item sharp and labelled. Vary depth on peripheral artwork only. Offer Previous and Next plus an ordered flat list with the same selection. | Skip depth in search results and under reduced motion. Step by keyboard and touch, switch to the list and check order, selection and reachability. |
| 034 · Edge light crosses the featured card's copy | Keep a static emphasis stroke. On deliberate inspection let one short wave travel along its edge. Mask the interior completely. Leave the same action row undecorated. | Skip busy lists and competing highlights. Enter and leave rapidly, disable enhancements, hide and restore. Check the error, focus ring and full click target against the unlit control. |

**Boundary.** Keep plain backgrounds plain. Apply the [material decision](desktop-materials.md#material-decision) independently. Local Web filters affect page content only, including in a Tauri WebView. Treat its window separately. Use supported host borders and drawing primitives in GPUI, AppKit and Native Shell. A CSS flip or shader needs its own capability check and native alternative. Never start capture for decoration, patch GPUI or add a competing composition target on the same window.

**Stop conditions.** Build the static path first. Paint decoration behind the content or clip it to a separate edge band. Keep the control stationary. Exclude decoration from hit testing, focus order and accessible names. Check both themes at peak intensity with the longest label, focus and error visible together.

- No filter, missing renderer, lost context or over budget → drop the costly pass and return to the static path. Retain the original media. Verify on the target before quoting performance.
- Reduce Motion → stop CSS and scripted movement immediately, keep otherwise permitted materials. High Contrast, Reduce Transparency or OLED → respect the effective opaque palette, remove transmissive layers and use solid outlines. Check changes while active.
- On leave, cancellation, offscreen or page hide, retire the effect. Cancel animation handles, frame requests and timers. Stop video processing. On return, recheck eligibility and require a fresh trigger for one-shots. Unmount also disconnects observers, removes listeners and releases buffers and textures. Check no drawing continues at rest.

### Corners and icons: reuse existing owners

DA4 owns nested-radius relationships and optical alignment; DA8 and [design-system-core.md](design-system-core.md) own icon drawing/semantics. Use the existing radius/icon tokens and states, with normal usable radii as the fallback. Continuous-curvature CSS is deferred unless explicitly needed and verified for the target. Do not add another radius gate, redraw an icon family, or change hit targets for polish. Check rendered size, focus, touch and reduced motion; these details need no animation by default.

## 4. Verify and report within the evidence

Run [implementation.md](implementation.md) section 5 and the existing anti-slop review. For each selected row, record runtime checks for its states, interruptions, keyboard/touch, reduced motion and fallback. Compare before/after with the same content, viewport, state and scroll position. If a browser, state or input method was not exercised, name that check as unverified; a screenshot cannot establish dynamic behavior.

Report the applicability sheet, token/component changes, preserved behavior, existing waivers and evidence paths. No new gate ids, detector rules, tiers, waivers or exit codes originate here. A static/reference test proves package connectivity or a stated contract only. Evals schema validation is not model execution; recorded fixtures are not provider runs; perceived polish remains a hypothesis until an actual comparison and human review support it.

## Sources and limits

Mechanisms were paraphrased and adapted from [Jakevin's secondary synthesis of Kubai's design tips](https://x.com/jakevin/status/2120416309859021185), read 2026-11-11; original implementations, source parameters and product claims were not independently verified. No source code or article text was copied. This reference selects style-compatible mechanisms and leaves source-specific decoration out.

Standards checked 2026-11-11: [CSS Text Level 4](https://drafts.csswg.org/css-text-4/) for wrapping choices and [CSS Fonts Level 4](https://drafts.csswg.org/css-fonts-4/) for font-dependent tabular figures. [CSS Conditional Level 3](https://drafts.csswg.org/css-conditional-3/) defines `@supports`; it tests CSS support, not usability or performance. [Media Queries Level 5](https://drafts.csswg.org/mediaqueries-5/) defines reduced-motion preference, and [Filter Effects Level 2](https://drafts.csswg.org/filter-effects-2/) describes `backdrop-filter`; the opaque baseline still needs to work.

Interaction references: the [APG Tooltip pattern](https://www.w3.org/WAI/ARIA/apg/patterns/tooltip/) (which notes work in progress) and [modal dialog pattern](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/). Draft syntax and patterns do not prove target-browser support. Use feature detection and runtime verification; no minimum browser versions are claimed here. Continuous-curvature features remain deferred.
