# 动效做法 · 来源归类与样例回放

2026-12-30，基线 `25a7ce56`，Design Atlas 1.0.0。自检，非独立复核。本轮没有单独建票，所以用主题命名。六道评测挂在 #167 名下，它是[动效库指南](../references/motion-libraries.md)的负责票。

[动效做法](../references/motion-patterns.md)按任务给出六张卡。文字、参数和[样例页](../tests/fixtures/motion-patterns/index.html)都是独立编写，没有复制 Dinggao 的源码、提示词或规范正文。

## 复现

在本 Skill 根运行。实测环境为 Windows、Python 3.14.11、Playwright 1.x、无界面 Edge 159.0.4402.78。页面无外部依赖，回放拦截其他请求。最后一个参数是包外的空目录，用来存截图，可省略。

```sh
python -m unittest discover -s tests -p test_motion_patterns.py
python tests/replay_motion_patterns.py <empty-output-dir>
node scripts/slop_check.mjs tests/fixtures/motion-patterns --design tests/fixtures/motion-patterns/DESIGN.md
```

[回放](../tests/replay_motion_patterns.py)约 31 秒，六种状态分给四个独立浏览器并行。扫描结果为 Floor 0、House 0、Reflex 0。

## 回放结果

1280 × 800 和 390 × 844 各跑浅色、深色、浅色加减弱动效，六种状态全部通过。

| 卡 | 实测内容 |
| --- | --- |
| Continuous value | 拖出轨道后松手，等 2 秒，读数和滑块位置不变，只记一次写入。拖动中按 Escape、页面隐藏或丢失指针捕获都恢复原值，之后松手也不写入。方向键与数字输入都能到达吸附范围内的 1.02。超出范围的输入保留原文并报错，原值继续生效 |
| Segments and switches | 一次脚本内连选十次，末段反向。每次都只有一项选中，内容条数当场正确。指示块最后停在选中项上，方向键可切换且焦点不丢 |
| Confirm in place | 按钮和相邻按钮的位置、尺寸在前后完全相同。被拒绝时不显示完成。再次点击重新计时。先发后到的旧回应被忽略 |
| Press and hold | 提前松手、移出再移回、Escape、窗口失焦、页面隐藏都没有写入。按满后松手只写一次，撤销能恢复。空格、回车和两次点击都能完成同一操作 |
| 触摸取消 | 390 宽度下，经 CDP 触摸管线派发 `touchCancel`，滑杆和按住按钮都恢复原状 |
| 静止与减弱动效 | 静止 300 毫秒内没有动画，也没有脚本帧请求。减弱动效时指示块和进度条都不移动，文字照常更新 |

回放还会在页面里放回四个反例：松手后读数漂移、取消后保留草稿值、失败也显示完成、按满即写入。四个都被检查抓到。

## 首错与修正

| 首次结果 | 原因 | 修正 |
| --- | --- | --- |
| 静止检查报告有帧请求 | Playwright 等待条件时会在页面里轮询帧 | 先清零，再统计一段无人操作的时间 |
| 门禁 34 失败 | 样例缺 `overflow-x: clip` | 补上。横向溢出改为逐个检查元素边界，避免被裁切掩盖 |
| 整轮超过 2 分钟 | 六种状态依次运行 | 改为四个浏览器并行，检查项不变 |
| 截图中滑块偏 2px 且盖住默认刻度 | 伪元素没有继承 `border-box`，刻度比滑块短 | 修正尺寸，加长刻度，并加一条对齐断言 |
| “Mail link” 按下没有反应 | 样例里的空按钮 | 改成能显示链接文本的 “Show link”，并测试它能作为失败后的退路 |
| 窄屏误报按钮移动 | 用视口坐标比较，聚焦时页面滚动 | 改用文档坐标 |

## 23 项归类

依据 2026-12-30 可见的免费条目。[许可说明](../references/motion-patterns.md#source-and-licence)区分 12 项固定提交、11 项仅有网站条款和 544 项 Pro。

| 归属 | 条目 |
| --- | --- |
| 连续取值 (Continuous value) | `motion-damped-dial`、`motion-vernier-scrubber` |
| 分段切换与开关 (Segments and switches) | `motion-segmented-capsule`、`motion-fluid-toggle` |
| 就地确认 (Confirm in place) | `apple-glass-heart-odometer` |
| 按住操作 (Press and hold) | `apple-glass-voice-note` |
| 对比与局部查看 (Compare and inspect) | `apple-glass-photo-split-prism`、`apple-glass-calendar-lens`、`motion-liquid-magnifier` |
| 状态容器 (Status container) | `motion-dynamic-island`、`motion-liquid-pill`、`apple-glass-flight-island`、`apple-glass-liquid-stepper` |
| 已有：拖放目标与取消 | `apple-glass-kanban-migrate` |
| 已有：局部视觉效果 | `apple-glass-photo-deck`、`apple-glass-iso-explode` |
| 已有：弹层选择与焦点 | `apple-glass-imessage-react` |
| 已有：桌面材质与着色器 | `motion-liquid-dock`、`motion-dual-droplet` |
| 已有：等待光效与局部粒子 | `motion-gyro-resonator`、`motion-harmonic-wave` |
| 高频操作，保持静止 | `motion-specular-command` |
| 不收，整页示例 | `web-atelier-k` |

## 未验证

- 模型表现。按用户决定没有跑新旧对照。评测 250–255 只通过了结构检查，触发报告只衡量入口描述的词汇匹配。
- Compare and inspect 与 Status container 两张卡只有文字规则，没有样例。
- 真实的标签页切换。回放只向页面派发了隐藏事件。
- 真实触屏、读屏软件、Safari、Firefox，以及 GPUI、Tauri、AppKit 宿主。自绘滑杆在触屏读屏下可能无法操作，产品中优先用原生 `range`。
- 剪贴板和归档都是模拟事件，未连接真实服务。
