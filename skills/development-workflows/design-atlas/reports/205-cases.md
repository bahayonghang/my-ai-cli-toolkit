# #205 · 36 个案例的主责和复测

按[问题索引](../references/problem-index.md)的首个故障点分组。编号指向 2026-12-27 研究所用的 Vibe Design 中文案例，主责链接指向包内报告。第三方再分发许可未核实，只保留来源和独立归纳。无需联网或安装配套技能。

每行给出一条反例和可操作的预期。实测范围见主责报告，不能据此认定 36 项均已实跑。[#194](194.md) 只交叉验证 010 的玻璃保护层和 034 的边光边界。38 次引用共 36 个独立案例。

2026-12-27 离线核对通过。将 `<skill-dir>` 换成技能路径，用 `python -m unittest discover -s "<skill-dir>/tests" -p test_acceptance_evidence.py` 复查（Windows 可用 `py -3`）。临时改错一处来源、主责、指南分组、复测分隔或反例时，检查各自失败。恢复原表后重跑通过。

## [动效](../references/problem-index.md#motion)

| 案例 | 主责 | 指南 | 反例 | 复测动作 → 预期 |
| --- | --- | --- | --- | --- |
| [005](https://vibedesign.tips/zh/005-drag-ripple/) | [#198](198.md) | [插入线与取消拖动](../references/craft-polish.md#drag-target-and-cancellation) | 无重排权限时不显示拖柄 | 跨两行拖出、Esc，再用键盘重排并让保存失败→前两次不写入，失败还原顺序和焦点 |
| [011](https://vibedesign.tips/zh/011-easing-curves/) | [#198](198.md) | [反向与缓动](../references/craft-polish.md#state-motion-and-interruption) | 高频工具命令直接生效 | 展开到一半立即反向→从当前位置接续，最后一次目标生效 |
| [014](https://vibedesign.tips/zh/014-card-delete/) | [#198](198.md) | [删除与复位](../references/craft-polish.md#deleting-an-item) | 服务端不支持恢复时不提供撤销 | 连删同一行并让请求失败→只提交一次，原项、邻项和焦点可找回 |
| [015](https://vibedesign.tips/zh/015-ui-continuity/) | [#198](198.md) | [列表与详情连续性](../references/craft-polish.md#returning-to-a-list) | 只换文案时不做跨页转场 | 滚至中段打开详情再后退，禁用转场重试→选中同一记录并恢复滚动位置和焦点 |
| [019](https://vibedesign.tips/zh/019-scroll-cards/) | [#198](198.md) | [滚动叙事](../references/craft-polish.md#scroll-driven-stories) | 短窗口和减弱动态时用正常文档流 | 反向滚动，跳锚点再后退→页面能退出叙事段，键盘可达末项 |
| [027](https://vibedesign.tips/zh/027-elastic-entrances/) | [#198](198.md) | [入场和离场](../references/craft-polish.md#state-motion-and-interruption) | 大面板或长列表不用逐项弹入 | 连续开关十次后关闭，点击旧位置→无残影，隐藏项不响应 |
| [035](https://vibedesign.tips/zh/035-number-transitions/) | [#198](198.md) | [数值更新](../references/craft-polish.md#changing-numbers) | 密集行情直接显示最新值 | 快速输入 99、100、−98 kg 后复制→读屏和剪贴板均只得到带符号与单位的末值 |

## [交互](../references/problem-index.md#interaction)

| 案例 | 主责 | 指南 | 反例 | 复测动作 → 预期 |
| --- | --- | --- | --- | --- |
| [002](https://vibedesign.tips/zh/002-cascade-menu/) | [#195](195.md) | [子菜单跨缝](../references/craft-polish.md#pointer-safe-submenu-travel) | 无间隙且路径稳定时不加延时 | 分别向左和向右斜穿间隙，再停在相邻项→跨缝保持原菜单，明确改向能切换 |
| [009](https://vibedesign.tips/zh/009-overlays/) | [#195](195.md) | [浮层与焦点](../references/craft-polish.md#choose-an-overlay-by-its-content-and-task) | 纯文本提示不截获焦点 | 键盘打开含操作的浮层，Tab 后 Esc→动作可达，关闭后焦点归还触发器 |
| [025](https://vibedesign.tips/zh/025-hover-timing/) | [#195](195.md) | [经过与停留](../references/craft-polish.md#pointer-safe-submenu-travel) | 触摸和键盘不等待悬停 | 快速掠过甲、停留乙、离开再回到乙→仅乙出现，旧计时器不重开甲 |
| [026](https://vibedesign.tips/zh/026-overlay-avoidance/) | [#195](195.md) | [浮层避让](../references/craft-polish.md#available-space-and-scrolling) | 空间足够时保留原方向 | 在底角窄窗放大长菜单，用 End 到底→末项与关闭入口都不被固定栏遮住 |
| [032](https://vibedesign.tips/zh/032-scrollbars/) | [#195](195.md) | [滚动定位](../references/craft-polish.md#available-space-and-scrolling) | 系统滚动条已够用时不另绘 | 常显滚动条下增删行并用 Page Down 翻页→位置提示跟随真实范围，末行仍可选 |

## [组件](../references/problem-index.md#components)

| 案例 | 主责 | 指南 | 反例 | 复测动作 → 预期 |
| --- | --- | --- | --- | --- |
| [001](https://vibedesign.tips/zh/001-skeuomorphic-buttons/) | [#196](196.md) | [按压与命中](../references/craft-polish.md#tactile-button-feedback) | 禁用和处理中不表现为可再次提交 | 按下后拖出释放，再用 Enter→拖出不执行，键盘仅执行一次，焦点框不移位 |
| [012](https://vibedesign.tips/zh/012-message-bubbles/) | [#197](197.md) | [消息身份和阅读位置](../references/craft-polish.md#conversation-and-approval) | 只改气泡外观不改变消息状态 | 滚回旧消息，打开菜单并接收新回复→锚点不跳，菜单仍操作原消息 |
| [016](https://vibedesign.tips/zh/016-toast-or-notification/) | [#196](196.md) | [反馈和撤销](../references/craft-polish.md#feedback-and-recovery) | 需要修正的错误不能只用短提示 | 让模态框内保存失败再重试→错误就地可找，键盘可重试，同一事件不重复播报 |
| [017](https://vibedesign.tips/zh/017-loading-states/) | [#197](197.md) | [等待与取消](../references/craft-polish.md#list-waiting-and-empty-states) | 缓存命中不闪过骨架屏 | 先发慢请求再取消，发起新请求后让旧结果迟到→只显示新结果，未知进度无虚假百分比 |
| [020](https://vibedesign.tips/zh/020-choice-controls/) | [#196](196.md) | [选择与提交](../references/craft-polish.md#choice-and-commit) | 待提交的复选项不触发即时保存 | 切即时开关让保存失败，再修改表单并取消→开关回到已存值，取消不提交 |
| [022](https://vibedesign.tips/zh/022-empty-states/) | [#197](197.md) | [空态原因](../references/craft-polish.md#list-waiting-and-empty-states) | 无权限不引导创建 | 依次模拟零匹配、断网和无权限→分别能清空筛选、重试或了解权限限制 |
| [024](https://vibedesign.tips/zh/024-image-loading/) | [#197](197.md) | [图片解码与交接](../references/craft-polish.md#generated-images) | 文本回复不等待图片解码 | 并发两图，一图解码失败再重试→已成功图不消失，失败图单独恢复，旧图不覆盖 |
| [030](https://vibedesign.tips/zh/030-streaming-text/) | [#197](197.md) | [流式原文和呈现](../references/craft-polish.md#conversation-and-approval) | 完整短答不模拟逐字输出 | 跨包切分字素及代码围栏，上翻后复制→原文逐字一致，阅读位置保留，读屏不逐字符打断 |
| [031](https://vibedesign.tips/zh/031-agent-loaders/) | [#197](197.md) | [审批与任务状态](../references/craft-polish.md#conversation-and-approval) | 无事件时不展示推理进度 | 审批中取消并重试，再返回旧审批→旧决定不作用于新任务，终态停止等待提示 |

## [排版与布局](../references/problem-index.md#typography-and-layout)

| 案例 | 主责 | 指南 | 反例 | 复测动作 → 预期 |
| --- | --- | --- | --- | --- |
| [007](https://vibedesign.tips/zh/007-type-switches/) | [#199](199.md) | [混排与单位](../references/typography-system.md#mixed-script-line-breaks) | 不为视觉间距改写原文 | 窄窗放大带中文标点、英文和金额的段落再复制→单位不落单，原文不变 |
| [008](https://vibedesign.tips/zh/008-wiki-layout/) | [#200](200.md) | [文档目录与深链接](../references/sidebar-architecture.md#narrow-navigation) | 短文无需二级目录 | 从深链接打开中段，在窄窗跳至末章后返回→标题不被顶栏挡住，焦点能定位原章 |
| [023](https://vibedesign.tips/zh/023-mobile-web/) | [#200](200.md) | [安全区和软键盘](../references/sidebar-architecture.md#narrow-navigation) | 局部避让问题无需改为独立应用 | 聚焦末项唤起软键盘，换向后收起→提交键和返回入口仍可见可点 |
| [028](https://vibedesign.tips/zh/028-layout-shift/) | [#199](199.md) | [稳定点击目标](../references/typography-system.md#moving-click-targets) | 未知长度的错误允许自然换行 | 记录邻键边界，触发加载和校验→可预期变化不推走邻键，长错误完整 |
| [029](https://vibedesign.tips/zh/029-text-overflow/) | [#199](199.md) | [近似名称和金额](../references/typography-system.md#distinguishing-similar-identifiers) | 关键金额和状态不得省略 | 窄窗放大、切换两个同名前缀文件并复制→后缀可辨，金额完整，复制值无截断 |
| [033](https://vibedesign.tips/zh/033-crowded-layouts/) | [#199](199.md) | [密集记录](../references/information-hierarchy.md#dense-records) | 字段靠位置难辨时保留标签 | 将宽表缩成窄列并换成长译文→每个值仍能配对标签，主操作和全部字段可达 |
| [036](https://vibedesign.tips/zh/036-sidebar-styles/) | [#200](200.md) | [侧栏收起与恢复](../references/sidebar-architecture.md#sidebar-geometry) | 画布切换工具时不平移工作区 | 选中第二项，缩窄后关抽屉再拉宽→焦点回到触发器，选择和宽屏偏好保留 |

## [视觉效果](../references/problem-index.md#visual-effects)

| 案例 | 主责 | 指南 | 反例 | 复测动作 → 预期 |
| --- | --- | --- | --- | --- |
| [003](https://vibedesign.tips/zh/003-ascii-dither/) | [#201](201.md) | [网点图像](../references/craft-polish.md#local-visual-effects) | 关键数据图不加网点 | 缩小并停用图形增强→原图仍可辨认，替代文本可读 |
| [004](https://vibedesign.tips/zh/004-continuous-corners/) | [#201](201.md) | [相邻层圆角](../references/craft-polish.md#local-visual-effects) | 圆形、胶囊及已有内层令牌不用统一重算 | 外半径 12，依次内缩 4 和 9→内层半径为 8 和 0，键盘焦点框不被裁 |
| [006](https://vibedesign.tips/zh/006-book-cards/) | [#201](201.md) | [书页式预览](../references/craft-polish.md#local-visual-effects) | 真实文件名不藏在展开页 | 分别用键盘聚焦和触摸首击→预览不挡名称，触摸可直接打开 |
| [010](https://vibedesign.tips/zh/010-liquid-glass/) | [#193](193.md) | [玻璃承载与保护层](../references/desktop-materials.md#material-decision) | 已有轻盈合约不改用系统底材 | 暗亮底图切换减透明再解除→强制时纯色可读，解除后恢复原选择，普通请求不捕获 |
| [013](https://vibedesign.tips/zh/013-shockwave-glow/) | [#201](201.md) | [单次光环](../references/craft-polish.md#local-visual-effects) | 频繁聚焦不循环发光 | 激活一次后快速离开再开启减弱动态→动画停止，静态边框仍标出焦点 |
| [018](https://vibedesign.tips/zh/018-holo-card/) | [#201](201.md) | [倾斜与翻面](../references/craft-polish.md#local-visual-effects) | 普通数据行不用倾斜或传感器 | 用按钮快速翻面再反向，按 Tab→只见最终一面，隐藏面控件不进入焦点序列 |
| [021](https://vibedesign.tips/zh/021-ring-cards/) | [#201](201.md) | [展示景深](../references/craft-polish.md#local-visual-effects) | 密集搜索结果直接用列表 | 键盘切到下一项后退回平面列表→顺序、当前项和可达性保持 |
| [034](https://vibedesign.tips/zh/034-bento-cards/) | [#201](201.md) | [波形边光](../references/craft-polish.md#local-visual-effects) | 同内容工作列表保留静态行 | 快速进出展示卡，禁用增强后重试→光效局限边缘，错误、焦点和命中范围始终可辨 |
