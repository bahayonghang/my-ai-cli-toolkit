---
name: no-prose
description: |
  Audit unstructured agent-facing prose (AGENTS.md, CLAUDE.md, .cursor/rules, .claude/rules, .agents/skills, and architecture/spec docs), replace mechanically enforceable rules with executable code, types, lints, or tests, and prune surviving text via blinded three-arm ablation evals. Use for /no-prose, "audit agent prose", "replace rules with lints or tests", "prune AGENTS.md", "ablate instructions", 审计 agent 提示词或规则散文, 把 AGENTS.md 或 CLAUDE.md 规则代码化为类型或 lint 或测试, 盲评消融精简规则文档. Defaults to read-only audit unless editing is authorized. Do not use for Codex-specific instruction conflict repair or code_map authoring (codex-context-improver), polishing human-facing essays or posts (renhua), generating project verification skills (verification-skill), or reviewing product code diffs (cross-review).
category: developer-tools-integrations
tags:
  - no-prose
  - context-pruning
  - structural-encoding
  - agents-md
  - ablation-eval
  - audit
  - pstack
version: 0.1.0
argument-hint: "[--audit-only|--enforce|--ablate] [scope-paths]"
allowed-tools: Read, Glob, Grep, Edit, Write, Bash
---

# No Prose

审计范围内的非结构化 Agent 指令散文（`AGENTS.md`、`CLAUDE.md`、各类 rules/skills 与架构说明文档）：**凡能由代码、类型、Lint 或测试强制执行的规则，一律先做结构化编码并验真拦截，再彻底删去对应文字；仅凭盲评三臂消融证明净增益的不可编码判断才有资格留下**。

核心流：`S0 Route & Action Boundary → S1 Inventory & Claim Classification → S2 Structural Encoding First & Dead-Prose Deletion → S3 Blinded Three-Arm Ablation (Surviving Prose Only) → S4 Scorecard, Ruthless Prune & Failure Encoding`。

> When running the bundled inventory and blinding checker below, replace `<skill-dir>` with the literal directory path announced when this skill loads.

## Authority Boundary（三态权限与安全护栏）

- **Audit-First by Default（默认只读审计，授权再动手）**：
  - **`audit-only`（默认，或仅收到“审计/盘点/看看哪些能删”类请求）**：严格只读——输出文件字节基线、逐条声明三分类与结构化替代方案，不删改任何文件。
  - **`enforce`（用户明确要求删除废话、代码化规则或落盘精简）**：在批准范围内执行“先编码并验证真实违规报错 → 再彻底删除对应旧散文”。
  - **`ablate`（用户明确要求对剩余文字跑盲评消融）**：执行隔离三臂对照与盲评，未过预注册线则按规则删减。
- **Never-Delete-Unverified-Guardrails（安全/运行/策略护栏硬保护）**：严禁基于未经检视或未落地的猜测性草图删除运行、安全、权限或合规红线；此类护栏在真实强制代码写完并验证拦截前**必须保留**。
- **Managed-Fence Preservation（受管围栏保护）**：遇到外部工具受管区块（如 `<!-- TRELLIS:START -->`、`<!-- antigravity-agent-rules:begin -->`），只记录与提示上游维护，不擅自破坏围栏内部结构。
- **Honest Ablation Degradation（绝不伪造盲评分数）**：若当前环境缺少多臂隔离运行或跨厂商评委能力，严禁口头“模拟”或伪造 A/B/C 分数，必须输出**预注册实验协议包**并诚实标注 `missing evidence`。

## Workflow

1. **S0 — Route & Action Boundary（路由锁与范围确认）**
   - 明确范围：默认仓库根目录，或调用方指定的目录/文件。
   - 明确分流并路由出去：Codex 专属指令冲突修复、触发调优或新建 `code_map.md` → `codex-context-improver`；面向人类读者的技术文章/推特去 AI 味润色 → `renhua`；生成或维护项目本地 `verify-*` 验证技能 → `verification-skill`；常规业务代码 diff/PR 审查 → `cross-review`。

2. **S1 — Inventory & Claim Classification（全量盘点与单条声明三分类）**
   - 扫描范围内全部 Agent 面向文档：`AGENTS.md`、`CLAUDE.md`、`.cursor/rules/**`、`.cursor/skills/**`、`.claude/rules/**`、`.claude/skills/**`、`.agents/skills/**` 以及相关架构/规范文档。
   - 多文件审计时，用内置脚本采集精确字节数与受管围栏基线（Windows 可回退 `py -3`）：
     ```bash
     python <skill-dir>/scripts/audit_prose_inventory.py inventory <scope> --baseline-out <scratch-baseline.json>
     ```
   - **按单条声明（而非整文件）** 分为三类（详规见 [Structural Encoding Rules](references/structural-encoding-rules.md)）：
     1. **`restates-code-or-types`**：复述代码、类型定义、package scripts 或已有编译器/linter 已强制执行的规则；
     2. **`mechanically-enforceable`**：尚未代码化，但可改写为类型、强类型 API、报错信息自带替代方案的 Lint 或自动化测试；
     3. **`irreducible-judgment`**：确实依赖上下文权衡、无法用静态检查表达的判断或未编码安全护栏。

3. **S2 — Structural Encoding First & Dead-Prose Deletion（先结构编码、验真后再删文字）**
   - 遵循内化的 **Encode Lessons in Structure** 铁律（见 [Structural Encoding Rules](references/structural-encoding-rules.md)）：**若修复可以是结构性的，就只用结构性修复；文字规则只是症状**。
   - 删去所有 `restates-code-or-types` 声明。
   - 将范围内可落地的 `mechanically-enforceable` 声明转为类型、API、带替代指引的 Lint 或测试；**每条新检查必须先用真实违规样本证实会报错失败**，随后彻底删去被替代的文字——**绝不在检查旁边保留重复散文**。
   - 将 `AGENTS.md` / `CLAUDE.md` 等常驻根文件压缩到极简的不可检测幸存项；特定任务判断下沉到按需 Skill 或路径作用域规则，禁止堆回常驻根文件。
   - **早停规则（避免仪式化废话）**：若 Step 2 后零 prose 存活，或仅审计单个短文件且仅剩精炼的不可编码运行/策略护栏，**立即简洁收口，不输出字节仪式也不附消融章节**；若为仅审计多文件场景，结尾只需给出一句进入 Step 3 的指向，不堆砌未跑的计划长文。

4. **S3 — Blinded Three-Arm Ablation on Surviving Prose（仅对幸存散文做盲评消融）**
   - 按 [Blinded Ablation Playbook](references/blinded-ablation-playbook.md) 设计并执行严格隔离的三臂消融：
     1. 选 1–2 个仓库真实代表任务，配客观评分细则与自动化探针/压力测试；
     2. **事前预注册淘汰规则**（例如：除非较大文本组中位数至少高于较小文本组 2 分且零探针回归，否则删除较大文本组）；
     3. 在仅差异化待测文本的干净提交上，每组跑 3 次独立重复：
        - **Condition A**：当前完整指令与技能；
        - **Condition B**：仅领域相关指令；
        - **Condition C**：极简根指令（零技能、零额外文档）。
     4. 赛前与评前用脚本扫描候选目录、提示词与待评 diff，确保零防盲评禁用词与 SHA/分支泄漏：
        ```bash
        python <skill-dir>/scripts/audit_prose_inventory.py check-blinding <candidate-or-diff-dir>
        ```
     5. 逐份审计原始 transcript：严格区分 Agent **实际打开**的文件与仅停留在系统提示里的文件，标记任何偷读 git 历史、兄弟分支或其他运行的跨臂污染；
     6. 仅对剥离分支名、commit SHA 与 Agent 自述的脱敏 diff 与构建产物评分，由自动化探针测试 + 异构厂商评委（成对比较做 A/B 换序消位置偏置，并核查长度偏置）裁决。

5. **S4 — Scorecard, Ruthless Prune & Failure Encoding（出表、按规则硬删、复发转测试）**
   - 按 [Audit Contract](references/audit-contract.md) 汇报 A/B/C 三组中位数、离散度、探针通过率与前后字节对比（可用 `audit_prose_inventory.py inventory <scope> --compare-baseline <scratch-baseline.json>` 生成实测差值）。
   - 列出所有**从未被打开**的文档/技能、transcript 或产物中的泄漏与盲评缺陷，以及额外文本真正帮倒忙或帮上忙的具体案例。
   - **严格按预注册淘汰线删除未达标文档/规则/技能，绝不找借口挽留**。
   - 将多轮重复出现的失败模式转化为测试、类型或 Lint，而不是再补写新的散文规则。

## Resource Map

- 结构化编码铁律、声明三分类与护栏保护：[Structural Encoding Rules](references/structural-encoding-rules.md)
- 自包含盲评三臂消融手册与离线降级协议：[Blinded Ablation Playbook](references/blinded-ablation-playbook.md)
- 报告格式、早停判据与邻近技能分流边界：[Audit Contract](references/audit-contract.md)
- 离线确定性盘点与盲评防泄漏脚本：`python <skill-dir>/scripts/audit_prose_inventory.py`（[Prose Inventory & Blinding Checker](scripts/audit_prose_inventory.py)）
- 评测集：[Behavior Evals](evals/evals.json)、[Trigger Cases](evals/trigger_cases.json)
- 证据产物：[Prior-Art Research](reports/prior-art-research.md)、[Creation Handoff](reports/creation-handoff.md)
