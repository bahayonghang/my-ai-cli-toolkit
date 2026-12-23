# tickets-review

审阅 GitHub Issues 或本地 `.scratch` 的父票与子票，逐项核对真实代码。默认由当前 agent 审；也可指定 CLI 或宿主子 agent、模型及 effort。收到修订请求后，主 agent 核验发现，直接修改指定票并回读。

## 安装

使用 Skills CLI 从本仓库安装：

```bash
npx skills add bahayonghang/my-ai-cli-toolkit --skill tickets-review
```

或在仓库本地通过项目安装器 live-link 到当前项目：

```bash
just install-projects --skill tickets-review
```

## 你可以直接这样说

- `/tickets-review`
- 「让 Claude Code 用 sonnet、high effort，和当前 agent 一起审查 #63 和子票。」
- 「让两个宿主子 agent 审查 .scratch/auth-refactor/issues，并直接修订已核实的问题。」
- 「请帮我审查这个项目的所有远程 tickets，把审核结果存到本地 md，并给我一段优化 prompt。」
- 「审阅 GitHub Issues 里的 Spec #63 和全部子票，对照真实代码检查依赖、标签和 AFK 可执行性。」
- 「帮我审计 `.scratch/auth-refactor/issues` 下的本地票据，输出审查报告和给下游 Agent 的修订指令。」
- "Review all open remote GitHub issues for this repo against the live codebase, persist the report locally, and give me a copyable optimization prompt."
- "Audit spec tickets #63-#68 for code-contract alignment, mechanical-vs-judged contradictions, and parallel write conflicts before implementation."

## 前置依赖

- **Python `>= 3.10`**，Python 助手仅使用标准库。GitHub 追踪器需要已登录的 gh，远程修订需目标票写权限。本地票据独立运行。
- 点名外部 CLI 时同时安装 cross-review（须含 batch protocol 1 的 review_batch.py）及对应已登录的 CLI。原生子 agent 按当前宿主可用角色选择。

## 审查、回退和修订

所有 reviewer 审同一份冻结证据。主 agent 回到源码、测试与票面逐条复核，合并跨票共因。外部 CLI 默认每人每批最多审 900 秒，提前完成就返回。宿主每次调用另留 120 秒，默认等待上限设为 1020 秒。内部审阅和原生子 agent 不受这个时限约束。

- 指定时限：比如「用 agy 审查 #63，每批最多 20 分钟」。预检传 `--prepare --timeout 1200`，宿主为每次调用预留 1320 秒。`run --timeout` 可单独调整某位 reviewer 的某个批次，不影响其他批次。
- 失败后默认由当前 agent 补审缺失批次，不自动重跑外部 CLI。要求「只接受指定 reviewer」时，预检传 `--no-fallback`。覆盖不全就报告「审查未完成」，不改票。
- 重试需要单独授权。确认超时进程树已停止后，可给同一批次传 `--retry --timeout` 和更大的秒数。若桥接器明确返回 `network`，可用 `--retry` 按原预算重试。重试沿用证据、模型和 effort，从头审阅。报告按批次保留尝试记录，区分外部重试和宿主补审。

只要求审查时，输出一份 `reports/tickets-review/<scope-slug>.md` 和经 lint 的交接 prompt。要求修订时，主 agent 在同一会话写票，逐张回读，重跑预检和涉及的语义检查。改变需求或验收的互斥选择交给用户。详情见[派发协议](references/reviewers.md)和[写回规则](references/revision-question-gate.md)。

### 在新会话中使用交接 Prompt

1. 在目标仓库完成审阅，确认回复里的报告链接能打开。复制回复末尾 `text` 代码块里的完整交接 Prompt。
2. 在能读取同一份报告的仓库工作目录打开新会话，再粘贴 Prompt。若新会话使用另一个 worktree 或机器，先把报告复制到 Prompt 指定的仓库相对路径。
3. 新会话先读报告，再对照当前票面、依赖与源码对每条 `TKR-NN` 做**独立分析与验证**（区分「核验通过 / 部分成立 / 核验不通过・驳回 / 已过时 / 未能核实」）。只有核验通过的审查意见才允许进入分诊与改票，被证伪、已过时或未核实的条目严禁盲改。报告缺失或不可读时，先找回原报告，或对真实票据重新审阅并生成 Prompt。涉及远程写回时，按写回规则核对本轮授权。

文档中的票号和模板占位符用于说明格式。可执行的交接必须来自一次已落盘的真实审阅，里面的仓库、票号和报告路径应彼此对应。

## 参考与致谢

本技能在方法与安全设计上受以下项目启发（独立语义重铸，遵循各自 MIT 许可）：

- `affaan-m/ECC@issue-review; toss/es-toolkit@issue-review; bahayonghang/my-ai-cli-toolkit@trellis-plan-review; bahayonghang/my-ai-cli-toolkit@matt-implement-prompt; bahayonghang/my-ai-cli-toolkit@cross-review; affaan-m/ECC@santa-method`

## 验证命令

```bash
# 1. 运行包内单元测试（覆盖 Pass 0 离线快照/本地夹具、原子落盘与脱敏守卫、Handoff 校验器与包契约）
python -m unittest discover -s skills/development-workflows/tickets-review/tests -p "test_*.py" -v

# 2. 运行 Qiaomu Meta Skill 包校验、IR 导出、触发评测与本地发布门禁
python .agents/skills/qiaomu-meta-skill/scripts/validate_skill.py skills/development-workflows/tickets-review
python .agents/skills/qiaomu-meta-skill/scripts/export_skill_ir.py skills/development-workflows/tickets-review --output reports/skill-ir.json
python .agents/skills/qiaomu-meta-skill/scripts/trigger_eval.py skills/development-workflows/tickets-review --cases evals/trigger_cases.json --output reports/trigger-eval.json
python .agents/skills/qiaomu-meta-skill/scripts/release_check.py skills/development-workflows/tickets-review --phase local --run-tests

# 3. 同步文档站目录并运行全仓 CI
just docs-sync
just ci
```

## Troubleshooting

| 现象 | 原因 | 解决方法 |
| --- | --- | --- |
| `ticket_precheck.py` 返回退出码 1 并报 `pr_number_in_issue_scope` | 传入编号在 GitHub 上对应 Pull Request 而非 Issue | PR 审查不属于本技能，请改用 `code-review` 或 `gh-pr-release` |
| `ticket_precheck.py` 报 `dependency_cycle` | 原生 `blocked_by` 或本地 `Blocked by:` 形成环路 | 按 Pass 0 输出的环路节点先理清先后依赖，再重新审阅 |
| 宿主等待结束，尚无失败回执 | 外层命令可能先于审阅进程超时 | 先确认原任务状态。宿主单次等待时间不足时，改用后台会话等待同一任务，勿重复派发 |
| `--retry` 被拒绝 | 进程树未确认停止、时限未增加，或失败类型不支持重试 | 查看 `status` 的最近一次尝试，按[执行协议](references/reviewers.md)补审或报告缺口。旧版桥接器可能只返回文本错误 |
| 同一批次仍被锁定 | 前一次调用尚未退出或宿主中断 | 不要删锁强行重跑。等待原任务结束；若中断后仍有锁，确认整个进程树停止后再重新预检 |
| `write_ticket_review_report.py` 拒绝写入并报 `leaks a personal absolute path` | 报告中混入了含系统用户名的本机绝对路径 | 全部改为 `owner/repo` 与仓库相对路径（`path:line`）后重试 |
| `write_ticket_review_report.py` 在 stderr 提示 `neither gitignored nor tracked` | 报告目录尚未配置 git 忽略规则 | 属正常温和提醒；按项目需要决定提交该报告或自行把 `reports/tickets-review/` 加入 `.gitignore` |
| `lint_ticket_handoff.py` 在 `local` 模式报 `local_mentions_gh_mutation` | 复制模板时保留了 GitHub 远程写回段落 | 删去 `gh issue edit` 相关行，仅保留本地 `.scratch/` 写回条款 |
