# 从案例到可执行的设计判断

[研究结论与范围](prior-art-research.md) · [版本依据](upstream.md) · [Spec #191](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/191)

2026-12-27 使用 Ego Browser 读取 [中文站](https://vibedesign.tips/zh/) 和 [Skills 目录](https://vibedesign.tips/zh/skills/)。下文每条都能直接打开原案例与对应的公开 Skill。站点分类可重叠，正文按主要设计问题只讲一次。每条的「Atlas」是针对 1.0 的设计建议与可执行的反例，链接到主责子单。案例和配套 Skill 的内容没有当成运行证据。

## 按站点标签查找

| 原标签 | 条数 | 期号（可跳至原案例） |
| --- | ---: | --- |
| 动效 | 18 | [005](https://vibedesign.tips/zh/005-drag-ripple/) · [006](https://vibedesign.tips/zh/006-book-cards/) · [011](https://vibedesign.tips/zh/011-easing-curves/) · [012](https://vibedesign.tips/zh/012-message-bubbles/) · [013](https://vibedesign.tips/zh/013-shockwave-glow/) · [014](https://vibedesign.tips/zh/014-card-delete/) · [015](https://vibedesign.tips/zh/015-ui-continuity/) · [016](https://vibedesign.tips/zh/016-toast-or-notification/) · [017](https://vibedesign.tips/zh/017-loading-states/) · [018](https://vibedesign.tips/zh/018-holo-card/) · [019](https://vibedesign.tips/zh/019-scroll-cards/) · [021](https://vibedesign.tips/zh/021-ring-cards/) · [024](https://vibedesign.tips/zh/024-image-loading/) · [025](https://vibedesign.tips/zh/025-hover-timing/) · [027](https://vibedesign.tips/zh/027-elastic-entrances/) · [030](https://vibedesign.tips/zh/030-streaming-text/) · [031](https://vibedesign.tips/zh/031-agent-loaders/) · [035](https://vibedesign.tips/zh/035-number-transitions/) |
| 交互 | 18 | [002](https://vibedesign.tips/zh/002-cascade-menu/) · [005](https://vibedesign.tips/zh/005-drag-ripple/) · [006](https://vibedesign.tips/zh/006-book-cards/) · [009](https://vibedesign.tips/zh/009-overlays/) · [015](https://vibedesign.tips/zh/015-ui-continuity/) · [016](https://vibedesign.tips/zh/016-toast-or-notification/) · [017](https://vibedesign.tips/zh/017-loading-states/) · [018](https://vibedesign.tips/zh/018-holo-card/) · [019](https://vibedesign.tips/zh/019-scroll-cards/) · [020](https://vibedesign.tips/zh/020-choice-controls/) · [021](https://vibedesign.tips/zh/021-ring-cards/) · [022](https://vibedesign.tips/zh/022-empty-states/) · [023](https://vibedesign.tips/zh/023-mobile-web/) · [025](https://vibedesign.tips/zh/025-hover-timing/) · [026](https://vibedesign.tips/zh/026-overlay-avoidance/) · [032](https://vibedesign.tips/zh/032-scrollbars/) · [034](https://vibedesign.tips/zh/034-bento-cards/) · [035](https://vibedesign.tips/zh/035-number-transitions/) |
| 组件 | 18 | [001](https://vibedesign.tips/zh/001-skeuomorphic-buttons/) · [002](https://vibedesign.tips/zh/002-cascade-menu/) · [004](https://vibedesign.tips/zh/004-continuous-corners/) · [009](https://vibedesign.tips/zh/009-overlays/) · [010](https://vibedesign.tips/zh/010-liquid-glass/) · [012](https://vibedesign.tips/zh/012-message-bubbles/) · [016](https://vibedesign.tips/zh/016-toast-or-notification/) · [017](https://vibedesign.tips/zh/017-loading-states/) · [020](https://vibedesign.tips/zh/020-choice-controls/) · [022](https://vibedesign.tips/zh/022-empty-states/) · [023](https://vibedesign.tips/zh/023-mobile-web/) · [026](https://vibedesign.tips/zh/026-overlay-avoidance/) · [027](https://vibedesign.tips/zh/027-elastic-entrances/) · [028](https://vibedesign.tips/zh/028-layout-shift/) · [029](https://vibedesign.tips/zh/029-text-overflow/) · [032](https://vibedesign.tips/zh/032-scrollbars/) · [033](https://vibedesign.tips/zh/033-crowded-layouts/) · [036](https://vibedesign.tips/zh/036-sidebar-styles/) |
| 排版与布局 | 7 | [007](https://vibedesign.tips/zh/007-type-switches/) · [008](https://vibedesign.tips/zh/008-wiki-layout/) · [028](https://vibedesign.tips/zh/028-layout-shift/) · [029](https://vibedesign.tips/zh/029-text-overflow/) · [030](https://vibedesign.tips/zh/030-streaming-text/) · [033](https://vibedesign.tips/zh/033-crowded-layouts/) · [036](https://vibedesign.tips/zh/036-sidebar-styles/) |
| 视觉效果 | 11 | [001](https://vibedesign.tips/zh/001-skeuomorphic-buttons/) · [003](https://vibedesign.tips/zh/003-ascii-dither/) · [004](https://vibedesign.tips/zh/004-continuous-corners/) · [010](https://vibedesign.tips/zh/010-liquid-glass/) · [012](https://vibedesign.tips/zh/012-message-bubbles/) · [013](https://vibedesign.tips/zh/013-shockwave-glow/) · [014](https://vibedesign.tips/zh/014-card-delete/) · [018](https://vibedesign.tips/zh/018-holo-card/) · [021](https://vibedesign.tips/zh/021-ring-cards/) · [024](https://vibedesign.tips/zh/024-image-loading/) · [034](https://vibedesign.tips/zh/034-bento-cards/) |

## 动效 · 哪些变化值得让用户看见

### [011　按场景选择动画节奏与缓动曲线](https://vibedesign.tips/zh/011-easing-curves/)

同一条曲线套所有动作，会让退出显得拖沓，也让放手后的物件突然停住。

[kubai-easing-curves](https://vibedesign.tips/skills/kubai-easing-curves/SKILL.md)　先盘点动作，再按进入、离开、换位、确认、释放分配曲线和时长。进入尽早可读，退出尽快让路，释放承接现有速度。

**[Atlas · #198](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/198)**　只改节奏时保住触发、距离与终点。高频命令直接完成。快速反向操作时从当前位置接续，减弱动态时同样交付终态。

### [027　让元素的入场更精致](https://vibedesign.tips/zh/027-elastic-entrances/)

弹窗与小图标弹得一样高，会让大面积内容看起来失重。

[kubai-elastic-entrances](https://vibedesign.tips/skills/kubai-elastic-entrances/SKILL.md)　以触发器为形变原点，尺寸越大回弹越少。先交代容器，再带出内容，透明度早于形变收敛。

**[Atlas · #198](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/198)**　将力度作为尺寸和操作频率的函数。大表面不弹，长列表不逐项排队。连续开关十次应无半透明残影、错位或幽灵点击区。

### [015　善用界面连续性，让切换更流畅](https://vibedesign.tips/zh/015-ui-continuity/)

从列表进入详情时整屏替换，读者丢失原对象的位置。

[kubai-ui-continuity](https://vibedesign.tips/skills/kubai-ui-continuity/SKILL.md)　先列可共享的对象，按使用频率、定位收益和成本排序，再选择共享元素、形状延续或简单过渡。

**[Atlas · #198](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/198)**　以稳定对象 ID 连接两端。返回原行时恢复滚动和焦点。WebView 不支持转场时直接换页，仍能凭标题和选中态识别来源。

### [005　带避让动效的拖拽排序](https://vibedesign.tips/zh/005-drag-ripple/)

拖动时只看见跟手物，看不出松开后会落在哪里。

[kubai-drag-ripple](https://vibedesign.tips/skills/kubai-drag-ripple/SKILL.md)　先给出落点线，再让附近项目按距离避开。跟手、提起、落位各自计时，取消有明确返回路径。

**[Atlas · #198](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/198)**　预览位置和真实顺序分离，松手才提交。测试跨行、拖出、Esc、键盘重排和保存失败。减弱动态只留插入线与文字反馈。

### [014　卡片删除的四种离场动效](https://vibedesign.tips/zh/014-card-delete/)

抢眼的删除特效容易遮住真正的问题，即对象删掉了没有、还能否恢复。

[kubai-card-delete](https://vibedesign.tips/skills/kubai-card-delete/SKILL.md)　把离场主体、邻居反应和补位分开。燃烧、碎块、剥离等改变情绪，补位才说明列表发生了什么。

**[Atlas · #198](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/198)**　工具列表优先短淡出或直接补位。用稳定键防重删，失败复位并聚焦原项，能撤销时保留顺序。粒子等仅限明确展示需求。

### [019　滚动驱动的五种卡片交互](https://vibedesign.tips/zh/019-scroll-cards/)

长页面需要解释一组作品间的关系，但锁住滚轮会剥夺阅读节奏。

[kubai-scroll-cards](https://vibedesign.tips/skills/kubai-scroll-cards/SKILL.md)　由滚动进度驱动堆叠、飞出、横廊、封面或展开。运动由位置决定，回滚自然反向。

**[Atlas · #198](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/198)**　只在叙事段落采用。短视窗、键盘跳转或减弱动态时退回正常文档流。检查反向滚动、锚点、浏览器后退及最后一项可达。

### [035　数字变化的 6 种动效](https://vibedesign.tips/zh/035-number-transitions/)

价格、统计、数量和倒计时都在变，用户关注的却可能是方向、累积量或最后一位。

[kubai-number-transitions](https://vibedesign.tips/skills/kubai-number-transitions/SKILL.md)　按触发者、方向和格式选逐位滚动、计数、滑动、轻弹、模糊换形或翻页。符号单位分层，变化中的字位稳定。

**[Atlas · #198](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/198)**　密表、首次密集渲染和高频行情直接更新。测 99→100→98、负数、单位改变和隐藏页恢复。复制与读屏只得到最新真实值。

### [030　AI 流式文字的 5 种出现效果](https://vibedesign.tips/zh/030-streaming-text/)

网络块大小不匀导致文字成团出现。逐字符重绘又会打乱代码、拼写和读屏。

[kubai-streaming-text](https://vibedesign.tips/skills/kubai-streaming-text/SKILL.md)　把接收、分段和显现拆开，按照积压调整显示节奏。句子、中文、数据和代码使用不同粒度，已经稳定的行不再播放。

**[Atlas · #197](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/197)**　保留原始流，视觉层可跳过缓冲。测拆分的字素、代码围栏、复制、取消、重试和历史回看。站点给的延迟只是调参样本。

### [031　AI Agent 的 5 种状态加载动画](https://vibedesign.tips/zh/031-agent-loaders/)

一个不停旋转的图标无法告诉用户现在是否需要自己批准。

[kubai-agent-loaders](https://vibedesign.tips/skills/kubai-agent-loaders/SKILL.md)　把思考、工作、等待、完成、错误映射到不同节奏和终止标志。可使用同一曲线连续变化，历史步骤归档成静态行。

**[Atlas · #197](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/197)**　状态取自实际事件。审批需明确待决动作，失败附恢复入口。弱动效以文字符号代替轨迹。结束或离开后验证绘制循环停止。

### [006　悬停时像书一样翻开的卡片](https://vibedesign.tips/zh/006-book-cards/)

文档卡需要暗示可打开，整面持续翻动又会影响标题浏览。

[kubai-book-cards](https://vibedesign.tips/skills/kubai-book-cards/SKILL.md)　从原有静止卡片出发，按封面、书脊、内页、阴影组织视觉深度，联动角度与光影，按内容选普通、精装或极简。

**[Atlas · #201](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/201)**　收起时外观保持，键盘聚焦能得到同等提示。触摸首击能直接打开，减弱动态时改成边缘强调。真实文档名不能只藏在内页。

## 交互 · 怎样判断意图并保住操作路径

### [002　级联菜单的安全三角区与延时](https://vibedesign.tips/zh/002-cascade-menu/)

从父菜单斜移到子菜单时经过相邻行，当前路径被意外替换。

[kubai-cascade-menu](https://vibedesign.tips/skills/kubai-cascade-menu/SKILL.md)　用指针出发点和子面板近边构成保护区，结合开启、离开与拖入计时，区分经过和主动停留。几何可以独立测试。

**[Atlas · #195](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/195)**　根据实际朝向重算边界。覆盖向左展开、跨缝、停在另一行、滚动后重定位和键盘直达。关闭时清掉旧计时器。

### [025　选用正确的延时，让你的悬停与切换更加人性化](https://vibedesign.tips/zh/025-hover-timing/)

同样的延迟会让小提示显得迟钝，让大预览在扫过时频繁闪现。

[kubai-hover-timing](https://vibedesign.tips/skills/kubai-hover-timing/SKILL.md)　按覆盖面积和阅读成本分层。站点用 500、700、900 ms 作为不同起点，同组预热可快速切换，移出保留短暂容错。

**[Atlas · #195](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/195)**　保留现有组件库的一套计时器，按真实误触调节。触摸提供显式入口，键盘不等悬停。反复进出和跨组时不能残留旧内容。

### [009　提示框、气泡、抽屉与弹窗怎么选](https://vibedesign.tips/zh/009-overlays/)

仅靠视觉相似选浮层，会把可点击的帮助链接塞进不能操作的提示框。

[kubai-overlays](https://vibedesign.tips/skills/kubai-overlays/SKILL.md)　从是否只读、是否要就地决策、是否需要独立工作区问起。先给现状与建议的逐项表，再选择提示、气泡、确认、抽屉或对话框。

**[Atlas · #195](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/195)**　任务短且可逆时减少阻断。只在真正模态时限制背景焦点。用 Esc、Tab、触屏和焦点归还检查同一任务，保留原样式。

### [026　空间不足时，各类浮层组件的处理方式](https://vibedesign.tips/zh/026-overlay-avoidance/)

菜单翻到上方仍被吸顶栏截断，底部通知压住提交按钮。

[kubai-overlay-avoidance](https://vibedesign.tips/skills/kubai-overlay-avoidance/SKILL.md)　先扣掉遮挡和固定区域，再决定换向、平移、限高或内部滚动。跟随指针时设置回差，避免临界点反复翻转。

**[Atlas · #195](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/195)**　读出可用矩形，按共享组件修复。对照四角、末行、长内容、缩放和锚点被滚走。不能牺牲关闭入口或最后一个选项。

### [016　Toast 和 Notification 怎么选](https://vibedesign.tips/zh/016-toast-or-notification/)

成功、校验失败和后台任务都弹同一种提示，用户可能错过需要处理的异常。

[kubai-toast-or-notification](https://vibedesign.tips/skills/kubai-toast-or-notification/SKILL.md)　先判定由谁发起、需要保留多久、能否在原处处理。分成原地反馈、短提示、可撤销提示、进度和持久通知。

**[Atlas · #196](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/196)**　重要错误要可找回。对话框内的可操作反馈保持可达。同一事件从处理中更新到完成，读屏不重复，撤销窗口与真实能力一致。

### [017　四种等待状态的选型与体验](https://vibedesign.tips/zh/017-loading-states/)

短任务闪一下骨架，长任务却只有无限转圈，用户无法判断是否该等。

[kubai-loading-states](https://vibedesign.tips/skills/kubai-loading-states/SKILL.md)　判断等待长度、结构可预知性、进度是否可计量以及能否回滚。分别选静默、局部忙碌、同形骨架、任务进度或乐观展示。

**[Atlas · #197](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/197)**　模拟瞬时、慢速、断网和取消。阈值随任务校准。失败保留输入和重试，旧请求不能覆盖最新结果，未知进度不用虚构百分比。

### [023　做好移动端网页适配的 4 个细节](https://vibedesign.tips/zh/023-mobile-web/)

手机上点击后残留悬停，浏览器工具栏进出又会盖住底栏。

[kubai-mobile-web](https://vibedesign.tips/skills/kubai-mobile-web/SKILL.md)　把启动外观、触摸反馈、随滚动收放的底栏以及系统栏颜色分开检查。先识别实际承载环境，再决定需要哪些修复。

**[Atlas · #200](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/200)**　保持可见按压回应，尊重安全区和短屏。快慢滑动、软键盘、横竖转换后操作仍可见。普通网站无需因局部问题被改成 PWA。

### [032　滚动条的 6 个设计细节](https://vibedesign.tips/zh/032-scrollbars/)

宽表格滚不到底就找不到横向滚动条，长线程又缺少跳转线索。

[kubai-scrollbars](https://vibedesign.tips/skills/kubai-scrollbars/SKILL.md)　保留原生滚动，按需要叠加可见性、吸底横条、搜索标记、章节或对话定位、分组提示。

**[Atlas · #195](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/195)**　优先系统滚动条和用户常显偏好。仅在收益明确时增强，拒绝默认隐藏。验证触控板、键盘翻页、高对比和动态内容变化后定位准确。

## 组件 · 让外观服从操作语义

### [001　富有点击手感的拟物按钮](https://vibedesign.tips/zh/001-skeuomorphic-buttons/)

同一排每个按钮都有厚重投影，主次难辨，按下时整行还会移动。

[kubai-skeuomorphic-buttons](https://vibedesign.tips/skills/kubai-skeuomorphic-buttons/SKILL.md)　五级按钮从主操作到文本操作逐渐撤掉实体感。把表面、边缘和投影配成一组，按下时只改变内部位移和光影。

**[Atlas · #196](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/196)**　让材质强度服从操作层级。按压、拖出释放、禁用、加载和键盘聚焦各有辨识线索，控件实际占位与焦点环不变。

### [020　开关、复选框、单选和下拉怎么选](https://vibedesign.tips/zh/020-choice-controls/)

开关看起来立刻生效，实际必须再点保存。下拉按钮也可能把执行命令误读成改值。

[kubai-choice-controls](https://vibedesign.tips/skills/kubai-choice-controls/SKILL.md)　先问值何时提交，再分单选、多选与动作。可选项数量、文案长度和是否稳定决定平铺、分段、下拉或搜索。

**[Atlas · #196](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/196)**　从数据和提交语义出发。检查即时保存失败、表单取消、无选择、搜索无结果和拆分按钮。选择后显示值，执行动作后保留命令名称。

### [022　空状态的三种画法](https://vibedesign.tips/zh/022-empty-states/)

空白容器可能表示首次使用、没有匹配、已经完成、请求失败或缺少权限。

[kubai-empty-states](https://vibedesign.tips/skills/kubai-empty-states/SKILL.md)　文章讲图示尺度，Skill 先增加原因分类，再按页面、卡片、行、菜单决定呈现量，最后选择能解决当前问题的下一步。

**[Atlas · #197](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/197)**　失败给原地重试，筛选为空给清除条件，权限不足不诱导创建。对比空到有数据、错误到恢复和长译文，不让装饰抢走动作。

### [012　消息气泡的材质与动效](https://vibedesign.tips/zh/012-message-bubbles/)

气泡外观精致，却在长回复到达或删除中间消息时把阅读位置推走。

[kubai-message-bubbles](https://vibedesign.tips/skills/kubai-message-bubbles/SKILL.md)　将气泡的共同几何、不同表面、发送、等待到正文、删除和相邻补位拆开。六种材质各有节奏，线程作为整体保持连续。

**[Atlas · #197](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/197)**　保留消息 ID、属性、菜单、输入和数据流。材质不决定业务状态。测试底部跟随与上翻阅读、长按替代、删除失败和大段代码。

### [004　递进式圆角与连续曲率圆角](https://vibedesign.tips/zh/004-continuous-corners/)

外框和内层使用相同半径，角落变成忽宽忽窄的楔形。

[kubai-continuous-corners](https://vibedesign.tips/skills/kubai-continuous-corners/SKILL.md)　从外圆角扣除内缩距离，让轮廓同心。连续曲率作为支持时才启用的增强，圆形与胶囊保留自身几何。

**[Atlas · #201](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/201)**　按相邻层分别计算，内缩大于半径时下限为零。对照普通圆角、不同边距、焦点环和裁剪。避免全局通配符改变组件库。

## 排版与布局 · 空间不足时先保什么

### [007　中英文排版的 CSS 细节](https://vibedesign.tips/zh/007-type-switches/)

标题尾部孤字、中英文空隙不匀、金额跳动和省略号失效来自不同层次。

[kubai-type-switches](https://vibedesign.tips/skills/kubai-type-switches/SKILL.md)　先按标题、正文、按钮、数字、长标识分组，再决定均衡断行、段尾保护、等宽数字、弹性收缩和语言特定的换行。

**[Atlas · #199](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/199)**　优先语义标记与现有字体比例。避免为视觉间距改原文。实测中文标点、长英文、数字单位和复制结果，保留引擎不支持时的可读路径。

### [008　兼顾 PC 与移动端的 Wiki 布局](https://vibedesign.tips/zh/008-wiki-layout/)

文章目录和正文互相抢滚动，手机读到中间后切章节要回到顶部。

[kubai-wiki-layout](https://vibedesign.tips/skills/kubai-wiki-layout/SKILL.md)　把全站导航、页面列表与文章大纲分成三个层次。目录独立滚动，标记当前小节，文末提供帮助和上下篇，窄屏把章节入口放到可达位置。

**[Atlas · #200](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/200)**　测试起点、中段、末尾、深链接与返回。固定栏不能遮住锚点，切章后焦点可定位。短文可省去第二层目录。

### [028　消除界面里的布局偏移](https://vibedesign.tips/zh/028-layout-shift/)

按钮加载、选中字体变粗、校验消息或图片解码都会把附近的目标推开。

[kubai-layout-shift](https://vibedesign.tips/skills/kubai-layout-shift/SKILL.md)　先比较各状态占用空间。为媒体预留比例，按最长文字或最宽数字规划宽度，给校验行、字体回退和滚动条留稳定空间。

**[Atlas · #199](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/199)**　只为可预知的变化预留。记录点击前后相邻目标边界与焦点，避免只看页面指标。允许内容真的变长时自然重排，不能为稳定而裁字。

### [029　内容空间不足时的 4 种处理技巧](https://vibedesign.tips/zh/029-text-overflow/)

同前缀文件名全部右侧截断，剩下的字符串完全相同。

[kubai-text-overflow](https://vibedesign.tips/skills/kubai-text-overflow/SKILL.md)　先保留识别信息，省掉重复段。按内容分别用中间省略、末尾保留、容器收缩或滚动边缘提示，只有确实截断时提供全文。

**[Atlas · #199](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/199)**　金额、日期和关键状态不能被截去。缩放、窄屏、键盘、触摸和读屏仍能核对全文，复制取得原值，滚到尽头时遮罩消失。

### [033　复杂内容的 4 个布局技巧](https://vibedesign.tips/zh/033-crowded-layouts/)

相同强度的卡片边框让密集表单失去重点，减少文字又会损伤信息。

[kubai-crowded-layouts](https://vibedesign.tips/skills/kubai-crowded-layouts/SKILL.md)　由弱到强选留白、线、底色、外框。固定同类字段位置，短事实分列，长信息独占一行，用合适的控件表达比例、成员与状态。

**[Atlas · #199](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/199)**　沿用间距和焦点预算。整理前后核对字段、主操作与边框数量，小窗折列、长译文和镜像方向仍然可辨。只有位置足以表达时才省可见标签。

### [036　侧边栏的 3 种样式与移动端适配](https://vibedesign.tips/zh/036-sidebar-styles/)

在表格上悬浮整条导航会挡住第一列，对画布使用挤压式折叠又会移动正在编辑的目标。

[kubai-sidebar-styles](https://vibedesign.tips/skills/kubai-sidebar-styles/SKILL.md)　先判断页面和侧栏谁在上方，再选择同层分割、浮于画布或让内容内嵌。层级决定折叠轨迹、圆角和第二栏如何借宽。

**[Atlas · #200](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/200)**　保留导航顺序和用户选择。表格收起仍可点图标，画布不重定位。窄窗临时收起不覆盖宽屏偏好，重开无闪动，抽屉关闭归还焦点。

## 视觉效果 · 让材质服务于内容

### [010　液态玻璃材质](https://vibedesign.tips/zh/010-liquid-glass/)

一块透明面板遇到浅色天空和暗色照片时，同一组字色与模糊会给出完全不同的可读性。

[kubai-liquid-glass](https://vibedesign.tips/skills/kubai-liquid-glass/SKILL.md)　先筛有背景信息的表面，分离染色、背后滤镜、边缘光与前景。折射局限在边缘，采样不可用时用主题保底，保持排版和布局。

**[Atlas · #193](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/193)**　迁移分层与失败处理。对暗亮高纹理背景复核文字与控件。局部 Web 透镜不提供 OS 背板能力，不自动启动 HyperGlass。强制不透明时复核最终合成。

### [003　Dither 与 ASCII 参数化效果](https://vibedesign.tips/zh/003-ascii-dither/)

ASCII 和抖色图案容易变成与原图无关的纹理噪声。

[kubai-ascii-dither](https://vibedesign.tips/skills/kubai-ascii-dither/SKILL.md)　从素材亮度采样，分别映射到字符密度或有限色阶。把阈值、网格、遮罩和配色拆开，调参时提供可恢复起点。

**[Atlas · #201](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/201)**　限于已获准使用的非关键信息图。保留原图和替代文本。缩小或失去图形能力后仍能识别主体，视频离屏停止处理。

### [013　有物理质感的冲击波光环](https://vibedesign.tips/zh/013-shockwave-glow/)

冲击波传达“操作已启动”，但全屏折射会把文档与工具栏一起扭曲。

[kubai-shockwave-glow](https://vibedesign.tips/skills/kubai-shockwave-glow/SKILL.md)　先定触发事件和波源，再把色环、形变、色散作为独立层。让形变范围跟随波前，限制在许可区域，按平台选择实现。

**[Atlas · #201](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/201)**　只在低频、有明确意义的操作上考虑一次。重复聚焦不循环触发，文字和工具栏保持清晰，结束停止绘制。替代为静态聚焦边框。

### [018　会倾斜、能翻转的 3D 镭射卡片](https://vibedesign.tips/zh/018-holo-card/)

身份或收藏卡可以用角度唤起材质感，但倾斜本身不能成为读取权益的条件。

[kubai-holo-card](https://vibedesign.tips/skills/kubai-holo-card/SKILL.md)　将指针位置映射到卡面法线、反光与分层视差，翻面单独处理厚度和正反面遮挡。把质感与交互开关分离。

**[Atlas · #201](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/201)**　只给少量有身份语义的对象。键盘和点击可翻面，背面隐藏时不进焦点序列。快速反向不露双面。默认不引入永动或传感器权限。

### [021　景深环形卡片与流体渐变](https://vibedesign.tips/zh/021-ring-cards/)

环形展陈用近远关系突出当前对象，但透视和模糊会让普通列表难以查找。

[kubai-ring-cards](https://vibedesign.tips/skills/kubai-ring-cards/SKILL.md)　把环内与环外看成两种视角。深度影响清晰度、尺度与遮挡，材质、翻面和相机切换分别控制。

**[Atlas · #201](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/201)**　提炼“先确定当前对象”的展示规则。提供同序静态列表和键盘切换。密集任务、弱动效与能力不足跳过三维表现，保持对象可达。

### [024　AI 生图的点阵等待与出图动效](https://vibedesign.tips/zh/024-image-loading/)

服务端宣告完成时图像未必解码完毕，过早撤去等待层就会闪白。

[kubai-image-loading](https://vibedesign.tips/skills/kubai-image-loading/SKILL.md)　让等待纹理与显现转场独立选配，真正可显示后才交接。转场里的折射或扫光属于可选装饰。

**[Atlas · #197](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/197)**　把业务交接放在异步指南，视觉指南只引用它。验证慢解码、失败、取消、旧图迟到和多图并发。稳定后不再占用绘制循环。

### [034　分层波形光效果](https://vibedesign.tips/zh/034-bento-cards/)

悬停光效从边缘向内流动时，恰好可能穿过正文最密集的位置。

[kubai-bento-cards](https://vibedesign.tips/skills/kubai-bento-cards/SKILL.md)　控制颜色、亮部与粒子到边缘的距离。将内容区作为衰减遮罩，深浅分开，内外轮廓保持一致。

**[Atlas · #201](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/201)**　限制在有明确焦点的展示卡。用同一内容对比工作列表与展示区。无着色器时降为静态描边，离开立即收束，文字和焦点最差位置仍清楚。
