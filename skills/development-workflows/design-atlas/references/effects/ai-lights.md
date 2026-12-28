# Light only the current request

For “取消后还亮”, first identify the task owner. In a review, trace cancellation, retry, response delivery, focus and live text with the effect off. Report where state first diverges. Only edit the requested surface. An authorized integration should record the trigger, stop conditions and fallback in the host [effects module](../design-modules.md#visual-contract-v1).

## Start and edit

Follow [Start a work](../effects.md#start-a-work) with `effects scaffold ai-lights --out <new-directory>`. Open `index.html` offline. [Tideprint](../../assets/effects/starters/ai-lights/manifest.json) is an original exercise. A local worker compares 24 hourly observations. Delivery waits for an explicit receipt so you can reproduce an out-of-order reply. In production, connect the actual service callbacks and remove the manual test controls.

1. Start A. Once the result awaits receipt, cancel. Cancellation invalidates the active identity and terminates running computation. The exercise retains at most one already-computed, undelivered reply.
2. Edit the readings. Retry as B. Choose 补送 A while B awaits receipt. The event history may note a discarded reply. Preserve B’s text, actions and keyboard path. Inspect live region mutations as well as the visible heading.
3. Choose 接收 B. Check B’s maximum and range against the edited values. Repeat with an invalid reading, then fix it and retry. Also deliver A after B has finished.
4. Adjust `--accent` in `tide.css`, `pulseMs` in `tide.js` and initial readings in `index.html`. Record the actual choices in `manifest.json`. Hand off the complete edited folder. Reopen it offline. Include the script-free instructions in `guide.html` and explain JavaScript and local Blob Worker requirements.

## Keep the cue optional

Use an immutable identity per attempt. Check it before **every** progress, error and result mutation. Invalidate it before stopping work. Tie one brief edge cue to the deliberate start. Leave the busy queue quiet. Derive no state, percentage or result from an animation, elapsed duration or generic busy flag. Keep a single atomic status, a stable cancel/retry control and explicit error text outside the decorative layer. Disable pointer handling on that layer and hide only decoration from assistive technology.

Check lights off, reduced motion, forced colours, interruption, hidden page, navigation back, removal and idle. Stop the cue on any terminal state. Restore an operable state without replaying old feedback. [The faulty control](../../reports/242.md) passes the same source scan while accepting a stale reply. Verify actual transitions before making a claim about ownership.

For native surfaces preserve the stack’s events, cancellation, accessibility and idle limits. Stop rendering when inactive or detached. Follow [cross-stack motion](../motion-libraries.md), including GPUI Track B (at most one idle frame per 60 seconds in release). Verify the changed native window separately.
