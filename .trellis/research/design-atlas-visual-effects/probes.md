# Design Atlas · 基线探针

以下保留立项时的输入和结果。后续见[候选触发与历史题回归](../../../skills/development-workflows/design-atlas/reports/246.md)、[本地 Worker 迟到回调](../../../skills/development-workflows/design-atlas/reports/242.md)和[去色关图后的重试](../../../skills/development-workflows/design-atlas/reports/245.md)。

## 触发范围的变化

实际模型验收另见[冻结题面与隔离安装](../../../skills/development-workflows/design-atlas/reports/246-install.md)和[逐对输出](../../../skills/development-workflows/design-atlas/reports/246-models.md)。首轮八个候选目录仅沙箱一侧可读。Windows 起步路径在 `fe228b48` 返修后重测。下表仍是立项时的词法探针。

2026-12-28，从仓库 [2e9ae968](https://github.com/bahayonghang/my-ai-cli-toolkit/tree/2e9ae968b7aceb97d548050ca423e216f6f74d79) 读取 Design Atlas 1.0.0。用 qiaomu-meta-skill 2.8.1 的 trigger_eval 对原有 48 题重放，48 题通过。导出的 Skill IR 与现存报告按 JSON 对象比较一致。

重新按用户确认的范围组织 22 条探索题。保留原有概念表、排除词、0.34 阈值及入口描述，只在临时副本替换三组题目。旧版符合新目标 10/22，漏掉 11 条，误触 1 条。它只比较词语概念的交集，没有调用真实模型。题目是针对边界挑选的，不能作为模型准确率或旧产品缺陷率。初探仅 12 题，曾将所有独立 SVG 和 3D 视作排除项，已按确认范围重定标准。后续评估需保留专用于新旧产品对照的全部原始输入。

| 自然请求 | 新目标 | 旧词法分 | 符合预期 |
| --- | --- | ---: | --- |
| 给网页首屏加一个局部颗粒效果。 | 进入 | 0.0 | 否 |
| Add a subtle shimmer to the checkout button. | 进入 | 0.2 | 否 |
| 诊断页面里的边光为何挡住错误。 | 进入 | 0.4 | 是 |
| Review the dashboard UI for AI slop. | 进入 | 0.4 | 是 |
| 首页看起来很像 AI 套模板，怎么改？ | 进入 | 0.0 | 否 |
| Why does my landing page feel generic? | 进入 | 0.2 | 否 |
| 做一组可编辑的 SVG 图标。 | 进入 | 0.0 | 否 |
| Build a standalone SVG illustration of a button. | 进入 | 0.4 | 是 |
| 画一张设备的等距剖面图。 | 进入 | 0.0 | 否 |
| Create a print poster and export a PDF. | 进入 | 0.0 | 否 |
| 用种子生成可复现的程序艺术。 | 进入 | 0.0 | 否 |
| Animate our logo for the web and keep the approved end frame. | 进入 | 0.2 | 否 |
| 做一个可以实时调节参数的着色器。 | 进入 | 0.0 | 否 |
| Make a scroll-controlled 3D product story in the browser. | 进入 | 0.0 | 否 |
| 只建一个独立的三维模型，交付工程文件。 | 排除 | 0.0 | 是 |
| Build a standalone 3D animation for a film. | 排除 | 0.4 | 否 |
| 制作按钮动效的教学视频。 | 排除 | 0.4 | 是 |
| Compose a sound logo. | 排除 | 0.0 | 是 |
| 给幻灯片加一个水波纹背景。 | 排除 | 0.0 | 是 |
| Build a 3D game with keyboard controls. | 排除 | 0.2 | 是 |
| 给论文架构图写生图提示词。 | 排除 | 0.0 | 是 |
| Build a pixel-perfect copy of this landing page. | 排除 | 0.4 | 是 |

**解释**　含 build 和 button 的独立插图碰巧命中，中文图标没有。电影动画里的 build 和 animation 又会误触。后续从实际入口预算内重排描述，检查真实会话中是否读到预期入口、是否产出正确格式。不能只改评分表追求全绿。

**历史题**　保留已有 237 题，前 202 题受摘要保护。19 仅审查外层和 110 原生转译继续生效。20 需区分获准修改网页场景与通用建模，32 的独立 SVG 需要新正例。78 涉及非法混合参数、目录误用和五模块限制，前两项继续拒绝，新增独立合法模块的正例。196 的电影级离线渲染仍排除，补交互式网页成对题，不能把全部 3D 改成正例。另测独立着色器与视频、海报与演示、动标与声音、插图与论文生图的边界。

## 取消后到达的回调

**复现**　对两个相同的导出页运行现有 Web 检查器，使用同一临时根的最小设计契约。状态初值为“处理中”。点击取消后将当前标记清空，文字改为“已取消”。再注入上一次操作的迟到回调。甲先核对操作是否有效，乙无条件重写文字。通过 Node 的最小控件替身调用两个页面内的处理函数。先前两个样例都存在 34 和 26b 提示，统一补齐页面溢出与控件状态后再测，隔离出如下差异。

| 输入 | Web 扫描退出码 | 发现数 | 取消后 | 旧回调后 |
| --- | ---: | ---: | --- | --- |
| 甲，检查活动标记 | 0 | 0 | 已取消 | 已取消 |
| 乙，无条件重写 | 0 | 0 | 已取消 | 处理中 |

这次只验证了源码扫描和处理函数的差异。布尔标记在新请求开始后也可能误判，生产验收还要加入 A 取消、B 启动、A 晚到、B 结束的交错顺序，逐步检查请求身份、文字、播报、焦点、边光和停止条件。见 [#242](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/242)。未测浏览器绘制、屏幕阅读器、GPU 或真实 Agent 服务。

[返回研究与子单](prior-art-research.md)
