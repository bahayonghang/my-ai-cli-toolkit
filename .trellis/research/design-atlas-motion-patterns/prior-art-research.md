# Design Atlas · 动效参考来源核查（Dinggao）

核查日期 2026-12-30。对象为 [dinggao.design/library](https://dinggao.design/library)。已按 [plan.md](plan.md) 实施，回放结果见[记录](../../../skills/development-workflows/design-atlas/reports/motion-patterns.md)。

## 结论

1. **只有一小部分是开源的。** 567 项里 23 项免费，544 项是付费 Pro。[服务条款](https://dinggao.design/terms)写明 23 项按 MIT 提供，Pro 不得转售、再分发或做成公开镜像。
2. **有固定源码和许可文件可查的是 12 项**，位于 [VaneAi888/dinggao-ui@9c8e9317](https://github.com/VaneAi888/dinggao-ui/tree/9c8e931787a60596e11a808d68cb1f3bc689f6de)。许可正文是 MIT，附带一段范围说明，所以 GitHub 识别为 `NOASSERTION`。其余 11 项只有网站条款作依据，没有固定版本。
3. **适合参考交互思路，不适合直接复制代码。** 源码是展示用的画布循环，缺少产品控件需要的状态、键盘和减弱动效处理。
4. **Design Atlas 的缺口在按任务选做法。** 频率、许可和清洗规则已有，缺的是滑杆、分段切换、就地确认、按住操作、对比查看和状态容器这六类做法。

## 源码与实屏证据

| 检查 | 方法 | 结果 | 等级 |
| --- | --- | --- | --- |
| 减弱动效 | 在 23 份页面源码与 12 份仓库源码里查 `prefers-reduced-motion` | 0 处 | source |
| 减弱动效 | 开启系统偏好模拟，间隔 0.5 秒取三帧 | 标尺和点波场继续动，流体开关三帧相同 | run，3 项 |
| 停绘与恢复 | 查 `cancelAnimationFrame`、`webglcontextlost` | 23 份均为 0 | source |
| 切后台 | 查 `visibilitychange`、`IntersectionObserver` | 仅整页示例 `web-atelier-k` 有 | source |
| 控件语义 | 在 12 份仓库源码里查 `button`、`role`、`aria-`、`keydown` | 0 处。网站预览里的一处 `keydown` 不在仓库源码中 | source |
| 用户取值 | 拖动 `motion-vernier-scrubber` 后松手并移开指针 | 1.5 秒内读数从 47.2 自行变为 49.7。源码在 `pointerleave` 后混回自动循环 | run + source |
| 磁吸 | 阅读同一标尺的源码 | 有刻度视觉排斥，没有把数值吸附到刻度的代码，与标题的 Magnetic 不符 | source |
| 机械门禁 | 用空白设计契约扫描 12 份源码 | 33 号 12 处，34 号 1 处。扫描器看不到画布里的减弱动效问题，那属于 DA13 人工判断 | run |
| 推荐曲线 | 把规范页的 `cubic-bezier(0.22, 1.12, 0.36, 1)` 用在 `.tab` 上扫描 | 触发 12 号门禁。同一规范页的演示标注为 1.14，两处不一致 | run |

未验证：GPU 性能、触屏、读屏软件、Safari，以及站点宣称的 60fps。`apple-glass-photo-split-prism` 的源码约 151 KB，可能含内嵌图片，图片权利未核实。

## 六篇动效规范怎么用

来源为 [Design Guide](https://dinggao.design/spec) 的 UI Motion 六篇。条款只把 MIT 授予 23 个组件，没有提到规范正文，因此只独立转述判断方法，不复制提示词或段落。

| 规范 | 可借鉴 | 与 Atlas 的冲突和处理 |
| --- | --- | --- |
| [弹簧与连续性](https://dinggao.design/spec/motion-spring-vs-linear-overshoot) | 共享指示块从当前位置改向 | 过冲曲线触发 12 号。改用 `cubic-bezier(0.22, 1, 0.36, 1)`。每天上百次的标签切换仍为 0ms |
| [按压反馈](https://dinggao.design/spec/motion-tactile-press-detent) | 按下即有反应，宽按钮幅度更小 | 0.97 只作样例。保留现有 Tactile button feedback 的归属 |
| [依次入场](https://dinggao.design/spec/motion-stagger-choreography) | 总延迟封顶，筛选更新时不重播 | DA6 和 craft-polish 默认不让列表排队。仅允许首次出现的少量说明项 |
| [弹层进出](https://dinggao.design/spec/motion-modal-depth-scale) | 退出快于进入，背景只变透明度 | 220/150ms 落在现有 150–260ms 预算内，可作样例 |
| [磁吸刻度](https://dinggao.design/spec/motion-magnetic-detent-snap) | 指针捕获，默认值附近吸附 | 补上键盘步进、取消恢复和精确输入，它们不在原文参数里 |
| [就地状态变化](https://dinggao.design/spec/motion-micro-state-morph) | 锁定宽度，低风险成功不弹提示 | 失败和异步结果继续走 Feedback and recovery |

## 23 项归类

| 归属 | 条目 |
| --- | --- |
| 新卡 A 连续取值 | `motion-damped-dial`、`motion-vernier-scrubber` |
| 新卡 B 分段与开关 | `motion-segmented-capsule`、`motion-fluid-toggle` |
| 新卡 C 就地确认 | `apple-glass-heart-odometer` |
| 新卡 D 按住操作 | `apple-glass-voice-note` |
| 新卡 E 对比与局部查看 | `apple-glass-photo-split-prism`、`apple-glass-calendar-lens`、`motion-liquid-magnifier` |
| 新卡 F 状态容器 | `motion-dynamic-island`、`motion-liquid-pill`、`apple-glass-flight-island`、`apple-glass-liquid-stepper` |
| 已有：拖放目标与取消 | `apple-glass-kanban-migrate` |
| 已有：局部视觉效果 | `apple-glass-photo-deck`、`apple-glass-iso-explode` |
| 已有：弹层选择与焦点 | `apple-glass-imessage-react` |
| 已有：桌面材质与着色器 | `motion-liquid-dock`、`motion-dual-droplet` |
| 已有：等待光效与局部粒子 | `motion-gyro-resonator`、`motion-harmonic-wave` |
| 已有：频率门禁反例 | `motion-specular-command`，命令面板属于高频操作 |
| 不收 | `web-atelier-k`，整页示例，不是单一动效 |

合计 13 + 9 + 1 = 23。

## qiaomu-meta 先例

三组查询 `motion design patterns`、`micro interactions`、`liquid glass` 在 skills.sh 与 SkillsMP 均成功。Windows 上原脚本找不到 `npx`，用包外的临时包装改为调用 `npx.cmd`，未改动 qiaomu 包。安装量和星数口径不同，未取得用户评分（rating evidence unavailable）。前三项读了 `SKILL.md` 的开头部分，未执行其代码。

| 先例 | 安装量 / 仓库星数 | 许可 | 采纳与拒绝 |
| --- | ---: | --- | --- |
| [design-motion-principles](https://github.com/kylezantos/design-motion-principles/blob/4a9ca879f24a361f4dca4174fe2da0f67b5ddee3/skills/design-motion-principles/SKILL.md) | 17,500 / 1,796 | MIT | 印证先问频率再选做法。拒绝设计师视角加权和独立报告 |
| [microinteractions](https://github.com/wondelai/skills/blob/5702729f134fbaeb290d59ef438f561826affcb1/microinteractions/SKILL.md) | 10,100 / 4,731 | MIT | 采纳把按下、首次变化、结果排成时间线，区分“被拒绝”和“没回应”。不引入第二套框架 |
| [motion-design-patterns](https://github.com/dylanfeltus/skills/blob/cc9a78206959f019a726b857cba1646ba2323cef/motion-design-patterns/SKILL.md) | 178 / 180 | MIT | 拒绝。绑定 React 与 `motion`，默认弹跳，按效果罗列 |
| [micro-interaction](https://github.com/iart-ai/web-animation-skills/blob/4aeef54b92e68befcc13c78474921daffb879e81/skills/micro-interaction/SKILL.md) | 7,100 / 162 | MIT | 未读源码，不采纳 |

- **保留** 单一入口、按需阅读、现有门禁归属、离线与只读边界。
- **改造** 把“好看的组件”改成“用户要完成的动作”，每张卡带反例、退路和复测。
- **拒绝** 镜像 567 项索引、复制源码或规范正文、接入在线 MCP、新增目录条目。
- **新增** 用“演示循环会抹掉用户取值”作反例，把动效和产品状态归属连起来。属于设计优势，效果待验证。
