# Design Atlas · 仪表盘去模板味与创建指导

## 当前结论

2027-01-02 经两轮 Grilling 确认，以下为规划范围，尚未实现。交付为 [Spec #260](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/260) 与 9 张子单。

- **方法进按需指南，外观单独成一个风格条目。** 仪表盘的判断方法写进一份按需读取的指南，接到现有的新建、改稿、诊断和审查分支。Fintrack 外观校正后收录为 `style:ledger-board`（账目看板），含浅色和深色，保留 MIT 署名。
- **新风格点名或对比后才选用。** 没有设计契约的经营看板仍默认用 `scene:bi`，该条目逐字节不变。看板请求会把新风格列为备选。
- **首屏由看板用途决定。** 新增状态监控、目标复盘、任务队列三类，复用已有的同类比较和排障回查。
- **改版要核对数据。** 改前盘点，改后用只读离线脚本比对并逐项说明。脚本只报告差异，不并入 `slop_check` 的退出码。
- **两个旧问题一并修。** CSS 渐变检查对靛紫漏报、对蓝色误报；任务看板请求被分到不合适的条目。
- **按可重放正反例加真实模型同题对照验收**，沿用 [#227](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/227) 的做法。

取舍理由见 [ADR-0017](../../../docs/adr/0017-dashboard-purpose-and-opt-in-ledger-board.md)，术语见[领域词表](../../../GLOSSARY.md)，实测与逐项反例见 [cases.md](cases.md)。

## 范围与方法

对照 [dev 基线 aae6d652](https://github.com/bahayonghang/my-ai-cli-toolkit/tree/aae6d652c5ae84134cce22112b3f077e6bcc75e5)，Design Atlas 1.0.0 的 Skill 子树为 `bc4f56f85e7f78bc174992e0e0a767aecfff822e`。已包含 [#218](../design-atlas-anti-slop/prior-art-research.md) 的去模板味成果，这里不重复其通用判断，只补仪表盘特有的部分。

按 qiaomu-meta 的 Library 模式做先例检索，以 4 组意图（dashboard design、kpi dashboard、data visualization dashboard、anti slop ui）查询 skills.sh 和 SkillsMP。8 次查询均成功，归并后得到 363 个候选族。首次运行因 Windows 子进程找不到 `npx` 失败，改为显式调用 `npx.cmd` 后以严格模式重跑。

入选仓库只做浅克隆和源码阅读，没有安装或执行第三方代码。下表中的星数属于仓库，安装量属于单个 Skill，两者不相加，也都不代表设计质量。没有用户评分证据（rating evidence unavailable）。

| 来源和固定提交 | 提交日 | 许可 | GitHub 仓库星数 |
| --- | --- | --- | ---: |
| [unslop-dashboard · dfdefd48](https://github.com/yasirnoori/unslop-dashboard/tree/dfdefd48ee9116746b7d3be188c71133bb2d510d) | 2026-12-31 | MIT | 1,599 |
| [dashboard-design-skill · 16253ae8](https://github.com/abdiraimov-otabek/dashboard-design-skill/tree/16253ae8fdb9a04c397baa3f58afc1de90b82d06) | 2026-12-09 | MIT | 1,766 |
| [unslop-ui · 073666a5](https://github.com/felipebasurto/unslop-ui/tree/073666a5afcfdf64d9ad890cbc4ed2d7681a3594) | 2026-12-23 | MIT | 1,414 |
| [designing-dashboards · 66a43d00](https://github.com/mnttnm/mohit-ai-toolkit/tree/66a43d009e93714591abd60c9c552a49a4abd4a6/skills/designing-dashboards) | 2026-06-23 | 未见许可，只借思路 | 0 |
| [ui-dashboards · 954105c5](https://github.com/ChristianCato/claude-ui-skills/tree/954105c51798d9d3b5e18efffa03c6abfbccbe40/skills/ui-dashboards) | 2026-12-23 | MIT | 1 |
| [build-dashboard · cda82fc8](https://github.com/anthropics/knowledge-work-plugins/tree/cda82fc853026cda5cfac488ea6d931cf5c89859) | 2026-12-18 | Apache-2.0 | 38,863 |

检索时 skills.sh 显示 dashboard-design 安装 880 次、build-dashboard 安装 10,900 次。[stanleykalunga/dashboard-design-skill](https://github.com/stanleykalunga/dashboard-design-skill/tree/b813324aea08dc19a82d2bd9ea73824dfdd0e844) 是上表第二项的派生仓库，不算独立证据。

## 各来源的取舍

### 1. unslop-dashboard：先盘点内容，再按固定顺序改

[流程](https://github.com/yasirnoori/unslop-dashboard/blob/dfdefd48ee9116746b7d3be188c71133bb2d510d/unslop-dashboard/SKILL.md#L20-L31)要求改版前列出每个标签、数字、日期、状态、导航和操作，把这份清单当作契约。之后按[间距、颜色、图标、字体、图表](https://github.com/yasirnoori/unslop-dashboard/blob/dfdefd48ee9116746b7d3be188c71133bb2d510d/unslop-dashboard/SKILL.md#L47-L85)的顺序逐层处理，最后报告删了什么、原数据哪里可疑。

**采用**　盘点清单、逐层顺序、可疑数据只指出不代改、没有数据序列就不画图。

**它自己的展示图没守住这份契约。** 改版前后，Shell 加油站变成 Electric Bill，四月的日期变成十月而页头仍写四月，四列计数 6/18/4/5 全变成 3。这说明只写流程不够，所以本方案加了可复验的脚本。逐项对照见 [cases.md](cases.md#一原作展示图里的数据变化)。

**不采用**　固定四类图表配方、窄屏隐藏导航分组和账户、每次都套同一外观。

### 2. dashboard-design-skill：用已知答案验证界面

它要求每屏回答一个问题，按总览、需关注、细看、行动组织。更值得借的是**已知合计**：准备一份小数据，在界面之外先算出答案，再逐个组件核对。它还指出几种容易误导的写法：未结束的周期显示成红色下跌，基数为 1 时显示 −100%，没有数据却显示 0。

**采用**　已知合计、未完结周期、小基数、无数据与零分开、单个面板失败不冒充整页失败。

**不采用**　页面零说明文字的规则，它与 Metric Context 要求的一句解读冲突。固定令牌和每次两版投票也不需要。

### 3. unslop-ui：每个标记都要对应真实状态

徽标、圆点和标签必须绑定一个会变化的条件，同一事实只说一次，并允许得出“不用改”的结论。

**采用**　真实状态测试和零改动结论，归到现有 DA1、DA10 与五种审查结果。

**不采用**　默认删除的倾向，以及删掉“2 分钟前更新”的建议。看板读者要靠它判断数据能否使用。

### 4. designing-dashboards 与 ui-dashboards：先写问题，再排版

前者按运营、分析、战略区分信息密度，直接点名“4 个 KPI + 2 张图 + 1 张表”是默认陷阱，并用 91/91/95/102 这类数据说明有些序列直接写数字更清楚。后者要求先写 3–5 个问题，线条直接标名，柱状图从零开始。

**采用**　用途决定密度、数据是否值得画图、直接标名。前者没有许可文件，只借判断思路，例子全部自写。

**不采用**　反复请用户确认，以及固定像素尺寸。

### 5. build-dashboard：作为反例

[模板](https://github.com/anthropics/knowledge-work-plugins/tree/cda82fc853026cda5cfac488ea6d931cf5c89859)正好是 KPI 一排、两张图、一张表。涨幅大于零就标绿，成本上升也会显示成好消息。它标注数据日期、注明样例数据的做法值得保留。

### 6. 论文与官方文档

| 来源 | 用在哪里 |
| --- | --- |
| [Dashboard Design Patterns](https://arxiv.org/abs/2205.00757)（IEEE VIS 2022）及其[模式页](https://dashboarddesignpatterns.github.io/patterns.html) | 看板分静态、分析、信息图等多种体裁，屏幕空间、抽象程度、页数和交互之间互相取舍。来源、更新时间、说明属于元信息，应当可见 |
| [Grafana 最佳实践](https://grafana.com/docs/grafana/latest/dashboards/build-dashboards/best-practices/) | 一个看板回答一个问题，刷新间隔跟数据变化频率一致 |
| [Carbon 看板](https://www.carbondesignsystem.com/building-blocks/data-visualization/dashboards) | 区分展示型与探索型，联动图表要说明筛选关系 |
| [Elastic EUI](https://eui.elastic.co/docs/dataviz/dashboard-good-practices/) | 先问谁看、有多少时间、要做什么 |
| [PatternFly 看板](https://www.patternfly.org/patterns/dashboard/design-guidelines/) | 汇总状态卡只突出非零异常，区分空数据与后端失败 |

## Atlas 已经具备什么，在哪里补足

| 缺口 | 已有依据 | 补足 |
| --- | --- | --- |
| 各种看板都落到同一版式 | [工作台判断](../../../skills/development-workflows/design-atlas/references/information-hierarchy.md#workbench-decisions)只分比较与排障。`scene:bi` 固定 KPI → 分析 → 明细 | 按看板用途决定首屏先放什么、不放什么 |
| 改版可能改掉数据 | [改稿](../../../skills/development-workflows/design-atlas/references/restyle.md)有保留列表，DA2 检查藏起来的信息 | 改前盘点、改后核对，逐项说明差异 |
| 小图表缺少诚实规则 | 第 7 节讲参考系列与当前系列，坐标轴规则在 `scene:bi` | 数字与图表周期一致，高亮有说明，未完结周期、小基数和无数据分开表达 |
| 没有数据时间与局部失败的规则 | `scene:bi` 只提到更新时间或统计周期 | 整页与面板两级的时间、筛选范围、失败和刷新 |
| 仪表盘特有的模板味没有对应到检查项 | DA1、DA10、DA11、Gate 3 等已存在 | 列出看板常见信号，对到已有编号，并给出应保留的例子 |
| 任务看板选错条目 | 关键词“看板”同时命中数据看板和任务看板 | 区分两种请求 |
| CSS 渐变检查漏报与误报 | 2a 已覆盖 Tailwind 写法 | 两种写法结论一致 |

### Qiaomu 取舍

| 决策 | 对应方案 |
| --- | --- |
| Keep · 保留 | 单一 Skill、设计契约优先、`scene:bi` 内容、DA1–DA15 与 33 项机械检查的编号和等级、CLI 与退出码、只读请求零写入 |
| Adapt · 调整 | 盘点清单改成带脚本复验的核对。逐层顺序接到 Spacing-First Triage。Fintrack 外观按现有检查校正后收录 |
| Reject · 排除 | 新的评分或第二套编号、固定图表配方、页面零文字、默认删除、强制每次两版、自动联网、执行第三方脚本 |
| Invent · 本项目组合 | 用同一份数据换用途来检验首屏是否真的变化。用“记录 + 字段 + 值”核对改版，能区分移动、换写法和改错 |

### 证据等级

- **已验证事实**　[cases.md](cases.md) 中的门禁实测、选型实测、核对原型、色相与对比度计算。均可重放。
- **设计依据（design advantage）**　以上六组来源的共同做法，以及它们各自的反例。
- **待验假设（hypothesis）**　按用途组织首屏能减少千篇一律的看板，核对脚本能减少改版时的数据错误，新风格能提供 `scene:bi` 之外的合适选择。
- **缺失证据（missing evidence）**　没有候选版本的真实模型对照、读者任务计时、长期使用或审美盲评。原生平台未测。

## GitHub 交付关系

[父单 #260](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/260) 有 25 条用户故事。2027-01-02 建单后从 GitHub 读回，共 9 张原生子单、10 条直接阻塞关系。同日经 Codex 审查和逐条核实后修订了全部 10 张，验收条件由 62 项增至 73 项，依赖不变。父单标签由 ready-for-agent 改为 enhancement，子单标签不变。后续以 GitHub 为准。

| 子单 | 可独立观察的行为 | 直接依赖 | 父单故事 |
| --- | --- | --- | --- |
| [#261](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/261) | 按读者要做的事决定仪表盘首屏 | 可开始 | 1–8 |
| [#262](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/262) | 改版前盘点、改版后逐项核对页面数据 | 可开始 | 9–11 |
| [#263](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/263) | 让大数字和小图表说清口径 | #261 | 12–14 |
| [#264](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/264) | 标明数据时间、筛选范围和局部失败 | #261 | 15–17 |
| [#265](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/265) | 只读指出看板模板味，授权后按固定顺序整理 | #262、#263 | 18–19 |
| [#266](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/266) | 修正渐变检查 2a 的漏报和误报 | 可开始 | 23 |
| [#267](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/267) | 新增点名选用的 `style:ledger-board` | 可开始 | 20–21 |
| [#268](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/268) | 让任务看板请求走队列用途 | #261、#267 | 21–22 |
| [#269](https://github.com/bahayonghang/my-ai-cli-toolkit/issues/269) | 用隔离安装和真实模型对照验收 | #264、#265、#266、#268 | 1–25，主责 24–25 |

#261、#262、#266、#267 可以并行。#269 只列四个直接前置，其余由它们传递覆盖。

### 审查时核实的约束

实施前先看这几条，它们不在原来的规划实测里。

- **加入任何条目都会让现有测试失败。** [0.19.0 契约测试](../../../skills/development-workflows/design-atlas/tests/test_release_0190_contract.py)和[共用辅助函数](../../../skills/development-workflows/design-atlas/tests/_contract_helpers.py)写死 207/206，并锁定整个目录的摘要。#267 负责迁移，旧条目仍逐字节校验。
- **条目字段是封闭的。** [选型脚本](../../../skills/development-workflows/design-atlas/scripts/design_catalog.py)会拒绝覆盖层里的多余字段。“点名才用”要用独立名单，并在计算关键词权重之前排除，否则普通请求的分数会变。
- **渐变文字修正后会换编号。** `#6366f1 → #a855f7` 的文字现在 CSS 报 2b、Tailwind 报 2a，`#3b67f6 → #0a51cb` 的文字现在报 2a。统一后前者报 2a，后者报 2b。
- **颜色角色检查退出 0 不等于测过。** 没有覆盖和未核实只给警告，要看结构化结果里的数量。
- **触发用例和资源清单会互相牵动。** 触发组必须与回放状态表一致，新增的脚本、指南和报告必须登记到 Skill IR。
