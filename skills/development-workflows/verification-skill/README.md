# verification-skill

把“端到端行为驱动验证”和“高危不变量形式化验证”统一进一套代码自勘察、零占位符生成与交付前实跑自证的工作流，为任意语言、框架或平台的仓库产出面向**冷启动编码代理**的项目本地验证技能（`<skills>/verify-<app>/` 或 `<skills>/verify-<area>-formal/`），并内置按需防漂移维护模式（`maintain`）。

## 为什么合并两套验证技能

- **行为驱动轨（Behavioral）**解决“应用到底能不能像真实用户那样跑通并落盘副作用”（Web UI、CLI/TUI、桌面端、HTTP API + Feature Map）。
- **形式化验证轨（Formal）**解决“单测极难触达但出错代价最高的代码承诺”（并发竞态、分布式重试/租约、状态机、解析器、unsafe/内存边界与核心不变量）。
- **统一分诊、按轨生成**：调用者不必先纠结选哪套生成器；本技能一次读懂代码后自动分诊至 `behavioral`、`formal` 或 `hybrid`（分别生成两份专注、精简的本地技能，绝不把两套复杂指令硬塞进同一个臃肿文件），并在交付前强制通过实跑自证与离线静态审计。

## 安装

使用 Skills CLI 从本仓库安装：

```bash
npx skills add bahayonghang/my-claude-code-settings/skills --skill verification-skill
```

或在仓库本地通过项目安装器 live-link 到当前项目：

```bash
just install-projects --skill verification-skill
```

## 你可以直接这样说

- `/verification-skill`（自动勘察仓库并推荐最合适的验证轨）
- `/create-verification-skill 给这个项目建一套端到端驱动验证技能和特性地图，能真正启动应用并截图留证。`
- `/create-formal-verification-skill 用 TLA+ 或合适工具验证 src/lease/ 里的租约续期并发竞态，生成项目本地验证技能。`
- "Make a control skill for this repo that launches the app cleanly, verifies our main user journeys with real evidence, and cleans up safely."
- "Model-check this retry state machine and generate a project-local formal verification skill with a sync commit anchor."
- `/verification-skill maintain 检查现有 verify-* 技能和特性地图/形式化模型有没有跟当前代码漂移。`

## 前置依赖

- **仓库勘察与生成**：宿主文件与命令行工具（`Read` / `Glob` / `Grep` / `Edit` / `Write` / `Bash`）。
- **目标应用或形式化工具**：由被验证仓库自身决定（如 Playwright、curl、tmux/PTY、Java + TLC/TLA+、Kani、CBMC、Z3、Lean 4 或语言原生 PBT 工具）。工具不可用或目标语言无代码级验证器时按降级规则诚实说明，不伪造通过。
- **目标解析、分发与离线审计**：`python >= 3.10`（仅标准库，`scripts/skill_targets.py` 和 `scripts/check_verification_skill.py`）。

## 输出契约与风险边界

### 输出到哪些 Agent

新建 `verify-*` 时，默认同时写入目标项目的 `.agents/skills/` 和 `.claude/skills/`。缺目录就创建；即使 `.agents/` 被 Git 忽略，也不改写到 `.github/skills/`。这与上面安装生成器本身的目录无关。

- “也给 Cursor 和 Pi 生成”：在当前列表追加 `.cursor/skills/` 和 `.pi/skills/`。
- “只给 Claude Code 生成”：本次只写 `.claude/skills/`。
- 团队需要固定目标时，可手动在项目根创建 `.verification-skill.json`。下面的完整列表保留默认两处并加上 OpenCode：

```json
{"agents": ["universal", "claude-code", "opencode"]}
```

本次明确指定的列表优先于项目配置，未配置才使用默认值。配置无效会停止，不猜目录。支持的键、只读预览和失败恢复见 [目标解析与分发](references/skill-targets.md)。若某宿主同时发现两个同名入口，可显式选择单个目标；切换配置不会删除旧副本。

`maintain` 只更新选中的已有副本。同名同内容只验证一次；内容分歧先比较再确认。指定单一路径时只维护该路径，不迁移、不自动补齐其他目录。

### 交付检查

- **生成物隔离**：仅向目标项目的 `<skills>/verify-*/` 目录与约定的验证/模型目录写入文件；默认**绝不修改产品源码**（形式化自证的 scratch break 必须临时引入并在验收前彻底还原）。
- **交付硬门禁（Prove-or-Draft）**：
  - 行为轨必须实跑 1 个映射功能并在清理后确认证据仍在指定路径；
  - 形式化轨必须完成一次真实代码变异注入并证明技能捕获反例，随后恢复基线；
  - 任一自证未执行或失败时，生成物只标记为 `DRAFT / BLOCKED`。
- **清理安全红线**：生成物与自证过程严禁按进程名批量误杀（禁止 `pkill -f`、`killall`、`taskkill /im`），仅回收本次启动的进程树，且清理绝不删除证据目录。
- **宿主中立适配**：遵守本仓库 frontmatter 白名单与中立接口约定（`agents/interface.yaml`，不附带 `agents/openai.yaml` 与 `disable-model-invocation` 顶层键）；且包内根目录以外不存放第二个精确命名的 `SKILL.md`。

## 参考与致谢

本技能在方法与机制上受以下开源项目启发（经语义重构、双轨融合、自包含化与跨平台补强，未照搬上游正文，遵循各自开源许可）：

- `cursor/plugins@create-verification-skill (pstack); cursor/plugins@maintain-verification-skill (pstack); cursor/plugins@create-formal-verification-skill (pstack); cursor/plugins@maintain-formal-verification-skill (pstack); affaan-m/ecc@verification-loop; yeachan-heo/oh-my-claudecode@create-verification-skill`

## 验证命令

```bash
# 对生成的项目本地验证技能目录执行离线确定性静态审计（支持 --track auto|behavioral|formal 与 --json）
python skills/development-workflows/verification-skill/scripts/check_verification_skill.py <path-to-verify-skill> --track auto

# 运行本技能单元测试
python -m unittest discover -s skills/development-workflows/verification-skill/tests -p "test_*.py" -v

# 运行 Qiaomu Meta Skill 门禁、Skill IR 导出与触发评测
python ~/.agents/skills/qiaomu-meta/scripts/validate_skill.py skills/development-workflows/verification-skill
python ~/.agents/skills/qiaomu-meta/scripts/export_skill_ir.py skills/development-workflows/verification-skill --output reports/skill-ir.json
python ~/.agents/skills/qiaomu-meta/scripts/trigger_eval.py skills/development-workflows/verification-skill --cases evals/trigger_cases.json --output reports/trigger-eval.json
python ~/.agents/skills/qiaomu-meta/scripts/release_check.py skills/development-workflows/verification-skill --phase local --run-tests

# 同步目录并执行仓库全量 CI
just docs-sync
just ci
```

## Troubleshooting

| 现象 | 原因 | 解决方法 |
| --- | --- | --- |
| 生成的 `verify-*` 技能仍留有 `<app>`、`TODO` 或假端口 | 未从代码库一手取证，套用了抽象模板 | 运行 `check_verification_skill.py` 定位 `placeholder_found`，回读构建脚本与路由源码补齐真实命令与句柄 |
| 行为轨清理脚本把刚拍的截图/日志也删掉了 | 清理目录与证据目录混放，或直接清空整个临时根目录 | 将证据目录独立于实例 scratch 目录之外，并在自证清理后显式检查证据文件仍存在 |
| 生成脚本出现 `pkill -f` / `killall` / `taskkill /im` | 偷懒按进程名杀进程，存在误杀用户其他服务的风险 | 改为记录启动 PID / 进程组（Windows 用 PID 树句柄或专属 Job/子进程对象），只清理本轮自建实例 |
| 形式化模型始终绿灯，但改坏业务代码也不报错 | 性质过弱、模型与代码脱节，或检查命令未真执行 | 强制执行 S4 变异注入自证（scratch break），在真实代码引入违背不变量的变更并修正模型直到必捕获 |
| 代码合入多次后形式化验证仍通过，疑似失真 | 未跟踪覆盖代码变更，`sync_commit` 长期未核对 | 运行 `/verification-skill maintain` 按 `sync_commit` 到 `HEAD` 的 diff 逐项分诊并按代码重绘模型后再重跑 |
| 宿主机没有安装 `statechart` 或某形式化工具 | 环境限制或语言生态无现成代码级验证器 | TLA+ 直接按 `references/formal-track.md` 输出大白话反例路径与 Mermaid 图；无适用验证器时诚实退回真实代码 PBT/Fuzz 并标注边界 |
