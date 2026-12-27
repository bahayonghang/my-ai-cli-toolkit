# Find a UI problem / 从界面问题查起

Use the user's words to pick the **first failing step** below. Start with one guide. Follow a second link only for a separate symptom. Read the project Design Contract, relevant component, real content and input path. Compare the same state before and after. Keep existing style, controls, data and semantics unless the user authorized a specific change.

For diagnosis or lookup, write nothing. Give evidence and impact, separate the suspected cause from observed facts, name what stays, the smallest intervention, when to skip it, a cheaper fallback and a reproducible check with expected and actual outcomes. Label any missing observation. For edits return to [Restyle](../SKILL.md#restyle-branch) or [Build](../SKILL.md#build-and-contract).

## Motion

**动效** · 切换跳动 / [abrupt reversal or bounce](craft-polish.md#state-motion-and-interruption) · 返回丢位置 / [list to detail](craft-polish.md#returning-to-a-list) · 拖动取消错位 / [drag cancellation](craft-polish.md#drag-target-and-cancellation) · 删除失败 / [delete and restore](craft-polish.md#deleting-an-item) · 滚动被锁 / [scroll-driven stories](craft-polish.md#scroll-driven-stories) · 数字回跳 / [stale or duplicated digits](craft-polish.md#changing-numbers).

Check the last valid state and focus first. Consult [motion libraries](motion-libraries.md) for frequency, dependencies, reduced motion and GPUI translation.

## Interaction

**交互** · 悬停误切 / submenu closes across a gap → [pointer travel](craft-polish.md#pointer-safe-submenu-travel). 提示不能操作、键盘失焦 / inaccessible help or lost focus → [overlay choice and focus](craft-polish.md#choose-an-overlay-by-its-content-and-task). 末项被挡 / clipped menu, drawer or dialog → [available space and scrolling](craft-polish.md#available-space-and-scrolling). A drag changes the wrong order → [drop targets](craft-polish.md#drag-target-and-cancellation).

### Worked example / 子菜单跨缝误关

Consider a right-opening menu at 100% zoom. Its parent ends at x=160 and the submenu starts at x=168. In this example, a diagonal mouse path crosses x=164 and the parent closes synchronously on leave. The submenu disappears before entry. Clicking or using the keyboard already works. This distinguishes the gap from a failed command or clipped panel.

Keep the trigger, layout, delays for other menus, keyboard handling and command IDs. Use the existing menu's directional safe area for this parent and current submenu rectangle only. Cancel protection on reversal, dismissal or unmount. A global delay would also slow deliberate sibling changes. If the submenu stays open but its last row is clipped, skip this fix and test overlay placement instead.

Replay at x=164 toward the last row. The predicted result is an open parent and exactly one activation. Mirror the placement, zoom in, reverse toward a sibling, then press Escape. The sibling should respond immediately and dismissal should return focus to the trigger. On touch or a host without pointer geometry, retain explicit activation and keyboard navigation. This is a worked trace. Record the actual result in the user's host before calling the fix verified.

## Components

**组件** · Unclear submit, failed save or a switch with no feedback → [component states](design-system-core.md#4-component-rules). A pending job, cancelled request or streaming reply continues painting → [loading and streaming](craft-polish.md#numbers-loading-and-streaming-content). Inspect the event and its owner before tuning [motion](#motion).

## Typography and layout

**排版与布局** · Mixed-script filenames collide or prices clip → [typography](typography-system.md). Crowded groups → [spacing](spacing-gestalt.md). Competing metrics → [hierarchy](information-hierarchy.md). A collapsing workbench rail loses selection → [sidebar architecture](sidebar-architecture.md). If only contrast fails, continue to [visual effects](#visual-effects).

## Visual effects

**视觉效果** · Desktop glass or an unreadable selection → [desktop material decision](desktop-materials.md#material-decision), then only the affected adapter. Windows GPUI has a [native verification protocol](gpui-windows.md). For a local Web effect use [surface layers](craft-polish.md#surface-layers-and-themes). For colour-only requests go straight to [the colour branch](../SKILL.md#colour-branch). Check readability without enhancement and with complex content before adding effects.
