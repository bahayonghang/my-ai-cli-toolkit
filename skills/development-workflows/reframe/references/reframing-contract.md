# Reframing Contract

本契约定义 `reframe` 的术语筛选门槛、多义消歧模板、三态引用核验规则、邻近领域类比失效写法、只读红线及宿主适配说明。

---

## 1. Anatomy of a High-Leverage Term（高杠杆术语四要素与正反例）

排序的唯一标尺是 **「知道这个词会多大程度改变你接下来要建的东西」**，而不是词有多高级。

| 要素 | 要回答的问题 | 常见反模式 |
| --- | --- | --- |
| **术语与大白话含义** | 这个领域专家怎么称呼它？用一句日常大白话解释其核心机制。中文输出用「`English Term` / 中文通行译名」双标。 | 拿同义词循环定义，或把英文原词全译丢导致搜不到权威文献。 |
| **映射位置（Maps to）** | 它精确命名了用户原话或代码里的哪一段行为/痛点？ | 脱离用户现场，空谈教科书概念。 |
| **真实用例（Used in）** | 哪个真实项目、论文、RFC 或系统正是这样用这个词的？附已核验链接（或离线诚实标注）。 | 凭记忆编造 URL，或贴一个只顺带出现该词、含义完全不同的博客。 |
| **可向 Agent 提什么（Lets you ask）** | 掌握这个词后，你能直接向编码代理下达什么以前说不清的具体指令？ | 只写“让 agent 查一下相关资料”这类无行动力的空话。 |

### 正反例对照（以经典设置页混合保存问题为例）

- **用户原话**：「设置页有的字段改完立刻保存，有的要点提交才保存，用户经常丢编辑。」
- **反例（低杠杆凑数 — 禁止）**：
  > 1. **UX（用户体验）**：让用户用起来更顺手。映射：整个设置页。示例：所有 Web 应用。指令：帮我优化设置页体验。
  > *(问题：放之四海皆准的泛词，无法改变任何状态机、边界或数据模型设计。)*
- **正例（中文双标高杠杆条目）**：
  > 1. **`Dirty-State Tracking` / 脏状态追踪** — 在字段级或表单级显式区分“已持久化基线值”与“未提交草稿值”，以便判断何时存在未保存变更。
  >    - **对应你的描述**：「有的字段改完立刻保存，有的要点提交才保存，用户经常丢编辑」背后的状态边界混乱。
  >    - **真实用例**：React Hook Form `formState.dirtyFields`（已核验链接或 `[unverified-offline: React Hook Form dirtyFields docs]`）。
  >    - **可向 Agent 提的要求**：「为设置页划分 `instant-commit` 与 `deferred-commit` 两类字段，只在 deferred 字段上维护 `dirtyFields` 并在路由离开前挂 `beforeunload` 守卫。」
- **正例（英文单条参考）**：
  > 1. **`Optimistic Concurrency Control (OCC)`** — Assume edits rarely collide, tag each write with a version or ETag, and reject stale overwrites on conflict instead of silently clobbering them.
  >    - **Maps to**: Silent lost updates when an instant-save toggle races with a pending submit payload.
  >    - **Used in**: HTTP Conditional Requests (`If-Match` / `ETag`, RFC 9110) — verified link or `[unverified-offline: RFC 9110 Section 13]`.
  >    - **Lets you ask an agent**: "Version the settings document with an ETag and make instant-save PATCHes use `If-Match` so a stale submit cannot overwrite newer toggles."

---

## 2. Disambiguation First（多义先消歧模板）

当用户描述存在 2–3 种本质不同的底层问题（例如“搜索很慢”可能是索引选型问题、查询扇出 N+1 问题，还是相关性排序重排问题）时，必须在 S2 之前输出消歧块：

```markdown
### 问题消歧（Disambiguation）

你的描述可能指向以下 2–3 个不同问题：
1. **<候选术语 A>** — 区分信号：<在代码/日志/交互中能立刻证伪或证实的观察特征>
2. **<候选术语 B>** — 区分信号：<区分特征>
3. **<候选术语 C>**（可选） — 区分信号：<区分特征>

**本次选定**：**<候选术语 A>**，因为 <结合用户原话或刚读到的代码事实给出 1 句依据>。下文围绕该问题展开。
```

若用户附带了足够明确的代码/报错、问题形态单一无歧义，则**直接跳过消歧块**进入 S2，不制造废话。

---

## 3. Three-State Citation Verification & Offline Degradation（三态引用核验契约）

链接真实性是 `reframe` 的生命线，也是 LLM 最容易产生幻觉的高风险点。严格按以下三态执行：

```text
当前环境是否具备联网抓取能力（如 WebSearch / WebFetch）？
├── 是（在线态）
│   └── 实际打开每个候选链接，核查正文是否以相同工程含义使用该术语
│       ├── 确认匹配 → [Verified] 保留链接与来源名称
│       └── 打不开 / 404 / 含义不符 / 仅标题党 → [Cut] 立刻裁掉，换可核验来源或删除该条
└── 否（离线 / 无 Web 工具 / 403 / Paywall 受阻）
    └── 严禁凭记忆拼凑或输出未验证的 https:// URL！
        ├── 确知真实经典项目 / RFC / 论文名 → [Offline-Unverified] 写无链接标注：
        │     `[unverified-offline: <真实项目/论文/系统名称>]`
        │     并在文末「核验说明」明确记录 `missing link verification` 原因
        └── 连真实用例名称都不确定 → [Cut] 宁缺毋滥，不编造案例
```

**权威信源优先级**：官方文档 / RFC / 原始论文 / 知名开源项目源码与文档 > 工程博客 > 二手聚合站。

---

## 4. Neighboring-Field Transfers & Where the Analogy Breaks（邻近领域借词标准）

选取 **2–3 个**解决过同构问题但术语不同的邻近领域，例如：
- UI 设置页混合保存 ↔ **数据库事务隔离（MVCC / Unit of Work）**、**文本编辑器缓冲区（Emacs/Vim Modified Buffer & Autosave）**、**工业控制两段式确认（Arm-and-Fire / Staging）**。

**写好「类比失效点（Where the analogy breaks）」的准则**：
- **禁止空话**：不要写“两者场景不同，不能完全照搬”。
- **必须点出具体约束断裂**：指出哪条假设在原领域成立、但在用户系统里不成立（例如：“数据库事务有原子回滚且操作在毫秒级结束，而前端表单草稿可能跨数小时、跨标签页存活且随时断网，因此不能照搬长锁”）。
- **必须回收可用术语**：列出 1–3 个值得直接带回当前系统的跨界术语。

---

## 5. Rewritten Description & Hard Prohibitions（重写闭环与硬性红线）

1. **重写必须真用上新词**：最终的「用新术语重写的描述（Rewritten Description）」必须自然吸收前文教过的核心高杠杆术语（至少采纳 3 个以上核心术语），让用户可以直接复制到新对话或下游规划中生效。
2. **禁止顺手施工（Reframe-not-Build）**：严禁在回复末尾附带代码 diff、完整实现脚本、修改业务文件，或替用户写入 `GLOSSARY.md` / `ADR`。
3. **禁止占位符与凑数**：绝不允许残留 `TODO`、`TBD`、`example.com`、`[link]` 等未决占位符；如果某个细分问题只有 8 个真正高杠杆的术语，就停在 8 个，绝不注水到 12 个。
4. **清晰的下一棒建议（可选 1 句）**：在重写描述后可简短提示用户“可直接将重写后的描述发给实施代理，或先运行 `in-your-own-words` 对齐目标与验收标准后再动工”，随后立刻停止。

---

## 6. Near-Neighbor Routing（邻近技能边界）

| 用户真实诉求 | 应路由至 | 不使用 `reframe` 的原因 |
| --- | --- | --- |
| 说不清要建的东西在业内叫什么、想学高杠杆专家词 + 跨界借词 + 重写工程描述 | **`reframe`** | 词汇/概念重铸正是本技能核心定位 |
| 需求已经能说明白，动手前想让代理用自己的话复述目标、根因、成功标准并停下确认 | `in-your-own-words` | 对齐意图与防跑偏，不涉及术语发掘与跨界文献借词 |
| 把 AI 上一条满是黑话的回复（或粘贴短文）降维成平实大白话重说一遍 | `bro` | 方向相反（专业黑话 → 人话），而非把模糊想法升级为专家术语 |
| 围绕已有想法按设计树逐轮拷问，或脱离具体代码做通用跨域灵感/最小实验 | `laoyeye` | 多轮访谈或通用思考教学，非单轮代码锚定的工程词汇重铸 |
| 在仓库中长期维护 `GLOSSARY.md`、`CONTEXT.md` 或撰写 `docs/adr/` | 通用领域建模流程（如项目已装 `domain-modeling`） | 涉及持久化写入仓库文档，违背 `reframe` 只读边界 |
| 润色技术文章、公众号/X 帖文或去 AI 味 | `renhua` | 面向公众阅读的修辞与文风编辑，非工程概念重命名 |
| 审查代码 diff、评审 GitHub Issues 票据或审计 Trellis 任务树计划 | `cross-review` / `tickets-review` / `trellis-plan-review` | 已有实现或结构化计划的独立审查 |
| 已有准确术语的 prompt，想进一步追问一手原始材料与外部验证方式 | 通用提示词锐化流程 | 深化执行标准而非解决命名与词汇缺口（不硬依赖未收录技能） |

---

## 7. Host Adapter Note（`disable-model-invocation: true` 适配说明）

- 本仓库根 `SKILL.md` 遵循全仓元数据白名单（`scripts/check_skill_frontmatter.py` 仅允许 `name`、`description`、`category`、`tags`、`version`、`metadata`、`allowed-tools`、`license`、`argument-hint`），因此不在根 `SKILL.md` 顶层写入 `disable-model-invocation`。
- 若你在 Cursor、Claude Code 或 Codex 中希望强制**仅限显式斜杠触发**（`/reframe`），可在宿主本地封装或平台适配层额外补充 `disable-model-invocation: true`（或在 Codex 本地策略中禁用隐式触发），切勿向本仓库根技能包重新引入平台专属 `agents/openai.yaml`。
