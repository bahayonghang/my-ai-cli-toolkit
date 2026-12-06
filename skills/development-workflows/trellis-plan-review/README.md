# trellis-plan-review

对 Trellis 任务规划产物（单任务或父任务及其递归当前/归档子任务树）执行独立、只读、基于真实代码证据的审阅，将合并报告原子落盘到目标仓库的 `.trellis/reviews/<root-task-name>.md`，并返回经确定性校验的单段交接 Prompt。交接 Prompt 内置「审查结果独立分析与验证门」，要求下游修订者先核验每条 `TPR-NN` 是否成立，仅对核验通过项执行修订与确认门。

## 安装

使用 Skills CLI 从本仓库安装：

```bash
npx skills add bahayonghang/my-ai-cli-toolkit --skill trellis-plan-review
```

或在仓库本地通过项目安装器 live-link 到当前项目：

```bash
just install-projects --skill trellis-plan-review
```

## 你可以直接这样说

- 「请审阅 `.trellis/tasks/08-26-root-task` 这个父任务和它的所有子任务，核查 AC 有没有机制支撑并生成修订交接 Prompt。」
- 「帮我审查 `.trellis/tasks/08-20-font-picker` 的 `prd.md`、`design.md` 和 `implement.md`，核对引用的 `path:line` 和计算是否正确。」
- 「这个 Trellis 任务已经开始实现了，帮我回头核查规划与实际代码 diff 之间的漂移。」
- "Review the Trellis plan under `.trellis/tasks/08-19-ssh-import` before I start implementing, verify every claim against the repo, and give me a verify-first handoff prompt."

## 前置依赖与边界

- **Python `>= 3.9`**（标准库，无第三方依赖）与只读 **Git**。
- 审阅期间严格只读规划产物与业务代码，不运行 `task.py start / finish / archive`，不修改 `.gitignore`，也不创建或改动历史子任务报告。
- 仅在 `.trellis/reviews/<root-task-name>.md` 写入唯一一份合并报告；代码 diff 独立审查请转 `cross-review`，GitHub/本地 `.scratch` 票据审计请转 `tickets-review`。

## 输出与交接 Prompt

1. **落盘报告**：`.trellis/reviews/<root-task-name>.md`，包含审阅范围、聚合结论行、跨任务共因去重后的 `TPR-NN` 清单、未能核实项、可靠部分与共享盲区声明。
2. **交接 Prompt**：聊天回复中的单个顶层 `text` 代码围栏，发送前经 `scripts/lint_plan_handoff.py --final-response` 校验至 0 error。
3. **先核验、后修订**：下游修订者复制该 Prompt 后，必须先对照最新规划产物、真实代码/测试与复算结果，对每条 `TPR-NN` 给出五态裁决（`核验通过 / 部分成立 / 核验不通过・驳回 / 已过时 / 未能核实`）。**只有核验通过项（或部分成立的已证实核心）才允许进入第 3 类结构化确认门与规划写入**；被证伪或已过时条目严禁篡改正确规划，须在对话中附反证说明。

## 验证命令

```bash
# 1. 运行包内 Node 契约测试与 Python Linter 单测
node --test skills/development-workflows/trellis-plan-review/tests/*.mjs
python -m unittest discover -s skills/development-workflows/trellis-plan-review/tests -p "test_*.py" -v

# 2. 运行 Qiaomu Meta Skill 包校验、IR 导出与触发评测
python <qiaomu-meta-dir>/scripts/validate_skill.py skills/development-workflows/trellis-plan-review
python <qiaomu-meta-dir>/scripts/export_skill_ir.py skills/development-workflows/trellis-plan-review --output reports/skill-ir.json
python <qiaomu-meta-dir>/scripts/trigger_eval.py skills/development-workflows/trellis-plan-review --cases evals/trigger_cases.json --output reports/trigger-eval.json

# 3. 同步文档站并运行全仓 CI
just docs-sync
just ci
```

## Troubleshooting

| 现象 | 原因 | 解决方法 |
| --- | --- | --- |
| `plan_precheck.py` 退出码 `1` | 子任务缺失、重名歧义、环路、`parent` 回链不匹配或元数据损坏 | 先按 Pass 0 阻断清单修复任务树元数据，再重新运行审阅 |
| `write_review_report.py` 在 stderr 提示未忽略也未追踪 | 目标仓库 `.trellis/reviews/` 尚未配置 `.gitignore` | 属正常提醒；由项目自行决定提交报告或加入 `.gitignore`，本技能不改 `.gitignore` |
| `lint_plan_handoff.py` 报 `missing_finding_verification_gate` 或 `missing_false_positive_rejection` | 交接 Prompt 缺少独立核验门或误报驳回红线 | 完整保留 `references/handoff-prompt.md` 中的核验门与五态裁决条款后重试 |

## 参考与致谢

0.6.0 的「先核验、后修改」交接门设计在方法上受以下项目启发（独立语义重铸，遵循各自开源许可），详见 [调研记录](reports/prior-art-research.md) 与 [交付记录](reports/creation-handoff.md)：

- `obra/superpowers@receiving-code-review; tobihagemann/turbo@evaluate-findings; google-gemini/gemini-cli@pr-address-comments`
