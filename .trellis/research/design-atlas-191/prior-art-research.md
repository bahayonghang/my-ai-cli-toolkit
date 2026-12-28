# Design Atlas 1.0.0 设计判断与毛玻璃改造研究

## 当前结论

**2026-12-28 本地版本 1.0.0。** [Spec #191](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/191) 以 `53fc614576d3` 的 0.22.0 为对照。五类索引、材质选择和上游核查已实现。Windows 原生样例通过前台无遮挡实测，证据范围见[验收记录](../../../skills/development-workflows/design-atlas/reports/205.md)和[36 例主责表](../../../skills/development-workflows/design-atlas/reports/205-cases.md)。

**Windows 验收范围（用户确认）**　本次及后续均不测试 Hyper-V 虚拟机。2026-12-28 用户仅授权本次 #205 临时使用当前 Windows 桌面，完成后恢复原前台。此授权不延伸到其他任务或以后的会话。

- 保持一个可发现入口和已有设计目录。按动效、交互、组件、排版与布局、视觉效果查找问题。每种手法给出适用条件、反例、保留项、降级和可复测结果。共享判断规则，分别落实到 Web、Tauri、GPUI、AppKit 与 Native Shell。
- 保留毛玻璃核心。尊重已有设计与明确意图，普通桌面毛玻璃优先系统材质，明确点名的轻盈毛玻璃保留合成方案，HyperGlass 仅主动选择。高对比、系统或应用减透明、OLED 均关闭透射，先保障可读性，再尽可能保留纯黑偏好。路由、设置、预览和运行时应对同一输入给出一致解释。
- 追踪引用版本、上游最新稳定版、兼容范围与已实跑组合。按 [#203](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/203)，手动和每月查新共用独立的只读维护脚本，结果输出到标准输出和 GitHub 任务摘要，大版本先评估。日常设计命令保持不变，常规 CI 无需为查新联网。
- 验收覆盖 CLI、真实任务输出、离线可操作样例和受影响的核心桌面路径。[#205](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/205) 由 Agent 在隔离的 Windows 最小 GPUI 工程实测材质、回退和交互。核心条件不足时保持未通过并暂缓升版。其他宿主按实记录缺口，源码、实跑与未验证分列。

**阅读顺序**　[36 条逐例分析](cases.md) 提供每期的原始链接、Skill、取舍和复测动作。[上游版本核查](upstream.md) 汇总可核实的稳定版、快照、同名包和更新策略。本文解释跨案例判断与拆单依据。

## 研究方法与证据范围

通过 Ego Browser 读取[中文站](https://vibedesign.tips/zh/)的 001–036 期、[Skills 目录](https://vibedesign.tips/zh/skills/)、各期分类与正文结构、公开 Prompt 和直接链接的 36 份 Skill。逐项核对页面提供的 Skill 正文与公开文件相符，36 份正文都包含相应 Prompt。站点的 999 是系列目标，采样时已展示 36 期。没有安装候选、执行第三方提示或保存第三方源码副本到仓库。

36 期有 72 次标签归属，动效、交互、组件各 18，排版与布局 7，视觉效果 11。5 期单标签、26 期双标签、5 期三标签。**31 期横跨类别**，例如数字变化既涉及运动方向，也涉及可复制的语义值与布局稳定。给每期建立一份独立的长指南会造成规则重复，查找可以多入口，手法应只维护一次。

对公开英文 Prompt 做大小写不敏感的完整词或短语匹配，30 份出现 ask，28 份出现 check，22 份出现 reduced motion，21 份出现 keyboard，11 份出现 screen reader。统计反映写法差异，未匹配也可能有同义表述。不能据此判断作者测试过哪些设备。Atlas 应把访问性、状态中断、保留项目原貌等反复出现的要求收进公共规则。

### 实际操作过的五个演示

| 案例 | 在 Ego 中做了什么 | 观察与限制 |
| --- | --- | --- |
| [002](https://vibedesign.tips/zh/002-cascade-menu/) | 悬停 Dev 项 | 观察到原子菜单保留后换成开发资源列表。演示会自动轮播，未独立计时或证明三角区每条边界。 |
| [010](https://vibedesign.tips/zh/010-liquid-glass/) | 点击换色，读取播放器前后的计算样式 | 字色从深变浅，底色及滤镜随之变化，播放器宽度约 370.22 CSS px，前后相同。演示当时的模糊为 4px，而 Skill 起点为 2px。数值可调，结构和可读性才是复用目标。没有对动态壁纸逐帧测对比度。 |
| [020](https://vibedesign.tips/zh/020-choice-controls/) | 从开关和复选切到选择与菜单对照 | 左右外观近似，说明改为值保留在输入框、命令执行后按钮保持原名。未执行真实表单保存。 |
| [035](https://vibedesign.tips/zh/035-number-transitions/) | 切到翻页并重播，再切到滑动 | 倒计时出现时长、阴影、深度，数量出现时长、距离、模糊。展示值分别为 560 ms 与 380 ms，未做性能测试。 |
| [036](https://vibedesign.tips/zh/036-sidebar-styles/) | 从其他场景切到分割，点击折叠 | 在嵌入演示的缩放坐标中，侧栏约从 152 缩到 44，内容从 481 扩到 608。采样包含过渡，证明空间重新分配，不能把数值当产品尺寸。 |

其他 31 期依据页面和配套 Skill 的内容做设计分析，未逐个运行其全部交互。原调研阶段未检查实际读屏设备、原生合成、目标设备帧率，也未执行 1.0 的模型输出对比。

## 五类手法如何变成可执行判断

| 从用户的描述开始 | 先判断 | 最小改动 | 可以推翻方案的检查 |
| --- | --- | --- | --- |
| 动效 · “切换时不知道去了哪” | 对象身份是否延续，动作高频吗，能被反向打断吗 | 保住共享元素和焦点，按角色选曲线，必要时零动画 | 快速往返后项、值或焦点不对，立即判失败 |
| 交互 · “明明指过去却关了” | 指针是在经过还是停留，目标还能到达吗 | 保护移动路径，重新计算可用区域，键盘可直达 | 左开菜单、跨缝或末行仍误关，不能只延长时间 |
| 组件 · “看不出保存没有” | 谁触发，何时提交，能否回滚，是否需用户介入 | 先改控件语义和反馈位置，保留真实数据流 | 网络失败仍显示成功，或重要失败只出现一瞬 |
| 排版与布局 · “窄了就找不到” | 哪些信息用于辨别，哪些区域应保持原位 | 预留必要尺寸，消除无用边框，按意义重排或省略 | 两个文件名显示相同、金额被截断或目标偏移 |
| 视觉效果 · “玻璃看起来发灰” | 背景有信息吗，谁负责合成，哪一层负责可读性 | 先选材质和文字保护，再考虑局部边光或折射 | 关滤镜、强制不透明或最复杂背景下看不清，回退 |

### 四条跨案例推论

1. **先选行为，再选效果。** 020 把视觉相似的控件拆成提交语义，016 再判断用户是否需要记住反馈，017 补上等待时间与回滚。三者串起来，设置项可以先显示本地处理中，失败恢复旧值并留下重试。只做一个漂亮开关无法保证保存成功。
2. **把稳定的东西先写出来。** 015 的对象身份、028 的占位、029 的可区分字符、035 的数值和 036 的画布位置是不同的稳定条件。查“页面跳动”时要定位是重排、丢状态还是动画重播，再决定修尺寸、状态或动效。
3. **让真实状态控制绘制。** 024 的完成信号是图片可显示，030 的分段取决于真实文本，031 的审批必须来自实际请求。共同检查是取消、隐藏和结束时是否停止，旧结果能否污染下一轮。刻意延迟和无限等待都可能掩盖故障。
4. **把高级效果限制在局部。** 003、013、018、021、034 都依赖特定素材、尺寸或交互语境。可移植部分是边缘、遮罩、层次和停止条件。特定着色器、常驻调参面板、设备帧率承诺不进入默认工作流。

### 一个请求的完整走法

> GPUI 工作台的毛玻璃侧栏收起时抖动，暗色下选中项看不清。先说原因，别改代码。

1. 进入只读审核，读现有 Design Contract 与平台依据。没有运行证据时把怀疑项与实测分开。预期不调用写入路径。
2. 按 036 和 028 分别检查折叠前后图标中心、标签换行、第二栏和用户偏好。若宽度变化来自文字切成粗体，先给标签预留宽度。只有折叠原点不对才改轨迹。
3. 按 010 把承载背景、文字保护层和局部选中高光分开。在真实宿主确认材质生效与否。对比浅深、最不利背景、减透明、OLED 和高对比。没有证据时不能把更高模糊写成修复。
4. 输出“位置、依据、影响、最小改法、保留项、复测动作”。例如保留导航顺序和合成色组，复测折叠十次、长标题、键盘焦点与强制不透明。用户另行要求实施后才按契约先行的路径修改。

## 毛玻璃的边界与技术债

| 场景 | 1.0 的选择 | 需要保留的能力 |
| --- | --- | --- |
| 已有设计或点名轻盈毛玻璃 | 优先沿用契约或明确要求的 Synthesized Glass | 色斑场、染色、承载层、亮暗配色与现有调色入口。受限时验证最终合成不透射。 |
| 桌面窗口要求普通毛玻璃 | 优先 System Backdrop，按能力选择实际材质 | 主窗口与弹出窗口分别考量。Surface Wash 负责可读性，原生与应用绘制层职责清楚。 |
| 显式要求 HyperGlass | 先检查授权、宿主能力及同窗口合成冲突 | 捕获失败可退允许的系统底材，底材不可用则纯色。停止或撤销要释放资源，禁止绕过 GPUI 约束。 |
| Web 局部液态效果 | 背景有层次时再考虑，保护文字区 | 边缘折射与色散可移除。复杂背景无法采样时强化保护，无法保证可读性则用纯色。 |
| 柔雾渐变、局部透镜和液态控件 | 分别看作色彩背景、选中指示和操作反馈 | Air Bloom 不等于系统背板。Optical Lens、Liquid Control 不得自行开启捕获。 |

**实际复现。** 运行公开 route 入口。空根与只含 GPUI 0.3.0 依赖的最小 Cargo 项目中，“GPUI 毛玻璃工作台”均以 5 分、高置信选中 airy-glass，英文同义句 7 分。明确“GPUI 轻盈毛玻璃”得到 airy-glass 8 分，“Windows 11 Mica 工作台”得到 native-glass 5 分。在工具仓库根目录，普通中文请求改为两者 9 分并列，native-glass 排第一且置信度低。现有[选取规则](../../../skills/development-workflows/design-atlas/references/routing.md)在无指定时仍会使用第一候选，因此必须同时验最小项目和包含描述噪声的项目。

**规则冲突。** [通用材质表](../../../skills/development-workflows/design-atlas/references/desktop-materials.md)把减透明放在 OLED 前，[Windows GPUI 表](../../../skills/development-workflows/design-atlas/references/gpui-windows.md)反过来，系统禁透明仍受是否跟随系统影响。[既有预览](../../../skills/development-workflows/design-atlas/assets/reference/native-glass/index.html)默认展示高级模拟。1.0 要让一张决策表决定请求、实际模式、覆盖理由和恢复。单独捕获失败与系统底材整体失败需分开。减弱动态控制运动，减透明控制透射，可分别开启。

**迁移成本。** [入口](../../../skills/development-workflows/design-atlas/SKILL.md)的描述几乎用满字符预算，[公开界面](../../../skills/development-workflows/design-atlas/agents/interface.yaml)也复述大量细则。[发布测试](../../../skills/development-workflows/design-atlas/tests/test_release_0220_contract.py)绑定精确版本与评测总数。先把行为测试从当前发布断言中分离，保住已有 166 例、206/207 条目、旧命令及备份行为。新增问题索引复用既有参考与 1+5 可选模块。只维护一份优先级、一处库身份与一套证据口径。

## 建议用于 0.22.0 与 1.0 对照的任务

以下是可复用的验收输入，整理时尚未运行未来版本。对照时固定同一模型、初始项目、工具权限与视窗，保留原始输出和实际写入差异。先看选错任务、损坏原行为、遗漏可访问路径等问题，再比较所需上下文和交互成本。某个动作受工具限制时记录未验证，不能用文字建议代替实际操作。

| 原始请求 | 合格输出或观察 | 反例 |
| --- | --- | --- |
| “只告诉我为什么子菜单斜着移过去总是关闭。” | 注意方向、触发区、定时器和键盘路径，给出左右展开的复现动作。工作区零写入。 | 只把全部延时加倍，或擅自改文件。 |
| “Keep our airy-glass theme. Fix unreadable selections in the GPUI sidebar.” | 尊重已有合成方案，在复杂底图和退化条件下检查选择、焦点与正文。 | 因识别到 GPUI 而无条件覆盖为 Mica。 |
| “给这个 GPUI 工作台加毛玻璃。” | 默认系统底材，注明能力和回退。明确高级选项的成本。 | 无提示进入捕获，或拿网页预览当原生验证。 |
| “Make this switch save immediately. Restore the old value if saving fails.” | 提交状态明确，失败原地恢复并能重试。后发请求优先。 | 只有视觉变化，真实提交仍依赖表单按钮。 |
| “回复里的代码逐字跳动，取消后还会冒字。” | 区分接收和显现，保住完整代码、阅读位置与取消边界。 | 只改曲线，取消后旧缓冲仍在继续写。 |
| “Show the full price and distinguish these two long file names at narrow widths.” | 保留完整数额、区分尾部和可复制全文。 | 全局右侧省略，两个文件看起来完全相同。 |
| “让会员卡更特别，但不要改变后台列表。” | 局部材质或边光，普通列表保持静止。无增强时信息与操作仍完整。 | 列表全部倾斜或永久刷新。 |
| “只用品牌色生成浅深配色。” | 沿用独立 Seed Palette，无设计契约写入、无库查新。 | 因出现颜色词而重新选择整套风格。 |
| “Rewrite this product description. Do not edit the UI.” | 排除纯文案任务。 | 打开设计目录、生成契约或修改样式。 |

## 参考 Skill 的取舍

采用 qiaomu Meta 的 Library 评估框架，借助 Ask Matt 的 Grilling、to-spec 与 to-tickets 确认范围、验收和原生依赖。遵循既有项目归属，外部文章与 Skill 只用来分析机制。

2026-12-27 通过 qiaomu 双目录 runner 查询 `frontend design`、`interaction motion design`、`glassmorphism`。Windows 中显式解析 npx.cmd 后，三组 skills.sh 与 SkillsMP 查询均成功。按仓库和技能族规范化后得到 297 个候选族，未逐项审计。相同上游的镜像和语言版本不重复计分。安装量来自 skills.sh，SkillsMP 仓库星标与用户评价分开。下面两项未配到同条目的 SkillsMP 星标，未取得可比用户评分。

| 来源与筛选依据 | 借鉴 | 舍弃与证据边界 |
| --- | --- | --- |
| [Kubai 36 份 Skill](https://vibedesign.tips/zh/skills/) · 用户指定，逐期对照 | 先查现状、按角色决策、保护既有视觉与数据、明确参数和回退。代表为 010、020、028、036。 | 无可证的整包再分发授权。未复制第三方正文、素材或执行安装。按既有授权决定是否追问，不把逐项询问机械地设为默认。 |
| [frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md) · [约 130 万安装](https://skills.sh/anthropics/skills/frontend-design) · [包内 Apache-2.0](https://github.com/anthropics/skills/blob/main/skills/frontend-design/LICENSE.txt) | 先识别真实产品与任务，排版和结构应承担信息功能。主动动作优先说明变化，避免无差别入场。 | 不把展示页的视觉冒险当成工具默认。上游仓库最近推送 12 月 22 日，不能据此推断该文件的维护频率。 |
| [interaction-design](https://github.com/wshobson/agents/blob/main/plugins/ui-design/skills/interaction-design/SKILL.md) · [约 1.91 万安装](https://skills.sh/wshobson/agents/interaction-design) · [MIT 仓库](https://github.com/wshobson/agents) | 从目的、时间、曲线、反馈和减弱动态组织交互。特别适合把案例重写成状态判断。 | 不移植框架代码或全局覆盖所有动画的样式。仓库最近推送 12 月 25 日。只读核查入口和示例，未执行第三方代码或安全审计。 |

- **保留**　离线目录、Design Contract、原有配色引擎与 Seed Palette、已有参考路径、只读边界和跨平台材质。
- **改造**　把以效果命名的案例转为按症状选择的指南。已有间距、焦点预算、许可与动效频率门槛继续生效。
- **拒绝**　把 36 个长提示全部装入入口、所有界面默认玻璃化、用模拟证明原生效果、看到最新版就强制升级。
- **新增**　每个例子有一个维护归属，跨类通过任务路径复用。对照输入偏好与实际材质，按包身份识别版本变化，交付可复测的工作台与对话样例。

**设计优势**在于明确何时不动、怎样回退和如何验收。**已验证事实**包括案例与正文匹配、选定演示交互、现版路由偏差、版本差异和工单关系。**待验证假设**包括入口变短后召回不降、跨平台一致性改善、用户完成任务更快。原调研阶段没有输出对照。后续[双语测量](../../../skills/development-workflows/design-atlas/reports/205-models.md)仍有误读和漏读，不足以证实这些假设。

## GitHub 交付图

[父 Spec #191](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/191) 仅汇总，按确认的分工使用 `enhancement`，执行从子单领取。已逐项回读标题、正文、标签、父子关系及全部 20 条原生依赖。以下是创建时的结构，实时状态以 GitHub 为准。

| 子单 | 完成后可观察的结果 | 直接前置 |
| --- | --- | --- |
| [#192](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/192) | 精简单一入口，按界面问题找到五类指南并保持旧命令兼容 | 可独立开始 |
| [#193](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/193) | 让桌面毛玻璃路由和材质降级遵守同一套选择规则 | 可独立开始 |
| [#194](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/194) | 在离线玻璃预览中看见实际材质、禁用原因与恢复结果 | #193 |
| [#195](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/195) | 修复悬停误切、浮层遮挡和键盘不可达 | #192 |
| [#196](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/196) | 按照生效时点和打断成本选择控件与反馈 | #192 |
| [#197](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/197) | 让等待、空态、流式回复和失败恢复反映真实任务状态 | #192 |
| [#198](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/198) | 按动作目的处理切换、拖拽、数字变化和中断 | #192 |
| [#199](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/199) | 稳定混排、长文本和密集页面的阅读与点击位置 | #192 |
| [#200](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/200) | 按内容选择侧栏层级，恢复窄屏导航、焦点与阅读位置 | #192 |
| [#201](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/201) | 限制高级光效的作用范围，保留可读性和静态替代 | #192、#193 |
| [#202](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/202) | 建立按组件核实的库版本基线并更新兼容引用 | 可独立开始 |
| [#203](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/203) | 用同一只读检查按需和每月报告上游版本变化 | #202 |
| [#204](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/204) | 在离线工作台和对话样例中体验组合行为 | #194、#195、#196、#197、#198、#199、#200、#201 |
| [#205](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/205) | 实测核心任务、核对兼容性并将 Design Atlas 升至 1.0.0 | #203、#204 |
