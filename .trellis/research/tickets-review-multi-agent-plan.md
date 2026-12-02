# tickets-review 多 agent 审查与票据修订计划

提案日期 2026-12-01，基线 `ae3bd202`。建议保留一个入口。用户选谁审、要不要改票，是两个独立选择。主 agent 始终负责核验结论；明确要求修订时，它在当前会话完成改票和复查。修复对象限于本次指定的票据及获授权的元数据。

## 实施记录 · 2026-12-01

0.2.0 已接入当前 agent、宿主子代理与命名 CLI、逐 reviewer 的 model / effort、主 agent 核验和票据写回。用户补充的默认策略是后端报错时由当前 agent 补审缺失批次，保留原名单和失败记录。以下为原计划；实际验收范围见技能的 `reports/creation-handoff.md`。

## 用户能怎样使用

| 用户请求 | 谁来审 | 当前会话的交付 |
| --- | --- | --- |
| “审查 #63 和子票” | 当前 agent；子代理和外部 CLI 调用均为零 | 保留现有结论、合并报告、经 lint 的交接 prompt |
| “让 Claude Code 和 Codex 审查 #63” | 两个点名的 CLI 各审同一快照 | 主 agent 自动核验、合并和分级；用户无需手动收回结果 |
| “用两个宿主子 agent 审查本地 .scratch/pay/issues，并修订确定的问题” | 两个实际可用的原生子 agent，只读返回 | 主 agent 复核并写回本地票，逐项说明已修、待决定和未核实项 |
| “当前 agent 和 Claude Code 审 #63，验证后直接修改 GitHub Issues” | 当前 agent 与指定 CLI | 自动回读并验证已授权的远程修订；只有涉及用户选择时才提问 |

仅说“多 agent”时，有意区分宿主子 agent 和外部 CLI。若用户已明确要原生子 agent，按宿主能力分派；若存在多种合理解释，一次列出当前可用选项。用户只点名外部 reviewer 时，主 agent 作为复核人，不额外算一名独立 reviewer。名称含糊、缺少后端或 model/effort 无法兑现时说明实际情况，保留用户所选名单。

## 为什么需要改现有流程

- 当前 [tickets-review 入口](../../skills/development-workflows/tickets-review/SKILL.md) 在 Pass 0 后执行 Pass 1–7，原子保存一份报告并交出修订 prompt。现有[修订门禁](../../skills/development-workflows/tickets-review/references/revision-question-gate.md)已经区分仓库事实、唯一技术修订和用户决策。把这个门禁同时用于当前会话的修订阶段即可。
- [预检脚本](../../skills/development-workflows/tickets-review/scripts/ticket_precheck.py) 已取得票据正文，但 `analyze_scope` 返回的成员摘要只有 `body_chars`。给子 agent 转发预检 stdout 会漏掉验收条件。部分原生依赖查询失败也可能表现为空数组，无法据此证明不存在依赖。
- [cross-review](../../skills/development-workflows/cross-review/SKILL.md) 提供名单、带标签的同后端实例、独立批次、部分失败和重试。它按 Git 范围收集证据，按代码行比对发现。票据审查需要定位到票号、AC 和依赖边；同一个根因可能出现在不同票、不同代码行。其旧式只给范围的 CLI 调用还会默认启动 Codex。

## 实施顺序与验收

| 步骤 | 实现位置与改动 | 通过条件 |
| --- | --- | --- |
| 1 · 固定兼容行为 | 先扩充 [trigger cases](../../skills/development-workflows/tickets-review/evals/trigger_cases.json)、[行为用例](../../skills/development-workflows/tickets-review/evals/evals.json) 和 [Python 测试](../../skills/development-workflows/tickets-review/tests/test_tickets_review.py)。给现有入口增加 reviewer 名单与“审查并修订”意图；更新会分流的新旧用例，尤其是混合请求用例 5。 | 旧命令保留原有输出和读写边界。点名 agent 审票命中本技能；同样点名 agent 审 PR、审 Trellis 计划或要求编译实施 prompt，仍走原有分流。 |
| 2 · 给全体 reviewer 同一份输入 | 复用预检已采集的原始票图，在摘要之外生成临时证据包。包含固定的仓库、父子票正文、标签与依赖、相关 PR 摘要、仓库规则和必要源码/测试摘录。记录实际送审内容的哈希、来源、遗漏原因；工作区有改动时也覆盖实际摘录。区分已知空依赖与查询失败。 | 每名 reviewer 收到同一次快照、同一套 Pass 1–7 与同一覆盖表。分批时每批可见父票及相关依赖上下文，主 agent 负责跨批检查。预检阻塞时零派发；证据包结束后清理，仓库内继续只保留一份审查报告。 |
| 3 · 接入 reviewer | 先打通当前 agent 与原生子 agent，再接命名外部 CLI。原生子 agent 只交回结构化候选，不递归委派。外部模式建议给 cross-review 的执行器增加一个可独立探测的窄入口，接收指定 reviewer、提示、schema、批次，返回答复与运行信息。tickets-review 拥有票据 schema、核验、报告。 | 单独安装 tickets-review 可运行默认模式和宿主支持的原生子 agent 模式。只有显式外部模式才解析兼容的 cross-review 安装；缺能力时指出所缺版本或入口。用隔离安装测试证明没有依赖源码仓的兄弟目录。cross-review 原入口及结果 schema 的回归通过。 |
| 4 · 主 agent 核验和汇总 | 扩展 [finding contract](../../skills/development-workflows/tickets-review/references/finding-contract.md)、[报告模板](../../skills/development-workflows/tickets-review/references/report-template.md) 与写入校验。逐条对照票面和代码，记录采纳、驳回或证据不足的理由。按“违反的契约、根因、修订路径”合并采纳项，给出全局 `TKR-NN`，保留各原始 reviewer/候选编号。 | 两人重复发现只计一次；少数意见有证据仍采纳；多人一致误报也能被驳回。部分返回时保留有效结论并显示缺口；全部未返回或必需范围未覆盖时不能给出无条件“可执行”。报告把运行完整度与票据严重度分开。 |
| 5 · 当前会话自动修订 | 审查报告成功落盘后，按现有三类门禁执行修订。把只读审查工具与主 agent 写回操作分开，调整入口的 `allowed-tools` 与引用。审查模式保留 handoff linter；修订模式直接给出回读结果，仍需交接时只交接剩余项。 | 本地与模拟 GitHub 各跑通“发现 → 主 agent 核验 → 写回 → 重审受影响票及依赖 → 结论”。修前报告作为证据保留；最终回复按 `TKR-NN` 给出修后状态。相同输入再次执行产生零重复修改。 |

### reviewer 执行契约

- 名单在派发前确定。外部项沿用 cross-review 的 `backend[:label][,model=…][,effort=…]`。原生角色从当前宿主解析。在报告分别记录请求值、能核实的实际值、覆盖的票与批次，以及失败原因。
- 外部接口沿用 [executor](../../skills/development-workflows/cross-review/scripts/executor.py) 的参数数组、超时与进程清理。适配层中绑定代码审查 schema 的提取逻辑需参数化；票据文本、CLI 错误和 reviewer 输出均按数据处理。外部 reviewer 只收到本次必要的证据，隔离条件按后端记录。不给 reviewer 写票工具或凭据。
- 每次返回至少包含身份与批次关联、已审范围、候选和限制；每条候选给出票号、票内位置、原主张、可定位证据、影响与建议。身份由派发端绑定。校验拒绝错批次、名单外提交和无效格式。合法空列表表示该批已审、零发现。
- 失败只重试该 reviewer 的缺失或无效批次，使用原快照；重试替换同批结果。缺席、超时、无效答复、空作用域与有效零发现分别报告。未满足所选 reviewer 的覆盖要求时，先补齐或说明缺口，再由用户决定是否接受缩小范围；不会根据缺失结果触发自动修订。

### 主 agent 何时可以改票

1. 只要求审查时，自动查证和提出具体修订建议，在交付报告和 handoff 后结束。要求修订时，才进入写回阶段。已明确允许修改目标 GitHub Issues 的请求覆盖本轮范围内的写回和必要重试，无需逐票重复确认。
2. 对每个已核实的 `TKR-NN`，先列出受影响票、字段、预期变化与验证方法。仓库事实自行查；技术路径唯一且范围、权限和验收强度不变的更正自动执行。互斥方案、增减交付物、降级验收或执行标签交由用户选择；合并已有门禁所需的问题一次提出。
3. 写前重读目标正文、标签、关系，比较审查时的字段指纹。有漂移先复核；保护并发编辑。本地写入限制在已解析的 scope，检查符号链接与目录逃逸。远程固定 `owner/repo` 和票号，正文使用 UTF-8 LF 文件与 `--body-file`，按需修改已授权字段；不关票、不启动业务实现。
4. 每张票写后立即回读正文、标签和依赖，对整组重跑 Pass 0 和该发现涉及的语义检查。GitHub 多票写入可能部分成功，逐票记录成功、失败、未尝试；恢复时先比对现状，只补缺项。若验证仍失败，仅对原因清楚且已授权的更正再试一次。无法收敛时保留未解决项和原因。

**贯穿验收的例子。** 父票和子票都要求一个脚本支持不存在的参数。两人分别报在不同票上，主 agent 查脚本和测试，合并成一个 `TKR-NN`。若已有同义参数且票面只拼错名称，修订模式下同步更正两张票，并回读两处 AC。若现有参数语义不同，新增参数与调整需求都会改变交付，必须列出选项。两人都建议新增参数也不会替用户做这个决定。

## 验证与交付顺序

1. **可复现的本地验证。** 用临时仓库、两张子票、一个相互矛盾的 AC、一个正确但容易误判的 AC 和假 reviewer/gh 运行正常入口。另测漏交批次、原生关系不可读、同号 PR、中文正文、并发改写、第二张票写入失败和重试。对审查模式断言所有票据字节不变，外部调用计数为预期值。对修订模式断言回读内容、计数和未涉及字段。
2. **运行时验收。** 隔离安装后先用默认当前 agent 跑一次，再用真实宿主子 agent 和两个显式选定且可用的 CLI 审同一份无敏感信息的样票。记录实际派发、回收、核验，以及误报处理。用本地样票完成真写回；远程真写验收限于明确授权的测试票。缺失的宿主、CLI 或远程真写分别标为未验证。
3. **Production 包同步。** 更新技能入口、README、interface、manifest、三类门禁、双语 handoff、Skill IR、先例与创建交接记录。运行 Qiaomu 的包校验和 trigger eval，实际执行上述行为用例后写入证据。同步公开目录 `just docs-sync`，最后运行 `just ci`。`evals-check` 仅验证格式。

## 先例与取舍

| 来源 | 本计划采用的机制 | 留在原技能的机制 |
| --- | --- | --- |
| tickets-review 0.1.0 | Pass 0–7、跨票共因、单份报告与三类修订分诊 | 下游 handoff 继续服务只读审查；当前会话修订复用同一门禁 |
| cross-review 0.2.0 | 固定名单、相同证据、逐 reviewer 追踪和失败重试；后端事实继续由原包维护 | Git diff 的层/行 schema、精确行号交集、仓库内持久化运行目录 |
| ECC 的 Santa Method | 统一审查标准，修订后复核并限制反复修订次数 | 固定两人、一票否决和发布门禁；票据判断由主 agent 回到原始证据裁决 |

第三项采用设计思路，依据 MIT 仓库的原始技能说明。2026-12-01 使用 `ticket readiness review` 和 `multi agent review verification` 检索，Windows 统一 runner 启动裸 `npx` 失败，改用 `npx.cmd` 和 SkillsMP 底层查询。两个目录中的同一 ECC 条目算一个来源。skills.sh 显示该技能约 11.5K 次安装，SkillsMP 显示仓库 312,606 星；未取得用户评分。原始技能也将确定性检查与双人发布门禁区分开。[Santa Method 源文](https://github.com/affaan-m/ECC/blob/main/skills/santa-method/SKILL.md)

本次提出的设计是把“多个 reviewer 的原始候选 → 一条跨票根因 → 一组有回读证据的修订”连起来。减少人工搬运是设计目标；误报率、节省时间和跨宿主成功率有待实施后测量。
