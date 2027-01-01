# Interactive Essay

面向**交互式/可视化技术博客、探索式解释（Explorable Explanations）与内嵌教学微组件**的工程化 Skill。把 Sam Rose（`@samwho`）的 24 条一线避坑清单、浏览器渲染管线/主线程预算资料与经典探索式教学原则，收束为可执行的 `IE01–IE14` 门禁与零依赖 Python 校验/审计工具。

## 解决什么问题

AI 很容易写出“看起来能动”的交互式博客，但往往同时踩中以下工程坑：

- 用 `requestAnimationFrame` 在主线程逐帧改动普通 DOM/SVG，或每帧用 `innerHTML` 全量重建整块 SVG；
- `<canvas>` 调整尺寸清空画面后未同步重绘、忽略 `devicePixelRatio` 与缩放/跨屏 DPR 动态变化；
- 滚出视口后动画仍在后台空转，重计算堵死主线程；
- 控件摆在可视化上方或被可变行高解释文字顶动，手机端手指挡图、按钮双击误缩放、宽图劫持纵向滚动，拖出边界就断拖；
- 只靠红/绿颜色表达状态导致色盲失读，忽略 `prefers-reduced-motion` 与无障碍树核验；
- 盲目塞入重型图表或动效库，削弱对细节和离线可维护性的掌控。

## 三种模式与适用边界

| 模式 | 适用场景 | 副作用 |
| --- | --- | --- |
| `plan` | 动手前设计 **Essay Blueprint**、**Widget State Contract** 与 **Rendering Medium Ladder** 选型 | 纯只读，不改代码 |
| `build` | 在单文件 HTML、Vite/TS SPA 或 MDX/Astro/Next.js 宿主中以零重库原生 Web 方式落地或重构微组件 | 按授权编写目标代码并跑 `audit` 门禁 |
| `audit` | 对现有交互文章/教程网站执行 `IE01–IE14` 离线静态体检（及可选 Playwright 实屏检查） | 默认纯只读，仅在显式要求时修复 |

不适用场景：离线审阅报告与 BI 看板请用 `html-artifact`；产品 UI `DESIGN.md` 契约与独立插图/3D 场景请用 `design-atlas`；导出 MP4 视频请用 `code-video`；Typst 幻灯片请用 `touying`；统计图请用 `academic-figure`；纯文字去 AI 味润色请用 `renhua`。

## 安装与使用

仓库本地联动安装（推荐）：

```bash
just install-projects
```

或使用 Skills CLI 按仓库路径安装：

```bash
npx skills add bahayonghang/my-ai-cli-toolkit --skill interactive-essay
```

### 自然语言触发示例（Natural Examples）

你可以直接这样说：

- `用 interactive-essay 的 plan 模式规划一篇讲二分查找与哈希冲突的交互式博客，产出 Essay Blueprint，暂不写代码。`
- `Build an embedded persistent inline SVG widget for our Vite/TypeScript MDX essay using zero heavy libraries and passing IE01-IE14.`
- `请用 interactive-essay audit 模式只读体检 ./src 目录下的交互教程微组件，输出文件与行号及 missing evidence。`

## 零依赖 CLI 速查（Verification Commands）

依赖 Python 3 标准库（无 npm / pip 强依赖）；可选安装 Playwright 以启用 `audit-runtime`。Windows PowerShell 请先设 `$env:PYTHONUTF8 = '1'`。

```bash
# 1. 校验 Essay Blueprint JSON
python skills/docs-writing-publishing/interactive-essay/scripts/interactive_essay_cli.py validate blueprint.json --json

# 2. 离线静态扫描 IE01–IE13（含 IE14 runtime_missing_evidence 清单）
python skills/docs-writing-publishing/interactive-essay/scripts/interactive_essay_cli.py audit ./src --json --output audit-report.json

# 3. 可选双视口实屏检查（缺少 Playwright 时诚实输出 missing_evidence）
python skills/docs-writing-publishing/interactive-essay/scripts/interactive_essay_cli.py audit-runtime http://127.0.0.1:4173/#/labs/demo --viewports 1360x864,390x864 --json --output runtime-report.json
```

## `IE01–IE14` 门禁速览

- **渲染与主线程（`IE01–IE05`）**：禁用非 Canvas `rAF`、禁用帧循环 `innerHTML` 重建、Canvas 缩放同步补帧、动态 `devicePixelRatio` 监听、`IntersectionObserver` 离屏暂停与 Worker/`OffscreenCanvas` 卸载。
- **零抖动与触控（`IE06–IE10`）**：`aspect-ratio`/定高与 `tabular-nums`、控件紧贴画布下方且说明置于控件下方、用户掌控节奏与首帧即解释、`touch-action: manipulation` 与 `390px` 零横滑陷阱、持久宿主 `setPointerCapture` 拖拽加键盘等价操作。
- **无障碍、依赖与证据诚实（`IE11–IE14`）**：色盲双通道编码、`prefers-reduced-motion` 与 SVG `<title>`/`aria-label`、零重库默认（豁免须写理由）、以及严格区分静态扫描与浏览器运行时证据（含开着 DevTools 看 FPS 失真的提示）。

## 常见问题（Troubleshooting）

- **为什么静态 `audit` 全过仍报 `runtime_missing_evidence`？** CLS、Paint Flashing、色盲/模糊/低对比度视觉模拟、无障碍树与读屏器体验无法靠正则静态证明，必须通过 `audit-runtime` 或 Chrome DevTools 实测验证，未运行项始终如实标注 `missing evidence`。
- **确实需要 D3 或 Chart.js 画百万点/复杂力导图怎么办？** 在 **Essay Blueprint** 的 `library_dependencies` 填写 `waiver_reason`，并在源码导入行旁添加 `ie-allow: IE13 — <reason>`。
- **Windows PowerShell 输出乱码或重定向失败？** 设置 `$env:PYTHONUTF8 = '1'`，并优先使用 CLI 自带的 `--output <path>` 参数写出 UTF-8 文件。

## 上游灵感与校验

上游参考：`https://github.com/samwho/visualisations; https://github.com/gmchande/explorable-skills; https://github.com/rohitg00/ai-engineering-from-scratch; https://github.com/harshavarma02/zero-jank-scroll-agent-skill`

包校验命令：`python validate_skill.py skills/docs-writing-publishing/interactive-essay`
