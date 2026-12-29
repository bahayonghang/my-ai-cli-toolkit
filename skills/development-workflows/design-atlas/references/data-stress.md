# Can the user still act on the right record?

For a data-dependent symptom in Problem, Audit or Restyle, replay the affected task. Start with the user's target and how they distinguish it. Read the Design Contract and trace the relevant fields from the existing input to the rendered row, copy action and command destination.

For clipped identifiers, state your assumption in the reply. Give the longest observed length and distinguish a display threshold from a business limit. When the source sets no maximum, say so and explain what range you tested.

## Change the input

Use existing demo inputs or an isolated copy with a local response fixture. Use synthetic values. Respect masking, permissions and copy restrictions. Keep tests, evidence and any copy buffer outside the user's project. Compare its directory and file list and bytes, including backups, before and after read-only work. Never send a live write, put test switches in production or present local feedback as a completed transaction.

Record each field's source, units, missing-value meaning and known limit. Where a limit is unknown, label a plausible assumption and its basis. Hold the component, CSS, viewport, theme, locale, filter, selection, scroll and input method fixed. Wait for fonts and record bounds before automation can scroll. Replace only the input. Try an ordinary batch, long Chinese and English titles, same-prefix IDs differing at the tail, missing beside zero, a count crossing a digit boundary, a single record and an empty source. Isolate one change when attributing a failure.

## Follow the action

- **Rows present.** For normal, multiple and single rows, choose a target from the input first. Can users distinguish it before activation? Reach it by keyboard. Compare the exact copied value and the ID actually opened or submitted with the source ID. A matching label or toast proves neither. Wrap text needed to compare rows. Elide shared text only when the distinguishing part stays visible. For occasional detail offer [full text](typography-system.md#distinguishing-similar-identifiers) by keyboard and touch. Hover alone is insufficient.
- **Movement.** During a count update, loading or error, track the [same action](typography-system.md#moving-click-targets) by ID, coordinates and focus. In a safe demo, activate at the old point and inspect the destination. Record intentional expansion separately. A changed height alone does not establish a misclick.
- **No rows.** Empty the source after a selection. Expect an empty state and no stale row actions. Skip copying. Separately filter a populated source to no matches. Clear it and compare the restored IDs, order and position with the initial view.
- **Failure.** Fail a current request with a nonempty query. Retry by keyboard and verify retained input, intended selection, result and focus. For overlapping searches hold A, send B, finish B, then release A. Try a late success and a late failure. Check B's records, actions, focus and feedback before and after, including transient announcements. Trace [request ownership](craft-polish.md#request-ownership) if an old response intervenes.

Report the starting state, input, event order, expected and observed target, effect and working control. A screenshot can show clipped text. Mark unobserved copy, destination, recovery or timing as unverified. After an authorized fix, repeat from the same start and retain the stable control.
