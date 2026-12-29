# Design Atlas · 识别和预防 AI 设计模板味（AI Design Slop）

## 当前结论

2026-12-28 经 Grilling 确认，以下为规划范围，尚未实现。按[领域词表](../../../GLOSSARY.md)中的 AI Design Slop 判断设计依据。新建前从内容与任务推导方向，既有界面诊断指出问题、保留项和改法。覆盖网页展示、数据工作台和桌面工具，共享判断，按平台选择手法。有任务、内容或品牌依据的卡片、渐变和毛玻璃可以保留，仍须遵守可访问性和既有不可豁免规则。只有可复现的客观缺陷才考虑自动检查。

- 已确认采用轻量推导。根据当前设计与可用材料选择首屏对象、动作和一种备选结构。只在缺失信息会改变方向时询问。允许共用有依据的结构，不强制联网、写跨项目历史或每次给多套稿。
- 已确认先核实事实与任务，再查结构、视觉与交互。只读审查给出最值得改的一处及保留理由，允许无需改动。已认可的结构只在授权范围内局部精修。
- 已确认沿用一个 Skill、现有检查、CLI 和版本。验收采用成对样例、真实模型同题对照与核心交互实测。仅当原生行为变化时验证对应真机路径。
- 本次交付 [Spec #218](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/218) 与 9 张子单。研究、定义和验收计划已完成。开发、候选模型对照与上线效果仍待验证。详见[逐项反例与试验](cases.md)。

**最有价值的改动是把“为什么这样排”从成稿后的部分审查，提前到新建时的首屏决策。** 真实数据的组织方式比换字体更能区分查阅、预约和排障。已有页面还要答出哪一项应当原样保留。对照样例说明，零源码发现与用户可以立刻开始操作是两件需要分别验证的事。

## 范围与方法

2026-12-28 对照 [dev 基线 dff24715](https://github.com/bahayonghang/my-ai-cli-toolkit/tree/dff24715eec8a6aaf8f675addaf8c39f07547da8)，Design Atlas 1.0.0 的 Skill 子树为 `0330af5e47979347dfcedef5bba8fa9ac290a3cb`。已纳入 [#191](../design-atlas-191/prior-art-research.md) 和 [#206](../design-atlas-206/prior-art-research.md) 的成果。以下证据直接取自项目源码、5 个指定仓库的临时浅克隆和公开仓库元数据。没有安装上游 Skill、执行它们的代码、调用第三方生图服务或复制它们的包。链接固定到此次读取的提交。

沿用 [Atlas 的 Library 交接约定](../../../skills/development-workflows/design-atlas/reports/creation-handoff.md)。按 qiaomu-meta-skill 2.8.1 检查用户意图、触发与排除、按需加载、输出、可复现性和证据边界。双目录检索只用于校准这五组的覆盖面。优先级来自用户指定范围、与实际任务的重合程度和可迁移的机制。

| 检索意图 | skills.sh 条目 | SkillsMP 条目 |
| --- | ---: | ---: |
| anti slop design | 89 | 10 |
| ui design critique | 96 | 9 |
| interface animation | 96 | 7 |

首轮 Windows 子进程未识别 npx，使用当前进程显式解析已安装的 npx.cmd 后以严格模式重跑。六次查询均成功，按仓库与 Skill 身份归并得到 299 个候选族。按仓库、入口路径与实际提交核对指定的五组。五个仓库在查询时均未归档且 GitHub 未标记为 fork。对同一来源的改名、旧入口、历史引入不重复计数。特别是 Atlas 已采用 Hallmark 的部分门禁和动效库先例，两者不能当作独立验证。

| 指定来源和固定提交 | 提交日 | skills.sh 安装量¹ | SkillsMP 星数¹ | GitHub 仓库星数 | 许可线索 |
| --- | --- | ---: | ---: | ---: | --- |
| [no-slop-design 1.24.0 · ae2ecc20](https://github.com/agshinrajabov/no-slop-design/tree/ae2ecc20970ff982a7f2cc7b145d859e1df9ef21) | 09-25 | 70 | — | 157 | MIT |
| [Hallmark 2.0.0 · 04977e15](https://github.com/Nutlope/hallmark/tree/04977e15f3dfd6ee4b74c887dac3eb52665d6c92) | 11-11 | — | — | 73,280 | MIT |
| [design-anti-slop · 5937afd3](https://github.com/prathameshagrawal/design-anti-slop/tree/5937afd3cd2fd271d0655bf166c1e115dc817f4c) | 05-10 | 153 | — | 200 | README 声明 MIT，未见独立许可文件，API 未识别 |
| [no-slop-ui 0.8.3 · 50a6a729](https://github.com/LeoStehlik/no-slop-ui/tree/50a6a729f009597b3d1b992af475c455bec777ba) | 12-24 | — | — | 466 | MIT |
| [UI 工程技能集 · 3ee2f065](https://github.com/emilkowalski/skills/tree/3ee2f065beba5b627beba0217d79d17b9c2a8423) | 12-27 | 566,000 / 201,300 | — | 68,835 | MIT |

¹ 2026 年，日期采用克隆提交的日期。末行安装量分别属于 emil-design-eng 和 break-ui。另命中 apple-design（404,700）和 remove-animations（120,400），后者在当前快照没有独立入口，均未合并计数。破折号表示本轮检索没返回对应数据。没有用户评分证据（rating evidence unavailable）。仓库关注、安装量与设计效果分开。未逐行审计所有脚本，不能据此作供应链安全保证。

## 五组参考如何影响同一项设计决定

### 1. no-slop-design 先决定什么值得看、什么值得做

[入口](https://github.com/agshinrajabov/no-slop-design/blob/ae2ecc20970ff982a7f2cc7b145d859e1df9ef21/SKILL.md#L21-L93)将表现强度、可交互程度和设计语言分开。[九项观察](https://github.com/agshinrajabov/no-slop-design/blob/ae2ecc20970ff982a7f2cc7b145d859e1df9ef21/references/design-language.md#L42-L61)覆盖明暗、色度、字体、密度、圆角、画面材料、布局、动效和控件。它测量首屏来检查口头描述是否与结果一致。比如一个说自己以照片为主的页面，如果首屏只有表格，就需要重新解释方向。两个同为轻量排版的页面，可以分别是纯阅读和复杂筛选。不要从风格安静推导交互也应该少。

[任务与表现](https://github.com/agshinrajabov/no-slop-design/blob/ae2ecc20970ff982a7f2cc7b145d859e1df9ef21/SKILL.md#L148-L181)要求主交互真正给出结果，结果能进入下一步。对装帧课程，选择日期后可见适用场次，随后选座保留日期。悬停放大封面没有完成这个工作。对读者，索引和条目本身就有价值，不必增加互动部件。零照片可以是有依据的选择。

**取舍**　#219、#220 保留对象、动作、材料来源、备选和可观察结果。把跨项目重复检查收敛到本次请求的同题对照，借鉴[跨行业测试](https://github.com/agshinrajabov/no-slop-design/blob/ae2ecc20970ff982a7f2cc7b145d859e1df9ef21/evals/06-design-language.md)检验是否只换了品牌名。上游的[历史记录脚本](https://github.com/agshinrajabov/no-slop-design/blob/ae2ecc20970ff982a7f2cc7b145d859e1df9ef21/scripts/design_log.py)会跨项目保存信息，竞品测量和素材搜集也可能联网。Atlas 不默认建立这些记录，不固定调研配额、章节数、审美分数或强制交互。上游自报的命中率没有在此复现。

### 2. Hallmark 将页面用途与主题材质分开

[素材与构图](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/SKILL.md#L72-L102)先区分可证实事实、可展示内容和缺失证明。[按访问目的编排](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/references/anatomy.md#L15-L50)会把订座、到访、试用的顺序分开。对照同类相邻产品，如果只需替换名称，检查有没有遗漏了决定结构的证据。对同一类标准任务，替换后成立并不自动构成缺陷。

[工具界面分支](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/references/flow.md#L49-L65)主动撤掉营销页的篇幅、首屏宣传和装饰节奏要求。[首屏复核](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/references/review-hero.md)限制作者对复核者的暗示。值得借用的是「使用者看到什么、能否开始、哪些材料仍缺」，同时给复核者原始任务，避免把阅读页错当转化页。

**取舍**　#219–#221、#226 将首屏和任务绑定，保留合理惯例。Atlas 的 50 项材质主题及[门禁编号](../../../skills/development-workflows/design-atlas/references/anti-slop.md#L5)已与旧提交 `8f6969f8` 有渊源。新快照会对若干风格作更强限制，不能覆盖 Atlas 的 Floor、House、Reflex 和 Finish。旧编号沿用项目本地语义。拒绝随机抽主题、CSS 印章、强制重排、自动素材库和整套扫描器移植。[钩子安装](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/scripts/install-hook.mjs)能改设置，[图像脚本](https://github.com/Nutlope/hallmark/blob/04977e15f3dfd6ee4b74c887dac3eb52665d6c92/skills/hallmark/scripts/imagegen.mjs)能读取环境凭据并发起外部请求，均不进入方案。

### 3. design-anti-slop 先找根因，再决定改动深度

[入口](https://github.com/prathameshagrawal/design-anti-slop/blob/5937afd3cd2fd271d0655bf166c1e115dc817f4c/skills/design-anti-slop/SKILL.md)把生成前准备、成稿诊断和已定结构精修分开。它的 9 个视觉、9 个结构和 7 个概念问题各有合理反例。诊断时视觉特征容易先被发现，但决定改法的是问题所在层次。即便品牌色略显普通，如果承诺真实、入口清楚，换色收益也很小。反之，一幅精美但不能证明产品用途的图应先追问可用证据。

[审查流程](https://github.com/prathameshagrawal/design-anti-slop/blob/5937afd3cd2fd271d0655bf166c1e115dc817f4c/skills/design-anti-slop/workflows/post-gen-audit.md#L7-L71)在认为某个特征有问题前先排除合理用法。[局部精修](https://github.com/prathameshagrawal/design-anti-slop/blob/5937afd3cd2fd271d0655bf166c1e115dc817f4c/skills/design-anti-slop/workflows/iterative-polish.md#L7-L23)把已确认结构当作约束，按对象挑出信息最薄弱的一处。优先恢复用户完成任务需要的事实和状态。例如把「处理中」挂回具体记录并给失败后的恢复动作，只有确有数据时才增加时间戳或趋势。

**取舍**　#222、#223 沿用分层判断与保留反例。将 25 项映射到[现有判断与复测](cases.md)，不引进第二套编号、总分、强制五问和逐项确认。仓库只有说明性内容，许可只见 [README 的声明](https://github.com/prathameshagrawal/design-anti-slop/blob/5937afd3cd2fd271d0655bf166c1e115dc817f4c/README.md#L34)，仅研究方法，独立撰写例子与检查。

### 4. no-slop-ui 要求起点公平、结果可核实

[布局与复核](https://github.com/LeoStehlik/no-slop-ui/blob/50a6a729f009597b3d1b992af475c455bec777ba/SKILL.md#L26-L46)先看相邻界面与真实数据。去除一个重复数值前，先判断它是否表达筛选范围。显示“8 条”两次可能冗余，显示“筛选后 2 条，共 8 条”则提供了恢复线索。复核时将两版的记录、排序、过滤、选中、滚动位置、窗口和主题对齐。若新版一开始已展开目标行，不能据此断言排障更快。

[检查表](https://github.com/LeoStehlik/no-slop-ui/blob/50a6a729f009597b3d1b992af475c455bec777ba/examples/review-checklist.md#L5-L32)要求主要动作、恢复动作和第二个状态都能说清。选中记录后切换列表或详情，再返回，所指对象应可追踪。合成的成功提示不能证明业务操作成功。

**取舍**　#221、#223、#224 采用相同起点、保留线索、真实动作与恢复。原作者给后台的固定尺寸、字体和禁用玻璃建议与 Atlas 桌面设计可能冲突。保留现有材质选择、减透明降级与可读性要求。上游[校验器](https://github.com/LeoStehlik/no-slop-ui/blob/50a6a729f009597b3d1b992af475c455bec777ba/scripts/validate_skill_repo.py)检查包装、链接和元数据，不能替代可操作界面的验收。

### 5. UI 工程技能集用状态变化检验设计

第五个仓库含 17 个 Skill 入口。本次重点读与问题直接相关的六个，区分设计判断、主动施压与偏好治理。

- [emil-design-eng](https://github.com/emilkowalski/skills/blob/3ee2f065beba5b627beba0217d79d17b9c2a8423/skills/emil-design-eng/SKILL.md#L35-L62) 先判断频率、触发方式和目的。高频切换优先立即生效，低频状态解释可以保留必要运动。无需把某个频次阈值写成跨平台硬线。
- [choreograph](https://github.com/emilkowalski/skills/blob/3ee2f065beba5b627beba0217d79d17b9c2a8423/skills/choreograph/SKILL.md#L113-L129) 检查父层和子项是否重复入场、退出时能否反向、中途新请求会不会叠出两个状态。减弱动效后也要保留信息顺序。
- [improve-animations](https://github.com/emilkowalski/skills/blob/3ee2f065beba5b627beba0217d79d17b9c2a8423/skills/improve-animations/SKILL.md) 区分审查、找机会、删除和修复已有动效。先回答用户问的那一种，避免以审查名义改代码。
- [break-ui](https://github.com/emilkowalski/skills/blob/3ee2f065beba5b627beba0217d79d17b9c2a8423/skills/break-ui/SKILL.md#L29-L81) 从输入边界换入可信极值，测试空、单条、多条和相近标识符。把样式改坏再给截图不能证明原组件存在缺陷。
- [fix-layout-shift](https://github.com/emilkowalski/skills/blob/3ee2f065beba5b627beba0217d79d17b9c2a8423/skills/fix-layout-shift/SKILL.md#L26-L40) 关注加载后迟到响应、字段报错、计数跨位引起的误点。区分用户主动展开与无预期位移。隐藏整个页面不会解决位置不稳。
- [learn-taste](https://github.com/emilkowalski/skills/blob/3ee2f065beba5b627beba0217d79d17b9c2a8423/skills/learn-taste/SKILL.md#L23-L62) 提醒区分项目惯例与单次偏好。Atlas 仅采纳适用范围判断，不自动翻查其他会话、写入偏好或改宿主配置。

**取舍**　#224、#225 验证任务中的压力和中断。既有[动效库规范](../../../skills/development-workflows/design-atlas/references/motion-libraries.md#L118-L130)已吸收该仓库历史入口，当前快照按现有名称核对。复用已有动效、焦点和材质规则，不安装上游包，不在用户项目内注入调试开关，不要求为普通改稿跑完整站点矩阵。

## Atlas 已经具备什么，在哪里补足

| 用户路径 | 已有依据 | 新增判断或证据 |
| --- | --- | --- |
| Build | [入口](../../../skills/development-workflows/design-atlas/SKILL.md#L50-L57)优先设计契约，按需选型。现有[构图](../../../skills/development-workflows/design-atlas/references/implementation.md#L101-L127)已从编码开始防模板，先验证主页面再推广 | 让真实对象、内容顺序、第一步及备选在写页面前可解释。主题可提供材质，不能单独决定结构 |
| Problem 与 Audit | [只读分支](../../../skills/development-workflows/design-atlas/SKILL.md#L67-L77)与[逐项判断](../../../skills/development-workflows/design-atlas/references/anti-slop.md#L157-L185)已有位置、证据、保留项和五种结果 | 将多个症状归回一个受阻任务，说明最优先的一项，也能得出无需改变。截图未显示或无法推断的状态单列 |
| Restyle | [八维诊断](../../../skills/development-workflows/design-atlas/references/restyle.md#L13-L28)已问哪些元素可以放到任何产品。[精修](../../../skills/development-workflows/design-atlas/references/craft-polish.md#L5-L23)要先解决间距、层级、排版，再选最小改动 | 区分“结构可调整”和“只想精修”。后者从对象缺失的事实、归属和状态中选一处，以另一状态验证未损坏其他内容 |
| 工作台、桌面、动效 | [信息层级](../../../skills/development-workflows/design-atlas/references/information-hierarchy.md)、[材质](../../../skills/development-workflows/design-atlas/references/desktop-materials.md)和[中断](../../../skills/development-workflows/design-atlas/references/craft-polish.md#L55-L84)已存在 | 重放同数据不同任务、长标识与迟到响应。分开验证减弱动效和减透明，原生样例不冒用 Web 证据 |
| 独立复核 | [输入与十问](../../../skills/development-workflows/design-atlas/references/review-prompt.md#L5-L60)中颜色复核明确传递原始请求，通用输入缺少同等清晰的任务与保留范围。[裁决](../../../skills/development-workflows/design-atlas/references/review-prompt.md#L132-L148)已有三档 | 让复核者看到原任务和中立输入，隔离实现者论证。用同一页面的不同任务、局部可修和结构错位校准裁决 |
| 验收 | [原有 202 条评测](../../../skills/development-workflows/design-atlas/evals/evals.json)与[成对运行方法](../../../skills/development-workflows/design-atlas/evals/README.md)已覆盖多类问题。全词搜索 202 条未见 ship 或 rebuild，不能据此推断完全没有相关评测 | 直接验三档裁决与证据缺口，复用 [#217 同题隔离方法](../../../skills/development-workflows/design-atlas/reports/217-models.md)，同时量误报与漏报 |

[规则表](../../../skills/development-workflows/design-atlas/references/anti-slop.md#L12-L118)实数为 77 条。按等级分为 Floor 25、House 10、Reflex 37、Finish 5。按检查方式分为纯机械 31、纯判断 44、两者都有 2，故机械检查有 33 项、判读有 46 项，不能直接相加。DA1–DA15 全为判断。Floor 不可豁免。合理风格仍按现有条款处理声明和豁免，不能用“看起来有用”冲销检测失败。退出 0 只说明没有开放的 FAIL 或 REFLEX，1 表示存在开放发现，2 表示输入异常或未扫描到可读文件。规则归属见 [ADR 0003](../../../docs/adr/0003-design-contract-lifecycle-and-modular-boundaries.md) 和 [ADR 0006](../../../docs/adr/0006-information-hierarchy-reference-and-judged-gates.md)。

### Qiaomu 取舍与证据等级

| 决策 | 对应方案 |
| --- | --- |
| Keep · 保留 | 既有设计优先、单入口、只读请求零项目写入、事实诚实、可访问性底线、离线选择和平台分工 |
| Adapt · 调整 | 将调研问卷缩成“已有依据、用户任务、首屏对象、备选成本”。将风格禁令变成任务反例和适用条件。测试压力数据只进入隔离环境 |
| Reject · 排除 | 随机避重、跨项目偏好库、统一分数、机械推断作者、无条件禁玻璃、自动联网、生图、依赖和钩子安装 |
| Invent · 本项目组合 | 固定品牌换任务，固定任务换数据，固定画面换复核目标。每次只改变要研究的变量。用保留、局部改、须重构三档判断，对照实际可操作结果 |

**设计依据**　研究中的多组来源都支持从真实任务推导界面。条件、反例、验证结果放在同一条用户路径中，比新增一批名称相似的门禁更容易区分问题原因。具体实现可复用现有按需参考、问题索引与测试输入。

**已验证事实**　两页基线在同一机械结果下有不同的首屏表现。当前触发报告与 Skill IR 可以重新导出。对照证据及 qiaomu 通用校验差异见[试验记录](cases.md)。没有通过新旧候选试验验证的设计优势。

**待验假设**　提前比较一种备选能减少无依据的同构，给复核者原始任务能减少误删，压力输入能暴露正常数据下不可见的故障。缺少候选真实模型、原生运行变化、长期使用和审美盲测证据。不能将对上游的阅读、GitHub 指标或静态样例当作这些效果的证明。

## GitHub 交付关系

[父单 #218](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/218) 有 18 条用户故事。2026-12-28 回读 GitHub，核对 10 个议题的标题、正文、状态与 ready-for-agent 标签，9 张原生子单、10 条直接阻塞关系、46 项验收条件。以下状态表示建单时的依赖，后续以 GitHub 为准。

| 子单 | 可独立观察的行为 | 直接依赖 | 父单故事 |
| --- | --- | --- | --- |
| [#219](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/219) | 从真实任务和已有素材推导首屏方向 | 可开始 | 1–4 |
| [#220](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/220) | 让同品牌查阅页和预约页各自支持首要任务 | #219 | 2、4–6、9 |
| [#221](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/221) | 让工作台按比较或排障组织同一批数据 | #219 | 7–9 |
| [#222](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/222) | 只读诊断模板味，定位根因并保留合理设计 | 可开始 | 9–11 |
| [#223](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/223) | 在已确认布局内精修一处并验证保留项 | #222 | 9–12 |
| [#224](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/224) | 用边界数据、空结果和失败恢复检验界面 | 可开始 | 11、13–14 |
| [#225](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/225) | 复测桌面高频操作的中断、焦点与降级 | 可开始 | 9、15–16 |
| [#226](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/226) | 让独立复核依据原任务区分通过、局部修正和重构 | #222 | 10–12、17 |
| [#227](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/227) | 用隔离安装、真实模型和交互回放验收去模板味效果 | #220、#221、#223、#224、#225、#226 | 1–18 |

独立开工的四项分别覆盖新建、诊断、边界输入和桌面中断。#227 仅列六个直接前置，#219 和 #222 由它们传递覆盖。旧版 [#205](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/205) 和 [#217](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/217) 提供方法与基线，不作为新阻塞项。
