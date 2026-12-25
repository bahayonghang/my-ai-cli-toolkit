---
name: verification-skill
description: |
  Generate or maintain project-local verification skills (verify-app or verify-area-formal) tailored to any repository, unifying behavioral user-path driving (UI, CLI/TUI, desktop, API, feature map) and formal invariant verification (TLA+, SMT/bounded verifiers, Lean 4, or property-based fallback for concurrency, retries, state machines, parsers, unsafe code). Use for /verification-skill, /create-verification-skill, /create-formal-verification-skill, "make a control skill for this repo", "model-check this race", "prove this invariant", "audit the verify skill", "is the model still true to the code", 为项目生成验证 skill, 生成端到端驱动验证技能, 建立形式化验证或模型检测技能, 维护或同步验证技能与特性地图. Do not use for code/PR reviews (cross-review), ticket/spec audits (tickets-review), Trellis plan reviews (trellis-plan-review), implementation prompts (matt-implement-prompt), pruning agent prose (no-prose), or ordinary one-off unit tests.
category: development-workflows
tags:
  - verification
  - e2e-harness
  - formal-verification
  - tla-plus
  - feature-map
  - self-proof
  - pstack
version: 0.2.0
argument-hint: "[behavioral|formal|hybrid|maintain] [target-area-or-skill-path]"
allowed-tools: Read, Glob, Grep, Edit, Write, Bash
---

# Verification Skill

为任意仓库生成或维护面向**冷启动下游 Agent** 的项目本地验证技能（`<skills>/verify-<app>/` 或 `<skills>/verify-<area>-formal/`），把「能像真实用户一样驱动并留证」与「能穷举高危不变量并抓出反例」收敛进同一套代码取证与交付自证工作流。

核心流：`S0 Route & Mode Lock → S1 Codebase Interview & Risk Triage → S2 Track & Minimal-Cost Tool Pick → S3 Grounded Local Skill Generation → S4 Self-Proof Before Handoff → S5 Plain-Language Handoff & Maintenance Loop`。

> 下列脚本均从**目标项目根目录**运行。将 `<skill-dir>` 替换为加载本技能时公布的实际安装目录，路径带空格时加引号；Windows 可用 `py -3`。`<skills>` 代表每个选中的输出根，不是生成器安装目录。

## Authority Boundary（权威边界与反作弊铁律）

- **Generator-not-Product-Editor（只建验证不擅改业务代码）**：默认仅在目标项目的本地技能目录及约定验证/模型目录内创建或更新文件。若仓库当前连基础构建/启动都失败，先精确报告或获授权后再修复；形式化/维护发现的真实缺陷必须保持为发现，**严禁未经用户明确要求修改产品代码，严禁削弱断言、用例或性质来凑通过**。
- **Zero-Placeholders & Cold-Start Ready（零占位符与冷启动可读）**：生成物写给从未见过本仓库、在任务中途冷启动读取的下一个 Agent，所有路径、命令、端口、选择器、符号名必须来自代码库一手取证，不得遗留 `<app>`、`TODO`、`TBD` 或示例 URL。
- **Prove-or-Draft（未实跑自证不算交付）**：未经交付前端到端自证（行为轨：实跑 1 个功能并在清理后核验沉淀证据仍在；形式化轨：在真实代码上做一次临时变异破坏并证明技能必捕获，随后还原草稿）的生成物只能标注为 `DRAFT / BLOCKED`，不得宣称交付完成。
- **Safe-Cleanup & Honest-Scope（安全清理与诚实边界）**：绝不按进程名批量误杀（禁止 `pkill -f`、`killall`、`taskkill /im`），只回收本次启动的 PID/实例且清理绝不删除证据目录；替身环境（如容器代 VM）与形式化有界假设/未覆盖范围必须如实明示。
- **Generator-Unified, Output-Focused（生成器统一分诊，生成物按轨聚焦）**：禁止把行为驱动与形式化模型硬揉进同一个生成的 `SKILL.md`；当项目需要双轨（`hybrid`）时，分别生成独立的 `verify-<app>/` 与 `verify-<area>-formal/` 并互链。

## Workflow

1. **S0 — Route & Mode Lock（路由与模式锁）**
   - 判定任务模式：
     - **`create`（默认）**：为项目新建项目本地验证技能（显式或自动判定 `behavioral` / `formal` / `hybrid` 轨）。
     - **`maintain`**：对项目既有 `verify-*` 技能或特性地图/形式化模型做防漂移同步与活体复跑——立即加载 [Maintenance Loop](references/maintenance-loop.md) 执行维护回路。
   - 明确分流并路由出去：代码 diff/PR 审查 → `cross-review`；票据/Spec 审查 → `tickets-review`；Trellis 规划审查 → `trellis-plan-review`；跨会话实施提示词 → `matt-implement-prompt`；精简与代码化 Agent 文档散文 → `no-prose`；仅写普通单测而不生成持久项目验证技能 → 常规开发/TDD 流程。
   - **新建默认同时写入 `.agents/skills/` 和 `.claude/skills/`，缺失则创建。** 不推荐或写入 `.github/skills/`。已有目录、宿主、Git 跟踪和忽略规则都不能改变目标，不改 `.gitignore`。仓库明令禁止时停下说明冲突，不自行改道。
   - 仅用户明确指定才替换（`--agents`）或追加（`--add`）；未指定则读取可选的 `.verification-skill.json`，否则用双目录。按 [目标解析与分发](references/skill-targets.md) 执行；确定技能名后先用 `skill_targets.py` 只读预览，告知路径，无冲突不问目录。

2. **S1 — Codebase Interview & Risk Triage（只访代码不盲问，一次分诊）**
   - 直接阅读仓库构建脚本、README、路由/命令入口、现有测试/harness 与核心状态/并发代码；**仅在代码无法观察到时才询问用户**。
   - 按以下分诊规则决定验证轨（用户已显式指定轨或具体目标时优先服从）：
     - **`behavioral` 轨**：核心缺口是缺少可脚本化驱动真实应用的手段（Web UI、CLI/TUI、桌面端、HTTP/RPC 服务、外部副作用落盘）。加载 [Behavioral Track](references/behavioral-track.md) 与 [Feature Map Template](references/feature-map-template.md)。
     - **`formal` 轨**：核心风险在“单测难触达但违背代价极高”的承诺（并发竞态、分布式重试/租约、状态机、解析器/编解码、unsafe/内存边界、关键数据不变量）。加载 [Formal Track](references/formal-track.md)。
     - **`hybrid` 轨**：用户明确要求兼顾或同时存在未覆盖用户主表面与高危状态/并发核心时，分别生成两套独立专注的本地技能并互相注明边界。

3. **S2 — Track & Minimal-Cost Tool Pick（让问题选最低成本工具）**
   - **Behavioral 轨**：优先复用仓库已有 harness（Playwright/Cypress/expect/PTY/curl/调试端口），其次才选跨平台通用配方（浏览器/CDP、POSIX `tmux`/PTY 或 Windows 显式子进程/ConPTY 控制、原生 HTTP）。
   - **Formal 轨**：让问题决定最低成本工具——事件交错与顺序默认 TLA+/TLC；全输入代码级属性（内存/溢出/数据结构）用代码级 SMT/有界验证器（如 Kani、CBMC、Z3 等）；无界性质用证明助手（如 Lean 4）；若目标语言无可行验证器，**诚实声明并退回针对真实代码的性质/生成输入测试（PBT/Fuzz），绝不手写函数的假模型**。向用户说明选型理由，优先团队易安装复跑的工具。

4. **S3 — Grounded Local Skill Generation（生成零占位符项目本地技能）**
   - 在独立临时草稿根下每个技能只生成一次，`hybrid` 两个包并列、相对互链。只放交付文件，不含日志、凭据、临时环境或证据；共享项目模型不复制。不要直接写入正式目标。
   - **Behavioral 轨**产出 `<skills>/verify-<app>/SKILL.md`（必备 6 节：`Launch`、`Doctor`、`Drive`、`Evidence`、`Cleanup`、`Helpers`，全部落真实命令与稳定句柄）+ `<skills>/verify-<app>/features/`（`README.md` 索引 + 3–5 个核心用户功能文件，每个精确 4 个 H2）。
   - **Formal 轨**产出 `<skills>/verify-<area>-formal/SKILL.md`（含覆盖文件/函数清单、当前已核实 `sync_commit` SHA、触发判断、单命令与锁版本运行方法、真实 Bug 与建模误差区分指南、意图变更更新规程）+ 模型/性质/验证脚本。若为 TLA+ 模型，默认按 [Formal Track](references/formal-track.md) 输出大白话反例路径与 Mermaid 状态图（仅当宿主已安装 `statechart` 技能时可作为可选增强，不作为硬依赖）。

5. **S4 — Self-Proof & Deterministic Audit Before Handoff（交付前自证与静态审计）**
   - **Behavioral 轨自证**：按生成的技能端到端实跑 1 个映射功能（Launch → Doctor → Drive → Evidence → Cleanup），失败迭代同样执行清理；**清理结束后核验沉淀证据仍在约定目录**；替身环境验证须逐条列出未在真实目标验证的步骤。
   - **Formal 轨自证**：在真实代码上引入一个临时破坏性草稿变更（scratch break，如删去守护检查或调换关键步骤），按生成技能运行并确认**必须抓出该破坏**；再还原草稿确认回到基线（通过，或仅报既有待汇报发现）。抓不到则修技能或模型，绝不改草稿凑通过。
   - **分发与逐份审计**：每个逻辑技能自证一次，通过后按 [分发步骤](references/skill-targets.md) 用原预览 token 一次分发所有包。脚本逐份调用审计器并核对清单、摘要、链接。任一失败不得声称交付成功。需要单独诊断时运行：
     ```bash
     python <skill-dir>/scripts/check_verification_skill.py <generated-skill-dir> --track behavioral
     # 或形式化轨（Windows 可回退 py -3）
     python <skill-dir>/scripts/check_verification_skill.py <generated-skill-dir> --track formal
     ```

6. **S5 — Plain-Language Handoff & Maintenance Loop（大白话移交）**
   - 移交报告必须让不懂验证工具语言的人直接看懂并能行动：列出目标来源、所有实际路径及各副本审计结果、未恢复路径（如有）、选轨与选工具理由、运行命令、自证结果（含捕获的证据路径或变异测试详情）、真实发现（如有，用代码术语分步复述反例与一句话危害）、已声明界限/替身差异与未覆盖范围。
   - 提示用户后续代码演进时可通过 `/verification-skill maintain` 复查特性地图或 `sync_commit` 漂移（仅在用户询问时建议维护频率）。

## Resource Map

- 行为驱动轨详规（5 维访谈、6 节规范、Windows/POSIX 驱动与清理安全）：[Behavioral Track](references/behavioral-track.md)
- 形式化验证轨详规（目标筛选、工具选型树、7 项铁律、TLA+/SMT/PBT 降级与变异自证）：[Formal Track](references/formal-track.md)
- Feature Map 规范与双功能标准模板：[Feature Map Template](references/feature-map-template.md)
- 按需维护回路（行为轨活体复跑 + 形式化轨 `sync_commit` 漂移分诊）：[Maintenance Loop](references/maintenance-loop.md)
- 目标预览与分发：[Skill Targets](references/skill-targets.md) · [脚本](scripts/skill_targets.py)
- 离线确定性审计器：`python <skill-dir>/scripts/check_verification_skill.py <generated-skill-dir>`（[Verification Skill Auditor](scripts/check_verification_skill.py)）
- 评测集：[Behavior Evals](evals/evals.json)、[Trigger Cases](evals/trigger_cases.json)
- 证据产物：[Prior-Art Research](reports/prior-art-research.md)、[Creation Handoff](reports/creation-handoff.md)
