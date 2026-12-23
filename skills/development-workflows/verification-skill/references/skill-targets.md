# 目标解析与分发

在目标项目根运行 Python 3.10+。`<skill-dir>` 替换为本技能加载时公布的安装路径；Windows 可用 `py -3`。下面用 `verify-notes` 举例，实际用已取证的技能名，名称写在选项前。

## 1. 只读预览

```bash
python "<skill-dir>/scripts/skill_targets.py" verify-notes
python "<skill-dir>/scripts/skill_targets.py" verify-notes verify-lease-formal --add cursor pi
python "<skill-dir>/scripts/skill_targets.py" verify-notes --agents claude-code
```

- “只给”“改为” → `--agents` 替换完整列表。否则读取项目根 `.verification-skill.json`（只读，例：`{"agents":["universal","claude-code","opencode"]}`），缺文件才默认 `universal claude-code`。“也给” → `--add` 追加、去重。仅提到宿主不算选定。配置无效、目标不受支持或路径含链接时停止，不能猜目录。
- `universal` → `.agents/skills/`，`claude-code` → `.claude/skills/`；`cursor`、`pi`、`opencode`、`gemini` 分别对应 `.cursor/skills/`、`.pi/skills/`、`.opencode/skills/`、`.gemini/skills/`。不读取用户全局配置，不自动创建配置文件。
- 检查 JSON 的 `source`、`targets`（路径 → 当前摘要，`null` 表示缺失）与 `groups`（按名称、内容分组）。保留本次预览的 `token`。同名副本分歧时先比较差异、让用户选来源和范围。新建不覆盖不同内容；已有技能要改动时转维护。发现其他位置的旧技能只报告，不搬迁或删除。

## 2. 准备独立草稿

在项目技能目录之外创建本轮私有临时目录。每个名称对应一个完整子目录，目录名与 frontmatter `name` 一致。维护从选中副本完整复制后修改。双轨在同一草稿根下分别建包，使用 `../verify-lease-formal/SKILL.md` 这样的相对链接。项目共享资源按项目根定位，包内资源按加载目录定位。

检查草稿文件清单和内容，排除凭据、日志、缓存、证据及临时环境。脚本会拒绝常见敏感文件名，但不是内容扫描器。自证在草稿上执行，运行时输出放在包外；失败保留为 `DRAFT / BLOCKED`，不分发。

## 3. 执行与核验

在**同一条预览命令**后加 `--draft`（草稿父目录）和 `--expect`（原 token），不要拿新的预览绕过并发冲突。例如：

```bash
python "<skill-dir>/scripts/skill_targets.py" verify-notes --draft "<draft-root>" --expect "<token>"
```

- 有意删除旧文件时先确认删除清单，再追加 `--remove verify-notes/obsolete.md`，多个路径用空格分隔。否则补回遗漏文件。不要将手工改动当成临时文件清除。
- 脚本先审计草稿，再暂存、逐目录替换并逐份核对。`ok: true` 时 `targets` 列出已核验范围（摘要为写前基线），`written` 仅列实际更新。再从各目录确认入口和 helper 可用；不能把写入成功当成宿主已发现。
- 非零退出立即停止，报告错误。替换中失败会尝试回滚；并发修改或清理失败时保留现场，报告 recovery 路径。跨目录不是单次原子操作，进程被强制中止后需先检查 `.verify-stage-*` 的 `old`、`new` 和目标，不自动清理或覆盖。
