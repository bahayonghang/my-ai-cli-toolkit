# Find a UI problem / 从界面问题查起

Use the user's words to pick the **task step** below. Start with one guide. Follow a second link only for a separate symptom. Use the available Design Contract, component, real content and input path. Compare the same state before and after edits. Keep existing style, controls, data and semantics unless the user authorized a specific change.

**模板味、太 AI / looks generic** → use [read-only diagnosis](anti-slop.md#read-only-diagnosis) for the task in question. A familiar layout can be worth keeping. If a claim contradicts project evidence, use the [conflicting claims report](anti-slop.md#conflicting-claims). Include open scanner IDs and grades in the reply and one retest per cause.

For diagnosis or lookup, write nothing. Separate the suspected cause from observed facts. Give evidence, impact, what stays and a reproducible check with expected and actual outcomes. Label any missing observation. If the task works, explain why no change is needed. For a reading or lookup layout, include the trade-off in your reply. Explain what a prominent promotion or competing action would help or displace for this audience. Check the first usable control and the return to the original results. For a defect, give the smallest intervention, when to skip it and a cheaper fallback. For edits return to [Restyle](../SKILL.md#restyle-branch) or [Build](../SKILL.md#build-and-contract).

If the question names a design system or needs a published guideline, consult the relevant [offline reference](systems.md). Resume diagnosis with its scope and limits. Skip this lookup for ordinary questions.

For multiple symptoms in the same task, compare the offline [workbench](../assets/reference/field-studio/workbench.html) or [conversation](../assets/reference/field-studio/conversation.html). Use [the replay steps](../reports/204.md) to isolate layout shifts and stale replies. These Web examples simulate requests and use local data.

## Motion

**动效** · 切换跳动 / [abrupt reversal or bounce](craft-polish.md#state-motion-and-interruption) · 返回丢位置 / [list to detail](craft-polish.md#returning-to-a-list) · 拖动取消错位 / [drag cancellation](craft-polish.md#drag-target-and-cancellation) · 删除失败 / [delete and restore](craft-polish.md#deleting-an-item) · 滚动被锁 / [scroll-driven stories](craft-polish.md#scroll-driven-stories) · 数字回跳 / [stale or duplicated digits](craft-polish.md#changing-numbers).

滑杆松手后读数漂移、难停在默认值 / a slider drifts or misses its default → [continuous value](motion-patterns.md#continuous-value). 连点时指示块跳动 / the segment marker jumps → [segments](motion-patterns.md#segments-and-switches). 复制后按钮变宽 / the button resizes after Copy → [confirm in place](motion-patterns.md#confirm-in-place). 只能长按才能完成 / holding is the only way → [press and hold](motion-patterns.md#press-and-hold).

Check the last valid state and focus first. Consult [motion libraries](motion-libraries.md) for frequency, dependencies, reduced motion and GPUI translation.

## Interaction

**交互** · 悬停误切 / submenu closes across a gap → [pointer travel](craft-polish.md#pointer-safe-submenu-travel). 提示不能操作、键盘失焦 / inaccessible help or lost focus → [overlay choice and focus](craft-polish.md#choose-an-overlay-by-its-content-and-task). 末项被挡 / clipped menu, drawer or dialog → [available space and scrolling](craft-polish.md#available-space-and-scrolling). A drag changes the wrong order → [drop targets](craft-polish.md#drag-target-and-cancellation).

停靠时正常，覆盖后选中项看不清、菜单用错色或按 Esc 关了两层 / panel and detached menu → [docked and overlay themes](sidebar-architecture.md#docked-and-overlay-themes).

### Worked example / 子菜单跨缝误关

Consider a right-opening menu at 100% zoom. Its parent ends at x=160 and the submenu starts at x=168. In this example, a diagonal mouse path crosses x=164 and the parent closes synchronously on leave. The submenu disappears before entry. Clicking or using the keyboard already works. This distinguishes the gap from a failed command or clipped panel.

Keep the trigger, layout, delays for other menus, keyboard handling and command IDs. Use the existing menu's directional safe area for this parent and current submenu rectangle only. Cancel protection on reversal, dismissal or unmount. A global delay would also slow deliberate sibling changes. If the submenu stays open but its last row is clipped, skip this fix and test overlay placement instead.

Replay at x=164 toward the last row. The predicted result is an open parent and exactly one activation. Mirror the placement, zoom in, reverse toward a sibling, then press Escape. The sibling should respond immediately and dismissal should return focus to the trigger. On touch or a host without pointer geometry, retain explicit activation and keyboard navigation. This is a worked trace. Record the actual result in the user's host before calling the fix verified.

## Components

**组件** · Keep the [component states](design-system-core.md#4-component-rules). 看不出何时保存 / switch or checkbox → [choice and commit](craft-polish.md#choice-and-commit). 按下时移位 / button shifts → [press feedback](craft-polish.md#tactile-button-feedback). 保存失败、撤销或通知 / missed error or undo → [feedback and recovery](craft-polish.md#feedback-and-recovery).

When cancelled work keeps updating the view, check [loading and streaming](craft-polish.md#numbers-loading-and-streaming-content) and identify [which request owns the update](craft-polish.md#request-ownership) before tuning [motion](#motion).

- 长数据点错行、筛空或重试串单 → [record identity and recovery](data-stress.md).
- 等待闪屏、空态误导 → [list waiting and empty states](craft-polish.md#list-waiting-and-empty-states).
- 流式回复跳行、审批串到下一轮 → [conversation and approval](craft-polish.md#conversation-and-approval).
- 任务结束却没有图 → [generated images](craft-polish.md#generated-images).

## Typography and layout

内外圆角别扭、文字贴边、菜单层级不清、图标轻重不一、首屏记录太少 / [compare like roles](spacing-gestalt.md#compare-like-roles). Match size and state, locate the task cost and keep differences that explain a choice.

**排版与布局** · 混排断行、单位落单 / [mixed-script line breaks](typography-system.md#mixed-script-line-breaks) · 文件名难辨、金额被截 / [similar identifiers and clipped prices](typography-system.md#distinguishing-similar-identifiers) · 加载后点错行 / [moving click targets](typography-system.md#moving-click-targets) · 密表扫读困难 / [dense records](information-hierarchy.md#dense-records).

全角句号偏心、短语拆行、间距重复 / [offline comparison](../assets/reference/mixed-script/index.html).

首屏换字、英文页多下载字体 / [font swaps and transfer](typography-system.md#font-swaps-and-transfer).

同为 16px，代码偏大或上下错位 → [inline code size and baseline](typography-system.md#inline-code-size-and-baseline).

For group spacing use [spacing](spacing-gestalt.md). Competing metrics → [hierarchy](information-hierarchy.md).

设置说明归属不清、长回复难读 / [dense workbench hierarchy](typography-system.md#dense-workbench-hierarchy) · [离线交接台](../assets/reference/dense-hierarchy/index.html).

侧栏挤走目标 / collapse moves the active tool → [sidebar geometry](sidebar-architecture.md#sidebar-geometry). 窄屏丢失选择、目录或焦点 / lost selection, outline or focus → [narrow navigation](sidebar-architecture.md#narrow-navigation). If only contrast fails, continue to [visual effects](#visual-effects).

## Visual effects

For a technique lookup or an explicit artwork request use [visual effects](effects.md). A UI review covers only the surrounding controls, embed accessibility, interaction and fallback. Keep the work itself intact.

**视觉效果** · Desktop glass or an unreadable selection → [desktop material decision](desktop-materials.md#material-decision), then only the affected adapter. For mixed GPUI and NSH workspaces, check each shipped target separately.

- Windows GPUI 整窗像实色板，或只有导航选中行发灰 / flat window or faded selection → [Mica diagnosis](gpui-windows.md#mica-diagnosis).
- 覆盖内容后才看不清 / contrast fails only over content → [panel scope](sidebar-architecture.md#docked-and-overlay-themes).
- Local Web effect → [surface layers](craft-polish.md#surface-layers-and-themes). For colour-only requests go straight to [the colour branch](../SKILL.md#colour-branch). Check readability without enhancement and with complex content before adding effects.

边光盖住文字、卡片只能悬停预览、内角不齐 / edge light obscures copy, hover-only previews or uneven corners → [local visual effects](craft-polish.md#local-visual-effects). Compare the feature card with an action row carrying the same content.
