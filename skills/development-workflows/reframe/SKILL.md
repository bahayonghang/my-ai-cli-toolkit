---
name: reframe
description: |
  Teach the expert vocabulary for what the user is building, borrow isomorphic terms from neighboring fields (with where each analogy breaks), surface omitted concerns, and rewrite the user's description with those terms so downstream prompts and plans land in the right literature. Use when the user invokes /reframe or cannot name the real technical concept behind a feature, bug, or architecture problem ("name this", 不知道这东西专业叫什么、帮我换一套专业术语重写描述、找行业标准叫法和跨领域同构方案、描述一直打不到点子上). Do not use for pre-execution goal/problem playback without vocabulary discovery (in-your-own-words), multi-round design-tree grilling or general cross-domain brainstorming (laoyeye), maintaining persistent GLOSSARY.md or ADR files, prose copywriting or de-AI polishing (renhua), or code/ticket/plan reviews (cross-review, tickets-review, trellis-plan-review).
category: development-workflows
tags:
  - reframing
  - terminology
  - domain-vocabulary
  - problem-framing
  - cross-domain
  - pstack
version: 0.1.0
argument-hint: "[description-or-file-paths]"
allowed-tools: Read, Glob, Grep, WebSearch, WebFetch
---

# Reframe

写错词的描述不管多精细，都会持续产出跑偏的架构与计划。本技能直接从用户的一手文件、代码和原话出发，把占位词替换成该领域专家真正使用的术语，借入邻近领域的同构概念并标出类比失效点，点出被忽略的关键风险，最后用新术语重写描述并硬停止。

核心流：`S0 Route & Scope Lock → S1 Raw Grounding & Disambiguation → S2 Ranked Expert Vocabulary (8–12) → S3 Neighboring-Field Transfers (2–3) → S4 Omissions, Rewritten Description & Hard Stop`。

> When running the optional offline audit script below, replace `<skill-dir>` with the literal directory path announced when this skill loads.

## Authority Boundary（权威边界）

- **Reframe-not-Build（只重构词汇不施工）**：本次回复严格只读——**严禁**修改业务文件、写实现代码或补丁、创建/改写 `GLOSSARY.md` 或 `ADR`、执行变更型命令或建 PR。交出重写后的描述即停止。
- **Verify-or-Cut / Honest-Offline（三态引用核验，绝不编造链接）**：
  - **在线已核验（Verified）**：联网可用时，必须实际打开每个链接（`WebFetch` 等）确认页面确实以该含义使用该术语；
  - **不符即裁（Cut）**：打不开、用法不匹配或仅泛泛提及的链接一律删掉，不硬凑；
  - **离线诚实降级（Offline-Unverified）**：无联网权限、无 Web 工具或目标被 Paywall/403 阻断时，**严禁凭记忆编造 `https://...` URL**，改为无链接标注 `[unverified-offline: <项目/论文/系统>]` 并在文末明示核验缺口。
- **Leverage-not-Padding（以构建影响力排序，绝不凑数）**：任何不能改变“接下来建什么或怎么建”的术语直接裁掉，不稀释也不塞常识词凑数。

## Workflow

1. **S0 — Route & Scope Lock（路由与边界锁定）**
   - 确认请求的核心痛点是「词汇/概念缺口」（`/reframe`、想知道专业叫法、需要换套术语重写工程描述或跨领域借词）。
   - 明确分流并路由出去：动手前目标与根因复述对齐 → `in-your-own-words`；多轮设计树拷问或脱离待建系统的通用跨域思维实验 → `laoyeye`；文案润色去 AI 味 → `renhua`；代码/票据/Trellis 计划审查 → `cross-review` / `tickets-review` / `trellis-plan-review`；持久化词汇表/ADR 维护或深度 prompt 锐化 → 通用领域建模或提示词优化流程。

2. **S1 — Raw Grounding & Disambiguation（一手取证 + 多义先消歧）**
   - 直接从用户的原始文件、代码和原话出发——凡提到具体路径、模块或报错，先用只读工具（`Read` / `Glob` / `Grep`）查一手现场，不基于二手摘要发挥。
   - **若原描述可能指向多个不同形状的问题**，必须先做消歧：列出 2–3 个候选问题，每个给出「**核心命名术语** + **一锤定音的区分信号（discriminating sign）**」，然后明确挑选最可能的一项并说明理由，后续全部围绕选定问题展开。若问题已单一明确，直接进入 S2。

3. **S2 — Ranked Expert Vocabulary（8–12 个按构建影响力排序的专家术语）**
   - 给出 **8 到 12 个**专家术语，按「该术语对接下来设计、架构或实现决策的改变幅度」从高到低排序（质量细则与正反例见 [Reframing Contract](references/reframing-contract.md)）。
   - 输出语言默认跟随用户；**中文输出一律采用「`English Term` / 中文通行译名」双标**，保留英文文献与社区检索精度。
   - 每条术语必须写清 4 件事：
     1. **术语与一句大白话含义**（不堆学术套话）。
     2. **映射位置**：精确对应用户原话或代码中的哪一部分。
     3. **真实用例与核验锚点**：一个真正如此使用该术语的真实项目、论文或系统（带已核验链接，或离线 `[unverified-offline: ...]` 标注）。
     4. **可向 Agent 提出的指令**：有了这个词后，能直接向编码代理提出什么更精准的要求。

4. **S3 — Neighboring-Field Transfers（2–3 个邻近领域同构借词）**
   - 选取 **2 到 3 个**在别处以不同名字解决过**同一形状问题**的邻近领域。
   - 每个领域必须回答三件事：① **可迁移部分（What carries over）**；② **类比失效点（Where the analogy breaks）**（必填，指明具体约束差异而非空泛免责）；③ **值得带回的术语（Terms that come back）**。

5. **S4 — Omissions, Rewritten Description & Hard Stop（盲区提示、重写描述与硬停止）**
   - **未提及但应该关心的盲区（What You Didn't Mention）**：点出 2–5 条用户在原描述中遗漏、但在该专业领域里直接决定成败的隐性维度或失败模式。
   - **用新术语重写的描述（Rewritten Description）**：吸收前文最高杠杆的新术语，把用户的原始需求重写为一段干净、精准、可直接发给下游代理（或先用 `in-your-own-words` 对齐目标边界后再开工）的新描述。
   - **核验说明与硬停止**：若存在被裁掉或离线未核验的引用，单列一句诚实说明；随后**立即停止**，不输出实现补丁或擅自动手改代码。

## Resource Map

- 术语五要素正反例、三态核验判定树、类比失效写法与宿主适配：[Reframing Contract](references/reframing-contract.md)
- 可选离线确定性审计器：`python <skill-dir>/scripts/check_reframe.py <output.md>`（Windows 可回退 `py -3`，源码见 [Reframe Checker](scripts/check_reframe.py)）
- 评测集：[Behavior Evals](evals/evals.json)、[Trigger Cases](evals/trigger_cases.json)
- 证据产物：[Prior-Art Research](reports/prior-art-research.md)、[Creation Handoff](reports/creation-handoff.md)
