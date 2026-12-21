# no-prose

把仓库里越堆越厚的 `AGENTS.md`、`CLAUDE.md`、`.cursor/rules/`、`.claude/rules/`、`.agents/skills/` 与架构说明从“靠散文祈祷模型遵守”升级为**“能代码化就用类型/API/Lint/测试强制执行，剩余文字用盲评三臂消融拿数据定去留”**。完全自包含，不依赖外部 `pstack` 辅助技能。

## 为什么不用它和 `codex-context-improver` / `renhua` 混为一谈

- **`no-prose`**（本技能）：跨宿主、以**结构化代码替代 + 盲评消融减脂**为核心——删掉复述代码的话，把可执行规则写进类型/Lint/测试并验真，对幸存文本跑 A/B/C 消融按预注册规则硬裁。
- **`codex-context-improver`**：专注 Codex 专属上下文诊断与修补（规则冲突、触发漂移、新建或完善 `AGENTS.md` / `code_map.md`）。
- **`renhua`**：面向**人类读者**的公开文章/推文去 AI 味润色（保留并提升可读性，而不是删减 Agent 规则）。

## 安装

使用 Skills CLI 从本仓库安装：

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill no-prose
```

或在仓库本地通过项目安装器 live-link 到当前项目：

```bash
just install-projects --skill no-prose
```

## 你可以直接这样说

- `/no-prose --audit-only`（默认只读审计仓库里全部 Agent 规则散文，给出字节基线与三分类清单）
- `/no-prose 审计 AGENTS.md 和 .claude/rules/，把能写成 lint 或测试的规则代码化并删掉重复文字。`
- 「帮我给这个仓库的 `AGENTS.md` 和 `CLAUDE.md` 做一次去散文瘦身，先只读盘点哪些在复述代码、哪些能转成类型或测试。」
- "Audit our agent-facing prose across AGENTS.md and .agents/skills, replace enforceable rules with lints or tests, and run a blinded ablation on surviving instructions."
- "Prune AGENTS.md with no-prose: keep only irreducible operational guardrails and encode recurring mistakes into tests."

## 前置依赖

- **核心审计与结构编码**：宿主读写与命令工具（`Read` / `Glob` / `Grep` / `Edit` / `Write` / `Bash`）；`audit-only` 模式下仅执行只读操作。
- **离线盘点与盲评防泄漏脚本**：`python >= 3.10`（仅标准库，用于运行 `scripts/audit_prose_inventory.py` 精确统计字节基线、受管围栏与扫描盲评泄漏词）。
- **可选三臂盲评消融**：真正执行 Step 3 需要独立隔离工作树/提交与异构厂商评委；环境不具备时自动降级输出预注册实验协议包并标注 `missing evidence`，绝不编造分数。

## 输出契约与权限边界

- **三态权限默认只读**：未获明确改写授权时默认 `audit-only`（只读报告，不删改用户文件）；获得授权后进入 `enforce`（先写强制检查并用真实违规验证失败，再彻底删旧散文）；仅在仍有幸存散文需举证且获要求时进入 `ablate`。
- **安全护栏与受管围栏保护**：未经真实强制代码落地并验真拦截前，**严禁删除**运行、安全、权限或策略红线；外部工具受管区块（如 `TRELLIS:START`、`antigravity-agent-rules:begin`）默认标注提示，不擅自破坏。
- **反仪式化早停**：若清理完可编码规则后零 prose 存活，或仅审查单短文件且只剩精炼不可编码护栏，立即简洁收口，不强行输出字节仪式或空消融方案。

## 参考与致谢

本技能在方法与机制上受以下开源项目启发（已完成外部依赖剥离、三态权限加固与确定性脚本补强，未照搬上游正文，遵循各自开源许可）：

- `cursor/plugins@no-prose (pstack); backnotprop/pstack@no-prose; cursor/plugins@principle-encode-lessons-in-structure (pstack); cursor/plugins@poteto-mode (eval playbook, pstack); richardbray/skills@prune-context-file; bahayonghang/my-claude-code-settings@codex-context-improver`

## 验证命令

```bash
# 盘点指定目录下 agent-facing 散文文件的字节基线与受管围栏（支持 --json 与 --compare-baseline）
python skills/developer-tools-integrations/no-prose/scripts/audit_prose_inventory.py inventory . --json

# 扫描盲评候选目录或待评 diff 是否泄漏禁用词、分支名或 commit SHA
python skills/developer-tools-integrations/no-prose/scripts/audit_prose_inventory.py check-blinding <target-dir>

# 运行本技能单元测试
python -m unittest discover -s skills/developer-tools-integrations/no-prose/tests -p "test_*.py" -v

# 运行 Qiaomu Meta Skill 门禁、Skill IR 导出与触发评测
python ~/.agents/skills/qiaomu-meta/scripts/validate_skill.py skills/developer-tools-integrations/no-prose
python ~/.agents/skills/qiaomu-meta/scripts/export_skill_ir.py skills/developer-tools-integrations/no-prose --output reports/skill-ir.json
python ~/.agents/skills/qiaomu-meta/scripts/trigger_eval.py skills/developer-tools-integrations/no-prose --cases evals/trigger_cases.json --output reports/trigger-eval.json
python ~/.agents/skills/qiaomu-meta/scripts/release_check.py skills/developer-tools-integrations/no-prose --phase local --run-tests

# 同步目录并执行仓库全量 CI
just docs-sync
just ci
```

## Troubleshooting

| 现象 | 原因 | 解决方法 |
| --- | --- | --- |
| 删掉安全或运行红线后新规则还没落地 | 仅凭臆测草图先删了文字 | 严守 `Never-Delete-Unverified-Guardrails`：先写出真实代码/Lint/测试并实测它对真实违规报错，再删旧文字 |
| 新增了 Lint 或测试，但把原散文留着做“双保险” | 违反“先编码再彻底删重复”原则，继续膨胀上下文 | 新检查验真通过后彻底删除重复散文，并在 Lint 错误消息里直接写明正确替代做法 |
| 盲评候选目录或提示词被 `check-blinding` 拦截 | 目录名、文件名或提示词含 `eval`/`rubric`/`judge`/commit SHA 等污染信号 | 使用普通项目风格命名并剥离分支名、SHA 与自报链提示后重新跑 `check-blinding` |
| 环境只有一个模型或无法跑 3 臂隔离对照 | 缺少跨厂商评委或隔离工作树条件 | 按诚实降级协议输出预注册消融实验包并明确标注 `missing evidence`，严禁编造 A/B/C 分数 |
| 只审一个很短的 `AGENTS.md` 却吐出冗长字节表与消融计划 | 忽略了 Step 2 早停判据 | 若仅剩精炼不可编码运行/策略护栏，直接简洁收口，不输出字节仪式与消融章节 |
